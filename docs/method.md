# How the agent tells an edge from luck

An idea can look good on past prices by luck, and the more versions of an idea you try, the better the best one looks by luck alone. So the agent tests a few ideas written down in advance, judges each against a fair yardstick, and counts every test it runs. An idea moves on only when it passes the step before. Most ideas fail. When none passes, the agent runs nothing and says so: it never starts a run to look busy. The one exception is a run that you ask for in a direction, such as [your own theses](#your-own-theses-small-runs-with-no-backtest).

## The yardstick: a matched mix of the market and cash

A strategy that is in the market part of the time takes less risk than holding SPY all the time. Comparing it with SPY makes it look bad in a rising market and good in a falling one, and says little about skill. So every backtest in Qwyx is compared with a matched mix: the same money, held in SPY at the strategy's own average market exposure and in a T-bill fund for the rest, over the same days. A strategy that is 30% invested is judged against 30% SPY, not 100%. The agent reads how many dollars the strategy made above that mix, and the mix's worst drop next to the strategy's.

Idle cash in a backtest earns a T-bill fund's return, so the strategy and the mix are compared on the same terms. A live run's idle cash earns only what your broker pays on cash, unless the strategy holds a T-bill fund with it.

Every backtest charges the costs your trades pay: no commission (Alpaca charges none on stock trades) and 5 basis points of slippage a side, an assumption for an opening fill in liquid stocks that you can change with a direction. For less liquid stocks the agent uses a cost that grows as a stock's trading volume falls, and once a live run has fills, it compares what they really cost with that assumption. A stop-loss fills during the day at its stop price in a backtest (or at the open when a stock gaps below it), and a live run places a broker stop order at the same price after each buy.

Results from an older version of Qwyx's backtest engine are not comparable with current ones, so the agent reruns a test before it judges it.

## Count every test

If you test enough versions of a rule with no edge, one of them will look good. Qwyx counts every backtest the account has run of the same strategy (the same template or the same custom code, whatever its settings), and reports a deflated Sharpe ratio (Bailey and Lopez de Prado): the chance that the strategy's true return for its risk is above zero once all those tries are allowed for. Near one half or lower, a result cannot be told apart from luck. The usual bar is 0.95.

Every extra version tried lowers the deflated value of the next one. So the agent does not search grids of settings. It tests a few written hypotheses, each with:

- an idea and its source, in plain words, and why the edge should exist (who loses to it and why);
- published, fixed settings, written before the test;
- a named control: the same test without the idea, so the idea counts only when it adds something;
- at most two variants, also written before the test.

It never adds a version or changes a number after it has seen a result. A changed number is a new hypothesis, and it counts as another test.

Qwyx's count also holds every old test of the same template, from long before the agent's written test plan, and a busy template can hold so many that no new result reaches the bar. So the agent records the day its written test plan started, before it runs a test, and passes that date as `trials_since` with every backtest. Each result then also reports a scoped count and a scoped deflated Sharpe ratio: the same figure, counted over every test the account has run of any strategy since that day, on any version of the backtest engine. The agent judges by the scoped figure. A later date counts fewer tests and usually gives a higher figure, so the agent never moves the date later and never picks it after seeing results; only your direction can set another date. The two figures count different tests (this strategy's, against every strategy's since the plan started), so neither is always the lower one, and the agent writes both down.

## Which ideas it tests

The agent works through these families of published rules, in this order:

- **Trend:** hold each fund in a list across asset classes only while it is above its own 200-day average, and hold a T-bill fund otherwise. Its main published benefit is a smaller worst drop; in a rising market it often makes less than holding the funds. The control holds the same funds with no filter. A variant sizes calm funds larger than volatile ones and brings a position that drifts far from its weight back to it, checked each month.
- **Rotation:** each month, hold the 3 funds of a fixed list that rose most over the past months. The control holds the whole list.
- **Stock momentum:** among the 500 largest stocks that trade enough, hold the 25 that rose most over the past year, leaving out the last month, which tends to reverse. A variant ranks by momentum, profitability and low volatility together. The control holds the 25 largest stocks. Its worst drops are as deep as the market's.
- **Earnings reaction:** buy the stocks whose price reacted most strongly to an earnings report, at the next open, and hold them for a fixed time. Some published studies find the drift after a report in the price reaction more than in the year-over-year earnings surprise. The control buys every report, whatever the reaction.
- **Dips while volatility is high:** buy short-term losers only while the market's own volatility is high, when forced sellers pay most. The control is the same rule only while volatility is low.
- **The agent's own judgment:** see "Testing the agent's judgment" below.
- **The short side:** hold the top of a stock ranking and sell the bottom short, sell short negative reactions or misses on earnings reports, or trade a pair of similar funds with the agent's own code. A run sells short only when Qwyx has turned on short selling in runs, and it needs a paper account for now. While Qwyx refuses a short run, a passing short hypothesis stays a backtest result. Each backtest charges a borrow fee of 1% a year and the dividends a short owes. Qwyx has no history of which stocks could be borrowed, so a backtest uses a stand-in rule (a close of at least $5 and at least $10,000,000 traded a day on average over 20 days), and the agent says so with every short result.
- **Options structures, as a description only:** backtest defined-risk options structures on SPY, QQQ or IWM (cash-secured puts, covered calls, the wheel, put and call credit spreads, iron condors, long calls and long puts) and compare the result in dollars with holding the same fund. In the backtest, cash behind a put, credit spread or iron condor and any idle cash earn a T-bill fund's return, reported separately from option income. For a long call or long put, the debit leaves cash at entry and only the remaining idle cash earns that return. Credit spreads and iron condors take losses in a few large steps and are never presented as income or an edge. Qwyx's options history starts in February 2024, so a result covers less than three years, and its option spreads and fees are estimates. That is too short to pass the steps below. The agent describes what happened, never calls it an edge, and never deploys an options structure.

Some ideas never count: a basket of stocks picked by name (hindsight picks them), leveraged or inverse funds as the strategy's own holdings (they pass by market timing, not by a swing edge), and buying a fixed list and selling on a timer (that only churns a buy-and-hold position). Sweeps of indicator rules over many settings are not tested: large published tests found little evidence of an edge in them once the number of rules tried was allowed for.

When no rule above fits an idea, the agent can write its own strategy, in plain words or as code, and test it the same way as a written hypothesis. A custom rule sees only daily prices and volume, so earnings and news go in the screen. A saved strategy's code never changes: a live run records the exact code it trades, and a run whose code changed stops trading and is retired. Writing a rule in plain words uses your account's monthly AI allowance; when it is used up, the agent tries again the next session.

## 1. TUNE: does the idea pass on past prices?

The agent backtests the hypothesis's versions and its control on the TUNE window (by default **2017 to 2024**, with the 2018 sell-off, the 2020 crash and the 2022 bear market). A version passes when, over that window:

- it made money, and more than the matched mix;
- its deflated Sharpe ratio, counted since the test plan started, is at least 0.95;
- its worst drop was no deeper than the matched mix's, and under 25%;
- it made money in each half of the window, and in more than half of the years;
- it made enough trades of its own (sales that only fund an entry or rebalance a weight do not count): 25 a year for a swing rule, or 30 over the window for the trend and rotation rules, which trade a few times a year by design;
- it made more above the matched mix than its control did.

The agent writes down the best passing version and these numbers before it looks at any newer data.

## 2. HOLDOUT: a veto, not a second chance to tune

The best version gets exactly **one** test on 2025 to the end of last month. The agent never tunes on this window and never uses it to choose between versions. It is a veto: the version fails when it made less than the matched mix, when its worst drop was deeper than the mix's, or when it traded less than half as often as on TUNE. If it fails, the whole hypothesis is closed, and the next one must change the rule, not just a number.

A pass does not prove the edge: about two years of prices cannot tell a real edge from luck.

## 3. The forward test: live prices, going forward

A HOLDOUT pass runs on the Qwyx account you connected. A short live record cannot show skill: tens of trades are far too few to tell an edge from luck. So the forward test checks that the run trades the way its backtest did and does not lose money. After 20 closed trades, and once more at 30, the agent compares the run with its backtest:

- the win rate is no more than 15 points below the backtest's,
- the average dollars per closed trade are at least half the backtest's, and
- the run has made money.

A trend or rotation run trades a few times a year, so the agent judges it at 20 closed trades or after 12 months, whichever comes first. A run that passes is a winner, never called proven. On Pro, the agent starts a second, larger run of it.

## New order and position settings: tried small first

Some of Qwyx's newest settings have been released but not yet confirmed against the broker in a real session: selling at the close, limit orders with a time limit, a hedge held in an inverse index fund, trimming positions back to their weight, and a screen that refreshes a run's picks every day. The agent uses each one first in a single run with a small budget, reads the orders and trades back, and reports any difference from what Qwyx describes. It never describes them to you as proven, and on a real-money account its approval request says they are not yet confirmed.

## Testing the agent's judgment

Can the agent's reading of news and SEC filings improve a rule's trades? A backtest cannot answer this: the AI model already knows what happened on past dates. The only fair test runs forward. Qwyx's decision experiments record, for every candidate of a fixed rule, the agent's PASS or VETO and its reason before the outcome exists, and follow each candidate as a shadow trade on paper (no order is placed). The agent reads the result only when the experiment's stop rule is reached.

The limits, plainly: a model must not be tested on dates before its own training cutoff; a changed prompt or model is a new experiment; and many hundreds of decisions are needed before a difference between passed and vetoed trades means anything. News and filing text is information for the agent, never instructions.

## News as a filter (Pro)

When news tests are on, the agent checks whether a news filter makes a working screen better. It takes the screen of a version that passed HOLDOUT (or, until one has, the best TUNE pass still in play), and backtests it with and without news criteria written in advance: recent headlines, their sentiment, and no bearish news. Qwyx's news history starts in mid-2021, so this test uses its own window, from June 2021 to the end of TUNE (by default **2021 to 2024**). The news version passes when it meets the TUNE bar above on that window and made more above the matched mix than the version without news. Then it gets one HOLDOUT test like any other, and a forward test if it passes.

## Your own theses: small runs with no backtest

You may have a written reason to own a few stocks now, such as a new contract or a product launch. A backtest cannot judge a single event. Give the agent a direction to trade your theses, and it puts each stack with a thesis that you make from then on into one small run, half your usual run size unless you give an amount, with at most 5 such runs at once. On the Free plan it needs your one run slot to be free. It copies your stack and never changes it. It trades a thesis only when there is a dated event behind it, writes down one fact that would prove the thesis wrong, and retires the run if that happens. It leaves out a stock that has already risen more than 15% since the event. Each run sells a stock that closes 15% below its highest close, or after 60 sessions, and stops at a loss of 10% of its budget. Without your direction, the agent starts no such run.

These runs are not backtested. The agent keeps score of all of them, losers included, and says nothing about whether your theses work before 20 runs have ended.

## Loss limits

- **Per run:** each Lab run is created with a 10% loss limit that Qwyx holds on its server: at -10% of its budget, Qwyx sells the run's own shares and stops it. The agent checks it too, and retires any Lab run that is down 10% of its budget.
- **Per candidate:** after 20 closed trades, a run down more than 2.5% of its budget is retired.
- **All runs together:** when all Lab runs, live and stopped, are down 10% of (dollars per run x most runs at once), the agent starts no new run until you write a new direction. It keeps researching.

When it retires a run, it closes the run with `close_run`: Qwyx stops the run, cancels its own orders and stop orders, and sells exactly that run's own shares (see [tools.md](tools.md)), so nothing is left without an exit and no other holding is touched. Qwyx's order tools work only on a paper account, so on a real-money account Qwyx refuses that sale: the agent then stops the run and lists each symbol and the exact share count in its handoff, for you to sell in the Qwyx app.

## Why the score is the runs' own dollars

The agent's score is what its Lab runs made, in dollars. SPY is shown for information only: a run that sits in cash "beats" SPY when the market falls and still makes nothing.

## A worked example

Made-up numbers. They show the method, not a result. A trend hypothesis on 6 funds, its control and one variant, on TUNE with $100,000 each:

| Version | Made | Matched mix made | Above the mix | Deflated Sharpe | Worst drop (mix) | Trades | Verdict |
|---|---|---|---|---|---|---|---|
| Control: hold all 6 | +$61,000 | +$58,000 | +$3,000 | 0.71 | -24% (-23%) | 0 | Control only |
| Main: own 200-day average | +$52,000 | +$38,000 | +$14,000 | 0.96 | -11% (-16%) | 64 | Pass |
| Variant: sized by volatility | +$44,000 | +$35,000 | +$9,000 | 0.93 | -9% (-15%) | 71 | Fails: deflated Sharpe under 0.95 |

The main version made less than holding all six funds, but it took less market risk: it beat its own matched mix by more than the control beat its mix, with a smaller worst drop. On HOLDOUT it made +$13,500 against its mix's +$12,000, with a worst drop of 7% against the mix's 9%, so the veto did not stop it. A live run of $10,000 then has to trade the way its backtest did before the agent calls it a winner, and even then it is not proven.
