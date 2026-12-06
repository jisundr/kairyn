#!/usr/bin/env python3
"""The scripted half of the kairyn backlog stage: every idea file write.

    python3 backlog.py capture --slug <slug> --title <t> --effort <level> --impact <level> \\
        --request <the user's words> --problem <draft> [--requester <name>]

    python3 backlog.py digest
    python3 backlog.py decide <idea file> keep|park|renew|drop --reason <why> \\
        [--by <YYYY-MM-DD>] [--effort <level> --impact <level>]
    python3 backlog.py apply '<idea file> keep <effort> <impact>|park <date>|renew <date>|drop because <why>; ...'
    python3 backlog.py commit <idea file>
    python3 backlog.py sync
    python3 backlog.py hook                 # Stop hook: the hook JSON on stdin

All take --root (default: the current directory). capture writes
docs/backlog/<UTC YYYYMMDDHHMMSS>-<slug>.md with status inbox, and creates the folder and its
README.md if missing. It never overwrites a file: it prints one FAIL: line and exits 1.

digest changes nothing. It prints one line per inbox idea and per parked idea whose review_by is
before today (UTC), then one /kairyn:triage line with an entry for each: the owner fills it and types it.

decide records the owner's decision (git config user.name): status, review_by (park, renew), a
[triage] log line and the README.md row, which only a kept idea has. keep needs --effort and
--impact; park and renew need --by. The current status decides what is allowed: inbox and triaged allow
keep, park and drop; parked allows renew, keep and drop; any other status allows no decision. A refused
decision prints one FAIL: line, naming the status and what it allows, and changes nothing.

apply runs decide for each entry of that line (with or without its /kairyn:triage). A bad entry prints
one FAIL: line naming its file and changes nothing for it; the other entries apply; it then exits 1.

commit starts a task from a triaged idea: docs/tasks/<UTC date>-<slug>/STATE.md from
.kairyn/templates/STATE.md, status committed, a [commit] log line, and no README.md row. It prints
the grill and requirements commands. A refused commit prints one FAIL: line and changes nothing.

sync commits the source ideas of each task whose REQUIREMENTS.md has an approval line: an inbox, triaged
or parked idea gets status committed, a [commit] log line that names the approver and the task, and no
README.md row. A source idea is the idea the task's STATE.md names (`Idea: docs/backlog/<file>`), an idea
that links `tasks/<task>/`, or the idea whose file slug is the task slug. Committed and dropped ideas stay
as they are. It prints one line per idea it commits. hook runs sync from the Stop hook, skips an active
Stop hook, and never fails the turn: errors exit 0.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import atomic_write

BACKLOG = "docs/backlog"
LEVELS = ("low", "medium", "high")
DECISIONS = {"keep": ("triaged", "Kept"), "park": ("parked", "Parked"),
             "renew": ("parked", "Park renewed"), "drop": ("dropped", "Dropped")}
ALLOWED = {"inbox": ("keep", "park", "drop"), "triaged": ("keep", "park", "drop"),
           "parked": ("renew", "keep", "drop")}  # any other status allows no decision
# The values each decision takes in the decisions line, in decide's order (DECISIONS).
SLOTS = {"keep": ("<effort>", "<impact>"), "park": ("<YYYY-MM-DD>",), "renew": ("<YYYY-MM-DD>",), "drop": ()}
COMMAND = "/kairyn:triage "
ENTRY = re.compile(r"(\S+\.md)\s+(\S+)(.*?)\s+because\s+(\S.*)", re.S)
TABLE = "| Idea | Effort | Impact | Notes |"
README = """# Backlog

Triaged ideas.

| Idea | Effort | Impact | Notes |
|---|---|---|---|
"""


def slug_arg(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value):
        raise argparse.ArgumentTypeError(f"{value!r} is not lower-case words joined by hyphens")
    return value


def date_arg(value: str) -> str:
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return date.fromisoformat(value).isoformat()
    except ValueError:
        pass
    raise argparse.ArgumentTypeError(f"{value!r} is not a YYYY-MM-DD date")


def split_idea(text: str) -> tuple[list[str], str] | None:
    """The front matter lines and the rest of an idea file, or None if it has no front matter."""
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    return (match[1].split("\n"), match[2]) if match else None


def field(lines: list[str], key: str) -> str:
    value = next((line[len(key) + 1:].strip() for line in lines if line.startswith(f"{key}:")), "")
    if value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            return value.strip('"')
    return value


def set_field(lines: list[str], key: str, value: str) -> None:
    for i, line in enumerate(lines):
        if line.startswith(f"{key}:"):
            lines[i] = f"{key}: {value}"
            return
    lines.append(f"{key}: {value}")


def index_text(text: str, name: str, title: str, effort: str, impact: str, keep: bool) -> str | None:
    """README.md with the idea's row added, updated or removed. None: a row to add has no table."""
    lines = text.split("\n")
    mine = [i for i, line in enumerate(lines) if line.startswith("| [") and f"]({name})" in line]
    if not keep:
        return "\n".join(line for i, line in enumerate(lines) if i not in mine)
    if mine:  # the owner's link text and notes stay
        cells = re.split(r"(?<!\\)\|", lines[mine[0]])
        cells[2:4] = [f" {effort} ", f" {impact} "]
        lines[mine[0]] = "|".join(cells)
        return "\n".join(lines)
    if TABLE not in lines:
        return None
    end = lines.index(TABLE)
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    cell = title.replace("|", "\\|")
    lines.insert(end, f"| [{cell}]({name}) | {effort} | {impact} | |")
    return "\n".join(lines)


def git_user(root: Path) -> str:
    result = subprocess.run(["git", "-C", str(root), "config", "user.name"], capture_output=True, text=True)
    return result.stdout.strip()


def fail(why: str) -> int:
    print(f"FAIL: {why}; nothing changed")
    return 1


def is_idea(root: Path, path: Path) -> bool:
    return path.parent == root / BACKLOG and path.name != "README.md" and path.is_file()


def add_log(body: str, line: str) -> str:
    if "\n# Log\n" not in body:
        body = body.rstrip("\n") + "\n\n# Log\n\n"
    return body.rstrip("\n") + f"\n{line}\n"


def capture(root: Path, a: argparse.Namespace) -> int:
    requester = a.requester or git_user(root)
    if not requester:
        print("FAIL: no requester: set git config user.name or pass --requester")
        return 1
    now = datetime.now(timezone.utc)
    title = " ".join(a.title.split())
    folder = root / BACKLOG
    path = folder / f"{now:%Y%m%d%H%M%S}-{a.slug}.md"
    # json.dumps gives a quoted string that YAML reads, whatever the text holds.
    text = f"""---
title: {json.dumps(title, ensure_ascii=False)}
status: inbox
requester: {json.dumps(requester, ensure_ascii=False)}
date: {now:%Y-%m-%d}
effort: {a.effort}
impact: {a.impact}
review_by:
---

# {title}

**Raw request:** {a.request}

**Problem (AI draft):** {" ".join(a.problem.split())}

# Log

{now:%Y-%m-%dT%H:%M:%SZ} [capture] Captured for {requester}. Status inbox. Effort {a.effort}, impact {a.impact} proposed by the AI.
"""
    folder.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as f:
            f.write(text)
    except FileExistsError:
        print(f"FAIL: {path.relative_to(root).as_posix()} exists; nothing changed")
        return 1
    try:
        with (folder / "README.md").open("x", encoding="utf-8") as f:
            f.write(README)
    except FileExistsError:
        pass  # the user's index stays as it is
    print(path.relative_to(root).as_posix())
    return 0


def digest(root: Path) -> int:
    today = datetime.now(timezone.utc).date().isoformat()
    found, line = [], []
    for path in sorted((root / BACKLOG).glob("*.md")):
        parts = split_idea(path.read_text(encoding="utf-8"))
        if path.name == "README.md" or not parts:
            continue
        meta = parts[0]
        status, by = field(meta, "status"), field(meta, "review_by")
        if status == "parked" and by and by < today:
            status = f"parked, review_by {by}"
        elif status != "inbox":
            continue
        found.append(f"{BACKLOG}/{path.name} | {status} | effort {field(meta, 'effort')} | "
                     f"impact {field(meta, 'impact')} | {field(meta, 'title')}")
        line.append(f"{BACKLOG}/{path.name} {choices(field(meta, 'status'))} because <reason>")
    if not found:
        print("Nothing to triage.")
        return 0
    print("\n".join(found))
    print(COMMAND + "; ".join(line))
    return 0


def choices(status: str) -> str:
    """The decisions line slots for an idea: what decide takes, renew only for a parked idea."""
    return "{" + " | ".join(" ".join((d, *SLOTS[d])) for d in DECISIONS if d != "renew" or status == "parked") + "}"


def apply(root: Path, text: str) -> int:
    """Run decide for each entry of a decisions line; a bad entry fails alone."""
    entries = parse(text)
    if not entries:
        return fail("no decisions: write <idea> <decision> [values] because <reason>")
    failed = 0
    for file, entry in entries:
        if isinstance(entry, str):
            failed |= fail(f"{file}: {entry}")
            continue
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = decide(root, entry)
        said = out.getvalue()
        print(said.replace("FAIL: ", f"FAIL: {file}: ", 1) if code else said, end="")
        failed |= code
    return failed


def parse(text: str) -> list[tuple[str, argparse.Namespace | str]]:
    """Each entry of a decisions line: its idea file, and decide's arguments or why it is refused."""
    text = text.strip().strip("`").strip()
    if text.startswith(COMMAND.strip()):
        text = text[len(COMMAND.strip()):].strip()
    text = re.sub(r"""(?<!\S)(['"`])(\S+?\.md)\1""", r"\2", text)
    parts = [p.strip() for p in re.split(r";\s*(?=\S+\.md\s)", text) if p.strip()]
    return [entry(part) for part in parts]


def entry(part: str) -> tuple[str, argparse.Namespace | str]:
    m = ENTRY.fullmatch(part)
    name = part.split()[0]
    file = name if "/" in name else f"{BACKLOG}/{name}"
    if not m:
        return file, f"write <idea> <decision> [values] because <reason>, not '{part}'"
    decision, reason = m.group(2), m.group(4).strip().strip("'\"").strip()
    values = [v.strip("'\"") for v in m.group(3).split()]
    if decision not in DECISIONS:
        return file, f"{decision} is not one of {', '.join(DECISIONS)}"
    if len(values) != len(SLOTS[decision]):
        return file, f"{decision} takes {' '.join(SLOTS[decision]) or 'no values'}, not '{' '.join(values)}'"
    a = argparse.Namespace(file=file, decision=decision, reason=reason, by=None, effort=None, impact=None)
    if decision == "keep":
        a.effort, a.impact = values
        if a.effort not in LEVELS or a.impact not in LEVELS:
            return file, f"effort and impact are each {', '.join(LEVELS)}"
    elif values:
        try:
            a.by = date_arg(values[0])
        except argparse.ArgumentTypeError as e:
            return file, str(e)
    return file, a


def decide(root: Path, a: argparse.Namespace) -> int:
    owner = git_user(root)
    path = (root / a.file).resolve()
    reason = " ".join(a.reason.split()).rstrip(".")
    if not owner:
        return fail("no owner: set git config user.name")
    if not is_idea(root, path):
        return fail(f"{a.file} is not an idea file in {BACKLOG}/")
    if not reason:
        return fail("--reason is empty")
    parts = split_idea(path.read_text(encoding="utf-8"))
    if not parts:
        return fail(f"{a.file} has no front matter")
    meta, body = parts
    current = field(meta, "status")
    allowed = ALLOWED.get(current, ())
    if a.decision not in allowed:
        has = f"has status '{current}'" if current else "has no status"
        allows = f"{', '.join(allowed[:-1])} or {allowed[-1]}" if allowed else "no decision"
        return fail(f"{path.relative_to(root).as_posix()} {has}; it allows {allows}")
    if a.decision in ("park", "renew") and not a.by:
        return fail(f"{a.decision} needs --by, the owner's review date")
    if a.decision == "keep" and not (a.effort and a.impact):
        return fail("keep needs --effort and --impact, as the owner confirms them")
    status, verb = DECISIONS[a.decision]
    set_field(meta, "status", status)
    note = f"{verb}: {reason}. Status {status}."
    if status == "parked":
        set_field(meta, "review_by", a.by)
        note += f" Review by {a.by}."
    if a.decision == "keep":
        set_field(meta, "effort", a.effort)
        set_field(meta, "impact", a.impact)
        note += f" Effort {a.effort}, impact {a.impact} confirmed by {owner}."
    now = datetime.now(timezone.utc)
    body = add_log(body, f"{now:%Y-%m-%dT%H:%M:%SZ} [triage] {note} Decided by {owner}.")

    readme = root / BACKLOG / "README.md"
    keep = status == "triaged"
    before = readme.read_text(encoding="utf-8") if readme.is_file() else None
    after = index_text(before if before is not None else README, path.name, field(meta, "title") or path.stem,
                       field(meta, "effort"), field(meta, "impact"), keep)
    if after is None:
        return fail(f"{BACKLOG}/README.md has no '{TABLE}' table")
    atomic_write.write_text(path, "\n".join(["---", *meta, "---", body]))
    if after != before and (keep or before is not None):
        atomic_write.write_text(readme, after)
    print(f"{path.relative_to(root).as_posix()}: {status}")
    return 0


def commit(root: Path, file: str) -> int:
    owner = git_user(root)
    path = (root / file).resolve()
    if not owner:
        return fail("no owner: set git config user.name")
    if not is_idea(root, path):
        return fail(f"{file} is not an idea file in {BACKLOG}/")
    parts = split_idea(path.read_text(encoding="utf-8"))
    if not parts:
        return fail(f"{file} has no front matter")
    meta, body = parts
    status = field(meta, "status")
    if status != "triaged":
        return fail(f"{file} has status '{status}'; only a triaged idea can be committed")
    template = root / ".kairyn" / "templates" / "STATE.md"
    summary = "<one-line summary of the request>"
    state = template.read_text(encoding="utf-8") if template.is_file() else ""
    if summary not in state:  # without it STATE.md could not name the idea
        return fail(f".kairyn/templates/STATE.md is missing or has no '{summary}'")

    now = datetime.now(timezone.utc)
    stamp = f"{now:%Y-%m-%dT%H:%M:%SZ}"
    task = f"{now:%Y-%m-%d}-{re.sub(r'^[0-9]{14}-', '', path.stem)}"
    folder = f"docs/tasks/{task}"
    name = path.relative_to(root).as_posix()
    for placeholder, value in (("<YYYY-MM-DD>-<slug>", task), ("<YYYY-MM-DDTHH:MM:SSZ>", stamp),
                               ("<task title>", json.dumps(field(meta, "title") or path.stem, ensure_ascii=False)),
                               (summary, f"Idea: {name}.")):
        state = state.replace(placeholder, value)
    set_field(meta, "status", "committed")
    body = add_log(body, f"{stamp} [commit] Committed by {owner}. Task {folder}/. Status committed.")
    readme = root / BACKLOG / "README.md"
    before = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    after = index_text(before, path.name, "", "", "", keep=False)

    try:
        (root / folder).mkdir(parents=True)
    except FileExistsError:
        return fail(f"{folder}/ exists")
    atomic_write.write_text(root / folder / "STATE.md", state)
    atomic_write.write_text(path, "\n".join(["---", *meta, "---", body]))
    if after != before:
        atomic_write.write_text(readme, after)
    print(f"{name}: committed\n/kairyn:grill {folder}\n/kairyn:requirements {folder}")
    return 0


APPROVED = re.compile(r'^Approval: (?!pending\s*$)(.+?), \d{4}-\d\d-\d\dT[\d:]+Z, ".+"\s*$', re.M)
TASK_LINK = re.compile(r"tasks/(\d{4}-\d\d-\d\d-[\w-]+)/")
UNCOMMITTED = ("inbox", "triaged", "parked")


def slug_of(name: str) -> str:
    """The slug of an idea file stem (`<14 digits>-<slug>`) or a task name (`YYYY-MM-DD-<slug>`)."""
    return re.sub(r"^(?:\d{14}|\d{4}-\d\d-\d\d)-", "", name)


def task_ideas(root: Path, task: str) -> list[Path]:
    """The source ideas of a task: named in its STATE.md, linking tasks/<task>/, or with the task slug."""
    state = root / "docs" / "tasks" / task / "STATE.md"
    named = set(re.findall(rf"{BACKLOG}/([^\s/]+\.md)", state.read_text(encoding="utf-8"))) if state.is_file() else set()
    out = []
    for path in sorted((root / BACKLOG).glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        if path.name in named or task in TASK_LINK.findall(text) or \
                (slug_of(path.stem) == slug_of(task) and slug_of(path.stem) != path.stem):
            out.append(path)
    return out


def sync(root: Path) -> int:
    tasks = root / "docs" / "tasks"
    for req in sorted(tasks.glob("*/REQUIREMENTS.md")) if tasks.is_dir() else []:
        approved = APPROVED.search(req.read_text(encoding="utf-8"))
        if not approved:
            continue
        task = req.parent.name
        for path in task_ideas(root, task):
            parts = split_idea(path.read_text(encoding="utf-8"))
            if not parts or field(parts[0], "status") not in UNCOMMITTED:
                continue
            meta, body = parts
            stamp = f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
            set_field(meta, "status", "committed")
            body = add_log(body, f"{stamp} [commit] Committed by {approved.group(1).strip()} at requirements "
                                 f"approval. Task docs/tasks/{task}/. Status committed.")
            readme = root / BACKLOG / "README.md"
            before = readme.read_text(encoding="utf-8") if readme.is_file() else ""
            after = index_text(before, path.name, "", "", "", keep=False)
            atomic_write.write_text(path, "\n".join(["---", *meta, "---", body]))
            if after != before:
                atomic_write.write_text(readme, after)
            print(f"{path.relative_to(root).as_posix()}: committed")
    return 0


def hook(root: Path, raw: str) -> int:
    try:
        event = json.loads(raw)
        if isinstance(event, dict) and not event.get("stop_hook_active"):
            sync(root)
    except Exception as err:  # a hook never fails the user's turn
        print(f"backlog: {err}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture")
    c.add_argument("--root", type=Path, default=Path("."))
    c.add_argument("--slug", type=slug_arg, required=True)
    for name in ("--title", "--request", "--problem"):
        c.add_argument(name, required=True)
    for name in ("--effort", "--impact"):
        c.add_argument(name, choices=LEVELS, required=True)
    c.add_argument("--requester")
    sub.add_parser("digest").add_argument("--root", type=Path, default=Path("."))
    d = sub.add_parser("decide")
    d.add_argument("--root", type=Path, default=Path("."))
    d.add_argument("file")
    d.add_argument("decision", choices=DECISIONS)
    d.add_argument("--reason", required=True)
    d.add_argument("--by", type=date_arg)
    for name in ("--effort", "--impact"):
        d.add_argument(name, choices=LEVELS)
    p = sub.add_parser("apply")
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("line", nargs="+")
    m = sub.add_parser("commit")
    m.add_argument("--root", type=Path, default=Path("."))
    m.add_argument("file")
    sub.add_parser("sync").add_argument("--root", type=Path, default=Path("."))
    sub.add_parser("hook").add_argument("--root", type=Path, default=Path("."))
    a = ap.parse_args(argv)
    root = a.root.resolve()
    if a.cmd == "sync":
        return sync(root)
    if a.cmd == "hook":
        return hook(root, sys.stdin.read())
    if a.cmd == "digest":
        return digest(root)
    if a.cmd == "apply":
        return apply(root, " ".join(a.line))
    if a.cmd == "commit":
        return commit(root, a.file)
    return capture(root, a) if a.cmd == "capture" else decide(root, a)


if __name__ == "__main__":
    sys.exit(main())
