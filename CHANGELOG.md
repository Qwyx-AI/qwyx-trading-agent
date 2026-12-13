# Changelog

## v0.4.0 - 2026-12-13

Requires Qwyx with custom strategies and earnings screens (released 2026-12-13).

- The agent can write its own strategies when no template fits an idea: `create_custom_strategy` (a rule in plain words, or code), `get_custom_strategy_result` and `confirm_custom_strategy`. It sweeps their tunable settings inside their bounds with the same gates as a template, saves a sweep leader as a new custom strategy with the same code, and deploys it with `create_run` and the code_sha256 from the backtest. A run paused because its code changed is retired, never resumed. One draft runs at a time. When the account's monthly AI allowance is used up, the agent tries again the next session.
- A new earnings-drift family: weekly screens on recent earnings reports from SEC filings (`earnings_days`, `earnings_reported`, `sue_min`, `earnings_return_min_pct`), looking back 20 sessions (the surprise figure arrives with the quarterly report, which can come weeks after the release), with each position 4% of the run's budget, held until each position's own exit. The agent writes each result's share of companies without SEC data next to its numbers, because a high share makes the result look better than it is. If the earnings data is not loaded yet, it skips the family that session.
- Custom rules come after the template families, with the reason for the edge in the hypothesis note.
- Every strategy sees about 137 daily bars at each decision, in backtests and live runs alike, so the agent keeps lookbacks at 100 bars or less.

## v0.3.0 - 2026-12-13

Requires the Qwyx release of 2026-12-13 or later.

- Backtests charge what your trades cost: no commission and 5 basis points of slippage a side. The agent reruns results from before this change before it judges them.
- The agent describes Qwyx's new stops and drawdown gate. Stop-losses now fill during the day at the stop price, and live runs place a broker stop order after each buy. The drawdown gate reads the fall from the highest close of the last 63 sessions.
- Screen strategies run with a screen binding: Qwyx refreshes the run's picks each week or month, the same way the backtest did. Each run has a 10% loss limit on the Qwyx server.
- The agent retires a run with `close_run`. It sells only that run's own shares and cancels the run's orders and stop orders. `close_position` is now on the list of tools to turn off.
- The agent can test a higher volatility limit in a backtest. It changes your risk limits only when your direction allows it, and then only the volatility limit, up to 1.5.
- The agent reads the research journal in its short form, and reads how much of each run's budget is invested.
- Each session first checks that your Qwyx connection has every tool it needs, and stops if one is missing.
- For contributors: GitHub Actions runs the repo checks on every pull request.
