from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import requests

from ..core.config_store import load_config


def wind_status() -> dict:
    default = Path.home() / ".agents" / "skills" / "wind-mcp-skill"
    root = Path(os.getenv("WIND_MCP_SKILL_DIR") or default).expanduser().resolve()
    script = root / "scripts" / "cli.mjs"
    node = shutil.which("node")
    return {"available": bool(node and script.is_file()), "node": node, "script": str(script)}


def normalize_wind(step: dict, response: dict) -> dict:
    if response.get("ok") is False or response.get("isError") or response.get("error"):
        raise ValueError("Wind returned a provider error")
    metadata = response.get("cli_meta") or {}
    for key in ("server_type", "tool_name"):
        if metadata.get(key) not in (None, step[key]):
            raise ValueError(f"Wind {key} does not match the request")
    parts = []
    for item in response.get("content", []):
        text = item.get("text")
        if isinstance(text, str):
            try:
                parts.append(json.loads(text))
            except json.JSONDecodeError:
                parts.append(text)
    return {
        "source": "wind",
        "server_type": step["server_type"],
        "tool_name": step["tool_name"],
        "params": step["params"],
        "as_of": step.get("as_of"),
        "metadata": metadata,
        "data": parts or response,
        "raw": response,
    }


def call_wind(step: dict, runtime: dict) -> dict:
    script = Path(runtime["script"])
    root = script.parents[1]
    with tempfile.TemporaryDirectory(dir=script.parent) as folder:
        request = Path(folder) / "request.json"
        request.write_text(json.dumps(step["params"], ensure_ascii=False), encoding="utf-8")
        command = [
            runtime["node"],
            str(script),
            "call",
            step["server_type"],
            step["tool_name"],
            "@" + request.relative_to(root).as_posix(),
        ]
        result = subprocess.run(
            command, cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=120, check=False
        )
        if result.returncode:
            raise RuntimeError(f"Wind exited with code {result.returncode}")
        return normalize_wind(step, json.loads(result.stdout))


def model_route(name: str) -> dict:
    route = load_config().get("models", {}).get(name)
    if not route or not route.get("url") or not route.get("model"):
        raise ValueError(f"Configure models.{name} with url and model")
    if route.get("key_env") and not os.environ.get(route["key_env"]):
        raise ValueError(f"Missing environment variable {route['key_env']}")
    return route


def call_model(step: dict, route: dict, inputs: dict) -> dict:
    headers = {}
    if route.get("key_env"):
        headers["Authorization"] = "Bearer " + os.environ[route["key_env"]]
    messages = [{"role": "user", "content": step["prompt"]}]
    if inputs:
        messages.append({"role": "user", "content": json.dumps(inputs, ensure_ascii=False)})
    response = requests.post(
        route["url"],
        headers=headers,
        timeout=120,
        allow_redirects=False,
        json={"model": route["model"], "messages": messages},
    )
    if response.status_code != 200:
        raise RuntimeError(f"Model route {step['route']} returned HTTP {response.status_code}")
    body = response.json()
    return {
        "route": step["route"],
        "model": route["model"],
        "text": body["choices"][0]["message"]["content"],
        "usage": body.get("usage"),
    }
