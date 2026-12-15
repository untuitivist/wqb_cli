"""Persist one forum schedule per user and run a single overdue sync on wake."""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from datetime import datetime, timedelta
from pathlib import Path

from .community_scheduler import scheduler
from .sqlite import writer_lock

STATE = Path.home() / ".wqb" / "community-auto-sync.json"


def _read() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def _save(plan: dict) -> None:
    temporary = STATE.with_suffix(".tmp")
    temporary.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(STATE)


def _local_time(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp).astimezone().isoformat(timespec="seconds")


def _next_run(plan: dict, now: float) -> int:
    if plan.get("at"):
        hour, minute = map(int, plan["at"].split(":"))
        local = datetime.fromtimestamp(now)
        target = local.replace(hour=hour, minute=minute, second=0, microsecond=0, fold=0)
        if target.timestamp() <= now:
            target += timedelta(days=1)
        return int(target.timestamp())
    period = plan["minutes"] * 60
    anchor = plan.get("due", int(now))
    return anchor + ((int(now) - anchor) // period + 1) * period


def _plan(args: argparse.Namespace) -> dict:
    from .paths import LOCAL_ROOT, community_database

    if args.topic is not None and not args.topic.isdecimal():
        raise ValueError("--topic must be a numeric forum section ID")
    if args.at is not None:
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", args.at):
            raise ValueError("--at requires a local time from 00:00 to 23:59")
        plan = {"at": args.at}
    else:
        interval = args.interval if args.interval is not None else "24h"
        match = re.fullmatch(r"([1-9][0-9]*)([mhd])", interval)
        if not match:
            raise ValueError("--interval requires a positive duration such as 30m, 6h or 2d")
        minutes = int(match[1]) * {"m": 1, "h": 60, "d": 1440}[match[2]]
        if minutes > 31 * 1440:
            raise ValueError("The maximum Task Scheduler interval is 31 days")
        plan = {"interval": interval, "minutes": minutes}
    plan.update(
        due=_next_run(plan, time.time()), home=str(LOCAL_ROOT) if os.environ.get("WQB_HOME") else None,
        topic=args.topic, unattended=args.unattended,
        sqlite=str(community_database(args.sqlite_path).resolve()),
    )
    for name in ("config_path", "cookies", "registry"):
        value = getattr(args, name)
        plan[name] = str(Path(value).resolve()) if value else None
    return plan


def manage_schedule(args: argparse.Namespace) -> dict:
    action = args.auto_action
    if action in {"enable", "on"}:
        plan = _plan(args)
        with writer_lock(STATE, owner="auto-sync schedule"):
            previous = _read()
            _save(plan)
            try:
                if not scheduler("enable", plan):
                    raise RuntimeError("The forum sync task is disabled")
            except Exception:
                if previous:
                    _save(previous)
                else:
                    STATE.unlink(missing_ok=True)
                raise
        enabled = True
    elif action in {"disable", "off"}:
        with writer_lock(STATE, owner="auto-sync schedule"):
            scheduler("disable", {})
            STATE.unlink(missing_ok=True)
        return {"ok": True, "enabled": False}
    else:
        plan = _read()
        enabled = bool(plan) and scheduler("status", plan)
    result = {"ok": True, "enabled": enabled}
    if plan:
        for key in ("interval", "at", "topic", "sqlite", "unattended", "last_run"):
            if key in plan:
                result[key] = plan[key]
        result["next_run"] = _local_time(plan["due"]) if enabled else None
        result["log"] = str(STATE.with_suffix(".log"))
    return result


def _sync(plan: dict, emit) -> dict:
    # Restore the npm launcher's data and authentication root before importing paths.
    if plan["home"]:
        os.environ["WQB_HOME"] = plan["home"]
    else:
        os.environ.pop("WQB_HOME", None)
    from .community_client import CommunityClient
    from .community_sync import sync_storage
    from .registry import EndpointRegistry

    client = CommunityClient(
        cookies_path=plan["cookies"], config_path=plan["config_path"],
        brain_registry=EndpointRegistry.load(plan["registry"]),
    )
    return sync_storage(Path(plan["sqlite"]), client, topic_id=plan["topic"], emit=emit)


def run_due() -> int:
    plan = _read()
    started = time.time()
    if not plan or started < plan["due"]:
        return 0
    with STATE.with_suffix(".log").open("w", encoding="utf-8") as log:
        def emit(event: dict) -> None:
            print(json.dumps(event, ensure_ascii=False), file=log, flush=True)

        emit({"started_at": _local_time(started), "sqlite": plan["sqlite"], "topic": plan["topic"]})
        try:
            result = _sync(plan, emit)
        except Exception as exc:
            result = {"ok": False, "error_type": type(exc).__name__, "detail": str(exc)}
        finished = time.time()
        result.update(started_at=_local_time(started), finished_at=_local_time(finished))
        emit(result)
    with writer_lock(STATE, owner="auto-sync schedule"):
        # A user may have replaced or disabled the schedule during a long sync.
        if _read() == plan:
            plan.update(due=_next_run(plan, finished), last_run=result)
            _save(plan)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(run_due())
