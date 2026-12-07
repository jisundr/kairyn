#!/usr/bin/env python3
"""The AFK loop: runs the build, gates and review stages of a task with no user turns.

    python3 afk.py run <task>                       # run from the stage in STATE.md until a stop
    python3 afk.py approve <task> --words "<words>" # record the merge decision: approve
    python3 afk.py reject <task> --words "<reason>" # record the merge decision: reject
    python3 afk.py approve <task> --slice T<n> --words "<words>"  # approve one (approval) slice

All take --root (default: the current directory). The script owns what must always work:
order, checks, git and STATE.md. The model only runs stage files, one `claude -p` per
slice `T<n>` and per stage, each with a fresh context.

  - Worktree: <git common dir>/kairyn/worktrees/<task>, branch kairyn/<task>. STATE.md there is the truth.
  - build: two sessions per T<n> of DESIGN.md, in `after:` order. The tests part (MODELS: Opus) makes a
    test(T<n>) commit whose done command fails (red); then the code part (Sonnet) makes a feat(T<n>) commit
    where it exits 0 (green) at two runs, each in a new checkout; two different exit codes block as
    flaky. A red test commit left by a blocked run is kept: the resume runs the code part.
    BUILD.md gets the SHAs and exit codes. Then the script lists flags (a later commit that edits a
    test file, an added line that matches `escape_hatches:`), and a read-only reviewer session reads
    the diff. Findings get one fix round. If a finding stays or a done command fails, the run blocks.
  - gates: first the built-in review gates, which read the commits after the base: `design` (each changed
    file and each new hooks.json event is named in DESIGN.md, and no Test plan line diffs against a bare
    local `main`) and `commits` (a feat commit changes no test
    or fixture; a later commit that changes a test line is a test(...) commit where the testing gate fails),
    `sessions` (each Manual test plan row has a `Run AC<n>:` line) and `evals` (afk.yml `evals: command:`
    runs, with KAIRYN_BASE, when a changed file matches `evals: paths:`; no command is `not set`, with a note).
    Then each command in .kairyn/afk.yml `gates:`, in order, security last. The exit code decides.
    An empty command is `not set`, never a pass. A gate with a `checks:` entry then gets a read-only
    session that prints PASS or FAIL: <why>. GATES.md gets one row per gate.
  - review: one session writes REVIEW.md with `Decision: pending`. The run then stops for the human.
A failed check sets `status: blocked` and logs why. Running `run` again sets `status: in-progress` and
resumes at `stage:`, except at the merge decision. A task folder only in the main checkout (not committed)
is copied to the worktree and committed on kairyn/<task>. A branch checked out elsewhere prints BLOCKED:.
Readiness (before the first stage): the `testing` gate has a command, the `security` gate has one when
REQUIREMENTS.md names a security need, each set gate exits 0 on the base commit, the worktree has no
tracked changes, and at `stage: build` no DESIGN.md Test plan line diffs against a bare local `main`
(`git diff main`, `main..`): a stale main decides such a check; use `origin/main` or the merge base.
No REQUIREMENTS.md acceptance criterion has a vague word with no number, limit or unit (criteria.py).
Limits (afk.yml `limits:`, else DEFAULT_LIMITS):
a cost cap per stage and per run, from each session's `total_cost_usd`, and minutes per stage. A limit
blocks the run with the limit, the cost so far and the last failed command.
Approval gates: build stops before a slice marked `(approval)` in DESIGN.md until BUILD.md has
`Approval T<n>: ...`. Before gates and review, each changed path that matches afk.yml `approval:` or a
built-in BUILTIN_APPROVAL glob (executable config: .claude settings and hooks, .github/workflows, .githooks,
.husky, Makefile, package.json) needs an approval of the slice that changed it. afk.yml cannot remove one.
Publish: with an `origin` remote, each stage ends with a push of kairyn/<task>. Build then opens one
pull request with gh, review posts REVIEW.md on it, and approve merges it with a merge commit (its log
line is pushed first). After a failed merge, approve again retries it and keeps the Decision line. With no
remote or no gh, the run logs that and goes on; approve then only records the decision.
A child-repo task publishes the child repo the same way, first: REVIEW.md goes on both pull requests,
and approve merges the child, then the home. A failed child merge blocks and leaves the home unmerged.
A repo with no .kairyn/afk.yml gets one from the template, and the run stops so a person sets it.
KAIRYN_GH overrides the gh binary (tests use a stub).
KAIRYN_CLAUDE overrides the claude binary (tests use a stub).
Milestones: each STATE.md log line also goes to the milestone log of .kairyn/milestones.yml (milestones.py).
Its claude sessions run with KAIRYN_MILESTONES=off, so their hooks write no milestones.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

import atomic_write
import criteria
import milestones

PLUGIN = Path(__file__).resolve().parent.parent
AFK_STAGES = ("build", "gates", "review")
MODELS = {"build-tests": "opus", "build-code": "sonnet", "reviewer": "opus", "gate": "sonnet", "review": "opus"}
EFFORTS = {role: "medium" for role in MODELS}


def project_effort(root: Path) -> str | None:
    """The project's own effortLevel: .claude/settings.local.json first, then settings.json."""
    import json
    for name in ("settings.local.json", "settings.json"):
        try:
            level = json.loads((root / ".claude" / name).read_text()).get("effortLevel")
        except (OSError, ValueError, AttributeError):
            continue
        if level:
            return str(level)
    return None


DEFAULT_ESCAPES = ["# noqa", "# type: ignore", "eslint-disable", "@ts-ignore", "@ts-expect-error",
                   r"pytest\.mark\.skip", r"\.skip\(", r"\bxit\("]
# Executable config: files a tool runs as commands. A change to one needs an approval of its slice, in each
# repo. afk.yml `approval:` adds globs to these; it cannot remove one.
BUILTIN_APPROVAL = [".claude/settings.json", ".claude/settings.local.json", ".claude/hooks/**",
                    ".github/workflows/**", ".githooks/**", ".husky/**", "**/Makefile", "**/package.json"]
DEFAULT_LIMITS = {"build_usd": 10, "gates_usd": 5, "review_usd": 3, "run_usd": 20, "stage_minutes": 60}
READ_ONLY = ["--disallowedTools", "Edit,Write,NotebookEdit",
             "--allowedTools", "Read,Grep,Glob,Bash(git diff:*),Bash(git log:*),Bash(git show:*)"]
_TASK_LINE = re.compile(r"^- (T\d+):(.*)$", re.M)
_TASK_START = re.compile(r"^- T\d+\b.*$", re.M)
_AFTER = re.compile(r"\bafter:\s*((?:T\d+\s*,?\s*)+)")
_DONE = re.compile(r"\bDone:\s*`([^`]+)`")
_DECISION_PENDING = re.compile(r"^Decision: pending\s*$", re.M)
_CI_FAILED = ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE")
_SECURITY_NEED = re.compile(r"^- Security:[ \t]*(.*)$", re.M | re.I)


def security_need(requirements: Path) -> str:
    """The `- Security:` line of REQUIREMENTS.md's Non-functional needs: '' when empty, a placeholder or not applicable."""
    if not requirements.is_file():
        return ""
    m = _SECURITY_NEED.search(requirements.read_text())
    need = m.group(1).strip() if m else ""
    return "" if not need or need.startswith("<") or need.lower().startswith("not applicable") else need


class Task(NamedTuple):
    id: str
    after: tuple
    done: str
    approval: bool = False


class Blocked(Exception):
    """A check failed: the run stops with `status: blocked` and this reason."""


# --- pure parts ---------------------------------------------------------------------------------


def task_graph(design: str) -> list:
    """The T<n> lines of DESIGN.md in dependency order. Ties keep the T<n> number order."""
    bad = [m.group(0) for m in _TASK_START.finditer(design) if not _TASK_LINE.match(m.group(0))]
    if bad:   # a skipped slice could skip its approval stop
        raise ValueError(f"task line `{bad[0][:60]}` is not in the form `- T<n>: ...`")
    tasks = {}
    for tid, rest in _TASK_LINE.findall(design):
        done = _DONE.search(rest)
        if not done:
            raise ValueError(f"{tid} has no done command (Done: `<command>`)")
        after = _AFTER.search(rest)
        tasks[tid] = Task(tid, tuple(re.findall(r"T\d+", after.group(1))) if after else (), done.group(1),
                          "(approval)" in rest)
    if not tasks:
        raise ValueError("DESIGN.md has no T<n> lines")
    order, left = [], sorted(tasks, key=lambda t: int(t[1:]))
    while left:
        ready = [t for t in left if all(a in order or a not in tasks for a in tasks[t].after)]
        if not ready:
            raise ValueError(f"after: lines form a cycle: {', '.join(left)}")
        order.append(ready[0])
        left.remove(ready[0])
    return [tasks[t] for t in order]


def _value(raw: str):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    return float(raw) if re.fullmatch(r"-?\d*\.\d+", raw) else raw


def _strip_comment(line: str) -> str:
    quote = None
    for i, ch in enumerate(line):
        if quote:
            quote = None if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            return line[:i].rstrip()
    return line.rstrip()


def parse_afk(text: str) -> dict:
    """.kairyn/afk.yml: top-level `section:` keys. Under each, `key: value` lines or `- item` lines, and a
    `key:` line with deeper lines holds a nested map, as in `repos:` (name, then `path:` and `gates:`)."""
    lines = []
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if line.strip():
            lines.append((len(line) - len(line.lstrip()), line.strip(), raw))
    data, i = {}, 0
    while i < len(lines):
        indent, item, raw = lines[i]
        if indent:
            raise ValueError(f"afk.yml: indented line before a section: {raw!r}")
        key, sep, rest = item.partition(":")
        if not sep or rest.strip():
            raise ValueError(f"afk.yml: expected `section:`, got {raw!r}")
        data[key.strip()], i = _block(lines, i + 1, 0, {})
    return data


def _block(lines: list, i: int, parent: int, empty):
    """The value under a `key:` line at indent `parent`: its deeper lines, or `empty` when it has none."""
    if i >= len(lines) or lines[i][0] <= parent:
        return empty, i
    indent, value = lines[i][0], None
    while i < len(lines) and lines[i][0] > parent:
        at, item, raw = lines[i]
        if at != indent:
            raise ValueError(f"afk.yml: unexpected indent: {raw!r}")
        if item.startswith("- "):
            if isinstance(value, dict):
                raise ValueError(f"afk.yml: a `- item` among `key: value` lines: {raw!r}")
            value, i = (value or []) + [_value(item[2:])], i + 1
            continue
        key, sep, rest = item.partition(":")
        if not sep or isinstance(value, list):
            raise ValueError(f"afk.yml: expected `key: value`, got {raw!r}")
        value = {} if value is None else value
        if rest.strip():
            value[key.strip()], i = _value(rest), i + 1
        else:
            value[key.strip()], i = _block(lines, i + 1, at, "")
    return value, i


def path_matches(path: str, pattern: str) -> bool:
    """A glob where `**/` at the start also matches no folder: `**/migrations/**` matches `migrations/x.sql`."""
    return fnmatch.fnmatch(path, pattern) or (pattern.startswith("**/") and fnmatch.fnmatch(path, pattern[3:]))


def add_row(text: str, row: str) -> str:
    """Put a row after the last table line of BUILD.md (its only table)."""
    lines = text.rstrip("\n").split("\n")
    last = max(i for i, line in enumerate(lines) if line.startswith("|"))
    return "\n".join(lines[:last + 1] + [row] + lines[last + 1:]) + "\n"


def clip_diff(diff: str, limit: int, stat: str) -> str:
    """The diff for a prompt. Past `limit` characters it is cut, and the file list stays."""
    if len(diff) <= limit:
        return diff
    return diff[:limit] + f"\n[diff cut at {limit} characters. Changed files:]\n{stat}\n"


DIFF_LIMIT = 60000


def escape_patterns(config: dict) -> list:
    """The `escape_hatches:` regex list of afk.yml, or the defaults when it has none."""
    return list(config.get("escape_hatches") or DEFAULT_ESCAPES)


_GREEN_PAIR = re.compile(r"(test|feat)\(T\d+\)")
REVIEW_GATES = ("design", "commits", "sessions", "evals")
DESIGN_ALLOW = (".kairyn/learnings.md",)


def is_test(path: str) -> bool:
    """A test or fixture by its path: a tests/, test/, fixtures/ or __tests__/ folder, test_*, *_test.*, *.test.*, *.spec.*."""
    parts = path.split("/")
    return bool({"tests", "test", "fixtures", "__tests__"} & set(parts[:-1])) or parts[-1].startswith("test_") or \
        bool(re.search(r"(_test|\.test|\.spec)\.", parts[-1]))


def manual_criteria(design: str) -> dict:
    """{AC<n>: row} for each test plan row whose Test column starts with `Manual`: a person runs it."""
    return {m.group(1): m.group(0).strip() for m in
            re.finditer(r"^\|\s*(AC\d+)\b[^|]*\|[^|]*\|\s*Manual\b.*$", design, re.M | re.I)}


_BARE_MAIN = re.compile(r"\bgit\s+diff\b[^`|;&\n]*?\smain(?![\w/.-])"   # git diff [args] main, in one command
                        r"|(?<![\w/.-])main\.\.\.?")                         # main.. or main...


def bare_main_problems(design: str) -> list:
    """One problem per `## Test plan` line of DESIGN.md that diffs against a bare local `main`.
    A stale local main makes such a check pass or fail for reasons outside the change."""
    section = re.search(r"^## Test plan\s*$(.*?)(?=^## |^Approval:|\Z)", design, re.M | re.S)
    hits = (_BARE_MAIN.search(line) for line in (section.group(1).splitlines() if section else []))
    return [f"DESIGN.md Test plan: `{m.group(0)}` diffs against the local main, which can be stale: use "
            "`origin/main` or the merge base, `git merge-base HEAD origin/main`" for m in hits if m]


def has_run_line(text: str, ac: str) -> bool:
    """A `Run AC<n>: <who>, <YYYY-MM-DDTHH:MM:SSZ>, "<what it showed>"` line: all three parts."""
    return bool(re.search(rf'^Run {ac}: [^,\n]*\S[^,\n]*, \d{{4}}-\d\d-\d\dT\d\d:\d\d(:\d\d)?Z, "[^"\n]*\S[^"\n]*"\s*$',
                          text, re.M))


def design_names(text: str, path: str) -> bool:
    """DESIGN.md names the path in backticks: the path, a folder `dir/` above it, or a glob that matches it."""
    return any(path == n or (n.endswith("/") and path.startswith(n)) or ("*" in n and fnmatch.fnmatch(path, n))
               for n in re.findall(r"`([^`\s]+)`", text))


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def set_front(text: str, key: str, value: str, nested: bool = False) -> str:
    """Set `key: value` in STATE.md front matter. nested=True sets `  key: value` under `stages:`."""
    head, sep, body = text.partition("\n---\n")
    pattern = rf"^  {key}:.*$" if nested else rf"^{key}:.*$"
    line = f"  {key}: {value}" if nested else f"{key}: {value}"
    if re.search(pattern, head, re.M):
        head = re.sub(pattern, line, head, count=1, flags=re.M)
    elif nested:
        head = re.sub(r"^(stages:\n(?:  .*\n?)*)", lambda m: m.group(1).rstrip("\n") + "\n" + line + "\n", head,
                      count=1, flags=re.M).rstrip("\n")
    else:
        head += "\n" + line
    return head + sep + body


# --- the run ------------------------------------------------------------------------------------


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def common_dir(root: Path) -> Path:
    common = Path(git(root, "rev-parse", "--git-common-dir"))
    return common if common.is_absolute() else (root / common).resolve()


def add_worktree(root: Path, wt: Path, branch: str, start=lambda: "HEAD") -> bool:
    """Reuse the worktree at `wt`, or add it on `branch`: the branch if it exists, else a new one at `start()`
    (R9, R10). True: a new branch. A branch checked out in another checkout blocks: git refuses a second worktree on it."""
    if wt.is_dir():
        return False
    listed = git(root, "worktree", "list", "--porcelain").split("\n\n")
    other = next((w.splitlines()[0][len("worktree "):] for w in listed
                  if f"branch refs/heads/{branch}" in w.splitlines()), None)
    if other:
        raise Blocked(f"{branch} is checked out in {other}. Switch that checkout to another branch, then run again.")
    wt.parent.mkdir(parents=True, exist_ok=True)
    exists = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", branch],
                            capture_output=True).returncode == 0
    args = [str(wt), branch] if exists else ["--no-track", "-b", branch, str(wt), start()]
    try:
        git(root, "worktree", "add", "-q", *args)
    except subprocess.CalledProcessError as e:
        raise Blocked(f"git worktree add {branch} failed: {' '.join((e.stderr or '').split())[-200:]}")
    return not exists


class Run:
    def __init__(self, root: Path, task: str):
        self.root, self.task = root, task
        self.common = common_dir(root)
        self.wt = self.common / "kairyn" / "worktrees" / task
        self.branch = f"kairyn/{task}"
        self.code, self.code_root, self.repo_entry = self.wt, root, None   # the child repo, if STATE.md names one
        self.repo_name = ""
        self.rounds = []
        self.run_cost, self.stage_cost, self.stage_name, self.stage_start = 0.0, 0.0, "", 0.0
        self.last_failed = "none"
        self.stage_models = {}   # model ID -> effort label, in order of first use in this stage
        self.defaults = {}   # repo root: origin's default branch, fetched in this run

    @property
    def folder(self) -> Path:
        return self.wt / "docs" / "tasks" / self.task

    def at(self, rel: str) -> str:
        """A home-worktree path for a prompt: relative when the session runs there, else full (R7)."""
        return rel if self.code == self.wt else str(self.wt / rel)

    def has_task(self) -> bool:
        """The task folder is in the main checkout, the worktree or the committed task branch."""
        if (self.root / "docs" / "tasks" / self.task).is_dir() or self.folder.is_dir():
            return True
        return subprocess.run(["git", "-C", str(self.root), "cat-file", "-e",
                               f"{self.branch}:docs/tasks/{self.task}"], capture_output=True).returncode == 0

    def ensure_worktree(self) -> None:
        """Add the worktree. A task folder that only the main checkout has (not committed, or not on origin) is
        copied in and committed on the task branch, so the worktree has STATE.md. A new branch takes the main
        checkout's task folder: origin's copy can lack an approval the checkout has (R9)."""
        new = add_worktree(self.root, self.wt, self.branch, lambda: self.start(self.root))
        source = self.root / "docs" / "tasks" / self.task
        if source.is_dir() and (new or not self.folder.is_dir()):
            shutil.copytree(source, self.folder, dirs_exist_ok=True)
            self.commit(f"kairyn({self.task}): task folder")
        if not (self.folder / "STATE.md").is_file():
            raise Blocked(f"no STATE.md in docs/tasks/{self.task}/ on {self.branch}")

    # STATE.md
    def state(self) -> str:
        return (self.folder / "STATE.md").read_text()

    def front(self, key: str) -> str | None:
        m = re.search(rf"^{key}:\s*([\w-]+)", self.state(), re.M)
        return m.group(1) if m else None

    def update(self, at: str, log: str, **fields: str) -> None:
        """Set front matter fields (stage_status=... sets stages.<stage>), bump `updated`, append a log line.
        The log line also goes to the milestone log, tagged with the task slug, when one is set (R3)."""
        text = self.state()
        for key, value in fields.items():
            if key == "stage_status":
                text = set_front(text, at, value, nested=True)
            else:
                text = set_front(text, key, value)
        stamp = now()
        text = set_front(text, "updated", stamp)
        text = text.rstrip("\n") + f"\n- {stamp} [{at}] {log}\n"
        atomic_write.write_text(self.folder / "STATE.md", text)   # a reader in another process never sees it empty
        try:   # F3: milestones only report progress; a bad milestones.yml or log path never stops a run
            milestones.write(self.root, self.task, f"{at}: {log}", stamp)
        except (OSError, ValueError) as e:
            print(f"WARN: milestone not written: {e}", file=sys.stderr)

    def resolve_repo(self) -> None:
        """R1, R3: `repo: <name>` in STATE.md names the code repo in afk.yml `repos:`. No line: the home repo.
        A relative `path:` resolves from the home repo root (A1)."""
        head = self.state().partition("\n---\n")[0]
        m = re.search(r"^repo:[ \t]*([\w.-]+)[ \t]*$", head, re.M)
        if not m:
            return
        name = m.group(1)
        entry = (self.config().get("repos") or {}).get(name)
        if not isinstance(entry, dict):
            raise Blocked(f"repo {name}: no entry in the repos: map of .kairyn/afk.yml")
        path = str(entry.get("path") or "")
        target = (self.root / path).resolve()
        if not path or not target.is_dir():
            raise Blocked(f"repo {name}: path `{path}` does not exist")
        top = subprocess.run(["git", "-C", str(target), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode or Path(top.stdout.strip()).resolve() != target:
            raise Blocked(f"repo {name}: path `{path}` is not a git repo")
        self.code_root, self.repo_entry, self.repo_name = target, entry, name
        # R5: the code goes on a kairyn/<task> branch and worktree of the child repo, made if absent.
        self.code = common_dir(target) / "kairyn" / "worktrees" / self.task
        add_worktree(target, self.code, self.branch, lambda: self.start(target))

    def commit(self, message: str) -> None:
        git(self.wt, "add", "-A", f"docs/tasks/{self.task}")
        if (self.wt / ".kairyn" / "learnings.md").is_file():
            git(self.wt, "add", ".kairyn/learnings.md")
        if subprocess.run(["git", "-C", str(self.wt), "diff", "--cached", "--quiet"]).returncode:
            git(self.wt, "commit", "-q", "-m", message)

    def limits(self) -> dict:
        return {**DEFAULT_LIMITS, **(self.config().get("limits") or {})}

    def start_stage(self, name: str) -> None:
        import time
        self.stage_name, self.stage_cost, self.stage_start = name, 0.0, time.monotonic()
        self.stage_models = {}

    def models_note(self) -> str:
        return " Models: " + ", ".join(f"{m} ({e})" for m, e in self.stage_models.items()) + "." \
            if self.stage_models else ""

    def limit_hit(self, what: str) -> Blocked:
        return Blocked(f"limit {what} reached: spent ${self.stage_cost:.2f} in {self.stage_name}, "
                       f"${self.run_cost:.2f} in this run. Last failed command: {self.last_failed}")

    def seconds_left(self) -> float:
        import time
        minutes = self.limits()["stage_minutes"]
        left = minutes * 60 - (time.monotonic() - self.stage_start)
        if left <= 0:
            raise Blocked(f"limit stage_minutes {minutes} reached in {self.stage_name}. "
                          f"Last failed command: {self.last_failed}")
        return left

    def check_cost(self) -> None:
        limits = self.limits()
        stage_cap = limits.get(f"{self.stage_name}_usd")
        if stage_cap is not None and self.stage_cost >= stage_cap:
            raise self.limit_hit(f"{self.stage_name}_usd ${stage_cap}")
        if self.run_cost >= limits["run_usd"]:
            raise self.limit_hit(f"run_usd ${limits['run_usd']}")

    def claude(self, stage: str, prompt: str, read_only: bool = False) -> str:
        import json
        self.check_cost()
        limits = self.limits()
        budget = min(limits.get(f"{self.stage_name}_usd", limits["run_usd"]) - self.stage_cost,
                     limits["run_usd"] - self.run_cost)
        binary = os.environ.get("KAIRYN_CLAUDE", "claude")
        cmd = [binary, "-p", prompt, "--model", MODELS[stage], "--output-format", "json",
               "--max-budget-usd", f"{budget:.2f}"]
        level = project_effort(self.code)
        if level is None:
            cmd += ["--effort", EFFORTS[stage]]
        cmd += READ_ONLY if read_only else ["--permission-mode", "bypassPermissions"]
        if self.code != self.wt:   # R7: the session works on the child code and reads the home task files
            cmd += ["--add-dir", str(self.wt)]
        try:
            # afk.py writes its own milestones; the session's hooks would write from the worktree
            result = subprocess.run(cmd, cwd=self.code, capture_output=True, text=True, timeout=self.seconds_left(),
                                    env={**{k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_EFFORT_LEVEL"},
                                         "KAIRYN_MILESTONES": "off"})
        except subprocess.TimeoutExpired:
            raise Blocked(f"limit stage_minutes {limits['stage_minutes']} reached in {self.stage_name}. "
                          f"Last failed command: {self.last_failed}")
        try:
            data = json.loads(result.stdout)
        except ValueError:
            data = {"result": result.stdout}
        text, cost = str(data.get("result") or ""), float(data.get("total_cost_usd") or 0)
        self.stage_cost += cost
        label = f"{level}, project setting" if level else EFFORTS[stage]
        for model in data.get("modelUsage") or {}:
            self.stage_models.setdefault(model, label)
        self.run_cost += cost
        errors = "; ".join(data.get("errors") or [])
        if data.get("subtype") == "error_max_budget_usd":
            cap = f"{self.stage_name}_usd ${limits[f'{self.stage_name}_usd']}" if f"{self.stage_name}_usd" in limits \
                else f"run_usd ${limits['run_usd']}"
            raise Blocked(f"limit {cap} reached in a session: {errors}. Spent ${self.stage_cost:.2f} in "
                          f"{self.stage_name}, ${self.run_cost:.2f} in this run. Last failed command: {self.last_failed}")
        if result.returncode:
            raise Blocked(f"claude exited {result.returncode}: {(errors or result.stderr or text).strip()[-300:]}")
        return text.strip()

    def command(self, command: str, cwd: Path, label: str, env: dict | None = None) -> int:
        """Run a check command; remember it when it fails."""
        try:
            result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True,
                                    timeout=self.seconds_left(), env={**os.environ, **env} if env else None)
        except subprocess.TimeoutExpired:
            raise Blocked(f"limit stage_minutes {self.limits()['stage_minutes']} reached in {self.stage_name}. "
                          f"Last failed command: `{command}` {label}")
        if result.returncode:
            out = " ".join((result.stderr or result.stdout).split())[-200:]
            self.last_failed = f"`{command}` exit {result.returncode} {label}: {out}"
        return result.returncode

    def run_at(self, sha: str, command: str, label: str) -> int:
        """Exit code of `command` in a detached checkout of `sha` of the repo that holds the code."""
        check = common_dir(self.code_root) / "kairyn" / "check" / self.task
        if check.exists():
            subprocess.run(["git", "-C", str(self.code_root), "worktree", "remove", "--force", str(check)],
                           capture_output=True)
            shutil.rmtree(check, ignore_errors=True)
        check.parent.mkdir(parents=True, exist_ok=True)
        git(self.code_root, "worktree", "add", "-q", "--detach", str(check), sha)
        try:
            return self.command(command, check, label)
        finally:
            subprocess.run(["git", "-C", str(self.code_root), "worktree", "remove", "--force", str(check)], capture_output=True)

    def code_commits(self) -> list:
        """(sha, label) of each commit after the base, oldest first, without afk.py's own kairyn(...) commits."""
        lines = git(self.code, "log", "--reverse", "--format=%h %s", f"{self.base()}..HEAD").splitlines()
        return [(sha, subject.split(":", 1)[0]) for sha, subject in (c.split(" ", 1) for c in lines)
                if not subject.startswith("kairyn(")]

    def edits(self, sha: str, path: str) -> bool:
        """True when the commit changes or removes a line of the file. Adding lines is fine."""
        return any(line.startswith("-") and not line.startswith("---")
                   for line in git(self.code, "show", "-U0", "--format=", sha, "--", path).splitlines())

    def changed_files(self) -> list:
        """Files changed after the base, without the task folder and DESIGN_ALLOW."""
        own = f"docs/tasks/{self.task}/"
        return [p for p in git(self.code, "diff", "--name-only", f"{self.base()}..HEAD").splitlines()
                if not p.startswith(own) and p not in DESIGN_ALLOW]

    def gate_design(self) -> list:
        """Review gate: each changed file and each new hooks.json event is named in DESIGN.md."""
        text = (self.folder / "DESIGN.md").read_text() if (self.folder / "DESIGN.md").is_file() else ""
        base, changed = self.base(), self.changed_files()
        problems = [f"`{p}` changed, but DESIGN.md does not name it" for p in changed if not design_names(text, p)]
        problems += bare_main_problems(text)
        for path in (p for p in changed if p.endswith("hooks.json")):
            def events(rev: str) -> set:
                raw = subprocess.run(["git", "-C", str(self.code), "show", f"{rev}:{path}"],
                                     capture_output=True, text=True).stdout
                try:
                    return set(json.loads(raw).get("hooks") or {}) if raw.strip() else set()
                except (ValueError, AttributeError):
                    return set()
            for event in sorted(events("HEAD") - events(base)):
                if not re.search(rf"\b{re.escape(event)}\b", text):
                    problems.append(f"hook event `{event}` added to `{path}`, but DESIGN.md does not name it")
        return problems

    def gate_sessions(self) -> list:
        """Review gate: each Manual row of the DESIGN.md test plan has a full `Run AC<n>:` line in a task file
        other than DESIGN.md. A person runs the check and writes the line."""
        design = (self.folder / "DESIGN.md").read_text() if (self.folder / "DESIGN.md").is_file() else ""
        runs = "\n".join(p.read_text() for p in sorted(self.folder.glob("*.md")) if p.name != "DESIGN.md")
        missing = {ac: row for ac, row in manual_criteria(design).items() if not has_run_line(runs, ac)}
        if not missing:
            return []
        return [f"{ac} needs a person to run `{row}`" for ac, row in missing.items()] + [
            f'run each, add `Run AC<n>: <who>, <time>, "<what it showed>"` (time from `date -u +%Y-%m-%dT%H:%M:%SZ`) to '
            f'docs/tasks/{self.task}/BUILD.md on kairyn/{self.task}, commit, then run /kairyn:build {self.task}']

    def gate_evals(self) -> tuple:
        """Review gate: afk.yml `evals: command:` runs, with KAIRYN_BASE set, when a changed file matches
        `evals: paths:` (with no paths, any change). Exit 0 passes. Returns (GATES.md row, problem or '')."""
        evals = self.config().get("evals")
        evals = evals if isinstance(evals, dict) else {}
        command = str(evals.get("command") or "")
        if not command:
            print("NOTE: evals gate not set: add `evals:` with `command:` and `paths:` to .kairyn/afk.yml "
                  "to check evals on a change")
            return "| evals | not set | - | built in |", ""
        paths = evals.get("paths") or []
        paths = [paths] if isinstance(paths, str) else paths
        if not any(not paths or any(path_matches(p, g) for g in paths) for p in self.changed_files()):
            return "| evals | pass | - | built in: no path matched |", ""
        code = self.command(command, self.code, "at gate evals", env={"KAIRYN_BASE": self.base()})
        if code:
            return f"| evals | fail | {code} | built in |", f"`{command}` exited {code}"
        return "| evals | pass | 0 | built in |", ""

    def gate_commits(self) -> list:
        """Review gate: a feat commit changes no test or fixture. A later commit that changes a test line is a
        test(...) commit where the testing gate fails (red). A test file: one a test(...) commit touched, or is_test()."""
        problems, tests = [], set()
        testing = str(self.gate_list().get("testing") or "")
        for sha, label in self.code_commits():
            files = git(self.code, "show", "--name-only", "--format=", sha).splitlines()
            if label.startswith("test("):
                tests.update(files)
            if label.startswith("feat"):
                problems += [f"{sha} {label} changes the test file `{f}`: a green commit changes no test"
                             for f in files if f in tests or is_test(f)]
                continue
            if _GREEN_PAIR.fullmatch(label):
                continue
            edited = [f for f in files if (f in tests or is_test(f)) and self.edits(sha, f)]
            if edited and not label.startswith("test"):
                problems += [f"{sha} {label} edits the test file `{f}` in the fix round: edit it in a test commit "
                             "that is red" for f in edited]
            elif edited and testing and self.run_at(sha, testing, f"at the red check of {sha}") == 0:
                problems.append(f"{sha} {label} edits {', '.join(f'`{f}`' for f in edited)} but is not red: "
                                f"`{testing}` passes there")
        return problems

    def config(self) -> dict:
        path = self.wt / ".kairyn" / "afk.yml"
        return parse_afk(path.read_text()) if path.is_file() else {}

    def gate_list(self) -> dict:
        """R9: the child entry's `gates:` for a child-repo task, else the top-level `gates:`."""
        return (self.repo_entry if self.repo_entry is not None else self.config()).get("gates") or {}

    def gates_where(self) -> str:
        return f"repo {self.front('repo')} in .kairyn/afk.yml" if self.repo_entry is not None else ".kairyn/afk.yml"

    def origin_default(self, root: Path) -> str | None:
        """The default branch of `root`'s origin, fetched fresh once per run (R1-R5). None: no origin remote."""
        if not self.has_remote(root):
            return None
        key = str(root.resolve())
        if key not in self.defaults:
            name = f"repo {root.name}: cannot read the default branch of origin"
            try:
                out = git(root, "ls-remote", "--symref", "origin", "HEAD")
            except subprocess.CalledProcessError as e:
                raise Blocked(f"{name}: {' '.join((e.stderr or '').split())[-200:]}")
            m = re.search(r"^ref: refs/heads/(\S+)\tHEAD$", out, re.M)
            if not m:
                raise Blocked(f"{name}: origin names no HEAD branch")
            try:
                # An explicit refspec: a repo with a narrow remote.origin.fetch still gets origin/<name>.
                git(root, "fetch", "-q", "origin", f"+refs/heads/{m.group(1)}:refs/remotes/origin/{m.group(1)}")
            except subprocess.CalledProcessError as e:
                raise Blocked(f"{name}: {' '.join((e.stderr or '').split())[-200:]}")
            self.defaults[key] = m.group(1)
        return self.defaults[key]

    def start(self, root: Path) -> str:
        """Where a new task branch starts: origin's default branch, else the checkout HEAD (R9, R10)."""
        default = self.origin_default(root)
        return f"refs/remotes/origin/{default}" if default else "HEAD"

    def base(self) -> str:
        """The commit the code branch starts from: its merge base with origin's default branch (R2, R6), or
        with the code repo HEAD when the repo has no origin (R7)."""
        default = self.origin_default(self.code_root)
        other = f"refs/remotes/origin/{default}" if default else git(self.code_root, "rev-parse", "HEAD")
        return git(self.code, "merge-base", "HEAD", other)

    def flags(self) -> list:
        """Lines for BUILD.md: test files that a later commit edits, and added lines that match an escape hatch."""
        commits = git(self.code, "log", "--reverse", "--format=%h %s", f"{self.base()}..HEAD").splitlines()
        patterns = [re.compile(p) for p in escape_patterns(self.config())]
        tests, found = set(), []
        for sha, subject in (c.split(" ", 1) for c in commits):
            label = subject.split(":", 1)[0]
            if label.startswith("kairyn("):
                continue
            files = git(self.code, "show", "--name-only", "--format=", sha).splitlines()
            if label.startswith("test("):
                tests.update(files)
                continue
            # Adding to a test file is fine. A changed or removed line can weaken it.
            found += [f"test edit: `{f}` in {label}" for f in files if f in tests and any(
                line.startswith("-") and not line.startswith("---")
                for line in git(self.code, "show", "-U0", "--format=", sha, "--", f).splitlines())]
            name, line = None, 0
            for diff_line in git(self.code, "show", "-U0", "--format=", sha).splitlines():
                if diff_line.startswith("+++ "):
                    name = diff_line[6:] if diff_line.startswith("+++ b/") else None
                elif diff_line.startswith("@@"):
                    line = int(re.search(r"\+(\d+)", diff_line).group(1))
                elif diff_line.startswith("+") and name:
                    hit = next((m for m in (p.search(diff_line[1:]) for p in patterns) if m), None)
                    if hit:
                        found.append(f"escape hatch: `{name}:{line}` `{hit.group(0)}` in {label}")
                    line += 1
        return found

    def diff(self) -> str:
        """The change under review, without the task's own files. In the prompt: a read-only session
        cannot count on running git (a PreToolUse hook rewrote `git diff` in a real run)."""
        spec = [f"{self.base()}..HEAD", "--", ".", f":(exclude)docs/tasks/{self.task}"]
        return clip_diff(git(self.code, "diff", *spec), DIFF_LIMIT, git(self.code, "diff", "--stat", *spec))

    def reviewer(self, flags: list, fixed: list = ()) -> list:
        listed = "\n".join(f"- {f}" for f in flags) or "- none"
        earlier = ("\nThe fix round answered these findings. Changes that fix them are in scope, not outside "
                   "DESIGN.md:\n" + "\n".join(f"- {f}" for f in fixed)) if fixed else ""
        said = self.claude("reviewer", (
            f"You are the reviewer for {self.at(f'docs/tasks/{self.task}')}. Read its REQUIREMENTS.md and DESIGN.md and the diff "
            "below. Change nothing. Report each acceptance criterion with no test, each change outside DESIGN.md, "
            "each test that checks nothing, and each flag below with no good reason. "
            "Print one line per finding as `FINDING: <text>`, or `FINDINGS: none`.\nFlags:\n" + listed + earlier
            + "\nDiff:\n" + self.diff()), read_only=True)
        return [line.split(":", 1)[1].strip() for line in said.splitlines() if line.startswith("FINDING:")]

    def write_sections(self, path: Path, flags: list, findings: list, round_: str) -> None:
        text = path.read_text().split("\n## Flags\n", 1)[0].rstrip("\n")   # keeps ## Approvals
        text += "\n\n## Flags\n" + ("\n".join(f"- {f}" for f in flags) or "- None") + "\n"
        self.rounds.append(f"- {round_}: " + ("; ".join(findings) if findings else "Findings: none"))
        text += "\n## Review\n" + "\n".join(self.rounds) + "\n"
        path.write_text(text)

    def approved(self, tid: str) -> bool:
        path = self.folder / "BUILD.md"
        return path.is_file() and bool(re.search(rf'^Approval {tid}: .+, \d{{4}}-[\d-]+T[\d:]+Z, ".+"$',
                                                  path.read_text(), re.M))

    def backstop(self) -> None:
        """D10: each changed path that matches a BUILTIN_APPROVAL glob or an afk.yml `approval:` glob needs an
        approval of the slice that changed it."""
        patterns = [(p, "built-in ") for p in BUILTIN_APPROVAL] + [(str(p), "") for p in
                                                                    self.config().get("approval") or []]
        commits = git(self.code, "log", "--reverse", "--format=%h %s", f"{self.base()}..HEAD").splitlines()
        for sha, subject in (c.split(" ", 1) for c in commits):
            label = subject.split(":", 1)[0]
            if label.startswith("kairyn("):
                continue
            tid = re.search(r"T\d+", label)
            ok = self.approved(tid.group(0)) if tid else bool(re.search(r"^Approval T\d+: ", (
                self.folder / "BUILD.md").read_text(), re.M))
            for name in git(self.code, "show", "--name-only", "--format=", sha).splitlines():
                hit = next(((p, kind) for p, kind in patterns if path_matches(name, p)), None)
                if hit and not ok:
                    who = tid.group(0) if tid else "T<n>"
                    raise Blocked(f"approval: `{name}` matches {hit[1]}`{hit[0]}` in {label} with no approval. Run "
                                  f"/kairyn:build {self.task} approve {who} \"<words>\"")

    def approve_slice(self, tid: str, words: str) -> int:
        path = self.folder / "BUILD.md"
        try:
            ids = [t.id for t in task_graph((self.folder / "DESIGN.md").read_text())]
        except (OSError, ValueError):
            ids = []
        if tid not in ids or not path.is_file():
            print(f"FAIL: {tid} is not a slice of {self.task} with a BUILD.md")
            return 1
        name = git(self.root, "config", "user.name")
        line = f'Approval {tid}: {name}, {now()}, "{words}"'
        text = path.read_text()
        if "\n## Approvals\n" not in text:
            head, sep, rest = text.partition("\n## Flags\n")
            text = head.rstrip("\n") + "\n\n## Approvals\n" + (("\n" + sep.lstrip("\n") + rest) if sep else "")
        head, _, rest = text.partition("\n## Approvals\n")
        section, sep, tail = rest.partition("\n## ")
        text = head + "\n## Approvals\n" + section.rstrip("\n") + ("\n" if section.strip() else "") + line + "\n" + \
            (("\n## " + tail) if sep else "")
        path.write_text(text)
        self.update(self.front("stage"), f"{tid} approved by {name}: {words}", status="in-progress")
        self.commit(f"kairyn({self.task}): approve {tid}")
        print(line)
        return 0

    def find_commit(self, prefix: str):
        """The newest commit after the base whose subject starts with prefix, or None."""
        for line in git(self.code, "log", "--format=%h %s", f"{self.base()}..HEAD").splitlines():
            if line.split(" ", 1)[1].startswith(prefix):
                return line.split()[0]
        return None

    def review_loop(self, graph: list, path: Path) -> None:
        """D3: a read-only reviewer, one fix round, then escalation."""
        flags = self.flags()
        findings = self.reviewer(flags)
        self.write_sections(path, flags, findings, "Review 1")
        self.commit(f"kairyn({self.task}): review 1")
        if not findings:
            return
        self.claude("build-code", f"Follow {self.at('.kairyn/stages/BUILD.md')} for {self.at(f'docs/tasks/{self.task}')}, "
                                  "fix round. "   # A2: the reviewer's findings are the decision
                                  "Fix these review findings, keep every test, and commit as `fix: <what>`:\n"
                                  + "\n".join(f"- {f}" for f in findings))
        for t in graph:
            code = self.command(t.done, self.code, "after the fix round")
            if code:
                raise Blocked(f"{t.id}: done command exited {code} after the fix round")
        flags = self.flags()
        findings = self.reviewer(flags, fixed=findings)
        self.write_sections(path, flags, findings, "Review 2, after the fix round")
        self.commit(f"kairyn({self.task}): review 2")
        if findings:
            raise Blocked("the reviewer still objects after the fix round: " + "; ".join(findings))

    def template(self, name: str) -> str:
        return (PLUGIN / "templates" / name).read_text().replace("<YYYY-MM-DD>-<slug>", self.task)

    # stages
    def build(self) -> None:
        path = self.folder / "BUILD.md"
        if not path.exists():
            path.write_text(self.template("BUILD.md"))
        try:
            graph = task_graph((self.folder / "DESIGN.md").read_text())
        except (OSError, ValueError) as e:
            raise Blocked(f"DESIGN.md: {e}")
        self.update("build", "Build started.", stage_status="in-progress")
        for t in graph:
            if re.search(rf"^\| {t.id} \|.*\| 0 \|\s*$", path.read_text(), re.M):
                continue   # green in an earlier run
            if t.approval and not self.approved(t.id):
                raise Blocked(f"{t.id} is marked (approval). Read it in DESIGN.md, then run "
                              f"/kairyn:build {self.task} approve {t.id} \"<words>\"")
            stage_file = f"Follow {self.at('.kairyn/stages/BUILD.md')} for {self.at(f'docs/tasks/{self.task}')}, task {t.id}"
            test = self.find_commit(f"test({t.id})")   # R6: a resume keeps a red test
            red = self.run_at(test, t.done, "at the red check") if test else 0
            if red == 0:
                said = self.claude("build-tests", f"{stage_file}, tests part. Done command: `{t.done}`. "
                                                  f"Make only the `test({t.id})` commit.")
                test = self.find_commit(f"test({t.id})")
                if not test:
                    raise Blocked(f"{t.id}: no test({t.id}) commit. Session said: {said[-300:]}")
                red = self.run_at(test, t.done, "at the red check")
            if red == 0:
                raise Blocked(f"{t.id}: red check passed at {test}: the test did not fail before the code")
            said = self.claude("build-code", f"{stage_file}, code part. Done command: `{t.done}`. "
                                             f"The test is in commit {test}. Make only the `feat({t.id})` commit.")
            feat = self.find_commit(f"feat({t.id})")
            if not feat:
                raise Blocked(f"{t.id}: no feat({t.id}) commit. Session said: {said[-300:]}")
            green = self.run_at(feat, t.done, "at the green check, run 1")
            again = self.run_at(feat, t.done, "at the green check, run 2")   # passes only on re-run: flaky
            if again != green:
                raise Blocked(f"{t.id}: flaky: green check exited {green}, then {again} at {feat}")
            if green:
                raise Blocked(f"{t.id}: green check exited {green} at {feat}")
            path.write_text(add_row(path.read_text(), f"| {t.id} | {test} | {red} | {feat} | {green} |"))
            self.commit(f"kairyn({self.task}): build {t.id} evidence")
            self.check_cost()
        self.review_loop(graph, path)
        self.check_cost()
        self.update("build", f"All {len(graph)} tasks green. Cost ${self.stage_cost:.2f}.{self.models_note()} Next: gates.",
                    stage_status="done", stage="gates")

    def gate_check(self, name: str, check: str) -> str:
        """An inferential check inside a gate (D9): '' when it passes, else the reason."""
        said = self.claude("gate", (
            f"You run the {name} gate check for {self.at(f'docs/tasks/{self.task}')}. "
            f"Follow {self.at('.kairyn/stages/GATES.md')}. "
            f"Read the diff below and change nothing. Check: {check}\n"
            "Print `PASS`, or `FAIL: <one-line reason>`.\nDiff:\n" + self.diff()), read_only=True)
        last = next((line for line in reversed(said.splitlines()) if line.startswith(("PASS", "FAIL"))), "")
        if last.startswith("PASS"):
            return ""
        return last[5:].strip() if last.startswith("FAIL:") else f"no PASS or FAIL line: {said[-120:]}"

    def gates(self) -> None:
        if not (self.wt / ".kairyn" / "afk.yml").is_file():
            raise Blocked("no .kairyn/afk.yml with a gates: list")
        gates = self.gate_list()
        checks = self.config().get("checks") or {}
        path = self.folder / "GATES.md"
        rows = []
        try:
            for name in REVIEW_GATES:   # built in: they read the commits, so they need no command in afk.yml
                if name == "evals":   # runs the afk.yml `evals:` command, so it has its own row
                    row, problem = self.gate_evals()
                    rows.append(row)
                    if problem:
                        raise Blocked(f"gate evals failed: {problem}")
                    continue
                problems = getattr(self, f"gate_{name}")()
                rows.append(f"| {name} | {'fail' if problems else 'pass'} | {1 if problems else 0} | built in |")
                if problems:
                    raise Blocked(f"gate {name} failed: " + "; ".join(problems))
            for name, command in gates.items():
                if not command:
                    rows.append(f"| {name} | not set | - | - |")
                    continue
                code = self.command(str(command), self.code, f"at gate {name}")
                if code:
                    rows.append(f"| {name} | fail | {code} | - |")
                    raise Blocked(f"gate {name} failed: `{command}` exited {code}")
                why = self.gate_check(name, str(checks[name])) if checks.get(name) else None
                rows.append(f"| {name} | {'fail' if why else 'pass'} | 0 | "
                            f"{'-' if why is None else 'check: ' + (why or 'pass')} |")
                if why:
                    raise Blocked(f"gate {name} check failed: {why}")
        finally:
            path.write_text(self.template("GATES.md").rstrip("\n") + "\n" + "\n".join(rows) + "\n")
        unset = [n for n, c in gates.items() if not c]
        note = f"{len(gates) - len(unset)} pass, {len(unset)} not set" + (f": {', '.join(unset)}" if unset else "")
        self.update("gates", f"{note}. Cost ${self.stage_cost:.2f}.{self.models_note()} Next: review.", stage_status="done", stage="review")

    def review(self) -> None:
        self.update("review", "Review started.", stage_status="in-progress")
        base = self.base()
        self.claude("review", f"Follow {self.at('.kairyn/stages/REVIEW.md')} for {self.at(f'docs/tasks/{self.task}')}. "
                              f"The change is `git diff {base[:12]}..HEAD`.")
        path = self.folder / "REVIEW.md"
        if not path.is_file() or not _DECISION_PENDING.search(path.read_text()):
            raise Blocked("review wrote no REVIEW.md with `Decision: pending`")
        self.check_cost()
        self.update("review", f"Cost ${self.stage_cost:.2f}.{self.models_note()} Waiting for the merge decision: /kairyn:review {self.task} approve or reject.",
                    status="blocked")

    def readiness(self) -> None:
        """D18: before the first stage. Untracked files (build output such as __pycache__/) do not count."""
        own = f"docs/tasks/{self.task}/"   # a person edits STATE.md to resume: that is not a change to the code
        names = []
        for tree in dict.fromkeys((self.wt, self.code)):   # R10: the child worktree too
            out = subprocess.run(["git", "-C", str(tree), "status", "--porcelain", "--untracked-files=no"],
                                 check=True, capture_output=True, text=True).stdout
            names += [n for n in (line[3:] for line in out.splitlines()) if not n.startswith(own)]
        names = ", ".join(names)
        if names:
            raise Blocked(f"readiness: the worktree has changes: {names}")
        requirements = self.folder / "REQUIREMENTS.md"
        vague = criteria.problems(requirements.read_text(), f"docs/tasks/{self.task}/REQUIREMENTS.md") \
            if requirements.is_file() else []
        if vague:
            raise Blocked("readiness: " + "; ".join(vague))
        design = self.folder / "DESIGN.md"
        bare = bare_main_problems(design.read_text()) if self.front("stage") == "build" and design.is_file() else []
        if bare:
            raise Blocked("readiness: " + "; ".join(bare))
        if self.front("stage") != "build" or (self.folder / "BUILD.md").exists():
            return   # gates on the base commit run once, before the first build
        gates, where = self.gate_list(), self.gates_where()
        if "security" in gates and list(gates)[-1] != "security":
            raise Blocked(f"readiness: the security gate must be last in {where}, so it checks the final code")
        if not gates.get("testing"):
            raise Blocked(f"readiness: the testing gate in {where} has no command")
        if not gates.get("security") and security_need(self.folder / "REQUIREMENTS.md"):
            raise Blocked(f"readiness: REQUIREMENTS.md names a security need, but the security gate in {where} "
                          "has no command; set one that runs the task's own check")
        for name, command in gates.items():
            if command:
                code = self.command(str(command), self.code, f"at gate {name} on the base commit")
                if code:
                    raise Blocked(f"readiness: gate {name} exits {code} on the base commit")

    # publish
    def gh(self) -> str | None:
        path = os.environ.get("KAIRYN_GH")
        if path:
            return path if Path(path).is_file() else None
        return shutil.which("gh")

    def targets(self) -> list:
        """(log prefix, repo root, worktree) of each repo to publish: the child repo first, then the home repo."""
        home = [("", self.root, self.wt)]
        return home if self.code == self.wt else [(f"repo {self.repo_name}: ", self.code_root, self.code)] + home

    def has_remote(self, root: Path) -> bool:
        return "origin" in git(root, "remote").split()

    def pr_exists(self, gh: str, root: Path) -> bool:
        return subprocess.run([gh, "pr", "view", self.branch, "--json", "url"], cwd=root,
                              capture_output=True).returncode == 0

    def pr_merged(self, gh: str, root: Path) -> bool:
        result = subprocess.run([gh, "pr", "view", self.branch, "--json", "state", "--jq", ".state"], cwd=root,
                                capture_output=True, text=True)
        return result.returncode == 0 and result.stdout.strip() == "MERGED"

    def wait_for_ci(self, gh: str, root: Path, wt: Path, prefix: str) -> None:
        """Before a merge: every check on the pushed head has passed. GitHub takes a moment to see a new head
        and start its checks, so the old head's checks never count. No check within the grace: no CI."""
        sha = git(wt, "rev-parse", "HEAD")
        poll, grace, limit = (float(os.environ.get(f"KAIRYN_CI_{k}", d)) for k, d in
                              (("POLL", "15"), ("GRACE", "60"), ("TIMEOUT", "1800")))
        start = time.monotonic()
        while True:
            result = subprocess.run([gh, "pr", "view", self.branch, "--json", "headRefOid,statusCheckRollup"],
                                    cwd=root, capture_output=True, text=True)
            waited = time.monotonic() - start
            try:
                data = json.loads(result.stdout) if result.returncode == 0 else {}
            except ValueError:
                data = {}
            if data.get("headRefOid") == sha:
                checks = data.get("statusCheckRollup") or []
                failed = [c.get("name") or c.get("context") or "?" for c in checks if
                          (c.get("state") or c.get("conclusion") or "").upper() in _CI_FAILED]
                if failed:
                    raise Blocked(f"{prefix}CI failed on {sha[:7]}: {', '.join(failed)}")
                pending = [c for c in checks if (c.get("state") or "").upper() in ("PENDING", "EXPECTED") or
                           ("state" not in c and (c.get("status") or "").upper() != "COMPLETED")]
                if (checks and not pending) or (not checks and waited >= grace):
                    return
            if waited >= limit:
                raise Blocked(f"{prefix}CI did not finish on {sha[:7]} in {limit / 60:g} minutes")
            time.sleep(poll)

    def push(self, wt: Path, prefix: str = "") -> None:
        result = subprocess.run(["git", "-C", str(wt), "push", "-q", "-u", "origin", self.branch],
                                capture_output=True, text=True)
        if result.returncode:
            raise Blocked(f"{prefix}git push failed: {' '.join(result.stderr.split())[-200:]}")

    def publish(self, done: str) -> None:
        """After a stage commit, for each repo: push; after build, open its pull request; after review, post
        REVIEW.md on it (R11: on the child pull request too)."""
        built = done == "build" and self.front("stage") == "gates"
        gh = self.gh()
        review = self.folder / "REVIEW.md"
        pending = done == "review" and gh and review.is_file() and _DECISION_PENDING.search(review.read_text())
        for prefix, root, wt in self.targets():
            home = root == self.root
            if not self.has_remote(root):
                if built:
                    self.update("build", f"{prefix}No remote: no push and no pull request.")
                    if home:
                        self.commit(f"kairyn({self.task}): no remote")
                continue
            self.push(wt, prefix)
            if built:
                if not gh:
                    self.update("build", f"{prefix}Pushed {self.branch}. No gh: no pull request.")
                elif not self.pr_exists(gh, root):
                    base = self.origin_default(root)
                    title = re.search(r"^title:\s*(.+)$", self.state(), re.M)
                    result = subprocess.run([gh, "pr", "create", "--base", base, "--head", self.branch, "--title",
                                             title.group(1) if title else self.task, "--body-file",
                                             str(self.folder / "BUILD.md")], cwd=root, capture_output=True, text=True)
                    if result.returncode:
                        raise Blocked(f"{prefix}gh pr create failed: {' '.join(result.stderr.split())[-200:]}")
                    self.update("build", f"{prefix}Pushed {self.branch}. Pull request: {result.stdout.strip()}")
                if home:
                    self.commit(f"kairyn({self.task}): pull request")
                    self.push(wt)
            if pending and self.pr_exists(gh, root):
                subprocess.run([gh, "pr", "comment", self.branch, "--body-file", str(review)], cwd=root,
                               capture_output=True)

    def ensure_config(self) -> bool:
        """A repo set up before afk.yml existed gets it from the template. False: a person must set it first."""
        target = self.root / ".kairyn" / "afk.yml"
        if target.is_file():
            return True
        source = self.root / ".kairyn" / "templates" / "afk.yml"
        shutil.copyfile(source if source.is_file() else PLUGIN / "templates" / "afk.yml", target)
        print("BLOCKED: Created .kairyn/afk.yml. Set the testing gate command, commit the file, then run again.")
        return False

    def resumable(self) -> bool:
        """A blocked AFK stage resumes when run again, except at the merge decision: one that is pending, or
        an approval whose merge failed (approve retries it)."""
        if self.front("status") != "blocked" or self.front("stage") not in AFK_STAGES:
            return False
        review = self.folder / "REVIEW.md"
        return not (self.front("stage") == "review" and (self.merge_approved() or (
            review.is_file() and _DECISION_PENDING.search(review.read_text()))))

    def merge_approved(self) -> bool:
        return bool(re.search(r"^  review: done\s*$", self.state().partition("\n---\n")[0], re.M))

    def run(self) -> int:
        if not self.ensure_config():
            return 1
        try:
            self.ensure_worktree()
        except Blocked as e:   # no STATE.md to log in: the line is the report
            print(f"BLOCKED: {e}")
            return 1
        self.start_stage(self.front("stage") or "")
        if self.resumable():
            self.update(self.front("stage"), "Resumed after a block.", status="in-progress")
            self.commit(f"kairyn({self.task}): resume")
        if self.front("status") == "in-progress":
            try:
                self.resolve_repo()
                self.readiness()
            except Blocked as e:
                self.update(self.front("stage"), f"Blocked: {e}", status="blocked")
                print(f"BLOCKED: {e}")
                self.commit(f"kairyn({self.task}): readiness")
        while True:
            stage, status = self.front("stage"), self.front("status")
            if status != "in-progress" or stage not in AFK_STAGES:
                print(f"STOP: {self.task} is {status} at {stage}. Worktree: {self.wt}")
                return 0
            self.start_stage(stage)
            try:
                if stage != "build":
                    self.backstop()
                getattr(self, stage)()
            except Blocked as e:
                self.update(stage, f"Blocked: {e}", status="blocked")
                print(f"BLOCKED: {stage}: {e}")
            self.commit(f"kairyn({self.task}): {stage}")
            try:
                self.publish(stage)
            except Blocked as e:
                self.update(stage, f"Blocked: {e}", status="blocked")
                print(f"BLOCKED: {stage}: {e}")
                self.commit(f"kairyn({self.task}): {stage}")

    def decide(self, words: str, approve: bool) -> int:
        path = self.folder / "REVIEW.md"
        name = git(self.root, "config", "user.name")
        retry = approve and path.is_file() and self.front("status") == "blocked" and self.merge_approved()
        if retry:   # the merge was approved and then blocked: the Decision line stays, the merge runs again
            self.update("review", f"Merge retried by {name}.", status="done")
            self.commit(f"kairyn({self.task}): merge retry")
        elif not path.is_file() or not _DECISION_PENDING.search(path.read_text()):
            print(f"FAIL: {self.task} has no REVIEW.md with `Decision: pending`")
            return 1
        else:
            line = f'Decision: {name}, {now()}, "{words}"'
            path.write_text(_DECISION_PENDING.sub(line.replace("\\", "\\\\"), path.read_text(), count=1))
            if not approve:
                self.update("review", f"Rejected by {name}: {words}", status="blocked")
                self.commit(f"kairyn({self.task}): decision")
                print(line)
                return 0
            self.update("review", f"Approved by {name}.", stage_status="done", status="done")
            self.commit(f"kairyn({self.task}): decision")
            print(line)
        gh = self.gh()
        try:
            self.resolve_repo()
            for prefix, root, wt in self.targets():   # R12, R13: the child merges first; a failure stops here
                if not self.has_remote(root):
                    if prefix:   # a child with no remote: never merge the home branch past unmerged code
                        raise Blocked(f"{prefix}no origin remote: merge {self.branch} in {root} by hand. "
                                      "The home branch stays unmerged.")
                    continue
                if gh and self.pr_merged(gh, root):   # a retry after the home merge failed
                    if prefix:
                        self.update("review", f"{prefix}Already merged.")
                    else:
                        print("Already merged.")
                    continue
                merge = gh and self.pr_exists(gh, root)
                # The home log line goes in before its push: a commit after the merge would stay unpushed.
                self.update("review", f"{prefix}Merge with gh pr merge --merge." if merge else
                            f"{prefix}Pushed {self.branch}. No pull request to merge: merge it by hand.")
                if not prefix:
                    self.commit(f"kairyn({self.task}): merge")
                self.push(wt, prefix)
                if merge:
                    self.wait_for_ci(gh, root, wt, prefix)
                    result = subprocess.run([gh, "pr", "merge", self.branch, "--merge"], cwd=root,
                                            capture_output=True, text=True)
                    if result.returncode:
                        why = " ".join((result.stderr or result.stdout).split())[-200:]
                        raise Blocked(f"{prefix}gh pr merge failed: {why}")
        except Blocked as e:
            self.update("review", f"Blocked: {e}", status="blocked")
            self.commit(f"kairyn({self.task}): merge")
            print(f"FAIL: {e}")
            return 1
        self.commit(f"kairyn({self.task}): merge")
        return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", choices=("run", "approve", "reject"))
    parser.add_argument("task")
    parser.add_argument("--words", default="")
    parser.add_argument("--slice", default="", help="approve one (approval) slice T<n>, not the merge")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    run = Run(args.root.resolve(), args.task) if "/" not in args.task else None
    if run is None or not run.has_task():   # the worktree holds the truth; the main checkout may lack it
        print(f"FAIL: no task folder docs/tasks/{args.task}/")
        return 1
    if args.command == "run":
        return run.run()
    if not args.words:
        print("FAIL: --words is required")
        return 1
    try:
        run.ensure_worktree()
    except Blocked as e:
        print(f"FAIL: {e}")
        return 1
    if args.slice:
        if args.command != "approve":
            print("FAIL: --slice works only with approve")
            return 1
        return run.approve_slice(args.slice, args.words)
    return run.decide(args.words, args.command == "approve")


if __name__ == "__main__":
    sys.exit(main())
