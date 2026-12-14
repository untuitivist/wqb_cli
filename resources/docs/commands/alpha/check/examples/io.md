# File IO Example

Command

```powershell
wqb api call GET "/alphas/{alpha_id}/check" --input "resources/docs/commands/alpha/check/fixtures/alpha_check_input.json" --output alpha_check_retry_after_output.json
```

Retry command:

```powershell
wqb api call GET "/alphas/{alpha_id}/check" --input "resources/docs/commands/alpha/check/fixtures/alpha_check_input.json" --output alpha_check_output.json
```

Input file

```text
resources/docs/commands/alpha/check/fixtures/alpha_check_input.json
```

Saved examples

```text
resources/docs/commands/alpha/check/outputs/alpha_check_retry_after_output.json
resources/docs/commands/alpha/check/outputs/alpha_check_output.json
```
