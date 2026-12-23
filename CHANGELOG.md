# Changelog

## v0.10.0 - 2026-12-23

Needs no newer Qwyx than v0.9.0.

- Thesis runs. When a trader's direction asks for it, the agent turns a stack with a written thesis into one small run with no backtest: half of `run_usd` unless the direction gives an amount, at most 5 live, a 15% trailing stop, a 60-session limit and `max_loss_pct` 10. Each thesis needs a dated event and one fact that would prove it wrong. The agent copies the trader's stack and never changes it, runs each thesis once, and keeps score of every run, losers included. Without a direction it starts none.

## v0.9.0 - 2026-12-21

Requires Qwyx with credit spreads, iron condors and long options in options structure backtests.

- Five more options structure kinds in backtests, sweeps and `analyze_option_structure`. `structure` now takes `kind` "put_credit_spread", "call_credit_spread", "iron_condor", "long_call" and "long_put" on SPY, QQQ or IWM, monthly expiries only, defined risk only (naked short options stay refused). New `structure` fields: `wing_width` (default 5 dollars) or `wing_strikes` for credit spreads and iron condors, `max_loss_pct` inside `structure` to size contracts as floor(budget / maximum loss of one), and `stop_loss_pct` for long_call and long_put (`stop_loss_multiple` stays for credit structures). `list_strategies` now returns eight structure_presets: cash_secured_put, covered_call_overlay, wheel, put_credit_spread, call_credit_spread, iron_condor, long_call and long_put.
- Structure sweeps and `analyze_option_structure`. `run_backtest_sweep`'s `grid` now also takes `wing_width`, `wing_strikes` and `stop_loss_pct`, still restricted to at most the two variants written in the hypothesis note so sweeps never turn into a search. `analyze_option_structure` adds legs (each leg with side, price and fill as its modeled fill), width, debit_per_share, debit_usd, collateral ($0.00 for long options because the debit leaves cash at entry), max_loss_usd, breakevens and payoff_at_expiry.
- Options economics and honesty rules. Each leg fills at its own daily bar close with its own half-spread and $0.10 per contract fee, so a spread pays the half-spread on every leg. With `cash_yield` true, the maximum loss held in cash behind a credit spread or iron condor and any idle cash earn BIL's daily return, while a long option's debit leaves cash at entry so only the remaining idle cash earns BIL's return; cash_interest_usd is never presented as option income. Credit spreads, iron condors and long options require `assignment_policy` "avoid" (`close_at_dte` 1 by default), and any structure still open at expiry settles each leg in cash at intrinsic value, which understates pin and early-assignment risk. Credit spreads and iron condors take losses in a few large steps and are never presented as income or an edge. Finding notes add largest_structure_loss_usd, largest_max_loss_at_entry_usd, premium_paid_usd (for long options) and settled_at_expiry. Structure results stay research only and never go live.

## v0.8.0 - 2026-12-20

Requires Qwyx with earnings maximums in screens, options research tools and options structure sweeps.

- Earnings maximums in screens. `run_screen_backtest`, `run_backtest_sweep`, `get_screen_picks` and `create_run`'s `screen_binding` take `sue_max`, `earnings_return_max_pct` and `earnings_gap_max_pct`. A symbol without the value fails a maximum as it fails a minimum. The skill's Earnings reaction and Short side sections now require a negative reaction or a miss on the short side after an event (for example `earnings_return_max_pct` -5, `earnings_gap_max_pct` -3, or `sue_max` 0 with rank_by "sue"), and a day with fewer qualifying reports can pick fewer than `short_picks`. `earnings_at_reaction_open` also works with `sue_max`.
- Options structure backtest changes. `run_backtest` and `find_prior_experiments` now accept `cash_yield` true with a `structure`: collateral behind a put and idle cash earn BIL's daily return, reported in cash_interest_usd and cash_interest_missing_days and included in beats_hold_usd. The skill passes `cash_yield` true on structure backtests as on every other test, writes cash_interest_usd in the finding note, and keeps cash interest separate from option income. `list_strategies` returns structure_presets (cash_secured_put, covered_call_overlay and wheel) that the agent may start from. `run_backtest_sweep` now takes `structure` and a `grid` over `otm_pct`, `target_delta`, `target_dte`, `close_at_dte`, `profit_target_pct`, `stop_loss_multiple` and `underlying`, up to 50 rows, with failed_rows and rows_not_run; the skill restricts sweeps to the written variants in the hypothesis note so sweeps never turn into a search. The skill also describes option-cycle trade counting (total_trades, win_rate, share_pnl_usd and the 24 most recent trades of trades_count), why equal_weight with no stock exit settings keeps only the structure's own exits active even with `structure_enters_always` true, and reporting modeled_mark_sessions, open_option_sessions and warnings. Structure results stay research only and never go live.
- Options research tools. Added read-only `analyze_option_structure` and `get_iv_history` to the session tool list and to the Options structures section. `analyze_option_structure` shows the contract the engine would choose, modeled fill, collateral, maximum loss and breakevens (without checking an entry signal, options level, contract tradability or market hours when called live). `get_iv_history` gives 30-day at-the-money implied volatility, iv_rank and iv_percentile over Qwyx's history starting in February 2024. The agent uses them only as context for a written hypothesis and for the handoff, never to skip a written hypothesis and never as evidence of an edge.
- Short runs reporting. Confirmed the released position_side and side fields across `list_orders`, `list_runs`, `get_performance` and `get_positions`.

## v0.7.0 - 2026-12-17

Requires Qwyx with short selling in runs and options structure backtests.

- The short side in runs. A run sells short only when Qwyx has turned on short selling in runs, and it needs a paper account for now. While it is off, `create_run` refuses a strategy with allow_short. The skill's new Short runs part says what the agent does then: on a paper account it calls `create_run` once, and when Qwyx refuses, it writes the refusal in the handoff and keeps the candidate as a backtest result. It tries again once a month. It never turns allow_short off or deploys the long side alone in its place. On a real-money account it does not try.
- When Qwyx accepts a short run, the skill describes it: a budget of its own, short picks through `short_picks` in `create_run`'s `screen_binding` or `short_symbols` in `set_run_picks`, the checks Qwyx makes before each short sale, the stop buy on every short (exit_reason short_stop), covers capped at the run's own short shares, and no two runs on opposite sides of one stock. A run's P&L does not include borrow fees, while its backtest charged 1% a year. The agent reports a short run's long and short dollars apart and never gives only their net. Short sales in runs are a new broker check.
- Options structure backtests. `run_backtest` takes `structure` (a cash-secured put, a covered call or the wheel on SPY, QQQ or IWM) and `structure_enters_always`, and `find_prior_experiments` takes the same two. The skill's new Options structures section covers the settings, the calls Qwyx refuses with a structure, and the estimated spreads and fees. The options history starts in February 2024, so a structure result cannot pass the stage gates. The agent describes what happened in dollars against holding the underlying, and never calls a structure result an edge. Runs cannot trade structures.

## v0.6.0 - 2026-12-17

Requires Qwyx with short selling in backtests (backtest engine 20).

- Short selling in backtests. A strategy with allow_short can sell short in `run_backtest`, `run_screen_backtest` and `run_backtest_sweep`, and a screen with `short_picks` sells the bottom of its ranking short. The skill's new Short side section covers when the agent may test it (a written hypothesis with a published source), three families (long-short ranks on a stock screen, short sales after weak earnings reactions, and pairs in the agent's own code), the settings it uses, and how it judges a result: a book as short as it is long is compared with a mix that is nearly all T-bills, so the agent also writes beta and alpha, counts short trades as trades, and says when the account's limits blocked most shorts. Qwyx runs do not sell short, so the agent never starts a run with allow_short, and a passing short hypothesis stays research.
- The borrow fee stays at Qwyx's default of 1% a year. The agent never sets `borrow_fee_pct` to 0, and every short result says that the shortable rule is a stand-in: Qwyx has no history of which stocks could be borrowed.
- The scoped test count (`trials_since`) now counts tests on every backtest engine version, so a new engine no longer starts it again from zero. The skill and the method page say so.
- Results from older backtest engines are not comparable with engine 20 results: the agent reruns before it judges.

## v0.5.3 - 2026-12-17

Requires Qwyx with the Agent page (released 2026-12-17).

- New page names. Qwyx now has one Agent page with three tabs: Connection, Memory, and Directions & Settings. It replaces the Your agent page, the Memory page and the MCP settings page. The skills, the README and the Grok Bot setup steps name the new page and tabs. Old links to the earlier pages still open the right tab.

## v0.5.2 - 2026-12-16

Requires Qwyx with the paper-account exit at the close (released 2026-12-16).

- Selling at the close on a paper account. Alpaca's paper trading accepts market-on-close orders and does not fill them, so a paper run with exit_at_close_sessions used to sell at the next open. Qwyx now sells a paper run's shares with a market order in the session's last minutes; a real-money run still sends a market-on-close order. The skill describes both, and its broker check tells the agent which order to expect on each kind of account. A paper exit fills a few minutes before the close, so it can differ a little from the close price the backtest uses.

## v0.5.1 - 2026-12-16

Requires Qwyx with `trials_since` on backtests.

- A test count that starts with the written test plan. The deflated Sharpe ratio counted every old test of the same template, so on a busy template no new result could reach the bar. The agent now records the day its written test plan started in a "Test plan start:" note, before any test, and passes it as `trials_since` with every `run_backtest`, `run_screen_backtest` and `run_backtest_sweep`. It judges by scoped_deflated_sharpe, which counts every test of any strategy since that day on the current engine, and writes deflated_sharpe, over every test of the same template, next to it. It never moves the date later or picks it after seeing results; only the trader's direction can set another date.

## v0.5.0 - 2026-12-15

Requires Qwyx with matched-benchmark results, decision experiments and filing text (released 2026-12-15).

- A new way to judge a backtest. The agent compares each strategy with a matched mix of SPY and T-bills at the strategy's own average market exposure (beats_matched_usd), not with a fully invested index, and pays idle cash a T-bill return in every backtest (`cash_yield`). It reads the deflated Sharpe ratio, which allows for every test the account has run of the same strategy, and treats a value near one half or lower as luck. The TUNE gate now asks for a result above the matched mix, a deflated Sharpe ratio of at least 0.95, a worst drop no deeper than the mix's and under 25%, profit in each half and in most years, enough trades, and a win over a named control. The plateau check and the separate half-window backtests are gone.
- Written hypotheses instead of grids. Each test is one idea with published, fixed settings, a control and at most two variants, written before any result. HOLDOUT is a veto, never a second optimizer. The forward test says plainly that tens of trades cannot show skill, and a winner is never called proven.
- New research families: each fund against its own 200-day average with a T-bill fund for the idle budget (optionally sized by volatility and re-weighted), rotation on a fixed fund list (`symbols`, `skip_days`), stock momentum that skips the last month among the largest stocks (`market_cap_top_n`, `max_volatility`, a composite rank), the earnings reaction bought at the next open on a daily screen (`earnings_return_min_pct`, `earnings_gap_min_pct`, `enter_at_rebalance_open`), and dip buying only while market volatility is high, with the opposite gate as the control. The SUE-only earnings-drift grid is retired. A 200-day average now works through the trend filter.
- Decision experiments: the agent can test whether its reading of past news (`get_market_news` with `start` and `end`) and SEC filings (`get_filing_text`, `get_filing_changes`) improves a fixed rule's trades, recording each PASS or VETO before the outcome as a shadow trade (`create_decision_experiment`, `record_agent_decision`, `get_decision_experiment`, `list_decision_experiments`, `close_decision_experiment`). It never tests a model on dates before its training cutoff.
- Execution and risk settings: limit orders with a time limit, a spread filter and a position cap by trading volume, a per-stock cost model for backtests (`spread_model`) and the measured cost of live fills; selling at the close, daily picks for a run (`set_run_picks`), a hedge in a 1x inverse index fund with beta and exposure (`get_risk_status`), and buying volatile stocks smaller as a risk what-if (`volatility_action`). Selling at the close, limit orders, the hedge, band trims and daily screen binding are not yet confirmed with the broker: the agent tries each on a small run first, reads the orders back and reports any difference, and never calls them proven.
- Results from older backtest engines are not comparable with engine 19 results: the agent reruns before it judges.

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
