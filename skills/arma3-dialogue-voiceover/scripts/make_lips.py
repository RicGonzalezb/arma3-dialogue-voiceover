#!/usr/bin/env python3
"""Render Arma .lip sidecars from final game audio using Rhubarb mouth cues."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor


# Approximation between Rhubarb mouth shapes and Arma's eight visemes.
VISEMES = {"A": 4, "B": 7, "C": 2, "D": 1, "E": 5, "F": 5, "G": 6, "H": 2, "X": 0}


def to_lip(cues, duration):
    frames = {0: 0}
    for cue in cues:
        tick = round(float(cue["start"]) / 0.04) * 40
        if 0 < tick < duration:
            frames[tick] = VISEMES[cue["value"]]
    events = []
    for stamp, value in sorted(frames.items()):
        if not events or events[-1][1] != value:
            events.append((stamp, value))
    if not any(value > 0 for _, value in events):
        raise ValueError("no mouth movement found")
    events.append((duration, -1))
    return "frame = 0.040\n" + "".join(f"{stamp / 1000:.3f}, {value}\n" for stamp, value in events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("voice", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--rhubarb", required=True)
    parser.add_argument("--recognizer", choices=("pocketSphinx", "phonetic"), default="pocketSphinx")
    args = parser.parse_args()
    clips = sorted(args.voice.glob("*.ogg"))
    if not clips:
        parser.error("no OGG files found")
    args.output.mkdir(parents=True, exist_ok=True)

    def build(clip):
        with tempfile.TemporaryDirectory() as directory:
            wav = Path(directory) / "cue.wav"
            cues = Path(directory) / "cues.json"
            subprocess.run(
                [args.ffmpeg, "-v", "error", "-i", str(clip), "-ac", "1", "-ar", "44100",
                 "-c:a", "pcm_s16le", str(wav)], check=True,
            )
            subprocess.run(
                [args.rhubarb, "-q", "--threads", "1", "-r", args.recognizer,
                 "-f", "json", "-o", str(cues), str(wav)], check=True,
            )
            with wave.open(str(wav)) as pcm:
                duration = round(1000 * pcm.getnframes() / pcm.getframerate())
            return clip.stem, to_lip(json.loads(cues.read_text(encoding="utf-8-sig"))["mouthCues"], duration)

    with ThreadPoolExecutor(max_workers=4) as executor:
        completed = list(executor.map(build, clips))
    for name, lip in completed:
        (args.output / f"{name}.lip").write_text(lip, encoding="ascii")
    print(f"Generated {len(completed)} lip sidecars.")


if __name__ == "__main__":
    main()
