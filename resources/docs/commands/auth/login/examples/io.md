# File IO Example

Command

```powershell
wqb api call POST /authentication --env-auth --input "resources/docs/commands/auth/login/fixtures/login_input.json" --output login_output.json
```

Input file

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

