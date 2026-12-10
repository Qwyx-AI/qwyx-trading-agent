# The tools your agent uses

Qwyx gives your agent its tools over MCP, a standard way for AI tools to connect to apps. This page lists the tools the agent uses, the tools it never calls, and how to turn those off.

## What the agent uses

It reads your account and the market, runs backtests, keeps a research journal, and starts and stops its own runs. Every strategy, stack and run it makes has a name that starts with "Lab: ".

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
- `run_backtest`
- `run_screen_backtest`
- `get_screen_backtest_result`
- `create_strategy`
- `refine_strategy`
- `get_refine_result`
- `confirm_refine`
- `create_stack`
- `update_stack`
- `list_stacks`
- `create_run`
- `update_run_status`
- `get_market_news`
- `send_feedback_report`
- `list_my_feedback_reports`
- `list_directions`
- `get_agent_settings`
- `get_plan`
- `save_agent_settings`
<!-- /tools:uses -->

## Turn these off

The agent never calls these tools. Some place or cancel orders, close positions, share a strategy in public, delete your work, or set up recurring buys. Turn them off in your AI tool, so that no text the agent reads can make it call one.

<!-- tools:never-call -->
- `place_order`
- `run_stack`
- `create_allocation`
- `close_position`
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
