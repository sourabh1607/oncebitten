"""Assemble the demo video draft: deck slides + narration + captions.

Slide durations follow the narration paragraph word counts, scaled to
the audio length. Re-run after re-recording narration.mp3 (for example
with Sourabh's own voice) and the timing follows automatically.

    python3 scripts/build_video.py
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
DECK = ROOT / "docs" / "deck"
VIDEO = ROOT / "docs" / "video"
AUDIO = VIDEO / "narration.mp3"

# (slide, narration paragraph index) in story order
SEQUENCE = [(1, 0), (2, 1), (3, 2), (4, 3), (7, 4), (6, 5), (5, 6), (8, 6)]


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def main():
    paras = [p.strip() for p in
             (ROOT / "docs" / "video-narration.txt").read_text().split("\n\n")
             if p.strip()]
    total_words = sum(len(p.split()) for p in paras)
    total_secs = duration(AUDIO)

    # The closing paragraph is split across the Meko slide and the close.
    weights = []
    for slide, para in SEQUENCE:
        w = len(paras[para].split())
        if para == 6:
            w = w * (0.55 if slide == 5 else 0.45)
        weights.append(w)
    scale = total_secs / sum(weights)

    lines, elapsed, captions = [], 0.0, []
    for (slide, para), w in zip(SEQUENCE, weights):
        secs = w * scale
        lines.append(f"file '{DECK}/slide-{slide:02d}.png'")
        lines.append(f"duration {secs:.2f}")
        captions.append((elapsed, elapsed + secs, paras[para]))
        elapsed += secs
    lines.append(f"file '{DECK}/slide-08.png'")
    (VIDEO / "slides.txt").write_text("\n".join(lines) + "\n")

    def stamp(s):
        return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:06.3f}".replace(".", ",")

    srt = []
    for i, (start, end, text) in enumerate(captions, 1):
        srt.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n")
    (VIDEO / "captions.srt").write_text("\n".join(srt))

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(VIDEO / "slides.txt"), "-i", str(AUDIO),
        "-vf", "scale=1920:1080,format=yuv420p,fps=30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart",
        str(VIDEO / "oncebitten-demo-draft.mp4"),
    ], check=True, capture_output=True)
    out = VIDEO / "oncebitten-demo-draft.mp4"
    print(f"{out}  {duration(out):.1f}s  {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
