"""Release Kit activation hooks for bundled and pip-installed wqb-cli."""
from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import sys
from importlib import import_module, metadata
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from . import upgrade


def _load_release_kit():
    # Release Kit 0.1 imports its sibling as a top-level script module.
    package = "..third-parties.release-kit"
    previous = sys.modules.get("distribution")
    sys.modules["distribution"] = import_module(f"{package}.distribution", __package__)
    try:
        return import_module(f"{package}.releasekit", __package__)
    finally:
        if previous is None:
            del sys.modules["distribution"]
        else:
            sys.modules["distribution"] = previous


kit = _load_release_kit()


def _snapshot(wheel: Path, version: str) -> None:
    """Rebuild the first rollback wheel from pip's installed package inventory."""
    distribution = metadata.distribution("wqb-cli")
    info = f"wqb_cli-{version}.dist-info"
    record = io.StringIO()
    rows = csv.writer(record)
    with ZipFile(wheel, "w", ZIP_DEFLATED) as archive:
        for entry in distribution.files or ():
            name = entry.as_posix()
            if entry.parts[0] not in ("wqb_cli", info) or "__pycache__" in entry.parts:
                continue
            if entry.parts[0] == info and entry.name in {"RECORD", "INSTALLER", "REQUESTED", "direct_url.json"}:
                continue
            archive.write(distribution.locate_file(entry), name)
            rows.writerow([name, "", ""])
        rows.writerow([f"{info}/RECORD", "", ""])
        archive.writestr(f"{info}/RECORD", record.getvalue())
    upgrade._wheel_requirements(wheel, version)


class Deployment(kit.Updater):
    """Use Python activation hooks so pip receipts stay available to the CLI."""

    def __init__(self):
        self.npm = os.environ.get("WQB_INSTALLER") == "npm"
        if self.npm:
            self.base = Path(os.environ["WQB_NPM_ROOT"])
            self.root = self.base / ".releases"
        else:
            self.base = Path(__file__).resolve().parents[2]
            self.root = self.base / ".wqb-releases"
        self.state = self.root / "state.json"
        self.cfg = {}
        self.installer = None
        self.receipt = {}

    def status(self):
        state = super().status()
        if self.npm:
            state["current"] = state["current"] or "bundled"
        elif not state["pending"]:
            # A manual pip install can replace the CLI outside the deployment journal.
            current = state["current"]
            installed = metadata.version("wqb-cli") if current else upgrade.__version__
            if not current or self.version(current) != installed:
                state.update(current=f"installed-{installed}", previous=None)
        return state

    def version(self, tag: str) -> str:
        if self.npm and tag == "bundled":
            return json.loads((self.base / "package.json").read_text(encoding="utf-8"))["version"]
        return upgrade.release_version(tag.removeprefix("installed-"))

    def _wheel(self, tag: str) -> Path:
        return self.root / tag / f"wqb_cli-{self.version(tag)}-py3-none-any.whl"

    def activate(self, tag):
        version = self.version(tag)
        if self.npm:
            command = [sys.executable, "-I", "-B", "-X", "utf8", str(self.base / "launch.py"),
                       "--probe", tag, "--version"]
            probe = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=30)
            if probe.returncode or probe.stdout.strip() != f"wqb {version}":
                raise RuntimeError(f"Cannot start wqb {version}: {probe.stderr or probe.stdout}")
            self.receipt = {"verification": {"runtime": version}}
        else:
            wheel = self._wheel(tag)
            digest = (wheel.parent / ".release-digest").read_text(encoding="ascii")
            if kit.file_digest(wheel) != digest:
                raise ValueError("Saved wheel SHA-256 mismatch")
            upgrade._wheel_requirements(wheel, version)
            self.receipt = upgrade._install(wheel, version)

    def _install_pip(self, wheel: Path, tag: str, digest: str) -> dict:
        # pip needs the original wheel, while npm imports an extracted directory.
        with kit.exclusive(self.root / "deploy.lock"):
            self.recover(self.status())
            state = self.status()
            current = state["current"]
            if self.version(current) != upgrade.__version__:
                raise upgrade.UpgradeError("installation_changed", "The installation changed. Run wqb upgrade again.")
            if current.startswith("installed-") and not state["previous"]:
                baseline = self._wheel(current)
                baseline.parent.mkdir(exist_ok=True)
                _snapshot(baseline, self.version(current))
                checksum = kit.file_digest(baseline)
                (baseline.parent / ".release-digest").write_text(checksum, encoding="ascii")
            target = self._wheel(tag)
            target.parent.mkdir(exist_ok=True)
            marker = target.parent / ".release-digest"
            if marker.exists() and marker.read_text(encoding="ascii") != digest:
                raise ValueError("Version already exists with different contents")
            staged = target.with_suffix(".tmp")
            staged.write_bytes(wheel.read_bytes())
            staged.replace(target)
            marker.write_text(digest, encoding="ascii")
            self.switch(state, tag)
            return self.status()

    def apply(self, version: str, wheel: Path | None, digest: str | None) -> dict:
        self.root.mkdir(exist_ok=True)
        state = self.status()
        try:
            if wheel is None:
                if not state["previous"] or self.version(state["previous"]) != version:
                    raise upgrade.UpgradeError("no_previous_version", "No matching previous installation is available")
                result = self.run("rollback")
            else:
                # Both spellings are valid Kit tags. A reinstall needs a different slot.
                tag = version if state["current"] == "v" + version else "v" + version
                if self.npm:
                    result = self.run("install", wheel, tag, digest)
                else:
                    result = self._install_pip(wheel, tag, digest)
        except (ValueError, RuntimeError) as error:
            cause = error.__cause__
            if isinstance(cause, upgrade.UpgradeError):
                raise upgrade.UpgradeError(cause.reason, str(error), deployment=self.status(), **cause.evidence) from error
            raise upgrade.UpgradeError("deployment_failed", str(error), deployment=self.status()) from error
        return {**self.receipt, "deployment": result}
