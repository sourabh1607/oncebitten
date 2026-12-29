# OnceBitten — HackerEarth submission pack (paste-ready)

> **Deadline: submit by 16 Jan 2027 IST** — a full day before the
> 17 Jan 2027, 11:59 PM PT cutoff (18 Jan, 1:29 PM IST), because the
> HackerEarth dashboard also shows “Jan 17, 11:00 PM” with no timezone.
> Do not gamble on which one the form enforces.

Copy each field below exactly as written. Placeholders in
`<angle brackets>` are the only parts still to fill in.

---

## Title

OnceBitten — fraud lessons, paid for once

## Theme

Theme 03, “Remember the Attacker”

*(If the dropdown labels it by category, this is the Agentic fraud
detection theme.)*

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
under two minutes. Policy decides; the model only explains.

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
decision traces — exercised against the live server. Small merchants
can't afford enterprise fraud teams. They can afford to share a lesson.

## Instructions to Run

No installs. Python 3.10+ standard library only.

```bash
git clone <repository-url>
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

<demo-link-placeholder — deployed demo URL, or leave blank if the
video + repo carry it>

## Repository URL

<repository-url-placeholder — public GitHub repo>

## Video URL

<video-url-placeholder — YouTube/Vimeo/Drive, under 5 minutes,
recorded per docs/demo-script.md>

---

## Submission checklist — where every required field lives

| HackerEarth field | Requirement | Where it lives / status |
|---|---|---|
| Title | Required | Above, paste-ready |
| Description | Required | Above, paste-ready |
| Theme | Required, dropdown | Theme 03, “Remember the Attacker” (Agentic fraud detection) |
| Video URL | Required, max 5 min | `<video-url-placeholder>` — record per `docs/demo-script.md` (target 4:30), upload, paste link here |
| Presentation | Required, PDF/PPT/PPTX/ODP, max 10 MB | `docs/deck/oncebitten-deck.pdf` (to be built; keep under 10 MB) |
| Repository URL | Required | `<repository-url-placeholder>` — public GitHub repo, clean-clone tested |
| Source Code | Required, ZIP, max 10 MB | `oncebitten-source.zip` at repo root (to be packed from the final tree; no keys, no `__pycache__`) |
| Demo Link | Optional | `<demo-link-placeholder>` |
| Instructions to Run | Optional | Above, paste-ready |
| Additional File | Optional, max 10 MB | Only if needed; benchmark results already ship in the repo |
| G2 Review Link | Optional | Leave blank |

Final checks before pressing submit (by 16 Jan 2027 IST):

- [ ] Video under 5:00, recorded against real Meko datapacks, UI badge reads “Meko Cloud”
- [ ] Benchmark numbers in description, deck and video match `python3 benchmark.py` output that day
- [ ] Repo public; README setup verified from a clean clone
- [ ] Presentation PDF opens and is under 10 MB
- [ ] Source ZIP under 10 MB, contains no API key or `.env`
- [ ] Every `<placeholder>` above replaced with a real link
