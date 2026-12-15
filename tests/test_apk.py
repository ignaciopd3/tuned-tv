"""Lector de APK: paquete y firmantes sin el SDK de Android."""

from __future__ import annotations

import hashlib
import struct
import zipfile
from pathlib import Path

import pytest

from tests.apkfake import V2, V3, V31, axml, cd_gap, cert, der, pkcs7, v2_value, zip_with_block
from tvopt.android_tv.apk import ApkError, cert_digests, package_name, signer_certs, v1_certs

SIGNED = {V2: v2_value([[b"CERT"]])}


def write(tmp_path: Path, data: bytes) -> Path:
    path = tmp_path / "a.apk"
    path.write_bytes(data)
    return path


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_reads_v2_signer_cert(tmp_path: Path) -> None:
    apk = write(tmp_path, zip_with_block({V2: v2_value([[b"CERT-A"]])}))
    assert signer_certs(apk) == [b"CERT-A"]
    assert cert_digests(apk) == {sha(b"CERT-A")}


def test_first_cert_of_each_signer_only(tmp_path: Path) -> None:
    apk = write(tmp_path, zip_with_block({V2: v2_value([[b"A", b"chain"]])}))
    assert signer_certs(apk) == [b"A"]


def test_v2_v3_and_v31_all_counted(tmp_path: Path) -> None:
    blocks = {V2: v2_value([[b"A"]]), V3: v2_value([[b"B"]]), V31: v2_value([[b"C"]])}
    assert cert_digests(write(tmp_path, zip_with_block(blocks))) == {sha(b"A"), sha(b"B"), sha(b"C")}


def test_v31_only_rejected(tmp_path: Path) -> None:
    """Android 7-12 y Fire OS no leen v3.1: caerían a la firma v1, que aquí no se comprueba."""
    with pytest.raises(ApkError, match="v2"):
        signer_certs(write(tmp_path, zip_with_block({V31: v2_value([[b"A"]])})))


def test_v3_without_v2_rejected(tmp_path: Path) -> None:
    """Android 7-8 no leen v3."""
    with pytest.raises(ApkError, match="v2"):
        signer_certs(write(tmp_path, zip_with_block({V3: v2_value([[b"A"]]), V31: v2_value([[b"A"]])})))


def test_eocd_must_end_the_file(tmp_path: Path) -> None:
    """Como Android: el comentario del zip llega justo al final; una copia del EOCD dentro del comentario no vale."""
    raw = zip_with_block(SIGNED)
    eocd = raw.rindex(b"PK\x05\x06")

    def with_comment(comment: bytes) -> bytes:
        return raw[: eocd + 20] + struct.pack("<H", len(comment)) + comment

    assert signer_certs(write(tmp_path, with_comment(b"hola"))) == [b"CERT"]
    with pytest.raises(ApkError):
        signer_certs(write(tmp_path, with_comment(raw[eocd:] + b"x")))  # «PK\x05\x06» en el comentario


def test_v1_certs_all_read_and_counted(tmp_path: Path) -> None:
    """Todos los certificados de cada bloque v1 (uno largo, con longitud DER en forma larga), y cert_digests los une."""
    long = cert(b"x" * 300)
    apk = write(tmp_path, zip_with_block(SIGNED, {"META-INF/CERT.RSA": pkcs7([long, cert(b"B")])}))
    assert v1_certs(apk) == [long, cert(b"B")]
    assert cert_digests(apk) == {sha(b"CERT"), sha(long), sha(cert(b"B"))}


def test_no_v1_block_is_fine(tmp_path: Path) -> None:
    apk = write(tmp_path, zip_with_block(SIGNED, {"META-INF/MANIFEST.MF": b"Manifest-Version: 1.0\r\n"}))
    assert v1_certs(apk) == []


@pytest.mark.parametrize(
    "block",
    [
        pkcs7([cert(b"A")]).replace(bytes.fromhex("2a864886f70d010702"), bytes.fromhex("2a864886f70d010701")),
        pkcs7([cert(b"A")]) + b"\0",  # algo detrás del bloque
        pkcs7([der(0x04, b"no es una SEQUENCE")]),
        b"\x30\x80" + pkcs7([cert(b"A")])[2:],  # longitud indefinida (BER)
    ],
    ids=["not_signed_data", "trailing", "not_a_cert", "indefinite"],
)
def test_odd_v1_block_is_an_error(tmp_path: Path, block: bytes) -> None:
    with pytest.raises(ApkError):
        v1_certs(write(tmp_path, zip_with_block(SIGNED, {"META-INF/A.RSA": block})))


def test_two_central_directories_rejected(tmp_path: Path) -> None:
    """Android lee el directorio central del EOCD (con CERT.RSA) y zipfile el del hueco (sin él): nada se lee."""
    apk = write(tmp_path, cd_gap(b"CERT", cert(b"OTHER")))
    with zipfile.ZipFile(apk) as z:
        assert z.namelist() == ["AndroidManifest.xml"], "zipfile no ve CERT.RSA"
    for call in (signer_certs, v1_certs, cert_digests, package_name):
        with pytest.raises(ApkError):
            call(apk)


def test_zip64_locator_rejected(tmp_path: Path) -> None:
    """Con ZIP64, Android 7+ da la v2 por ausente: el localizador justo antes del EOCD ya es un error."""
    last = zipfile.ZipInfo("z")
    last.comment = b"PK\x06\x07" + bytes(16)  # los 20 bytes antes del EOCD, sin abrir un hueco
    apk = write(tmp_path, zip_with_block(SIGNED, [("AndroidManifest.xml", axml("com.a.b")), (last, b"")]))
    with pytest.raises(ApkError):
        signer_certs(apk)


def test_oversized_v1_block_or_manifest_rejected(tmp_path: Path) -> None:
    """Un PKCS#7 de más de 1 MiB o un manifiesto de más de 8 MiB no se leen, aunque sean válidos."""
    big_v1 = {"META-INF/CERT.RSA": pkcs7([cert(b"x" * (1 << 20))])}
    with pytest.raises(ApkError):
        v1_certs(write(tmp_path, zip_with_block(SIGNED, big_v1)))
    big_manifest = {"AndroidManifest.xml": axml("com.a.b") + bytes(8 << 20)}  # lo de detrás no se llega a mirar
    with pytest.raises(ApkError):
        package_name(write(tmp_path, zip_with_block(SIGNED, big_manifest)))


def test_two_signers(tmp_path: Path) -> None:
    apk = write(tmp_path, zip_with_block({V2: v2_value([[b"A"], [b"B"]])}))
    assert signer_certs(apk) == [b"A", b"B"]


def test_no_signing_block_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        signer_certs(write(tmp_path, zip_with_block({})))


def test_block_without_known_ids_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        signer_certs(write(tmp_path, zip_with_block({0x42726577: b"x"})))


def test_signer_without_certs_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        signer_certs(write(tmp_path, zip_with_block({V2: v2_value([[]])})))


def test_truncated_value_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        signer_certs(write(tmp_path, zip_with_block({V2: v2_value([[b"A"]])[:-5]})))


def test_html_instead_of_apk_is_an_error(tmp_path: Path) -> None:
    apk = write(tmp_path, b"<html>captive portal</html>")
    for call in (signer_certs, cert_digests, package_name):
        with pytest.raises(ApkError):
            call(apk)


def test_missing_file_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        package_name(tmp_path / "nada.apk")


@pytest.mark.parametrize("utf8", [False, True])
def test_reads_package_from_binary_manifest(tmp_path: Path, utf8: bool) -> None:
    apk = write(tmp_path, zip_with_block(SIGNED, {"AndroidManifest.xml": axml("com.strtv.kotlin", utf8)}))
    assert package_name(apk) == "com.strtv.kotlin"


def test_mobile_package_is_read_as_is(tmp_path: Path) -> None:
    apk = write(tmp_path, zip_with_block(SIGNED, {"AndroidManifest.xml": axml("com.strtv.kotlin.mobile")}))
    assert package_name(apk) == "com.strtv.kotlin.mobile"


def test_no_manifest_or_garbage_manifest_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        package_name(write(tmp_path, zip_with_block(SIGNED)))
    with pytest.raises(ApkError):
        package_name(write(tmp_path, zip_with_block(SIGNED, {"AndroidManifest.xml": axml("x")[:30]})))


def test_unsigned_apk_with_valid_manifest_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ApkError):
        package_name(write(tmp_path, zip_with_block({}, {"AndroidManifest.xml": axml("com.a.b")})))


def test_unsupported_compression_is_an_error(tmp_path: Path) -> None:
    data = bytearray(zip_with_block(SIGNED, {"AndroidManifest.xml": axml("com.a.b")}))
    data[data.index(b"PK\x03\x04") + 8] = 99  # método de compresión desconocido en la cabecera local
    data[data.index(b"PK\x01\x02") + 10] = 99  # y en el directorio central
    with pytest.raises(ApkError):
        package_name(write(tmp_path, bytes(data)))
