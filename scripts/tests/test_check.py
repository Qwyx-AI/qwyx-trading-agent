"""Tests for scripts/check.py. Each builds files in a temporary repo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check  # noqa: E402

check._orig_fp = check.forbidden_patterns


def write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("label,text", [
    ("ticket number", "see QWY-123"),
    ("routine id", "trig_01ABCdef"),
    ("session id", "cse_01XYZ"),
    ("IPv4 address", "host 10.0.0.5"),
    ("Linear URL", "https://linear.app/x"),
    ("private app repo", "github.com/Qwyx-AI/qwyx/pull/1"),
    ("UUID", "run 3f2b8c1e-9a4d-4e7b-8c2f-1d6a5e9b0c7d"),
])
def test_check_private_flags_each_pattern(tmp_path, label, text):
    write(tmp_path, "notes.md", text)
    errors = check.check_private(tmp_path)
    assert len(errors) == 1 and f"({label})" in errors[0]


def test_check_private_allows_this_repo(tmp_path):
    write(tmp_path, "README.md", "See https://github.com/Qwyx-AI/qwyx-trading-agent for more.")
    assert check.check_private(tmp_path) == []


def test_private_patterns_file_adds_patterns_and_license_exemption(tmp_path, monkeypatch):
    patterns = tmp_path / "private-patterns.txt"
    patterns.write_text("# comment\nname\t\\bJane Example\\b\nholding\tSAMPLE HOLD\n")
    monkeypatch.setattr(check, "PRIVATE_PATTERNS", patterns)
    monkeypatch.setattr(check, "forbidden_patterns", lambda path=patterns: check.__dict__["_orig_fp"](path))
    repo = tmp_path / "repo"
    write(repo, "LICENSE", "Copyright (c) 2026 Jane Example")
    assert check.check_private(repo) == []
    write(repo, "README.md", "Jane Example made this. SAMPLE HOLD.")
    errors = check.check_private(repo)
    assert len(errors) == 2 and any("(name)" in e for e in errors) and any("(holding)" in e for e in errors)


def test_no_private_patterns_file_means_only_the_public_patterns(tmp_path):
    assert check.forbidden_patterns(tmp_path / "missing.txt") == check.FORBIDDEN


def test_check_emoji_flags_emoji(tmp_path):
    write(tmp_path, "a.md", "launch \U0001F680")
    write(tmp_path, "b.md", "plain text")
    assert len(check.check_emoji(tmp_path)) == 1


def test_check_links_flags_missing_relative_target(tmp_path):
    write(tmp_path, "docs/here.md", "x")
    write(tmp_path, "README.md", "[a](docs/none.md) [b](docs/here.md) [c](https://example.com) [d](#top)")
    errors = check.check_links(tmp_path)
    assert len(errors) == 1 and "docs/none.md" in errors[0]


def test_check_waitlist_requires_exact_url(tmp_path):
    write(tmp_path, "a.md", "[join](https://qwyx.ai/)")
    write(tmp_path, "b.md", "[join](https://qwyx.ai/?utm_source=x)")
    write(tmp_path, "c.md", f"[join]({check.WAITLIST_URL})")
    write(tmp_path, "d.md", "[app](https://app.qwyx.ai/memory)")
    errors = check.check_waitlist(tmp_path)
    assert len(errors) == 2 and not any("c.md" in e or "d.md" in e for e in errors)


def _block(kind: str, names) -> str:
    items = "\n".join(f"- `{n}`" for n in names)
    return f"<!-- tools:{kind} -->\n{items}\n<!-- /tools:{kind} -->\n"


def test_tool_block_mismatch(tmp_path):
    write(tmp_path, "a.md", _block("never-call", [n for n in check.NEVER_CALL if n != "ask_qwyx"]))
    write(tmp_path, "b.md", _block("never-call", check.NEVER_CALL) + _block("uses", check.USES))
    errors = check.check_tool_blocks(tmp_path)
    assert len(errors) == 1 and "a.md" in errors[0] and "ask_qwyx" in errors[0]


def test_never_call_and_uses_do_not_overlap():
    assert not set(check.NEVER_CALL) & set(check.USES)
    assert set(check.REQUIRED_TOOLS) <= set(check.USES)


def test_check_skills_frontmatter(tmp_path):
    write(tmp_path, "skills/x/SKILL.md", "---\nname: y\ndescription: d\n---\n")
    write(tmp_path, "skills/z/SKILL.md", "---\nname: z\n---\n")
    write(tmp_path, "skills/long/SKILL.md", f"---\nname: long\ndescription: {'a' * 1025}\n---\n")
    write(tmp_path, "skills/ok/SKILL.md", "---\nname: ok\ndescription: Use it.\n---\n")
    errors = check.check_skills(tmp_path)
    assert len(errors) == 3


def _manifests(root: Path, version: str = check.VERSION) -> None:
    (root / "skills").mkdir(exist_ok=True)
    for rel in check.MANIFESTS:
        write(root, rel, json.dumps({"name": check.PACKAGE, "version": version}))


def test_check_manifests_versions(tmp_path):
    _manifests(tmp_path)
    assert check.check_manifests(tmp_path) == []
    write(tmp_path, check.MANIFESTS[0], json.dumps({"name": check.PACKAGE, "version": "0.0.9"}))
    assert len(check.check_manifests(tmp_path)) == 1


def test_check_manifests_all_present(tmp_path):
    _manifests(tmp_path)
    (tmp_path / "gemini-extension.json").unlink()
    errors = check.check_manifests(tmp_path)
    assert errors == ["gemini-extension.json: missing manifest"]


def test_check_manifests_wrong_ref(tmp_path):
    _manifests(tmp_path)
    write(tmp_path, ".claude-plugin/marketplace.json",
          json.dumps({"plugins": [{"version": check.VERSION, "source": {"ref": "main"}}]}))
    assert len(check.check_manifests(tmp_path)) == 1


def test_check_trader_words(tmp_path):
    write(tmp_path, "README.md", "Your receipt is below.")
    write(tmp_path, "docs/faq.md", "Plain words.")
    assert len(check.check_trader_words(tmp_path)) == 1


def test_doctor_lists_every_required_tool_and_stop_rule(tmp_path):
    full = "Stop at the first failed check.\n`max_runs` is 1\n`news_track` is false\n" + " ".join(
        f"`{t}`" for t in check.REQUIRED_TOOLS
    )
    write(tmp_path, "skills/doctor/SKILL.md", full)
    assert check.check_contract(tmp_path) == []
    write(tmp_path, "skills/doctor/SKILL.md", full.replace("`get_plan`", "get plan"))
    assert len(check.check_contract(tmp_path)) == 1
    write(tmp_path, "skills/doctor/SKILL.md", full.replace("Stop at the first failed check.", ""))
    assert len(check.check_contract(tmp_path)) == 1


def test_doctor_checks_plan_fit(tmp_path):
    base = "Stop at the first failed check.\n" + " ".join(f"`{t}`" for t in check.REQUIRED_TOOLS)
    write(tmp_path, "skills/doctor/SKILL.md", base)
    assert len(check.check_contract(tmp_path)) == 2


def _bootstrap(**drop) -> str:
    text = "\n".join(f"`{f}`" for f in check.SETTINGS_FIELDS if f not in drop)
    text += f"\n{check.WAITLIST_URL}\nIf the trader has no Qwyx account, give the waitlist link and stop.\n"
    text += f"{check.TRADING_AGENT_URL}\n## 7. All set\nAll set. Your agent starts tomorrow.\n"
    return text


def test_bootstrap_names_every_setting(tmp_path):
    write(tmp_path, "skills/bootstrap/SKILL.md", _bootstrap())
    assert check.check_contract(tmp_path) == []
    write(tmp_path, "skills/bootstrap/SKILL.md", _bootstrap(period=True))
    assert len(check.check_contract(tmp_path)) == 1


def test_bootstrap_stops_without_account_text(tmp_path):
    write(tmp_path, "skills/bootstrap/SKILL.md",
          _bootstrap().replace("If the trader has no Qwyx account, give the waitlist link and stop.", ""))
    assert len(check.check_contract(tmp_path)) == 1


def test_bootstrap_all_set_has_no_banned_words(tmp_path):
    write(tmp_path, "skills/bootstrap/SKILL.md", _bootstrap() + "Here is your receipt.\n## 8. Other\nreceipt\n")
    errors = check.check_trader_words(tmp_path)
    assert len(errors) == 1


def test_trading_agent_has_no_v8_leftovers(tmp_path):
    ok = "`run_usd` `max_runs` `holdout_start` `news_track` `list_directions` `send_feedback_report`"
    write(tmp_path, "skills/trading-agent/SKILL.md", ok)
    assert check.check_contract(tmp_path) == []
    write(tmp_path, "skills/trading-agent/SKILL.md", ok + " update the notebook")
    assert len(check.check_contract(tmp_path)) == 1


def test_retired_news_check_runs_are_flagged(tmp_path):
    ok = "`run_usd` `max_runs` `holdout_start` `news_track` `list_directions` `send_feedback_report`"
    write(tmp_path, "skills/trading-agent/SKILL.md", ok + " news criteria on NEWS-TUNE")
    assert check.check_contract(tmp_path) == []
    write(tmp_path, "skills/trading-agent/SKILL.md", ok + ' stack "Lab: News Catalyst"')
    write(tmp_path, "docs/method.md", "the two news-check runs")
    assert len(check.check_contract(tmp_path)) == 2


def test_trading_agent_uses_settings(tmp_path):
    write(tmp_path, "skills/trading-agent/SKILL.md", "`run_usd` `max_runs`")
    assert len(check.check_contract(tmp_path)) == 4


def test_main_passes_on_an_empty_repo(tmp_path, capsys):
    assert check.main(tmp_path) == 0
    write(tmp_path, "README.md", "QWY-1")
    assert check.main(tmp_path) == 1


QWYX_TOOLS = "# header\nrun_backtest: commission_pct, slippage_bps\nget_plan: \n"


def test_check_qwyx_tools_passes_known_names(tmp_path, monkeypatch):
    monkeypatch.setattr(check, "USES", ("run_backtest",))
    monkeypatch.setattr(check, "NEVER_CALL", ("get_plan",))
    write(tmp_path, "qwyx-tools.txt", QWYX_TOOLS)
    write(tmp_path, "skills/x/SKILL.md", "Call `run_backtest` with `commission_pct` 0. Read `plan`.")
    assert check.check_qwyx_tools(tmp_path) == []


def test_check_qwyx_tools_flags_unknown_tool_and_parameter(tmp_path, monkeypatch):
    monkeypatch.setattr(check, "USES", ("run_backtest", "close_everything"))
    monkeypatch.setattr(check, "NEVER_CALL", ())
    write(tmp_path, "qwyx-tools.txt", QWYX_TOOLS)
    write(tmp_path, "skills/x/SKILL.md", "Call `run_backtest`.\nPass `fee_pct` 0.")
    errors = check.check_qwyx_tools(tmp_path)
    assert any("'close_everything'" in e for e in errors)
    assert any("skills/x/SKILL.md:2: `fee_pct`" in e for e in errors)
    assert len(errors) == 2


def test_check_qwyx_tools_needs_the_file(tmp_path):
    write(tmp_path, "skills/x/SKILL.md", "")
    assert check.check_qwyx_tools(tmp_path) == [
        "qwyx-tools.txt: missing (a maintainer regenerates it with Qwyx's export_skill_tools script)"]

