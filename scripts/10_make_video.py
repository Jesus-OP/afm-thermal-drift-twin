"""Assemble the narrated video from the slide PNGs and the voice-over (needs ffmpeg/ffprobe on PATH).

Two ways to provide the audio (e.g. generated with ElevenLabs from docs/video/):

  1) one file per slide, docs/video/segments/01.txt -> 01.mp3, ... 09.mp3 (most robust):
       python scripts/10_make_video.py --segments-dir path/to/mp3s
     A 1-second pause is inserted between slides.

  2) one file for the whole narration (docs/video/narration_elevenlabs.txt, which contains
     <break time="1.0s" /> between slides):
       python scripts/10_make_video.py --audio narration.mp3
     Slide changes are placed at the 8 longest pauses found by ffmpeg's silencedetect.

Output: docs/video/afm_thermal_drift_twin.mp4 (1920x1080, 30 fps, H.264 + AAC).
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VID = ROOT / "docs" / "video"
SLIDES = sorted((VID / "slides").glob("slide_*.png"))
LEAD, TAIL, GAP, EARLY = 0.5, 1.5, 1.0, 0.15   # s: silence before, after, between slides; switch slightly early


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def audio_from_segments(seg_dir, out_wav):
    files = sorted(p for p in Path(seg_dir).iterdir() if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg"))
    if len(files) != len(SLIDES):
        raise SystemExit(f"found {len(files)} audio files but {len(SLIDES)} slides")
    durs = [duration(f) for f in files]
    args, chains = [], []
    for i, f in enumerate(files):
        args += ["-i", str(f)]
        pad = GAP if i < len(files) - 1 else TAIL
        chains.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={pad}[a{i}]")
    graph = ";".join(chains) + ";" + "".join(f"[a{i}]" for i in range(len(files))) + \
        f"concat=n={len(files)}:v=0:a=1,adelay={int(LEAD * 1000)}[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", graph, "-map", "[out]", str(out_wav)],
                   check=True)
    starts, t = [], LEAD
    for d in durs:
        starts.append(t); t += d + GAP
    return starts, durs


def audio_from_single(path, out_wav):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-af",
                    f"aresample=44100,aformat=channel_layouts=mono,adelay={int(LEAD * 1000)},apad=pad_dur={TAIL}",
                    str(out_wav)], check=True)
    log = subprocess.run(["ffmpeg", "-i", str(out_wav), "-af", "silencedetect=noise=-38dB:d=0.55", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s0 = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    s1 = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    total = duration(out_wav)
    gaps = [(b - a, a, b) for a, b in zip(s0, s1) if a > LEAD + 0.3 and b < total - TAIL - 0.3]
    need = len(SLIDES) - 1
    if len(gaps) < need:
        raise SystemExit(f"only {len(gaps)} pauses detected, need {need}: generate one file per slide instead")
    chosen = sorted(sorted(gaps, reverse=True)[:need], key=lambda g: g[1])
    starts = [LEAD] + [g[2] for g in chosen]
    return starts, None


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--segments-dir")
    g.add_argument("--audio")
    ap.add_argument("--out", default=str(VID / "afm_thermal_drift_twin.mp4"))
    a = ap.parse_args()
    if not SLIDES:
        raise SystemExit("no slides: run scripts/09_video_slides.py first")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "voice.wav"
        starts, _ = audio_from_segments(a.segments_dir, wav) if a.segments_dir else audio_from_single(a.audio, wav)
        total = duration(wav)
        cuts = [0.0] + [max(0.0, s - EARLY) for s in starts[1:]] + [total]
        lst = Path(tmp) / "slides.txt"
        with open(lst, "w") as f:
            for p, t0, t1 in zip(SLIDES, cuts[:-1], cuts[1:]):
                extra = 1.0 if p == SLIDES[-1] else 0.0      # concat drops the last frame's time
                f.write(f"file '{p.as_posix()}'\nduration {t1 - t0 + extra:.3f}\n")
            f.write(f"file '{SLIDES[-1].as_posix()}'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                        "-c:v", "libx264", "-r", "30", "-pix_fmt", "yuv420p", "-tune", "stillimage",
                        "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", a.out], check=True)
    print(f"wrote {a.out}: {total:.1f} s ({int(total // 60)}:{total % 60:04.1f})")
    for i, (t0, t1) in enumerate(zip(cuts[:-1], cuts[1:]), 1):
        print(f"  slide {i}: {t0:6.1f} - {t1:6.1f} s")
    if total > 140:
        print("WARNING: longer than 2:20; raise the ElevenLabs speed slightly (e.g. 1.05-1.1)")


if __name__ == "__main__":
    main()
