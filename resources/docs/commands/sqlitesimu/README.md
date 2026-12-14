# Durable Regular, Super and ALL simulations

`wqb sqlitesimu run manifest.json --db simulations.sqlite3 --no-resend --output result.json`

The command blocks until a terminal run state. `resume RUN_ID` continues the same database, including previously accepted remote work and partially collected results. Accepted pending simulations are not posted again by default. `--resend-seconds SECONDS` explicitly enables repeated POSTs; `--no-resend` overrides it. Explicit rejected requests can still retry after backpressure. Ambiguous POST outcomes remain `SIMULATE_UNKNOWN` and are never automatically repeated.

A manifest may mix REGULAR and REGION_AGNOSTIC candidates. ALL uses `type: REGION_AGNOSTIC`, `settings.region: ALL`, delay 1, universe LARGE/MEDIUM/SMALL, and a `regular` expression. Each ALL request is one object; the server does not accept ALL in a batch array. The same sender interleaves ALL with compatible Regular batches and honors shared server backpressure.

Compatible FASTEXPR Regular candidates, including GLB, are sent in groups of up to 10. The sender saves each accepted Location and immediately continues with the next batch without waiting for its results. There is no client simulation slot cap. HTTP 429 defers the request using Retry-After, falling back to 10 seconds; it does not count as a simulation failure. Super, ALL and Python requests retain their single-object scheduling. Partial final batches are also sent.

Each new batch randomly selects a distinct eligible `(region, delay, type)` group, then randomly samples compatible expressions from that group. Groups are sampled equally within the same retry stage, regardless of their queue sizes or stored priorities. Regular takes a full 10 whenever that many compatible expressions are available; Super and ALL take 1. Universe and decay differences do not split otherwise compatible Regular batches. Language and instrument type remain API compatibility boundaries. No manifest shuffle or priority rewrite is needed when adding candidates. `BATCH_CREATED` events record the sampled group and batch size.

`--max-simulation-retries 1` is the default: a confirmed ERROR, FAIL or CANCELLED result retries once, then becomes PERMANENT_FAILURE so other experiments can continue. `--retry-seconds` controls that delay independently of `--resend-seconds` and `--no-resend`. Schema 8 stores each confirmed failed attempt in `simulation_failures`, including its error and raw response, and preserves the budget across restarts. Exported experiments include the failure count and last error. Read failures of accepted remote progress continue to retry without reposting it; ambiguous POSTs still require reconciliation.

The run finishes as COMPLETED_WITH_ERRORS (exit code 3) if permanent failures remain. A multi-stage caller should archive those failures and continue its next stage when that outcome is acceptable. `--max-attempts` separately limits enrichment failures.

Due retries of confirmed failures take priority over never-sent candidates, so a large backlog cannot postpone that one retry until the end of the campaign.

Within the chosen group, due confirmed-failure retries fill the batch first, followed by randomly sampled new work. Pending accepted simulations are excluded by default. When resends are explicitly enabled, eligible accepted work is sampled only after all currently eligible new work and confirmed-failure retries have been dispatched; the resend interval still applies.

HTTP 429 with `DAILY_SIMULATION_LIMIT_EXCEEDED` (or the explicit daily-limit message) pauses the sender until the next midnight in `America/New_York`, including daylight-saving changes. That deadline persists in SQLite, applies to all runs in the database, and appears in `status` as `daily_limit_not_before` (Unix seconds). Restarting the worker or receiving an ordinary short rate limit cannot shorten it. Accepted result and PnL collection continues while new simulations wait. The API response determines exhaustion; local experiment counts cannot account for other clients or platform counting rules. An ordinary concurrent-simulation limit does not trigger an overnight pause.

ALL simulation completion identifies an RA_PARENT Alpha. Its `children` are Alpha IDs, not child simulation IDs. The worker fetches every regional RA_CHILD detail and PnL before marking that parent experiment READY. A parent has no independent PnL. HTTP 200 with Retry-After means enrichment is still pending and does not consume the failure budget.

Schema 8 preserves existing experiments and the earlier extension's `region_agnostic_children` and `region_agnostic_child_pnl` tables. Export retains one experiment/result per parent and adds `region_agnostic_children`, containing child detail, checks, raw PnL response and normalized PnL. The existing regular `pnl_paths` excludes RA parents. Analyze RA quality and correlations by region; do not treat child count as new independent experiments or missing parent Sharpe as a failed regional signal.

`simu` and `sqlitesimu` perform backtests. Formal Alpha submission remains a separate command.

## Template validation and reports

Use `template-validate` to check a batch of REGULAR candidates before running a simulation. Save this single-candidate example as `templates.json`. For a batch, put the candidate objects in a `candidates` array.

```json
{
  "settings": {
    "instrumentType": "EQUITY", "region": "EUR", "universe": "TOP2500",
    "delay": 1, "decay": 5, "neutralization": "INDUSTRY",
    "truncation": 0.08, "language": "FASTEXPR"
  },
  "regular": "# [Search Attention Persistence]\n# [20260818] - [EUR search attention] - [epoch 2]\nattention_matrix_variable = vec_avg(mobile_search_engagement_score);\ntemplate_LLM = ts_mean(attention_matrix_variable, 32);\ntemplate_LLM",
  "metadata": {
    "template_format_version": 1,
    "workflow_run_id": "search-20260818",
    "template_family_id": "search_attention_persistence",
    "template_version": 2,
    "template_epoch": 2,
    "template_name": "Search Attention Persistence",
    "template_name_zh": "搜索关注持续性",
    "template_logic_zh": "搜索关注在短期内具有持续性。",
    "single_mechanism": true,
    "mechanism_id": "search_attention",
    "field_roles": {"mobile_search_engagement_score": "attention"},
    "parameters": {"window": 32},
    "family_ordinal": 1,
    "family_draw_index": 1,
    "population_ordinal": 1,
    "rng_seed": 20260818,
    "expression_hash": "56d33ecadc127b1c09ccaf7993fdce155e2a4dab1a3b5045c8881bb488fc1c17",
    "calculation_hash": "53e0f169f0154a2ae8e73d27cf3d3f269697dea93a929579c8caf73e0124f993",
    "settings_hash": "919d358585de9ae896612a2b9cde4af0d0ea807814e951e51189c5840016d7b9"
  }
}
```

```shell
wqb sqlitesimu template-validate templates.json --output validation.json
```

Validation runs locally. A valid manifest returns exit code 0 and `verdict: true`. Each entry in `violations` identifies the candidate by its zero-based index and explains the problem.

- Use the same `workflow_run_id` and settings for the entire batch. Keep `template_family_id` stable for one mechanism. Increment `template_version` when the formula or field roles change and `template_epoch` for a new round of the same version.
- Give each family and version a consistent two-line header. Match the English name and epoch to the metadata. Replace all placeholders before validation. Assign each intermediate variable once, use the `_variable` suffix and end each assignment with `;`. Assign `template_LLM` last and return it on its own line.
- After editing a candidate, recompute the three SHA-256 values with `expression_hash(regular)`, `calculation_hash(regular)` and `settings_hash(settings)` from `wqb_cli.sqlitesimu.template_report`. The first covers the full expression, the second covers executable lines after the header and the third covers sorted, compact JSON. The validator flags duplicate calculations with identical settings within the manifest.

To compare templates, export one terminal run and generate the report.

```shell
wqb sqlitesimu export RUN_ID --db simulations.sqlite3 --output batch.json
wqb sqlitesimu template-report batch.json --output report.json --markdown-output report.md
```

The report groups performance, check results and the highest signed Sharpe and Fitness by template. It prefers READY results that pass the simulation checks. `all_ready_fallback` marks a descriptive result when none qualify. Pending submission checks appear in `deferred_submission_checks`.

Check `summary.analysis_eligible` and `summary.ineligibility_reasons` before interpreting a partial run. The default minimum READY fraction is 1. Set it with `--minimum-ready-coverage` or `minimum_ready_coverage` in a JSON file passed to `--analysis-contract`. An optional `discovery_screen` in that file adds discovery rates and candidates. `REVERSE_AND_RESIMULATE` calls for a fresh simulation with the signal reversed.
