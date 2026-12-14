# config

Run `wqb config paths` to see the effective files for this installation. The npm build uses `~/.wqb`, and Python installs default to `wqb_cli/local`. Set `WQB_HOME` to choose a different home for config, cookies and `.env`.

```powershell
wqb config set paths.data_dir "E:\Research Data"
wqb config paths
```

Use the parent of `community/community.sqlite3` and `data_all/`. The setting is saved as an absolute path for future commands. Existing files stay in place. `wqb config set paths.data_dir null` resets it.

Explicit file options such as `--sqlite` or `--db` take priority. Next comes `WQB_COMMUNITY_SQLITE` for the forum, then `WQB_DATA_DIR`, then `paths.data_dir`. With no override the CLI stores data in its home.

Commands:

- `wqb config init`: create default local config.
- `wqb config list`: print config.
- `wqb config get <key>`: read one dot-key.
- `wqb config set <key> <value>`: set one dot-key.
- `wqb config set-secret auth.password` prompts for a password and stores it in the system keyring.
- `wqb config platform`: call platform `GET /configuration`.
- `wqb config competition-levels`: call `GET /competition-levels`.

Secrets are not written into `config.json`.
The config only stores keyring service and username metadata.

