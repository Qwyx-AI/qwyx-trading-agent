<!-- Checked 2026-12-09 against https://geminicli.com/docs/tools/mcp-server and https://geminicli.com/docs/cli/headless/ -->
# Set up in Gemini CLI

## 1. Connect to Qwyx

Gemini CLI signs in to Qwyx with OAuth, so you need no token.

1. Add Qwyx to `~/.gemini/settings.json`:

   ```json
   {
     "mcpServers": {
       "qwyx": { "httpUrl": "https://api.qwyx.ai/mcp/" }
     }
   }
   ```

2. Start Gemini CLI and run `/mcp auth qwyx`. A browser page from Qwyx asks you to allow the connection. Allow read, write and paper.

Gemini CLI can leave tools out with an `excludeTools` list on the server. Add the tools listed in [the tool list](tools.md) under "Turn these off".

Then paste the setup line, as in step 2 of the [README](../README.md#set-up-in-three-steps). The agent asks a few questions and saves your settings in Qwyx.

## 2. Schedule

Gemini CLI has no scheduler of its own. Run it without its chat window with `gemini -p` from your computer's scheduler. For example, with cron on a Mac or Linux computer that is on at those times (times are your computer's time zone):

```
0 8,12,14 * * 1-5 gemini -p "Follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md."
```

Without a scheduler, the agent runs only when you start it with that prompt.
