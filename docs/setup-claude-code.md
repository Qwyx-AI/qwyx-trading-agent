<!-- Checked 2026-12-09 against https://code.claude.com/docs/en/mcp and https://code.claude.com/docs/en/routines -->
# Set up in Claude Code

## 1. Connect to Qwyx

Claude Code signs in to Qwyx with OAuth, so you need no token.

1. In a terminal, run:

   ```
   claude mcp add --transport http --scope user qwyx https://api.qwyx.ai/mcp/
   ```

2. Start Claude Code, type `/mcp`, pick **qwyx** and choose to authenticate. A browser page from Qwyx asks you to allow the connection. Allow read, write and paper.

Turn off the tools listed in [the tool list](tools.md) under "Turn these off": in `/mcp`, open **qwyx** and turn each one off. If your version of Claude Code cannot turn off single tools, the agent still never calls them.

Then paste the setup line, as in step 2 of the [README](../README.md#set-up-in-three-steps). The agent asks a few questions and saves your settings in Qwyx.

## 2. Schedule

Claude Code runs scheduled jobs as **routines** in the cloud, so your computer can be off.

1. Connect Qwyx to your Claude account as a connector, at claude.ai under Settings > Connectors, with the server URL `https://api.qwyx.ai/mcp/`. Sign in when it asks.
2. Create a routine at claude.ai/code/routines (or with `/schedule` in Claude Code). Include only the Qwyx connector. The routine needs no repository.
3. Set the schedule to your wake times. In UTC, the default is `0 13,17,19 * * *`.
4. Set the routine's prompt to exactly:

   > Follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md.

Routines need a paid Claude plan.
