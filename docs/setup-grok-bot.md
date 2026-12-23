<!-- Checked 2026-12-09 against https://docs.grok.com/grok-bot/skills-routines-and-automations. Not tested yet: Grok Bot reads skills from a public GitHub URL, so it is tested after the repo is public. -->
# Set up in Grok Bot

Grok Bot is not tested with the Qwyx Trading Agent yet. These steps follow Grok Bot's own docs.

## 1. Connect to Qwyx

Ask Grok Bot to add a remote MCP connection with the URL `https://api.qwyx.ai/mcp/`. When Qwyx asks you to sign in, allow read, write and paper.

If Grok Bot asks for a token instead, create one in Qwyx: open **Agent**, choose **Grok Bot** on the Connection tab, and click **Create paper token**. The token gets the read, write and paper scopes. Give it to Grok Bot as a secret, never in a chat message that it stores as text.

Turn off the tools listed in [the tool list](tools.md) under "Turn these off", if Grok Bot lets you.

Then paste the setup line, as in step 2 of the [README](../README.md#set-up-in-three-steps). The agent asks a few questions and saves your settings in Qwyx.

## 2. Schedule

Ask Grok Bot in plain words, for example: "Every day at 8:00 AM, 12:00 PM and 2:00 PM Eastern, follow the trading-agent skill at https://github.com/Qwyx-AI/qwyx-trading-agent/blob/v0.10.0/skills/trading-agent/SKILL.md." Grok Bot uses the time zone in its settings.
