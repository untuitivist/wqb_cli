# Preview a Super Alpha selection

Use the default GET method to inspect the selected pool. The selection limit caps the pool. The page limit controls how many rows to return at once.

```text
wqb simu super-selection --selection own --region USA --universe TOP3000 --delay 1 --selection-handling POSITIVE --selection-limit 10 --limit 3
```

Use `--dry-run` to inspect the request offline. For a saved selection, pass `--input request.json` with a `params` object. Named options override `--param` and file values. The January 2027 OPTIONS response advertised GET, HEAD and OPTIONS. The legacy POST option remains available for older integrations.
