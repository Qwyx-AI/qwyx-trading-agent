<!-- Checked 2026-12-09 against https://cursor.com/docs/mcp and https://cursor.com/docs/cloud-agent/automations -->
# Set up in Cursor

## 1. Connect to Qwyx

Cursor signs in to Qwyx with OAuth, so you need no token.

1. Add Qwyx to `~/.cursor/mcp.json`:

   ```json
   {
     "mcpServers": {
       "qwyx": { "url": "https://api.qwyx.ai/mcp/" }
     }
   }
   ```

2. In Cursor Settings > MCP, find **qwyx** and sign in. A browser page from Qwyx asks you to allow the connection. Allow read, write and paper.

In the same settings, turn off the tools listed in [the tool list](tools.md) under "Turn these off".

Then paste the setup line, as in step 2 of the [README](../README.md#set-up-in-three-steps). The agent asks a few questions and saves your settings in Qwyx.

## 2. Schedule

Cursor **Automations** run cloud agents on a schedule (cron). Create one at your wake times, with no repository, and this prompt:

> Follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md.

Automations are billed as cloud agent use. The agent needs your Qwyx connection in the automation. If the automation cannot reach it, start a session yourself at each wake time by pasting the prompt above in a Cursor agent chat.
