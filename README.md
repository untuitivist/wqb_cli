# wqb-cli

This project uses a source-available reciprocal license. It is not an OSI-approved open-source license. The license prohibits source access and source-derived use by Anthropic PBC, Claude Code, Ant Group Co., Ltd., and their covered affiliates. An agent may invoke an officially released `wqb` CLI as an external command for an authorized user without receiving or inspecting the source code. See [LICENSE](LICENSE) for the complete terms.

<p align="center">
  <img src="docs/assets/wqb_cli_logo.png" alt="wqb-cli" width="260">
</p>

English · [简体中文](README_CN.md)

`wqb` is an unofficial command-line client for WorldQuant BRAIN. Search for a field, run a simulation and inspect the resulting Alpha from your terminal. For a batch of expressions, save progress in SQLite and pick up where you left off.

Like a Skill, the CLI supports **progressive disclosure**. Run a known command directly. If you only know the task, an option or an API path, search the installed commands in English or Chinese.

```shell
wqb find "portfolio impact" --limit 1
wqb --help "Super Alpha selection"
wqb find --settings-region
wqb find "GET /users/self/themes"
```

The first lookup suggests `wqb alpha compare ALPHA_ID` and explains that it takes an unsubmitted Alpha. The last finds `wqb user themes`. Offline search shows up to five matches by default, with examples, useful options and a direct help command. For online content, use `wqb search theme --type message`.

**Copy into your agent instructions**

> Use native `wqb` commands for BRAIN. When unsure, run `wqb find <task or path>` and use the matching command's `--help` for any missing details. On releases through 0.7.3, look up commands with `wqb <group> --help`. Use `api call`, custom URLs or direct HTTP only for a confirmed gap in a native command. Record the missing capability. Both `alpha get` and `community get` are native commands.

<details>
<summary>How would an agent pick one post to read from the local forum database?</summary>

After syncing the forum, look up the read-only SQL command with a single result.

```shell
wqb find "sqlitecom sql" --limit 1
```

First fetch just three post IDs and titles. Pick one and replace `POST_ID` with its `topic_id` to read the post and comments.

```shell
wqb sqlitecom sql --sql "SELECT topic_id, title FROM forum_topics WHERE title LIKE '%workflow%' LIMIT 3"
wqb sqlitecom get POST_ID
```

For details on sync checkpoints, `wqb docs show sqlitecom/README.md` opens just that command's guide. For a long thread, add `--output post.json` to `get` and let the agent extract the relevant passages from the file.

</details>

## Quick Install

Choose either an agent-driven install from the latest release or a direct source install.

### Option 1: Send this prompt to your agent

```text
Install wqb-cli from https://github.com/untuitivist/wqb_cli/releases/latest
Check the OS, CPU architecture, Node.js and npm. Choose the asset ending in win32-x64.tgz
for Windows x64 or linux-x64.tgz for Linux x64 with glibc 2.34 or later.
Run npm install -g with the asset URL. On other platforms, install the wheel in a Python 3.10+ virtual environment.
On a fresh install, ask where to store the program and data. On upgrade, reuse my settings and databases.
For a custom npm prefix, use --prefix and add the prefix on Windows or its bin directory on Linux to PATH.
Set the data root with wqb config set paths.data_dir. For existing data, use the parent of community and data_all.
Run wqb --version and wqb config paths in a new terminal.
Report the executable location, version and database paths.
```

### Option 2: Install from source

Requires Git and Python 3.10+. Include `--recurse-submodules` so [Release Kit](third-parties/release-kit) is fetched alongside the repository.

```shell
git clone --recurse-submodules https://github.com/untuitivist/wqb_cli.git
cd wqb_cli
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Linux / macOS:        source .venv/bin/activate
python -m pip install .
wqb --version
wqb config paths
```

Data defaults to `~/.wqb`. To use another drive, run `wqb config set paths.data_dir E:\WQB` or `wqb config set paths.data_dir /data/wqb`. To reuse existing data, select the parent of `community` and `data_all`. Changing the setting leaves files in place. [Directory settings](resources/docs/commands/config/README.md)

<details>
<summary>Prebuilt release packages (npm with bundled Python / Python wheel)</summary>

Both npm packages include Python and its dependencies. With Node.js and npm installed, run the commands for your platform.

**Windows x64 · PowerShell**

```powershell
npm install -g https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb-cli-0.7.4-win32-x64.tgz
wqb --version
wqb config paths
```

**Linux x64 · glibc 2.34 or later**

```bash
npm install -g --prefix "$HOME/.local" https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb-cli-0.7.4-linux-x64.tgz
export PATH="$HOME/.local/bin:$PATH"
wqb --version
wqb config paths
```

On Linux, add the `export PATH` line to your shell profile. To choose a Windows install directory, add `--prefix D:\Apps\wqb` after `-g` and put that directory on your user `Path`.

**Python 3.10 or later (wheel)**

Install the wheel in your active Python environment. [All releases](https://github.com/untuitivist/wqb_cli/releases)

```shell
python -m pip install https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb_cli-0.7.4-py3-none-any.whl
wqb --version
```

</details>

### Updates and rollback

If you use npm version 0.7.0 or 0.7.1, install 0.7.4 with the prebuilt commands above and your original prefix. If you scheduled forum syncs in 0.7.1, run `wqb community auto-sync on` once with your original options so the worker follows future updates.

Starting with 0.7.2, both npm and Python wheel installs use Release Kit. After a successful update, you can restore the previous version offline. Python wheels from 0.6.3 through 0.7.1 also support the commands below. Their first upgrade installs Release Kit, and the next upgrade starts the rollback history.

```shell
wqb upgrade --check
wqb upgrade
wqb --version
```

Run `wqb upgrade --rollback` to restore the previous local version. npm updates reuse the bundled Python and dependencies. To refresh the runtime, install a new `.tgz` with the original `--prefix`. [Upgrade options](resources/docs/commands/upgrade/README.md)

## Quick Start: One Sentence to a Community-Backed Alpha

Once `wqb` is installed and signed in (`wqb auth login`), send this single prompt to your agent in a clean session:

```text
Using only the `wqb` CLI (do not read local research notes; check `--help` as needed), first read high-signal BRAIN community posts and comments to understand what makes a good Alpha and current platform rules, then research, simulate, and iterate from scratch to produce one community-standard Regular Alpha using my account's available fields, and report the source posts, economic rationale, expression, settings, Alpha ID, and full report (do not submit yet).
```

## Common commands

| Task | Command |
| --- | --- |
| Find a command by task | `wqb find pyramids` |
| List themes and competitions | `wqb user themes`, `wqb competition list` |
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
wqb find                <task, option or API path> [--limit N]
wqb api                 stats list show params call
wqb auth                status head login logout brainlabs persona support workday
wqb account             email-change email-reverify email-verify password-change password-forgot
                        password-reset token proto-user
wqb agent               run resume status list
wqb evidence            wind-status get
wqb alpha               os-sync field-usage get list distribution lists super-selection unsubmitted walkthrough all
                        check recordsets related pnl sharpe yearly-stats performance-comparison
                        recordset patch submit correlation submit-status tutorial turnover
                        compare competition-compare team-compare
wqb alpha correlation   self base prod power-pool
wqb competition         list get agreement leaderboard guidelines faq spc submissions upload
                        accept reject icon banner
wqb competition spc     submissions submission-history submission-options create-submission
                        update-submission
wqb config              paths init list get set set-secret platform competition-levels
wqb consultant          get summary datasets dos-and-donts faqs osmosis-guide visualization-tool
                        program program-language boards
wqb consultant boards   list leader spc genius
wqb community           auth me list topics topic get comment comments search user-posts user-comments
                        create update delete comment-create comment-update comment-delete
                        image-upload auto-sync api
wqb community auto-sync enable status disable
wqb community api       stats list show params call
wqb help-center         categories category sections section articles get search api
wqb help-center api     stats list show params call
wqb sqlitecom           sync search get stats status schema import sql query
wqb data                visualize categories datasets dataset fields fields-summary dataset-search field
                        operators
wqb docs                search list show
wqb event               list options get
wqb errors              envelope
wqb platform            achievements agreements captcha messages tags teams video-courses
                        achievement-icon competition-level-icon message mark-read message-update
                        agreement privacy-policy referral-agreement agreement-accept agreement-reject
wqb search              <query>
wqb shortcut / quick    whoami simulate alpha-report data-fields
wqb simu                options list get cancel create super-selection
wqb scope               files list show top search neutralization pickle-summary alpha-rows
wqb suggest             examples expression fastexpr fields
wqb tag                 options get create update delete inner self
wqb team                get options agreement create update replace accept reject terminate
wqb tutorial            list pages page slug
wqb user                activity osmosis-summary osmosis-scale-status streak tags
                        submission-activity self consultant-summary messages list achievements
                        simulation-activity pyramid-alphas pyramid-multipliers agreements
                        alphas-summary messages-summary pyramid-alpha-summary teams
                        tutorial-steps tutorial-summary consultant-tutorial-summary
                        consultant-tutorial-patch get user-achievements user-activities
                        user-diversity user-alphas-options user-competitions
                        user-simulation-settings themes profile consultant researcher user-alphas
                        osmosis-scale resume simulation-settings-set simulation-settings-options
                        messages-summary-patch tutorial-update tutorial-start update
wqb upgrade             [--check] [--version VERSION | --rollback]
wqb sqlitesimu          init enqueue run resume status cancel export template-validate
                        template-report
```

</details>

## Sign in and look up a field

Use your BRAIN email address. The second command prompts for your password and saves it in the system keyring.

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

Choose a starting date to save your ACTIVE Alphas locally, then use `wqb alpha os-sync` for updates. Add `--full` to reconcile older records.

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

Run `wqb community auto-sync enable --sqlite forum.sqlite3` to refresh that file every 24 hours. Omit `--sqlite` to use your configured forum database. Each `enable` replaces your schedule. For example, switch to every six hours or to 08:30 local time each day.

```powershell
wqb community auto-sync enable --sqlite forum.sqlite3 --interval 6h
wqb community auto-sync enable --sqlite forum.sqlite3 --at 08:30
wqb community auto-sync status
wqb community auto-sync disable
```

Windows Task Scheduler and Linux systemd user timers retain the schedule across restarts. By default, syncing resumes at sign-in with one catch-up for missed runs. Add `--unattended` for operation before sign-in. Windows prompts for your Windows account password. Linux requires user lingering. [Scheduled sync](resources/docs/commands/community/README.md#scheduled-sync)

[Forum](resources/docs/commands/community/README.md) · [Local forum database](resources/docs/commands/sqlitecom/README.md) · [Help Center](resources/docs/commands/help-center/README.md) · [WebDataScope files](resources/docs/commands/scope/README.md)

## Development

In a separate development environment, run `python -m pip install ".[dev]"` from the repository root. To test the checkout, run `python -m unittest discover -s wqb_cli/tests` from its parent directory.

Build the wheel with `python scripts/build_release.py --outdir dist/0.7.4`. On the target platform (Windows or Linux x64), use Python 3.13 and npm to run `python scripts/build_npm.py dist/0.7.4/wqb_cli-0.7.4-py3-none-any.whl`. The `.tgz` lands beside the wheel.

[Command reference](resources/docs/commands/README.md) · [Template validation and reports](resources/docs/commands/sqlitesimu/README.md#template-validation-and-reports) · [Changelog](CHANGELOG.md)

[wiz](https://github.com/untuitivist) · [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli) · [Source-Available Reciprocal License](LICENSE)
