"""Build the OnceBitten ContextCon deck: 8 slides, 1920x1080, PIL only.

    python3 build_deck.py

Writes slide-01.png .. slide-08.png and oncebitten-deck.pdf next to
this file. Dark theme matches the demo UI. No gradients, no glass.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, H, M = 1920, 1080, 110          # slide size, side margin

BG = (12, 14, 17)                  # #0c0e11
PANEL = (20, 23, 28)               # #14171c
LINE = (38, 43, 51)                # #262b33
TEXT = (242, 244, 247)
MUTED = (154, 164, 178)
AMBER = (245, 184, 61)             # #f5b83d
RED = (255, 93, 93)
GREEN = (61, 220, 132)
BLUE = (93, 178, 255)
DARK_ON_AMBER = (20, 16, 5)

FONTS = "/usr/share/fonts/truetype/dejavu"


def font(size, bold=False, mono=False):
    name = "DejaVuSansMono.ttf" if mono else \
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"{FONTS}/{name}", size)


def wrap(draw, text, fnt, max_width):
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def block(draw, x, y, text, fnt, fill, max_width, leading=1.35):
    """Draw wrapped text, return the y just below it."""
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def card(draw, box, fill=PANEL, outline=LINE, width=2, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


def arrow(draw, x1, y, x2, colour=AMBER):
    draw.line([(x1, y), (x2 - 14, y)], fill=colour, width=5)
    draw.polygon([(x2 - 16, y - 11), (x2, y), (x2 - 16, y + 11)], fill=colour)


def base(kicker, title, number):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((M, 72), kicker.upper(), font=font(26, bold=True), fill=AMBER)
    block(d, M, 118, title, font(62, bold=True), TEXT, W - 2 * M, leading=1.12)
    d.line([(M, H - 78), (W - M, H - 78)], fill=LINE, width=2)
    d.text((M, H - 58), "OnceBitten · ContextCon Theme 03",
           font=font(23), fill=MUTED)
    label = f"{number} / 8"
    d.text((W - M - d.textlength(label, font=font(23)), H - 58),
           label, font=font(23), fill=MUTED)
    return img, d


# ------------------------------------------------------------------- slides

def slide1():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 14, H], fill=AMBER)
    d.text((M, 190), "CONTEXTCON · THEME 03 · REMEMBER THE ATTACKER",
           font=font(27, bold=True), fill=AMBER)
    # Title with the second half in amber, like the demo UI.
    d.text((M - 4, 250), "Once", font=font(168, bold=True), fill=TEXT)
    x = M - 4 + d.textlength("Once", font=font(168, bold=True))
    d.text((x, 250), "Bitten", font=font(168, bold=True), fill=AMBER)
    block(d, M, 470, "Fraud lessons, paid for once.",
          font(64, bold=True), TEXT, 1150)
    block(d, M, 575,
          "Small merchants share hashed attacker fingerprints through "
          "Meko collective memory, so only the first merchant ever has "
          "to lose money to the same attacker.",
          font(34), MUTED, 1020, leading=1.45)
    d.line([(M, 800), (M + 220, 800)], fill=AMBER, width=6)
    d.text((M, 845), "Sourabh Kumar", font=font(40, bold=True), fill=TEXT)
    d.text((M, 905), "MNNIT · solo entry", font=font(30), fill=MUTED)

    # Right: the two private datapacks feeding one collective memory.
    bx, bw = 1300, 500
    for i, (name, sub, colour) in enumerate([
            ("sneaker-store", "private datapack", MUTED),
            ("electronics-store", "private datapack", MUTED),
            ("collective-memory", "shared lessons only", AMBER)]):
        y = 250 + i * 215
        card(d, [bx, y, bx + bw, y + 150],
             outline=AMBER if colour is AMBER else LINE,
             width=3 if colour is AMBER else 2)
        d.text((bx + 36, y + 30), name, font=font(36, bold=True, mono=True),
               fill=TEXT)
        d.text((bx + 36, y + 88), sub, font=font(27), fill=colour)
        if i < 2:
            cx = bx + bw // 2
            d.line([(cx, y + 150), (cx, y + 205)], fill=AMBER, width=5)
            d.polygon([(cx - 11, y + 193), (cx + 11, y + 193), (cx, y + 213)],
                      fill=AMBER)
    return img


def slide2():
    img, d = base("The problem",
                  "The attacker rotates. The next merchant starts from zero.", 2)
    cards = [
        ("Identity is free to rotate",
         "A card-testing attacker changes email and IP country between "
         "stores for nothing. Blocklists keyed on either are stale on "
         "arrival."),
        ("Every merchant relearns alone",
         "Store B has never seen this attacker, so its agent sees a "
         "clean checkout: normal amount, two attempts, nothing to "
         "remember."),
        ("Enterprise fraud is priced for enterprises",
         "Small merchants cannot afford a fraud team or an enterprise "
         "risk platform. They absorb the loss, or add friction that "
         "costs real customers."),
    ]
    cw, gap, y = 540, 40, 330
    for i, (head, body) in enumerate(cards):
        x = M + i * (cw + gap)
        card(d, [x, y, x + cw, y + 430])
        d.text((x + 38, y + 42), f"0{i + 1}", font=font(30, bold=True, mono=True),
               fill=AMBER)
        yy = block(d, x + 38, y + 105, head, font(40, bold=True), TEXT,
                   cw - 76, leading=1.2)
        block(d, x + 38, yy + 22, body, font(29), MUTED, cw - 76, leading=1.45)
    block(d, M, 835,
          "Today, the second store pays for the exact lesson the first "
          "store already bought.",
          font(38, bold=True), AMBER, W - 2 * M)
    return img


def slide3():
    img, d = base("The moment",
                  "One store pays. Every other store is warned.", 3)
    steps = [
        ("1 · Store A pays", RED,
         "Sneaker store. 14 micro-amount attempts in an hour: card "
         "testing. Collective memory has no match yet. One order slips "
         "through. Rs. 4,999 gone."),
        ("2 · Lesson promoted", AMBER,
         "An analyst confirms the fraud. A human previews exactly what "
         "will be shared, then approves promotion: hashed device, "
         "hashed payment token, behaviour sequence. Nothing else."),
        ("3 · Store B blocks", GREEN,
         "Electronics store. New email, new country, normal amount. "
         "One context_search finds the lesson another merchant paid "
         "for. Blocked on the first attempt, with reasons stated."),
    ]
    cw, gap, y = 520, 70, 320
    for i, (head, colour, body) in enumerate(steps):
        x = M + i * (cw + gap)
        card(d, [x, y, x + cw, y + 460], outline=colour, width=3)
        yy = block(d, x + 38, y + 44, head, font(40, bold=True), colour,
                   cw - 76, leading=1.2)
        block(d, x + 38, yy + 26, body, font(29), TEXT, cw - 76, leading=1.48)
        if i < 2:
            arrow(d, x + cw + 12, y + 230, x + cw + gap - 12)
    block(d, M, 850,
          "And a real customer still sails through. Shared memory is "
          "not a blocklist.",
          font(38, bold=True), TEXT, W - 2 * M)
    return img


def slide4():
    img, d = base("Architecture",
                  "Three agents. Private datapacks. One collective memory.", 4)
    agents = [
        ("triage", "scores every checkout as it arrives; one "
                   "context_search per decision"),
        ("investigator", "builds the attacker fingerprint after a "
                         "confirmed fraud; writes the lesson"),
        ("policy", "decides allow / step up / block and writes the "
                   "decision trace"),
    ]
    cw, gap, y = 540, 40, 300
    for i, (name, body) in enumerate(agents):
        x = M + i * (cw + gap)
        card(d, [x, y, x + cw, y + 215])
        d.text((x + 38, y + 34), name, font=font(42, bold=True, mono=True),
               fill=BLUE)
        block(d, x + 38, y + 100, body, font(28), MUTED, cw - 76, leading=1.4)

    # The single MCP endpoint every agent connects through.
    y = 565
    card(d, [M, y, W - M, y + 92], fill=AMBER, outline=AMBER)
    label = "Meko MCP · one endpoint · mcp.mekodata.ai/mcp"
    fnt = font(34, bold=True, mono=True)
    d.text(((W - d.textlength(label, font=fnt)) / 2, y + 26), label,
           font=fnt, fill=DARK_ON_AMBER)

    packs = [
        ("sneaker-store", "private datapack", MUTED),
        ("electronics-store", "private datapack", MUTED),
        ("collective-memory", "promoted lessons + shared policy", AMBER),
    ]
    y = 710
    for i, (name, sub, colour) in enumerate(packs):
        x = M + i * (cw + gap)
        card(d, [x, y, x + cw, y + 165],
             outline=AMBER if colour is AMBER else LINE,
             width=3 if colour is AMBER else 2)
        d.text((x + 38, y + 32), name, font=font(35, bold=True, mono=True),
               fill=TEXT)
        block(d, x + 38, y + 92, sub, font(27), colour, cw - 76)
    block(d, M, 920,
          "Governance is the architecture, not a feature bolted on. "
          "Quota-aware by design: one search per decision, never a fan-out.",
          font(29), MUTED, W - 2 * M)
    return img


def slide5():
    img, d = base("How Meko is used",
                  "All of Meko, not just a vector store with a new name.", 5)
    items = [
        ("datapacks",
         "One private datapack per merchant plus one collective "
         "datapack. Isolation is the default; sharing is the exception."),
        ("context_search",
         "Memory, knowledge and past conversations in one call per "
         "checkout. Relevance and missing context land in the trace."),
        ("memory: private to shared",
         "The lesson is stored privately first. Human-approved "
         "promotion moves only the hashed fingerprint to collective "
         "memory."),
        ("knowledge base",
         "fraud-policy.md is shared knowledge. Change the policy once; "
         "every merchant's agent follows it on the next checkout."),
        ("artifacts",
         "The investigation report and benchmark results are stored "
         "whole and retrieved later by a different agent."),
        ("conversations + traces",
         "Every decision is stored with reasoning and plan, so anyone "
         "can answer \"why did the agent do that?\" in under two minutes."),
    ]
    cw, ch, gapx, gapy, y0 = 830, 205, 40, 32, 285
    for i, (head, body) in enumerate(items):
        x = M + (i % 2) * (cw + gapx)
        y = y0 + (i // 2) * (ch + gapy)
        card(d, [x, y, x + cw, y + ch])
        d.text((x + 36, y + 28), head, font=font(34, bold=True, mono=True),
               fill=AMBER)
        block(d, x + 36, y + 86, body, font(28), MUTED, cw - 72, leading=1.42)
    return img


def slide6():
    img, d = base("Measured results",
                  "Measured, not asserted.", 6)
    rows = [
        ("No memory (today)", "40/138", 29, "-98.7%", MUTED),
        ("Private memory only", "52/138", 38, "-98.7%", MUTED),
        ("Shared collective memory", "119/138", 86, "-98.6%", GREEN),
    ]
    # Column headers
    cols = [(M, "Memory mode"), (760, "Fraud caught"), (1080, "Catch rate"),
            (1400, "Tokens vs stuffing")]
    y = 300
    for x, label in cols:
        d.text((x, y), label.upper(), font=font(24, bold=True), fill=MUTED)
    d.line([(M, y + 48), (W - M, y + 48)], fill=LINE, width=2)
    y += 85
    for name, caught, rate, tokens, colour in rows:
        bold = colour is GREEN
        d.text((M, y), name, font=font(36, bold=bold), fill=colour if bold else TEXT)
        d.text((760, y), caught, font=font(36, mono=True), fill=TEXT)
        # Catch-rate bar
        bar_x, bar_w = 1080, 240
        d.rounded_rectangle([bar_x, y + 6, bar_x + bar_w, y + 38],
                            radius=8, fill=LINE)
        d.rounded_rectangle([bar_x, y + 6, bar_x + int(bar_w * rate / 100),
                             y + 38], radius=8, fill=AMBER if bold else MUTED)
        d.text((bar_x + bar_w + 24, y), f"{rate}%",
               font=font(36, bold=bold, mono=True), fill=colour if bold else TEXT)
        d.text((1520, y), tokens, font=font(36, mono=True), fill=TEXT)
        y += 105
        d.line([(M, y - 32), (W - M, y - 32)], fill=LINE, width=1)

    block(d, M, y + 6,
          "0 real customers blocked in every mode. Reproduce it with "
          "one command: python3 benchmark.py",
          font(34, bold=True), TEXT, W - 2 * M)

    # Caveats, on the slide, not in a footnote nobody reads.
    y += 105
    card(d, [M, y, W - M, y + 175], outline=AMBER, width=2)
    d.text((M + 36, y + 26), "Honest limits", font=font(30, bold=True),
           fill=AMBER)
    block(d, M + 36, y + 76,
          "40 simulated attacker campaigns, ground truth known. Data is "
          "synthetic. Token counts are estimated at 4 chars/token plus a "
          "fixed 650-token prompt on both sides, until real usage is "
          "recorded with track_token_usage.",
          font(27), MUTED, W - 2 * M - 72, leading=1.42)
    return img


def slide7():
    img, d = base("Governance and honesty",
                  "What crosses between merchants, and what never does.", 7)
    points = [
        ("Human-approved promotion",
         "Only a confirmed fraud becomes a shared lesson, and a human "
         "previews exactly what will be shared first."),
        ("Policy decides, the model explains",
         "Deterministic risk policy makes the call. The model only "
         "writes the explanation, so decisions replay exactly."),
        ("Missing context is stated",
         "If nothing matches, the trace says so and the checkout steps "
         "up instead of guessing or hard-blocking on weak signals."),
        ("Known limit, said out loud",
         "An attacker who rotates device and card together can still "
         "slip through. The benchmark includes those cases; 86% is "
         "not 100%."),
    ]
    y = 300
    for head, body in points:
        d.ellipse([M, y + 12, M + 16, y + 28], fill=AMBER)
        d.text((M + 44, y), head, font=font(38, bold=True), fill=TEXT)
        y = block(d, M + 44, y + 58, body, font(29), MUTED, 980, leading=1.42)
        y += 34

    # The never-crosses card.
    x, cw = 1250, 560
    card(d, [x, 300, x + cw, 955], outline=RED, width=3)
    block(d, x + 40, 340, "Never crosses a merchant boundary",
          font(36, bold=True), RED, cw - 80, leading=1.25)
    y = 478
    for item in ["customer name", "email address", "card number",
                 "postal address", "order contents"]:
        d.text((x + 40, y), "x", font=font(32, bold=True, mono=True), fill=RED)
        d.text((x + 95, y), item, font=font(32), fill=TEXT)
        y += 58
    block(d, x + 40, y + 14,
          "Only hashed device and payment-token identifiers, the "
          "behaviour sequence, and the pattern name are shared.",
          font(27), MUTED, cw - 80, leading=1.42)
    return img


def slide8():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 14, H], fill=AMBER)
    d.text((M, 130), "VERIFIED LIVE · MEKO CLOUD · 27 DEC 2026",
           font=font(27, bold=True), fill=GREEN)
    block(d, M, 195,
          "The second store's agent already remembers an attacker "
          "it has never met.",
          font(66, bold=True), TEXT, 1500, leading=1.18)
    checks = [
        "Three real datapacks live: sneaker-store, electronics-store, "
        "collective-memory",
        "Fraud policy indexed in the collective knowledge base",
        "Lesson written, promoted, and recalled by another agent in "
        "one context_search",
        "Benchmark artifact stored and retrieved whole; decision "
        "trace recorded",
    ]
    y = 470
    for item in checks:
        d.text((M, y), "✓", font=font(34, bold=True), fill=GREEN)
        y = block(d, M + 58, y + 2, item, font(32), TEXT, 1450, leading=1.4)
        y += 22
    d.line([(M, y + 18), (M + 220, y + 18)], fill=AMBER, width=6)
    d.text((M, y + 52), "Repository:  github.com/sourabh1607/oncebitten",
           font=font(30, mono=True), fill=MUTED)
    video_url = os.environ.get("ONCEBITTEN_VIDEO_URL", "").strip()
    if video_url:
        d.text((M, y + 108), f"Demo video:  {video_url}",
               font=font(30, mono=True), fill=MUTED)
    block(d, M, H - 150, "OnceBitten. Fraud lessons, paid for once.",
          font(44, bold=True), AMBER, W - 2 * M)
    return img


SLIDES = [slide1, slide2, slide3, slide4, slide5, slide6, slide7, slide8]


def main():
    images = []
    for i, make in enumerate(SLIDES, start=1):
        img = make()
        path = HERE / f"slide-{i:02d}.png"
        img.save(path)
        images.append(img)
        print(f"wrote {path.name}  {path.stat().st_size // 1024} KB")
    pdf = HERE / "oncebitten-deck.pdf"
    images[0].save(pdf, save_all=True, append_images=images[1:],
                   resolution=144.0)
    print(f"wrote {pdf.name}  {pdf.stat().st_size // 1024} KB  "
          f"({len(images)} pages)")


if __name__ == "__main__":
    main()
