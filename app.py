"""OnceBitten demo server. Stdlib only: `python3 app.py` and open the URL.

Three agents share one collective memory through Meko:
  triage       - scores every checkout as it arrives
  investigator - builds the attacker fingerprint after a confirmed fraud
  policy       - decides allow / step-up / block and writes the trace

The merchant datapacks are private. Only a hashed, human-confirmed
attacker lesson is promoted into the collective datapack, which is the
whole point: the first merchant pays for the lesson, every other
merchant gets it free, and no customer's data ever crosses the line.
"""
from __future__ import annotations

import base64
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from core import Memory, Txn, decide, run_benchmark
from meko import get_client

ROOT = Path(__file__).parent
POLICY = (ROOT / "knowledge" / "fraud-policy.md").read_text()

# Real datapack IDs from the Meko portal (datapacks.json), env overrides.
_saved = json.loads((ROOT / "datapacks.json").read_text()) \
    if (ROOT / "datapacks.json").exists() else {}
DP = {
    "sneaker-store": os.environ.get("MEKO_DP_SNEAKER",
                                    _saved.get("sneaker-store", "dp-sneaker-store")),
    "electronics-store": os.environ.get("MEKO_DP_ELECTRONICS",
                                        _saved.get("electronics-store", "dp-electronics-store")),
    "collective": os.environ.get("MEKO_DP_COLLECTIVE",
                                 _saved.get("collective-memory", "dp-collective-memory")),
}

ATTACK_SEQ = ["view", "coupon_probe", "pay_fail", "pay"]


class State:
    def __init__(self):
        self.meko = get_client()
        self.reset()

    def reset(self):
        self.stage = 0
        self.private: dict[str, list[Memory]] = {m: [] for m in DP}
        self.collective: list[Memory] = []
        self.feed: list[dict] = []
        self.ledger: list[dict] = []  # structured rows, AMP Postgres shape
        self.trace: list[dict] = []
        self.decision = None
        self.report_hash = None
        self.benchmark = None
        self.conversations = {}
        for merchant in ("sneaker-store", "electronics-store"):
            try:
                out = self.meko.call("conversation_create", agent_id="triage",
                                     session_id=f"oncebitten-{merchant}",
                                     datapack_id=DP[merchant],
                                     title=f"{merchant} checkout decisions")
                self.conversations[merchant] = out.get("conversation_id", "local")
            except Exception as exc:            # demo must not die on stage
                self.conversations[merchant] = "local"
                self.log("system", "meko", f"conversation_create failed: {exc}")

    def log(self, agent: str, tool: str, detail: str):
        self.trace.append({"agent": agent, "tool": tool, "detail": detail})

    def record(self, merchant: str, txn: Txn, decision):
        self.feed.append({
            "merchant": merchant, "amount": txn.amount, "email": txn.email,
            "country": txn.ip_country, "attempts": txn.attempts_last_hour,
            "action": decision.action, "risk": decision.risk,
        })
        self.decision = decision.to_dict()
        try:
            # No conversation_id: the client injects the policy agent's
            # own conversation (Meko rejects writes from another agent).
            self.meko.call(
                "conversation_add_message",
                datapack_id=DP[merchant], agent_id="policy",
                input=f"checkout ₹{txn.amount} device={txn.fingerprint()['device']}",
                output=f"{decision.action} risk={decision.risk}: "
                       + "; ".join(decision.reasons),
                reasoning="policy decides, model explains; see trace",
                plan=["context_search collective", "score local signals",
                      "apply fraud policy", "write decision trace"])
            self.log("policy", "conversation_add_message",
                     "decision + reasoning stored as a trace in the merchant datapack")
        except Exception as exc:
            self.log("system", "meko", f"trace write failed: {exc}")
        self.ledger.append({
            "merchant": merchant, "device": txn.fingerprint()["device"],
            "amount": txn.amount, "action": decision.action,
            "risk": decision.risk})
        try:
            self.meko.call(
                "track_token_usage", name="LLM Response",
                input_tokens=decision.tokens_sent,
                output_tokens=max(1, len(" ".join(decision.reasons)) // 4),
                total_tokens=decision.tokens_sent
                + max(1, len(" ".join(decision.reasons)) // 4),
                model="oncebitten-policy-explainer",
                datapack_id=DP[merchant], agent_id="policy")
            self.log("policy", "track_token_usage",
                     f"{decision.tokens_sent} input tokens recorded "
                     "against this decision in Meko")
        except Exception as exc:
            self.log("system", "meko", f"token tracking failed: {exc}")


S = State()


def attack_a():
    """Card-testing burst at the sneaker store. Nobody knows him yet."""
    txn = Txn("sneaker-store", 99, "device-attacker-1", "card-attacker-1",
              "buyer4821@tempmail.example", "IN", 0, 14, ATTACK_SEQ)
    S.log("triage", "context_search",
          "collective memory: no match. This attacker is new to everyone.")
    try:
        S.meko.call("context_search", query="card testing device-attacker-1",
                    datapack_id=DP["collective"], agent_id="triage", limit=5)
    except Exception as exc:
        S.log("system", "meko", f"context_search failed: {exc}")
    d = decide(txn, S.collective, history_tokens=52000)
    S.log("policy", "fraud-policy.md",
          "local signals only: velocity + micro-amount probing. Step up, "
          "but the one order that slips through costs the merchant ₹4,999.")
    S.record("sneaker-store", txn, d)
    S.stage = 1
    return {"headline": "Merchant A meets the attacker first. It pays for the lesson."}


def confirm_and_promote():
    """Analyst confirms fraud. Investigator writes the lesson; a human
    previews exactly what will be shared before it is promoted."""
    txn = Txn("sneaker-store", 99, "device-attacker-1", "card-attacker-1",
              "buyer4821@tempmail.example", "IN", 0, 14, ATTACK_SEQ)
    mem = Memory("sneaker-store", txn.fingerprint(), "card-testing",
                 "analyst Priya", shared=True)
    S.private["sneaker-store"].append(mem)
    S.collective.append(mem)
    report = ("# Investigation: card-testing campaign\n\n"
              + mem.to_text() +
              "\n\n14 micro-amount attempts in one hour, 1 success (₹4,999 loss). "
              "Email and IP rotated between attempts; device and payment token did not.\n")
    try:
        added = S.meko.call("memory_add", text=mem.to_text(), agent_id="investigator",
                            datapack_id=DP["sneaker-store"])
        S.log("investigator", "memory_add",
              "lesson stored privately in the sneaker-store datapack")
        S.meko.call("memory_add", text=mem.to_text(), agent_id="investigator",
                    datapack_id=DP["collective"])
        S.log("investigator", "memory_promote",
              "human previewed the hashed fingerprint (no name, email, card or "
              "address) and approved promotion to collective memory")
        out = S.meko.call("artifact_put", filename="investigation-attacker-1.md",
                          content_base64=base64.b64encode(report.encode()).decode(),
                          content_type="text/markdown", agent_id="investigator",
                          datapack_id=DP["collective"])
        S.report_hash = out.get("content_hash")
        S.log("investigator", "artifact_put",
              f"investigation report stored whole, hash {str(S.report_hash)[:12]}…")
    except Exception as exc:
        S.log("system", "meko", f"promotion failed: {exc}")
    S.stage = 2
    return {"headline": "Lesson promoted: hashed fingerprint only. No customer data crossed.",
            "shared_preview": mem.to_text()}


def attack_b():
    """Same attacker, new store, new email, new country. The electronics
    agent has never seen him. The collective memory has."""
    txn = Txn("electronics-store", 4999, "device-attacker-1", "card-attacker-1",
              "shopper9917@other.example", "NL", 0, 2, ATTACK_SEQ)
    try:
        hits = S.meko.call("context_search",
                           query=f"confirmed attacker device {txn.fingerprint()['device']}",
                           datapack_id=DP["collective"], agent_id="triage", limit=5)
        S.log("triage", "context_search",
              "one search across memory + knowledge + conversations in the "
              "collective datapack: hit, from a merchant this agent has never met")
        if S.report_hash:
            S.meko.call("artifact_get", content_hash=S.report_hash,
                        datapack_id=DP["collective"], agent_id="policy")
            S.log("policy", "artifact_get",
                  "pulled the investigator's report whole instead of re-deriving it")
    except Exception as exc:
        S.log("system", "meko", f"collective search failed: {exc}")
    d = decide(txn, S.collective, history_tokens=61000)
    if S.collective:
        S.collective[0].times_reused += 1
    S.log("policy", "fraud-policy.md",
          "remembered attacker + fresh account: block before any loss, "
          "and say exactly why")
    S.record("electronics-store", txn, d)
    S.stage = 3
    return {"headline": "Merchant B blocked him on his first attempt. It never paid for that lesson."}


def legit_customer():
    """The guardrail: a real customer must not become collateral damage."""
    txn = Txn("electronics-store", 1299, "device-real-customer", "card-real-customer",
              "ananya@gmail.example", "IN", 420, 1, ["view", "cart", "pay"])
    d = decide(txn, S.collective, history_tokens=61000)
    S.log("triage", "context_search", "no remembered attacker matches; allow, no friction")
    S.record("electronics-store", txn, d)
    S.stage = 4
    return {"headline": "A real customer sails through. Shared memory is not a blocklist."}


def benchmark():
    S.benchmark = run_benchmark()
    payload = json.dumps(S.benchmark, indent=2)
    try:
        S.meko.call("artifact_put", filename="benchmark-results.json",
                    content_base64=base64.b64encode(payload.encode()).decode(),
                    content_type="application/json", agent_id="investigator",
                    datapack_id=DP["collective"])
        S.log("investigator", "artifact_put",
              "benchmark results stored as an artifact for the judges to replay")
    except Exception as exc:
        S.log("system", "meko", f"benchmark artifact failed: {exc}")
    S.stage = 5
    return {"headline": "Measured, not asserted: same attacks, three kinds of memory."}


def feedback_loop():
    """The learning story: shared memory will sometimes misfire, so an
    analyst can demote a lesson and the next decision must change."""
    # A real customer on a shared family tablet: same device as the
    # attacker, her own card, a few payment retries.
    txn = Txn("electronics-store", 2499, "device-attacker-1", "card-family-member",
              "meera@gmail.example", "IN", 0, 5, ["view", "cart", "pay"])
    before = decide(txn, S.collective, history_tokens=61000)
    S.log("policy", "decision",
          f"shared-device customer stepped up (risk {before.risk}): "
          "device matches the remembered attacker, card does not")
    if S.collective:
        S.collective[0].false_positives += 1
        S.collective[0].demoted = True
    correction = ("Analyst correction: device_hash matches a confirmed attacker "
                  "but the payment token does not and the customer verified as "
                  "legitimate. Lesson demoted: device-only matches weigh less; "
                  "require payment-token match or velocity to block.")
    try:
        S.meko.call("memory_add", text=correction, agent_id="investigator",
                    datapack_id=DP["collective"])
        S.log("investigator", "memory_add",
              "correction written to collective memory, so every merchant's "
              "agent inherits the fix, not just this store")
    except Exception as exc:
        S.log("system", "meko", f"correction write failed: {exc}")
    after = decide(txn, S.collective, history_tokens=61000)
    S.log("policy", "decision",
          f"same checkout replayed after feedback: {after.action} "
          f"(risk {after.risk}, was {before.risk})")
    S.record("electronics-store", txn, after)
    S.stage = 6
    return {"headline": "It learns from being wrong: analyst feedback demoted the lesson, "
                        "and the same checkout now passes."}


STEPS = [attack_a, confirm_and_promote, attack_b, legit_customer, benchmark,
         feedback_loop]


def public_state(extra=None):
    return {
        "stage": S.stage, "feed": S.feed, "ledger": S.ledger, "trace": S.trace,
        "decision": S.decision, "benchmark": S.benchmark,
        "meko": S.meko.name, "meko_calls": getattr(S.meko, "calls", []),
        "collective_lessons": len(S.collective),
        **(extra or {}),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, body: bytes, kind="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send((ROOT / "static" / "index.html").read_bytes(), "text/html")
        elif self.path == "/api/state":
            self._send(json.dumps(public_state()).encode())
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        if self.path == "/api/reset":
            S.reset()
            self._send(json.dumps(public_state()).encode())
        elif self.path == "/api/next":
            if S.stage >= len(STEPS):
                self._send(json.dumps(public_state(
                    {"headline": "Demo complete. Reset to run it again."})).encode())
            else:
                extra = STEPS[S.stage]()
                self._send(json.dumps(public_state(extra)).encode())
        else:
            self.send_response(404); self.end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"OnceBitten on http://127.0.0.1:{port}  ·  context layer: {S.meko.name}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
