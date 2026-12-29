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

## Next, in order
1. **Real Meko proof.** DONE 27 Dec: HackerEarth registration verified
   (solo, "Sourabh's Team"), Meko free account created, 3 datapacks live
   (IDs in datapacks.json), fraud-policy.md indexed in collective-memory.
   API key connected via secure form and every core MCP call verified
   live the same night, including a collective-memory recall and an
   artifact round-trip. Client fixed for conversation_id requirements.
   Submission form also requires a presentation (PDF/PPT, max 10 MB) and
   a source-code ZIP (max 10 MB), plus title, description, theme, video
   URL and repository URL. Dashboard shows deadline Jan 17, 11:00 PM
   (no timezone) vs landing page 11:59 PM PT — submit by 16 Jan IST.
2. **Cross-client moment.** Query the same collective datapack from a
   second MCP client (Cursor/Claude) on camera: “what do we know about
   this device hash?” — proves the memory belongs to no single agent.
   Judges built Meko for exactly this.
3. **AMP Postgres in the datapack.** Schema shipped (db/schema.sql). No AMP tools exposed on this account, so creation is a portal step and its password is shown once: needs Sourabh present to save it. Merchant transactions table inside
   the datapack; policy agent blends structured velocity queries with
   memory search. Directly named in the 30% criterion.
4. **Analyst feedback loop.** DONE 27 Dec: demo step 6, demotion changes replayed decision step_up to allow, correction memory written live to collective-memory, test added. “This block was wrong” demotes the lesson
   and writes a correction memory; replay the checkout and show the
   decision change. That is the learning story, demonstrated not claimed.
5. **Self-learning replay.** selflearning_status verified live 27 Dec; verify-replay still to film. Run a weak search, add the missing context,
   `selflearning_verify` shows before/after match quality.
6. **Real token numbers.** track_token_usage verified live 27 Dec; wire per-decision recording into the app next. One LLM explanation call per decision with
   `track_token_usage`, replacing the 4-chars/token estimate.
7. **Public demo + repo polish.** Deck PDF (8 slides, 1.3 MB), submission pack, licence, MCP configs and a 2:53 narrated video draft done 27 Dec. Still needs: Sourabh approval to push public repo, final video with live app clicks (draft is slides + AI narration), deploy. Deploy the UI (free tier), clean-clone
   test, screenshots/GIF in README, Apache-2.0 licence.
8. **Video + submission.** Record per `demo-script.md`, submit by
   16 Jan IST to leave a full day of slack. Then a build-in-public post
   for People's Choice (exact text approved by Sourabh first).

## Deliberately not building
- A real payments integration, a merchant onboarding flow, or a mobile
  app. None of them move the judging criteria.
- More agent frameworks. Three agents with clear jobs beat ten with demos.
