"""Lee de un APK, sin el SDK de Android, su paquete y los certificados de sus firmantes.

Android verifica la firma al instalar; aquí solo se extrae, y de forma estricta: cualquier cosa rara lanza ApkError.
"""

from __future__ import annotations

import hashlib
import struct
import zipfile
from pathlib import Path

from tvopt.core.i18n import tr

_V2 = 0x7109871A
_SIG_BLOCK_IDS = (_V2, 0xF05368C0, 0x1B93AD61)  # v2, v3 y v3.1
_MAGIC = b"APK Sig Block 42"
_V1_SUFFIXES = (".RSA", ".DSA", ".EC")
_SIGNED_DATA_OID = bytes.fromhex("2a864886f70d010702")  # 1.2.840.113549.1.7.2, PKCS#7 SignedData
_MAX_V1_BLOCK = 1 << 20  # un PKCS#7 real ocupa 1-2 KB
_MAX_MANIFEST = 8 << 20  # el binario de las apps más grandes no llega a 1 MB; 8 deja margen de sobra sin leer de todo


class ApkError(Exception):
    """El archivo no es un APK legible o su firma o su manifiesto no se pueden leer."""


def _bad() -> ApkError:
    return ApkError(tr("APK no válido o dañado"))


class _Reader:
    """Lector con límites: leer de más lanza ApkError en vez de dar datos a medias."""

    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def take(self, n: int) -> bytes:
        if n < 0 or self.pos + n > len(self.data):
            raise _bad()
        chunk = self.data[self.pos : self.pos + n]
        self.pos += n
        return chunk

    def u32(self) -> int:
        return struct.unpack("<I", self.take(4))[0]

    def lp(self) -> _Reader:
        return _Reader(self.take(self.u32()))

    def done(self) -> bool:
        return self.pos >= len(self.data)


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as e:
        raise _bad() from e


def _signing_block_pairs(raw: bytes) -> dict[int, list[bytes]]:
    """Los pares id -> valores del bloque de firmas, justo antes del directorio central.

    También es la prueba de que el zip que lee Python (zipfile) es el mismo que lee Android: sin ella, no se lee nada.
    """
    eocd = raw.rfind(b"PK\x05\x06", max(0, len(raw) - 65557))
    # Como el verificador de Android: el comentario del zip acaba justo al final del archivo.
    if eocd < 0 or eocd + 22 > len(raw) or struct.unpack_from("<H", raw, eocd + 20)[0] != len(raw) - eocd - 22:
        raise _bad()
    cd_size, cd = struct.unpack_from("<II", raw, eocd + 12)
    # Android lee el directorio central en cd y zipfile en eocd - cd_size: con un hueco entre ambos serían dos
    # listas de archivos distintas. Con hueco o con ZIP64, además, Android 7+ da la v2 por ausente e instala por la v1.
    if cd + cd_size != eocd or raw[eocd - 20 : eocd - 16] == b"PK\x06\x07":
        raise _bad()
    if cd < 32 or raw[cd - 16 : cd] != _MAGIC:
        raise _bad()
    size = struct.unpack_from("<Q", raw, cd - 24)[0]
    start = cd - size - 8
    if size < 24 or start < 0 or struct.unpack_from("<Q", raw, start)[0] != size:
        raise _bad()
    pairs: dict[int, list[bytes]] = {}
    r = _Reader(raw[start + 8 : cd - 24])
    while not r.done():
        length = struct.unpack("<Q", r.take(8))[0]
        if length < 4:
            raise _bad()
        block_id = r.u32()
        pairs.setdefault(block_id, []).append(r.take(length - 4))
    return pairs


def signer_certs(path: Path) -> list[bytes]:
    """El primer certificado DER de cada firmante de los bloques v2, v3 y v3.1 que haya; sin bloque v2, ApkError."""
    pairs = _signing_block_pairs(_read(path))
    # Android 7-8 no leen v3, y Android 7-12 y Fire OS no leen v3.1: sin v2 instalarían por la firma v1, que no se lee.
    if _V2 not in pairs:
        raise ApkError(tr("APK sin firma v2: en Android 7 a 12 y Fire OS podría instalarse con otra firma"))
    certs: list[bytes] = []
    for block_id in _SIG_BLOCK_IDS:
        for value in pairs.get(block_id, []):
            signers = _Reader(value).lp()
            if signers.done():
                raise _bad()
            while not signers.done():
                signed_data = signers.lp().lp()  # firmante -> signed_data
                signed_data.lp()  # digests
                chain = signed_data.lp()  # certificados
                certs.append(chain.lp().data)
                if not certs[-1]:
                    raise _bad()
    if not certs:
        raise _bad()
    return certs


def _der_items(data: bytes, start: int, end: int) -> list[tuple[int, int, int, int]]:
    """Los elementos DER seguidos de data[start:end]: (etiqueta, inicio, inicio del contenido, fin)."""
    items: list[tuple[int, int, int, int]] = []
    pos = start
    while pos < end:
        if pos + 2 > end or data[pos] & 0x1F == 0x1F:  # etiquetas de varios bytes: no salen en PKCS#7
            raise _bad()
        tag, first, head = data[pos], data[pos + 1], pos + 2
        length = first
        if first & 0x80:
            n = first & 0x7F
            if not 1 <= n <= 4 or head + n > end:  # n = 0 es la longitud indefinida de BER, no DER
                raise _bad()
            length, head = int.from_bytes(data[head : head + n], "big"), head + n
        if head + length > end:
            raise _bad()
        items.append((tag, pos, head, head + length))
        pos = head + length
    return items


def _pkcs7_certs(data: bytes) -> list[bytes]:
    """Los certificados DER de un bloque de firma v1: ContentInfo → [0] → SignedData → certificates [0] IMPLICIT."""
    top = _der_items(data, 0, len(data))
    if len(top) != 1 or top[0][0] != 0x30:
        raise _bad()
    info = _der_items(data, top[0][2], top[0][3])
    if len(info) != 2 or info[0][0] != 0x06 or data[info[0][2] : info[0][3]] != _SIGNED_DATA_OID or info[1][0] != 0xA0:
        raise _bad()
    signed = _der_items(data, info[1][2], info[1][3])
    if len(signed) != 1 or signed[0][0] != 0x30:
        raise _bad()
    fields = _der_items(data, signed[0][2], signed[0][3])  # version, digestAlgorithms, contentInfo, [0] certificados
    if len(fields) < 4 or fields[3][0] != 0xA0:
        raise _bad()
    certs = _der_items(data, fields[3][2], fields[3][3])
    if not certs or any(tag != 0x30 for tag, _start, _head, _end in certs):
        raise _bad()
    return [data[start:end] for _tag, start, _head, end in certs]


def v1_certs(path: Path) -> list[bytes]:
    """Todos los certificados de cada bloque de firma v1 (META-INF/*.RSA, .DSA o .EC, también repetidos).

    Android 5-6 (y Fire OS 5) solo miran la firma v1: sin esto, un APK con la v2 del autor y la v1 de otro pasaría.
    Sin bloques v1 no hay ninguno; un bloque ilegible o sin certificados es ApkError.
    """
    _signing_block_pairs(_read(path))  # el zip que va a leer zipfile es el que lee Android
    try:
        with zipfile.ZipFile(path) as z:
            infos = [  # infolist, no namelist: cada entrada repetida se lee por separado
                i
                for i in z.infolist()
                if i.filename.upper().startswith("META-INF/") and i.filename.upper().endswith(_V1_SUFFIXES)
            ]
            if any(i.file_size > _MAX_V1_BLOCK for i in infos):
                raise _bad()
            blocks = [z.read(i) for i in infos]
    except Exception as e:  # zipfile y zlib lanzan de todo con un zip corrupto o raro
        raise _bad() from e
    return [cert for block in blocks for cert in _pkcs7_certs(block)]


def cert_digests(path: Path) -> set[str]:
    """El sha256 en hexadecimal de cada certificado, de cualquier esquema de firma: signer_certs y v1_certs."""
    return {hashlib.sha256(c).hexdigest() for c in [*signer_certs(path), *v1_certs(path)]}


def _string_pool(raw: bytes, base: int) -> list[str]:
    """Las cadenas del string pool que empieza en `base` (UTF-16 o UTF-8)."""
    try:
        _type, _hs, size, count, _styles, flags, strings_start = struct.unpack_from("<HHIIIII", raw, base)
        offsets = struct.unpack_from(f"<{count}I", raw, base + 28)
        utf8 = bool(flags & 0x100)
        out: list[str] = []
        for off in offsets:
            p: int = base + strings_start + off
            if p >= base + size:
                raise _bad()
            if utf8:
                p += 2 if raw[p] & 0x80 else 1  # largo en caracteres
                nb: int = raw[p]
                p += 1
                if nb & 0x80:
                    nb = ((nb & 0x7F) << 8) | raw[p]
                    p += 1
                out.append(raw[p : p + nb].decode("utf-8"))
            else:
                n: int = struct.unpack_from("<H", raw, p)[0]
                p += 2
                if n & 0x8000:
                    n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", raw, p)[0]
                    p += 2
                out.append(raw[p : p + n * 2].decode("utf-16-le"))
        return out
    except (struct.error, IndexError, UnicodeDecodeError) as e:
        raise _bad() from e


def package_name(path: Path) -> str:
    """El atributo `package` de `<manifest>` en el AndroidManifest.xml binario."""
    signer_certs(path)  # un APK sin firma no vale, aunque el manifiesto se lea; y el zip es el que lee Android
    try:
        with zipfile.ZipFile(path) as z:
            info = z.getinfo("AndroidManifest.xml")
            if info.file_size > _MAX_MANIFEST:
                raise _bad()
            raw = z.read(info)
    except Exception as e:  # zipfile y zlib lanzan de todo con un zip corrupto o raro
        raise _bad() from e
    try:
        if struct.unpack_from("<H", raw, 0)[0] != 0x0003:
            raise _bad()
        pos, strings = struct.unpack_from("<H", raw, 2)[0], []
        while pos + 8 <= len(raw):
            kind, hs, size = struct.unpack_from("<HHI", raw, pos)
            if size < 8:
                raise _bad()
            if kind == 0x0001 and not strings:
                strings = _string_pool(raw, pos)
            elif kind == 0x0102:
                ext = pos + hs
                name, attr_start, attr_size, attr_count = struct.unpack_from("<4xIHHH", raw, ext)
                if not strings or strings[name] != "manifest":
                    raise _bad()
                for i in range(attr_count):
                    a = ext + attr_start + i * attr_size
                    _ns, attr_name, raw_value = struct.unpack_from("<III", raw, a)
                    if strings[attr_name] == "package" and raw_value != 0xFFFFFFFF:
                        return strings[raw_value]
                raise _bad()
            pos += size
    except (struct.error, IndexError) as e:
        raise _bad() from e
    raise _bad()
