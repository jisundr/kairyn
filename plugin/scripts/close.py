#!/usr/bin/env python3
"""The scripted half of the kairyn close stage: what must always work, so the model does not do it.

    python3 close.py check <task>                  # OK, or FAIL: <why> (exit 1)
    python3 close.py adr-path <slug>               # next free docs/adr/<NNNN>-<slug>.md
    python3 close.py close <task> --entry "<text>" # changelog entry, then delete the task and its backlog files
    python3 close.py release <version>             # ## Unreleased -> ## <version>, local tag v<version>
    python3 close.py record-merge <task> [--pr <n>] # a hand merge: STATE.md done, REVIEW.md Decision from gh

All take --root (default: the current directory). A task is done when its STATE.md has
`status: done` and the output of its last stage (`stage:` in STATE.md, e.g. RETRO.md) has an
approval line. close deletes:
  - docs/tasks/<task>/
  - docs/backlog files with `status: committed` that link the task
  - docs/backlog files with `status: dropped` that link no task folder that still exists
and removes their rows from docs/backlog/README.md. An idea links a task when it has `tasks/<task>/`,
or when its file slug (`<YYYYMMDDHHMMSS>-<slug>.md`) is the task slug. A committed idea that names the
task in plain text but does not link it is kept: close prints `UNLINKED: <file> names <task> ...`.
An inbox, triaged or parked idea of the task (named in its STATE.md, linked, or with its slug) is kept:
close prints `UNCOMMITTED: <file> belongs to <task> but has status <status>; not deleted ...`. Git history keeps every deleted file. In a repo
with no git, close first copies each one to .kairyn/archive/ (tasks/<task>/, backlog/<file>).
Its last line is `RETRO: learnings.md <used>/<budget>` when learnings.md is past half its
budget (retro.py): the close stage then runs the retro stage.
release never pushes: it prints the push command for the user.
record-merge reads the merged pull request (--pr, else the last `PR #<n>` in STATE.md, else a merged PR
from branch kairyn/<task> or */<task or slug>) through gh (KAIRYN_GH, else gh on PATH). It prints OK for a done
task and FAIL: <cause> with no file change when it cannot find a merged pull request.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import atomic_write
from backlog import task_ideas
from retro import learnings_size

CHANGELOG = "CHANGELOG.md"
UNRELEASED = "## Unreleased"
STATUS_RE = re.compile(r"^status:\s*([\w-]+)", re.M)
STAGE_RE = re.compile(r"^stage:\s*([\w-]+)", re.M)
APPROVED_RE = re.compile(r'^(?:Approval|Decision): (?!pending\s*$).+, \d{4}-\d\d-\d\dT[\d:]+Z, ".+"\s*$', re.M)
TASK_LINK_RE = re.compile(r"tasks/(\d{4}-\d\d-\d\d-[\w-]+)/")


def fail(msg: str) -> int:
    print(f"FAIL: {msg}")
    return 1


def status_of(path: Path) -> str | None:
    m = STATUS_RE.search(path.read_text()) if path.is_file() else None
    return m.group(1) if m else None


def task_problem(root: Path, task: str) -> str | None:
    folder = root / "docs" / "tasks" / task
    if not task or "/" in task or not folder.is_dir():
        return f"no task folder docs/tasks/{task}/"
    status = status_of(folder / "STATE.md")
    if status != "done":
        return f"{task} has status {status}, not done"
    state = folder / "STATE.md"
    stage = STAGE_RE.search(state.read_text()) if state.is_file() else None
    output = folder / f"{stage.group(1).upper() if stage else 'REQUIREMENTS'}.md"
    if not output.is_file() or not APPROVED_RE.search(output.read_text()):
        return f"{task} has no approval line in {output.name}"
    return None


def cmd_check(root: Path, task: str) -> int:
    problem = task_problem(root, task)
    if problem:
        return fail(problem)
    print("OK")
    return 0


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "decision"


class Missing(Exception):
    """record-merge cannot find or read the merged pull request: FAIL, no file changes."""


def gh_json(root: Path, *args: str):
    gh = os.environ.get("KAIRYN_GH") or shutil.which("gh")
    if not gh or not Path(gh).is_file():
        raise Missing("no gh command: install GitHub CLI or give KAIRYN_GH")
    result = subprocess.run([gh, *args], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        raise Missing(f"gh {' '.join(args[:2])} failed: {(result.stderr or result.stdout).strip()[:200]}")
    try:
        return json.loads(result.stdout)
    except ValueError:
        raise Missing(f"gh {' '.join(args[:2])} printed no JSON")


def merged_pr(root: Path, number: int) -> dict:
    pr = gh_json(root, "pr", "view", str(number), "--json", "number,state,mergedAt,mergedBy")
    if pr.get("state") != "MERGED":
        raise Missing(f"PR #{number} is {str(pr.get('state', 'unknown')).lower()}, not merged")
    return pr


PR_RE = re.compile(r"\bPR #(\d+)")


def find_pr(root: Path, task: str, state_text: str) -> int:
    """The last `PR #<n>` in STATE.md, else the one merged PR whose branch is the task's (A1, A5)."""
    named = PR_RE.findall(state_text)
    if named:
        return int(named[-1])
    slug = re.sub(r"^\d{4}-\d\d-\d\d-", "", task)
    prs = gh_json(root, "pr", "list", "--state", "merged", "--limit", "200", "--json", "number,headRefName")
    hits = sorted(p["number"] for p in prs if p.get("headRefName") == f"kairyn/{task}"
                  or str(p.get("headRefName", "")).rsplit("/", 1)[-1] in (task, slug))
    if not hits:
        raise Missing(f"no PR #<n> in STATE.md and no merged PR from branch kairyn/{task} or */{slug}: "
                      "give the number with --pr <n>")
    if len(hits) > 1:
        raise Missing(f"more than one merged PR matches the branch: {', '.join(f'#{n}' for n in hits)}: "
                      "give the number with --pr <n>")
    return hits[0]


def set_front(text: str, key: str, value: str, indent: str = "") -> str:
    """Set `<indent><key>: <value>` in the front matter; add it after `stages:` or at its end if missing."""
    end = text.index("\n---", 3)
    head, rest = text[:end], text[end:]
    line = re.compile(rf"^{indent}{key}:.*$", re.M)
    if line.search(head):
        return line.sub(f"{indent}{key}: {value}", head, count=1) + rest
    if indent and re.search(r"^stages:\s*$", head, re.M):
        return re.sub(r"^stages:\s*$", f"stages:\n{indent}{key}: {value}", head, count=1, flags=re.M) + rest
    return f"{head}\n{indent}{key}: {value}" + rest


def cmd_record_merge(root: Path, task: str, number: int | None) -> int:
    folder = root / "docs" / "tasks" / task
    state = folder / "STATE.md"
    if not task or "/" in task or not state.is_file():
        return fail(f"no task STATE.md docs/tasks/{task}/STATE.md")
    if status_of(state) == "done":
        print(f"OK: {task} is done")
        return 0
    try:
        pr = merged_pr(root, number or find_pr(root, task, state.read_text()))
    except Missing as e:
        return fail(str(e))
    by = pr.get("mergedBy") or {}
    name, at, n = by.get("name") or by.get("login") or "unknown", pr["mergedAt"], pr["number"]
    review = folder / "REVIEW.md"
    decision = f'Decision: {name}, {at}, "merged PR #{n}"'
    if review.is_file():
        old = review.read_text()
        text = re.sub(r"^Decision: pending\s*$", decision.replace("\\", "\\\\"), old, count=1, flags=re.M)
        if text == old and not APPROVED_RE.search(old):
            text = old.rstrip("\n") + f"\n\n{decision}\n"
    else:
        text = (f"---\ntask: {task}\nstage: review\nsummary: \"Merged by hand in PR #{n}.\"\n---\n\n"
                f"# Review: {task}\n\nNo AFK review ran: the pull request was merged by hand.\n\n{decision}\n")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    s = state.read_text()
    for key, value, indent in (("status", "done", ""), ("stage", "review", ""), ("review", "done", "  "),
                               ("updated", now, "")):
        s = set_front(s, key, value, indent)
    s = s.rstrip("\n") + f"\n- {now} [review] Merged by hand: PR #{n} merged by {name} at {at}. Recorded by close.py record-merge.\n"
    atomic_write.write_text(review, text)
    atomic_write.write_text(state, s)
    print(f"RECORDED: PR #{n} merged by {name} at {at}")
    return 0


def cmd_adr_path(root: Path, slug: str) -> int:
    numbers = [int(m.group(1)) for p in (root / "docs" / "adr").glob("*.md")
               if (m := re.match(r"(\d{4})-", p.name))]
    print(f"docs/adr/{max(numbers, default=0) + 1:04d}-{slugify(slug)}.md")
    return 0


def add_entry(text: str, line: str) -> str:
    """Append line at the end of the Unreleased section, creating the file or the section."""
    if not text.strip():
        text = "# Changelog\n"
    lines = text.rstrip("\n").split("\n")
    if UNRELEASED not in lines:
        at = 1 if lines[0].startswith("# ") else 0
        lines[at:at] = ["", UNRELEASED, ""] if at else [UNRELEASED, ""]
    start = lines.index(UNRELEASED) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    while end > start and not lines[end - 1].strip():
        end -= 1
    body = lines[start:end]
    insert = ([""] if not body else []) + [line]
    lines[end:end] = insert + ([""] if end < len(lines) else [])
    return "\n".join(lines).rstrip("\n") + "\n"


def slug_of(name: str) -> str:
    """The slug of an idea file stem (`<14 digits>-<slug>`) or a task name (`YYYY-MM-DD-<slug>`)."""
    return re.sub(r"^(?:\d{14}|\d{4}-\d\d-\d\d)-", "", name)


def tasks_of(root: Path, path: Path, text: str, task: str) -> set[str]:
    """Tasks an idea belongs to: each linked tasks/<task>/, and the task whose slug is the file slug."""
    linked = set(TASK_LINK_RE.findall(text))
    slug = slug_of(path.stem)
    tasks = root / "docs" / "tasks"
    names = [task] + ([d.name for d in tasks.iterdir() if d.is_dir()] if tasks.is_dir() else [])
    return linked | {t for t in names if slug_of(t) == slug and slug != path.stem}


def backlog_ideas(root: Path, task: str) -> tuple[list[Path], list[Path]]:
    """(ideas close deletes, committed ideas that name the task in plain text but are kept)."""
    out, unlinked = [], []
    plain = re.compile(rf"(?<![\w-]){re.escape(task)}(?![\w-])")
    for path in sorted((root / "docs" / "backlog").glob("*.md")):
        if path.name == "README.md":
            continue
        text, status = path.read_text(), status_of(path)
        linked = tasks_of(root, path, text, task)
        live = {t for t in linked if t != task and (root / "docs" / "tasks" / t).is_dir()}
        if (status == "committed" and task in linked) or (status == "dropped" and not live):
            out.append(path)
        elif status == "committed" and plain.search(text):
            unlinked.append(path)
    return out, unlinked


def links_to(root: Path, targets: list[str]) -> list[tuple[str, str]]:
    """(file, target) for each markdown file that still names a deleted path."""
    hits = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        if rel.startswith((".git/", "node_modules/", ".kairyn/archive/")) or rel == CHANGELOG or not path.is_file():
            continue
        text = path.read_text(errors="ignore")
        hits += [(rel, t) for t in targets if t in text]
    return hits


def in_git(root: Path) -> bool:
    return git(root, "rev-parse", "--is-inside-work-tree").stdout.strip() == "true"


def keep(source: Path, target: Path, root: Path) -> None:
    """No git history keeps a deleted file: copy it to the archive first."""
    if target.exists():
        shutil.rmtree(target) if target.is_dir() else target.unlink()
    target.parent.mkdir(parents=True, exist_ok=True)
    (shutil.copytree if source.is_dir() else shutil.copy2)(source, target)
    print(f"ARCHIVED {target.relative_to(root).as_posix()}{'/' if source.is_dir() else ''}: no git history keeps it")


def cmd_close(root: Path, task: str, entry: str) -> int:
    problem = task_problem(root, task)
    if problem:
        return fail(problem)
    if not entry.strip():
        return fail("empty --entry")
    entry = entry.strip()
    line = f"- {entry}" if task in entry else f"- {entry} ({task})"
    log = root / CHANGELOG
    log.write_text(add_entry(log.read_text() if log.is_file() else "", line))
    print(f"WROTE {CHANGELOG}")
    gone, unlinked = backlog_ideas(root, task)
    uncommitted = [(p, status_of(p)) for p in task_ideas(root, task) if status_of(p) in ("inbox", "triaged", "parked")]
    index = root / "docs" / "backlog" / "README.md"
    if gone and index.is_file():
        old = index.read_text()
        names = [f"]({p.name})" for p in gone]
        new = "".join(l for l in old.splitlines(keepends=True) if not any(n in l for n in names))
        if new != old:
            index.write_text(new)
            print("EDITED docs/backlog/README.md")
    archive = None if in_git(root) else root / ".kairyn" / "archive"
    for path in gone:
        if archive:
            keep(path, archive / "backlog" / path.name, root)
        path.unlink()
        print(f"DELETED {path.relative_to(root).as_posix()}")
    folder = root / "docs" / "tasks" / task
    if archive:
        keep(folder, archive / "tasks" / task, root)
    shutil.rmtree(folder)
    print(f"DELETED docs/tasks/{task}/")
    for rel, target in links_to(root, [f"tasks/{task}/"] + [p.name for p in gone]):
        print(f"LINK: {rel} still links {target}")
    for path in unlinked:
        print(f"UNLINKED: {path.relative_to(root).as_posix()} names {task} but does not link it; not deleted")
    for path, status in uncommitted:
        print(f"UNCOMMITTED: {path.relative_to(root).as_posix()} belongs to {task} but has status {status}; "
              "not deleted. Commit or delete it by hand")
    used, budget = learnings_size(root)
    if budget and used * 2 > budget:
        print(f"RETRO: learnings.md {used}/{budget}")
    return 0


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def cmd_release(root: Path, version: str) -> int:
    log = root / CHANGELOG
    lines = log.read_text().rstrip("\n").split("\n") if log.is_file() else []
    if UNRELEASED not in lines:
        return fail(f"no {UNRELEASED} section in {CHANGELOG}")
    start = lines.index(UNRELEASED) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    notes = "\n".join(l for l in lines[start:end]).strip()
    if not notes:
        return fail(f"{UNRELEASED} is empty")
    tag = f"v{version}"
    if git(root, "rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        return fail(f"tag {tag} exists")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines[start - 1:start - 1] = [UNRELEASED, ""]
    lines[start + 1] = f"## {version} - {today}"
    log.write_text("\n".join(lines) + "\n")
    print(f"WROTE {CHANGELOG}")
    made = git(root, "tag", "-a", tag, "-m", f"{tag}\n\n{notes}")
    if made.returncode != 0:
        return fail(f"git tag: {made.stderr.strip()}")
    print(f"TAGGED {tag} (local). Commit {CHANGELOG}, then push with: git push origin {tag}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path("."))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", parents=[common]).add_argument("task")
    sub.add_parser("adr-path", parents=[common]).add_argument("slug")
    close = sub.add_parser("close", parents=[common])
    close.add_argument("task")
    close.add_argument("--entry", required=True)
    sub.add_parser("release", parents=[common]).add_argument("version")
    record = sub.add_parser("record-merge", parents=[common])
    record.add_argument("task")
    record.add_argument("--pr", type=int)
    a = ap.parse_args(argv)
    root = a.root.resolve()
    if a.cmd == "check":
        return cmd_check(root, a.task)
    if a.cmd == "adr-path":
        return cmd_adr_path(root, a.slug)
    if a.cmd == "record-merge":
        return cmd_record_merge(root, a.task, a.pr)
    if a.cmd == "close":
        return cmd_close(root, a.task, a.entry)
    return cmd_release(root, a.version)


if __name__ == "__main__":
    sys.exit(main())
