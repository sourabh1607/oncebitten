# Cross-client proof: the memory belongs to no single agent

Meko's promise is one context layer for every agent and tool. OnceBitten
proves it three ways:

1. **Different agents, same datapack (verified live, 27 Dec 2026).**
   The `investigator` agent wrote the attacker lesson and benchmark
   artifact into `collective-memory`. The `policy` agent, in its own
   conversation, recalled both with one `context_search` and an
   `artifact_get`. Neither agent shared a session or a prompt.

2. **Different MCP clients, same datapack.** The repo ships ready-made
   configs: `.cursor/mcp.json` (Cursor) and `.vscode/mcp.json` (VS Code),
   both pointing at `https://mcp.mekodata.ai/mcp` with the key supplied
   by the user, never committed. Claude Code / Codex use the same URL:
   `claude mcp add --transport http meko https://mcp.mekodata.ai/mcp`.
   Ask any of them: "Search the collective-memory datapack for confirmed
   card-testing attackers" and they read the lesson OnceBitten wrote.

3. **Different merchants, governed sharing.** Merchant datapacks stay
   private. Only the hashed, human-approved lesson reaches
   `collective-memory`, which is the datapack every merchant's agent
   searches. Governance is the architecture, not a settings page.
