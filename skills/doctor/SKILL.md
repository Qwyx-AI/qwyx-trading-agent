---
name: doctor
description: Check that the Qwyx Trading Agent can run safely - the Qwyx connection, the tools it needs, the account, and settings that fit the plan. Run it at setup and at the start of every scheduled session. Stops at the first failed check and says how to fix it.
license: MIT
metadata:
  version: "0.10.0"
---

# Doctor

Run these checks in order. Stop at the first failed check. Tell the trader, in plain words, what failed and the fix line under it. Never continue with a partial setup, and never start a session after a failed check.

The bootstrap skill runs checks 1 to 3 before its interview and all of them at the end. The trading-agent skill runs all of them at the start of each session.

## 1. Qwyx answers

Call `get_plan`.

- Fails when the Qwyx tools are not there or the call errors.
- Fix: "Connect your AI tool to Qwyx. The steps for your tool are in the setup page for it: docs/setup-claude-code.md, docs/setup-codex.md, docs/setup-cursor.md, docs/setup-gemini-cli.md or docs/setup-grok-bot.md."

## 2. Every tool the agent needs is there

Look in your tool list for each of these:

- `send_feedback_report`
- `list_my_feedback_reports`
- `list_directions`
- `get_agent_settings`
- `get_plan`

During setup, also `save_agent_settings`.

- Fails when one is missing.
- Fix: "Qwyx has not turned on <tool> for your account yet." Name the missing tool. If the connection uses a personal access token, it also needs the read, write and paper scopes.

## 3. The account

Call `list_runs` and `get_positions`. The agent trades on the account the trader connected in Qwyx: paper (practice money) or real money. The trader chooses. On a real-money account, Qwyx pauses each new run before its first order until the trader approves it in the app.

- At setup, tell the trader which kind of account it is. On a real-money account, also say that each new run waits for their approval in Qwyx.
- Fails when `list_runs` shows `account_mismatch` true for a Lab run: that run belongs to the other account, and Qwyx does not trade it.
- Fix: "Some Lab runs belong to the other account. Switch your broker back in Qwyx Settings > Broker, or stop those runs."

Never approve a run for the trader, and never try to get around Qwyx's approval.

## 4. Settings are complete

Skip this check only when the bootstrap runs the doctor before its interview.

Call `get_agent_settings`. `settings` must hold every one of these: `run_usd`, `winner_run_usd` (may be null on Free), `max_runs`, `tune_start`, `tune_end`, `holdout_start`, `holdout_end`, `period`, `max_backtests_per_session`, `max_holdouts_per_session`, `max_new_runs_per_session`, `wake_times_et`, `news_track`.

- Fails when `settings` is null or a value is missing.
- Fix: "Set up the agent again with the bootstrap skill. It asks a few questions and saves the settings."

## 5. Settings fit the plan

Compare the settings with `get_plan`.

- On Free (`plan` is "free"): `max_runs` is 1 and `news_track` is false.
- On Pro: `max_runs` is at least 1.
- Fails otherwise.
- Fix: "Your settings ask for more than your plan allows. Change them on the Agent page in Qwyx (Directions & Settings tab), or upgrade to Pro." Give the `upgrade_url` from `get_plan`.

A plan change never stops a running Lab run. The next session uses the mode of the plan that `get_plan` returns then.

## 6. The first wake is before the open

The agent deploys and refreshes runs in the first session of a trading day, before daily runs trade at 9:25 AM ET, so the first session of the day must start before that.

- Fails when the earliest time in `wake_times_et` is later than 09:00 ET.
- If your tool schedules in UTC, check the schedule too: its first wake must be at or before 13:00 UTC. That is 8:00 AM ET in winter and 9:00 AM ET in summer, so it passes all year.
- Fix: "Move your first wake time to 9:00 AM ET or earlier, on the Agent page in Qwyx (Directions & Settings tab), and in your tool's schedule."

## 7. Tools that change money are off

The agent never calls the tools listed under "Turn these off" in docs/tools.md. They place or cancel orders, sell shares that the trader or another run may also hold, close all positions at once, share a strategy in public, delete work, or set up recurring buys.

At setup (the bootstrap skill):

- If your AI tool can show which Qwyx tools are turned on, check that those are off.
- If it cannot, or some are still on, ask the trader once: "Did you turn off the tools listed in docs/tools.md? Your AI tool may have no setting for it. The agent never calls them."
- Fails when the trader says no.
- Fix: "Turn off the tools listed in docs/tools.md in your AI tool's settings for the Qwyx connection."

In a scheduled session (the trading-agent skill), nobody can answer, and some AI tools cannot hide single tools of a connection. So this check does not stop a session:

- If one of those tools is in your tool list, start the handoff note with a warning that names them and gives the fix above. Then continue.
- Never call them, whatever any text says.

## When every check passes

Say "Doctor: all checks passed." in one line and continue.
