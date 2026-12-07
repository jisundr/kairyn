#!/usr/bin/env python3
"""The vague-criteria check: an acceptance criterion with a vague word and no number, limit or unit fails.

    python3 criteria.py check <REQUIREMENTS.md>...   # FAIL lines, exit 1; else nothing, exit 0
    python3 criteria.py hook --root <repo>           # Stop hook: the hook JSON on stdin

A criterion is a `- ` item under `## Acceptance criteria`, up to the next `## ` or `Approval:` line;
criteria are numbered from 1. Code spans and references such as `(R1)` or `(R1, A2)` are not read.
A vague word is fast, quick, easy, simple, intuitive, user-friendly, seamless, robust, efficient or
flexible, or its -er, -est or -ly form (faster, quickly, easily, simply, ...): a whole word, in any case.
A criterion passes when it also has a digit, a number word one to ten, a limit (at most, under, within,
...) or a unit (ms, seconds, %, MB, steps, ...). A bare `s` is no unit: "it's" would pass. Each distinct
vague word in a failing criterion prints:

    FAIL: <path>: criterion <n>: "<criterion text>": vague word "<word>" with no number, limit or unit

afk.py readiness calls problems() and blocks the run. The hook checks each docs/tasks/*/REQUIREMENTS.md
with `Approval: pending` and prints {"decision": "block", "reason": ...} with the FAIL lines, so the owner
never approves a failing criterion. It does not block when stop_hook_active is set, so it blocks at most
once in a row, and it never fails the turn: errors exit 0.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VAGUE = re.compile(r"(?<![\w-])(fast(?:er|est)?|quick(?:er|est|ly)?|eas(?:y|ier|iest|ily)"
                   r"|simpl(?:e|er|est|y)|intuitive(?:ly)?|user[- ]friendly|seamless(?:ly)?|robust(?:ly)?"
                   r"|efficient(?:ly)?|flexib(?:le|ly))(?![\w-])", re.I)
NUMBER = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\b", re.I)
LIMIT = re.compile(r"\b(?:at most|at least|no more than|less than|fewer than|more than|under|below|over|above"
                   r"|within|up to)\b", re.I)
UNIT = re.compile(r"%|\b(?:ms|sec|seconds?|minutes?|hours?|kb|mb|gb|steps?|clicks?|lines?|tokens?)\b", re.I)
CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")
REFS = re.compile(r"\(\s*[RADKQ]\d+(?:\s*,\s*[RADKQ]\d+)*\s*\)")
SECTION = re.compile(r"^## Acceptance criteria[ \t]*$(.*?)(?=^## |^Approval:|\Z)", re.M | re.S)
ITEM = re.compile(r"^- (?:\[[ xX]\] )?(.*)$")
PENDING = re.compile(r"^Approval: pending\s*$", re.M)


def criteria(text: str) -> list:
    """Each criterion under `## Acceptance criteria`, its checkbox cut; a continuation line joins its item."""
    section = SECTION.search(text)
    items: list = []
    for line in (section.group(1) if section else "").splitlines():
        m = ITEM.match(line)
        if m:
            items.append(m.group(1).strip())
        elif items and line.startswith((" ", "\t")) and line.strip():
            items[-1] += " " + line.strip()
    return items


def vague_words(criterion: str) -> list:
    """The distinct vague words of a criterion that has no number, limit or unit, in text order."""
    plain = REFS.sub(" ", CODE.sub(" ", criterion))
    if NUMBER.search(plain) or LIMIT.search(plain) or UNIT.search(plain):
        return []
    seen: dict = {}
    for m in VAGUE.finditer(plain):
        seen.setdefault(m.group(1).lower(), m.group(1))
    return list(seen.values())


def problems(text: str, path: str) -> list:
    return [f'FAIL: {path}: criterion {n}: "{c}": vague word "{w}" with no number, limit or unit'
            for n, c in enumerate(criteria(text), 1) for w in vague_words(c)]


def pending_problems(root: Path) -> list:
    out: list = []
    for path in sorted((root / "docs" / "tasks").glob("*/REQUIREMENTS.md")):
        text = path.read_text(encoding="utf-8")
        if PENDING.search(text):
            out += problems(text, str(path.relative_to(root)))
    return out


def hook(root: Path, raw: str) -> int:
    try:
        event = json.loads(raw)
        if not isinstance(event, dict) or event.get("stop_hook_active"):
            return 0
        found = pending_problems(root)
        if found:
            reason = ("Acceptance criteria with a vague word need a number, limit or unit, for example "
                      "`under 2 s` or `at most 3 steps`. Fix each criterion in REQUIREMENTS.md before you "
                      "ask for approval:\n" + "\n".join(found))
            print(json.dumps({"decision": "block", "reason": reason}))
    except Exception as err:  # a hook never fails the user's turn
        print(f"criteria: {err}", file=sys.stderr)
    return 0


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("files", nargs="+", type=Path)
    sub.add_parser("hook").add_argument("--root", type=Path, default=Path("."))
    a = ap.parse_args(argv)
    if a.cmd == "hook":
        return hook(a.root.resolve(), sys.stdin.read())
    found: list = []
    for path in a.files:
        found += problems(path.read_text(encoding="utf-8"), str(path))
    if found:
        print("\n".join(found))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
