from __future__ import annotations

import argparse
from pathlib import Path

from ..core.io import write_json
from ..core.paths import DEFAULT_RESEARCH_DB
from ..research.experiment import execute, external_calls, inspect, load_plan
from ..research.providers import wind_status
from ..sdk import PluginContext


def add_research_parsers(subparsers: argparse._SubParsersAction) -> None:
    agent = subparsers.add_parser("agent", help="Run and resume research experiments")
    commands = agent.add_subparsers(dest="action", required=True)
    run = commands.add_parser("run", help="Start an experiment from a JSON plan")
    run.add_argument("plan", type=Path)
    run.add_argument("--dry-run", action="store_true", help="Inspect steps without running them")
    resume = commands.add_parser("resume", help="Continue a saved experiment")
    resume.add_argument("experiment")
    resume.add_argument("--resolve", type=Path, help="Recovered response for an interrupted external call")
    for parser in (run, resume):
        parser.add_argument("--steps", type=int, help="Pause after this many steps")
    status = commands.add_parser("status", help="Inspect a saved experiment")
    status.add_argument("experiment")
    listing = commands.add_parser("list", help="List experiments")

    evidence = subparsers.add_parser("evidence", help="Read evidence and check Wind availability")
    actions = evidence.add_subparsers(dest="action", required=True)
    wind = actions.add_parser("wind-status", help="Check for Node and the Wind skill")
    wind.add_argument("--output")
    get = actions.add_parser("get", help="Read a saved node result")
    get.add_argument("experiment")
    get.add_argument("step")
    for parser in (run, resume, status, listing, get):
        parser.add_argument("--db", type=Path, default=DEFAULT_RESEARCH_DB)
        parser.add_argument("--output", help="Write JSON result to file")


def handle_research(args: argparse.Namespace) -> int:
    if args.action == "wind-status":
        result = {"ok": True, **wind_status()}
    elif args.action in {"get", "status", "list"}:
        result = inspect(args.db, getattr(args, "experiment", None), getattr(args, "step", None))
    else:
        context = PluginContext(registry_path=args.registry, cookies_path=args.cookies)
        if args.action == "run":
            plan = load_plan(args.plan)
            if args.dry_run:
                calls = external_calls(plan)
                result = {
                    "ok": calls <= plan.get("max_calls", 0),
                    "dry_run": True,
                    "id": plan["id"],
                    "steps": [step["id"] for step in plan["steps"]],
                    "external_calls": calls,
                    "max_calls": plan.get("max_calls", 0),
                }
            else:
                result = execute(args.db, plan["id"], context, plan=plan, steps=args.steps)
        else:
            result = execute(args.db, args.experiment, context, steps=args.steps, resolution=args.resolve)
    write_json(result, args.output)
    return 0 if result["ok"] else 1
