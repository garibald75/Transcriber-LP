"""Autonomous Whisper engine (whisper.cpp) updates.

The app ships a bundled `whisper-cli` + dylibs as an offline fallback. When a
newer engine is published as a GitHub release of this project (built by CI from
a new whisper.cpp tag), the app can download and install it into the user's
Application Support directory and use it instead of the bundled one.

Compiling whisper.cpp on the end user's machine is not viable (no toolchain),
so "update" means: download the prebuilt, checksum-verified engine for the
current architecture. The bundled engine always remains as a fallback, so the
app keeps working offline if no update is installed.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

import requests

from .engine_archive import extract_engine as _safe_extract
from .paths import _binary_filename, app_support_dir, bundled_bin
from app.i18n import _

WHISPER_CLI_NAME = _binary_filename("whisper-cli")

# GitHub repository that publishes prebuilt engine releases (built by CI).
ENGINE_REPO = "garibald75/Transcriber-LP"
# Engine releases are tagged "engine-<whisper.cpp tag>", e.g. "engine-v1.7.5".
ENGINE_TAG_PREFIX = "engine-"
# whisper.cpp version vendored in the app bundle. Keep in sync with
# scripts/build_whisper_cli.sh (WHISPER_CPP_TAG) when re-vendoring; it is the
# baseline the updater compares published releases against.
BUNDLED_ENGINE_VERSION = "v1.7.5"

_TIMEOUT = 15
_CHUNK = 1024 * 256


def current_arch() -> str:
    machine = platform.machine().lower()
    if machine in ("arm64", "aarch64"):
        return "arm64"
    return "x86_64"


def engine_root() -> Path:
    path = app_support_dir() / "engine"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _marker_path() -> Path:
    return engine_root() / "installed.json"


def _read_marker() -> dict:
    try:
        marker = json.loads(_marker_path().read_text(encoding="utf-8"))
        return marker if isinstance(marker, dict) else {}
    except (OSError, ValueError):
        return {}


def _installed_dir_valid(dirname) -> bool:
    if not isinstance(dirname, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", dirname):
        return False
    directory = engine_root() / dirname
    cli = directory / WHISPER_CLI_NAME
    return not directory.is_symlink() and not cli.is_symlink() and cli.is_file()


def active_engine_dir() -> Path | None:
    """Directory of the installed downloaded engine, or None to use the bundle."""
    marker = _read_marker()
    dirname = marker.get("dir")
    if _installed_dir_valid(dirname):
        return engine_root() / str(dirname)
    return None


def installed_engine_version() -> str:
    """Version currently in use: the downloaded one if valid, else the bundled baseline."""
    marker = _read_marker()
    version = marker.get("engine_version")
    if version and _installed_dir_valid(marker.get("dir")):
        return str(version)
    return BUNDLED_ENGINE_VERSION


def whisper_cli_path() -> Path:
    """Path to the whisper-cli to run: downloaded engine if installed, else bundled."""
    active = active_engine_dir()
    if active is not None:
        return active / WHISPER_CLI_NAME
    return bundled_bin("whisper-cli")


def engine_lib_dir() -> Path:
    """Directory holding the active whisper-cli and its dylibs (for DYLD lookup)."""
    return whisper_cli_path().parent


def parse_version(tag: str) -> tuple:
    """Turn a tag like 'v1.7.5' or 'engine-v1.7.5' into a comparable tuple."""
    text = str(tag or "").strip()
    if text.startswith(ENGINE_TAG_PREFIX):
        text = text[len(ENGINE_TAG_PREFIX):]
    text = text.lstrip("vV").split("-")[0].split("+")[0]
    parts = []
    for chunk in text.split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts) if parts else (0,)


def _version_from_tag(tag: str) -> str:
    text = str(tag or "")
    if text.startswith(ENGINE_TAG_PREFIX):
        text = text[len(ENGINE_TAG_PREFIX):]
    return text


def select_release_asset(release: dict, manifest: dict, arch: str | None = None) -> dict | None:
    """Resolve a release + manifest into download info for the given architecture.

    Returns {'version', 'tag', 'tarball_url', 'sha256'} or None if no asset matches.
    Kept pure (no network) so it can be unit-tested.
    """
    arch = arch or current_arch()
    tag = release.get("tag_name") or ""
    if not str(tag).startswith(ENGINE_TAG_PREFIX):
        return None
    assets = {a.get("name"): a for a in release.get("assets", []) if a.get("name")}
    arch_info = (manifest.get("assets") or {}).get(arch)
    if not arch_info:
        return None
    tar_asset = assets.get(arch_info.get("name"))
    if tar_asset is None:
        return None
    return {
        "version": manifest.get("engine_version") or _version_from_tag(tag),
        "tag": tag,
        "tarball_url": tar_asset.get("browser_download_url"),
        "sha256": str(arch_info.get("sha256") or "").lower(),
    }


def fetch_latest_release(timeout: int = _TIMEOUT) -> dict | None:
    """Find the newest engine release on GitHub and resolve it for this arch.

    Lists releases and picks the most recent one tagged ``engine-*`` (the repo
    also publishes app releases, so /releases/latest is not reliable here).
    """
    url = f"https://api.github.com/repos/{ENGINE_REPO}/releases?per_page=30"
    resp = requests.get(url, timeout=timeout, headers={"Accept": "application/vnd.github+json"})
    resp.raise_for_status()
    for release in resp.json():
        if not str(release.get("tag_name", "")).startswith(ENGINE_TAG_PREFIX):
            continue
        assets = {a.get("name"): a for a in release.get("assets", []) if a.get("name")}
        manifest_asset = assets.get("manifest.json")
        if manifest_asset is None:
            continue
        response = requests.get(manifest_asset["browser_download_url"], timeout=timeout)
        response.raise_for_status()
        manifest = response.json()
        resolved = select_release_asset(release, manifest)
        if resolved and resolved.get("tarball_url"):
            return resolved
    return None


def update_available(timeout: int = _TIMEOUT) -> dict | None:
    """Return release info if a newer engine is available for this arch, else None."""
    info = fetch_latest_release(timeout=timeout)
    if not info or not info.get("tarball_url") or not info.get("sha256"):
        raise ValueError(_("No compatible engine release available."))
    if parse_version(info["version"]) > parse_version(installed_engine_version()):
        return info
    return None


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _locate_engine_files(extract_dir: Path) -> Path:
    if (extract_dir / WHISPER_CLI_NAME).exists():
        return extract_dir
    for child in sorted(extract_dir.iterdir()):
        if child.is_dir() and (child / WHISPER_CLI_NAME).exists():
            return child
    raise FileNotFoundError(_("{name} not found in engine archive").format(name=WHISPER_CLI_NAME))


def _post_install(dest: Path) -> None:
    cli = dest / WHISPER_CLI_NAME
    if cli.exists():
        cli.chmod(cli.stat().st_mode | 0o111)
    if platform.system() != "Darwin":
        return
    # Strip quarantine so the freshly downloaded binary can run, matching how the
    # app bundle itself is de-quarantined after install. macOS-only: Windows has
    # no quarantine xattr and no xattr binary to call.
    try:
        subprocess.run(
            ["xattr", "-dr", "com.apple.quarantine", str(dest)],
            check=False,
            capture_output=True,
        )
    except Exception:
        pass


def engine_environment(lib_dir: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.pop("WHISPER_NO_METAL", None)
    existing = env.get("DYLD_FALLBACK_LIBRARY_PATH", "")
    env["DYLD_FALLBACK_LIBRARY_PATH"] = f"{lib_dir}:{existing}" if existing else str(lib_dir)
    return env


def probe_engine(cli: Path) -> None:
    try:
        result = subprocess.run(
            [str(cli), "--help"], env=engine_environment(cli.parent),
            capture_output=True, timeout=10, check=True,
        )
        help_text = result.stdout + result.stderr
        if b"--no-gpu" in help_text and b"--print-progress" in help_text:
            return
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(_("Whisper engine startup check failed.")) from exc
    raise RuntimeError(_("Incompatible Whisper engine."))


def _write_marker(data: dict) -> None:
    with tempfile.TemporaryDirectory(dir=engine_root()) as tmp:
        pending = Path(tmp) / "installed.json"
        pending.write_text(json.dumps(data), encoding="utf-8")
        pending.replace(_marker_path())


def use_bundled_engine() -> None:
    _write_marker({})


def download_and_install(info: dict, progress_cb=None, timeout: int = _TIMEOUT) -> str:
    """Download, verify, and install the engine described by ``info``.

    Returns the installed version string. Raises on network or checksum errors.
    """
    version = str(info["version"])
    url = info["tarball_url"]
    expected = str(info.get("sha256") or "").lower()

    if not re.fullmatch(r"[0-9a-f]{64}", expected) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", version):
        raise ValueError(_("No compatible engine release available."))
    tmp_dir = Path(tempfile.mkdtemp(prefix="staging-", dir=engine_root()))
    try:
        tar_path = tmp_dir / "engine.tar.gz"
        with requests.get(url, stream=True, timeout=timeout) as resp:
            resp.raise_for_status()
            total = int(resp.headers.get("Content-Length", 0) or 0)
            done = 0
            with tar_path.open("wb") as out:
                for chunk in resp.iter_content(chunk_size=_CHUNK):
                    if not chunk:
                        continue
                    out.write(chunk)
                    done += len(chunk)
                    if progress_cb:
                        progress_cb(done, total)

        actual = _sha256_file(tar_path).lower()
        if actual != expected:
            raise ValueError(
                _("Engine checksum mismatch: expected {expected}, got {actual}").format(
                    expected=expected, actual=actual
                )
            )

        extract_dir = tmp_dir / "extract"
        extract_dir.mkdir()
        with tarfile.open(tar_path, "r:gz") as tar:
            _safe_extract(tar, extract_dir)
        src = _locate_engine_files(extract_dir)

        _post_install(src)
        probe_engine(src / WHISPER_CLI_NAME)
        dest = engine_root() / f"{version}-{tmp_dir.name.removeprefix('staging-')}"
        src.rename(dest)
        try:
            _write_marker({"engine_version": version, "dir": dest.name})
        except OSError:
            shutil.rmtree(dest, ignore_errors=True)
            raise
        return version
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
