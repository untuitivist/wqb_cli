# Import a forum export

Use the path to your WebDataScope `.json` or `.wqcs` file. The import merges its posts and comments into the selected database.

```powershell
wqb sqlitecom import --source export.json --sqlite forum.sqlite3
```
