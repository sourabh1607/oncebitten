# Merchant fraud policy (shared knowledge base)

Upload this file to the collective datapack's knowledge base. Every
merchant's policy agent searches it before deciding, so a policy change
is made once and every agent follows it on the next checkout.

## Decision bands
- Risk below 0.45: allow. No friction for real customers.
- Risk 0.45 to 0.75: step up (OTP / 3-D Secure), never hard-block on
  weak signals alone.
- Risk 0.75 and above: block, and record the full decision trace.

## Signal weights
- Device hash and payment-token hash matching a confirmed attacker are
  the strongest signals. Attackers rotate email and IP for free; they
  rarely rotate devices and cards.
- Velocity (8+ attempts/hour) and micro-amount probing are the
  card-testing signature.
- A new account or a foreign IP alone is never enough to block.

## Sharing rules
- Only a human-confirmed fraud becomes a shared lesson.
- A shared lesson contains hashed device and payment-token identifiers,
  the behaviour sequence, and the pattern name. It never contains a
  name, email, card number, address, or order contents.
- A merchant can withdraw its lessons at any time. A lesson that causes
  false blocks is demoted after analyst review.

## Missing context
- If no remembered attacker matches and the account has no history, say
  so in the trace and step up instead of guessing.
