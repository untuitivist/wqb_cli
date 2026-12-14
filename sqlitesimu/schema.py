"""SQLite tables, views and upgrades for existing simulation databases."""

from __future__ import annotations

import json
import sqlite3

from .payload import scheduling_profile

SCHEMA_VERSION = 9
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS runs (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    state TEXT NOT NULL,
    enrichment_profile TEXT NOT NULL,
    metadata_json TEXT NOT NULL,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    started_at REAL,
    finished_at REAL
);

CREATE TABLE IF NOT EXISTS candidates (
    id TEXT PRIMARY KEY,
    fingerprint TEXT NOT NULL UNIQUE,
    simulation_type TEXT NOT NULL,
    language TEXT NOT NULL,
    settings_json TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    compatibility_key TEXT NOT NULL,
    slot_class TEXT NOT NULL,
    batch_limit INTEGER NOT NULL,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS experiments (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES runs(id),
    candidate_id TEXT NOT NULL REFERENCES candidates(id),
    state TEXT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 0,
    metadata_json TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    enrich_attempts INTEGER NOT NULL DEFAULT 0,
    not_before REAL NOT NULL DEFAULT 0,
    batch_id TEXT,
    child_simulation_id TEXT,
    alpha_id TEXT,
    last_error TEXT,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    UNIQUE(run_id, candidate_id)
);

CREATE TABLE IF NOT EXISTS simulation_queue (
    experiment_id TEXT PRIMARY KEY REFERENCES experiments(id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES runs(id),
    enqueued_at REAL NOT NULL,
    last_attempt_at REAL NOT NULL DEFAULT 0,
    attempt_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS enrichment_queue (
    experiment_id TEXT PRIMARY KEY REFERENCES experiments(id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES runs(id),
    alpha_id TEXT NOT NULL,
    enqueued_at REAL NOT NULL,
    claim_owner TEXT
);

CREATE TABLE IF NOT EXISTS simulation_batches (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES runs(id),
    state TEXT NOT NULL,
    compatibility_key TEXT NOT NULL,
    slot_class TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    parent_simulation_id TEXT,
    location TEXT,
    attempts INTEGER NOT NULL DEFAULT 0,
    poll_attempts INTEGER NOT NULL DEFAULT 0,
    not_before REAL NOT NULL DEFAULT 0,
    last_status TEXT,
    last_response_json TEXT,
    last_error TEXT,
    claim_owner TEXT,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS simulation_items (
    batch_id TEXT NOT NULL REFERENCES simulation_batches(id),
    experiment_id TEXT NOT NULL REFERENCES experiments(id),
    ordinal INTEGER NOT NULL,
    state TEXT NOT NULL,
    child_simulation_id TEXT,
    alpha_id TEXT,
    attempts INTEGER NOT NULL DEFAULT 0,
    not_before REAL NOT NULL DEFAULT 0,
    last_response_json TEXT,
    last_error TEXT,
    claim_owner TEXT,
    PRIMARY KEY(batch_id, ordinal)
);

CREATE INDEX IF NOT EXISTS idx_items_experiment_id ON simulation_items(experiment_id);

CREATE TABLE IF NOT EXISTS simulation_failures (
    batch_id TEXT NOT NULL REFERENCES simulation_batches(id),
    experiment_id TEXT NOT NULL REFERENCES experiments(id),
    run_id TEXT NOT NULL REFERENCES runs(id),
    error TEXT NOT NULL,
    response_json TEXT,
    created_at REAL NOT NULL,
    PRIMARY KEY(batch_id, experiment_id)
);
CREATE INDEX IF NOT EXISTS idx_simulation_failures_experiment
    ON simulation_failures(experiment_id);

CREATE TABLE IF NOT EXISTS alphas (
    alpha_id TEXT PRIMARY KEY,
    experiment_id TEXT NOT NULL UNIQUE REFERENCES experiments(id),
    run_id TEXT NOT NULL REFERENCES runs(id),
    candidate_id TEXT NOT NULL REFERENCES candidates(id),
    detail_json TEXT NOT NULL,
    fetched_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS alpha_metrics (
    alpha_id TEXT PRIMARY KEY REFERENCES alphas(alpha_id),
    author TEXT,
    alpha_type TEXT,
    date_created TEXT,
    region TEXT,
    universe_name TEXT,
    delay INTEGER,
    decay REAL,
    neutralization TEXT,
    truncation REAL,
    max_trade TEXT,
    regular_code TEXT,
    operator_count INTEGER,
    pnl REAL,
    long_count INTEGER,
    short_count INTEGER,
    turnover REAL,
    returns_value REAL,
    drawdown REAL,
    margin REAL,
    sharpe REAL,
    fitness REAL,
    pyramids TEXT
);

CREATE TABLE IF NOT EXISTS alpha_checks (
    alpha_id TEXT NOT NULL REFERENCES alphas(alpha_id),
    ordinal INTEGER NOT NULL,
    name TEXT NOT NULL,
    result TEXT,
    value_json TEXT,
    raw_json TEXT NOT NULL,
    PRIMARY KEY(alpha_id, ordinal)
);

CREATE TABLE IF NOT EXISTS alpha_pnl (
    alpha_id TEXT NOT NULL REFERENCES alphas(alpha_id),
    ordinal INTEGER NOT NULL,
    date_value TEXT,
    cumulative REAL,
    pnl_delta REAL,
    PRIMARY KEY(alpha_id, ordinal)
);

CREATE TABLE IF NOT EXISTS region_agnostic_children (
    parent_alpha_id TEXT NOT NULL REFERENCES alphas(alpha_id),
    child_alpha_id TEXT NOT NULL,
    region TEXT,
    state TEXT NOT NULL DEFAULT 'SIM_DONE',
    detail_json TEXT,
    pnl_response_json TEXT,
    pnl_records INTEGER NOT NULL DEFAULT 0,
    updated_at REAL NOT NULL,
    PRIMARY KEY(parent_alpha_id, child_alpha_id)
);

CREATE TABLE IF NOT EXISTS region_agnostic_child_pnl (
    parent_alpha_id TEXT NOT NULL,
    child_alpha_id TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    date_value TEXT,
    cumulative REAL,
    pnl_delta REAL,
    PRIMARY KEY(parent_alpha_id, child_alpha_id, ordinal),
    FOREIGN KEY(parent_alpha_id, child_alpha_id)
        REFERENCES region_agnostic_children(parent_alpha_id, child_alpha_id)
);

CREATE TABLE IF NOT EXISTS api_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    experiment_id TEXT,
    batch_id TEXT,
    event_type TEXT NOT NULL,
    status_code INTEGER,
    payload_json TEXT,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS outbox_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at REAL NOT NULL,
    consumed_at REAL,
    UNIQUE(run_id, event_type)
);

CREATE TABLE IF NOT EXISTS runtime_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS run_leases (
    run_id TEXT PRIMARY KEY REFERENCES runs(id),
    owner TEXT NOT NULL,
    lease_until REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_experiments_runnable
    ON experiments(run_id, state, not_before, priority, created_at);
CREATE INDEX IF NOT EXISTS idx_simulation_queue_run
    ON simulation_queue(run_id, enqueued_at, experiment_id);
CREATE INDEX IF NOT EXISTS idx_enrichment_queue_run
    ON enrichment_queue(run_id, enqueued_at, experiment_id);
CREATE INDEX IF NOT EXISTS idx_batches_runnable
    ON simulation_batches(run_id, state, not_before, created_at);
CREATE INDEX IF NOT EXISTS idx_items_runnable
    ON simulation_items(state, not_before, batch_id, ordinal);

CREATE VIEW IF NOT EXISTS analysis_alpha_ready AS
SELECT
    e.run_id,
    e.id AS experiment_id,
    c.id AS candidate_id,
    c.fingerprint,
    e.metadata_json,
    a.alpha_id,
    m.author,
    m.alpha_type,
    m.date_created,
    m.region,
    m.universe_name,
    m.delay,
    m.decay,
    m.neutralization,
    m.truncation,
    m.max_trade,
    m.regular_code,
    m.operator_count,
    m.pnl,
    m.long_count,
    m.short_count,
    m.turnover,
    m.returns_value,
    m.drawdown,
    m.margin,
    m.sharpe,
    m.fitness,
    m.pyramids
FROM experiments e
JOIN candidates c ON c.id = e.candidate_id
JOIN alphas a ON a.experiment_id = e.id
JOIN alpha_metrics m ON m.alpha_id = a.alpha_id
WHERE e.state = 'READY';

CREATE VIEW IF NOT EXISTS simued_alpha_is_pnl AS
SELECT
    m.alpha_id AS id,
    COALESCE(m.author, '') AS author,
    COALESCE(m.alpha_type, '') AS type,
    COALESCE(m.region, '') AS settings_region,
    COALESCE(m.universe_name, '') AS settings_universe,
    COALESCE(m.delay, '') AS settings_delay,
    COALESCE(m.decay, '') AS settings_decay,
    COALESCE(m.neutralization, '') AS settings_neutralization,
    COALESCE(m.truncation, '') AS settings_truncation,
    COALESCE(m.max_trade, '') AS settings_maxTrade,
    COALESCE(m.regular_code, '') AS regular_code,
    COALESCE(m.operator_count, '') AS regular_operatorCount,
    COALESCE(m.date_created, '') AS dateCreated,
    COALESCE(m.pnl, '') AS is_pnl,
    COALESCE(m.long_count, '') AS is_longCount,
    COALESCE(m.short_count, '') AS is_shortCount,
    COALESCE(m.turnover, '') AS is_turnover,
    COALESCE(m.returns_value, '') AS is_returns,
    COALESCE(m.drawdown, '') AS is_drawdown,
    COALESCE(m.margin, '') AS is_margin,
    COALESCE(m.sharpe, '') AS is_sharpe,
    COALESCE(m.fitness, '') AS is_fitness,
    COALESCE(m.pyramids, '') AS pyramids,
    COALESCE((
        SELECT group_concat(
            CASE
                WHEN pnl_delta IS NULL THEN 'nan'
                ELSE CAST(pnl_delta AS TEXT)
            END,
            ', '
        )
        FROM (
            SELECT pnl_delta
            FROM alpha_pnl p
            WHERE p.alpha_id = m.alpha_id
            ORDER BY ordinal
        )
    ), '') AS PnL
FROM alpha_metrics m
JOIN alphas a ON a.alpha_id = m.alpha_id
JOIN experiments e ON e.id = a.experiment_id
WHERE e.state = 'READY';
"""


def initialize_schema(conn: sqlite3.Connection) -> None:
    current = int(conn.execute("PRAGMA user_version").fetchone()[0])
    if current > SCHEMA_VERSION:
        raise RuntimeError(
            f"Database schema {current} is newer than supported version {SCHEMA_VERSION}"
        )
    conn.executescript(SCHEMA_SQL)
    if current < 2:
        conn.execute(
            """
            INSERT OR IGNORE INTO simulation_queue(experiment_id, run_id, enqueued_at)
            SELECT id, run_id, created_at
            FROM experiments
            WHERE state IN (
                'QUEUED', 'RETRY_WAIT', 'BATCHED', 'SUBMITTING', 'SIMULATING',
                'POLLING', 'CHILD_POLLING'
            )
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO enrichment_queue(
                experiment_id, run_id, alpha_id, enqueued_at
            )
            SELECT id, run_id, alpha_id, updated_at
            FROM experiments
            WHERE state IN ('SIM_DONE', 'ENRICH_PNL') AND alpha_id IS NOT NULL
            """
        )
    if current < 3:
        # v3 reserves "submit" for Alpha submission; these literals only migrate v2 data.
        for table in ("experiments", "simulation_batches", "simulation_items"):
            conn.execute(
                f"""
                UPDATE {table}
                SET state = CASE state
                    WHEN 'SUBMITTING' THEN 'SIMULATING'
                    WHEN 'SUBMIT_UNKNOWN' THEN 'SIMULATE_UNKNOWN'
                    ELSE state
                END
                WHERE state IN ('SUBMITTING', 'SUBMIT_UNKNOWN')
                """
            )
        for table in ("experiments", "simulation_batches", "simulation_items"):
            conn.execute(
                f"""
                UPDATE {table}
                SET last_error = REPLACE(
                    REPLACE(
                        REPLACE(last_error,
                            'worker_interrupted_during_submit',
                            'worker_interrupted_during_simulate'
                        ),
                        'cancelled_during_submit',
                        'cancelled_during_simulate'
                    ),
                    'unexpected_submit_status_',
                    'unexpected_simulate_status_'
                )
                WHERE last_error IS NOT NULL
                """
            )
        conn.execute(
            """
            UPDATE api_events
            SET event_type = CASE event_type
                WHEN 'SUBMIT_BECAME_AMBIGUOUS' THEN 'SIMULATE_BECAME_AMBIGUOUS'
                WHEN 'SIMULATION_SUBMITTED' THEN 'SIMULATION_ACCEPTED'
                WHEN 'SIMULATION_SUBMIT_RETRY' THEN 'SIMULATE_RETRY'
                ELSE event_type
            END,
            payload_json = REPLACE(
                REPLACE(payload_json, 'SUBMIT_UNKNOWN', 'SIMULATE_UNKNOWN'),
                'SUBMITTING', 'SIMULATING'
            )
            """
        )
        conn.execute(
            """
            UPDATE outbox_events
            SET payload_json = REPLACE(
                REPLACE(payload_json, 'SUBMIT_UNKNOWN', 'SIMULATE_UNKNOWN'),
                'SUBMITTING', 'SIMULATING'
            )
            """
        )
        old_backpressure = conn.execute(
            """
            SELECT value, updated_at FROM runtime_state
            WHERE key = 'simulation_submit_not_before'
            """
        ).fetchone()
        if old_backpressure:
            current_backpressure = conn.execute(
                """
                SELECT updated_at FROM runtime_state
                WHERE key = 'simulation_request_not_before'
                """
            ).fetchone()
            if (
                current_backpressure is None
                or float(old_backpressure["updated_at"])
                >= float(current_backpressure["updated_at"])
            ):
                conn.execute(
                    """
                    INSERT INTO runtime_state(key, value, updated_at)
                    VALUES ('simulation_request_not_before', ?, ?)
                    ON CONFLICT(key) DO UPDATE SET
                        value = excluded.value,
                        updated_at = excluded.updated_at
                    """,
                    (old_backpressure["value"], old_backpressure["updated_at"]),
                )
            conn.execute(
                "DELETE FROM runtime_state WHERE key = 'simulation_submit_not_before'"
            )
    if current < 4:
        _add_column_if_missing(conn, "simulation_batches", "claim_owner TEXT")
        _add_column_if_missing(conn, "simulation_items", "claim_owner TEXT")
        _add_column_if_missing(conn, "enrichment_queue", "claim_owner TEXT")
    if current < 5:
        _add_column_if_missing(
            conn,
            "simulation_queue",
            "last_attempt_at REAL NOT NULL DEFAULT 0",
        )
        _add_column_if_missing(
            conn,
            "simulation_queue",
            "attempt_count INTEGER NOT NULL DEFAULT 0",
        )
    if current < 6:
        _migrate_alpha_checks_v6(conn)
    if current < 7:
        for candidate in conn.execute(
            "SELECT id, payload_json FROM candidates WHERE simulation_type = 'REGION_AGNOSTIC'"
        ).fetchall():
            compatibility_key, batch_limit = scheduling_profile(json.loads(candidate["payload_json"]))
            conn.execute(
                "UPDATE candidates SET compatibility_key = ?, batch_limit = ? WHERE id = ?",
                (compatibility_key, batch_limit, candidate["id"]),
            )
    if current < 8:
        conn.execute(
            """
            INSERT OR IGNORE INTO simulation_failures(
                batch_id, experiment_id, run_id, error, response_json, created_at
            )
            SELECT item.batch_id, item.experiment_id, batch.run_id,
                   COALESCE(item.last_error, 'legacy_simulation_failure'),
                   item.last_response_json, batch.updated_at
            FROM simulation_items item
            JOIN simulation_batches batch ON batch.id = item.batch_id
            WHERE item.state = 'RETRIED'
            """
        )
        for candidate in conn.execute(
            "SELECT id, payload_json FROM candidates WHERE simulation_type = 'REGULAR'"
        ).fetchall():
            compatibility_key, batch_limit = scheduling_profile(json.loads(candidate["payload_json"]))
            conn.execute(
                "UPDATE candidates SET compatibility_key = ?, batch_limit = ? WHERE id = ?",
                (compatibility_key, batch_limit, candidate["id"]),
            )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_batches_claimable "
        "ON simulation_batches(run_id, state, claim_owner, not_before, created_at)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_items_claimable "
        "ON simulation_items(state, claim_owner, not_before, batch_id, ordinal)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_enrichment_claimable "
        "ON enrichment_queue(run_id, claim_owner, enqueued_at, experiment_id)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_simulation_queue_attempt "
        "ON simulation_queue(run_id, last_attempt_at, enqueued_at, experiment_id)"
    )
    if current < 9:
        _add_column_if_missing(conn, "simulation_batches", "accepted_at REAL")
        accepted = conn.execute("""
            SELECT e.batch_id, MAX(e.created_at) AS accepted_at
            FROM api_events e JOIN simulation_batches b ON b.id = e.batch_id
            WHERE e.event_type = 'SIMULATION_ACCEPTED'
              AND b.state IN ('POLLING', 'CHILD_POLLING') GROUP BY e.batch_id
        """).fetchall()
        conn.executemany("UPDATE simulation_batches SET accepted_at = ? WHERE id = ?",
                         [(row["accepted_at"], row["batch_id"]) for row in accepted])
    conn.execute("""
        CREATE TABLE IF NOT EXISTS simulation_poll_health (
            batch_id TEXT NOT NULL,
            simulation_id TEXT NOT NULL,
            missing_count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY(batch_id, simulation_id)
        )
    """)
    if current < SCHEMA_VERSION:
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

def _add_column_if_missing(
    conn: sqlite3.Connection,
    table: str,
    definition: str,
) -> None:
    column = definition.split(None, 1)[0]
    columns = {str(row["name"]) for row in conn.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {definition}")


def _migrate_alpha_checks_v6(conn: sqlite3.Connection) -> None:
    columns = {
        str(row["name"])
        for row in conn.execute("PRAGMA table_info(alpha_checks)")
    }
    if "ordinal" in columns:
        return
    conn.execute("ALTER TABLE alpha_checks RENAME TO alpha_checks_v5")
    conn.execute(
        """
        CREATE TABLE alpha_checks (
            alpha_id TEXT NOT NULL REFERENCES alphas(alpha_id),
            ordinal INTEGER NOT NULL,
            name TEXT NOT NULL,
            result TEXT,
            value_json TEXT,
            raw_json TEXT NOT NULL,
            PRIMARY KEY(alpha_id, ordinal)
        )
        """
    )
    conn.execute(
        """
        INSERT INTO alpha_checks(
            alpha_id, ordinal, name, result, value_json, raw_json
        )
        SELECT
            alpha_id,
            ROW_NUMBER() OVER (PARTITION BY alpha_id ORDER BY name) - 1,
            name,
            result,
            value_json,
            raw_json
        FROM alpha_checks_v5
        """
    )
    conn.execute("DROP TABLE alpha_checks_v5")
