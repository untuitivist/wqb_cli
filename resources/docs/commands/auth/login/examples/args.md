# Sign in with a system keyring

Replace both email addresses with your BRAIN login. Enter the password at the prompt.

```powershell
wqb config set auth.email you@example.com
python -m keyring set wqb-cli you@example.com
wqb auth login
```
