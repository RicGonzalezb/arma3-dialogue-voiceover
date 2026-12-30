#!/usr/bin/env python3
"""Flag slow speech and long pauses in finished Arma voice clips."""

import argparse
import json
from pathlib import Path
import re
import subprocess


SILENCE_EVENT = re.compile(r"silence_(start|end):\s*([-+\deE.]+)")
WORD = re.compile(r"\b\w+(?:['’´]\w+)*\b")


def summarize(spoken, duration, silence, minimum_wpm=130, pause_limit=1.2, tail_limit=0.55):
    """Measure observed pace using low-level intervals as a proxy for pauses."""
    words = len(WORD.findall(spoken))
    active = duration - sum(end - start for start, end in silence)
    rate = 60 * words / duration
    active_rate = 60 * words / active if active > 0.05 else None
    longest_pause = max((end - start for start, end in silence
                         if start > 0.10 and end < duration - 0.10), default=0)
    tail = max((end - start for start, end in silence
                if end >= duration - 0.08), default=0)
    findings = []
    if active_rate is None:
        findings.append("no sustained speech detected")
    elif words >= 3 and active_rate < minimum_wpm:
        findings.append("slow articulation")
    if longest_pause >= pause_limit:
        findings.append("long internal pause")
    if tail >= tail_limit:
        findings.append("long trailing silence")
    return {
        "words": words, "seconds": round(duration, 3),
        "wpm": round(rate, 1),
        "active_wpm": round(active_rate, 1) if active_rate is not None else None,
        "silence": [[round(start, 3), round(end, 3)] for start, end in silence],
        "findings": findings,
    }


def inspect_audio(path, ffmpeg, ffprobe, silence_db):
    duration = float(subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], text=True,
    ).strip())
    if duration <= 0:
        raise ValueError("invalid audio duration")
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
         "-af", f"silencedetect=n={silence_db}dB:d=0.32", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    gaps = []
    start = None
    for event, value in SILENCE_EVENT.findall(result.stderr):
        point = min(duration, max(0, float(value)))
        if event == "start":
            start = point
        elif start is not None:
            if point > start:
                gaps.append((start, point))
            start = None
    if start is not None and start < duration:
        gaps.append((start, duration))
    return duration, gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("manifest", type=Path, help="cue manifest or delivery report")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    parser.add_argument("--minimum-wpm", type=float, default=130)
    parser.add_argument("--pause-limit", type=float, default=1.2)
    parser.add_argument("--tail-limit", type=float, default=0.55)
    parser.add_argument("--silence-db", type=float, default=-40)
    args = parser.parse_args()
    if not args.mission.is_dir() or min(args.minimum_wpm, args.pause_limit, args.tail_limit) <= 0:
        parser.error("use an existing mission folder and positive thresholds")
    try:
        source = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    voiced = source.get("voiced") if isinstance(source, dict) else source
    if not isinstance(voiced, list) or not all(isinstance(cue, dict) for cue in voiced):
        parser.error("expected a cue array or a delivery report with a voiced array")
    findings = []
    for cue in voiced:
        if cue.get("status", "voiced") != "voiced":
            continue
        asset = cue.get("audio", "")
        spoken = cue.get("spoken_text", cue.get("text"))
        entry = {"id": cue.get("id"), "speaker": cue.get("speaker"), "file": asset}
        try:
            if not isinstance(spoken, str) or not WORD.search(spoken):
                raise ValueError("missing spoken text")
            if not isinstance(asset, str):
                raise ValueError("expected a mission-relative OGG file")
            path = args.mission / asset.replace("\\", "/")
            if path.suffix.lower() != ".ogg" or not path.resolve().is_relative_to(args.mission.resolve()):
                raise ValueError("expected a mission-relative OGG file")
            duration, gaps = inspect_audio(path, args.ffmpeg, args.ffprobe, args.silence_db)
            entry.update(summarize(spoken, duration, gaps, args.minimum_wpm, args.pause_limit, args.tail_limit))
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            entry["findings"] = [str(error)]
        findings.append(entry)
    if not findings:
        parser.error("no voiced cues found")
    print(json.dumps({"tracks": findings}, indent=2))
    return int(any(entry["findings"] for entry in findings))


if __name__ == "__main__":
    raise SystemExit(main())
