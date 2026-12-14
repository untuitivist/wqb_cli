# Direct Argument Example

Command

```powershell
wqb alpha recordsets YPNOpk3W --max-wait-seconds 900 --output recordsets_list_output.json
```

Saved example

```text
resources/docs/commands/alpha/recordsets/outputs/recordsets_list_output.json
```

Observed result:

```json
{
  "count": 19,
  "results": [
    "pnl",
    "sharpe",
    "turnover",
    "yearly-stats",
    "sharpe-by-sector",
    "sharpe-by-capitalization"
  ]
}
```
