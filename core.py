"""OnceBitten core: attacker fingerprints, risk decisions, benchmark.

Deterministic on purpose. In fraud, the model explains the decision;
policy makes it. Every decision returns the signals and the context
that produced it, so it can be replayed and audited later.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field, asdict


def h(value: str) -> str:
    """Hash an identifier before it ever leaves a merchant datapack."""
    return hashlib.sha256(value.encode()).hexdigest()[:12]


@dataclass
class Txn:
    merchant: str
    amount: int                 # rupees
    device: str
    payment_token: str
    email: str
    ip_country: str
    account_age_days: int
    attempts_last_hour: int
    sequence: list[str]         # behaviour, e.g. ["view", "coupon_probe", "pay"]
    label: str = "unknown"      # ground truth, simulation only

    def fingerprint(self) -> dict:
        return {
            "device": h(self.device),
            "payment_token": h(self.payment_token),
            "email_domain": self.email.split("@")[-1],
            "sequence": self.sequence,
            "amount_band": "micro" if self.amount < 200 else "normal",
        }


@dataclass
class Memory:
    """A confirmed attacker lesson. No raw PII, ever."""
    source_merchant: str
    fingerprint: dict
    pattern: str
    confirmed_by: str
    shared: bool = False
    times_reused: int = 0
    false_positives: int = 0
    demoted: bool = False       # analyst feedback said this lesson misfires
    confirmations: int = 1      # merchants who independently confirmed it
    age_days: int = 0           # lessons expire unless corroborated

    @property
    def expired(self) -> bool:
        # A single merchant's lesson lives 90 days. Each extra merchant
        # who confirms the same attacker extends its life: corroboration
        # is what turns one store's bad day into collective knowledge.
        return self.age_days > 90 * self.confirmations

    def to_text(self) -> str:
        f = self.fingerprint
        return (
            f"Confirmed {self.pattern} attacker. device_hash={f['device']} "
            f"payment_token_hash={f['payment_token']} "
            f"behaviour={' > '.join(f['sequence'])} amount_band={f['amount_band']}. "
            f"First confirmed at {self.source_merchant} by {self.confirmed_by}. "
            f"Recommended action: step up, then block on repeat."
        )


def similarity(txn: Txn, mem: Memory) -> tuple[float, list[str]]:
    """How much this transaction looks like a remembered attacker.

    Email and IP are deliberately worth almost nothing: attackers rotate
    both for free. Device, payment token and behaviour sequence are the
    expensive things to change, so they carry the weight.
    """
    f, score, why = txn.fingerprint(), 0.0, []
    if f["device"] == mem.fingerprint["device"]:
        score += 0.45; why.append("same device hash as a confirmed attacker")
    if f["payment_token"] == mem.fingerprint["payment_token"]:
        score += 0.35; why.append("same payment token hash as a confirmed attacker")
    shared = len(set(f["sequence"]) & set(mem.fingerprint["sequence"]))
    if shared:
        pts = 0.20 * shared / max(len(mem.fingerprint["sequence"]), 1)
        score += pts
        if pts >= 0.10:
            why.append(f"behaviour sequence overlaps {shared} steps with the remembered attack")
    return round(min(score, 1.0), 3), why


@dataclass
class Decision:
    action: str                 # allow | step_up | block
    risk: float
    reasons: list[str]
    missing_context: list[str]
    memory_hit: dict | None = None
    tokens_sent: int = 0
    tokens_baseline: int = 0

    def to_dict(self):
        return asdict(self)


def decide(txn: Txn, memories: list[Memory], history_tokens: int = 0) -> Decision:
    """Risk = local signals + remembered attackers. Returns its working."""
    risk, reasons, missing = 0.0, [], []

    if txn.attempts_last_hour >= 8:
        risk += 0.35; reasons.append(f"{txn.attempts_last_hour} payment attempts in the last hour")
    elif txn.attempts_last_hour >= 4:
        risk += 0.18; reasons.append(f"{txn.attempts_last_hour} payment attempts in the last hour")
    if txn.amount < 200 and txn.attempts_last_hour >= 4:
        risk += 0.15; reasons.append("micro-amount probing, the card-testing signature")
    if txn.account_age_days < 1:
        risk += 0.10; reasons.append("account created today")
    if txn.ip_country != "IN":
        risk += 0.08; reasons.append(f"IP country {txn.ip_country} for an India-only store")

    best, best_why, best_mem = 0.0, [], None
    for mem in memories:
        if mem.expired:
            continue
        s, why = similarity(txn, mem)
        if s > best:
            best, best_why, best_mem = s, why, mem
    if best_mem and best >= 0.40:
        # A demoted lesson still counts, but at reduced weight: analyst
        # feedback is evidence too, and the trace must say so.
        risk += 0.65 * best * (0.4 if best_mem.demoted else 1.0)
        reasons.extend(best_why)
        if best_mem.demoted:
            reasons.append("this lesson was demoted after analyst feedback "
                           f"({best_mem.false_positives} false positive(s)), "
                           "so it weighs less")
        if best_mem.confirmations > 1:
            reasons.append(f"corroborated independently by "
                           f"{best_mem.confirmations} merchants")
        reasons.append(
            f"lesson first paid for at {best_mem.source_merchant}, "
            f"reused {best_mem.times_reused} time(s) since")

    if best < 0.40:
        missing.append("no remembered attacker matches this device or payment token")
    if txn.account_age_days < 1:
        missing.append("no purchase history for this account")

    risk = round(min(risk, 1.0), 3)
    action = "block" if risk >= 0.75 else "step_up" if risk >= 0.45 else "allow"

    # Token accounting, estimated at 4 chars/token until real model usage
    # is recorded with Meko's track_token_usage. Both sides pay the same
    # fixed system+policy prompt; the baseline additionally stuffs the
    # merchant's whole history in, OnceBitten sends the retrieved slice.
    fixed_prompt = 650
    retrieved = " ".join(reasons) + (best_mem.to_text() if best_mem and best >= 0.40 else "")
    return Decision(
        action=action, risk=risk, reasons=reasons, missing_context=missing,
        memory_hit=({"source_merchant": best_mem.source_merchant,
                     "similarity": best, "shared": best_mem.shared}
                    if best_mem and best >= 0.40 else None),
        tokens_sent=fixed_prompt + len(retrieved) // 4,
        tokens_baseline=fixed_prompt + max(history_tokens, 4000),
    )


# ---------------------------------------------------------------- benchmark

MERCHANTS = ["sneaker-store", "electronics-store", "fashion-store", "grocery-store"]


def _campaign(rng: random.Random, i: int) -> list[Txn]:
    """One attacker card-tests at merchant A, then spends at B and C.

    Identity rotation is realistic, not total: email and country always
    change, and sometimes the attacker also burns a new card or a new
    device. Those partial matches are where shared memory earns its keep
    and where it honestly misses. About a third of attackers also return
    to merchant A, which is the only case private memory can catch.
    """
    device, token = f"device-{i}", f"card-{i}"
    seq = ["view", "coupon_probe", "pay_fail", "pay"]
    txns = [Txn(MERCHANTS[0], rng.choice([49, 99, 149]), device, token,
                f"buyer{i}@mail{i}.example", "IN", 0, 12, seq, "fraud")]
    targets = list(MERCHANTS[1:3])
    if rng.random() < 0.35:
        targets.append(MERCHANTS[0])
    for m in targets:
        roll = rng.random()
        d = device if roll > 0.15 else f"device-{i}-burner"
        t = token if roll > 0.40 else f"card-{i}-burner"
        txns.append(Txn(m, rng.choice([999, 2499, 4999]), d, t,
                        f"shopper{rng.randint(1000,9999)}@other.example",
                        rng.choice(["NL", "SG", "IN"]), 0,
                        rng.choice([1, 2, 2, 5]), seq, "fraud"))
    return txns


def _legit(rng: random.Random, i: int) -> Txn:
    # Some real customers are new, or retry a failed payment a few times.
    return Txn(rng.choice(MERCHANTS), rng.choice([499, 1299, 2999]),
               f"legit-device-{i}", f"legit-card-{i}", f"person{i}@gmail.example",
               "IN", rng.choice([0, 30, 200, 900]), rng.choice([1, 1, 1, 4]),
               ["view", "cart", "pay"], "legit")


def run_benchmark(campaigns: int = 40, seed: int = 7) -> dict:
    """Same attacks, three memory modes. Ground truth is known, so the
    numbers are measured, not asserted.

    none    - every merchant's agent starts from zero (today's default)
    private - each merchant remembers only its own attackers
    shared  - a confirmed lesson is promoted to collective memory
    """
    results = {}
    for mode in ("none", "private", "shared"):
        rng = random.Random(seed)
        private: dict[str, list[Memory]] = {m: [] for m in MERCHANTS}
        collective: list[Memory] = []
        caught = fraud_total = false_pos = legit_total = 0
        tokens = baseline = 0

        for i in range(campaigns):
            for j, txn in enumerate(_campaign(rng, i)):
                visible = (collective if mode == "shared"
                           else private[txn.merchant] if mode == "private" else [])
                d = decide(txn, visible, history_tokens=52000)
                fraud_total += 1
                tokens += d.tokens_sent; baseline += d.tokens_baseline
                if d.action in ("block", "step_up"):
                    caught += 1
                if j == 0:
                    # Merchant A confirms the fraud after the fact and the
                    # lesson is written. This is the one lesson somebody paid for.
                    mem = Memory(txn.merchant, txn.fingerprint(),
                                 "card-testing", "analyst", shared=(mode == "shared"))
                    private[txn.merchant].append(mem)
                    if mode == "shared":
                        collective.append(mem)
            legit = _legit(rng, i)
            visible = (collective if mode == "shared"
                       else private[legit.merchant] if mode == "private" else [])
            d = decide(legit, visible, history_tokens=52000)
            legit_total += 1
            tokens += d.tokens_sent; baseline += d.tokens_baseline
            if d.action == "block":
                false_pos += 1

        results[mode] = {
            "fraud_caught": caught, "fraud_total": fraud_total,
            "catch_rate": round(caught / fraud_total, 3),
            "false_blocks": false_pos, "legit_total": legit_total,
            "tokens_sent": tokens, "tokens_baseline": baseline,
            "token_reduction_pct": round(100 * (1 - tokens / baseline), 1),
        }
    return results
