# How the agent tells an edge from luck

An idea can look good on past prices by luck. The agent runs three tests in order, and an idea moves on only when it passes the one before. Most ideas fail. When none passes, the agent runs nothing and says so: it never starts a run to look busy.

## Before any test: SPY on your own engine

The agent backtests buying and holding SPY on the TUNE window (by default **2017 to 2024**) and on the HOLDOUT window, on the same backtest engine it uses for every idea. It measures this on your account, and again when Qwyx's engine changes, so each gate compares like with like.

Every backtest charges the costs your trades pay: no commission (Alpaca charges none on stock trades) and 5 basis points of slippage a side, an assumption for an opening fill in liquid stocks that you can change with a direction. Results from before Qwyx had these cost settings charged 0.1% commission a side, so the agent reruns a test before it judges it. A stop-loss fills during the day at its stop price in a backtest (or at the open when a stock gaps below it), and a live run places a broker stop order at the same price after each buy.

Some ideas never count for a gate: a basket of stocks picked by name (hindsight picks them), leveraged or inverse ETFs (they pass by market timing, not by a swing edge), and buying a fixed list and selling on a timer (that only churns a buy-and-hold position).

## 1. TUNE: find the best version

The agent tests a grid of versions of one idea on the TUNE window (by default **2017 to 2024**), all in one sweep. It judges the grid as a whole. The best version passes when, over that window:

- it made money,
- its Sharpe ratio (return for the risk taken) was at least 0.85, and at least 0.10 above SPY's on the same engine,
- its worst drop was under 20%, and
- it made at least 200 trades (25 a year), so the result is not a few lucky trades.

Then two checks that the best version is not luck:

- **Plateau:** the grid has at least 9 distinct versions, and at least a third of all of them had a Sharpe ratio at least SPY's on the same engine (and at least 0.75), with a worst drop under 25%. One good version among bad ones is luck.
- **Stability:** the best version made money, with enough trades, in each half of the window (by default 2017 to 2020 and 2021 to 2024): at least 75 trades in a four-year half.

The agent writes down the best version and these numbers before it looks at any newer data.

## 2. HOLDOUT: did the edge keep working?

The best version gets exactly **one** test on 2025 to the end of last month. The agent never tunes on this window. If the version fails, the whole grid is done: the agent does not try its siblings on the same data, because enough tries would pass by luck. The next idea must change the rule, not just a number.

The question here is "did the edge keep working", not "did it beat SPY". It passes when it made money, its Sharpe ratio was at least 0.50, its worst drop was under 20%, it made at least 23.5 trades a year (45 over 2025-01-02 to 2026-11-30), its win rate and dollars per trade held up against TUNE, and it earned at least half of what SPY earned per dollar invested, so market drift alone does not pass.

## 3. The forward test: live prices, going forward

A HOLDOUT pass runs on the Qwyx account you connected. After 20 closed trades, and once more at 30, the agent compares the run with its backtest:

- the win rate is no more than 15 points below the backtest's,
- the average dollars per closed trade are at least half the backtest's, and
- the run has made money.

A run that passes is a winner. On Pro, the agent starts a second, larger run of it.

## News as a filter (Pro)

When news tests are on, the agent checks whether a news filter makes a working screen better. It takes the screen of a version that passed HOLDOUT (or, until one has, the best screen still in play), and backtests its 6 best versions with and without news criteria: recent headlines, their sentiment, and no bearish news. Qwyx's news history starts in mid-2021, so this test uses its own window, from June 2021 to the end of TUNE (by default **2021 to 2024**).

A news version passes when, over that window, its Sharpe ratio is at least 0.20 above the same version without news, it meets the TUNE bar above (Sharpe at least 0.85 and at least 0.10 above SPY's on the same window, it made money, worst drop under 20%, at least 25 trades a year). Then it gets one HOLDOUT test like any other best version, and a forward test if it passes.

## Loss limits

- **Per run:** each Lab run is created with a 10% loss limit that Qwyx holds on its server: at -10% of its budget, Qwyx sells the run's own shares and stops it. The agent checks it too, and retires any Lab run that is down 10% of its budget.
- **Per candidate:** after 20 closed trades, a run down more than 2.5% of its budget is retired.
- **All runs together:** when all Lab runs, live and stopped, are down 10% of (dollars per run x most runs at once), the agent starts no new run until you write a new direction. It keeps researching.

When it retires a run, it closes the run with `close_run`: Qwyx stops the run, cancels its own orders and stop orders, and sells exactly that run's own shares (see [tools.md](tools.md)), so nothing is left without an exit and no other holding is touched. Qwyx's order tools work only on a paper account, so on a real-money account Qwyx refuses that sale: the agent then stops the run and lists each symbol and the exact share count in its handoff, for you to sell in the Qwyx app.

## Why the score is the runs' own dollars

The agent's score is what its Lab runs made, in dollars. SPY is shown for information only: a run that sits in cash "beats" SPY when the market falls and still makes nothing.

## A worked example

Made-up numbers. They show the method, not a result. SPY on the same engine: TUNE Sharpe 0.75; HOLDOUT +$24,000 on $100,000.

| Stage | Result | Sharpe | Worst drop | Trades | Verdict |
|---|---|---|---|---|---|
| TUNE, $100,000 | +$90,000 | 0.92 | -15% | 260 | Pass: 9 of 18 versions at Sharpe 0.75 or more; both halves made money |
| HOLDOUT, $100,000 | +$12,000, $40,000 invested on average | 0.70 | -11% | 52 | Pass: $0.30 per dollar invested against SPY's $0.24 (half is $0.12) |
| Forward test, $10,000 | +$420 | | | 22 | Pass: win rate 58% against 61% in the backtest; $19 a trade against $23 in the backtest ($12,000 / 52 trades, scaled to $10,000), so more than half |
