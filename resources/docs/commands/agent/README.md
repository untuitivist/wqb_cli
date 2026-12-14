# Research plans

Use `wqb sqlitesimu export RUN_ID --db runs.sqlite3 --output batch.json` to save a batch. Put this `plan.json` beside it.

```json
{
  "id": "decay-test",
  "steps": [
    {"id": "batch", "kind": "import", "file": "batch.json", "source": "sqlitesimu export"},
    {"id": "variants", "kind": "optimize", "input": "batch", "decays": [3, 5, 8], "min_fitness": 0.5, "limit": 10}
  ]
}
```

```powershell
wqb agent run plan.json --dry-run
wqb agent run plan.json --steps 1
wqb agent status decay-test
wqb agent resume decay-test
wqb evidence get decay-test variants
wqb agent list
```

Each plan has a unique ID. Paths resolve relative to the plan file. `--db` selects the experiment database for all these commands. A dry run checks the step order and call budget. Each completed step saves its result before the next starts.

`optimize` takes READY Regular results in descending fitness order, tries each requested decay and drops identical payloads already present in the input or generated in this step. Each variant records its parent experiment, Alpha, fitness and previous decay. The example ends with a list of candidates.

To queue candidates, append `{"id":"queued","kind":"enqueue","input":"variants","database":"runs.sqlite3"}` to a new plan. A following `{"id":"results","kind":"simulate","input":"queued"}` starts real simulations through `sqlitesimu`. A `simulate` step can also take candidates directly with a `database` path. Its result can feed another optimization step.

## Wind and model routes

`import` accepts a JSON file, a source name and an optional `as_of`. For live Wind calls, point `WIND_MCP_SKILL_DIR` at a configured Wind MCP skill containing `scripts/cli.mjs`. Check discovery with `wqb evidence wind-status`. Use the server, tool name and parameters supported by that installation.

Configure a model route once with `wqb config set models.reviewer.url URL`, `wqb config set models.reviewer.model MODEL` and `wqb config set models.reviewer.key_env REVIEW_KEY`. The URL must accept `model` and `messages` and return `choices[0].message.content`. Store the bearer token in `REVIEW_KEY`.

```json
{
  "id": "review",
  "max_calls": 2,
  "steps": [
    {"id": "prices", "kind": "wind", "server_type": "SERVER", "tool_name": "TOOL", "params": {}},
    {"id": "notes", "kind": "model", "route": "reviewer", "inputs": ["prices"], "prompt": "Summarize coverage and gaps."}
  ]
}
```

The model receives the prompt and the complete results named in `inputs`. A model step feeding an `enqueue` or `simulate` step must return JSON candidates. `max_calls` counts Wind and model requests together and defaults to zero. Simulation requests use the simulation worker's own limits.

An interrupted Wind or model request counts against the budget. When `status` shows `outcome_unknown`, recover its response before continuing with `wqb agent resume review --resolve receipt.json`. Supply the Wind JSON response or a model result with a `text` field. Repeated `resume` calls leave unresolved requests paused.
