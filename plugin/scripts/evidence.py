#!/usr/bin/env python3
"""The evidence check: a Stop hook that blocks a result claim the session log does not back.

    python3 evidence.py hook --root <repo>    # Stop hook: the hook JSON on stdin

A claim is a sentence in the worker's final message (`last_assistant_message`, else the last assistant
text in `transcript_path`) with a result word: pass, passes, passed, passing, green, works, fixed or done.
A question is no claim, nor is a sentence with not, no, n't or never up to 3 words before the word. Text
in fenced blocks, `>` quote lines, double quotes and code spans is not read for claim words.

Each code span in a claim names a command. The hook reads the session log (`transcript_path`) once: each
Bash tool_use and its tool_result is a run; it failed when the result has is_error (exit code from its
`Exit code N` text). A span matches a run when both are equal after normalization: whitespace collapsed,
a leading `cd <dir> &&`, `rtk` or `rtk proxy` removed. A claim passes when at least one span ran and the
last run of each span that ran backs it: it passed, ran in the foreground, and no pipe, `||` or trailing
`; true` hid its exit code. A claim with "fixed" also needs a failed run of the span before that last run.
Else the hook prints {"decision": "block", "reason": ...} with one line per claim: the sentence and what
is missing. The reason asks the worker to repeat its whole final message, not only the blocked claim.

It blocks even when stop_hook_active is set, so one block cannot be ignored. The count of blocks in a
row is in .session/evidence/<session id>.json (git-ignored). After 3 in a row, the next failing stop is
not blocked: the hook prints {"systemMessage": ...}, a warning that names each claim it could not back,
and the count starts again. A stop that passes also starts it again.

No .kairyn/ under --root, or a log with no JSON row: no check. A hook never fails the turn: errors exit 0 with no output.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import atomic_write
from milestones import SESSION, session_dir

CLAIM = re.compile(r"\b(pass|passes|passed|passing|green|works|fixed|done)\b", re.I)
NEGATION = re.compile(r"\b(not|no|never)\b|n't\b", re.I)
SPAN = re.compile(r"`([^`\n]+)`")
FENCE = re.compile(r"^\s*(```|~~~).*?^\s*\1[^\n]*$", re.S | re.M)
QUOTED = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


class Claim(NamedTuple):
    sentence: str
    commands: list


class Run(NamedTuple):
    command: str
    failed: bool
    status: int
    background: bool


def _is_claim(plain: str) -> bool:
    if plain.rstrip().endswith("?"):
        return False
    for match in CLAIM.finditer(plain):
        before = plain[:match.start()].split()[-3:]
        if not any(NEGATION.search(word) for word in before):
            return True
    return False


def claims(text: str) -> list:
    """The claims in a message, each with the commands its code spans name."""
    text = FENCE.sub("", text or "")
    found = []
    for line in text.splitlines():
        if line.lstrip().startswith(">"):
            continue
        spans = []
        masked = SPAN.sub(lambda m: spans.append(m.group(1)) or f"\0{len(spans) - 1}\0", line)
        for part in SENTENCE_END.split(masked):
            plain = QUOTED.sub("", re.sub(r"\0\d+\0", " ", part)).strip()
            if plain and _is_claim(plain):
                commands = [spans[int(i)] for i in re.findall(r"\0(\d+)\0", part)]
                sentence = re.sub(r"\0(\d+)\0", lambda m: f"`{spans[int(m.group(1))]}`", part).strip()
                found.append(Claim(sentence, commands))
    return found


CD = re.compile(r"^cd\s+\S+\s*&&\s*")
RTK = re.compile(r"^rtk\s+(proxy\s+)?")
QUOTES = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
MASK = re.compile(r"\||;\s*(true|:)\s*$")


def normalize(command: str) -> str:
    """The command with whitespace collapsed and a leading `cd <dir> &&`, `rtk` or `rtk proxy` removed."""
    command = " ".join(command.split())
    while True:
        bare = RTK.sub("", CD.sub("", command))
        if bare == command:
            return command
        command = bare


def masked(command: str) -> bool:
    """True when a pipe, `||` or a trailing `; true` hides the command's own exit code."""
    return bool(MASK.search(QUOTES.sub("", command.strip())))


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content
                         if isinstance(part, dict) and part.get("type") == "text")
    return ""


def read_log(path: str):
    """(runs in log order, the last assistant text, the count of JSON rows read) from a session log."""
    uses, results, last = {}, {}, ""
    order, rows = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            has_tool = '"tool_use"' in line or '"tool_result"' in line
            if not has_tool and '"assistant"' not in line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            rows += 1
            message = row.get("message") if isinstance(row, dict) else None
            if not isinstance(message, dict):
                continue
            content = message.get("content")
            if row.get("type") == "assistant":
                text = _text(content)
                if text.strip():
                    last = text
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "tool_use" and part.get("name") == "Bash":
                    tool_input = part.get("input") or {}
                    uses[part.get("id")] = tool_input
                    order.append(part.get("id"))
                elif part.get("type") == "tool_result":
                    results[part.get("tool_use_id")] = part
    runs = []
    for tid in order:
        tool_input, result = uses[tid], results.get(tid)
        if result is None:
            continue
        failed = bool(result.get("is_error"))
        code = re.match(r"Exit code (\d+)", _text(result.get("content")).lstrip())
        runs.append(Run(str(tool_input.get("command") or ""), failed, int(code.group(1)) if code else int(failed),
                        bool(tool_input.get("run_in_background"))))
    return runs, last, rows


def problem(claim: Claim, runs: list):
    """What a claim is missing, or None when the log backs it."""
    if not claim.commands:
        return "names no command: put the command that shows it in backticks"
    matches = {c: [r for r in runs if normalize(r.command) == normalize(c)] for c in claim.commands}
    if not any(matches.values()):
        names = ", ".join(f"`{c}`" for c in claim.commands)
        return f"{names} did not run in this session: run it, then claim the result"
    fixed = bool(re.search(r"\bfixed\b", SPAN.sub(" ", claim.sentence), re.I))
    missing = []
    for command, found in matches.items():
        if not found:
            continue
        last = found[-1]
        if last.background:
            missing.append(f"`{command}` ran in the background, so the log has no exit code: run it in the foreground")
        elif masked(last.command):
            missing.append(f"the last run of `{command}` pipes or masks its exit code: run it with no pipe, "
                           "`||` or `; true`")
        elif last.failed:
            missing.append(f"the last run of `{command}` failed (exit {last.status}): fix it and run it again")
        elif fixed and not any(r.failed and not r.background for r in found[:-1]):
            missing.append(f"`{command}` has no failed run before its last, passing run: a fixed claim needs "
                           "the failing case before and after")
    return "; ".join(missing) or None


def check(message: str, log: str) -> list:
    """One line per claim the log does not back. A log with no JSON row backs nothing and blocks nothing."""
    runs, last, rows = read_log(log)
    lines = []
    if not rows:
        return lines
    for claim in claims(message if message is not None else last):
        missing = problem(claim, runs)
        if missing:
            lines.append(f"- \"{claim.sentence}\": {missing}")
    return lines


HEAD = ("The evidence check blocked a result claim. Each claim must name the command that shows it, "
        "and that command must have run in this session with a result that backs the claim. "
        "Fix each line below, then repeat your whole final message, with the command added to each claim, "
        "not only the blocked claim: the reader sees only your last message.")


MAX_BLOCKS = 3
WARNING = "The evidence check blocked {n} times in a row and lets this stop through. It could not back:"


def count_file(root: Path, session: str):
    return root / SESSION / "evidence" / f"{session}.json" if re.fullmatch(r"[\w-]+", session) else None


def hook(root: Path, raw: str):
    """The hook output for one Stop event, or None."""
    if not (root / ".kairyn").is_dir():
        return None
    event = json.loads(raw)
    log = event.get("transcript_path") or ""
    if not Path(log).is_file():
        return None
    lines = check(event.get("last_assistant_message"), log)
    path = count_file(root, str(event.get("session_id") or ""))
    try:
        blocks = int(json.loads(path.read_text(encoding="utf-8")).get("blocks", 0)) if path else 0
    except (OSError, ValueError, AttributeError):
        blocks = 0
    capped = bool(lines) and blocks >= MAX_BLOCKS
    if path:
        if lines and not capped:
            session_dir(root / SESSION)
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write.write_text(path, json.dumps({"blocks": blocks + 1}) + "\n")
        elif path.is_file():
            path.unlink()
    if not lines:
        return None
    if capped:
        return json.dumps({"systemMessage": "\n".join([WARNING.format(n=blocks), *lines])})
    return json.dumps({"decision": "block", "reason": "\n".join([HEAD, *lines])})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("hook").add_argument("--root", type=Path, default=Path("."))
    args = ap.parse_args(argv)
    try:
        out = hook(args.root, sys.stdin.read())
    except Exception as err:  # a hook never fails the user's turn
        print(f"evidence: {err}", file=sys.stderr)
        return 0
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
