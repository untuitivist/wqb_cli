"""Stable candidate identity and server-compatible batch grouping."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def candidate_fingerprint(payload: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def scheduling_profile(payload: dict[str, Any]) -> tuple[str, int]:
    simulation_type = str(payload["type"]).upper()
    settings = payload["settings"]
    language = str(settings.get("language") or "FASTEXPR").upper()
    region = str(settings.get("region") or "").upper()
    instrument_type = str(settings.get("instrumentType") or "").upper()
    if simulation_type in {"SUPER", "REGION_AGNOSTIC"}:
        batch_limit = 1
    else:
        batch_limit = 10 if language == "FASTEXPR" else 1
    compatibility = {
        "type": simulation_type,
        "language": language,
        "instrument_type": instrument_type,
        "region": region,
        "delay": settings.get("delay"),
        "batch_limit": batch_limit,
    }
    return candidate_fingerprint(compatibility), batch_limit
