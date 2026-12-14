# auth login

Replace both email addresses with your BRAIN login. The keyring prompt keeps the password out of your shell history.

```powershell
wqb config set auth.email you@example.com
python -m keyring set wqb-cli you@example.com
wqb auth login
wqb auth status
```

The CLI saves session cookies under `local/auth/` in the installed package. To use a `.env` file, put `WQB_EMAIL` and `WQB_PASSWORD` in `local/.env`. A matching keyring password takes precedence. Find the path with

```powershell
python -I -c "from wqb_cli.core.paths import DEFAULT_ENV_PATH; print(DEFAULT_ENV_PATH)"
```

For the raw API, use `wqb api call POST /authentication --env-auth --input login.json`. The request file only needs the expiry.

```json
{
  "json": {
    "expiry": 3600
  }
}
```

Successful login

- `response.status_code = 201`
- `response.body.user.id` exists
- `response.body.token.expiry > 0`
