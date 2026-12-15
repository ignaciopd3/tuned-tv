"""APK sintéticos para las pruebas: bloque de firmas v2/v3/v3.1, firma v1 (PKCS#7) y AndroidManifest.xml mínimos."""

from __future__ import annotations

import io
import struct
import warnings
import zipfile

V2 = 0x7109871A
V3 = 0xF05368C0
V31 = 0x1B93AD61


def lp(data: bytes) -> bytes:
    return struct.pack("<I", len(data)) + data


def v2_value(certs_per_signer: list[list[bytes]]) -> bytes:
    """Valor de un bloque v2 (y v3: signed_data empieza igual, con digests y certificados)."""
    signers = b""
    for certs in certs_per_signer:
        signed_data = lp(b"") + lp(b"".join(lp(c) for c in certs))
        signers += lp(lp(signed_data) + lp(b"") + lp(b""))
    return lp(signers)


def der(tag: int, content: bytes) -> bytes:
    """Un elemento DER; la longitud en forma larga a partir de 128 bytes."""
    n = len(content)
    if n < 0x80:
        return bytes([tag, n]) + content
    size = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([tag, 0x80 | len(size)]) + size + content


def cert(name: bytes) -> bytes:
    """Un «certificado» con forma DER (una SEQUENCE): la v1 los separa por su TLV completo."""
    return der(0x30, name)


def pkcs7(certs: list[bytes]) -> bytes:
    """Bloque de firma v1 mínimo: ContentInfo → [0] → SignedData con esos certificados y sin firmantes."""
    data_oid = der(0x30, der(0x06, bytes.fromhex("2a864886f70d010701")))
    fields = der(0x02, b"\x01") + der(0x31, b"") + data_oid + der(0xA0, b"".join(certs)) + der(0x31, b"")
    return der(0x30, der(0x06, bytes.fromhex("2a864886f70d010702")) + der(0xA0, der(0x30, fields)))


def sig_block(blocks: dict[int, bytes]) -> bytes:
    """El bloque de firmas de APK con esos pares id -> valor."""
    pairs = b"".join(struct.pack("<QI", len(v) + 4, i) + v for i, v in blocks.items())
    size = len(pairs) + 24
    return struct.pack("<Q", size) + pairs + struct.pack("<Q", size) + b"APK Sig Block 42"


def zip_with_block(
    blocks: dict[int, bytes], files: dict[str, bytes] | list[tuple[str | zipfile.ZipInfo, bytes]] | None = None
) -> bytes:
    """Un zip con su bloque de firmas justo antes del directorio central (sin bloque si `blocks` está vacío).

    files como lista de pares admite nombres repetidos y ZipInfo (para poner, por ejemplo, un comentario).
    """
    buf = io.BytesIO()
    entries = (files.items() if isinstance(files, dict) else files) if files else [("classes.dex", b"dex")]
    with zipfile.ZipFile(buf, "w") as z, warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # «Duplicate name»: a propósito
        for name, data in entries:
            z.writestr(name, data)
    raw = buf.getvalue()
    eocd = raw.rindex(b"PK\x05\x06")
    cd = struct.unpack_from("<I", raw, eocd + 16)[0]
    if not blocks:
        return raw
    block = sig_block(blocks)
    out = bytearray(raw[:cd] + block + raw[cd:])
    struct.pack_into("<I", out, eocd + len(block) + 16, cd + len(block))
    return bytes(out)


def axml(package: str, utf8: bool = False) -> bytes:
    """AndroidManifest.xml binario con solo `<manifest package="...">`."""
    strings = ["manifest", "package", package]
    body = b""
    offsets: list[int] = []
    for s in strings:
        offsets.append(len(body))
        if utf8:
            enc = s.encode()
            body += bytes([len(s), len(enc)]) + enc + b"\0"
        else:
            body += struct.pack("<H", len(s)) + s.encode("utf-16-le") + b"\0\0"
    body += b"\0" * (-len(body) % 4)
    start = 28 + 4 * len(strings)
    pool = struct.pack("<HHIIIIII", 1, 28, start + len(body), len(strings), 0, 0x100 if utf8 else 0, start, 0)
    pool += b"".join(struct.pack("<I", o) for o in offsets) + body
    attr = struct.pack("<IIIHBBI", 0xFFFFFFFF, 1, 2, 8, 0, 3, 2)
    ext = struct.pack("<IIHHHHHH", 0xFFFFFFFF, 0, 20, 20, 1, 0, 0, 0) + attr
    tag = struct.pack("<HHIII", 0x102, 16, 16 + len(ext), 1, 0xFFFFFFFF) + ext
    return struct.pack("<HHI", 3, 8, 8 + len(pool) + len(tag)) + pool + tag


def cd_gap(v2_cert: bytes, v1_cert: bytes) -> bytes:
    """Dos directorios centrales: el del EOCD (el que lee Android) con META-INF/CERT.RSA, y otro en el hueco antes del
    EOCD (el que lee zipfile, en eocd - tamaño) solo con el manifiesto. La v2 lleva v2_cert; la v1, v1_cert."""
    files: list[tuple[str | zipfile.ZipInfo, bytes]] = [
        ("pad", bytes(2000)),  # para que el manifiesto quede más allá del hueco
        ("AndroidManifest.xml", axml("com.x.y")),
        ("META-INF/CERT.RSA", pkcs7([v1_cert])),
    ]
    raw = zip_with_block({}, files)
    eocd = raw.rindex(b"PK\x05\x06")
    cd = struct.unpack_from("<I", raw, eocd + 16)[0]
    android_cd, size = raw[cd:eocd], eocd - cd
    n, m, k = struct.unpack_from("<HHH", android_cd, 28)
    first = 46 + n + m + k  # el registro de «pad»; el siguiente es el del manifiesto
    n, m, k = struct.unpack_from("<HHH", android_cd, first + 28)
    manifest = bytearray(android_cd[first : first + 46 + n + m + k])
    offset = struct.unpack_from("<I", manifest, 42)[0]
    struct.pack_into("<I", manifest, 42, offset - size)  # zipfile suma el hueco a cada posición
    struct.pack_into("<H", manifest, 32, size - len(manifest))  # comentario de relleno: mide lo mismo que el otro
    python_cd = bytes(manifest) + b"C" * (size - len(manifest))
    block = sig_block({V2: v2_value([[v2_cert]])})
    end = bytearray(raw[eocd:])
    struct.pack_into("<I", end, 16, cd + len(block))
    return raw[:cd] + block + android_cd + python_cd + bytes(end)
