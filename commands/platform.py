from __future__ import annotations

import argparse

from .common import run_endpoint
from .resources import add_resource
from ..core.io import parse_key_values
from ..core.registry import EndpointRegistry


def add_platform_parser(subparsers: argparse._SubParsersAction) -> None:
    platform = subparsers.add_parser("platform", help="Misc platform API commands")
    platform_sub = platform.add_subparsers(dest="platform_command", required=True)
    add_resource(platform_sub, "agreement", "GET /agreements/{agreement_id}/agreement", "Read an agreement by ID")
    add_resource(platform_sub, "privacy-policy", "GET /agreements/privacy-policy", "Read the privacy policy record")
    add_resource(platform_sub, "referral-agreement", "GET /agreements/referral-agreement", "Read the referral agreement record")
    for action in ("accept", "reject"):
        add_resource(platform_sub, f"agreement-{action}", f"POST /agreements/{{agreement_id}}/{action}",
                     f"{action.title()} an agreement")
    add_resource(platform_sub, "message", "GET /messages/{message_id}", "Read a message by ID")
    mark = add_resource(platform_sub, "mark-read", "PATCH /messages/{message_id}", "Mark one message as read")
    mark.set_defaults(fixed_body={"read": True})
    add_resource(platform_sub, "message-update", "PUT /messages/{message_id}", "Set message read state", body=True)
    for name, help_text in {
        "achievements": "GET /achievements",
        "agreements": "GET /agreements",
        "captcha": "GET /captcha",
        "messages": "GET /messages",
        "tags": "GET /tags",
        "teams": "GET /teams",
        "video-courses": "GET /video-courses",
    }.items():
        parser = platform_sub.add_parser(name, help=help_text)
        parser.add_argument("--param", action="append", help="Query parameter KEY=VALUE")
        parser.add_argument("--output", help="Write JSON result to file")

    icon_parser = platform_sub.add_parser("achievement-icon", help="GET /achievements/{achievement_id}/icon")
    icon_parser.add_argument("achievement_id", help="Achievement id")
    icon_parser.add_argument("--output", help="Write JSON result to file")

    level_icon_parser = platform_sub.add_parser("competition-level-icon", help="GET /competition-levels/{competition_level_id}/icon")
    level_icon_parser.add_argument("competition_level_id", help="Competition level id")
    level_icon_parser.add_argument("--output", help="Write JSON result to file")


def handle_platform(args: argparse.Namespace, registry: EndpointRegistry) -> int:
    simple_paths = {
        "achievements": "/achievements",
        "agreements": "/agreements",
        "captcha": "/captcha",
        "messages": "/messages",
        "tags": "/tags",
        "teams": "/teams",
        "video-courses": "/video-courses",
    }
    if args.platform_command in simple_paths:
        return run_endpoint(args, registry, path=simple_paths[args.platform_command], params=parse_key_values(args.param))
    if args.platform_command == "achievement-icon":
        return run_endpoint(
            args,
            registry,
            path="/achievements/{achievement_id}/icon",
            path_vars={"achievement_id": args.achievement_id},
        )
    if args.platform_command == "competition-level-icon":
        return run_endpoint(
            args,
            registry,
            path="/competition-levels/{competition_level_id}/icon",
            path_vars={"competition_level_id": args.competition_level_id},
        )
    raise AssertionError(args.platform_command)
