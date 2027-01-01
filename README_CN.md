# wqb-cli

本项目采用源代码可用的传染性授权协议，不属于 OSI 认可的开源许可证。协议禁止 Anthropic PBC、Claude Code、Ant Group Co., Ltd. 及其受限关联方读取源代码或使用源代码衍生物。Agent 可以代表获授权用户调用正式发布的 `wqb` CLI，只要不获得或检查源代码。完整条款见 [LICENSE](LICENSE)。

<p align="center">
  <img src="docs/assets/wqb_cli_logo.png" alt="wqb-cli" width="260">
</p>

[English](README.md) · 简体中文

`wqb` 是一个非官方的 WorldQuant BRAIN 命令行工具。你可以在终端里找字段、跑回测、查 Alpha。一次跑几百条表达式时，可以把进度存进 SQLite，中断后接着跑。

像 Skill 一样，CLI 可以**渐进式披露**。知道命令就直接用，记不住命令名时，用中文、英文、参数名或接口路径都能一次找到。

```shell
wqb find 组合收益 --limit 1
wqb --help 选池
wqb find --settings-region
wqb find "GET /users/self/themes"
```

第一条会给出 `wqb alpha compare ALPHA_ID`，并提示要用未提交的 Alpha。最后一条会找到 `wqb user themes`。搜索在本机完成，默认最多列出 5 个结果，包含用法示例、常用参数和对应的 `--help`。查平台内容用 `wqb search theme --type message`。

**可以直接复制给 Agent**

> 操作 BRAIN 时优先使用 `wqb` 原生业务命令。拿不准时先用 `wqb find <任务或路径>`，缺参数再查命中命令的 `--help`。在 0.7.3 及更早的发行版上，用 `wqb <业务组> --help` 查找命令。已有原生命令能完成任务时，禁止改用 `api call GET`、自行拼接口或手写 HTTP。只有确认命令缺少所需能力时，才用通用调用，并记录缺口。`alpha get` 和 `community get` 都是原生命令。

<details>
<summary>例子：让 Agent 从本地论坛库里挑一篇帖子读</summary>

假设已经同步过论坛。先按任务找本地只读查询命令，限制为一条结果。

```shell
wqb find 只读查询 --limit 1
```

先取 3 个帖子 ID 和标题。选中一篇后，把 `POST_ID` 换成对应的 `topic_id`，再读正文和评论。

```shell
wqb sqlitecom sql --sql "SELECT topic_id, title FROM forum_topics WHERE title LIKE '%workflow%' LIMIT 3"
wqb sqlitecom get POST_ID
```

想了解同步断点时，再用 `wqb docs show sqlitecom/README.md` 读这一节文档。遇到长帖，可以给 `get` 加上 `--output post.json`，让 Agent 从文件里提取需要的段落。

</details>

## 快速下载与安装

提供两种方式：发一段话让 Agent 从最新 Release 自动安装，或直接拉取源码安装。

### 方式一：发一段话给 Agent 自动安装

```text
请从 https://github.com/untuitivist/wqb_cli/releases/latest 安装 wqb-cli。
检查系统、CPU 架构、Node.js 和 npm。Windows x64 选 win32-x64.tgz，
Linux x64（glibc 2.34 及以上）选 linux-x64.tgz，用 npm install -g 加安装包下载地址。
其他平台请用 Python 3.10 以上版本在独立环境安装同一版本的 .whl。
首次安装先问我程序和数据分别放在哪里。升级时沿用已有配置和数据库。
指定程序目录时用 npm 的 --prefix，把 Windows 的该目录或 Linux 的 bin 子目录加入 PATH。
用 wqb config set paths.data_dir 设置数据根目录，已有数据时选包含 community 和 data_all 的目录。
在新终端运行 wqb --version 和 wqb config paths，告诉我版本、程序位置和数据库路径。
```

### 方式二：从源码下载安装

需要 Git 和 Python 3.10 及以上版本。克隆时带上 `--recurse-submodules`，一并拉取 [Release Kit](third-parties/release-kit)。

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

默认数据放在 `~/.wqb`。用 `wqb config set paths.data_dir E:\WQB` 或 `wqb config set paths.data_dir /data/wqb` 指定大容量磁盘。已有数据时，选包含 `community` 和 `data_all` 的上级目录。该命令只更新路径，文件仍在原处。[目录设置](resources/docs/commands/config/README.md)

<details>
<summary>手动下载预构建发行包（自带 Python 的 npm 包 / Python wheel）</summary>

两个 npm 包都自带 Python 和依赖。装好 Node.js 和 npm 后，按系统选择一组命令。

**Windows x64 · PowerShell**

```powershell
npm install -g https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb-cli-0.7.4-win32-x64.tgz
wqb --version
wqb config paths
```

**Linux x64 · glibc 2.34 及以上**

```bash
npm install -g --prefix "$HOME/.local" https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb-cli-0.7.4-linux-x64.tgz
export PATH="$HOME/.local/bin:$PATH"
wqb --version
wqb config paths
```

在 Linux 上可将 `export PATH` 这一行写进 shell 启动文件。Windows 上若想指定程序目录，在 `-g` 后加 `--prefix D:\Apps\wqb`，再把该目录加入用户 `Path`。

**Python 3.10 及以上（wheel）**

在已激活的 Python 环境里安装 wheel。[其他版本](https://github.com/untuitivist/wqb_cli/releases)

```shell
python -m pip install https://github.com/untuitivist/wqb_cli/releases/download/v0.7.4/wqb_cli-0.7.4-py3-none-any.whl
wqb --version
```

</details>

### 更新和回滚

从 npm 版 0.7.0 或 0.7.1 升级时，先按上面预构建发行包的命令把 0.7.4 装到原来的目录。若在 0.7.1 开过论坛定时同步，用原参数再执行一次 `wqb community auto-sync on`，让任务跟随以后切换的版本。

从 0.7.2 起，npm 和 Python wheel 版都用 Release Kit 更新，成功后可以离线回滚。Python wheel 版 0.6.3 至 0.7.1 也能直接执行下面的命令。首次升级装入 Release Kit，下一次升级开始保留回滚记录。

```shell
wqb upgrade --check
wqb upgrade
wqb --version
```

需要回退时，运行 `wqb upgrade --rollback`。npm 安装沿用自带的 Python 和依赖。需要更新运行环境时，用原来的 `--prefix` 安装新版 `.tgz`。[更新说明](resources/docs/commands/upgrade/README.md)

## Quick Start：一句话让 Agent 参考社区做出好 Alpha

装好 `wqb` 并登录（`wqb auth login`）后，在新会话里直接把这一句话发给 Agent：

```text
请只用 `wqb` CLI（不看本地历史研究笔记，随时用 `--help` 查用法），先读社区高赞帖和评论搞清楚“什么是好 Alpha”以及当前平台规则，再结合我的账号权限从零独立研究、回测并迭代出一个符合社区公认标准的优质 Regular Alpha，最后给出帖子依据、经济逻辑、表达式、设置、Alpha ID 与完整体检结果（先不要提交）。
```

## 常用命令

| 想做什么 | 命令 |
| --- | --- |
| 按任务查命令 | `wqb find 塔位` |
| 查账户主题和比赛 | `wqb user themes`、`wqb competition list` |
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

## 登录，查一个字段

把邮箱换成 BRAIN 登录邮箱。第二条命令会提示输入密码，并保存在系统密钥环里。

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

第一次同步本账号的 ACTIVE Alpha 时指定起始日期，以后直接运行 `wqb alpha os-sync`。用 `--full` 复核历史状态。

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

要让这份库每 24 小时自动更新一次，运行 `wqb community auto-sync enable --sqlite forum.sqlite3`。省略 `--sqlite` 时使用配置里的论坛库。也可以改成每 6 小时或每天本地时间 08:30 同步一次。每次 `enable` 都会替换当前用户的计划。

```powershell
wqb community auto-sync enable --sqlite forum.sqlite3 --interval 6h
wqb community auto-sync enable --sqlite forum.sqlite3 --at 08:30
wqb community auto-sync status
wqb community auto-sync disable
```

Windows 任务计划程序和 Linux systemd 用户定时器会保留计划。重启后默认在登录时恢复，错过多次只补一次。要在登录前运行，启用时加 `--unattended`。Windows 会提示输入当前系统账户的密码，Linux 需先开启用户 linger。[定时同步说明](resources/docs/commands/community/README.md#scheduled-sync)

[论坛](resources/docs/commands/community/README.md) · [本地论坛库](resources/docs/commands/sqlitecom/README.md) · [官方帮助中心](resources/docs/commands/help-center/README.md) · [WebDataScope 文件](resources/docs/commands/scope/README.md)

## 开发

在单独的开发环境里，从仓库根目录运行 `python -m pip install ".[dev]"`。测试源码时，在仓库的上一级目录运行 `python -m unittest discover -s wqb_cli/tests`。

用 `python scripts/build_release.py --outdir dist/0.7.4` 构建 wheel。在目标平台（Windows 或 Linux x64）上用 Python 3.13 和 npm 运行 `python scripts/build_npm.py dist/0.7.4/wqb_cli-0.7.4-py3-none-any.whl`，`.tgz` 会生成在 wheel 旁边。

[命令文档](resources/docs/commands/README.md) · [模板校验与报告](resources/docs/commands/sqlitesimu/README.md#template-validation-and-reports) · [更新记录](CHANGELOG.md)

[wiz](https://github.com/untuitivist) · [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli) · [源代码可用传染性授权协议](LICENSE)
