"""Stable entry point for the npm command and its scheduled forum worker."""
import json
import os
from pathlib import Path
import runpy
import sys


root = Path(__file__).resolve().parent
os.environ["WQB_NPM_ROOT"] = str(root)
os.environ["WQB_INSTALLER"] = "npm"
os.environ.pop("WQB_ACTIVE_VERSION", None)
releases = root / ".releases"
state = releases / "state.json"
module = sys.argv.pop(1)
if module == "--probe":
    tag = sys.argv.pop(1)
    module = "wqb_cli"
else:
    tag = json.loads(state.read_text(encoding="utf-8"))["current"] if state.exists() else "bundled"

if tag != "bundled":
    directory = releases / tag
    if not (directory / "wqb_cli/__init__.py").is_file():
        raise SystemExit(f"Missing wqb-cli installation for {tag}")
    # Keep upgrade and schedule controls reachable on older wheels.
    sync = module == "wqb_cli.core.community_auto_sync" or sys.argv[1:3] == ["community", "auto-sync"]
    if sys.argv[1:2] == ["upgrade"] and not (directory / "wqb_cli/core/deployment.py").is_file():
        os.environ["WQB_ACTIVE_VERSION"] = tag.removeprefix("v")
    elif not sync or (directory / "wqb_cli/core/community_auto_sync.py").is_file():
        sys.path.insert(0, str(directory))

runpy.run_module(module, run_name="__main__", alter_sys=True)
