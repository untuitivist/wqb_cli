# docs

Find a command by task, option or endpoint. `wqb find`, `wqb --help <task>` and `wqb docs search` use the same offline index of the installed CLI and plugins. `wqb search` searches BRAIN online.

Start with one result. The `count` field reports all matches. Each result gives the full command and help invocation, with an example and common options where available. Replace placeholder IDs with your own.

```text
wqb find "portfolio impact" --limit 1
wqb --help 论坛定时同步
wqb docs search "GET /users/self/activities/base-payment"
wqb find alpha list --settings-region
wqb find -- --limit
```

An HTTP method distinguishes operations on the same path. For example, `wqb find GET /alphas/ABC/submit` finds the status read. `wqb find POST /alphas/ABC/submit` finds submission. Both searches are offline.

Use native commands for covered requests. A generic `api call` prints any matching native command to stderr and preserves JSON on stdout. If an option is missing, check the command's `--param` support before using a fallback.

## Read a guide

- `wqb docs list`: list documented command nodes and example files.
- `wqb docs show <path>`: print one documentation file as JSON.

```powershell
wqb docs list
wqb docs show shortcut/README.md
```

