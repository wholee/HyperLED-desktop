#!/usr/bin/env python3
"""Fetch and SHA-256-verify locked HyperLED-desktop runtime artifacts.

Populates a staging directory with:
- Pre-extracted headless HyperHDR AppDir (bin/HyperHDR-custom/AppRun, avoiding FUSE)
- bin/LICENSE-HyperHDR and bin/3RD_PARTY_LICENSES-HyperHDR
- bin/hyperled-bridge (full PipeWire + Portal + KMS + X11 build)
- py_modules/hyperled and py_modules/hyperled_core (from HyperLED-core)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path


def _detect_arch() -> str:
    machine = platform.machine().strip().lower()
    if machine in ("x86_64", "amd64"):
        return "x86_64"
    if machine in ("aarch64", "arm64"):
        return "aarch64"
    raise SystemExit(f"Unsupported architecture: {machine}")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _download_verified(url: str, expected: str, dest: Path, mode: int = 0o644) -> None:
    exp = expected.strip().lower()
    if len(exp) != 64:
        raise SystemExit(f"Invalid SHA-256 for {dest.name}: {expected!r}")
    if dest.is_file() and _sha256_file(dest) == exp:
        os.chmod(dest, mode)
        print(f"[fetch] Up-to-date {dest.name} ({exp[:12]}...)", flush=True)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", dir=str(dest.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        print(f"[fetch] Downloading {url}", flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "HyperLED-desktop-build/2.3"})
        with urllib.request.urlopen(req, timeout=300) as resp, tmp_path.open("wb") as out:
            shutil.copyfileobj(resp, out)
        actual = _sha256_file(tmp_path)
        if actual != exp:
            raise SystemExit(f"SHA-256 mismatch for {dest.name}: expected {exp}, got {actual}")
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, dest)
        print(f"[fetch] Verified {dest.name} ({actual[:12]}...)", flush=True)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def _extract_tar_zst(archive: Path, dest_dir: Path) -> None:
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["tar", "--zstd", "-xf", str(archive), "-C", str(dest_dir), "--strip-components=1"],
        check=True,
    )
    apprun = dest_dir / "AppRun"
    if not apprun.is_file():
        raise SystemExit(f"Expected pre-extracted AppRun missing at {apprun}")
    os.chmod(apprun, 0o755)


def _extract_tar_gz(archive: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_resolved = dest_dir.resolve()
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf.getmembers():
            rel = member.name.lstrip("./")
            if not rel:
                continue
            target = (dest_resolved / rel).resolve()
            if not str(target).startswith(str(dest_resolved) + os.sep) and target != dest_resolved:
                raise SystemExit(f"Unsafe tar member: {member.name}")
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is not None:
                    with src, target.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    os.chmod(target, member.mode & 0o777 or 0o644)


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=repo_root / "artifacts.lock.json")
    parser.add_argument("--stage", type=Path, default=repo_root / "stage")
    parser.add_argument("--arch", choices=("x86_64", "aarch64"), default=None)
    args = parser.parse_args(argv)

    arch = args.arch or _detect_arch()
    lock = json.loads(args.lock.read_text(encoding="utf-8"))
    bin_dir = args.stage / "bin"
    py_dir = args.stage / "py_modules"
    bin_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="hyperled-desktop-dl-") as tmp:
        tmp_dir = Path(tmp)

        h = lock["hyperhdr"]
        h_base = f"https://github.com/{h['repo']}/releases/download/{h['version']}"
        h_appdir = h["artifacts"][arch]["appdir_tar_zst"]
        h_common = h["artifacts"]["common"]

        appdir_tar = tmp_dir / h_appdir["filename"]
        _download_verified(f"{h_base}/{h_appdir['filename']}", h_appdir["sha256"], appdir_tar)
        _extract_tar_zst(appdir_tar, bin_dir / "HyperHDR-custom")

        _download_verified(
            f"{h_base}/{h_common['license']['filename']}",
            h_common["license"]["sha256"],
            bin_dir / "LICENSE-HyperHDR",
            0o644,
        )
        _download_verified(
            f"{h_base}/{h_common['third_party_licenses']['filename']}",
            h_common["third_party_licenses"]["sha256"],
            bin_dir / "3RD_PARTY_LICENSES-HyperHDR",
            0o644,
        )

        b = lock["bridge"]
        b_base = f"https://github.com/{b['repo']}/releases/download/{b['version']}"
        b_full = b["artifacts"][arch]["full"]
        _download_verified(
            f"{b_base}/{b_full['filename']}",
            b_full["sha256"],
            bin_dir / "hyperled-bridge",
            0o755,
        )

        c = lock["core"]
        c_base = f"https://github.com/{c['repo']}/releases/download/{c['version']}"
        c_py = c["artifacts"]["python"]
        core_tar = tmp_dir / c_py["filename"]
        _download_verified(f"{c_base}/{c_py['filename']}", c_py["sha256"], core_tar)
        _extract_tar_gz(core_tar, py_dir)

    shutil.copy2(repo_root / "package.json", args.stage / "package.json")
    shutil.copy2(repo_root / "LICENSE", args.stage / "LICENSE")
    print(f"[fetch] Staged HyperLED-desktop ({arch}) -> {args.stage}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
