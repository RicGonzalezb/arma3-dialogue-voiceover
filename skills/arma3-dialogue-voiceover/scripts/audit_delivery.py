#!/usr/bin/env python3
"""Report caption-only cues and validate planned voice files before packing."""

import argparse
import json
from pathlib import Path


def report_delivery(mission, cues, require_lips=False):
    """Return a report for a cue manifest relative to an editable mission."""
    result = {"voiced": [], "caption_only": [], "excluded": [], "errors": []}
    seen = set()
    for cue in cues:
        cue_id = str(cue.get("id", "")).strip()
        entry = {"id": cue_id, "speaker": cue.get("speaker"), "text": cue.get("text")}
        status = cue.get("status")
        if not cue_id or cue_id in seen:
            result["errors"].append({**entry, "error": "missing or duplicate cue ID"})
            continue
        seen.add(cue_id)
        if status == "needs-repair":
            reason = cue.get("reason", "").strip()
            message = f"replacement or repair required: {reason}" if reason else "replacement or repair required"
            result["errors"].append({**entry, "error": message})
            continue
        if status in {"caption-only", "excluded"}:
            reason = cue.get("reason", "").strip()
            if reason:
                result[status.replace("-", "_")].append({**entry, "reason": reason})
            else:
                result["errors"].append({**entry, "error": f"{status} cue has no reason"})
            continue
        if status != "voiced":
            result["errors"].append({**entry, "error": f"unknown or unresolved status: {status}"})
            continue
        optional_text = {key: cue[key] for key in ("original_text", "spoken_text") if key in cue}
        invalid = next((key for key, value in optional_text.items()
                        if not isinstance(value, str) or not value.strip()), None)
        if invalid:
            result["errors"].append({**entry, "error": f"{invalid} must be a non-empty string"})
            continue
        entry.update(optional_text)
        asset = cue.get("audio", "").replace("\\", "/")
        audio = mission / asset
        if Path(asset).is_absolute() or not audio.resolve().is_relative_to(mission.resolve()) or audio.suffix.lower() != ".ogg":
            result["errors"].append({**entry, "error": "expected a mission-relative OGG path"})
        elif not audio.is_file() or audio.stat().st_size == 0:
            result["errors"].append({**entry, "error": f"missing OGG: {asset}"})
        elif require_lips and (not audio.with_suffix(".lip").is_file() or audio.with_suffix(".lip").stat().st_size == 0):
            result["errors"].append({**entry, "error": f"missing LIP: {audio.with_suffix('.lip').name}"})
        else:
            result["voiced"].append({**entry, "audio": asset})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("manifest", type=Path, help="JSON array with id, speaker, text, status, audio or reason")
    parser.add_argument("--require-lips", action="store_true")
    parser.add_argument("--require-complete", action="store_true", help="fail if any in-scope cue is caption-only")
    args = parser.parse_args()
    cues = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(cues, list) or not cues or not args.mission.is_dir():
        parser.error("mission must exist and manifest must contain a non-empty cue array")
    report = report_delivery(args.mission, cues, args.require_lips)
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return int(bool(report["errors"] or (args.require_complete and report["caption_only"])))


if __name__ == "__main__":
    raise SystemExit(main())
