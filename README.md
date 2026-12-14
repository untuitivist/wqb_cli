# wqb-cli

<p align="center">
  <img src="docs/assets/wqb_cli_logo.png" alt="wqb-cli" width="260">
</p>

English · [简体中文](README_CN.md)

`wqb` is an unofficial command-line client for WorldQuant BRAIN. Search for a field, run a simulation and inspect the resulting Alpha from your terminal. For a batch of expressions, save progress in SQLite and pick up where you left off.

## Install

### Copy this prompt to your agent

```text
Install the Windows x64 build of wqb-cli from https://github.com/untuitivist/wqb_cli

Check for Node.js and npm. Use the wqb-cli-*.tgz package with bundled Python.
Use the file I provide or look in the project's dist directory and GitHub Releases.
If you can't find it, ask me for the package.
On a fresh install, ask where to store the program and data. On upgrade, reuse my settings and databases.
Install the file with npm install -g. For a custom directory, use --prefix and add it to my user Path.
Set the data root with wqb config set paths.data_dir. For existing data, use the parent of community and data_all.

In a new PowerShell window, run Get-Command wqb, wqb --version and wqb config paths.
Report the executable location, version and database paths.
```

### Manual installation

**Windows x64 preview** includes its Python runtime. With Node.js and npm installed, open PowerShell in the folder containing the `.tgz`. This example puts the program on `D:` and the forum database, Scope files and simulations on `E:`.

```powershell
npm install -g --prefix D:\Apps\wqb .\wqb-cli-0.7.0-rc.1.tgz
$env:Path = "D:\Apps\wqb;$env:Path"
wqb config set paths.data_dir E:\WQB
wqb config paths
```

Add `D:\Apps\wqb` to your user `Path` for future terminals. To reuse existing data, point `paths.data_dir` at the parent of `community` and `data_all`. This setting only changes where the CLI looks. Install each new `.tgz` with the same `--prefix`. [Directory settings](resources/docs/commands/config/README.md)

**Stable Python release** requires Python 3.11 or later. These examples use an existing Conda environment named `WQBRAIN`. [All releases](https://github.com/untuitivist/wqb_cli/releases)

```powershell
conda activate WQBRAIN
$version = "0.6.3"
python -m pip install "https://github.com/untuitivist/wqb_cli/releases/download/v$version/wqb_cli-$version-py3-none-any.whl"
wqb --version
```

You can now run `wqb` from your research directory whenever the environment is active. Use `wqb upgrade --check` to check for an update and `wqb upgrade` to install it. [Upgrade options](resources/docs/commands/upgrade/README.md)

## Common commands

| Task | Command |
| --- | --- |
| Browse datasets, fields and operators | `wqb data` |
| Run a simulation or look up an existing one | `wqb simu` |
| Run batches, resume work and export PnL | `wqb sqlitesimu` |
| Inspect an Alpha, check correlations or submit it | `wqb alpha` |
| Resume research plans and inspect external evidence | `wqb agent`, `wqb evidence` |
| Read forum posts and comments | `wqb community` |
| Sync the forum, search offline or run read-only SQL | `wqb sqlitecom` |
| Find official articles and Theme calendars | `wqb help-center` |
| Explore local WebDataScope history | `wqb scope` |

<details>
<summary>All built-in commands</summary>

Each row lists a command prefix followed by its subcommands. Append `--help` at any level, for example `wqb alpha correlation prod --help`.

```text
wqb api                 stats list show params call
wqb auth                status head login logout brainlabs persona support workday
wqb account             email-change email-reverify email-verify password-change password-forgot
                        password-reset token
wqb agent               run resume status list
wqb evidence            wind-status get
wqb alpha               os-sync field-usage get list distribution lists super-selection unsubmitted walkthrough all
                        check recordsets related pnl sharpe yearly-stats performance-comparison
                        recordset patch submit correlation
wqb alpha correlation   self base prod power-pool
wqb competition         list get agreement leaderboard guidelines faq spc
wqb competition spc     submissions submission-history submission-options create-submission
                        update-submission
wqb config              paths init list get set set-secret platform competition-levels
wqb consultant          get summary datasets dos-and-donts faqs osmosis-guide visualization-tool
                        program program-language boards
wqb consultant boards   leader
wqb community           auth list topics topic get comments search user-posts user-comments
                        create update delete comment-create comment-update comment-delete
                        image-upload api
wqb community api       stats list show params call
wqb help-center         categories category sections section articles get search api
wqb help-center api     stats list show params call
wqb sqlitecom           sync search get stats status schema import sql query
wqb data                categories datasets dataset fields fields-summary dataset-search field
                        operators
wqb docs                list show
wqb event               list options get
wqb errors              envelope
wqb platform            achievements agreements captcha messages tags teams video-courses
                        achievement-icon competition-level-icon
wqb search              <query>
wqb shortcut / quick    whoami simulate alpha-report data-fields
wqb simu                options list get cancel create super-selection
wqb scope               files list show top search neutralization pickle-summary alpha-rows
wqb suggest             examples expression fastexpr fields
wqb tutorial            list pages page slug
wqb user                activity osmosis-summary osmosis-scale-status streak tags
                        submission-activity self consultant-summary messages list achievements
                        simulation-activity pyramid-alphas pyramid-multipliers agreements
                        alphas-summary messages-summary pyramid-alpha-summary teams
                        tutorial-steps tutorial-summary consultant-tutorial-summary
                        consultant-tutorial-patch get user-achievements user-activities
                        user-diversity user-alphas-options user-competitions
                        user-simulation-settings
wqb upgrade             [--check] [--version VERSION]
wqb sqlitesimu          init enqueue run resume status cancel export template-validate
                        template-report
```

</details>

## Sign in and look up a field

Use your BRAIN email address. The preview prompts for your password and saves it in the system keyring. On 0.6.3, replace the second command with `python -m keyring set wqb-cli you@example.com`.

```powershell
wqb config set auth.email you@example.com
wqb config set-secret auth.password
wqb auth login
wqb data fields --search close --region USA --delay 1 --limit 5
```

Look for the matches under `response.body.results` in the JSON output. Add `--output fields.json` to save them for a script. [Other sign-in options](resources/docs/commands/auth/login/README.md)

## Run a simulation

The package includes a USA, TOP3000, Delay 1 example that evaluates `rank(ts_delta(close, 1))`. Copy it to the current directory and preview the request offline.

```powershell
$example = wqb docs show simulations/create/fixtures/regular_fastexpr_single.json | ConvertFrom-Json
$example.text | Set-Content -Encoding utf8 close.json
wqb simu create --input close.json --dry-run
```

Edit `close.json` to try a different expression or change the settings. This command starts a live simulation and waits up to 900 seconds by default.

```powershell
wqb simu create --input close.json --output result.json
```

If the wait times out, use the `simulation_id` from the file with `wqb simu get SIMULATION_ID`. On success, `wait.response.body.alpha` holds the Alpha ID. Use it to fetch the Alpha, checks, self and production correlations, and yearly stats.

```powershell
$result = Get-Content -Raw result.json | ConvertFrom-Json
wqb quick alpha-report $result.wait.response.body.alpha --output report.json
```

Submitting the Alpha takes a separate `wqb alpha submit` command. [Simulation inputs](resources/docs/commands/simulations/create/examples/input_json.md) · [Submission](resources/docs/commands/alpha/submit/README.md)

## Run and resume a batch

Save a JSON array of objects like `close.json` as `candidates.json`. `enqueue` stores the candidates locally. Keep the `run_id` it returns, then start the worker with `resume`.

```powershell
$batch = wqb sqlitesimu enqueue candidates.json --db runs.sqlite3 | ConvertFrom-Json
$batch.run_id
wqb sqlitesimu resume $batch.run_id --db runs.sqlite3 --no-resend
```

After a restart, use `status` to find the run ID. Run `resume` with that ID and the same database to keep polling accepted simulations. Use `export` to save the results when the batch finishes.

```powershell
wqb sqlitesimu status --db runs.sqlite3
$runId = Read-Host 'run_id'
wqb sqlitesimu export $runId --db runs.sqlite3 --output batch.json
```

`SIMULATE_UNKNOWN` means the worker could not confirm whether BRAIN accepted a request. Check the platform before retrying. [Batch options](resources/docs/commands/sqlitesimu/README.md) · [Recovery](docs/simulation-recovery.md)

## Check field usage and resume an experiment

The preview can save your ACTIVE Alphas locally. Choose a starting date on the first run, then use `wqb alpha os-sync` for updates. Add `--full` to reconcile older records.

```powershell
wqb alpha os-sync --since 2026-10-01
wqb alpha field-usage --fields close,volume --quarter 2026Q4
```

To try new decay settings on measured results, export `batch.json` and save the [example plan](resources/docs/commands/agent/README.md) as `plan.json`. Run `wqb agent run plan.json --steps 1` to import the results. Continue with `wqb agent resume decay-test` and inspect the variants and their parent IDs with `wqb evidence get decay-test variants`.

## Search the forum and Help Center

```powershell
wqb community search "workflow" --limit 5
wqb help-center search "Themes" --locale en-us --limit 5
```

For repeated searches, choose a starting date and sync the forum to a local file. Subsequent syncs on the same database pick up changes.

```powershell
wqb sqlitecom sync --since 2026-01-01 --sqlite forum.sqlite3
wqb sqlitecom search "workflow" --sort votes --sqlite forum.sqlite3
```

[Forum](resources/docs/commands/community/README.md) · [Local forum database](resources/docs/commands/sqlitecom/README.md) · [Help Center](resources/docs/commands/help-center/README.md) · [WebDataScope files](resources/docs/commands/scope/README.md)

## Development

In a separate development environment, run `python -m pip install ".[dev]"` from the repository root. To test the checkout, run `python -m unittest discover -s wqb_cli/tests` from its parent directory.

To build the preview on Windows x64 with Python 3.13 and npm, run `python scripts/build_release.py --outdir dist/rc1` followed by `python scripts/build_npm.py dist/rc1/wqb_cli-0.7.0rc1-py3-none-any.whl`. Both packages land in `dist/rc1`.

[Command reference](resources/docs/commands/README.md) · [Research workflows](workflows/README.md) · [Changelog](CHANGELOG.md)

[wiz](https://github.com/untuitivist) · [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli) · [GPL-3.0-only with Commons Clause](LICENSE)
