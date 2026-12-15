"""Build the native x64 npm tarball on Windows or Linux."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from zipfile import ZipFile

from packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]
RUNTIMES = {
    "win32": (
        "https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip",
        "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38",
    ),
    "linux": (
        "https://github.com/astral-sh/python-build-standalone/releases/download/20261211/"
        "cpython-3.13.18%2B20261211-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz",
        "611aa9224aa2888f72cb561e68938a16fd6fdfef92a2bbdaee439adf54b61dca",
    ),
}


def unpack_runtime(embedded: Path | None, runtime: Path) -> tuple[Path, Path]:
    url, digest = RUNTIMES[sys.platform]
    if embedded is None:
        embedded = runtime.parent.parent / "python-archive"
        urllib.request.urlretrieve(url, embedded)
    if hashlib.sha256(embedded.read_bytes()).hexdigest() != digest:
        raise ValueError("Python archive does not match the pinned runtime")
    if sys.platform == "win32":
        with ZipFile(embedded) as archive:
            archive.extractall(runtime)
        (runtime / "python313._pth").write_text("python313.zip\n.\npackages\n", encoding="ascii")
        return runtime / "python.exe", runtime / "packages"

    # npm omits symlinks. Use the versioned executable and its standard library directly.
    source = runtime.parent.parent / "python"
    with tarfile.open(embedded) as archive:
        archive.extractall(source.parent, filter="data")
    executable = runtime / "bin/python3.13"
    executable.parent.mkdir(parents=True)
    shutil.copy2(source / "bin/python3.13", executable)
    stdlib = runtime / "lib/python3.13"
    shutil.copytree(source / "lib/python3.13", stdlib, ignore=shutil.ignore_patterns("site-packages", "__pycache__"))
    return executable, stdlib / "site-packages"


def build(wheel: Path, embedded: Path | None, dependencies: Path | None) -> None:
    if (
        sys.platform not in RUNTIMES
        or platform.machine().lower() not in {"amd64", "x86_64"}
        or sys.version_info[:2] != (3, 13)
        or sys.maxsize < 2**32
    ):
        raise SystemExit("Build with x64 CPython 3.13 on Windows or Linux.")
    npm = shutil.which("npm.cmd" if sys.platform == "win32" else "npm")
    if not npm:
        raise SystemExit("Install npm to build the Windows package.")
    wheel = wheel.resolve(strict=True)
    manifest = json.loads((ROOT / "npm/package.json").read_text(encoding="utf-8"))
    version = Version(manifest["version"])
    if wheel.name != f"wqb_cli-{version}-py3-none-any.whl":
        raise ValueError("Use the release wheel matching npm/package.json")
    with tempfile.TemporaryDirectory(prefix="wqb-npm-") as temp:
        package = Path(temp) / "package"
        package.mkdir()
        for name in ("npm/wqb.js", "npm/launch.py", "LICENSE"):
            shutil.copy(ROOT / name, package)
        manifest["os"] = [sys.platform]
        if sys.platform == "linux":
            manifest["libc"] = ["glibc"]
        (package / "package.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        python, packages = unpack_runtime(embedded, package / "runtime")
        wheels = Path(temp) / "wheels"
        download = [
            sys.executable,
            "-m",
            "pip",
            "download",
            "--only-binary=:all:",
            "--dest",
            str(wheels),
            str(wheel),
        ]
        if dependencies:
            download.extend(["--no-index", "--find-links", str(dependencies.resolve())])
        subprocess.run(download, check=True)
        # The embedded runtime imports directly from packages. pip-generated
        # launchers and direct_url.json would point at the build machine.
        for artifact in wheels.glob("*.whl"):
            with ZipFile(artifact) as archive:
                if any(name.split("/")[0].endswith(".data") for name in archive.namelist()):
                    raise ValueError(f"{artifact.name} needs installation outside site-packages")
                archive.extractall(packages)
        subprocess.run(
            [
                python,
                "-I",
                "-B",
                "-c",
                "import pandas, msgpack, keyring, wqb_cli.core.deployment; print(wqb_cli.__version__)",
            ],
            check=True,
        )
        subprocess.run([npm, "pack", "--silent", "--pack-destination", temp], cwd=package, check=True)
        name = f'{manifest["name"]}-{manifest["version"]}'
        target = wheel.parent / f"{name}-{sys.platform}-x64.tgz"
        shutil.move(Path(temp) / f"{name}.tgz", target)
        print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--embedded", type=Path, help="Cached Python runtime archive for this platform")
    parser.add_argument("--dependencies", type=Path, help="Directory of offline dependency wheels")
    args = parser.parse_args()
    build(args.wheel, args.embedded, args.dependencies)
