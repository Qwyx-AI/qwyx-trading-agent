# Changelog

## v0.3.0 - 2026-12-13

Requires the Qwyx release of 2026-12-13 or later.

- Backtests charge what your trades cost: no commission and 5 basis points of slippage a side. The agent reruns results from before this change before it judges them.
- The agent describes Qwyx's new stops and drawdown gate. Stop-losses now fill during the day at the stop price, and live runs place a broker stop order after each buy. The drawdown gate reads the fall from the highest close of the last 63 sessions.
- Screen strategies run with a screen binding: Qwyx refreshes the run's picks each week or month, the same way the backtest did. Each run has a 10% loss limit on the Qwyx server.
- The agent retires a run with `close_run`. It sells only that run's own shares and cancels the run's orders and stop orders. `close_position` is now on the list of tools to turn off.
- The agent can test a higher volatility limit in a backtest. It changes your risk limits only when your direction allows it, and then only the volatility limit, up to 1.5.
- The agent reads the research journal in its short form, and reads how much of each run's budget is invested.
- Each session first checks that your Qwyx connection has every tool it needs, and stops if one is missing.
- For contributors: qwyx-tools.txt lists the released Qwyx tools the skill names, with their parameters. The checks fail when a doc names a tool or parameter that is not in that file, and GitHub Actions runs the checks on every pull request.
