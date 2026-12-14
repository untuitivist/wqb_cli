# Save an import receipt

```powershell
wqb sqlitecom import --source export.json --sqlite forum.sqlite3 --output import.json
wqb sqlitecom status --sqlite forum.sqlite3
```

`import.json` contains the receipt. `forum.sqlite3` contains the searchable records.
