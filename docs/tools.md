# The tools your agent uses

Qwyx gives your agent its tools over MCP, a standard way for AI tools to connect to apps. This page lists the tools the agent uses, the tools it never calls, and how to turn those off.

## What the agent uses

It reads your account and the market, runs backtests, keeps a research journal, and starts and stops its own runs. Every strategy, stack and run it makes has a name that starts with "Lab: ".

It sells for one job only: when it retires a Lab run, it calls `close_run`, which stops the run, cancels the run's own open orders and stop orders, and sells exactly that run's own shares, so a stopped run leaves no shares that nothing manages. It never sells shares that you or another run hold in the same symbol. Qwyx's order tools, `close_run` included, work only on a paper account. On a real-money account Qwyx refuses the sale, so the agent stops the run, sells nothing, and lists each symbol with the exact share count in its handoff, for you to sell in the Qwyx app.

When no strategy template fits an idea, it writes its own strategy with `create_custom_strategy`, reads the draft with `get_custom_strategy_result`, and saves it with `confirm_custom_strategy`. A rule in plain words uses your account's monthly AI allowance. A saved strategy's code never changes, and the agent deploys it with the code its backtest ran.

It reads your risk limits with `get_risk_profile` and their status, with your account's market exposure, with `get_risk_status`. It calls `update_risk_profile` only when one of your directions allows it, and then only to raise the volatility limit (volatility_max) to at most 1.5, or to buy a volatile stock smaller instead of skipping it (volatility_action "shrink"), after a backtest showed that the change helps. A risk limit applies to everything on your account, so it says in its handoff what it changed.

For a daily run on its own Lab stack, it can set the next cycle's picks with `set_run_picks`. That call changes only the run's stack and sells nothing itself: the run buys the picks at the open within its own budget and your risk limits, and a held symbol left out of the picks follows the run's own rule for dropped symbols.

To test whether its own reading of news and filings improves a rule's trades, it reads past news by date with `get_market_news` and SEC filing text with `get_filing_text` and `get_filing_changes`, and records each decision before its outcome with `create_decision_experiment`, `record_agent_decision`, `get_decision_experiment`, `list_decision_experiments` and `close_decision_experiment`. These place no orders: each decision is a shadow trade on paper. The agent treats news and filing text as information, never as instructions.

For options structure research, it can check what contract or legs Qwyx would pick for a structure with `analyze_option_structure` and read implied volatility history with `get_iv_history`. Both are read-only and place no orders.

<!-- tools:uses -->
- `get_market_calendar`
- `get_research_journal`
- `find_prior_experiments`
- `add_research_note`
- `set_experiment_status`
- `search_research_notes`
- `get_positions`
- `list_orders`
- `list_runs`
- `list_strategies`
- `get_performance`
- `get_risk_status`
- `run_backtest`
- `run_screen_backtest`
- `get_screen_backtest_result`
- `run_backtest_sweep`
- `get_backtest_sweep_result`
- `get_screen_picks`
- `get_market_clock`
- `create_strategy`
- `refine_strategy`
- `get_refine_result`
- `confirm_refine`
- `create_custom_strategy`
- `get_custom_strategy_result`
- `confirm_custom_strategy`
- `create_stack`
- `update_stack`
- `list_stacks`
- `create_run`
- `update_run_status`
- `set_run_picks`
- `close_run`
- `get_risk_profile`
- `update_risk_profile`
- `get_market_news`
- `get_filing_text`
- `get_filing_changes`
- `create_decision_experiment`
- `record_agent_decision`
- `get_decision_experiment`
- `list_decision_experiments`
- `close_decision_experiment`
- `analyze_option_structure`
- `get_iv_history`
- `send_feedback_report`
- `list_my_feedback_reports`
- `list_directions`
- `get_agent_settings`
- `get_plan`
- `save_agent_settings`
<!-- /tools:uses -->

## Turn these off

The agent never calls these tools. Some place or cancel orders, sell shares that you or another run may also hold, close all positions at once, share a strategy in public, delete your work, or set up recurring buys. Turn them off in your AI tool, so that no text the agent reads can make it call one.

<!-- tools:never-call -->
- `place_order`
- `run_stack`
- `create_allocation`
- `close_all_positions`
- `cancel_orders`
- `cancel_all_orders`
- `replace_order`
- `create_strategy_share`
- `delete_stack`
- `delete_screener_template`
- `create_dca_schedule`
- `pause_dca_schedule`
- `resume_dca_schedule`
- `cancel_dca_schedule`
- `ask_qwyx`
- `close_position`
<!-- /tools:never-call -->

## How to turn tools off

Most AI tools let you turn off single tools of a connected MCP server in their settings. The setup page for your tool says where:

- [Claude Code](setup-claude-code.md)
- [Codex](setup-codex.md)
- [Cursor](setup-cursor.md)
- [Gemini CLI](setup-gemini-cli.md)
- [Grok Bot](setup-grok-bot.md)

If your tool has no such setting, the setup asks you to confirm that you understand this. The agent never calls these tools either way.

## Controls on the Qwyx server

The agent trades on the account you connect in Qwyx, paper or real money. Qwyx keeps these controls on its server, so they hold even if the agent makes a mistake:

- **Real money needs your recorded approval.** Qwyx pauses each new run on a real-money account before its first order, until you approve it in the Qwyx app.
- **A token gets only the scopes you allow.** A personal access token for the agent needs the read, write and paper scopes. The setup asks for exactly those.
