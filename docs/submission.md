# OnceBitten — HackerEarth submission pack (paste-ready)

> **Deadline: submit by 16 Jan 2027 IST** — a full day before the
> 17 Jan 2027, 11:59 PM PT cutoff (18 Jan, 1:29 PM IST), because the
> HackerEarth dashboard also shows “Jan 17, 11:00 PM” with no timezone.
> Do not gamble on which one the form enforces.

Copy each field below exactly as written. Only two placeholders
remain: `<video-url>` (after upload) and the optional `<demo-link>`.

---

## Title

OnceBitten — fraud lessons, paid for once

## Theme

Theme 03, “Remember the Attacker”

Dropdown wording note: the challenge page names this **Theme 03,
“Remember the Attacker”**. If the submission dropdown instead lists
category labels, select **Agentic fraud detection** — same theme.
Do not pick a different theme to match a label; verify the selected
option reads as the fraud/attacker theme before submitting.

## Description

A card-testing attacker hits a small sneaker store, rotates his email
and country, and walks into an electronics store that has never seen
him. Today, that second store starts from zero and pays for the same
lesson. OnceBitten makes sure only the first merchant ever has to.

Three agents — triage, investigator and policy — share one collective
memory through Meko. Each merchant keeps a private datapack. When an
analyst confirms a fraud, the investigator writes the lesson privately,
a human previews exactly what will be shared, and only a hashed
attacker fingerprint (device hash, payment-token hash, behaviour
sequence) is promoted to the collective datapack. No name, email, card
number, address or order contents ever cross between merchants. At the
next store, one `context_search` recalls the remembered attacker and
the shared fraud policy together, and the checkout is blocked on its
first attempt — with the reasons, the missing context, and a decision
trace a stranger can replay to answer “why did the agent do that?” in
under two minutes. Policy decides; the model only explains. And when
shared memory misfires — a real customer on a shared family tablet —
analyst feedback demotes the lesson, writes a correction memory every
merchant inherits, and the replayed checkout passes. The memory
belongs to no single agent or tool: the repo ships Cursor and VS Code
MCP configs, so any MCP client can query the same collective datapack.

We measured instead of asserting. Across 40 simulated attacker
campaigns with known ground truth and realistic identity rotation,
shared collective memory caught 119/138 fraud attempts (86%), versus
52/138 (38%) for private memory only and 40/138 (29%) for no memory,
with zero real customers blocked and roughly 99% fewer tokens than
stuffing the merchant's history into the prompt. Honest limits: the
data is synthetic and token counts are estimated, both labelled as
such in the repo; `python3 benchmark.py` reproduces every number.

This is verified live on Meko Cloud, not a stand-in: three real
datapacks, the fraud policy indexed in collective memory, and every
core MCP call — memory add and promote, context search, artifacts,
decision traces, token-usage tracking, self-learning status and the
analyst correction write — exercised against the live server. The
public repo is clean-clone tested (7 tests pass; the benchmark
reproduces from a fresh clone). Small merchants
can't afford enterprise fraud teams. They can afford to share a lesson.

## Instructions to Run

No installs. Python 3.10+ standard library only.

```bash
git clone https://github.com/sourabh1607/oncebitten
cd oncebitten
python3 app.py            # open http://127.0.0.1:8765
python3 benchmark.py      # reproduce the benchmark numbers
```

Without a Meko key the app runs on a clearly-labelled local stand-in
with the same tool surface, so judges can clone and run it in 30
seconds; the demo UI always shows which context layer is live.

To run against real Meko Cloud: create three datapacks
(`sneaker-store`, `electronics-store`, `collective-memory`), upload
`knowledge/fraud-policy.md` to the collective datapack's knowledge
base, generate an API key under Settings → API Keys, then:

```bash
MEKO_API_KEY=mko_tkn_... \
MEKO_DP_SNEAKER=<id> MEKO_DP_ELECTRONICS=<id> MEKO_DP_COLLECTIVE=<id> \
python3 app.py
```

The key is read from the environment only and is never committed.
Agents connect to `https://mcp.mekodata.ai/mcp` over MCP, quota-aware
by design: one `context_search` per decision, never a fan-out.

## Demo Link

<demo-link> — optional; leave blank unless a deployed demo exists.
The video and repo carry the submission.

## Repository URL

https://github.com/sourabh1607/oncebitten

Public since 29 Dec 2026, clean-clone tested: 7 tests pass and
`python3 benchmark.py` reproduces 29% / 38% / 86% from a fresh clone.

## Video URL

<video-url> — the one required field still open. Final cut (v2,
live app clicks + Meko portal, under 5:00) to be uploaded to
YouTube/Vimeo/Drive per docs/demo-script.md; the 2:53 narrated draft
is at docs/video/oncebitten-demo-draft.mp4. Paste the public link
here and verify it plays signed-out before submitting.

---

## Submission checklist — where every required field lives

| HackerEarth field | Requirement | Where it lives / status |
|---|---|---|
| Title | Required | Above, paste-ready |
| Description | Required | Above, paste-ready |
| Theme | Required, dropdown | Theme 03, “Remember the Attacker” (Agentic fraud detection) |
| Video URL | Required, max 5 min | `<video-url>` — final v2 cut under 5:00, upload then paste; 2:53 draft at `docs/video/oncebitten-demo-draft.mp4` |
| Presentation | Required, PDF/PPT/PPTX/ODP, max 10 MB | `docs/deck/oncebitten-deck.pdf` (8 slides, 1.3 MB) |
| Repository URL | Required | `https://github.com/sourabh1607/oncebitten` — public GitHub repo, clean-clone tested |
| Source Code | Required, ZIP, max 10 MB | `~/workspace/your_files/oncebitten-source.zip` (1.8 MB at last pack; re-pack from the final tree before submitting) |
| Demo Link | Optional | `<demo-link>` or leave blank |
| Instructions to Run | Optional | Above, paste-ready |
| Additional File | Optional, max 10 MB | Only if needed; benchmark results already ship in the repo |
| G2 Review Link | Optional | Leave blank |

## Final pre-submit checklist (submit by 16 Jan 2027 IST)

Exact files to upload / paste, with sizes verified 30 Dec 2026 —
re-verify each size on the day, files may have been rebuilt:

- [ ] **Title** pasted exactly: `OnceBitten — fraud lessons, paid for once`
- [ ] **Theme** selected: Theme 03 “Remember the Attacker” (or
      “Agentic fraud detection” if the dropdown uses category labels)
- [ ] **Description** pasted from above; numbers still read
      86% / 38% / 29%, 0 false blocks, synthetic caveat intact
- [ ] **Video URL** `<video-url>` replaced with the uploaded final
      cut; duration under 5:00 (draft was 2:53); link plays in a
      signed-out/private window; recorded against real Meko
      datapacks, UI badge reads “Meko Cloud”
- [ ] **Presentation** upload: `docs/deck/oncebitten-deck.pdf`
      (8 slides, 1.3 MB, limit 10 MB) — opens, no placeholder text
- [ ] **Repository URL** pasted:
      `https://github.com/sourabh1607/oncebitten` — public since
      29 Dec 2026; fresh clone runs, 7 tests pass
- [ ] **Source Code** upload: `oncebitten-source.zip`
      (1.8 MB at last pack, limit 10 MB) — re-packed from the final
      tree; unzip listing checked: no `.env`, no API key, no
      `__pycache__`, no `.git`
- [ ] **Instructions to Run** pasted from above
- [ ] **Demo Link** `<demo-link>` filled or deliberately left blank
- [ ] Benchmark numbers in description, deck and video match a fresh
      `python3 benchmark.py` run that day (119/138, 52/138, 40/138)
- [ ] **Sourabh has seen the filled form and explicitly said
      submit** — nothing is submitted without his go-ahead
