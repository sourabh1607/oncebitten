# People's Choice posts — DRAFT

> **DRAFT — needs Sourabh's approval before posting. Do not post,
> schedule or share either version until he approves the exact text.**
>
> Repo link is filled in. Still to fill after upload/submission:
> `https://youtu.be/BWiqJSdBO_U` and `<voting-link>`. Numbers are from the synthetic
> benchmark in the repo and are labelled as such in both drafts.
> Post only after the submission is live.

---

## Short version (X / LinkedIn)

An attacker cheats one small store, changes his email and country, and
walks into the next store as a stranger.

I built OnceBitten for ContextCon so only the first store has to pay
for that lesson. Merchants share a hashed attacker fingerprint through
Meko collective memory — no customer data ever crosses — and the next
store's agent blocks him on attempt one.

Synthetic benchmark: 86% fraud caught with shared memory vs 29% with
none, zero real customers blocked.

Demo: https://youtu.be/BWiqJSdBO_U · Code: https://github.com/sourabh1607/oncebitten · Vote: <voting-link>

---

## Medium version (LinkedIn)

Final-year CSE at MNNIT, and this is the project I've been building
for ContextCon, Yugabyte's Meko hackathon: **OnceBitten — fraud
lessons, paid for once.**

A card-testing attacker hits a small sneaker store, rotates his
email and country, and walks into an electronics store that has
never seen him. Today that second store starts from zero and pays
for the same lesson. Small merchants can't afford enterprise fraud
teams — but they can afford to share a lesson.

So three agents (triage, investigator, policy) share one collective
memory through Meko. Each merchant keeps a private datapack. When an
analyst confirms a fraud, a human previews exactly what will be
shared, and only a hashed attacker fingerprint — device hash,
payment-token hash, behaviour sequence — is promoted to collective
memory. No name, email, card or address ever crosses between
merchants. At the next store, one search recalls the attacker and
the fraud policy together, and he's blocked on his first attempt,
with a decision trace that explains why. When it misfires on a real
customer, analyst feedback demotes the lesson for every merchant.

I measured it instead of asserting it: across 40 simulated attacker
campaigns (synthetic data, ground truth known, identity rotation
included), shared memory caught 86% of fraud vs 38% for private
memory and 29% for none, with zero real customers blocked. It's
verified live on Meko Cloud, and `python3 benchmark.py` in the repo
reproduces every number.

Demo (under 5 min): https://youtu.be/BWiqJSdBO_U
Code: https://github.com/sourabh1607/oncebitten
If it earns it, a People's Choice vote would mean a lot: <voting-link>

Happy to answer anything about how the shared memory or the
governance works.
