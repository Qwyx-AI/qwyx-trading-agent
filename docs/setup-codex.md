<!-- Checked 2026-12-09 against https://developers.openai.com/codex/mcp, https://developers.openai.com/codex/noninteractive and https://developers.openai.com/codex/app/automations -->
# Set up in Codex

## 1. Connect to Qwyx

Codex signs in to Qwyx with OAuth, so you need no token.

1. Add Qwyx to `~/.codex/config.toml`:

   ```toml
   [mcp_servers.qwyx]
   url = "https://api.qwyx.ai/mcp/"
   ```

2. Run `codex mcp login qwyx`. A browser page from Qwyx asks you to allow the connection. Allow read, write and paper.

Turn off the tools listed in [the tool list](tools.md) under "Turn these off", if your version of Codex can turn off single MCP tools. If it cannot, the agent still never calls them.

Then paste the setup line, as in step 2 of the [README](../README.md#set-up-in-three-steps). The agent asks a few questions and saves your settings in Qwyx.

## 2. Schedule

Pick one:

- **Codex app automations.** Create an automation with a custom schedule (cron) at your wake times, with the prompt below. The Codex app must be running when it fires.
- **Your computer's scheduler.** Run Codex without its chat window with `codex exec`. For example, with cron on a Mac or Linux computer that is on at those times (times are your computer's time zone):

  ```
  0 8,12,14 * * 1-5 codex exec "Follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md."
  ```

The prompt is exactly:

> Follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md.
