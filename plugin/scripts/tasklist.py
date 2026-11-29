#!/usr/bin/env python3
"""The open kairyn task as items for Claude Code's task list, and the hook that keeps the list up to date.

    python3 tasklist.py hook --root <repo>    # Stop hook: the hook JSON on stdin
    python3 tasklist.py setup --root <repo>   # /kairyn:tasks: turn the task tools on for this repo, for you
    python3 tasklist.py hint --root <repo>    # SessionStart: one line for the user when the tools are off
    python3 tasklist.py watch <task> --root <repo> [--interval <s>] [--start <s>]   # /kairyn:build, Monitor

`items` works out the list from the task files of the open task with the latest `updated` (an open
task has a STATE.md whose status is not done): one item per stage; while the task is blocked, one item
that names what waits on the owner (the first file with `Approval: pending` or `Decision: pending`, else
the last log line); one item per slice T<n> in DESIGN.md (BUILD.md green exit: completed; a red exit
only: in progress, marked red); and `+N more open kairyn tasks`. While afk.py has a worktree for the
task (<git common dir>/kairyn/worktrees/<task>/), its task files are read there. Each item has a key, a
subject that starts with `kairyn `, a status (pending, in_progress, completed) and the keys it is blocked by.

`hook` compares the items with the ones it last gave this session (.session/tasklist/<session id>.json).
When they differ, it prints {"decision": "block", "reason": ...}: Claude makes the task calls in the
reason, then ends its turn. A new or cleared session has no record, so it gets the whole list. No block:
no .kairyn/, CLAUDE_CODE_ENABLE_TODO_TOOLS is not 1 (the task tools are off), KAIRYN_MILESTONES=off
(afk.py sessions), stop_hook_active, or the same items. A hook never fails the turn: errors exit 0.

`setup` adds CLAUDE_CODE_ENABLE_TODO_TOOLS=1 under `env` in .claude/settings.local.json, keeps the other
keys, and prints `ADDED: .claude/settings.local.json`. If the user ($CLAUDE_CONFIG_DIR or ~/.claude),
project or local settings already set the variable, it changes no file and prints `SET: <file>`.
`watch` reads the stage and slice items of one task every --interval seconds (5) and prints one line when
they change. It ends when the status is not in-progress, after it saw in-progress once (a resumed run is
blocked at first), or after --start seconds (120) with no in-progress. Off when the variable is not 1.
`hint` prints {"systemMessage": ...} naming /kairyn:tasks when .kairyn/ exists and the variable is not 1.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import atomic_write
from milestones import SESSION, session_dir

TASKS = Path("docs") / "tasks"
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
STATUS = {"done": "completed", "in-progress": "in_progress"}
WAITS = (("CONCEPT.md", "Approval", "approve"), ("REQUIREMENTS.md", "Approval", "approve"),
         ("DESIGN.md", "Approval", "approve"), ("REVIEW.md", "Decision", "decide"))
SLICE = re.compile(r"^- (T\d+): (.*)$", re.M)
MAX_REASON = 80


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


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def worktrees(root: Path) -> Path | None:
    """<git common dir>/kairyn/worktrees, where afk.py keeps each task's worktree, or None."""
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-common-dir"],
                             capture_output=True, text=True, timeout=2)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode or not out.stdout.strip():
        return None
    common = Path(out.stdout.strip())
    return (common if common.is_absolute() else root / common) / "kairyn" / "worktrees"


def task_states(root: Path) -> list:
    """(folder, front matter) of each open task, newest `updated` first. A worktree copy wins."""
    found, live = [], worktrees(root)
    for path in sorted((root / TASKS).glob("*/STATE.md")):
        folder = path.parent
        copy = live / folder.name / TASKS / folder.name if live else None
        if copy and (copy / "STATE.md").is_file():
            folder = copy
        meta = front(read(folder / "STATE.md"))
        if meta and meta.get("status") != "done":
            found.append((folder, meta))
    return sorted(found, key=lambda f: str(f[1].get("updated", "")), reverse=True)


def open_task(root: Path) -> Path | None:
    states = task_states(root)
    return states[0][0] if states else None


def waits(folder: Path) -> str:
    for name, field, verb in WAITS:
        if re.search(rf"^{field}: pending\s*$", read(folder / name), re.M):
            return f"{verb} {name}"
    logs = [line for line in read(folder / "STATE.md").splitlines() if line.startswith("- ")]
    text = re.sub(r"^- \S+ \[[^\]]*\] ", "", logs[-1]) if logs else "see STATE.md"
    return text[:MAX_REASON]


def slices(folder: Path) -> list:
    design = read(folder / "DESIGN.md")
    if "## Tasks" not in design:
        return []
    section = design.split("## Tasks", 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in read(folder / "BUILD.md").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"T\d+", cells[0]):
            rows[cells[0]] = cells
    out = []
    for tid, text in SLICE.findall(section):
        title = re.split(r"\. ", text, maxsplit=1)[0][:50]
        after = re.search(r"after: (T\d+(?:, T\d+)*)", text)
        row = rows.get(tid)
        status, mark = "pending", ""
        if row and row[4] == "0":
            status = "completed"
        elif row and row[2]:
            status, mark = "in_progress", " (red)"
        out.append({"key": f"slice:{tid}", "subject": f"kairyn {tid}{mark}: {title}", "status": status,
                    "blocked_by": [f"slice:{t}" for t in after.group(1).split(", ")] if after else []})
    return out


def task_items(folder: Path, meta: dict) -> list:
    stages = meta.get("stages") if isinstance(meta.get("stages"), dict) else {}
    out, before = [], []
    for name, value in stages.items():
        status = STATUS.get(value, "pending")
        if name == meta.get("stage") and status == "pending":
            status = "in_progress"
        key = f"stage:{name}"
        out.append({"key": key, "subject": f"kairyn {name}", "status": status, "blocked_by": before})
        before = [key]
    if meta.get("status") == "blocked":
        out.append({"key": "waits", "subject": f"kairyn waits on you: {waits(folder)}", "status": "in_progress",
                    "blocked_by": []})
    return out + slices(folder)


def items(root: Path) -> list:
    states = task_states(root)
    if not states:
        return []
    out = task_items(*states[0])
    if len(states) > 1:
        out.append({"key": "more", "subject": f"kairyn +{len(states) - 1} more open kairyn tasks",
                    "status": "pending", "blocked_by": []})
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


VAR = "CLAUDE_CODE_ENABLE_TODO_TOOLS"
LOCAL = Path(".claude") / "settings.local.json"


def settings_files(root: Path) -> list:
    config = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    user = Path(config).expanduser() if config else Path.home() / ".claude"
    return [user / "settings.json", root / ".claude" / "settings.json", root / LOCAL]


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a JSON object")
    return data


def setup(root: Path) -> str:
    for path in settings_files(root):
        env = load(path).get("env")
        if isinstance(env, dict) and VAR in env:
            shown = path.relative_to(root) if root in path.parents else path
            return f"SET: {shown} sets {VAR}={env[VAR]}; no file changed"
    path = root / LOCAL
    data = load(path)
    env = data.get("env") if isinstance(data.get("env"), dict) else {}
    data["env"] = {**env, VAR: "1"}
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write.write_text(path, json.dumps(data, indent=2) + "\n")
    return f"ADDED: {LOCAL.as_posix()} sets {VAR}=1. Start a new session to turn the task tools on."


def hint(root: Path) -> str | None:
    if not (root / ".kairyn").is_dir() or os.environ.get(VAR) == "1":
        return None
    return json.dumps({"systemMessage": "kairyn: run /kairyn:tasks to show the open kairyn task in the task list."})


def watch(root: Path, task: str, interval: float, start: float = 120.0) -> None:
    """Print one line each time a stage or slice item of `task` changes; end when the run ends (R14).
    A resumed run stays blocked until afk.py's resume checks pass, so an end counts only after the watcher
    saw in-progress once; if it sees none within `start` seconds, it ends."""
    if os.environ.get(VAR) != "1":
        return
    live = worktrees(root)
    last, began, deadline = None, False, time.monotonic() + start
    while True:
        copy = live / task / TASKS / task if live else None
        folder = copy if copy and (copy / "STATE.md").is_file() else root / TASKS / task
        meta = front(read(folder / "STATE.md"))
        if not meta:   # a half-written or missing file: read it again
            time.sleep(interval)
            continue
        if meta.get("status") != "in-progress":
            if began or time.monotonic() > deadline:
                return
            time.sleep(interval)
            continue
        began = True
        now = {i["key"]: i for i in task_items(folder, meta) if i["key"].startswith(("stage:", "slice:"))}
        if last is not None and now != last:
            changed = [f'{i["subject"]} {i["status"].replace("_", " ")}' for k, i in now.items() if last.get(k) != i]
            print("kairyn task list changed: " + "; ".join(changed) + ". End your turn to update it.", flush=True)
        last = now
        time.sleep(interval)


def main(argv: list) -> int:
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    if argv[:1] == ["watch"] and len(argv) > 1:
        interval = float(argv[argv.index("--interval") + 1]) if "--interval" in argv else 5.0
        start = float(argv[argv.index("--start") + 1]) if "--start" in argv else 120.0
        try:
            watch(root, argv[1], interval, start)
        except KeyboardInterrupt:
            pass
        return 0
    if argv[:1] == ["setup"]:
        try:
            print(setup(root))
        except (OSError, ValueError) as e:
            print(f"FAIL: {e}")
            return 1
        return 0
    try:
        out = hook(root, sys.stdin.read()) if argv[:1] == ["hook"] else hint(root) if argv[:1] == ["hint"] else None
        if out:
            print(out)
    except Exception:   # a hook never fails the turn
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
