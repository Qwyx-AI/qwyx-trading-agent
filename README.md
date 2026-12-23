<div align="center">

<a href="https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent"><img src="assets/banner.png" alt="Qwyx Trading Agent: investing that compounds intelligence" width="100%"></a>

<img src="https://img.shields.io/badge/built_on-Qwyx-C8B87A?labelColor=08090B" alt="Built on Qwyx">
<img src="https://img.shields.io/badge/license-MIT-C8B87A?labelColor=08090B" alt="License: MIT">
<img src="https://img.shields.io/badge/runs_in-Claude_Code_%7C_Codex_%7C_Cursor_%7C_Gemini_CLI_%7C_Grok_Bot-C8B87A?labelColor=08090B" alt="Runs in Claude Code, Codex, Cursor, Gemini CLI and Grok Bot">

</div>

---

Coding agents like Claude Code, Codex, and Cursor work well on software because they have real tools: they can run code, inspect test failures, and iterate. In the stock market, those same models are usually stuck in a chat window with no backtester, no point-in-time data, and no safe execution layer.

[Qwyx](https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent) gives your AI agent that infrastructure over MCP. Connect your client, paste one setup prompt, and this open-source agent wakes up on a schedule (three times a day by default) to generate swing-trading hypotheses, backtest them across eight years of market regimes, validate the best candidate on out-of-sample data, and forward-test passing strategies on your Qwyx account. Every result is tracked in dollars, with what SPY made with the same money shown for reference.

<p align="center">
<a href="https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent"><img src="https://img.shields.io/badge/Join_the_waitlist-qwyx.ai-C8B87A?style=for-the-badge&labelColor=08090B" alt="Join the Qwyx waitlist"></a><br>
<sub>Qwyx is currently in invite-only early access.</sub>
</p>

## Why Qwyx makes this work

A prompt alone cannot stop an agent from overfitting, repeating failed tests, or taking bad trades. This repo holds the research workflow, and [Qwyx](https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent) provides the quant backend underneath it:

- **Point-in-time screening and backtesting:** Stock screens re-run on every historical date using only the data available on that date, so a backtest cannot pick stocks with knowledge of the future.
- **Persistent research journal:** Qwyx stores every hypothesis, parameter set, and dollar result across sessions. The agent builds on prior experiments instead of re-running dead ends, and you can audit the exact numbers behind any result.
- **Server-enforced pre-trade risk gate:** Drawdown caps, daily loss limits, and position sizing are checked by Qwyx before any buy order is placed, and each run carries its own loss limit. Orders that violate your limits are blocked on the server, not left to prompt obedience.
- **Backtests that cost what trades cost:** The agent backtests with no commission and 5 basis points of slippage a side (or a per-stock cost for less liquid stocks), and stop-losses fill during the day at the stop price, as the broker stop order on each live position does.
- **A fair yardstick and a count of every test:** Each backtest is compared with a matched mix of SPY and T-bills at the strategy's own market exposure, and reports a deflated Sharpe ratio that allows for every test the account has run of the same strategy (and, from the day the written test plan started, every test of any strategy), so a result that looks good only because many versions were tried is easier to spot.
- **Paper-to-live workflow with approval:** Test the entire loop on a paper account first. When you connect a real-money account, Qwyx holds every new strategy run for your explicit approval in the app before it can trade.
- **Shared workspace with Agent Q:** Everything your external agent builds (strategies, stacks, runs, and research notes) lives inside your Qwyx account alongside Agent Q, Qwyx's built-in investing agent.

## How strategies earn a live run

Backtests are easy to fool, and the more versions you try, the better the best one looks by luck. So the agent tests a few hypotheses written down in advance, each with published settings and a control, and every idea has to clear three gates in order. Only a run you ask for in a direction, such as [your own thesis](docs/method.md#your-own-theses-small-runs-with-no-backtest), skips them. All underlying metrics stay logged in Qwyx:

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'clusterBkg': '#0E0F12', 'clusterBorder': '#3A3527', 'titleColor': '#C8B87A', 'lineColor': '#C8B87A', 'textColor': '#E0D3A0', 'edgeLabelBackground': '#1A1C21', 'fontFamily': 'Helvetica Neue, Arial'}}}%%
flowchart LR
    idea(["New idea"]) --> tune

    subgraph past["Past prices"]
        tune["<b>1. TUNE</b><br/>2017 to 2024<br/>beats its matched mix,<br/>not luck after every test"]
        hold["<b>2. HOLDOUT</b><br/>one look, a veto:<br/>did it fall apart?"]
    end

    subgraph live["Live prices, going forward"]
        fwd["<b>3. FORWARD TEST</b><br/>trades like its backtest<br/>and makes money"]
    end

    tune -- "a written version passes" --> hold
    hold -- "passes" --> fwd
    fwd -- "passes" --> win(["Winner:<br/>a larger run"])

    tune -. "fails: write a new hypothesis" .-> idea
    hold -. "fails: the whole idea is out" .-> out(["Retired"])
    fwd -. "loses money or hits a loss limit" .-> out

    classDef start fill:#08090B,stroke:#9CA3AF,color:#F2F0EA
    classDef test fill:#14161A,stroke:#C8B87A,stroke-width:2px,color:#F2F0EA
    classDef fwdc fill:#1F1B10,stroke:#E0D3A0,stroke-width:2px,color:#E0D3A0
    classDef good fill:#C8B87A,stroke:#E0D3A0,stroke-width:2px,color:#08090B
    classDef bad fill:#08090B,stroke:#6B7280,stroke-dasharray:4 3,color:#9CA3AF
    class idea start
    class tune,hold test
    class fwd fwdc
    class win good
    class out bad
    linkStyle default color:#E0D3A0
```

- **1. TUNE (2017 to 2024):** Tests the hypothesis's few written versions and its control across eight years covering the 2018 sell-off, the 2020 crash, and the 2022 bear market. To advance, a version must make money and more than a matched mix of SPY and T-bills at its own average market exposure, reach a deflated Sharpe ratio of at least 0.95 (the chance that its true Sharpe ratio is above zero once every test the account ran since its written test plan started is allowed for), keep its worst drop no deeper than the mix's and under 25%, make money in each half of the window and in more than half of the years, trade often enough, and beat its control. Leveraged and inverse ETFs and hand-picked baskets never count.
- **2. HOLDOUT (2025 to last month):** Gives the passing version one look at out-of-sample data, as a veto: it fails when it made less than its matched mix, fell deeper than the mix, or stopped trading. The holdout never picks between versions or sets a number. If it fails, the whole hypothesis is closed.
- **3. FORWARD TEST (live prices):** Deploys passing strategies to your connected Qwyx account. After 20 closed trades, win rate must be no more than 15 percentage points below the backtest's, average profit per trade must reach at least half the backtest's, and the run must have made money. Tens of trades cannot show skill, so this checks that the run trades like its backtest; a winner is never called proven.

Loss limits sit on top: each run carries a 10% loss limit on the Qwyx server, and a run down 10% of its budget is retired and only its own shares are sold (on a real-money account, where Qwyx refuses the agent's sales, it tells you each symbol and share count to sell), and when all Lab runs together are down past a limit, the agent starts no new run until you say so. The agent's score is the dollars its own runs made; SPY is shown for information only. If nothing passes, nothing runs: the agent never deploys a strategy just to look busy.

See [docs/method.md](docs/method.md) for the full promotion and retirement rules plus a worked example.

## What a session handoff looks like

At the end of every scheduled run, the agent posts a concise handoff note to the **Agent** page in Qwyx (Memory tab) so you can see what it tested, what passed, and what its runs made in dollars. Example (sample numbers):

> **Session handoff:** Lab score: +$190 over 2 live runs (+$310 and -$120). Tested a written trend hypothesis on 6 funds against its control. The main version made $52,000 on $100,000 over TUNE, $14,000 more than its matched mix of SPY and T-bills, with a deflated Sharpe ratio of 0.96 and a worst drop of 11% (the mix's: 16%) over 64 trades; the control beat its mix by $3,000. It gets its HOLDOUT check next session. Nothing retired today.

## Get started

Requires a Qwyx account ([join the waitlist](https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent)) and an MCP-compatible AI client.

Requires Qwyx with credit spreads, iron condors and long options in options structure backtests. Each session checks that your Qwyx connection has every tool the agent needs, and stops if one is missing. See the [changelog](CHANGELOG.md).

1. **Connect your client to Qwyx:** Follow the setup guide for [Claude Code](docs/setup-claude-code.md), [Codex](docs/setup-codex.md), [Cursor](docs/setup-cursor.md), [Gemini CLI](docs/setup-gemini-cli.md), or [Grok Bot](docs/setup-grok-bot.md).
2. **Paste the setup prompt:** In Qwyx, open **Agent**, find **Run on a schedule** on the Connection tab, click **Copy line**, and paste it into your client. The prompt reads: Set up the [**Qwyx Trading Agent**](https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/bootstrap/SKILL.md).
3. **Set your limits:** Answer a few quick questions (such as dollar allocation per run and schedule). The agent saves your preferences in Qwyx, schedules itself, and tells you when the first research session starts.

## Steering and control

- **Direct its research:** Drop a plain-text direction on the **Agent** page in Qwyx, under **Directions & Settings** (for example, "Test only sector ETFs this week"). The agent reads open directions at the start of every session and prioritizes them ahead of its own queue.
- **Adjust limits anytime:** Update settings on the **Memory** page in Qwyx under **Directions**. Qwyx validates every value against your plan and account.
- **Pause or stop cleanly:** Turn off the schedule in your AI client to stop future sessions. To halt live runs as well, pause or stop any runs prefixed with `Lab: ` on the **Runs** page.
- **Least-privilege MCP tools:** Disable any MCP tools the agent does not need; [docs/tools.md](docs/tools.md) lists the exact allowlist and denylist.

## Accounts and plans

The agent itself is free and open source (MIT) and runs on your Qwyx account (paper or real-money):

| | Free | Pro |
|---|---|---|
| Backtests | Many per session | Many per session |
| Concurrent runs | 1 (best strategy) | Up to your configured limit |
| News tests (backtests of screens with and without a news filter) | No | Yes |

Your AI client may also charge for usage or scheduled runs.

## Questions

**How do I get access to Qwyx?** Qwyx is invite-only for now. [Join the waitlist](https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent) for early access.

**Will this guarantee profits?** No. Most strategy ideas fail validation, and strategies that pass backtests and forward tests can still lose money in live markets. Qwyx gives you a disciplined research loop and transparent dollar benchmarks against SPY so you can judge every strategy on real numbers.

**Does it share strategies between users?** No. This repo only defines the open-source research method; your agent develops, backtests, and runs its own strategies inside your private Qwyx account.

**What data goes to Qwyx?** Backtests, strategies, stacks, runs, and research notes live in your Qwyx account. If the agent encounters a Qwyx bug, it can file a short report through Qwyx's feedback tool, which strips API keys and account numbers. Anything processed locally or through your AI client follows that client's data policy.

---

<div align="center">

<a href="https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent"><img src="assets/qwyx-mark.svg" alt="Qwyx" width="48"></a>

**Qwyx: investing that compounds intelligence.**

<a href="https://qwyx.ai/?utm_source=github&utm_medium=readme&utm_campaign=trading-agent"><img src="https://img.shields.io/badge/Join_the_waitlist-qwyx.ai-C8B87A?style=for-the-badge&labelColor=08090B" alt="Join the Qwyx waitlist"></a>

<sub>Not financial advice. You are responsible for any account you connect. Read the <a href="DISCLAIMER.md">disclaimer</a>.</sub>

</div>
