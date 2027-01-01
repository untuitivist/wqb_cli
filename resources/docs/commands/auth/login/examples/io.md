# File IO Example

Command

```powershell
wqb auth login --expiry 3600 --output login_output.json
```

Reference parameters

```text
resources/docs/commands/auth/login/fixtures/login_input.json
```

Saved example

```text
resources/docs/commands/auth/login/outputs/login_output.json
```

Observed result:

```json
{
  "ok": true,
  "endpoint": "/authentication",
  "response": {
    "status_code": 201,
    "body": {
      "user": {
        "id": "JL40454"
      },
      "token": {
        "expiry": 3600.0
      }
    }
  }
}
```
