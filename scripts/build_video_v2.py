"""Assemble demo video v2: title slide, recreated demo frames, slides.

Story paragraphs from docs/video-narration.txt are timed by word count
scaled to narration.mp3, as in build_video.py. Demo frames come from
scripts/build_demo_frames.py. Captions are sentence-split, written to
docs/video/captions-v2.srt and burned in.

    python3 scripts/build_demo_frames.py
    python3 scripts/build_video_v2.py
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
DECK = ROOT / "docs" / "deck"
VIDEO = ROOT / "docs" / "video"
FRAMES = VIDEO / "frames"
AUDIO = VIDEO / "narration.mp3"
OUT = VIDEO / "oncebitten-demo-v2.mp4"

# (image, paragraph index, share of that paragraph)
SEQUENCE = [
    (DECK / "slide-01.png", 0, 1.0),    # title / hook
    (FRAMES / "step-1.png", 1, 1.0),    # attack A
    (FRAMES / "step-2.png", 2, 1.0),    # promote
    (FRAMES / "step-3.png", 3, 1.0),    # attack B blocked
    (FRAMES / "step-4.png", 4, 0.35),   # real customer
    (FRAMES / "step-6.png", 4, 0.40),   # feedback loop
    (DECK / "slide-07.png", 4, 0.25),   # governance
    (FRAMES / "step-5.png", 5, 0.45),   # benchmark in the app
    (DECK / "slide-06.png", 5, 0.55),   # benchmark slide
    (DECK / "slide-05.png", 6, 0.55),   # how Meko is used
    (DECK / "slide-08.png", 6, 0.45),   # close
]


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def stamp(s):
    return (f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:"
            f"{s % 60:06.3f}").replace(".", ",")


def main():
    paras = [p.strip() for p in
             (ROOT / "docs" / "video-narration.txt").read_text().split("\n\n")
             if p.strip()]
    total_secs = duration(AUDIO)
    para_words = [len(p.split()) for p in paras]
    scale = total_secs / sum(para_words)

    # Paragraph start times, for captions.
    starts, t = [], 0.0
    for w in para_words:
        starts.append(t)
        t += w * scale

    lines = []
    for image, para, share in SEQUENCE:
        secs = para_words[para] * share * scale
        lines.append(f"file '{image}'")
        lines.append(f"duration {secs:.3f}")
    lines.append(f"file '{SEQUENCE[-1][0]}'")
    listing = VIDEO / "frames-v2.txt"
    listing.write_text("\n".join(lines) + "\n")

    # Sentence-level captions, timed by word share inside each paragraph.
    cues, n = [], 1
    for para, text in enumerate(paras):
        sentences = re.split(r"(?<=[.!?])\s+", text)
        at = starts[para]
        for sentence in sentences:
            secs = len(sentence.split()) * scale
            cues.append(f"{n}\n{stamp(at)} --> {stamp(at + secs)}\n{sentence}\n")
            at += secs
            n += 1
    srt = VIDEO / "captions-v2.srt"
    srt.write_text("\n".join(cues))

    style = ("FontName=DejaVu Sans,FontSize=10,Bold=1,"
             "PrimaryColour=&H00F2F4F7,BackColour=&HA0000000,"
             "BorderStyle=4,Outline=0,Shadow=0,MarginV=12,Alignment=2")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(listing), "-i", str(AUDIO),
        "-vf", (f"scale=1920:1080,format=yuv420p,fps=30,"
                f"subtitles={srt}:force_style='{style}'"),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k", "-shortest",
        "-movflags", "+faststart", str(OUT),
    ], check=True, capture_output=True)
    print(f"{OUT}  {duration(OUT):.1f}s  {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
