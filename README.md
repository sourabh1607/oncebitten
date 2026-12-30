# OnceBitten — fraud lessons, paid for once

**ContextCon · Theme 03, “Remember the Attacker”**

A card-testing attacker hits a small sneaker store, rotates his email and
country, and walks into an electronics store that has never seen him.
Today, that second store starts from zero and pays for the same lesson.
OnceBitten makes sure only the first merchant ever has to.

Three agents — **triage**, **investigator**, **policy** — share one
collective memory through [Meko](https://docs.mekodata.ai). Each merchant
keeps a private datapack. When an analyst confirms a fraud, the
investigator writes the lesson privately, a human previews exactly what
will be shared, and only a **hashed attacker fingerprint** (device hash,
payment-token hash, behaviour sequence) is promoted to the collective
datapack. No name, email, card number, address or order contents ever
cross between merchants.

Policy decides; the model only explains. Every decision returns its
reasons, the context that was missing, and a trace a stranger can replay
to answer “why did the agent do that?” in under two minutes.

## Run it (30 seconds, no installs)

```bash
python3 app.py          # then open http://127.0.0.1:8765
python3 benchmark.py    # reproduce the numbers below
```

Python 3.10+ standard library only. Without a Meko key the app uses a
clearly-labelled local stand-in with the same tool surface, so anyone can
clone and run it. The demo UI always shows which context layer is live.

## Verified live on Meko Cloud (27 Dec 2026)

The three datapacks exist in a real Meko account (IDs in
`datapacks.json`), the policy doc is indexed in collective-memory, and
every core call was exercised against the live MCP server:
`conversation_create`, `datapack_list`, `memory_add`, `memory_promote`,
`track_token_usage`, `selflearning_status`,
`context_search` (memory + knowledge hit in one call), `artifact_put` /
`artifact_get`, and a decision trace via `conversation_add_message`.
Two real-API rules the client now handles: nearly every tool requires a
`conversation_id`, and a conversation belongs to the agent that created
it, so each agent gets its own conversation per datapack.

## Run it against real Meko

1. Sign up free at Meko Cloud and create three datapacks:
   `sneaker-store`, `electronics-store`, `collective-memory`.
2. Upload `knowledge/fraud-policy.md` to the collective datapack's
   knowledge base.
3. Settings → API Keys → generate a key.
4. Run with the key and datapack IDs (never commit them):

```bash
MEKO_API_KEY=mko_tkn_... \
MEKO_DP_SNEAKER=<id> MEKO_DP_ELECTRONICS=<id> MEKO_DP_COLLECTIVE=<id> \
python3 app.py
```

Agents connect to `https://mcp.mekodata.ai/mcp` over MCP. Quota-aware by
design: one `context_search` per decision, never a fan-out, because the
Meko Free tier allows 1,000 context searches for the life of the account.

## How Meko is used (all of it, not just memory)

| Meko capability | Where OnceBitten uses it |
|---|---|
| Datapacks | One private datapack per merchant + one collective datapack: governance is the architecture, not a feature bolted on |
| `context_search` | Triage searches memory + knowledge + conversations in one call per checkout; relevance and missing context land in the trace |
| Memory, private → shared | Investigator stores the lesson privately; human-approved `memory_promote` moves only the hashed fingerprint to collective memory |
| Knowledge base | `fraud-policy.md` is shared knowledge: change the policy once, every merchant's agent follows it next checkout |
| Conversations + decision traces | Every decision is stored with reasoning and plan, so it can be replayed and audited |
| Artifacts | The investigator's report and the benchmark results are stored whole and retrieved by a different agent later |
| Structured ledger | Every checkout is also written as a structured row (merchant, hashed device, amount, action, risk) in the shape of `db/schema.sql`, ready for an AMP Postgres database inside the datapack; velocity queries run there, memory and policy stay in Meko |
| Learning | Each reuse is counted; analyst feedback demotes a misfiring lesson, writes a correction memory to collective memory, and the replayed decision changes (demo step 6, verified live). Lessons expire after 90 days unless another merchant corroborates the same attacker, which extends their life |
| Postgres in the context | Schema and structured ledger are ready (`db/schema.sql`); AMP database creation is not exposed in this free-tier Meko account (checked in the portal 30 Dec 2026: no AMP/Database section in datapack or settings), so the ledger runs in-app in the same shape until AMP is enabled |

## Measured, not asserted

`python3 benchmark.py` — 40 simulated attacker campaigns, ground truth
known. Each attacker card-tests at merchant A, then spends at B and C,
always rotating email and country, sometimes burning a new card or
device; about a third also return to A.

| Memory mode | Fraud caught | Real customers blocked | Tokens vs stuffing history |
|---|---|---|---|
| No memory (today) | 40/138 · 29% | 0 | −98.7% |
| Private memory only | 52/138 · 38% | 0 | −98.7% |
| **Shared collective memory** | **119/138 · 86%** | **0** | **−98.6%** |

Honest limits: data is synthetic; token counts are estimated at
4 chars/token plus a fixed 650-token system/policy prompt on both sides,
until a real model call replaces the explainer. Every demo decision now records its token count with `track_token_usage` in Meko, so usage is tracked per decision, not estimated after the fact. Shared
memory still misses attackers who rotate device *and* card — the trace
says so instead of guessing, and the checkout steps up rather than
hard-blocking on weak signals.

## Layout

- `core.py` — fingerprints, similarity, risk decisions, benchmark. Deterministic on purpose.
- `meko.py` — MCP client for Meko Cloud + labelled local stand-in.
- `app.py` — demo server and the three agents. Stdlib only.
- `static/index.html` — the demo UI.
- `knowledge/fraud-policy.md` — the shared policy document.
- `tests/` — the claims above, as tests.
- `docs/demo-script.md` — the under-5-minute submission video, line by line.
- `docs/win-plan.md` — what gets built next, in order, before 17 Jan 2027.
