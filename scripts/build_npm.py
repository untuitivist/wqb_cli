"""Bundle a release wheel and its dependencies for users with only Node.js on Windows."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from zipfile import ZipFile

from packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]
PYTHON_URL = "https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip"
PYTHON_SHA256 = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"


def build(wheel: Path, embedded: Path | None, dependencies: Path | None) -> None:
    if sys.platform != "win32" or sys.version_info[:2] != (3, 13) or sys.maxsize < 2**32:
        raise SystemExit("Build with 64-bit CPython 3.13 on Windows.")
    npm = shutil.which("npm.cmd")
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
        for name in ("npm/package.json", "npm/wqb.js", "LICENSE"):
            shutil.copy(ROOT / name, package)
        if embedded is None:
            embedded = Path(temp) / "python.zip"
            urllib.request.urlretrieve(PYTHON_URL, embedded)
        if hashlib.sha256(embedded.read_bytes()).hexdigest() != PYTHON_SHA256:
            raise ValueError("Python archive does not match the pinned Windows runtime")
        runtime = package / "runtime"
        with ZipFile(embedded) as archive:
            archive.extractall(runtime)
        (runtime / "python313._pth").write_text("python313.zip\n.\npackages\n", encoding="ascii")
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
                archive.extractall(runtime / "packages")
        subprocess.run(
            [
                runtime / "python.exe",
                "-B",
                "-c",
                "import pandas, msgpack, keyring, wqb_cli; print(wqb_cli.__version__)",
            ],
            check=True,
        )
        subprocess.run(
            [npm, "pack", "--silent", "--pack-destination", str(wheel.parent)], cwd=package, check=True
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--embedded", type=Path, help="Cached Python embeddable ZIP")
    parser.add_argument("--dependencies", type=Path, help="Directory of offline dependency wheels")
    args = parser.parse_args()
    build(args.wheel, args.embedded, args.dependencies)
