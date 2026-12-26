#!/usr/bin/env python3
"""Measure exported dialogue against a listening-test reference."""

import argparse
import json
from pathlib import Path
import re
import subprocess


def measure(path, ffmpeg):
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
         "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    summary = result.stderr.rsplit("Summary:", 1)[-1]
    loudness = re.search(r"(?m)^\s*I:\s*(-?[\d.]+)\s+LUFS", summary)
    peak = re.search(r"(?m)^\s*Peak:\s*(-?[\d.]+)\s+dBFS", summary)
    if not (loudness and peak):
        raise ValueError("no usable loudness or decoded true peak")
    return float(loudness[1]), float(peak[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    reference = parser.add_mutually_exclusive_group(required=True)
    reference.add_argument("--reference", type=Path, help="Clip accepted in an in-game test")
    reference.add_argument("--reference-lufs", type=float, help="Previously measured accepted clip")
    parser.add_argument("--gain", type=float, default=1.5)
    parser.add_argument("--tolerance", type=float, default=2.0)
    parser.add_argument("--minimum-lufs", type=float, help="Hard floor for ordinary dialogue")
    parser.add_argument("--allow-quiet", action="append", default=[], metavar="FILE",
                        help="Explicitly directed quiet clip, relative to the source directory; repeat as needed")
    parser.add_argument("--peak-ceiling", type=float, default=-1.0)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if args.tolerance < 0 or not args.source.exists():
        parser.error("source must exist and tolerance must be non-negative")
    base = measure(args.reference, args.ffmpeg)[0] if args.reference else args.reference_lufs
    target = base + args.gain
    files = [args.source] if args.source.is_file() else sorted(
        path for path in args.source.rglob("*") if path.suffix.lower() in {".ogg", ".wav"}
    )
    if not files:
        parser.error("no dialogue files found")
    root = args.source if args.source.is_dir() else args.source.parent
    quiet = set(args.allow_quiet)
    missing = quiet - {path.relative_to(root).as_posix() for path in files}
    if missing:
        parser.error("quiet exceptions not found: " + ", ".join(sorted(missing)))
    tracks = []
    failed = False
    for path in files:
        try:
            level, peak = measure(path, args.ffmpeg)
            findings = []
            quiet_allowed = path.relative_to(root).as_posix() in quiet
            if level > target + args.tolerance or (not quiet_allowed and level < target - args.tolerance):
                findings.append("outside loudness tolerance")
            if not quiet_allowed and args.minimum_lufs is not None and level < args.minimum_lufs:
                findings.append("below ordinary dialogue floor")
            if peak > args.peak_ceiling:
                findings.append("above decoded true-peak ceiling")
            if level <= -70:
                findings.append("silence or too short to measure")
            tracks.append({"file": str(path), "lufs": level, "true_peak_dbfs": peak, "findings": findings})
            failed |= bool(findings)
        except (ValueError, subprocess.CalledProcessError) as error:
            tracks.append({"file": str(path), "findings": [str(error)]})
            failed = True
    print(json.dumps({"reference_lufs": base, "target_lufs": target, "tracks": tracks}, indent=2))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
