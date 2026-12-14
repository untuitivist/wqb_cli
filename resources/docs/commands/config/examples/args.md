# Argument Examples

Initialize config:

```powershell
wqb config init
```

Set defaults:

```powershell
wqb config set defaults.region USA
wqb config set defaults.delay 1
```

Set auth email:

```powershell
wqb config set auth.email user@example.com
```

Store password in keyring:

```powershell
python -m keyring set wqb-cli user@example.com
```

Login using keyring/config/env fallback:

```powershell
wqb auth login
```

