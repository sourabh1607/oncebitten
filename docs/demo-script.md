# OnceBitten — submission video script (target 4:30, limit 5:00)

Record against **real Meko datapacks**, with the Meko portal open in a
second tab. Show the datapack names on screen. One take per beat is fine;
cut on the button clicks.

**0:00 — Hook (face or voice over the UI)**
> “This attacker is about to cost two stores money. By the end of this
> video, only one of them pays — and I'll show you the exact moment the
> second store's agent remembers a man it has never met.”

**0:20 — Attack A** *(click “Run the attack”)*
> “Merchant A, a sneaker store. Fourteen micro-amount attempts in an
> hour — card testing. The triage agent searches collective memory:
> nothing. Nobody knows this attacker yet. Local signals step him up,
> but one order slips through. ₹4,999 gone. This merchant just paid for
> a lesson.”

**1:00 — Promote** *(click “Confirm fraud & promote”)*
> “An analyst confirms the fraud. The investigator agent writes the
> lesson into the store's *private* datapack first. Then a human previews
> exactly what will be shared — hashed device, hashed payment token,
> behaviour sequence. No name, no email, no card, no address — and
> approves promotion to collective memory. The investigation report is
> stored as an artifact for whichever agent needs it next.”

**1:50 — Attack B, the money shot** *(click “Same attacker, new store”)*
> “Same attacker. New store, new email, new country, normal amount, two
> attempts — locally, he looks clean. But this agent makes one
> context_search across the collective datapack and finds the lesson
> another merchant paid for. It pulls the investigator's report whole,
> and blocks him on his first attempt. Read the reasons: same device
> hash, same payment token, same behaviour. And it says what context is
> missing, instead of guessing.”

**2:50 — Guardrail** *(click “Now a real customer”)*
> “Shared memory is not a blocklist. A real customer sails through with
> zero friction, because policy decides and the model only explains.
> Every decision — allow, step up, block — is stored as a trace, so
> anyone can answer ‘why did the agent do that?’ in two minutes.”

**3:20 — Benchmark** *(click “Show the benchmark”)*
> “We measured it instead of asserting it. Forty attacker campaigns,
> ground truth known, identity rotation included. No memory catches 29%.
> Private memory, 38% — it only helps if he comes back to the same store.
> Shared collective memory: 86%, zero real customers blocked, and about
> 99% fewer tokens than stuffing the merchant's history into the prompt.
> Reproduce it with one command; the results file is in the repo.”

**4:00 — Close** *(Meko portal tab: show the three datapacks)*
> “Three datapacks: two private, one collective. Conversations, memory,
> promotion, knowledge, artifacts and decision traces — all of Meko, not
> just a vector store with a new name. Small merchants can't afford
> enterprise fraud teams. They can afford to share a lesson. OnceBitten:
> fraud lessons, paid for once.”

## Before recording
- [ ] Real Meko key + three datapack IDs in env; UI badge must read “Meko Cloud”
- [ ] `fraud-policy.md` uploaded to the collective knowledge base
- [ ] Fresh datapacks (or reset) so the collective memory starts empty
- [ ] Benchmark numbers in the script match `python3 benchmark.py` output that day
- [ ] Repo public, README setup verified from a clean clone
