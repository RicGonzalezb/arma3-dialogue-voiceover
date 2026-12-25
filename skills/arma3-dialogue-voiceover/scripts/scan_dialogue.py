#!/usr/bin/env python3
"""Locate dialogue cues in editable Arma 3 source."""

import argparse
import json
from pathlib import Path
import re
import sys


COMMANDS = set("""
    sidechat groupchat globalchat vehiclechat commandchat directsay customchat
    sideradio groupradio globalradio vehicleradio customradio kbtell
    bis_fnc_showsubtitle bis_fnc_exp_camp_playsubtitles
""".split())
COMMAND_HINT = re.compile(r"\b(?:" + "|".join(sorted(COMMANDS)) + r")\b", re.IGNORECASE)
TOKENS = re.compile(
    r'(?P<comment>//[^\r\n]*|/\*.*?\*/)|'
    r'(?P<string>"(?:""|[^"])*"|\'(?:\'\'|[^\'])*\')|'
    r'(?P<word>[A-Za-z_]\w*)|(?P<symbol>\S)',
    re.DOTALL,
)


def tokens(text):
    return [match for match in TOKENS.finditer(text) if match.lastgroup != "comment"]


def unquote(value):
    quote = value[0]
    return value[1:-1].replace(quote * 2, quote)


def sqf_cues(text, first_line):
    parts = tokens(text)
    for index, command in enumerate(parts):
        name = command[0].lower()
        if command.lastgroup != "word" or name not in COMMANDS:
            continue
        previous = parts[index - 1] if index else None
        following = parts[index + 1] if index + 1 < len(parts) else None
        call = name.startswith("bis_fnc_")
        literal = (
            not call and following is not None and following.lastgroup == "string"
            and (index + 2 == len(parts) or parts[index + 2][0] in {";", "}", ")", "]", ","})
        )
        left = max(text.rfind("\n", 0, command.start()), text.rfind(";", 0, command.start())) + 1
        right = re.search(r"[;\r\n]", text[command.end():])
        end = command.end() + right.start() if right else len(text)
        yield {
            "line": first_line + text.count("\n", 0, command.start()),
            "command": name,
            "speaker": previous[0] if not call and previous and previous.lastgroup == "word" else None,
            "text": unquote(following[0]) if literal else None,
            "source_excerpt": text[left:end].strip(),
        }


def scan(root):
    cues, skipped = [], []
    files = sorted(root.rglob("*")) if root.is_dir() else [root]
    for path in files:
        suffix = path.suffix.lower()
        if suffix not in {".sqf", ".sqm"} or not path.is_file():
            continue
        label = path.relative_to(root).as_posix() if root.is_dir() else path.name
        try:
            text = path.read_text(encoding="utf-8-sig")
            if "\x00" in text:
                raise ValueError("binary or unsupported text encoding")
        except (OSError, ValueError) as error:
            skipped.append({"file": label, "reason": str(error)})
            continue
        if suffix == ".sqf":
            found = sqf_cues(text, 1)
        else:
            found = (
                cue
                for token in tokens(text)
                if token.lastgroup == "string" and COMMAND_HINT.search(token[0])
                for cue in sqf_cues(unquote(token[0]), 1 + text.count("\n", 0, token.start()))
            )
        cues.extend({"file": label, **cue} for cue in found)
    return {"cues": cues, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    if not args.source.exists():
        parser.error("source does not exist")
    json.dump(scan(args.source), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
