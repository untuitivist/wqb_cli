"""Search the installed argparse tree, including plugins, without network access."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from urllib.parse import urlsplit

from ..core.io import write_json

# Terms users ask for that aren't in the command names or option descriptions.
# Examples use stand-in IDs, local reads or previews.
TOPICS = {
    "search": ("主题公告 搜索公告 平台搜索 搜索平台 theme announcements", "theme --type message --limit 10"),
    "user themes": ("主题 当前主题 当期主题 主题活动 current themes", ""),
    "user messages": ("消息 通知 公告 announcements notifications inbox", "--limit 10"),
    "user activity": ("付款 基础付款 其他付款 报酬 收益明细 基础报酬 base payment other payment referrals", "base-payment"),
    "user pyramid-alphas": ("塔位 金字塔 塔位缺口 pyramids tower count", "--start-date 2026-10-01 --end-date 2027-01-01"),
    "user pyramid-multipliers": ("塔位倍率 金字塔乘数 multipliers", ""),
    "user osmosis-summary": ("分配 积分 渗透 osmosis points", ""),
    "user osmosis-scale-status": ("积分缩放进度 scale status", ""),
    "user consultant-summary": ("顾问统计 顾问等级 consultant summary", ""),
    "user profile": ("用户资料 个人资料", ""),
    "user user-diversity": ("多样性 grouping diversity", "self"),
    "user self": ("账号 账户信息 whoami", ""),
    "user submission-activity": ("提交历史 提交记录 最近提交", ""),
    "user simulation-activity": ("回测次数 回测活动 回测历史 回测记录 simulation history", ""),
    "user user-competitions": ("我的比赛 参加的比赛 参赛记录", "self"),
    "user tags": ("标签 列表 我的标签", ""),
    "user teams": ("团队 队伍 我的团队 我的队伍", ""),
    "user resume": ("简历 下载简历", "--save-as resume.pdf --dry-run"),
    "user researcher": ("研究员 研究员表现", ""),
    "user consultant": ("顾问表现", ""),
    "user simulation-settings-options": ("默认回测设置 模拟参数", ""),
    "user simulation-settings-set": ("保存回测设置 修改回测设置", "--input settings.json --dry-run"),
    "account proto-user": ("注册账户 注册账号", "--input registration.json --dry-run"),
    "platform message": ("消息详情 单条消息", "MESSAGE_ID"),
    "platform mark-read": ("标为已读 已读消息", "MESSAGE_ID --dry-run"),
    "platform agreements": ("协议 协议列表", ""),
    "platform agreement": ("查看协议 协议详情", "AGREEMENT_ID"),
    "platform agreement-accept": ("接受协议 同意协议", "AGREEMENT_ID --dry-run"),
    "platform agreement-reject": ("拒绝协议", "AGREEMENT_ID --dry-run"),
    "team get": ("团队详情 队伍详情", "TEAM_ID"),
    "team agreement": ("团队协议 队伍协议 组队协议", "TEAM_ID"),
    "team create": ("创建团队 创建队伍 创建比赛队伍 组队", "--input team.json --dry-run"),
    "team update": ("编辑团队 修改队伍", "TEAM_ID --input team.json --dry-run"),
    "team accept": ("加入团队 接受邀请", "TEAM_ID --dry-run"),
    "team reject": ("拒绝邀请", "TEAM_ID --dry-run"),
    "team terminate": ("退出团队 退出队伍 结束组队", "TEAM_ID --dry-run"),
    "tag get": ("标签详情", "TAG_ID"),
    "tag create": ("新建标签 创建标签", "--input tag.json --dry-run"),
    "tag update": ("标签更新 修改标签 编辑标签 标签改名", "TAG_ID --input tag.json --dry-run"),
    "tag delete": ("删除标签", "TAG_ID --dry-run"),
    "tag inner": ("组内相关性 标签相关性", "TAG_ID"),
    "tag self": ("标签自相关", "TAG_ID"),
    "consultant boards genius": ("天才积分 排名 Genius ranking 季度榜 排行榜 GM", "--aggregate user --limit 10"),
    "consultant boards leader": ("顾问排名 顾问榜 leaderboard", "--limit 10"),
    "competition list": ("比赛 竞赛 competitions contests", "--limit 10"),
    "competition get": ("比赛详情 竞赛详情", "COMPETITION_ID"),
    "competition agreement": ("比赛协议 竞赛协议 参赛协议", "COMPETITION_ID"),
    "competition accept": ("接受比赛协议 同意参赛协议", "COMPETITION_ID --dry-run"),
    "competition reject": ("拒绝比赛协议 拒绝参赛协议", "COMPETITION_ID --dry-run"),
    "competition icon": ("比赛图标 竞赛图标", "COMPETITION_ID --save-as icon.svg --dry-run"),
    "competition banner": ("比赛横幅 竞赛横幅", "COMPETITION_ID --save-as banner.svg --dry-run"),
    "competition leaderboard": ("比赛排名 竞赛排名 成绩排名 竞赛榜单 排行榜 ranking", "COMPETITION_ID --limit 10"),
    "competition submissions": ("比赛提交 竞赛提交 比赛提交列表 参赛作品", "COMPETITION_ID --limit 10"),
    "competition upload": ("比赛上传 文件提交 上传文件", "COMPETITION_ID --file entry.csv --description Example --dry-run"),
    "competition spc create-submission": ("提交提示词 创建预测", "--input prompt.json --dry-run"),
    "competition spc submissions": ("SPC 提交记录 提交列表 prompt", "--limit 10"),
    "competition spc submission-options": ("SPC 模型列表 模型选项 SPC模型 modelFamily prompt schema", ""),
    "competition spc submission-history": ("SPC 权重历史 weight history", "SUBMISSION_ID"),
    "alpha get": ("因子详情 Alpha详情 表达式 代码 alpha details expression", "ALPHA_ID"),
    "alpha tutorial": ("因子教程 Alpha教程", "ALPHA_ID"),
    "alpha submit": ("提交 正式提交 提交因子", "--help"),
    "alpha list": ("我的因子 我的Alpha 搜索因子 已提交 待提交 未提交 筛选 alpha list", "--limit 5"),
    "alpha compare": ("组合收益 组合对比 组合表现 组合影响 组合的影响 边际收益 提交前后 portfolio impact before after performance", "ALPHA_ID"),
    "alpha team-compare": ("团队组合 团队收益", "TEAM_ID ALPHA_ID"),
    "alpha competition-compare": ("比赛组合 比赛收益", "COMPETITION_ID ALPHA_ID"),
    "alpha turnover": ("换手率 换手", "ALPHA_ID"),
    "alpha pnl": ("收益曲线 累计盈亏 profit loss", "ALPHA_ID"),
    "alpha yearly-stats": ("分年 年度 逐年表现", "ALPHA_ID"),
    "alpha check": ("提交检查 体检", "ALPHA_ID"),
    "alpha submit-status": ("提交状态 查询提交结果", "ALPHA_ID"),
    "alpha correlation prod": ("生产相关性 生产相关 pc prod production correlation", "ALPHA_ID"),
    "alpha correlation self": ("自相关 自身相关性 sc self correlation", "ALPHA_ID"),
    "alpha correlation power-pool": ("强池相关性 power pool correlation", "ALPHA_ID"),
    "alpha field-usage": ("字段使用次数 字段使用情况 字段统计 用过几次 OS 字段频次", "--fields close,volume"),
    "alpha os-sync": ("同步已提交 OS 同步", "--help"),
    "simu options": ("回测设置 回测选项 可选范围 simulation settings", ""),
    "simu create": ("回测 模拟 单次回测 运行回测 simulate", "--input alpha.json --dry-run"),
    "simu get": ("回测状态 回测结果 simulation results", "SIMULATION_ID"),
    "simu super-selection": (
        "选池 选池预览 预览选池 超级因子 own Super selection preview Super Alpha selection",
        "--selection own --region USA --delay 1 --universe TOP3000 --selection-handling POSITIVE --selection-limit 10 --limit 3",
    ),
    "sqlitesimu run": ("批量回测 批量模拟 batch simulation", "--help"),
    "sqlitesimu resume": ("断点续跑 回测断点续跑 恢复回测 继续回测", "--help"),
    "sqlitesimu status": ("队列状态 批次状态", "--help"),
    "sqlitesimu export": ("导出 结果导出", "--help"),
    "data datasets": ("数据集 数据源", "--region USA --delay 1 --limit 5"),
    "data fields": ("字段 搜索字段 查字段 数据字段 data fields", "--search close --region USA --delay 1 --limit 5"),
    "data field": ("字段详情", "close"),
    "data visualize": ("字段可视化", "close --instrument-type EQUITY --region USA --delay 1 --universe TOP3000 --dry-run"),
    "data operators": ("算子 操作符", ""),
    "community search": ("论坛 论坛搜索 论坛帖子 搜帖子 查找帖子 在线帖子 社区搜索 forum posts", "workflow --limit 5"),
    "community get": ("读取帖子 帖子正文 在线帖子", "POST_ID"),
    "community user-posts": ("我的帖子 用户帖子 别人帖子 用户发帖", "USER_ID --limit 5"),
    "community user-comments": ("我的评论 用户评论", "USER_ID --limit 5"),
    "community me": ("论坛身份 论坛账号", ""),
    "community comment": ("单条评论", "POST_ID COMMENT_ID"),
    "community comments": ("帖子评论 论坛评论 评论 回复", "POST_ID"),
    "community auto-sync enable": ("定时同步 论坛定时同步 自动同步 定时更新 每日更新 定时更新帖子数据库 schedule", "--help"),
    "community auto-sync status": ("定时同步状态 定时任务", ""),
    "community auto-sync disable": ("关闭定时同步", "--help"),
    "sqlitecom search": ("本地论坛 搜帖子 离线检索 本地搜索 offline forum", "workflow --limit 5"),
    "sqlitecom get": ("本地帖子 正文和评论", "POST_ID"),
    "sqlitecom sync": ("论坛同步 增量同步 更新帖子数据库 forum sync", "--help"),
    "sqlitecom status": ("同步状态 论坛同步状态 断点", ""),
    "sqlitecom sql": ("论坛数据库 只读查询 本地 SQL", '--sql "SELECT topic_id, title FROM forum_topics LIMIT 3"'),
    "help-center search": ("官方文档 官网文档 帮助中心 规则 官方日历 主题日历 articles help center", "Themes --limit 5"),
    "event list": ("活动 活动列表 近期活动", "--limit 10"),
    "help-center get": ("官方文章 读取文档", "ARTICLE_ID"),
    "tutorial page": ("教程文档 官方教程", "brain-api"),
    "agent resume": ("恢复实验 继续研究", "--help"),
    "agent run": ("实验管理 研究计划 自动优化", "--help"),
    "scope search": ("本地字段 范围 WebDataScope", "--help"),
    "upgrade": ("升级 更新版本 回滚 rollback", "--check"),
    "auth status": ("登录状态 认证状态", ""),
    "auth login": ("登录 认证", "--help"),
    "config paths": ("安装目录 数据路径 配置路径", ""),
}

# Dispatchers with more than one path, or a path selected by an option.
EXTRA_ROUTES = {
    "search": ("GET /search",),
    "user consultant-summary": ("GET /users/{user_id}/consultant/summary",),
    "competition leaderboard": ("GET/OPTIONS /competitions/{competition_id}/boards/{board_type}",
                                "GET/OPTIONS /consultant/boards/{board_type}"),
    "competition spc submission-options": ("OPTIONS /competitions/spc/submissions",
                                           "OPTIONS /competitions/spc/submissions/{submission_id}"),
    "community list": ("GET /api/v2/community/topics/{topic_id}/posts.json",),
    "community image-upload": ("POST /api/v2/guide/user_images", "POST /api/v2/guide/user_images/uploads"),
    "help-center articles": ("GET /api/v2/help_center/{locale}/categories/{category_id}/articles.json",
                              "GET /api/v2/help_center/{locale}/sections/{section_id}/articles.json"),
    "help-center sections": ("GET /api/v2/help_center/{locale}/categories/{category_id}/sections.json",),
}

# Historical page paths now use the account's filtered message feed.
MESSAGE_FEEDS = {"/messages/announcements": "ANNOUNCEMENT", "/messages/notifications": "NOTIFICATION"}


@dataclass
class Command:
    name: str
    parser: argparse.ArgumentParser
    summary: str
    aliases: tuple[str, ...] = ()
    matched_path: str = ""
    matched_method: str = ""

    def routes(self):
        route = self.parser.get_default("resource_route")
        sources = [route or self.summary, *EXTRA_ROUTES.get(self.name, ())]
        path = self.parser.get_default("community_path") or self.parser.get_default("help_center_path")
        if path:
            sources.append(f"{self.parser.get_default('community_method') or 'GET'} {path}")
        for source in sources:
            match = re.fullmatch(r"([A-Z/]+) (/\S+)", source)
            if match:
                for method in match[1].split("/"):
                    yield method, match[2]

    def example(self, query: str) -> str | None:
        _, example = TOPICS.get(self.name, ("", None))
        if self.name == "user activity":
            if self.matched_path:
                activity = self.matched_path.rsplit("/", 1)[-1]
                if re.fullmatch("[a-z][a-z-]*", activity):
                    return activity
            if "other-payment" in query.replace(" ", "-") or "其他付款" in query:
                return "other-payment"
            if "referrals" in query:
                return "referrals"
        if self.name == "alpha list":
            if "已提交" in query or "submitted" in query.split():
                return "--status ACTIVE --order=-dateSubmitted --limit 5"
            if "未提交" in query or "待提交" in query or "unsubmitted" in query:
                return "--status UNSUBMITTED --no-hidden --order=-dateCreated --limit 5"
        if self.name == "competition leaderboard" and self.matched_path.startswith("/consultant/"):
            return "BOARD_TYPE --scope consultant --limit 10"
        if self.matched_path in MESSAGE_FEEDS:
            return f"--type {MESSAGE_FEEDS[self.matched_path]} --limit 10"
        if self.name == "user messages":
            if "通知" in query or "notification" in query:
                return "--type NOTIFICATION --limit 10"
            if "公告" in query or "announcement" in query:
                return "--type ANNOUNCEMENT --limit 10"
        return example

    def result(self, query: str) -> dict:
        query = query.casefold()
        example = self.example(query)
        command = "wqb " + self.name
        options = [flag for action in self.parser._actions for flag in action.option_strings
                   if flag.startswith("--") and (flag in query or flag not in {"--help", "--output"})]
        options.sort(key=lambda flag: (flag[2:] not in query, flag != "--dry-run"))
        result = {"command": command, "help": command + " --help"}
        if self.parser.description or (self.summary and not re.match(r"[A-Z/]+ /", self.summary)):
            result["summary"] = self.parser.description or self.summary
        method = self.parser.get_default("method")
        if method and self.matched_method and method != self.matched_method:
            result["method"] = "--method " + self.matched_method
            example = None
        if example is not None and example != "--help":
            result["example"] = (command + " " + example).rstrip()
        else:
            positional = [action.dest.upper() for action in self.parser._actions if not action.option_strings]
            if positional:
                result["arguments"] = positional
        if options:
            result["options"] = options[:6]
        return result


def commands(parser: argparse.ArgumentParser, prefix: str = "", summary: str = "", aliases: tuple[str, ...] = ()):
    group = next((a for a in parser._actions if isinstance(a, argparse._SubParsersAction)), None)
    if group is None:
        yield Command(prefix, parser, summary, aliases)
        return
    descriptions = {item.dest: item.help for item in group._choices_actions}
    names = {}
    for name, child in group.choices.items():
        names.setdefault(child, []).append(name)
    for child, variants in names.items():
        name = variants[0]
        if name == "api" or (not prefix and name in {"find", "docs"}):
            continue
        paths = [f"{parent} {variant}".strip() for parent in (prefix, *aliases) for variant in variants]
        yield from commands(child, paths[0], descriptions.get(name, ""), tuple(paths[1:]))


def route_matches(parser: argparse.ArgumentParser, address: str, method: str = ""):
    url = urlsplit(address)
    path = url.path.rstrip("/")
    expected = "support.worldquantbrain.com" if path.startswith("/api/v2/") else "api.worldquantbrain.com"
    if url.netloc and url.hostname != expected:
        return []
    if path in MESSAGE_FEEDS:
        if method and method.upper() != "GET":
            return []
        feed = next(command for command in commands(parser) if command.name == "user messages")
        feed.matched_path = path
        return [feed]
    hits = []
    for command in commands(parser):
        for verb, template in command.routes():
            pattern = re.sub(r"\\\{\w+\\\}", r"[^/]+", re.escape(template))
            if re.fullmatch(pattern, path):
                rank = 0 if path == template else 1 + template.count("{")
                hits.append((rank, verb, command))
    # Select the most specific route before matching the method. A wildcard
    # must not shadow a fixed path with a different contract.
    best = min((rank for rank, _, _ in hits), default=None)
    matches = {}
    for rank, verb, command in hits:
        if rank == best and (not method or verb == method.upper()):
            command.matched_path = path
            command.matched_method = method.upper()
            matches[command.name] = command
    return list(matches.values())


def _score(command: Command, query: str) -> int:
    name = command.name.casefold()
    keywords = TOPICS.get(command.name, ("",))[0].casefold()
    flags = [word for word in query.split() if word.startswith("--")]
    if flags:
        if any(flag not in command.parser._option_string_actions for flag in flags):
            return 0
        query = " ".join(word for word in query.split() if word not in flags)
        if not query:
            return 95
    if query in (name, name.replace(" ", "-"), *command.aliases):
        return 100
    if name.endswith("s") and query == name.split()[-1][:-1] and len(query) > 2:
        return 90
    if query in keywords.split():
        return 85
    if query in name and len(query) > 2:
        return 80
    if query in keywords and (not query.isascii() or " " in query):
        return 75
    if query.isascii() and len(query) <= 2:
        return 0
    options = " ".join(" ".join(a.option_strings) + " " + str(a.help or "") for a in command.parser._actions)
    text = f"{name} {keywords} {command.summary} {command.parser.description or ''} {options} {' '.join(command.aliases)}"
    text = text.casefold().replace("-", " ")
    tokens = query.replace("-", " ").split()
    if len(tokens) > 1:
        tokens = [word for word in tokens if word not in {"how", "to", "the", "a", "get", "check", "my", "show", "find", "query"}]
    if tokens and all(re.search(r"\b" + re.escape(token), text) for token in tokens):
        return 50 + sum(token in name or token in keywords for token in tokens)
    if query.isascii():
        return 0
    # In a sentence, prefer a specific phrase (比赛提交) over a verb (提交).
    compact = re.sub(r"[的\s]", "", query)
    score = max((len(word) for word in keywords.split()
                 if not word.isascii() and (word in query or word.replace("的", "") in compact)), default=0)
    for term in re.findall(r"[a-z0-9]+(?:[ -][a-z0-9]+)*", query):
        if term != "alpha" and re.search(r"\b" + re.escape(term) + r"\b", keywords):
            score += 2
    return score


def search_argv(argv: list[str]) -> list[str]:
    """Allow root help with a task and literal option names as search terms."""
    start = 0
    while start < len(argv) and argv[start].split("=")[0] in {"--cookies", "--registry"}:
        start += 1 if "=" in argv[start] else 2
    words = argv[start:]
    if len(words) > 1 and words[0] in {"-h", "--help"}:
        words[0] = "find"
    if words[:1] == ["find"]:
        index = 1
    elif words[:2] == ["docs", "search"]:
        index = 2
    else:
        return argv
    options = words[:index]
    keywords = []
    while index < len(words):
        word = words[index]
        if word == "--":
            keywords.extend(words[index + 1:])
            break
        if word in {"--help", "-h"}:
            return argv[:start] + words
        if word.split("=")[0] in {"--limit", "--output"}:
            count = 1 if "=" in word else 2
            options.extend(words[index:index + count])
            index += count
        else:
            keywords.append(word)
            index += 1
    # Keep option names in the query literal, even when combined with a task.
    return argv[:start] + options + ["--", *keywords]


def add_search_options(parser: argparse.ArgumentParser) -> None:
    parser.allow_abbrev = False
    parser.description = (
        "Find commands offline. Try 'wqb find 组合收益', 'wqb find GET /users/self/themes' or "
        "'wqb find --settings-region'. Use 'wqb find -- --limit' to search for a flag used by find."
    )
    parser.add_argument("keywords", nargs="+", help="Task, command, option or endpoint, e.g. 'portfolio' or '/users/self/themes'")
    parser.add_argument("--limit", type=int, default=5, help="Max results (default 5)")
    parser.add_argument("--output", help="Write JSON results to file")


def find_commands(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
    query = " ".join(args.keywords).strip()
    if not query or args.limit < 1:
        raise ValueError("Supply search terms and a positive --limit")
    route = re.fullmatch(r"(?:(GET|POST|PATCH|PUT|DELETE|OPTIONS|HEAD)\s+)?((?:https?://|/).*?)", query, re.I)
    if route:
        hits = route_matches(parser, route[2], route[1] or "")
        query = " ".join(filter(None, (route[1], urlsplit(route[2]).path)))
    else:
        terms = query.casefold().removeprefix("wqb ")
        scores = [(_score(command, terms), command) for command in commands(parser)]
        ranked = sorted(scores, key=lambda pair: -pair[0])
        threshold = 50 if ranked and ranked[0][0] >= 50 else 2
        hits = [item for score, item in ranked if score >= threshold]
    payload = {"ok": True, "query": query, "count": len(hits),
               "results": [item.result(query) for item in hits[:args.limit]]}
    if not hits:
        payload["hint"] = "Try a shorter task, option name or registered path. See wqb docs list."
    write_json(payload, args.output)
    return 0


def suggest_native(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    matches = route_matches(parser, args.path, args.method)
    if matches:
        result = matches[0].result(args.path)
        hint = result["help"]
        if matches[0].matched_path in MESSAGE_FEEDS:
            hint = result["example"]
        print(f"Native command available: {hint}", file=sys.stderr)
