from __future__ import annotations

from ..sqlitesimu.payload import candidate_fingerprint


def optimize(export: dict, step: dict) -> dict:
    """Propose decay variants of measured Regular candidates from a sqlitesimu export."""
    experiments = {item["experiment_id"]: item for item in export["experiments"]}
    seen = {candidate_fingerprint(item["payload"]) for item in experiments.values()}
    rows = [row for row in export["results"] if isinstance(row.get("fitness"), (float, int))]
    rows.sort(key=lambda row: row["fitness"], reverse=True)
    limit = step.get("limit", 10)
    candidates = []
    for row in rows:
        source = experiments[row["experiment_id"]]
        payload = source["payload"]
        if source["state"] != "READY" or payload["type"] != "REGULAR":
            continue
        if row["fitness"] < step.get("min_fitness", 0):
            continue
        for decay in step["decays"]:
            settings = {**payload["settings"], "decay": decay}
            variant = {**payload, "settings": settings}
            fingerprint = candidate_fingerprint(variant)
            if fingerprint in seen:
                continue
            seen.add(fingerprint)
            candidates.append(
                {
                    "payload": variant,
                    "metadata": {
                        "parent_experiment_id": source["experiment_id"],
                        "parent_alpha_id": source.get("alpha_id"),
                        "parent_fitness": row["fitness"],
                        "previous_decay": payload["settings"].get("decay"),
                    },
                }
            )
            if len(candidates) >= limit:
                return {"candidates": candidates}
    return {"candidates": candidates}
