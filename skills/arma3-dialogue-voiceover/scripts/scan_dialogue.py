#!/usr/bin/env python3
"""Locate dialogue cues in editable Arma 3 source."""

import argparse
import json
from pathlib import Path
import re
import sys


COMMANDS = set("""
    sidechat groupchat globalchat vehiclechat commandchat directsay customchat systemchat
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


def subtitle_arguments(parts, function_index):
    """Find the two expressions of an inline showSubtitle array."""
    if function_index < 2 or parts[function_index - 1][0].lower() not in {"spawn", "call"}:
        return None
    end = function_index - 2
    while end >= 0 and parts[end][0] == ")":
        end -= 1
    if end < 0 or parts[end][0] != "]":
        return None
    depth = 1
    separator = None
    for start in range(end - 1, -1, -1):
        value = parts[start][0]
        if value in {"]", ")", "}"}:
            depth += 1
        elif value in {"[", "(", "{"}:
            depth -= 1
            if depth == 0:
                opening = start - (function_index - 2 - end)
                if (value == "[" and opening >= 0 and separator is not None
                        and all(part[0] == "(" for part in parts[opening:start])):
                    return opening, parts[start + 1:separator], parts[separator + 1:end]
                return None
        elif value == "," and depth == 1:
            if separator is not None:
                return None
            separator = start
    return None


def string_argument(parts):
    return unquote(parts[0][0]) if len(parts) == 1 and parts[0].lastgroup == "string" else None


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
        speaker = (previous[0] if not call and name != "systemchat" and previous
                   and previous.lastgroup == "word" else None)
        spoken_text = unquote(following[0]) if literal else None
        if name == "bis_fnc_showsubtitle":
            arguments = subtitle_arguments(parts, index)
            if arguments is not None:
                opening, display_name, subtitle = arguments
                left = min(left, parts[opening].start())
                speaker = string_argument(display_name)
                spoken_text = string_argument(subtitle)
        right = re.search(r"[;\r\n]", text[command.end():])
        end = command.end() + right.start() if right else len(text)
        yield {
            "line": first_line + text.count("\n", 0, command.start()),
            "command": name,
            "speaker": speaker,
            "text": spoken_text,
            "source_excerpt": text[left:end].strip(),
        }


def bikb_cues(text):
    """Read literal subtitle and audio references in conversation definitions."""
    parts = tokens(text)
    scopes = []
    for index, token in enumerate(parts):
        value = token[0].lower()
        if value == "{":
            head = parts[index - 2:index]
            name = head[1][0] if len(head) == 2 and head[0][0].lower() == "class" else None
            if name and scopes and scopes[-1][0] == "sentences":
                scopes.append((name.lower(), {"line": 1 + text.count("\n", 0, head[0].start()),
                                              "command": "sentence", "speaker": None,
                                              "sentence": name, "text": None, "audio": []}))
            else:
                scopes.append((name.lower() if name else None, None))
        elif value == "}" and scopes:
            _, record = scopes.pop()
            if record is not None:
                yield record
        elif scopes and scopes[-1][1] is not None:
            record = scopes[-1][1]
            if value == "text" and index + 2 < len(parts):
                equal, literal = parts[index + 1:index + 3]
                if equal[0] == "=" and literal.lastgroup == "string":
                    record["text"] = unquote(literal[0])
            elif value == "speech" and [p[0] for p in parts[index + 1:index + 5]] == ["[", "]", "=", "{"]:
                for element in parts[index + 5:]:
                    if element[0] == "}":
                        break
                    if element.lastgroup == "string":
                        record["audio"].append(unquote(element[0]))


def scan(root):
    cues, skipped = [], []
    files = sorted(root.rglob("*")) if root.is_dir() else [root]
    for path in files:
        suffix = path.suffix.lower()
        if suffix not in {".sqf", ".sqm", ".bikb"} or not path.is_file():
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
        elif suffix == ".bikb":
            found = bikb_cues(text)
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
