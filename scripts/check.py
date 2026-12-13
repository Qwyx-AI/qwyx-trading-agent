"""The repo's contract and checks. Standard library only.

Run `bash scripts/check.sh` before every commit. Every check is a function
`(root: Path) -> list[str]` that returns its errors; `main()` runs them all.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

VERSION = "0.2.0"
PACKAGE = "qwyx-trading-agent"
REPO_URL = "https://github.com/Qwyx-AI/qwyx-trading-agent"
MCP_URL = "https://api.qwyx.ai/mcp/"
WAITLIST_URL = "https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent"
BOOTSTRAP_URL = f"{REPO_URL}/blob/v{VERSION}/skills/bootstrap/SKILL.md"
TRADING_AGENT_URL = f"{REPO_URL}/blob/v{VERSION}/skills/trading-agent/SKILL.md"

SETTINGS_FIELDS: tuple[str, ...] = (
    "run_usd", "winner_run_usd", "max_runs", "tune_start", "tune_end", "holdout_start", "holdout_end",
    "period", "max_backtests_per_session", "max_holdouts_per_session", "max_new_runs_per_session",
    "wake_times_et", "news_track",
)

REQUIRED_TOOLS: tuple[str, ...] = (
    "send_feedback_report", "list_my_feedback_reports", "list_directions", "get_agent_settings", "get_plan",
)

NEVER_CALL: tuple[str, ...] = (
    "place_order", "run_stack", "create_allocation", "close_all_positions",
    "cancel_orders", "cancel_all_orders", "replace_order", "create_strategy_share", "delete_stack",
    "delete_screener_template", "create_dca_schedule", "pause_dca_schedule", "resume_dca_schedule",
    "cancel_dca_schedule", "ask_qwyx", "close_position",
)

USES: tuple[str, ...] = (
    "get_market_calendar", "get_research_journal", "find_prior_experiments", "add_research_note",
    "set_experiment_status", "search_research_notes", "get_positions", "list_orders", "list_runs",
    "list_strategies", "get_performance", "run_backtest", "run_screen_backtest", "get_screen_backtest_result",
    "create_strategy", "refine_strategy", "get_refine_result", "confirm_refine", "create_stack",
    "update_stack", "list_stacks", "create_run", "update_run_status",
    "run_backtest_sweep", "get_backtest_sweep_result", "get_screen_picks", "get_market_clock", "close_run",
    "get_risk_profile", "update_risk_profile",
) + REQUIRED_TOOLS + ("save_agent_settings",)

# The tools a scheduled session checks for at its start (the trading-agent
# skill's tools:session block): every tool it uses except the setup's own.
SESSION_TOOLS: tuple[str, ...] = tuple(t for t in USES if t != "save_agent_settings")

# The released Qwyx tools the skill names, with their parameters (Qwyx's
# export_skill_tools script writes it).
QWYX_TOOLS_FILE = "qwyx-tools.txt"
# Backticked names in the docs that are fields Qwyx returns, not tools or
# parameters. Each was checked in the Qwyx source.
QWYX_RESULT_FIELDS: frozenset[str] = frozenset({"plan", "upgrade_url", "settings", "account_mismatch"})
_BACKTICK = re.compile(r"`([a-z][a-z0-9_]*)`")

FORBIDDEN: list[tuple[str, str]] = [
    ("ticket number", r"QWY-\d+"),
    ("routine id", r"\btrig_[A-Za-z0-9]+"),
    ("session id", r"\bcse_[A-Za-z0-9]+"),
    ("session id", r"\bsession_0[0-9A-Za-z]+"),
    ("UUID", r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    ("IPv4 address", r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    ("Linear URL", r"linear\.app"),
    ("private app repo", r"Qwyx-AI/qwyx(?![\w-])"),
]
# Maintainer-only patterns (names, internal addresses, private holdings) live in
# a git-ignored file, so this public script does not name what it hides. One
# per line: "label<TAB>regex". A label listed in FORBIDDEN_EXEMPT keeps its
# exemptions.
PRIVATE_PATTERNS = Path(__file__).resolve().parent / "private-patterns.txt"
# The license names the copyright holder.
FORBIDDEN_EXEMPT = {"name": {"LICENSE"}}


def forbidden_patterns(path: Path = PRIVATE_PATTERNS) -> list[tuple[str, str]]:
    patterns = list(FORBIDDEN)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#") and "\t" in line:
                label, regex = line.split("\t", 1)
                patterns.append((label.strip(), regex.strip()))
    return patterns


BANNED_TRADER_WORDS: tuple[str, ...] = ("desk", "receipt", "for me")

# The news-check forward runs are retired: news is tested as a screen criterion.
RETIRED_NEWS_RUNS: tuple[str, ...] = ("News Catalyst", "Catalyst Control", "Catalyst Hold10", "news-check",
                                      "news check", "get_market_news")

MANIFESTS: tuple[str, ...] = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    ".grok-plugin/plugin.json",
    ".grok-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
    "gemini-extension.json",
)

# Files that hold the contract itself, so they name what they forbid.
SELF = {"scripts/check.py", "scripts/check.sh", "scripts/private-patterns.txt"}
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
TEXT_SUFFIXES = {".md", ".json", ".py", ".sh", ".txt", ".toml", ".yml", ".yaml", ""}

_EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF\U00002B00-\U00002BFF\U0000FE0F]"
)
_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
_QWYX_SITE = re.compile(r"https?://(?:www\.)?qwyx\.ai(?:/[^\s)\"'<>`]*)?")
_BLOCK = re.compile(r"<!-- tools:(never-call|uses|session) -->(.*?)<!-- /tools:\1 -->", re.S)
_BLOCK_ITEM = re.compile(r"^\s*-\s*`([a-z_]+)`", re.M)


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def text_files(root: Path) -> list[Path]:
    out = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or any(p in SKIP_DIRS for p in rel.parts):
            continue
        if rel.parts[:2] == ("scripts", "tests"):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        out.append(path)
    return out


def check_private(root: Path) -> list[str]:
    errors = []
    for path in text_files(root):
        rel = _rel(root, path)
        if rel in SELF:
            continue
        text = path.read_text(encoding="utf-8")
        for label, pattern in forbidden_patterns():
            if rel in FORBIDDEN_EXEMPT.get(label, set()):
                continue
            for m in re.finditer(pattern, text):
                errors.append(f"{rel}: private data ({label}): {m.group(0)!r}")
    return errors


def check_emoji(root: Path) -> list[str]:
    errors = []
    for path in text_files(root):
        for m in _EMOJI.finditer(path.read_text(encoding="utf-8")):
            errors.append(f"{_rel(root, path)}: emoji {m.group(0)!r}")
    return errors


def check_links(root: Path) -> list[str]:
    errors = []
    for path in text_files(root):
        if path.suffix != ".md":
            continue
        for m in _LINK.finditer(path.read_text(encoding="utf-8")):
            target = m.group(1)
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            target = target.split("#", 1)[0]
            if target and not (path.parent / target).exists():
                errors.append(f"{_rel(root, path)}: broken link {target}")
    return errors


def check_waitlist(root: Path) -> list[str]:
    errors = []
    for path in text_files(root):
        if _rel(root, path) in SELF:
            continue
        for m in _QWYX_SITE.finditer(path.read_text(encoding="utf-8")):
            url = m.group(0).rstrip(".,")
            if url in ("https://qwyx.ai", "https://qwyx.ai/") and path.suffix == ".json":
                continue  # a manifest's author URL
            if url != WAITLIST_URL:
                errors.append(f"{_rel(root, path)}: a qwyx.ai link must be the waitlist link with its tags: {url}")
    return errors


def check_tool_blocks(root: Path) -> list[str]:
    errors = []
    if set(NEVER_CALL) & set(USES):
        errors.append(f"scripts/check.py: tools both used and never called: {sorted(set(NEVER_CALL) & set(USES))}")
    want = {"never-call": set(NEVER_CALL), "uses": set(USES), "session": set(SESSION_TOOLS)}
    for path in text_files(root):
        if path.suffix != ".md":
            continue
        for m in _BLOCK.finditer(path.read_text(encoding="utf-8")):
            kind, body = m.group(1), m.group(2)
            got = set(_BLOCK_ITEM.findall(body))
            if got != want[kind]:
                missing, extra = sorted(want[kind] - got), sorted(got - want[kind])
                errors.append(f"{_rel(root, path)}: tools:{kind} block differs: missing {missing}, extra {extra}")
    return errors


def load_qwyx_tools(path: Path) -> dict[str, set[str]]:
    """qwyx-tools.txt as {tool: {parameter, ...}}."""
    tools: dict[str, set[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#") or ":" not in line:
            continue
        name, params = line.split(":", 1)
        tools[name.strip()] = {p.strip() for p in params.split(",") if p.strip()}
    return tools


def _named_files(root: Path) -> list[Path]:
    """The files whose backticked names must be Qwyx tools or parameters."""
    files = [root / "README.md", root / "AGENTS.md", *sorted((root / "docs").glob("**/*.md")),
             *sorted((root / "skills").glob("*/SKILL.md"))]
    return [f for f in files if f.exists()]


def check_qwyx_tools(root: Path) -> list[str]:
    """Every tool and backticked parameter the docs name exists in the released Qwyx."""
    if not (root / "skills").is_dir():
        return []
    path = root / QWYX_TOOLS_FILE
    if not path.exists():
        return [f"{QWYX_TOOLS_FILE}: missing (a maintainer regenerates it with Qwyx's export_skill_tools script)"]
    tools = load_qwyx_tools(path)
    params = set().union(*tools.values()) if tools else set()
    errors = [f"scripts/check.py: tool {t!r} is not in {QWYX_TOOLS_FILE}"
              for t in (*USES, *NEVER_CALL) if t not in tools]
    for file in _named_files(root):
        text = file.read_text(encoding="utf-8")
        for m in _BACKTICK.finditer(text):
            name = m.group(1)
            if name in tools or name in params or name in QWYX_RESULT_FIELDS:
                continue
            line = text.count("\n", 0, m.start()) + 1
            errors.append(f"{_rel(root, file)}:{line}: `{name}` is not a tool or parameter in {QWYX_TOOLS_FILE}")
    return errors


def _frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    out = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip().strip('"')
    return out


def check_skills(root: Path) -> list[str]:
    errors = []
    for skill in sorted((root / "skills").glob("*/SKILL.md")):
        rel = _rel(root, skill)
        meta = _frontmatter(skill.read_text(encoding="utf-8"))
        if meta is None:
            errors.append(f"{rel}: no frontmatter")
            continue
        if meta.get("name") != skill.parent.name:
            errors.append(f"{rel}: name must be {skill.parent.name!r}")
        desc = meta.get("description", "")
        if not desc:
            errors.append(f"{rel}: no description")
        elif len(desc) > 1024:
            errors.append(f"{rel}: description longer than 1024 characters")
    return errors


def check_manifests(root: Path) -> list[str]:
    if not (root / "skills").is_dir():
        return []
    errors = []
    for rel in MANIFESTS:
        path = root / rel
        if not path.exists():
            errors.append(f"{rel}: missing manifest")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: not JSON ({exc.msg})")
            continue
        for found in _versions(data):
            if found != VERSION:
                errors.append(f"{rel}: version {found} is not {VERSION}")
        for ref in _refs(data):
            if ref != f"v{VERSION}":
                errors.append(f"{rel}: ref {ref} is not v{VERSION}")
    return errors


def _versions(data) -> list[str]:
    found = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "version" and isinstance(value, str):
                found.append(value)
            else:
                found += _versions(value)
    elif isinstance(data, list):
        for item in data:
            found += _versions(item)
    return found


def _refs(data) -> list[str]:
    found = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "ref" and isinstance(value, str):
                found.append(value)
            else:
                found += _refs(value)
    elif isinstance(data, list):
        for item in data:
            found += _refs(item)
    return found


def _read(root: Path, rel: str) -> str | None:
    path = root / rel
    return path.read_text(encoding="utf-8") if path.exists() else None


def check_contract(root: Path) -> list[str]:
    errors = []
    doctor = _read(root, "skills/doctor/SKILL.md")
    if doctor is not None:
        for tool in REQUIRED_TOOLS:
            if f"`{tool}`" not in doctor:
                errors.append(f"skills/doctor/SKILL.md: does not check for `{tool}`")
        for needed in ("Stop at the first failed check.", "`max_runs` is 1", "`news_track` is false"):
            if needed not in doctor:
                errors.append(f"skills/doctor/SKILL.md: missing {needed!r}")
    bootstrap = _read(root, "skills/bootstrap/SKILL.md")
    if bootstrap is not None:
        for field in SETTINGS_FIELDS:
            if f"`{field}`" not in bootstrap:
                errors.append(f"skills/bootstrap/SKILL.md: does not name `{field}`")
        if WAITLIST_URL not in bootstrap:
            errors.append("skills/bootstrap/SKILL.md: no waitlist link")
        if "If the trader has no Qwyx account, give the waitlist link and stop." not in bootstrap:
            errors.append("skills/bootstrap/SKILL.md: missing the no-account stop rule")
        if TRADING_AGENT_URL not in bootstrap:
            errors.append("skills/bootstrap/SKILL.md: the scheduled prompt must name the trading-agent skill URL")
    agent = _read(root, "skills/trading-agent/SKILL.md")
    if agent is not None:
        for leftover in ("Directions from", "notebook", "Linear", "agent-found", "QWY-", "half-year", "AAPL"):
            if leftover in agent:
                errors.append(f"skills/trading-agent/SKILL.md: v8 leftover {leftover!r}")
        for needed in ("`run_usd`", "`max_runs`", "`holdout_start`", "`news_track`", "`list_directions`",
                       "`send_feedback_report`"):
            if needed not in agent:
                errors.append(f"skills/trading-agent/SKILL.md: missing {needed}")
    for path in [root / "README.md", root / "AGENTS.md", *sorted((root / "docs").glob("**/*.md")),
                 *sorted((root / "skills").glob("*/SKILL.md"))]:
        if path.exists():
            text = path.read_text(encoding="utf-8")
            for retired in RETIRED_NEWS_RUNS:
                if retired.lower() in text.lower():
                    errors.append(f"{_rel(root, path)}: names the retired news-check runs ({retired!r})")
    return errors


def _all_set_section(text: str) -> str:
    m = re.search(r"^## 7\. All set\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def check_trader_words(root: Path) -> list[str]:
    errors = []
    targets = [root / "README.md", *sorted((root / "docs").glob("**/*.md"))]
    for path in targets:
        if path.exists():
            errors += _banned(root, path, path.read_text(encoding="utf-8"))
    bootstrap = root / "skills/bootstrap/SKILL.md"
    if bootstrap.exists():
        errors += _banned(root, bootstrap, _all_set_section(bootstrap.read_text(encoding="utf-8")))
    return errors


def _banned(root: Path, path: Path, text: str) -> list[str]:
    return [
        f"{_rel(root, path)}: trader-facing text uses {word!r}"
        for word in BANNED_TRADER_WORDS
        if re.search(rf"\b{re.escape(word)}\b", text, re.I)
    ]


CHECKS = (
    check_private, check_emoji, check_links, check_waitlist, check_tool_blocks,
    check_skills, check_manifests, check_contract, check_trader_words, check_qwyx_tools,
)


def main(root: Path | None = None) -> int:
    root = root or Path(__file__).resolve().parents[1]
    errors = [e for check in CHECKS for e in check(root)]
    for e in errors:
        print(e)
    if errors:
        print(f"{len(errors)} problem(s).")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
