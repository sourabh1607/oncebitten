import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core import Memory, Txn, decide, run_benchmark, similarity

SEQ = ["view", "coupon_probe", "pay_fail", "pay"]


def attacker(merchant="electronics-store", email="new@other.example", country="NL"):
    return Txn(merchant, 4999, "device-attacker-1", "card-attacker-1",
               email, country, 0, 2, SEQ)


def lesson():
    first = Txn("sneaker-store", 99, "device-attacker-1", "card-attacker-1",
                "buyer@tempmail.example", "IN", 0, 14, SEQ)
    return Memory("sneaker-store", first.fingerprint(), "card-testing",
                  "analyst", shared=True)


def test_shared_lesson_blocks_rotated_identity():
    d = decide(attacker(), [lesson()])
    assert d.action == "block"
    assert d.memory_hit["source_merchant"] == "sneaker-store"


def test_without_memory_the_second_merchant_is_blind():
    d = decide(attacker(), [])
    assert d.action == "allow"          # low local signals: that is the problem
    assert d.missing_context


def test_real_customer_is_not_collateral_damage():
    legit = Txn("electronics-store", 1299, "device-real", "card-real",
                "ananya@gmail.example", "IN", 420, 1, ["view", "cart", "pay"])
    assert decide(legit, [lesson()]).action == "allow"


def test_shared_lesson_carries_no_pii():
    text = lesson().to_text()
    assert "tempmail" not in text and "buyer@" not in text
    assert "device_hash=" in text


def test_email_rotation_does_not_reduce_similarity():
    a, _ = similarity(attacker(email="x@a.example"), lesson())
    b, _ = similarity(attacker(email="y@b.example", country="SG"), lesson())
    assert a == b >= 0.9


def test_benchmark_shared_beats_private_beats_none():
    r = run_benchmark()
    assert r["shared"]["catch_rate"] > r["private"]["catch_rate"] > r["none"]["catch_rate"]
    assert r["shared"]["false_blocks"] == 0
    assert r["shared"]["token_reduction_pct"] > 90


def test_analyst_feedback_demotes_lesson_and_changes_decision():
    mem = lesson()
    customer = Txn("electronics-store", 2499, "device-attacker-1",
                   "card-family-member", "meera@gmail.example", "IN", 0, 5,
                   ["view", "cart", "pay"])
    before = decide(customer, [mem])
    assert before.action == "step_up"
    mem.false_positives += 1
    mem.demoted = True
    after = decide(customer, [mem])
    assert after.action == "allow"
    assert after.risk < before.risk
    assert any("demoted" in r for r in after.reasons)


def test_lesson_expires_unless_corroborated():
    mem = lesson()
    mem.age_days = 120
    assert mem.expired
    d = decide(attacker(), [mem])
    assert d.action != "block"          # expired lesson cannot block
    mem.confirmations = 2               # second merchant confirmed him
    assert not mem.expired
    assert decide(attacker(), [mem]).action == "block"
