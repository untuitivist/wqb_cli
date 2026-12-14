# wqb-cli

<p align="center">
  <img src="docs/assets/wqb_cli_logo.png" alt="wqb-cli" width="260">
</p>

[English](README.md) · 简体中文

`wqb` 是一个非官方的 WorldQuant BRAIN 命令行工具。你可以在终端里找字段、跑回测、查 Alpha。一次跑几百条表达式时，可以把进度存进 SQLite，中断后接着跑。

## 安装

### 直接复制给 Agent 安装

```text
请帮我安装 wqb-cli 的 Windows x64 版，项目在 https://github.com/untuitivist/wqb_cli

检查 Node.js 和 npm，使用自带 Python 的 wqb-cli-*.tgz。
优先用我提供的包，也可以在项目的 dist 目录或 GitHub Releases 里找。找不到就问我要。
首次安装时先问我程序和数据分别放在哪里。升级时沿用已有配置和数据库。
用 npm install -g 安装该文件。指定程序目录时加 --prefix，并将该目录加入用户 Path。
用 wqb config set paths.data_dir 设置数据根目录。已有数据时选包含 community 和 data_all 的目录。

在新开的 PowerShell 中运行 Get-Command wqb、wqb --version 和 wqb config paths，
告诉我实际调用的程序、版本和数据库路径。
```

### 手动安装

**Windows x64 预览版**带有 Python 运行时。装好 Node.js 和 npm 后，在 `.tgz` 所在目录打开 PowerShell。下面把程序装到 `D:\Apps\wqb`，把论坛库、Scope 文件和回测数据放到 `E:\WQB`。

```powershell
npm install -g --prefix D:\Apps\wqb .\wqb-cli-0.7.0-rc.1.tgz
$env:Path = "D:\Apps\wqb;$env:Path"
wqb config set paths.data_dir E:\WQB
wqb config paths
```

把 `D:\Apps\wqb` 加入用户 `Path` 后，新终端也能直接运行 `wqb`。已有数据时，指定包含 `community` 和 `data_all` 的上级目录即可。切换目录只更新配置。升级时用相同的 `--prefix` 安装新版 `.tgz`。[目录设置](resources/docs/commands/config/README.md)

**Python 稳定版**需要 Python 3.11 或更高版本。已有 `WQBRAIN` 环境时可以这样安装。[其他版本](https://github.com/untuitivist/wqb_cli/releases)

```powershell
conda activate WQBRAIN
$version = "0.6.3"
python -m pip install "https://github.com/untuitivist/wqb_cli/releases/download/v$version/wqb_cli-$version-py3-none-any.whl"
wqb --version
```

以后在研究目录里激活环境就可以用 `wqb`。运行 `wqb upgrade --check` 查看更新，`wqb upgrade` 安装新版。[更新说明](resources/docs/commands/upgrade/README.md)

## 常用命令

| 想做什么 | 命令 |
| --- | --- |
| 查数据集、字段和算子 | `wqb data` |
| 回测一条表达式，或查询已有回测 | `wqb simu` |
| 批量回测、断点续跑、导出 PnL | `wqb sqlitesimu` |
| 查 Alpha、检查相关性、正式提交 | `wqb alpha` |
| 保存研究进度、读取外部证据 | `wqb agent`、`wqb evidence` |
| 搜论坛帖子和评论 | `wqb community` |
| 把论坛同步到本地，离线检索或执行只读 SQL | `wqb sqlitecom` |
| 查官方说明和 Theme 日历 | `wqb help-center` |
| 查本地 WebDataScope 历史数据 | `wqb scope` |

<details>
<summary>展开完整命令树</summary>

每行左侧是命令前缀，右侧是可选的子命令。用 `wqb alpha correlation prod --help` 这样的命令查看参数。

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

## 登录，查一个字段

把邮箱换成 BRAIN 登录邮箱。预览版的第二条命令会提示输入密码，保存在系统密钥环里。使用 0.6.3 时，把它换成 `python -m keyring set wqb-cli you@example.com`。

```powershell
wqb config set auth.email you@example.com
wqb config set-secret auth.password
wqb auth login
wqb data fields --search close --region USA --delay 1 --limit 5
```

在返回的 JSON 里看 `response.body.results`。要把结果交给脚本处理，在命令末尾加 `--output fields.json`。[其他登录方式](resources/docs/commands/auth/login/README.md)

## 跑一次回测

安装包里有一份 USA、TOP3000、Delay 1 的例子，表达式是 `rank(ts_delta(close, 1))`。先把它存到当前目录，预览要发给 BRAIN 的请求。

```powershell
$example = wqb docs show simulations/create/fixtures/regular_fastexpr_single.json | ConvertFrom-Json
$example.text | Set-Content -Encoding utf8 close.json
wqb simu create --input close.json --dry-run
```

打开 `close.json` 就能改表达式和参数。运行下面这条命令会发起真实回测，默认最多等待 900 秒。

```powershell
wqb simu create --input close.json --output result.json
```

`simulation_id` 是这次回测的编号。等待超时后，用 `wqb simu get 回测编号` 继续查询。成功后，`wait.response.body.alpha` 是生成的 Alpha ID。用它查详情、平台检查结果、自相关、生产相关性和年度表现。

```powershell
$result = Get-Content -Raw result.json | ConvertFrom-Json
wqb quick alpha-report $result.wait.response.body.alpha --output report.json
```

正式提交需要单独执行 `wqb alpha submit`。[回测输入示例](resources/docs/commands/simulations/create/examples/input_json.md) · [提交说明](resources/docs/commands/alpha/submit/README.md)

## 批量回测和续跑

把多份与 `close.json` 同格式的对象放进一个 JSON 数组，保存为 `candidates.json`。`enqueue` 先把候选写到本地，`resume` 开始跑。记下第一条命令返回的 `run_id`。

```powershell
$batch = wqb sqlitesimu enqueue candidates.json --db runs.sqlite3 | ConvertFrom-Json
$batch.run_id
wqb sqlitesimu resume $batch.run_id --db runs.sqlite3 --no-resend
```

关过终端的话，先用 `status` 找回 `run_id`。用同一个数据库和编号执行 `resume`，已受理的回测会继续轮询。完成后用 `export` 导出结果。

```powershell
wqb sqlitesimu status --db runs.sqlite3
$runId = Read-Host 'run_id'
wqb sqlitesimu export $runId --db runs.sqlite3 --output batch.json
```

`SIMULATE_UNKNOWN` 表示请求发出后没能确认平台是否受理，需要先核对平台记录。[批量回测](resources/docs/commands/sqlitesimu/README.md) · [中断恢复](docs/simulation-recovery.md)

## 查字段用过几次，接着做上次的实验

预览版可以把本账号的 ACTIVE Alpha 同步到本地。第一次指定起始日期，以后直接运行 `wqb alpha os-sync`。用 `--full` 复核历史状态。

```powershell
wqb alpha os-sync --since 2026-10-01
wqb alpha field-usage --fields close,volume --quarter 2026Q4
```

要用一批回测结果试几个新的 decay，先导出 `batch.json`，按[研究计划示例](resources/docs/commands/agent/README.md)写好 `plan.json`。`wqb agent run plan.json --steps 1` 执行第一步，`wqb agent resume decay-test` 接着执行。用 `wqb evidence get decay-test variants` 查看变体和来源。

## 搜论坛和官方文档

```powershell
wqb community search "workflow" --limit 5
wqb help-center search "Themes" --locale en-us --limit 5
```

经常查同一批帖子时，可以指定一个起始日期，先同步到本地。下次对同一文件运行 `sync` 就会增量更新。

```powershell
wqb sqlitecom sync --since 2026-01-01 --sqlite forum.sqlite3
wqb sqlitecom search "workflow" --sort votes --sqlite forum.sqlite3
```

[论坛](resources/docs/commands/community/README.md) · [本地论坛库](resources/docs/commands/sqlitecom/README.md) · [官方帮助中心](resources/docs/commands/help-center/README.md) · [WebDataScope 文件](resources/docs/commands/scope/README.md)

## 开发

在单独的开发环境里，从仓库根目录运行 `python -m pip install ".[dev]"`。测试源码时，在仓库的上一级目录运行 `python -m unittest discover -s wqb_cli/tests`。

在 Windows x64 上使用 Python 3.13 和 npm 构建预览包。先运行 `python scripts/build_release.py --outdir dist/rc1`，再运行 `python scripts/build_npm.py dist/rc1/wqb_cli-0.7.0rc1-py3-none-any.whl`。两个包都在 `dist/rc1`。

[命令文档](resources/docs/commands/README.md) · [研究流程](workflows/README.md) · [更新记录](CHANGELOG.md)

[wiz](https://github.com/untuitivist) · [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli) · [GPL-3.0-only 附 Commons Clause](LICENSE)
