# auth login

Replace both email addresses with your BRAIN login. The keyring prompt keeps the password out of your shell history.

```powershell
wqb config set auth.email you@example.com
python -m keyring set wqb-cli you@example.com
wqb auth login
wqb auth status
```

Run `wqb config paths` to locate the active configuration and credentials directory. Set the requested session duration with `wqb auth login --expiry 3600`.

Successful login

- `response.status_code = 201`
- `response.body.user.id` exists
- `response.body.token.expiry > 0`
