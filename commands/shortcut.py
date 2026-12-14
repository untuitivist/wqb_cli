from __future__ import annotations

import argparse

from ..core.auth import session_from_cookies
from ..core.client import WqbClient
from ..core.io import read_json_file, write_json
from ..core.registry import EndpointRegistry
from .alpha import ALPHA_DETAIL_QUERIES, CORRELATION_PATHS, _call_waiting_alpha
from .simu import _create_and_wait_simulation


def add_shortcut_parser(subparsers: argparse._SubParsersAction) -> None:
    shortcut = subparsers.add_parser(
        "shortcut",
        aliases=["quick"],
        help="Shortcut commands for common agent tasks",
    )
    shortcut_sub = shortcut.add_subparsers(dest="shortcut_command", required=True)

    whoami = shortcut_sub.add_parser("whoami", help="Check current authentication session")
    whoami.add_argument("--output", help="Write JSON result to file")

    simulate = shortcut_sub.add_parser("simulate", help="Create a simulation and wait for completion")
    simulate.add_argument("--input", required=True, help="JSON simulation payload")
    simulate.add_argument("--max-wait-seconds", type=float, default=900.0, help="Maximum wait time for polling")
    simulate.add_argument("--output", help="Write JSON result to file")

    alpha = shortcut_sub.add_parser("alpha-report", help="Fetch alpha details, checks, correlations, and yearly stats")
    alpha.add_argument("alpha_id", help="Alpha id")
    alpha.add_argument("--max-wait-seconds", type=float, default=900.0, help="Maximum wait time for report subrequests")
    alpha.add_argument("--output", help="Write JSON result to file")

    data = shortcut_sub.add_parser("data-fields", help="Search data fields with common settings")
    data.add_argument("--dataset", help="Dataset id")
    data.add_argument("--search", help="Search query")
    data.add_argument("--instrument-type", default="EQUITY", help="Instrument type")
    data.add_argument("--region", default="USA", help="Region")
    data.add_argument("--delay", default="1", help="Delay")
    data.add_argument("--universe", default="TOP3000", help="Universe")
    data.add_argument("--limit", default="20", help="Result limit")
    data.add_argument("--output", help="Write JSON result to file")


def handle_shortcut(args: argparse.Namespace, registry: EndpointRegistry) -> int:
    client = WqbClient(registry, session_from_cookies(args.cookies))
    if args.shortcut_command == "whoami":
        result = client.call(client.prepare(registry.get("/authentication"), "GET"))
        write_json(result, args.output)
        return 0 if result.get("ok") else 1
    if args.shortcut_command == "simulate":
        payload = read_json_file(args.input)
        endpoint = registry.get("/simulations")
        prepared = client.prepare(endpoint, "POST", json_body=payload)
        result = _create_and_wait_simulation(client, registry, prepared, args.max_wait_seconds)
        write_json(result, args.output)
        return 0 if result.get("ok") else 1
    if args.shortcut_command == "alpha-report":
        path_vars = {"alpha_id": args.alpha_id}
        detail = client.prepare(registry.get("/alphas/{alpha_id}"), "GET", path_vars=path_vars)
        parts = {"alpha": client.call(detail)}
        queries = {
            "check": ALPHA_DETAIL_QUERIES["check"],
            "self_correlation": CORRELATION_PATHS["self"],
            "prod_correlation": CORRELATION_PATHS["prod"],
            "yearly_stats": ALPHA_DETAIL_QUERIES["yearly-stats"],
        }
        for name, path in queries.items():
            prepared = client.prepare(registry.get(path), "GET", path_vars=path_vars)
            parts[name] = _call_waiting_alpha(client, prepared, args.max_wait_seconds)
        result = {
            "ok": all(part.get("ok") for part in parts.values()),
            "alpha_id": args.alpha_id,
            **parts,
        }
        write_json(result, args.output)
        return 0 if result.get("ok") else 1
    if args.shortcut_command == "data-fields":
        params = {
            "instrumentType": args.instrument_type,
            "region": args.region,
            "delay": args.delay,
            "universe": args.universe,
            "limit": args.limit,
            "offset": "0",
        }
        if args.dataset:
            params["dataset.id"] = args.dataset
        if args.search:
            params["search"] = args.search
        prepared = client.prepare(registry.get("/data-fields"), "GET", params=params)
        result = client.call(prepared)
        write_json(result, args.output)
        return 0 if result.get("ok") else 1
    raise AssertionError(args.shortcut_command)
