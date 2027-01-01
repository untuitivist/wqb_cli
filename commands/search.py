from __future__ import annotations

import argparse

import requests

from ..core.auth import session_from_cookies
from ..core.client import WqbClient
from ..core.io import parse_key_values, write_json
from ..core.registry import EndpointRegistry


def add_search_parser(subparsers: argparse._SubParsersAction) -> None:
    search = subparsers.add_parser("search", help="Search BRAIN online. Use 'find' for local CLI commands")
    search.add_argument("query", help="Search query")
    search.add_argument("--type", help="Result type, e.g. message, reference or tutorialpage")
    search.add_argument("--limit", help="Page size")
    search.add_argument("--offset", help="Result offset")
    search.add_argument("--param", action="append", help="Extra query parameter KEY=VALUE")
    search.add_argument("--dry-run", action="store_true", help="Preview the query offline")
    search.add_argument("--output", help="Write JSON result to file")


def handle_search(args: argparse.Namespace, registry: EndpointRegistry) -> int:
    endpoint = registry.get("/search")
    client = WqbClient(registry, requests.Session() if args.dry_run else session_from_cookies(args.cookies))
    params = parse_key_values(args.param)
    params["query"] = args.query
    for key in ("type", "limit", "offset"):
        if getattr(args, key) is not None:
            params[key] = getattr(args, key)
    prepared = client.prepare(endpoint, "GET", params=params)
    if args.dry_run:
        write_json({"ok": True, "dry_run": True, "request": vars(prepared)}, args.output)
        return 0
    result = client.call(prepared)
    write_json(result, args.output)
    return 0 if result.get("ok") else 1
