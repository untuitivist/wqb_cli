from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from .client import WqbClient
from .sqlite import readonly_connection

_EASTERN = ZoneInfo("America/New_York")
_COMMENTS_AND_STRINGS = re.compile(
    r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|/\*.*?\*/|(?://|\#)[^\n]*""", re.DOTALL
)
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def _get(client: WqbClient, path: str, params: dict | None = None) -> dict:
    request = client.prepare(client.registry.get(path), "GET", params=params)
    response = client.call(request)
    body = response.get("response", {}).get("body")
    if not response.get("ok") or not isinstance(body, dict):
        raise RuntimeError(f"OS sync failed on {path}, HTTP {response.get('response', {}).get('status_code')}")
    return body


def _fetch_slice(client: WqbClient, filters: dict, start: datetime, end: datetime, limit: int, max_pages: int):
    params = {
        **filters,
        "status": "ACTIVE",
        "order": "-dateSubmitted",
        "limit": limit,
        "dateSubmitted>": (start - timedelta(seconds=1)).isoformat(),
        "dateSubmitted<": end.isoformat(),
    }
    seen = set()
    expected = None
    for page in range(max_pages):
        body = _get(client, "/users/self/alphas", dict(params, offset=page * limit))
        rows = body.get("results")
        if not isinstance(rows, list) or type(body.get("count")) is not int:
            raise ValueError("Incomplete Alpha page, expected count and results")
        if page == 0:
            expected = body["count"]
            if expected > limit * max_pages and end - start > timedelta(days=1):
                middle = (start + (end - start) / 2).replace(microsecond=0)
                yield from _fetch_slice(client, filters, start, middle, limit, max_pages)
                yield from _fetch_slice(client, filters, middle, end, limit, max_pages)
                return
        if body["count"] != expected:
            raise RuntimeError("The OS result count changed during pagination. Retry the sync")
        for row in rows:
            if row.get("status") != "ACTIVE" or not row.get("id") or not row.get("dateSubmitted"):
                raise ValueError("ACTIVE Alpha missing status, ID or submission time")
            settings = row.get("settings") or {}
            if any(settings.get(key.split(".")[1]) != value for key, value in filters.items()):
                raise ValueError("BRAIN returned an Alpha outside the requested region or delay")
            submitted = datetime.fromisoformat(row["dateSubmitted"].replace("Z", "+00:00")).astimezone(_EASTERN)
            if submitted < start - timedelta(seconds=1) or submitted >= end:
                raise ValueError("BRAIN returned an Alpha outside the submission window")
            if row["id"] in seen:
                raise RuntimeError("Duplicate Alpha across OS pages. Retry the sync")
            seen.add(row["id"])
            if submitted >= start:
                yield row, submitted
        if len(seen) == expected:
            return
        if len(rows) < limit:
            break
    raise RuntimeError(
        f"Incomplete OS page range {start.date()} to {end.date()}. Check the page limit and retry"
    )


def _code(item: dict) -> str:
    parts = []
    for key in ("regular", "selection", "combo"):
        value = item.get(key)
        if isinstance(value, dict):
            value = value.get("code")
        if isinstance(value, str):
            parts.append(value)
    return "\n".join(parts)


def sync_os(
    client: WqbClient,
    db: Path,
    *,
    since: str | None = None,
    region: str | None = None,
    delay: int | None = None,
    limit: int = 100,
    max_pages: int = 100,
    full: bool = False,
) -> dict:
    if not 1 <= limit <= 100 or max_pages < 1:
        raise ValueError("Use a page size of 1–100 and a positive page limit")
    account = _get(client, "/authentication")["user"]["id"]
    filters = {}
    if region:
        filters["settings.region"] = region
    if delay is not None:
        filters["settings.delay"] = delay
    scope = f"{region or '*'}:{delay}"
    first = datetime.combine(date.fromisoformat(since or "2000-01-01"), time.min, _EASTERN)
    end = datetime.now(_EASTERN).replace(microsecond=0)
    if first >= end:
        raise ValueError("--since must precede the current time")
    db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db, timeout=30)) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS os_sync (
                scope TEXT PRIMARY KEY, account TEXT NOT NULL, first TEXT NOT NULL, until TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS os_alphas (
                id TEXT PRIMARY KEY, submitted TEXT NOT NULL, quarter TEXT NOT NULL,
                region TEXT, delay INTEGER, kind TEXT, code TEXT NOT NULL
            );
        """)
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM os_sync WHERE account != ?", (account,)).fetchone():
            raise ValueError("This OS database belongs to another account. Select a separate --db")
        previous = conn.execute("SELECT first, until FROM os_sync WHERE scope=?", (scope,)).fetchone()
        if previous:
            previous_start = datetime.fromisoformat(previous[0]).astimezone(_EASTERN)
            first = min(first, previous_start) if since else previous_start
        incremental = bool(previous and not full and first == previous_start)
        start = first
        if incremental:
            start = max(first, datetime.fromisoformat(previous[1]).astimezone(_EASTERN) - timedelta(days=1))
        # Replace only the fetched interval. A short page or failed GET rolls back the entire refresh.
        conn.execute(
            """DELETE FROM os_alphas WHERE julianday(submitted) >= julianday(?)
                        AND julianday(submitted) < julianday(?)
                        AND (? IS NULL OR region=?) AND (? IS NULL OR delay=?)""",
            (start.isoformat(), end.isoformat(), region, region, delay, delay),
        )
        fetched = 0
        for item, submitted in _fetch_slice(client, filters, start, end, limit, max_pages):
            settings = item.get("settings") or {}
            quarter = f"{submitted.year}Q{(submitted.month - 1) // 3 + 1}"
            conn.execute(
                "INSERT OR REPLACE INTO os_alphas VALUES (?,?,?,?,?,?,?)",
                (
                    item["id"],
                    submitted.isoformat(),
                    quarter,
                    settings.get("region"),
                    settings.get("delay"),
                    item.get("type"),
                    _code(item),
                ),
            )
            fetched += 1
        conn.execute(
            "INSERT OR REPLACE INTO os_sync VALUES (?,?,?,?)",
            (scope, account, first.isoformat(), end.isoformat()),
        )
        total = conn.execute("SELECT COUNT(*) FROM os_alphas").fetchone()[0]
    return {
        "ok": True,
        "database": str(db),
        "mode": "incremental" if incremental else "full",
        "fetched": fetched,
        "total_alphas": total,
        "start": start.isoformat(),
        "until": end.isoformat(),
    }


def field_usage(
    db: Path, fields: str, *, region: str | None = None, delay: int | None = None, quarter: str | None = None
) -> dict[str, Any]:
    names = {name.strip() for name in fields.split(",") if name.strip()}
    if not names or any(not _IDENTIFIER.fullmatch(name) for name in names):
        raise ValueError("Specify comma-separated field IDs")
    if quarter and not re.fullmatch(r"\d{4}Q[1-4]", quarter):
        raise ValueError("Specify a quarter such as 2026Q4")
    if not db.is_file():
        raise ValueError("Run wqb alpha os-sync first or specify an existing --db")
    usage = {name: {"used": False, "count": 0, "by_quarter": {}} for name in sorted(names)}
    scanned = missing = 0
    with closing(readonly_connection(db)) as conn:
        windows = conn.execute("SELECT scope, first, until FROM os_sync").fetchall()
        if not windows:
            raise ValueError("Complete wqb alpha os-sync before querying usage")
        rows = conn.execute(
            """SELECT id, quarter, code FROM os_alphas WHERE (? IS NULL OR region=?)
                               AND (? IS NULL OR delay=?) AND (? IS NULL OR quarter=?) ORDER BY submitted, id""",
            (region, region, delay, delay, quarter, quarter),
        )
        for alpha_id, period, code in rows:
            if not code.strip():
                missing += 1
                continue
            scanned += 1
            identifiers = set(_IDENTIFIER.findall(_COMMENTS_AND_STRINGS.sub(" ", code)))
            for name in names & identifiers:
                field = usage[name]
                field["used"] = True
                field["count"] += 1
                field["by_quarter"].setdefault(period, []).append(alpha_id)
    return {
        "ok": True,
        "database": str(db),
        "alphas_scanned": scanned,
        "missing_code": missing,
        "coverage": [{"scope": scope, "since": first, "until": until} for scope, first, until in windows],
        "fields": usage,
    }
