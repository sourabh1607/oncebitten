"""Render recreated demo-UI frames for the video, one per demo step.

The frames mirror static/index.html (same colours, panels and wording)
and use the real decision numbers the app produces. They are labelled
as recreated frames; the live app is in the repo.

    python3 scripts/build_demo_frames.py
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent.parent
OUT = ROOT / "docs" / "video" / "frames"
W, H = 1920, 1080

BG, PANEL, LINE = "#0c0e11", "#14171c", "#262b33"
TEXT, MUTED, AMBER = "#f2f4f7", "#9aa4b2", "#f5b83d"
RED, GREEN, BLUE = "#ff5d5d", "#3ddc84", "#5db2ff"
PILL = {"allow": ("#123324", GREEN), "step_up": ("#3a2c07", AMBER),
        "block": ("#3d1414", RED)}

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


STEPS = ["Attack A", "Promote", "Attack B", "Real customer", "Benchmark", "Feedback"]
NEXT = ["Confirm fraud & promote the lesson", "Same attacker, new store",
        "Now a real customer", "Show the benchmark",
        "Analyst feedback: it was wrong", "Done"]

FEED = [
    ("sneaker-store", "step_up", "₹99 · buyer4821@tempmail.example · IP IN · 14 attempts/hr · risk 0.6"),
    ("electronics-store", "block", "₹4,999 · shopper9917@other.example · IP NL · 2 attempts/hr · risk 0.83"),
    ("electronics-store", "allow", "₹1,299 · ananya@gmail.example · IP IN · 1 attempts/hr · risk 0.0"),
    ("electronics-store", "allow", "₹2,499 · meera@gmail.example · IP IN · 5 attempts/hr · risk 0.423"),
]

# headline, feed rows shown, decision, trace rows (agent, tool, detail)
FRAMES = [
    ("Merchant A meets the attacker first. It pays for the lesson.", 1,
     ("step_up", 0.60, None,
      ["14 payment attempts in the last hour",
       "micro-amount probing, the card-testing signature",
       "account created today"],
      "no remembered attacker matches this device or payment token; "
      "no purchase history for this account", 676, "52,650"),
     [("triage", "context_search",
       "collective memory: no match. This attacker is new to everyone."),
      ("policy", "fraud-policy.md",
       "local signals only: velocity + micro-amount probing. Step up, but "
       "the one order that slips through costs the merchant ₹4,999.")]),
    ("Lesson promoted: hashed fingerprint only. No customer data crossed.", 1,
     ("step_up", 0.60, None,
      ["14 payment attempts in the last hour",
       "micro-amount probing, the card-testing signature",
       "account created today"],
      "no remembered attacker matches this device or payment token; "
      "no purchase history for this account", 676, "52,650"),
     [("triage", "context_search",
       "collective memory: no match. This attacker is new to everyone."),
      ("investigator", "memory_add",
       "lesson stored privately in the sneaker-store datapack"),
      ("investigator", "memory_promote",
       "human previewed the hashed fingerprint (no name, email, card or "
       "address) and approved promotion to collective memory"),
      ("investigator", "artifact_put",
       "investigation report stored whole, hash 0260aa5b3109…")]),
    ("Merchant B blocked him on his first attempt. It never paid for that lesson.", 2,
     ("block", 0.83, "collective-memory hit from sneaker-store, similarity 1.0",
      ["account created today",
       "IP country NL for an India-only store",
       "same device hash as a confirmed attacker",
       "same payment token hash as a confirmed attacker",
       "behaviour sequence overlaps 4 steps with the remembered attack",
       "lesson first paid for at sneaker-store, reused 0 time(s) since"],
      "no purchase history for this account", 782, "61,650"),
     [("investigator", "memory_promote",
       "human previewed the hashed fingerprint and approved promotion "
       "to collective memory"),
      ("triage", "context_search",
       "one search across memory + knowledge + conversations in the "
       "collective datapack: hit, from a merchant this agent has never met"),
      ("policy", "artifact_get",
       "pulled the investigator's report whole instead of re-deriving it"),
      ("policy", "fraud-policy.md",
       "remembered attacker + fresh account: block before any loss, "
       "and say exactly why")]),
    ("A real customer sails through. Shared memory is not a blocklist.", 3,
     ("allow", 0.0, None, ["No risk signals."],
      "no remembered attacker matches this device or payment token",
      650, "61,650"),
     [("triage", "context_search",
       "one search across memory + knowledge + conversations: hit, from "
       "a merchant this agent has never met"),
      ("policy", "fraud-policy.md",
       "remembered attacker + fresh account: block before any loss"),
      ("triage", "context_search",
       "no remembered attacker matches; allow, no friction")]),
    ("Measured, not asserted: same attacks, three kinds of memory.", 3,
     ("allow", 0.0, None, ["No risk signals."],
      "no remembered attacker matches this device or payment token",
      650, "61,650"),
     [("triage", "context_search",
       "no remembered attacker matches; allow, no friction"),
      ("investigator", "artifact_put",
       "benchmark results stored as an artifact for the judges to replay")]),
    ("It learns from being wrong: analyst feedback demoted the lesson, "
     "and the same checkout now passes.", 4,
     ("allow", 0.423, "collective-memory hit from sneaker-store, similarity 0.55",
      ["5 payment attempts in the last hour",
       "account created today",
       "same device hash as a confirmed attacker",
       "behaviour sequence overlaps 2 steps with the remembered attack",
       "this lesson was demoted after analyst feedback (1 false "
       "positive(s)), so it weighs less",
       "lesson first paid for at sneaker-store, reused 1 time(s) since"],
      "no purchase history for this account", 792, "61,650"),
     [("policy", "decision",
       "shared-device customer stepped up (risk 0.638): device matches "
       "the remembered attacker, card does not"),
      ("investigator", "memory_add",
       "correction written to collective memory, so every merchant's "
       "agent inherits the fix, not just this store"),
      ("policy", "decision",
       "same checkout replayed after feedback: allow (risk 0.423, was 0.638)")]),
]

BENCH = [("No memory (today)", "40/138", "29%", "0/40", "118,160", "−98.7%"),
         ("Private memory only", "52/138", "38%", "0/40", "119,535", "−98.7%"),
         ("Shared collective memory", "119/138", "86%", "0/40", "127,087", "−98.6%")]


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(draw, x, y, action):
    bg, fg = PILL[action]
    label = action.replace("_", " ").upper()
    fnt = font(FB, 19)
    w = draw.textlength(label, font=fnt) + 28
    draw.rounded_rectangle([x, y, x + w, y + 34], 17, fill=bg)
    draw.text((x + 14, y + 6), label, font=fnt, fill=fg)
    return w


def panel(draw, box, title):
    draw.rounded_rectangle(box, 14, fill=PANEL, outline=LINE, width=2)
    draw.text((box[0] + 24, box[1] + 18), title.upper(),
              font=font(FB, 17), fill=MUTED)


def render(idx, frame):
    headline, n_feed, decision, trace = frame
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # header
    d.text((44, 30), "Once", font=font(FB, 36), fill=TEXT)
    d.text((44 + d.textlength("Once", font=font(FB, 36)), 30), "Bitten",
           font=font(FB, 36), fill=AMBER)
    d.text((44, 78), "The first merchant pays for the fraud lesson. "
                     "Every other merchant gets it free.",
           font=font(F, 21), fill=MUTED)
    badge = "context layer · Meko Cloud (live)"
    bw = d.textlength(badge, font=font(F, 20)) + 36
    d.rounded_rectangle([W - 44 - bw, 34, W - 44, 78], 22, outline=LINE, width=2)
    d.text((W - 44 - bw + 18, 44), badge, font=font(F, 20), fill=MUTED)
    d.line([0, 118, W, 118], fill=LINE, width=2)

    # headline + controls
    y = 142
    for line in wrap(d, headline, font(FB, 37), W - 88):
        d.text((44, y), line, font=font(FB, 37), fill=TEXT)
        y += 46
    y += 8
    label = NEXT[idx]
    bw = d.textlength(label, font=font(FB, 22)) + 44
    d.rounded_rectangle([44, y, 44 + bw, y + 52], 10, fill=AMBER)
    d.text((66, y + 12), label, font=font(FB, 22), fill="#141005")
    d.rounded_rectangle([60 + bw, y, 60 + bw + 110, y + 52], 10,
                        outline=LINE, width=2)
    d.text((88 + bw, y + 12), "Reset", font=font(F, 22), fill=MUTED)
    x = W - 44
    for i in reversed(range(6)):
        text = f"{i + 1}. {STEPS[i]}"
        w = d.textlength(text, font=font(FB if i <= idx else F, 19)) + 28
        x -= w + 8
        if i <= idx:
            d.rounded_rectangle([x, y + 7, x + w, y + 45], 19, fill=AMBER)
            d.text((x + 14, y + 14), text, font=font(FB, 19), fill="#141005")
        else:
            d.rounded_rectangle([x, y + 7, x + w, y + 45], 19,
                                outline=LINE, width=2)
            d.text((x + 14, y + 14), text, font=font(F, 19), fill=MUTED)
    y += 76

    # three panels
    gap, top = 22, y
    widths = [600, 560, 628]
    bottom = 792 if idx == 4 else 1006
    xs = [44]
    for w in widths[:-1]:
        xs.append(xs[-1] + w + gap)

    panel(d, [xs[0], top, xs[0] + widths[0], bottom],
          "Checkout feed · private merchant datapacks")
    fy = top + 62
    for merchant, action, meta in FEED[:n_feed]:
        d.rounded_rectangle([xs[0] + 20, fy, xs[0] + widths[0] - 20, fy + 108],
                            12, outline=LINE, width=2)
        d.text((xs[0] + 38, fy + 16), merchant, font=font(FB, 23), fill=TEXT)
        pw = d.textlength(action.replace("_", " ").upper(), font=font(FB, 19)) + 28
        pill(d, xs[0] + widths[0] - 38 - pw, fy + 14, action)
        for j, line in enumerate(wrap(d, meta, font(F, 20), widths[0] - 76)):
            d.text((xs[0] + 38, fy + 54 + j * 26), line,
                   font=font(F, 20), fill=MUTED)
        fy += 124

    panel(d, [xs[1], top, xs[1] + widths[1], bottom], "Policy agent decision")
    action, risk, hit, reasons, missing, tokens, baseline = decision
    dy = top + 62
    pill(d, xs[1] + 24, dy, action)
    dy += 52
    d.rounded_rectangle([xs[1] + 24, dy, xs[1] + widths[1] - 24, dy + 12],
                        6, fill="#22262e")
    if risk > 0:
        d.rounded_rectangle(
            [xs[1] + 24, dy, xs[1] + 24 + (widths[1] - 48) * risk, dy + 12],
            6, fill=AMBER)
    dy += 24
    meta = f"risk {risk}" + (f" · {hit}" if hit else "")
    for line in wrap(d, meta, font(F, 20), widths[1] - 48):
        d.text((xs[1] + 24, dy), line, font=font(F, 20), fill=MUTED)
        dy += 27
    dy += 6
    for reason in reasons:
        lines = wrap(d, reason, font(F, 21), widths[1] - 78)
        d.text((xs[1] + 28, dy), "•", font=font(F, 21), fill=TEXT)
        for line in lines:
            d.text((xs[1] + 52, dy), line, font=font(F, 21), fill=TEXT)
            dy += 28
        dy += 4
    dy += 8
    d.line([xs[1] + 24, dy, xs[1] + widths[1] - 24, dy], fill=LINE, width=2)
    dy += 12
    for line in wrap(d, f"Missing context: {missing}.", font(F, 19),
                     widths[1] - 48):
        d.text((xs[1] + 24, dy), line, font=font(F, 19), fill=MUTED)
        dy += 25
    dy += 12
    d.line([xs[1] + 24, dy, xs[1] + widths[1] - 24, dy], fill=LINE, width=2)
    dy += 14
    d.text((xs[1] + 24, dy), str(tokens), font=font(FM, 30), fill=TEXT)
    d.text((xs[1] + 24, dy + 40), "tokens sent (retrieved slice)",
           font=font(F, 17), fill=MUTED)
    d.text((xs[1] + 300, dy), baseline, font=font(FM, 30), fill=TEXT)
    d.text((xs[1] + 300, dy + 40), "tokens if history stuffed in",
           font=font(F, 17), fill=MUTED)

    panel(d, [xs[2], top, xs[2] + widths[2], bottom],
          "Decision trace · why did the agent do that?")
    ty = top + 62
    for agent, tool, detail in trace:
        d.text((xs[2] + 24, ty), agent, font=font(FB, 21), fill=BLUE)
        d.text((xs[2] + 34 + d.textlength(agent, font=font(FB, 21)), ty + 2),
               tool, font=font(FM, 19), fill=AMBER)
        ty += 30
        for line in wrap(d, detail, font(F, 20), widths[2] - 48):
            d.text((xs[2] + 24, ty), line, font=font(F, 20), fill=TEXT)
            ty += 27
        ty += 10
        d.line([xs[2] + 24, ty, xs[2] + widths[2] - 24, ty], fill=LINE, width=1)
        ty += 14

    if idx == 4:  # benchmark table under the panels, as in the app
        by = bottom + 18
        panel(d, [44, by, W - 44, 1006],
              "Benchmark · same attacks, three kinds of memory")
        cols = [68, 700, 900, 1150, 1450, 1700]
        heads = ["Memory mode", "Fraud caught", "Catch rate",
                 "Real customers blocked", "Tokens sent", "vs stuffing"]
        for cx, head in zip(cols, heads):
            d.text((cx, by + 50), head.upper(), font=font(FB, 16), fill=MUTED)
        ry = by + 80
        for row in BENCH:
            colour = GREEN if row[0].startswith("Shared") else TEXT
            fnt = font(FB if colour == GREEN else F, 21)
            for cx, cell in zip(cols, row):
                d.text((cx, ry), cell, font=fnt, fill=colour)
            ry += 30

    # footer + honest corner label
    d.line([0, 1022, W, 1022], fill=LINE, width=2)
    d.text((44, 1036), "ContextCon · Theme 03 “Remember the Attacker” · "
                       "synthetic data only · shared lessons carry hashed "
                       "identifiers, never customer data",
           font=font(F, 18), fill=MUTED)
    note = "OnceBitten demo — recreated frames, live app in repo"
    d.text((W - 44 - d.textlength(note, font=font(F, 17)), 1038), note,
           font=font(F, 17), fill="#6b7482")
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, frame in enumerate(FRAMES, 1):
        path = OUT / f"step-{i}.png"
        render(i - 1, frame).save(path)
        print(path)


if __name__ == "__main__":
    main()
