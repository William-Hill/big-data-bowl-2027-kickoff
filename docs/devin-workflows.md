# Current Devin workflows

Checked: 2026-11-30. Confirm the official documentation before the event. These interfaces change quickly.

## Terms

### Devin Cloud session

A Devin Cloud session runs on a cloud VM. It has a shell, a browser, and repository clones. Start one with `devin --cloud`. Resume one with `devin --cloud -r <session>`. Use `/handoff` to move work between local and cloud sessions.

### Devin Bot

A Devin Bot owns an outcome. It plans work, starts child sessions, monitors those sessions, and reports decisions. A Bot has its own memory, connections, secrets, and access controls. Give a Bot an outcome to own. Do not give it one small task.

### Memory

Devin Memory saves preferences, corrections, and project lessons in Markdown notes. Memory is personal to each user in each organization. A Bot has separate shared memory. Review memory before you share a Bot.

### Local Hands

Local Hands lets a cloud session act on the attendee computer through approved local access. Use it when cloud work needs a local file, application, or network resource. Review each approval.

### MCP

MCP connects Devin to external tools. Project MCP config belongs in `.devin/mcp_config.json`. Local secrets belong in `.env`, local MCP config, or Devin secrets. Do not commit secrets.

### Dots

Dots are not a Devin feature. Dots are always-on ChatGPT agents from OpenAI. Teach the difference. Do not describe Dots as Devin Bots.

## Teaching exercises

1. Start a cloud session for one scoped lab.
2. Resume the session from the CLI or web app.
3. Ask Devin what evidence it needs before it edits code.
4. Inspect the diff and the verification output.
5. Correct Devin once. Ask what memory or repository rule should preserve that correction.
6. Optional: design a Bot outcome after the workshop. Do not create a Bot unless the attendee has access.

## Sources

- Devin Cloud CLI: https://docs.devin.ai/cli/cloud
- Cloud handoff: https://docs.devin.ai/cli/handoff
- SSH into cloud sessions: https://docs.devin.ai/cli/ssh
- Devin Bots: https://docs.devin.ai/work-with-devin/bots
- Bot access and security: https://docs.devin.ai/work-with-devin/bots/access-and-security
- Memory and Dreaming: https://docs.devin.ai/product-guides/memory
- Local Hands: https://docs.devin.ai/work-with-devin/local-hands
- MCP configuration: https://docs.devin.ai/cli/extensibility/mcp/configuration
