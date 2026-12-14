# File IO Example

Command

```powershell
wqb simu create --input "resources/docs/commands/simulations/create/fixtures/simulation_create_input.json" --output simulation_create_output.json
```

Input file

```text
resources/docs/commands/simulations/create/fixtures/simulation_create_input.json
```

Saved example

```text
resources/docs/commands/simulations/create/outputs/simulation_create_output.json
```

Observed result shape:

```json
{
  "create_classification": {
    "status_code": 201,
    "reason": "simulation_created_waiting_for_results",
    "message": "201 Created, waiting for results..."
  },
  "classification": {
    "ok": true,
    "status": "COMPLETE",
    "reason": "simulation_finished"
  }
}
```

The output keeps the initial `201 Created` under `create`, but the command does not stop there. It waits up to `--max-wait-seconds` and reports final success or failure under `classification`.
