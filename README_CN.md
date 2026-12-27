# wqb-cli

本项目采用源代码可用的传染性授权协议，不属于 OSI 认可的开源许可证。协议禁止 Anthropic PBC、Claude Code、Ant Group Co., Ltd. 及其受限关联方读取源代码或使用源代码衍生物。Agent 可以代表获授权用户调用正式发布的 `wqb` CLI，只要不获得或检查源代码。完整条款见 [LICENSE](LICENSE)。

<p align="center">
  <img src="docs/assets/wqb_cli_logo.png" alt="wqb-cli" width="260">
</p>

[English](README.md) · 简体中文

`wqb` 是一个非官方的 WorldQuant BRAIN 命令行工具。你可以在终端里找字段、跑回测、查 Alpha。一次跑几百条表达式时，可以把进度存进 SQLite，中断后接着跑。

CLI 也能像 Skill 一样做**渐进式披露**。在 Agent 的常驻提示词里写一句「操作 BRAIN 时用 `wqb`，需要时逐层查 `--help`」。Agent 做到哪一步，就查那一步的参数，省下上下文来读帖子、分析回测结果。

<details>
<summary>例子：让 Agent 从本地论坛库里挑一篇帖子读</summary>

假设已经同步过论坛。Agent 先找到本地检索命令，再查只读 SQL 的参数。如果已经知道怎么查，可以直接跳到查询那一步。

```shell
wqb --help
wqb sqlitecom --help
wqb sqlitecom sql --help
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
npm install -g https://github.com/untuitivist/wqb_cli/releases/download/v0.7.3/wqb-cli-0.7.3-win32-x64.tgz
wqb --version
wqb config paths
```

**Linux x64 · glibc 2.34 及以上**

```bash
npm install -g --prefix "$HOME/.local" https://github.com/untuitivist/wqb_cli/releases/download/v0.7.3/wqb-cli-0.7.3-linux-x64.tgz
export PATH="$HOME/.local/bin:$PATH"
wqb --version
wqb config paths
```

在 Linux 上可将 `export PATH` 这一行写进 shell 启动文件。Windows 上若想指定程序目录，在 `-g` 后加 `--prefix D:\Apps\wqb`，再把该目录加入用户 `Path`。

**Python 3.10 及以上（wheel）**

在已激活的 Python 环境里安装 wheel。[其他版本](https://github.com/untuitivist/wqb_cli/releases)

```shell
python -m pip install https://github.com/untuitivist/wqb_cli/releases/download/v0.7.3/wqb_cli-0.7.3-py3-none-any.whl
wqb --version
```

</details>

### 更新和回滚

从 npm 版 0.7.0 或 0.7.1 升级时，先按上面预构建发行包的命令把 0.7.3 装到原来的目录。若在 0.7.1 开过论坛定时同步，用原参数再执行一次 `wqb community auto-sync on`，让任务跟随以后切换的版本。

从 0.7.2 起，npm 和 Python 安装都能用 `wqb upgrade` 更新。每次更新后，Release Kit 会在本机保留上一个版本。

```shell
wqb upgrade --check
wqb upgrade
```

需要回退时，运行 `wqb upgrade --rollback`。npm 安装沿用自带的 Python 和依赖。需要更新运行环境时，用原来的 `--prefix` 安装新版 `.tgz`。[更新说明](resources/docs/commands/upgrade/README.md)

## Quick Start：发一段话给 Agent，参考社区做出一个好 Alpha

装好 `wqb` 并登录（`wqb auth login`）后，直接把下面这段话发给 Agent。它会用 `wqb` 浏览 BRAIN 社区讨论、核对本账号字段权限、跑回测并按社区公认标准做针对性优化，且不会擅自提交。

```text
请使用 `wqb` CLI（不熟悉的子命令随时用 `--help` 查看）帮我参考 WorldQuant BRAIN 社区的讨论，做出一个社区公认标准下的优质 Regular Alpha：
1. 先运行 `wqb auth status` 检查登录状态；如果未登录，先停下来让我完成 `wqb auth login`。
2. 用 `wqb community`（如果本地已同步论坛库，也可以用 `wqb sqlitecom`）搜索并阅读社区里高赞、高讨论度的帖子和评论，提取社区对「好 Alpha」的评价标准以及 1–2 个有清晰经济逻辑的构造思路（务必读正文和评论，不只看标题）。
3. 选定一个经济假设，用 `wqb data fields` 和 `wqb data operators` 核对当前账号里相关字段和算子的可用性。
4. 编写合法的 FASTEXPR 回测 JSON，先用 `wqb simu create --dry-run` 校验，再运行真实回测 `wqb simu create --output result.json`。
5. 用 `wqb quick alpha-report <ALPHA_ID>` 查看完整体检（平台检查、Sharpe、Fitness、Turnover、分年表现和相关性）。如果未通过检查或指标未达到社区标准，基于经济逻辑做最多 3 轮针对性优化。
6. 最终汇报：参考的帖子 ID/链接、经济逻辑、最终表达式、回测参数、Alpha ID 和关键指标。未经我明确确认，不要执行 `wqb alpha submit`。
```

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
                        image-upload auto-sync api
wqb community auto-sync enable status disable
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

用 `python scripts/build_release.py --outdir dist/0.7.3` 构建 wheel。在目标平台（Windows 或 Linux x64）上用 Python 3.13 和 npm 运行 `python scripts/build_npm.py dist/0.7.3/wqb_cli-0.7.3-py3-none-any.whl`，`.tgz` 会生成在 wheel 旁边。

[命令文档](resources/docs/commands/README.md) · [模板校验与报告](resources/docs/commands/sqlitesimu/README.md#template-validation-and-reports) · [更新记录](CHANGELOG.md)

[wiz](https://github.com/untuitivist) · [untuitivist/wqb_cli](https://github.com/untuitivist/wqb_cli) · [源代码可用传染性授权协议](LICENSE)
