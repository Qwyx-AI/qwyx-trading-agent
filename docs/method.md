# How the agent tells an edge from luck

An idea can look good on past prices by luck. The agent runs three tests in order, and an idea moves on only when it passes the one before.

## 1. TUNE: find the best version

The agent tests a small grid of versions of one idea on **2017 to 2024**. It tunes as much as it wants on this window. A version passes when, over that window:

- it made more dollars than buying and holding SPY with the same money,
- its worst drop was under 20%, and
- it made at least 25 trades a year, so the result is not a few lucky trades.

The agent picks the best version and writes down why, before it looks at any newer data.

## 2. HOLDOUT: one look at data it never tuned on

The best version gets exactly **one** test on 2025 to the end of last month. The agent never tunes on this window. If the version fails, the whole idea is done: the agent does not try its siblings on the same data, because enough tries would pass by luck. The next idea must change the rule, not just a number.

The test passes on the same three bars as TUNE.

## 3. The forward test: live prices, going forward

A HOLDOUT pass runs on the Qwyx account you connected. After at least 20 closed trades, the agent compares the run with its backtest:

- the win rate is within 15 points of the backtest's,
- the average dollars per closed trade are at least half the backtest's, and
- the run is still ahead of SPY in dollars.

A run that passes is a winner. On Pro, the agent starts a second, larger run of it. The agent stops a run that is more than 10% of its run size behind SPY after 20 closed trades, or that drifts outside the gate after 30.

## Why dollars and SPY

The agent reports every result in dollars, next to what the same money made in SPY over the same days. A strategy that made $800 while SPY made $1,500 left you $700 behind an index fund, even with a good-looking win rate.

## A worked example

Made-up numbers. They show the method, not a result.

| Stage | Strategy | SPY, same money | Worst drop | Trades | Result |
|---|---|---|---|---|---|
| TUNE, $100,000 | +$212,000 | +$185,000 | -16% | 240 | Pass |
| HOLDOUT, $100,000 | +$31,000 | +$27,000 | -11% | 52 | Pass |
| Forward test, $10,000 | +$700 | +$350 | -4% | 22 | Pass: win rate 57% against 60% in the backtest; $32 a trade against $60 in the backtest ($31,000 / 52 trades, scaled to $10,000), so more than half |
