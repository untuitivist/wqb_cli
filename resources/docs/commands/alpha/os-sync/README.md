# OS Alpha sync and field usage

```powershell
wqb alpha os-sync --since 2026-10-01
wqb alpha os-sync
wqb alpha field-usage --fields close,volume --quarter 2026Q4
wqb alpha os-sync --full
```

The first sync reads your ACTIVE Alphas by `dateSubmitted`, starting in 2000 if you omit `--since`. A later sync overlaps one day with the previous sync. Use `--full` to refresh the entire saved period, including older submissions that left ACTIVE. An earlier `--since` extends the period. Incomplete pages roll back the refresh.

Both commands accept `--settings-region`, `--settings-delay` and `--db`. Each region and delay combination has its own sync window. Use a separate database for each BRAIN account.

`field-usage` works offline. Quarters follow New York submission time. Each field counts once per Alpha across regular, selection and combo code. `by_quarter` lists matching IDs. The search matches identifiers, skips quoted text and comments, and can count a local variable with the same name as a field. Check `coverage` and `missing_code` when interpreting a zero.
