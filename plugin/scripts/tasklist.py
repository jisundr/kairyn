#!/usr/bin/env python3
"""The open kairyn task as items for Claude Code's task list, and the hook that keeps the list up to date.

    python3 tasklist.py hook --root <repo>    # Stop hook: the hook JSON on stdin

`items` works out the list from the task files: one item per stage of the open task with the latest
`updated` (an open task has a STATE.md whose status is not done). Each item has a key, a subject that
starts with `kairyn `, a status (pending, in_progress, completed) and the keys it is blocked by.

`hook` compares the items with the ones it last gave this session (.session/tasklist/<session id>.json).
When they differ, it prints {"decision": "block", "reason": ...}: Claude makes the task calls in the
reason, then ends its turn. A new or cleared session has no record, so it gets the whole list. No block:
no .kairyn/, CLAUDE_CODE_ENABLE_TODO_TOOLS is not 1 (the task tools are off), KAIRYN_MILESTONES=off
(afk.py sessions), stop_hook_active, or the same items. A hook never fails the turn: errors exit 0.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import atomic_write
from milestones import SESSION, session_dir

TASKS = Path("docs") / "tasks"
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
STATUS = {"done": "completed", "in-progress": "in_progress"}


def front(text: str) -> dict:
    """Top-level `key: value` lines of the front matter, and `stages` as an ordered dict."""
    m = FRONT.match(text)
    if not m:
        return {}
    out, nested = {}, None
    for line in m.group(1).splitlines():
        line = re.sub(r"\s+#.*$", "", line)
        if not line.strip():
            continue
        key, sep, value = line.strip().partition(":")
        if not sep:
            continue
        if line[0].isspace():
            if nested is not None:
                nested[key.strip()] = value.strip()
            continue
        value = value.strip().strip("\"'")
        nested = {} if not value else None
        out[key.strip()] = nested if nested is not None else value
    return out


def task_states(root: Path) -> list:
    """(folder, front matter) of each open task, newest `updated` first."""
    found = []
    for path in sorted((root / TASKS).glob("*/STATE.md")):
        try:
            meta = front(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            continue
        if meta and meta.get("status") != "done":
            found.append((path.parent, meta))
    return sorted(found, key=lambda f: str(f[1].get("updated", "")), reverse=True)


def open_task(root: Path) -> Path | None:
    states = task_states(root)
    return states[0][0] if states else None


def items(root: Path) -> list:
    states = task_states(root)
    if not states:
        return []
    _, meta = states[0]
    stages = meta.get("stages") if isinstance(meta.get("stages"), dict) else {}
    out, before = [], []
    for name, value in stages.items():
        status = STATUS.get(value, "pending")
        if name == meta.get("stage") and status == "pending":
            status = "in_progress"
        key = f"stage:{name}"
        out.append({"key": key, "subject": f"kairyn {name}", "status": status, "blocked_by": before})
        before = [key]
    return out


def calls(old: list, new: list) -> list:
    """The task calls that turn the `old` items into the `new` ones."""
    by_key = {i["key"]: i for i in old}
    subject = {i["key"]: i["subject"] for i in old + new}
    lines = []
    for item in new:
        blocked = ", ".join(f'"{subject[k]}"' for k in item["blocked_by"]) or "nothing"
        was = by_key.get(item["key"])
        if was is None:
            lines.append(f'create "{item["subject"]}": status {item["status"]}, blocked by {blocked}')
        elif was != item:
            lines.append(f'update "{was["subject"]}": subject "{item["subject"]}", status {item["status"]}, '
                         f"blocked by {blocked}")
    keys = {i["key"] for i in new}
    lines += [f'delete "{i["subject"]}"' for i in old if i["key"] not in keys]
    return lines


def record(root: Path, session: str) -> Path:
    return root / SESSION / "tasklist" / f"{session}.json"


def hook(root: Path, raw: str) -> str | None:
    """The block JSON for one Stop event, or None."""
    if os.environ.get("KAIRYN_MILESTONES", "").lower() == "off":
        return None
    if os.environ.get("CLAUDE_CODE_ENABLE_TODO_TOOLS") != "1" or not (root / ".kairyn").is_dir():
        return None
    event = json.loads(raw)
    session = str(event.get("session_id") or "")
    if event.get("stop_hook_active") or not re.fullmatch(r"[\w-]+", session):
        return None
    path = record(root, session)
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = []
    new = items(root)
    todo = calls(old, new)
    if not todo:
        return None
    session_dir(root / SESSION)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write.write_text(path, json.dumps(new, indent=1) + "\n")
    head = ("The kairyn task list is out of date. Make these task calls now, then end your turn. "
            "Find an item by its subject with TaskList; use TaskCreate and TaskUpdate; "
            "set blockedBy with the ids of the named items.")
    return json.dumps({"decision": "block", "reason": "\n".join([head, *todo])})


def main(argv: list) -> int:
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    try:
        if argv[:1] == ["hook"]:
            out = hook(root, sys.stdin.read())
            if out:
                print(out)
    except Exception:   # a hook never fails the turn
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
