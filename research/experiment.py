from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from ..core.io import read_json_file
from ..core.sqlite import readonly_connection, writer_lock
from ..sdk import PluginContext
from ..sqlitesimu.db import SqliteStore
from ..sqlitesimu.gateway import WqbApiGateway
from ..sqlitesimu.manifest import parse_manifest
from ..sqlitesimu.payload import canonical_json
from ..sqlitesimu.runtime import SqliteSimuRuntime
from .optimize import optimize
from .providers import call_model, call_wind, model_route, normalize_wind, wind_status

_REQUIRED = {
    "import": ("file", "source"),
    "wind": ("server_type", "tool_name", "params"),
    "model": ("route", "prompt"),
    "optimize": ("input", "decays"),
    "enqueue": ("input", "database"),
    "simulate": ("input",),
}


def external_calls(plan: dict) -> int:
    return sum(step["kind"] in {"wind", "model"} for step in plan["steps"])


def load_plan(path: Path) -> dict:
    plan = read_json_file(str(path))
    if not isinstance(plan, dict) or not isinstance(plan.get("id"), str) or not plan["id"].strip():
        raise ValueError("A plan needs a nonempty string id")
    if not isinstance(plan.get("steps"), list) or not plan["steps"]:
        raise ValueError("A plan needs an id and an ordered list of steps")
    nodes = {}
    for step in plan["steps"]:
        if not isinstance(step, dict) or not isinstance(step.get("id"), str):
            raise TypeError("Each step needs a string id and a kind")
        kind = step.get("kind")
        if not step["id"].strip() or step["id"] in nodes or kind not in _REQUIRED:
            raise ValueError(f"Invalid step or duplicate ID: {step.get('id')}")
        for key in _REQUIRED[kind]:
            if key not in step or step[key] in (None, ""):
                raise ValueError(f"{step['id']} requires {key}")
        if kind == "model" and "input" in step:
            raise ValueError("Model steps take an inputs array")
        inputs = step.get("inputs", [])
        if "input" in step:
            inputs = [step["input"]]
        if not isinstance(inputs, list) or any(name not in nodes for name in inputs):
            raise ValueError(f"{step['id']} must reference earlier steps")
        if kind == "wind" and not isinstance(step["params"], dict):
            raise ValueError("Wind params must be a JSON object")
        if kind == "simulate":
            parent = nodes[step["input"]]
            if parent["kind"] == "enqueue":
                if "database" in step:
                    raise ValueError("A simulation of an enqueued run inherits its database")
            elif not step.get("database"):
                raise ValueError("A simulation of candidates requires a database")
        if kind == "optimize":
            decays = step["decays"]
            if not isinstance(decays, list) or not decays or any(type(d) is not int or d < 0 for d in decays):
                raise ValueError("decays must be nonnegative integers")
            if type(step.get("limit", 10)) is not int or step.get("limit", 10) < 1:
                raise ValueError("limit must be positive")
        for field in ("file", "database"):
            if field in step:
                step[field] = str((path.parent / step[field]).resolve())
        nodes[step["id"]] = step
    budget = plan.get("max_calls", 0)
    if type(budget) is not int or budget < 0:
        raise ValueError("max_calls must be a nonnegative integer")
    return plan


def _result(conn: sqlite3.Connection, run: str, step: str) -> dict:
    row = conn.execute("SELECT result FROM research_steps WHERE run=? AND name=?", (run, step)).fetchone()
    if not row or not row["result"]:
        raise ValueError(f"No completed result for {run}/{step}")
    return json.loads(row["result"])


def _summary(conn: sqlite3.Connection, run: str) -> dict:
    row = conn.execute("SELECT plan FROM research_runs WHERE id=?", (run,)).fetchone()
    if not row:
        raise ValueError(f"Unknown experiment {run}")
    plan = json.loads(row["plan"])
    steps = [
        dict(item)
        for item in conn.execute(
            "SELECT name, kind, state, updated FROM research_steps WHERE run=? ORDER BY rowid", (run,)
        )
    ]
    done = sum(step["state"] == "done" for step in steps)
    calls = sum(step["kind"] in {"model", "wind"} for step in steps)
    state = "complete" if done == len(plan["steps"]) else "paused"
    if steps and steps[-1]["state"] == "outcome_unknown":
        state = "outcome_unknown"
    return {
        "ok": state != "outcome_unknown",
        "id": run,
        "state": state,
        "steps": steps,
        "remaining": len(plan["steps"]) - done,
        "calls": calls,
        "max_calls": plan.get("max_calls", 0),
    }


def inspect(db: Path, run: str | None = None, step: str | None = None) -> dict:
    if not db.is_file() and run is None:
        return {"ok": True, "experiments": []}
    with closing(readonly_connection(db)) as conn:
        if run is None:
            rows = conn.execute("SELECT id FROM research_runs ORDER BY rowid DESC")
            return {"ok": True, "experiments": [_summary(conn, row[0]) for row in rows]}
        if step:
            return {"ok": True, "id": run, "step": step, "result": _result(conn, run, step)}
        return _summary(conn, run)


def _batch(step: dict, data: dict, run: str, context: PluginContext) -> dict:
    if data.get("candidates") == [] or data.get("skipped") == "no_candidates":
        return {"skipped": "no_candidates", "results": [], "experiments": []}
    if "database" not in step:
        batch_id = data["run_id"]
        store = SqliteStore(data["database"])
    else:
        candidates = data.get("candidates")
        batch_id = "agent_" + uuid5(NAMESPACE_URL, canonical_json([run, step["id"], candidates])).hex
        manifest = parse_manifest({"run": {"id": batch_id, "name": run}, "candidates": candidates})
        store = SqliteStore(step["database"])
        store.initialize()
        with store.connect() as conn:
            existing = conn.execute("SELECT 1 FROM runs WHERE id=?", (batch_id,)).fetchone()
        if not existing:
            store.enqueue(manifest)
        if step["kind"] == "enqueue":
            return {"run_id": batch_id, "database": step["database"]}
    summary = store.run_summary(batch_id)
    if summary["state"] in {"QUEUED", "RUNNING"}:
        runtime = SqliteSimuRuntime(store, WqbApiGateway(context))
        summary = runtime.run(batch_id)
    if summary["state"] not in {"COMPLETED", "COMPLETED_WITH_ERRORS"}:
        raise RuntimeError(f"Batch {batch_id} is {summary['state']}")
    return {
        "run": summary,
        "results": store.analysis_results(batch_id),
        "experiments": store.experiment_results(batch_id),
    }


def _save(conn: sqlite3.Connection, run: str, step: dict, result: dict | None) -> None:
    state = "done" if result is not None else "outcome_unknown"
    payload = canonical_json(result) if result is not None else None
    with conn:
        conn.execute(
            """
            INSERT INTO research_steps VALUES (?,?,?,?,?,?)
            ON CONFLICT(run,name) DO UPDATE SET state=excluded.state, result=excluded.result, updated=excluded.updated
        """,
            (run, step["id"], step["kind"], state, payload, datetime.now(timezone.utc).isoformat()),
        )


def _execute(conn: sqlite3.Connection, plan: dict, step: dict, context: PluginContext) -> dict:
    kind = step["kind"]
    run = plan["id"]
    if kind == "import":
        return {"source": step["source"], "as_of": step.get("as_of"), "data": read_json_file(step["file"])}
    if kind in {"optimize", "enqueue", "simulate"}:
        data = _result(conn, run, step["input"])
        if "text" in data:
            data = json.loads(data["text"])
        elif "source" in data:
            data = data["data"]
        if isinstance(data, list) and kind != "optimize":
            data = {"candidates": data}
        if kind == "optimize":
            return optimize(data, step)
        return _batch(step, data, run, context)
    if _summary(conn, run)["calls"] >= plan.get("max_calls", 0):
        raise ValueError("External call budget exhausted")
    # Persist the reservation before crossing the network. Resume cannot spend it again.
    if kind == "wind":
        runtime = wind_status()
        if not runtime["available"]:
            raise ValueError("Configure WIND_MCP_SKILL_DIR and install Node.js")
        _save(conn, run, step, None)
        return call_wind(step, runtime)
    route = model_route(step["route"])
    inputs = {name: _result(conn, run, name) for name in step.get("inputs", [])}
    _save(conn, run, step, None)
    return call_model(step, route, inputs)


def execute(
    db: Path,
    run: str,
    context: PluginContext,
    *,
    plan: dict | None = None,
    steps: int | None = None,
    resolution: Path | None = None,
) -> dict:
    if steps is not None and steps < 1:
        raise ValueError("--steps must be positive")
    if plan is not None and external_calls(plan) > plan.get("max_calls", 0):
        raise ValueError("Plan exceeds max_calls. Adjust the plan before starting")
    if plan is None and not db.is_file():
        raise ValueError(f"Experiment database not found: {db}")
    with writer_lock(db, owner="agent"), closing(sqlite3.connect(db)) as conn:
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS research_runs (id TEXT PRIMARY KEY, plan TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS research_steps (
                run TEXT, name TEXT, kind TEXT, state TEXT, result TEXT, updated TEXT, PRIMARY KEY(run,name)
            );
        """)
        if plan is not None:
            if conn.execute("SELECT 1 FROM research_runs WHERE id=?", (run,)).fetchone():
                raise ValueError(f"Experiment already exists. Use wqb agent resume {run}")
            with conn:
                conn.execute("INSERT INTO research_runs VALUES (?,?)", (run, canonical_json(plan)))
        status = _summary(conn, run)
        if plan is None:
            plan = json.loads(conn.execute("SELECT plan FROM research_runs WHERE id=?", (run,)).fetchone()[0])
        if resolution and status["state"] != "outcome_unknown":
            raise ValueError("Only an unresolved external call accepts --resolve")
        start = len(plan["steps"]) - status["remaining"]
        for step in plan["steps"][start:][:steps]:
            if status["state"] == "outcome_unknown":
                if not resolution:
                    return status
                result = read_json_file(str(resolution))
                if step["kind"] == "wind":
                    result = normalize_wind(step, result)
                elif not isinstance(result.get("text"), str):
                    raise ValueError("Supply the recovered model response with a text field")
                status["state"] = "paused"
            else:
                result = _execute(conn, plan, step, context)
            _save(conn, run, step, result)
        return _summary(conn, run)
