"""Catálogo de apps y apps.conf: carga y validación."""

import hashlib
import http.client
import json
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from tests.apkfake import V2, V3, V31, axml, cd_gap, cert, pkcs7, v2_value, zip_with_block
from tests.test_launcher_device import LAUNCHERX, FakeTv
from tvopt.android_tv import apps
from tvopt.android_tv.apps import (
    App,
    AppError,
    GithubSource,
    UrllibHttp,
    UrlSource,
    default_cache,
    fetch,
    latest,
    load_catalog,
    load_wanted,
)
from tvopt.core.log import Log
from tvopt.core.profile import ProfileError

ENTRY = {
    "package": "com.x.y",
    "name": {"en": "X", "es": "X"},
    "description": {"en": "x", "es": "x"},
    "cert_sha256": "a" * 64,
    "source": {"type": "url", "url": "https://h.example/x", "host": "h.example"},
}


def _catalog(tmp_path: Path, **changes: object) -> Path:
    entry = {**ENTRY, **changes}
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"x": entry}), encoding="utf-8")
    return path


def test_catalog_has_both_apps_with_pinned_certs() -> None:
    c = load_catalog()
    assert c["s0undtv"].package == "com.s0und.s0undtv"
    assert c["strtv"].package == "com.strtv.kotlin"
    assert c["s0undtv"].cert_sha256 == "3561f1eb70818c4628b6c7e4096c653e1ace29f1822bf6de6eb080a9c8b4b632"
    assert c["strtv"].source == UrlSource("https://apk.playxrun.com/app/strtv/tv", "apk.playxrun.com")
    assert c["strtv"].name["es"] and c["s0undtv"].description["en"]


def test_unknown_app_id_is_a_profile_error(tmp_path: Path) -> None:
    (tmp_path / "apps.conf").write_text("# c\ns0undtv\nnoexiste\n", encoding="utf-8")
    with pytest.raises(ProfileError, match=r"apps\.conf:3"):
        load_wanted(tmp_path, load_catalog())


def test_wanted_ignores_comments_and_blanks(tmp_path: Path) -> None:
    (tmp_path / "apps.conf").write_text("# c\n\nstrtv  # nota\n", encoding="utf-8")
    assert [a.id for a in load_wanted(tmp_path, load_catalog())] == ["strtv"]


def test_missing_apps_conf_means_none(tmp_path: Path) -> None:
    assert load_wanted(tmp_path, load_catalog()) == []


def test_good_entry_loads(tmp_path: Path) -> None:
    assert load_catalog(_catalog(tmp_path))["x"].source == UrlSource("https://h.example/x", "h.example")


@pytest.mark.parametrize(
    "changes",
    [
        {"cert_sha256": "abc"},
        {"cert_sha256": "z" * 64},
        {"source": {"type": "url", "url": "http://h.example/x", "host": "h.example"}},
        {"source": {"type": "url", "url": "https://other.example/x", "host": "h.example"}},
        {"source": {"type": "ftp"}},
        {"source": {"type": "github", "repo": "a/b", "tag": "t", "asset": "("}},
        {"source": {"type": "github", "repo": "a/b", "tag": "t", "asset": r"^\d+\.apk$"}},
        {"source": {"type": "github", "repo": "a/b", "tag": "t", "asset": r"^(\d)(\d)\.apk$"}},
        {"package": ""},
        {"name": {"en": "X"}},
    ],
)
def test_bad_catalog_entry_rejected(tmp_path: Path, changes: dict[str, object]) -> None:
    with pytest.raises(ProfileError):
        load_catalog(_catalog(tmp_path, **changes))


def test_missing_field_rejected(tmp_path: Path) -> None:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"x": {k: v for k, v in ENTRY.items() if k != "package"}}), encoding="utf-8")
    with pytest.raises(ProfileError):
        load_catalog(path)


def test_cert_with_trailing_newline_rejected(tmp_path: Path) -> None:
    with pytest.raises(ProfileError):
        load_catalog(_catalog(tmp_path, cert_sha256="a" * 64 + "\n"))


@pytest.mark.parametrize("repo", ["a", "a/b/c", "a/b?x=1", "../b", "a/ b", ""])
def test_bad_github_repo_rejected(tmp_path: Path, repo: str) -> None:
    source = {"type": "github", "repo": repo, "tag": "t", "asset": r"^(\d)\.apk$"}
    with pytest.raises(ProfileError):
        load_catalog(_catalog(tmp_path, source=source))


def test_unreadable_apps_conf_is_a_profile_error(tmp_path: Path) -> None:
    (tmp_path / "apps.conf").write_bytes(b"\xff\xfe\x00")
    with pytest.raises(ProfileError, match=r"apps\.conf"):
        load_wanted(tmp_path, load_catalog())
    (tmp_path / "apps.conf").unlink()
    (tmp_path / "apps.conf").mkdir()  # no es un archivo: igual que no existir
    assert load_wanted(tmp_path, load_catalog()) == []


def test_repeated_id_returned_once(tmp_path: Path) -> None:
    (tmp_path / "apps.conf").write_text("strtv\ns0undtv\nstrtv\n", encoding="utf-8")
    assert [a.id for a in load_wanted(tmp_path, load_catalog())] == ["strtv", "s0undtv"]


# --- descargar y verificar ---

CERT = cert(b"CERT-GOOD")  # con forma DER: también va en la firma v1
GOOD_SHA = hashlib.sha256(CERT).hexdigest()
REPO = "S0und/S0undTV"
PREFIX = f"https://github.com/{REPO}/releases/download/beta"


def apk(package: str = "com.x.y", blocks: dict[int, bytes] | None = None) -> bytes:
    blocks = {V2: v2_value([[CERT]])} if blocks is None else blocks
    return zip_with_block(blocks, {"AndroidManifest.xml": axml(package)})


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


GH = App(
    "gh",
    "com.x.y",
    {"en": "X", "es": "X"},
    {"en": "x", "es": "x"},
    GOOD_SHA,
    GithubSource(REPO, "beta", r"^beta_(\d+)\.apk$"),
)
URL = App(
    "strtv",
    "com.x.y",
    {"en": "X", "es": "X"},
    {"en": "x", "es": "x"},
    GOOD_SHA,
    UrlSource("https://h.example/x", "h.example"),
)


class FakeHttp:
    def __init__(self, files: dict[str, bytes] | None = None, release: Any = None) -> None:
        self.files = files or {}
        self.release = release
        self.downloads: list[tuple[str, str | None]] = []

    def json(self, url: str) -> Any:
        assert url == f"https://api.github.com/repos/{REPO}/releases/tags/beta"
        return self.release

    def download(self, url: str, dest: Path, host: str | None) -> None:
        self.downloads.append((url, host))
        dest.write_bytes(self.files[url])


def asset(name: str, data: bytes | None = None, **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"name": name, "browser_download_url": f"{PREFIX}/{name}"}
    if data is not None:
        out["digest"] = "sha256:" + sha(data)
    return {**out, **extra}


def release(*assets: dict[str, Any]) -> dict[str, Any]:
    return {"assets": list(assets)}


def leftovers(tmp_path: Path) -> list[str]:
    return [p.name for p in tmp_path.rglob("*") if p.is_file()]


def test_github_picks_highest_beta() -> None:
    data = apk()
    rel = release(asset("beta_146.apk", data), asset("beta_150.apk", data), asset("changelog.html", b"x"))
    got = latest(GH, FakeHttp(release=rel))
    assert got.name == "beta_150.apk"
    assert got.url == f"{PREFIX}/beta_150.apk"
    assert got.digest == "sha256:" + sha(data)


@pytest.mark.parametrize(
    "bad",
    [
        {"assets": []},
        {
            "assets": [
                {
                    "name": "beta_1.apk",
                    "browser_download_url": "https://evil.example/beta_1.apk",
                    "digest": "sha256:" + "a" * 64,
                }
            ]
        },
        {"assets": [asset("beta_1.apk")]},  # sin huella, no se instala
        {"assets": [asset("beta_1.apk", digest="md5:abc")]},
        {"assets": [asset("beta_1.apk", digest="sha256:" + "A" * 64)]},
        [],
    ],
)
def test_github_release_unusable_rejected(bad: Any) -> None:
    with pytest.raises(AppError):
        latest(GH, FakeHttp(release=bad))


def test_url_source_latest() -> None:
    d = latest(URL, FakeHttp())
    assert (d.url, d.name, d.digest) == ("https://h.example/x", "strtv.apk", None)


def gh_http(data: bytes, digest_of: bytes | None = None) -> FakeHttp:
    a = asset("beta_150.apk", digest_of if digest_of is not None else data)
    return FakeHttp({a["browser_download_url"]: data}, release(a))


def test_github_digest_mismatch_rejected_and_part_removed(tmp_path: Path) -> None:
    with pytest.raises(AppError, match="sha256"):
        fetch(GH, tmp_path, gh_http(apk(), digest_of=b"otra cosa"))
    assert leftovers(tmp_path) == []


def test_github_good_download_and_cache_hit(tmp_path: Path) -> None:
    http = gh_http(apk())
    path = fetch(GH, tmp_path, http)
    assert path == tmp_path / "gh" / "beta_150.apk" and path.is_file()
    assert http.downloads[0][1] is None  # la CDN de GitHub redirige a otro dominio
    assert fetch(GH, tmp_path, http) == path
    assert len(http.downloads) == 1
    assert leftovers(tmp_path) == ["beta_150.apk"]


def test_corrupt_cache_is_downloaded_again(tmp_path: Path) -> None:
    http = gh_http(apk())
    (tmp_path / "gh").mkdir()
    (tmp_path / "gh" / "beta_150.apk").write_bytes(b"roto")
    fetch(GH, tmp_path, http)
    assert len(http.downloads) == 1
    assert (tmp_path / "gh" / "beta_150.apk").read_bytes() == apk()


def test_wrong_package_rejected(tmp_path: Path) -> None:
    http = FakeHttp({"https://h.example/x": apk("com.strtv.kotlin.mobile")})
    with pytest.raises(AppError, match=r"com\.strtv\.kotlin\.mobile"):
        fetch(URL, tmp_path, http)
    assert leftovers(tmp_path) == []


def test_wrong_signer_rejected(tmp_path: Path) -> None:
    http = FakeHttp({"https://h.example/x": apk(blocks={V2: v2_value([[b"OTHER"]])})})
    with pytest.raises(AppError, match=sha(b"OTHER")):
        fetch(URL, tmp_path, http)
    assert leftovers(tmp_path) == []


def test_one_bad_signer_of_two_rejected(tmp_path: Path) -> None:
    http = FakeHttp({"https://h.example/x": apk(blocks={V2: v2_value([[CERT]]), V3: v2_value([[b"OTHER"]])})})
    with pytest.raises(AppError):
        fetch(URL, tmp_path, http)
    assert leftovers(tmp_path) == []


@pytest.mark.parametrize("blocks", [{V31: v2_value([[CERT]])}, {V3: v2_value([[CERT]])}], ids=["v31_only", "v3_no_v2"])
def test_pinned_cert_without_v2_rejected(tmp_path: Path, blocks: dict[int, bytes]) -> None:
    """El certificado fijado solo en v3/v3.1 no basta: sin v2, Android 7-12 y Fire OS instalarían por la firma v1."""
    path = tmp_path / "a.apk"
    path.write_bytes(apk(blocks=blocks))
    with pytest.raises(AppError, match="v2"):
        apps.verify(URL, path)


V1_GOOD = ("META-INF/CERT.RSA", pkcs7([CERT]))
V1_OTHER = ("META-INF/CERT.RSA", pkcs7([cert(b"OTHER")]))


def _v1_apk(tmp_path: Path, *v1: tuple[str, bytes]) -> Path:
    """La v2 con el certificado fijado, y estas entradas v1 (repetidas si se repiten)."""
    path = tmp_path / "a.apk"
    path.write_bytes(zip_with_block({V2: v2_value([[CERT]])}, [("AndroidManifest.xml", axml("com.x.y")), *v1]))
    return path


def test_v1_with_pinned_cert_accepted(tmp_path: Path) -> None:
    apps.verify(URL, _v1_apk(tmp_path, V1_GOOD))


@pytest.mark.parametrize(
    "v1",
    [
        [V1_OTHER],
        [("meta-inf/cert.rsa", pkcs7([cert(b"OTHER")]))],  # el nombre se compara sin mayúsculas
        [("META-INF/CERT.EC", pkcs7([CERT, cert(b"OTHER")]))],  # todos los certificados del bloque, no el primero
        [V1_GOOD, V1_OTHER],  # entrada repetida: la segunda también cuenta
        [V1_OTHER, V1_GOOD],  # y la primera, que getinfo/read por nombre no verían
    ],
    ids=["other", "lowercase", "second_cert", "duplicate", "duplicate_first"],
)
def test_v1_with_another_cert_rejected(tmp_path: Path, v1: list[tuple[str, bytes]]) -> None:
    """Android 5-6 y Fire OS 5 solo miran la v1: la v2 del autor no basta si la v1 es de otro."""
    with pytest.raises(AppError, match=sha(cert(b"OTHER"))):
        apps.verify(URL, _v1_apk(tmp_path, *v1))


def test_v1_hidden_in_a_second_central_directory_rejected(tmp_path: Path) -> None:
    """La v1 de otro en el directorio central que lee Android, y zipfile leyendo otro sin ella: no pasa."""
    path = tmp_path / "a.apk"
    path.write_bytes(cd_gap(CERT, cert(b"OTHER")))
    with pytest.raises(AppError):
        apps.verify(URL, path)


@pytest.mark.parametrize("block", [b"<html>", b"", pkcs7([])], ids=["garbage", "empty", "no_certs"])
def test_unreadable_v1_rejected(tmp_path: Path, block: bytes) -> None:
    with pytest.raises(AppError):
        apps.verify(URL, _v1_apk(tmp_path, ("META-INF/CERT.DSA", block)))


def test_html_served_as_apk_rejected(tmp_path: Path) -> None:
    with pytest.raises(AppError):
        fetch(URL, tmp_path, FakeHttp({"https://h.example/x": b"<html>"}))
    assert leftovers(tmp_path) == []


def test_unsigned_apk_rejected(tmp_path: Path) -> None:
    with pytest.raises(AppError):
        fetch(URL, tmp_path, FakeHttp({"https://h.example/x": apk(blocks={})}))
    assert leftovers(tmp_path) == []


def test_good_download_lands_in_cache(tmp_path: Path) -> None:
    http = FakeHttp({"https://h.example/x": apk()})
    path = fetch(URL, tmp_path, http)
    assert path == tmp_path / "strtv" / "strtv.apk" and path.is_file()
    assert http.downloads == [("https://h.example/x", "h.example")]
    fetch(URL, tmp_path, http)  # sin huella: se descarga siempre
    assert len(http.downloads) == 2


def test_failed_refresh_keeps_nothing_unverified(tmp_path: Path) -> None:
    fetch(URL, tmp_path, FakeHttp({"https://h.example/x": apk()}))
    with pytest.raises(AppError):
        fetch(URL, tmp_path, FakeHttp({"https://h.example/x": b"<html>"}))
    assert leftovers(tmp_path) == ["strtv.apk"]


def test_too_big_rejected_and_part_removed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(apps, "MAX_BYTES", 10)
    with pytest.raises(AppError, match="MB"):
        fetch(URL, tmp_path, FakeHttp({"https://h.example/x": apk()}))
    assert leftovers(tmp_path) == []


def test_unsafe_asset_name_rejected() -> None:
    a = {"name": "../beta_1.apk", "browser_download_url": f"{PREFIX}/x", "digest": "sha256:" + "a" * 64}
    gh = App("gh", "p", {}, {}, GOOD_SHA, GithubSource(REPO, "beta", r"^(?:\.\./)?beta_(\d+)\.apk$"))
    with pytest.raises(AppError):
        latest(gh, FakeHttp(release=release(a)))


def test_redirect_to_other_host_rejected() -> None:
    handler = apps._HostRedirects("h.example")  # pyright: ignore[reportPrivateUsage]
    req = urllib.request.Request("https://h.example/x")
    with pytest.raises(AppError, match=r"evil\.example"):
        handler.redirect_request(req, None, 302, "Found", {}, "https://evil.example/x.apk")  # pyright: ignore[reportArgumentType]
    with pytest.raises(AppError):
        handler.redirect_request(req, None, 302, "Found", {}, "http://h.example/x.apk")  # pyright: ignore[reportArgumentType]
    assert handler.redirect_request(req, None, 302, "Found", {}, "https://h.example/y") is not None  # pyright: ignore[reportArgumentType]


def test_default_cache() -> None:
    assert default_cache() == Path.home() / ".tv-opt" / "cache" / "apps"


class _Resp:
    def __init__(self, read: Any) -> None:
        self.read = read

    def __enter__(self) -> "_Resp":
        return self

    def __exit__(self, *a: object) -> None:
        return None


@pytest.mark.parametrize("exc", [TimeoutError("t"), ConnectionResetError("r"), http.client.IncompleteRead(b"x")])
def test_network_failure_while_reading_is_app_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exc: Exception
) -> None:
    def boom(_n: int = -1) -> bytes:
        raise exc

    monkeypatch.setattr(UrllibHttp, "_open", lambda self, url, host: _Resp(boom))  # pyright: ignore[reportUnknownLambdaType]
    with pytest.raises(AppError, match=r"h\.example"):
        fetch(URL, tmp_path, UrllibHttp())
    assert leftovers(tmp_path) == []
    with pytest.raises(AppError):
        UrllibHttp().json("https://api.github.com/x")


def test_open_failure_after_connect_is_app_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*a: object, **k: object) -> None:
        raise http.client.RemoteDisconnected("cerrada")

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", boom)
    with pytest.raises(AppError):
        UrllibHttp().json("https://api.github.com/x")


def test_streaming_cap_in_urllib_download(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(apps, "MAX_BYTES", 10)
    chunks = iter([b"x" * 8, b"x" * 8, b""])
    monkeypatch.setattr(UrllibHttp, "_open", lambda self, url, host: _Resp(lambda _n=-1: next(chunks)))  # pyright: ignore[reportUnknownLambdaType]
    with pytest.raises(AppError, match="MB"):
        fetch(URL, tmp_path, UrllibHttp())
    assert leftovers(tmp_path) == []


# --- run.py apps ---------------------------------------------------------------------------------------------
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, conf: str) -> Path:
    profiles = tmp_path / "profiles"
    folder = profiles / "tv1"
    folder.mkdir(parents=True)
    (folder / "profile.env").write_text("PROFILE_NAME=Tele\nMATCH_PROP=ro.x\nMATCH_VALUE=tv1\n", encoding="utf-8")
    (folder / "apps.conf").write_text(conf, encoding="utf-8")
    monkeypatch.setenv("TV_OPT_PROFILES_DIR", profiles.as_posix())
    return folder


def _fetching(monkeypatch: pytest.MonkeyPatch, tv: FakeTv, tmp_path: Path) -> list[str]:
    fetched: list[str] = []

    def fake_fetch(app: App, cache: Path, http: Any) -> Path:
        fetched.append(app.id)
        p = tmp_path / f"{app.id}.apk"
        p.write_bytes(b"apk " + app.id.encode())
        return p

    monkeypatch.setattr(apps, "fetch", fake_fetch)
    monkeypatch.setattr(apps, "Adb", lambda serial, warn=None, info=None: tv)
    return fetched


def test_cli_ids_override_profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _profile(tmp_path, monkeypatch, "s0undtv\nstrtv\n")
    tv = FakeTv([LAUNCHERX], props={"ro.x": "tv1"})
    fetched = _fetching(monkeypatch, tv, tmp_path)
    code = apps.run("tv1", ["s0undtv"], "1.2.3.4:5555", Log(), http=FakeHttp(), cache=tmp_path / "c")
    assert code == 0
    assert fetched == ["s0undtv"]
    assert [p.name for p in tv.installs] == ["s0undtv.apk"]


def test_empty_list_asks_nothing_and_never_connects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _profile(tmp_path, monkeypatch, "# nada\n")
    tv = FakeTv([LAUNCHERX])
    _fetching(monkeypatch, tv, tmp_path)
    assert apps.run("tv1", [], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 0
    assert tv.sent == []


def test_profile_errors_come_before_connecting(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _profile(tmp_path, monkeypatch, "noexiste\n")
    tv = FakeTv([LAUNCHERX])
    _fetching(monkeypatch, tv, tmp_path)
    assert apps.run("tv1", [], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 2
    assert apps.run("tv1", ["tampoco"], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 2
    assert apps.run("../x", [], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 2
    assert tv.sent == []


def test_wrong_tv_is_exit_3_and_nothing_is_downloaded(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _profile(tmp_path, monkeypatch, "strtv\n")
    tv = FakeTv([LAUNCHERX], props={"ro.x": "otra"})
    fetched = _fetching(monkeypatch, tv, tmp_path)
    assert apps.run("tv1", [], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 3
    assert fetched == [] and tv.installs == []


def test_download_failure_installs_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _profile(tmp_path, monkeypatch, "s0undtv\nstrtv\n")
    tv = FakeTv([LAUNCHERX], props={"ro.x": "tv1"})
    _fetching(monkeypatch, tv, tmp_path)

    def boom(app: App, cache: Path, http: Any) -> Path:
        raise AppError("sin red")

    monkeypatch.setattr(apps, "fetch", boom)
    assert apps.run("tv1", [], "1.2.3.4:5555", Log(), cache=tmp_path / "c") == 1
    assert tv.installs == []
