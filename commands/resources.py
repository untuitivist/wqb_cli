"""Small platform operations that use the standard request and JSON envelope."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import requests

from ..core.auth import session_from_cookies
from ..core.client import WqbClient
from ..core.io import parse_key_values, read_json_file, write_json
from ..core.registry import EndpointRegistry


def add_resource(
    commands: argparse._SubParsersAction,
    name: str,
    route: str,
    description: str,
    *,
    query: tuple[str, ...] = (),
    body: bool = False,
    download: bool = False,
) -> argparse.ArgumentParser:
    method, path = route.split()
    parser = commands.add_parser(name, help=description, description=description)
    parser.set_defaults(resource_route=route, resource_query=query)
    for key in re.findall(r"{(\w+)}", path):
        if key == "user_id":
            parser.add_argument("--user-id", default="self", help="Defaults to self")
        else:
            parser.add_argument(key, help=key.replace("_", " "))
    for key in query:
        flag = re.sub(r"([A-Z])", r"-\1", key).lower()
        parser.add_argument("--" + flag, dest=key, help=f"Query parameter {key}")
    if method == "GET" or query:
        parser.add_argument("--param", action="append", help="Extra query parameter KEY=VALUE")
    if body:
        payload = parser.add_mutually_exclusive_group(required=True)
        payload.add_argument("--input", help="Path to a JSON request object")
        payload.add_argument("--json", help="Inline JSON request object")
    if download:
        parser.add_argument("--save-as", required=True, help="New file for the downloaded content")
    parser.add_argument("--dry-run", action="store_true", help="Preview the request offline")
    parser.add_argument("--output", help="Write the JSON receipt to a file")
    return parser


def handle_resource(args: argparse.Namespace, registry: EndpointRegistry) -> int:
    save_as = getattr(args, "save_as", None)
    if save_as and args.output and Path(save_as).resolve() == Path(args.output).resolve():
        # Never send the error receipt to the protected download target.
        write_json({"ok": False, "detail": "Choose separate files for the download and JSON receipt"})
        return 1
    method, path = args.resource_route.split()
    endpoint = registry.get(path)
    variables = {name: getattr(args, name) for name in endpoint.variables}
    for name, value in variables.items():
        if not value.strip() or value in {".", ".."} or re.search(r"[/\\?#%]", value):
            raise ValueError(f"Expected a single {name}")
    params = {key: getattr(args, key) for key in args.resource_query if getattr(args, key) is not None}
    params.update(parse_key_values(getattr(args, "param", None)))
    body = getattr(args, "fixed_body", None)
    if hasattr(args, "json"):
        body = json.loads(args.json) if args.json is not None else read_json_file(args.input)
        if not isinstance(body, dict):
            raise ValueError("Expected a JSON request object")
    if hasattr(args, "file"):
        if args.competition_id.lower() == "spc":
            raise ValueError("Use wqb competition spc create-submission for SPC prompts")
        if not Path(args.file).is_file():
            raise ValueError("Competition submission file not found")
        body = {"description": args.description}
    session = requests.Session() if args.dry_run else session_from_cookies(args.cookies)
    client = WqbClient(registry, session)
    prepared = client.prepare(
        endpoint, method, path_vars=variables, params=params, json_body=body,
        headers=getattr(args, "request_headers", None),
    )
    prepared.upload_file = getattr(args, "file", None)
    if args.dry_run:
        write_json({"ok": prepared.executable, "dry_run": True, "request": vars(prepared)}, args.output)
        return 0 if prepared.executable else 1
    result = client.call(prepared, auto_auth=not prepared.mutating, save_as=save_as)
    write_json(result, args.output)
    return 0 if result.get("ok") else 1


def add_tag_and_team_parsers(subparsers: argparse._SubParsersAction) -> None:
    tags = subparsers.add_parser("tag", help="Alpha lists, tag details and correlations")
    tag = tags.add_subparsers(dest="tag_command", required=True)
    add_resource(tag, "options", "OPTIONS /tags", "Inspect available tag fields")
    add_resource(tag, "get", "GET /tags/{tag_id}", "Read one Alpha list")
    add_resource(tag, "create", "POST /tags", "Create an Alpha list", body=True)
    add_resource(tag, "update", "PATCH /tags/{tag_id}", "Edit an Alpha list", body=True)
    add_resource(tag, "delete", "DELETE /tags/{tag_id}", "Delete an Alpha list")
    for kind in ("inner", "self"):
        add_resource(tag, kind, f"GET /tags/{{tag_id}}/correlations/{kind}", f"Read {kind} correlation for a list")

    teams = subparsers.add_parser("team", help="Competition teams and invitations")
    team = teams.add_subparsers(dest="team_command", required=True)
    add_resource(team, "get", "GET /teams/{team_id}", "Read a team")
    add_resource(team, "options", "OPTIONS /teams/{team_id}", "Inspect team fields and permissions")
    add_resource(team, "agreement", "GET /teams/{team_id}/agreement", "Read the team agreement")
    add_resource(team, "create", "POST /teams", "Create a team", body=True)
    add_resource(team, "update", "PATCH /teams/{team_id}", "Update team details", body=True)
    add_resource(team, "replace", "PUT /teams/{team_id}", "Replace team details", body=True)
    for action in ("accept", "reject", "terminate"):
        add_resource(team, action, f"POST /teams/{{team_id}}/{action}", f"{action.title()} team membership")
