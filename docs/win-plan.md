# OnceBitten — win plan to 17 Jan 2027, 11:59 PM PT
(18 Jan, 1:29 PM IST)

Judging: Use of Meko 30 · Impact 25 · Technical execution 20 ·
Innovation 15 · Presentation 10. Plus Best Use of Shared Memory ($1,000)
and People's Choice ($1,000). Every item below exists to move one of
those numbers. Nothing else gets built.

## Done (27 Dec)
- [x] Working demo: attack A → human-approved promotion → attack B blocked → real customer allowed → benchmark
- [x] Measured benchmark: 29% / 38% / 86% catch rate, 0 false blocks
- [x] Meko MCP client (stdlib) + labelled local stand-in; quota-aware (one context_search per decision)
- [x] README, fraud policy knowledge doc, demo script, tests

## Done since
- [x] Real Meko proof (27 Dec): registration verified solo, free
      account, 3 datapacks, policy indexed, API key via secure form,
      every core MCP call verified live
- [x] Analyst feedback loop (27 Dec): demotion changes the replayed
      decision, correction memory written live, test added
- [x] track_token_usage + selflearning_status verified live (27 Dec)
- [x] Cross-client configs shipped: .cursor/mcp.json, .vscode/mcp.json
- [x] Deck PDF: docs/deck/oncebitten-deck.pdf, 8 slides, 1.3 MB
- [x] Submission pack paste-ready: docs/submission.md
- [x] People's Choice drafts: docs/peoples-choice-post.md (DRAFT)
- [x] Public repo live 29 Dec 2026:
      https://github.com/sourabh1607/oncebitten — clean-clone tested,
      7 tests pass, benchmark reproduces 29% / 38% / 86%
- [x] Video draft v1: 2:53 narrated, docs/video/oncebitten-demo-draft.mp4
      (v2 with live app clicks being built)

## Truly remaining
1. **AMP Postgres in the datapack** — checked 30 Dec 2026: not exposed in the free-tier portal (no AMP/Database section) or via MCP, so not a blocker. Schema + structured ledger shipped; enable if Meko exposes it before submission. (Original note: portal step, password shown
   once, so it happens with Sourabh present to save it. Schema is
   ready at db/schema.sql; no AMP tools on the account via MCP.
2. **Final video** — finish v2 (live app clicks + Meko portal, under
   5:00), upload, fill `<video-url>` in docs/submission.md, verify
   the link plays signed-out.
3. **Re-pack source ZIP** from the final tree and re-verify sizes
   against docs/submission.md checklist.
4. **People's Choice post** — Sourabh approves exact text first;
   post only after the submission is live.
5. **Submit by 16 Jan 2027 IST** (deadline 17 Jan 2027 11:59 PM PT;
   dashboard shows Jan 17 11:00 PM with no timezone, hence the early
   target) — only after Sourabh sees the filled form and explicitly
   says submit. Form requires: title, description, theme, video URL,
   presentation PDF, repository URL, source ZIP.

## Deliberately not building
- A real payments integration, a merchant onboarding flow, or a mobile
  app. None of them move the judging criteria.
- More agent frameworks. Three agents with clear jobs beat ten with demos.
