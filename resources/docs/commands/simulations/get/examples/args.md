# Direct Argument Example

Command

```powershell
wqb simu get 2nFEcbbu55rausiX9XkI2d --output simulation_get_existing_output.json
```

Equivalent explicit 15-minute cap:

```powershell
wqb simu get 2nFEcbbu55rausiX9XkI2d --max-wait-seconds 900 --output simulation_get_existing_output.json
```

Saved example

```text
resources/docs/commands/simulations/get/outputs/simulation_get_existing_output.json
```

Observed result:

```json
{
  "id": "2nFEcbbu55rausiX9XkI2d",
  "status": "COMPLETE",
  "alpha": "YPNOpk3W",
  "wait_timed_out": false,
  "max_wait_seconds": 900.0
}
```
