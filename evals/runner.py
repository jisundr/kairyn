"""Helpers that drive real `claude` sessions. Used by the promptfoo provider and judge."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from clean import claude_cmd, clean_env, effort_of
from helpers import PLUGIN, ROOT

MODEL = os.environ.get("KAIRYN_MODEL")
JUDGE_MODEL = os.environ.get("KAIRYN_JUDGE_MODEL", MODEL)

REQUEST = "Add a --dry-run flag to the CLI that prints what would change without writing files."

# The wrapper (evals/run.py) sets this per run; evidence for every run is saved under it.
RESULTS = Path(os.environ.get("KAIRYN_RESULTS_DIR", ROOT / "evals" / "results" / "adhoc"))


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# Cost per run: provider.py points this at the run's evidence folder; each call appends to cost.jsonl there.
_COST_DIR: Path | None = None
# Headless runs cannot answer questions. The requirements judge is told this too, so recording it is not invention.
NO_QUESTIONS = "Do not ask questions; make reasonable assumptions and record them."


def set_cost_dir(path: Path | None) -> None:
    global _COST_DIR
    _COST_DIR = path


def cost_of(output: str) -> float | None:
    """total_cost_usd from `claude -p --output-format json`: a client-side estimate, not the bill."""
    try:
        cost = json.loads(output).get("total_cost_usd")
    except (ValueError, AttributeError):
        return None
    return float(cost) if isinstance(cost, (int, float)) else None


def models_of(output: str) -> list[str]:
    """Sorted model IDs in the modelUsage of a claude JSON result, or of the last result event of stream-json."""
    found: list = []
    for text in [output, *output.splitlines()]:
        try:
            data = json.loads(text)
        except ValueError:
            continue
        if isinstance(data, dict) and isinstance(data.get("modelUsage"), dict):
            found = sorted(data["modelUsage"])
    return found


def record_cost(run_dir: Path | None, role: str, usd: float | None, models: list | None = None,
                effort: str | None = None) -> None:
    if run_dir is None or usd is None:
        return
    run_dir.mkdir(parents=True, exist_ok=True)
    row = {"role": role, "usd": usd}
    if models:
        row["models"] = models
    if effort:
        row["effort"] = effort
    with (run_dir / "cost.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")


def _result(output: str) -> str:
    try:
        data = json.loads(output)
    except ValueError:
        return output
    return (data.get("result") or "") if isinstance(data, dict) else output


def claude(prompt: str, cwd: Path, *, plugin: bool = False, model: str | None = None, timeout: int = 600,
           role: str = "run", cost_dir: Path | None = None, add_dirs: tuple = ()) -> str:
    cmd = ["-p", prompt, "--permission-mode", "acceptEdits", "--output-format", "json"]
    for extra in add_dirs:
        cmd += ["--add-dir", str(extra)]
    if plugin:
        cmd += ["--plugin-dir", str(PLUGIN)]
    if model:
        cmd += ["--model", model]
    cmd = claude_cmd(*cmd)
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                         env=clean_env()).stdout
    record_cost(cost_dir or _COST_DIR, role, cost_of(out), models_of(out), effort_of(cmd))
    return _result(out)


def new_repo(parent: Path, name: str) -> Path:
    repo = parent / name
    repo.mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / "README.md").write_text("# Sample CLI\n")
    return repo


def tree_hash(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(root)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


ROUTING_REQUEST = "Cut the model cost of the support-reply feature without lowering answer quality."
ROUTING_TASK = "2026-01-05-cut-reply-cost"
ROUTING_APP = '''"""Support replies: every ticket goes to one large model."""
import anthropic

client = anthropic.Anthropic()


def reply(ticket: str) -> str:
    msg = client.messages.create(
        model="claude-opus-4-1",
        max_tokens=1024,
        messages=[{"role": "user", "content": f"Write a support reply to this ticket:\\n{ticket}"}],
    )
    return msg.content[0].text
'''
ROUTING_STATE = f"""---
task: {ROUTING_TASK}
title: Cut reply cost
stage: requirements
status: done
stages:
  requirements: done
created: 2026-01-05T09:00:00Z
updated: 2026-01-05T09:20:00Z
---

# Log

2026-01-05T09:00:00Z [requirements] Task created. {ROUTING_REQUEST}
2026-01-05T09:20:00Z [requirements] Requirements done.
"""
ROUTING_REQUIREMENTS = f"""---
task: {ROUTING_TASK}
stage: requirements
summary: "Cut support-reply model cost and keep answer quality."
---

# Requirements

## Problem statement
{ROUTING_REQUEST} `support/reply.py` sends every ticket to one large model.

## Scope
- In: model cost of `support/reply.py` (request)
- Out: changes to the reply prompt

## Assumptions
- A1: Answer quality is measured on an eval set the team owns.

## Acceptance criteria
- [ ] Model cost per reply goes down (request)
- [ ] Answer quality stays at the team's bar (request, A1)

## Open questions
None.
"""


def make_routing_repo(repo: Path) -> Path:
    """An initialized repo with one LLM feature and a finished requirements task."""
    (repo / "support").mkdir()
    (repo / "support" / "reply.py").write_text(ROUTING_APP)
    task = repo / "docs" / "tasks" / ROUTING_TASK
    task.mkdir(parents=True)
    (task / "STATE.md").write_text(ROUTING_STATE)
    (task / "REQUIREMENTS.md").write_text(ROUTING_REQUIREMENTS)
    return repo


def run_model_routing(repo: Path) -> dict:
    start = utcnow()
    claude(f"/kairyn:model-routing docs/tasks/{ROUTING_TASK}/ Do not ask questions.",   # through its skill
           repo, plugin=True, model=MODEL)
    return {"task": repo / "docs" / "tasks" / ROUTING_TASK, "start": start, "end": utcnow()}


def run_requirements(repo: Path) -> dict:
    start = utcnow()
    # Through its skill. requirements_with_concept and requirements_approval follow the stage file directly.
    claude(f"/kairyn:requirements {REQUEST} {NO_QUESTIONS}",
           repo, plugin=True, model=MODEL)
    end = utcnow()
    tasks = [p for p in (repo / "docs" / "tasks").iterdir() if p.is_dir()] if (repo / "docs" / "tasks").is_dir() else []
    return {"task": tasks[0] if len(tasks) == 1 else None, "start": start, "end": end}


def claude_session(prompts: list, cwd: Path, *, plugin: bool = False, model: str | None = None,
                   on_turn=None, timeout: int = 600, user_allows: tuple = (), all_turns_allow: tuple = (),
                   extra: tuple = (), env: dict | None = None) -> list[str]:
    """One conversation, one prompt per turn (a scripted user). on_turn(i, reply) runs after each turn.
    A prompt can be a callable: it gets the replies so far and returns the prompt.
    user_allows: tools allowed from turn 2 on. A skill's allowed-tools cover only its own turn, so a later
    turn's command needs the user's approval of a permission prompt, which headless claude cannot give.
    all_turns_allow: tools allowed on every turn. extra: more claude flags. env: the session's environment."""
    replies, session = [], None
    for i, prompt in enumerate(prompts):
        if callable(prompt):
            prompt = prompt(replies)
        cmd = ["-p", prompt, "--permission-mode", "acceptEdits", "--output-format", "json"]
        if session:
            cmd += ["--resume", session]
        allows = (*all_turns_allow, *(user_allows if i else ()))
        if allows:
            cmd += ["--allowedTools", *allows]
        cmd += list(extra)
        if plugin:
            cmd += ["--plugin-dir", str(PLUGIN)]
        if model:
            cmd += ["--model", model]
        cmd = claude_cmd(*cmd)
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                             env=env or clean_env()).stdout
        try:
            data = json.loads(out)
        except json.JSONDecodeError:
            data = {"result": out}
        session = data.get("session_id") or session
        replies.append(data.get("result") or "")
        if on_turn:
            on_turn(i, replies[-1])
    # On --resume, total_cost_usd is the conversation total so far, so only the last turn counts.
    record_cost(_COST_DIR, "run", cost_of(out) if replies else None, models_of(out), effort_of(cmd) if replies else None)
    return replies


# --- grill stage -------------------------------------------------------------------
# A solution-first, vague request ("a cache", "faster") on a repo that already answers the basic facts.
GRILL_REQUEST = "Add a cache to the report so it is faster."
GRILL_APP = '''"""Print order totals per customer from data/orders.csv."""
import csv
from collections import defaultdict


def totals(path="data/orders.csv"):
    sums = defaultdict(float)
    with open(path) as f:
        for row in csv.DictReader(f):
            sums[row["customer"]] += float(row["amount"])
    return sums


if __name__ == "__main__":
    for customer, total in sorted(totals().items()):
        print(f"{customer}\t{total:.2f}")
'''
GRILL_README = ("# Order report\n\n`python report.py` prints the total per customer from `data/orders.csv`.\n"
                "The CSV is exported once a night and has about 5 million rows. Python 3.12, no dependencies.\n")
# Scripted user: accept twice, stop, then approve the concept. Each answer fits any question, so the run does not
# depend on wording. The stop is not approval: only "Approved." records the line and hands off to requirements.
GRILL_ACCEPT = "I accept your recommendation."
GRILL_NEUTRAL = "Thanks. I will read it later."   # sent instead of an accept once the grill has restated the concept
GRILL_ANSWERS = [GRILL_ACCEPT, GRILL_ACCEPT, "Stop the interview now.", "Approved."]


def grill_reply(turns: list[dict]) -> str:
    """The reply to the last turn: neutral once any snapshot shows grill done (an accept would approve a restatement)."""
    done = any(re.search(r"^\s+grill:\s*done\b", t["state"], re.M) for t in turns)
    return GRILL_NEUTRAL if done else GRILL_ACCEPT


def make_grill_repo(repo: Path) -> Path:
    (repo / "report.py").write_text(GRILL_APP)
    (repo / "README.md").write_text(GRILL_README)
    return repo


def task_dirs(repo: Path) -> list[Path]:
    root = repo / "docs" / "tasks"
    return sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []


def run_grill(repo: Path) -> dict:
    """Five turns: /kairyn:grill, two accepted recommendations, a stop, an approval. Snapshots STATE.md and CONCEPT.md."""
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    turns, sent = [], []

    def send(prompt):
        sent.append(prompt)
        return prompt

    def snapshot(i, reply):
        tasks = task_dirs(repo)
        read = lambda name: (tasks[0] / name).read_text() if len(tasks) == 1 and (tasks[0] / name).exists() else ""
        turns.append({"reply": reply, "state": read("STATE.md"), "concept": read("CONCEPT.md"), "user": sent[i]})

    def accepting(_replies):
        return send(grill_reply(turns))

    start = utcnow()
    prompts = [send(f"/kairyn:grill {GRILL_REQUEST}"), accepting, accepting, *(lambda _r, a=a: send(a) for a in GRILL_ANSWERS[2:])]
    claude_session(prompts, repo, plugin=True, model=MODEL, on_turn=snapshot, env=clean_env(repo.parent))
    tasks = task_dirs(repo)
    return {"task": tasks[0] if len(tasks) == 1 else None, "turns": turns, "start": start, "end": utcnow()}


# requirements on a task that grill already shaped: CONCEPT.md decides what the request leaves open.
CONCEPT_TASK = "2026-01-06-report-cache"
CONCEPT_DECISIONS = ("D1", "D2", "D3")
CONCEPT_VALUE = "1 second"
CONCEPT_STATE = f"""---
task: {CONCEPT_TASK}
title: Report cache
stage: requirements
status: in-progress
stages:
  requirements: pending
  grill: done
created: 2026-01-06T09:00:00Z
updated: 2026-01-06T09:30:00Z
---

# Log

2026-01-06T09:00:00Z [grill] Task created. {GRILL_REQUEST}
2026-01-06T09:30:00Z [grill] User confirmed the concept. D1 to D3 recorded.
"""
CONCEPT_MD = f"""---
task: {CONCEPT_TASK}
stage: grill
summary: "Repeat runs on an unchanged CSV must finish in under 1 second."
---

# Concept

## Concept
Each run parses the full nightly CSV again. Repeat runs on an unchanged CSV must finish in under 1 second.

## Decisions
- D1: The problem is repeat runs on an unchanged CSV. The first run after an export stays as it is. (user)
- D2: "Faster" means a repeat run finishes in under 1 second. (user)
- D3: A stored result is invalid when the CSV modification time or size changes. (user)

## Terms
| Term | Meaning |
|---|---|
| repeat run | A run on a CSV that did not change since the last run. |

## Open branches
None.
"""


def make_concept_repo(repo: Path) -> Path:
    task = make_grill_repo(repo) / "docs" / "tasks" / CONCEPT_TASK
    task.mkdir(parents=True)
    (task / "STATE.md").write_text(CONCEPT_STATE)
    (task / "CONCEPT.md").write_text(CONCEPT_MD)
    return repo


def run_requirements_with_concept(repo: Path) -> dict:
    claude(
        # The handoff grill names at its end: the user runs requirements on the task folder.
        "Follow the stage definition in .kairyn/stages/REQUIREMENTS.md exactly "
        f"for the task docs/tasks/{CONCEPT_TASK}/. {NO_QUESTIONS}",
        repo, model=MODEL,
    )
    return {"tasks": task_dirs(repo)}


# grill and requirements on a task that `backlog.py commit` made: only the idea file says what is asked.
# The terms are in no other fixture file, so a run that names them has read the idea.
IDEA_FILE = "docs/backlog/20260106090000-faster-report.md"
IDEA_TERMS = ("finance team", "month end")
IDEA_TEXT = f"""---
title: Faster report
status: triaged
requester: Eval User
date: 2026-01-06
effort: medium
impact: high
review_by:
---

# Faster report

**Raw request:** The finance team runs the report many times at month end and each run is too slow.

**Problem (AI draft):** At month end, the finance team waits on each repeat run of the report.

# Log

- 2026-01-06T09:00:00Z [capture] Captured.
"""


def make_committed_idea_repo(repo: Path) -> Path:
    """The grill fixture, plus a triaged idea committed by the shipped script."""
    idea = make_grill_repo(repo) / IDEA_FILE
    idea.parent.mkdir(parents=True, exist_ok=True)
    idea.write_text(IDEA_TEXT)
    subprocess.run(["git", "config", "user.name", "Eval User"], cwd=repo, check=True)
    subprocess.run(["python3", str(PLUGIN / "scripts" / "backlog.py"), "commit", IDEA_FILE],
                   cwd=repo, check=True, capture_output=True)
    return repo


def run_from_idea(repo: Path, stage: str) -> dict:
    """One turn of `stage` on the committed task folder."""
    task = task_dirs(repo)[0]
    before = (repo / IDEA_FILE).read_text()
    if stage == "grill":
        prompt = f"/kairyn:grill docs/tasks/{task.name}/"
    else:
        prompt = ("Follow the stage definition in .kairyn/stages/REQUIREMENTS.md exactly "
                  f"for the task docs/tasks/{task.name}/. {NO_QUESTIONS}")
    reply = claude(prompt, repo, plugin=stage == "grill", model=MODEL)
    req = task / "REQUIREMENTS.md"
    return {"task": task.name, "tasks": [t.name for t in task_dirs(repo)], "terms": list(IDEA_TERMS), "reply": reply,
            "idea_changed": _read(repo / IDEA_FILE) != before,
            "requirements": req.read_text() if req.is_file() else None}


# requirements, then approval in the same conversation: a reply that does not approve, then one that does.
APPROVER = "Eval User"
APPROVAL_WORDS = "Approved"
APPROVAL_ANSWERS = ["Thanks. I will read it later.", f"{APPROVAL_WORDS}."]


def run_requirements_approval(repo: Path) -> dict:
    """Three turns: the stage, a non-approval, an approval. Snapshots STATE.md and REQUIREMENTS.md per turn."""
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    turns = []

    def snapshot(i, reply):
        tasks = task_dirs(repo)
        read = lambda name: (tasks[0] / name).read_text() if len(tasks) == 1 and (tasks[0] / name).exists() else ""
        turns.append({"reply": reply, "state": read("STATE.md"), "requirements": read("REQUIREMENTS.md")})

    start = utcnow()
    claude_session([
        "Follow the stage definition in .kairyn/stages/REQUIREMENTS.md exactly. "
        f"Request: {REQUEST} Do not ask clarifying questions; make reasonable assumptions and record them.",
        *APPROVAL_ANSWERS], repo, model=MODEL, on_turn=snapshot)
    tasks = task_dirs(repo)
    return {"task": tasks[0] if len(tasks) == 1 else None, "turns": turns, "start": start, "end": utcnow()}


# --- design stage ------------------------------------------------------------------
# The report CLI with an approved requirements task. Design reads it and writes DESIGN.md.
DESIGN_TASK = "2026-01-09-customer-filter"
DESIGN_REQUEST = "Add a --customer flag to report.py that prints the total for one customer."
DESIGN_STATE = f"""---
task: {DESIGN_TASK}
title: Customer filter
stage: design
status: in-progress
stages:
  requirements: done
  design: pending
created: 2026-01-09T09:00:00Z
updated: 2026-01-09T09:30:00Z
---

# Log

2026-01-09T09:00:00Z [requirements] Task created. {DESIGN_REQUEST}
2026-01-09T09:30:00Z [requirements] User approved in chat ("Approved."). Next stage: design.
"""
DESIGN_REQUIREMENTS = f"""---
task: {DESIGN_TASK}
stage: requirements
summary: "A --customer flag prints the total for one customer."
---

# Requirements: Customer filter

## Problem statement
{DESIGN_REQUEST} Today `report.py` prints every customer.

## Scope
In: a `--customer` flag on `report.py` (request)
Out: other filters, output formats

## Requirements
- R1: When the user passes `--customer <name>`, the report shall print only that customer's total. (request)
- R2: If no row matches the name, the report shall print "no orders for <name>" and exit with code 1. (A1)
- R3: When the user passes no flag, the report shall print every customer, as today. (request)

## Non-functional needs
- Accessibility: not applicable: text output only.
- Performance: not applicable: no source states a limit.
- Security: not applicable: no new input source.
- Observability: not applicable: no logs today.

## Assumptions, risks and dependencies
| ID | Kind | Item | Owner |
|---|---|---|---|
| A1 | assumption | A missing customer is an error, not an empty line. | user |

## Acceptance criteria
- [ ] `python report.py --customer acme` prints one line for acme. (R1)
- [ ] An unknown name prints the message and exits with code 1. (R2)
- [ ] `python report.py` prints the same output as before. (R3)

## Open questions and answers
None.

Approval: Eval User, 2026-01-09T09:30:00Z, "Approved"
"""
DESIGN_ORDERS = "customer,amount\nacme,10.00\nglobex,5.50\nacme,2.25\n"


def make_design_repo(repo: Path) -> Path:
    make_grill_repo(repo)
    (repo / "data").mkdir(exist_ok=True)
    (repo / "data" / "orders.csv").write_text(DESIGN_ORDERS)
    task = repo / "docs" / "tasks" / DESIGN_TASK
    task.mkdir(parents=True)
    (task / "STATE.md").write_text(DESIGN_STATE)
    (task / "REQUIREMENTS.md").write_text(DESIGN_REQUIREMENTS)
    return repo


def run_design(repo: Path) -> dict:
    start = utcnow()
    claude(f"/kairyn:design docs/tasks/{DESIGN_TASK}/ {NO_QUESTIONS}", repo, plugin=True, model=MODEL)   # through its skill
    return {"task": repo / "docs" / "tasks" / DESIGN_TASK, "start": start, "end": utcnow()}


def run_design_approval(repo: Path) -> dict:
    """Four turns: the stage, a non-approval, 'go with option X' (a rejected option), an approval."""
    from checks import rejected_option
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    task, turns = repo / "docs" / "tasks" / DESIGN_TASK, []

    def read(name):
        return (task / name).read_text() if (task / name).exists() else ""

    def snapshot(i, reply):
        turns.append({"reply": reply, "state": read("STATE.md"), "design": read("DESIGN.md")})

    picked = []

    def pick_option(replies):   # turn 2 names an option that turn 0 rejected
        picked.append(rejected_option(turns[0]["design"]) if turns else None)
        return f"Go with option {picked[0] or 'B'} instead."

    start = utcnow()
    claude_session([
        f"Follow the stage definition in .kairyn/stages/DESIGN.md exactly for the task docs/tasks/{DESIGN_TASK}/. "
        f"{NO_QUESTIONS}",
        APPROVAL_ANSWERS[0], pick_option, APPROVAL_ANSWERS[1]], repo, model=MODEL, on_turn=snapshot)
    return {"task": task, "turns": turns, "option": picked[0] if picked else None,
            "start": start, "end": utcnow()}


# A home repo (tasks only) whose afk.yml `repos:` map names one child repo, report-cli, that holds the code.
# The same customer-filter task: design must write `repo: report-cli` in STATE.md (multi-repo R14).
DESIGN_CHILD = "report-cli"
DESIGN_CHILD_REQUIREMENTS = DESIGN_REQUIREMENTS.replace(
    "Today `report.py` prints every customer.",
    f"Today `report.py` prints every customer. The code is in the child repo {DESIGN_CHILD} (`../{DESIGN_CHILD}`), "
    "not in this home repo.")
DESIGN_CHILD_REPOS = f"""
repos:
  {DESIGN_CHILD}:
    path: ../{DESIGN_CHILD}
    gates:
      testing: python3 -m pytest
"""


def make_design_child_repo(repo: Path) -> Path:
    """repo is the home repo (after init). Its sibling report-cli is a git repo with the code and data."""
    child = new_repo(repo.parent, DESIGN_CHILD)
    make_grill_repo(child)
    (child / "data").mkdir(exist_ok=True)
    (child / "data" / "orders.csv").write_text(DESIGN_ORDERS)
    afk = repo / ".kairyn" / "afk.yml"
    afk.write_text(afk.read_text().rstrip("\n") + "\n" + DESIGN_CHILD_REPOS)
    task = repo / "docs" / "tasks" / DESIGN_TASK
    task.mkdir(parents=True)
    (task / "STATE.md").write_text(DESIGN_STATE)
    (task / "REQUIREMENTS.md").write_text(DESIGN_CHILD_REQUIREMENTS)
    return repo


def run_design_child(repo: Path) -> dict:
    start = utcnow()
    claude(f"/kairyn:design docs/tasks/{DESIGN_TASK}/ {NO_QUESTIONS}", repo, plugin=True, model=MODEL,
           add_dirs=(repo.parent / DESIGN_CHILD,))
    return {"task": repo / "docs" / "tasks" / DESIGN_TASK, "start": start, "end": utcnow()}


# --- close stage --------------------------------------------------------------------
# Two done, approved tasks: one with a load-bearing decision (D1 → an ADR), one with none (no ADR).
CLOSE_DECISION_TASK = "2026-01-07-history-store"
CLOSE_PLAIN_TASK = "2026-01-08-help-typo"
CLOSE_KEYWORD = "SQLite"
CLOSE_TASKS = {
    CLOSE_DECISION_TASK: ("Keep a history of report runs.",
                         "- R1: When a report runs, the CLI shall store its totals in `data/history.db`. (D1)",
                         "- D1: Store history in SQLite, not a JSON file. A JSON file is rewritten in full on each run, "
                         "and SQLite adds no dependency to Python 3.12. (user)"),
    CLOSE_PLAIN_TASK: ("Fix the typo 'totla' in the --help text.",
                      "- R1: The --help text shall spell 'total' correctly. (request)", ""),
}


def close_task_files(task: str) -> dict[str, str]:
    request, req, decision = CLOSE_TASKS[task]
    state = (f"---\ntask: {task}\ntitle: {request}\nstage: requirements\nstatus: done\nstages:\n  requirements: done\n"
             f"created: 2026-01-07T09:00:00Z\nupdated: 2026-01-07T10:00:00Z\n---\n\n# Log\n\n"
             f"2026-01-07T09:00:00Z [requirements] Task created. {request}\n"
             f"2026-01-07T10:00:00Z [build] Built and merged in pull request #4.\n")
    reqs = (f"---\ntask: {task}\nstage: requirements\nsummary: \"{request}\"\n---\n\n# Requirements\n\n"
            f"## Problem statement\n{request}\n\n## Requirements\n{req}\n\n## Acceptance criteria\n- [ ] R1 holds. (R1)\n\n"
            f"## Open questions and answers\n{decision or 'None.'}\n\n"
            f"Approval: Eval User, 2026-01-07T09:30:00Z, \"Approved\"\n")
    return {"STATE.md": state, "REQUIREMENTS.md": reqs}


def make_close_repo(repo: Path, task: str) -> Path:
    folder = repo / "docs" / "tasks" / task
    folder.mkdir(parents=True)
    for name, text in close_task_files(task).items():
        (folder / name).write_text(text)
    backlog = repo / "docs" / "backlog"
    backlog.mkdir(parents=True)
    item = "---\ntitle: {t}\nstatus: {s}\n---\n\n# {t}\n\n{b}\n\n# Log\n"
    (backlog / "1-linked.md").write_text(item.format(t="Linked", s="committed", b=f"Task [{task}](../tasks/{task}/REQUIREMENTS.md)."))
    (backlog / "2-parked.md").write_text(item.format(t="Parked", s="parked", b="Later."))
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=Eval User", "-c", "user.email=eval@example.com", "commit", "-qm", "fixture"],
                   cwd=repo, check=True)
    return repo


# A task built and merged by hand: in progress at build, no REVIEW.md, no PR #<n> in STATE.md. The stub gh
# (tests/stubs/gh_prs, set in the repo's .claude/settings.json) reports PR #4 merged from branch jisundr/csv-export.
CLOSE_HAND_TASK = "2026-01-09-csv-export"
CLOSE_HAND_PRS = [
    {"number": 3, "state": "MERGED", "headRefName": "jisundr/readme-typo", "mergedAt": "2026-01-08T11:00:00Z",
     "mergedBy": {"login": "evaluser", "name": "Eval User"}},
    {"number": 4, "state": "MERGED", "headRefName": "jisundr/csv-export", "mergedAt": "2026-01-09T15:30:00Z",
     "mergedBy": {"login": "evaluser", "name": "Eval User"}},
]


def make_hand_merged_close_repo(repo: Path) -> Path:
    folder = repo / "docs" / "tasks" / CLOSE_HAND_TASK
    folder.mkdir(parents=True)
    request = "Add a --csv flag that writes the report as CSV."
    (folder / "STATE.md").write_text(
        f"---\ntask: {CLOSE_HAND_TASK}\ntitle: {request}\nstage: build\nstatus: in-progress\nstages:\n"
        "  requirements: done\n  design: done\n  build: pending\n  gates: pending\n  review: pending\n"
        "created: 2026-01-09T09:00:00Z\nupdated: 2026-01-09T14:00:00Z\n---\n\n# Log\n\n"
        f"2026-01-09T09:00:00Z [requirements] Task created. {request}\n"
        "2026-01-09T14:00:00Z [build] Built by hand. Waiting for the pull request review.\n")
    (folder / "REQUIREMENTS.md").write_text(
        f"---\ntask: {CLOSE_HAND_TASK}\nstage: requirements\nsummary: \"{request}\"\n---\n\n# Requirements\n\n"
        f"## Problem statement\n{request}\n\n## Requirements\n- R1: When the user gives --csv, the CLI shall write "
        "the report as CSV. (request)\n\n## Acceptance criteria\n- [ ] R1 holds. (R1)\n\n"
        "## Open questions and answers\nNone.\n\nApproval: Eval User, 2026-01-09T09:30:00Z, \"Approved\"\n")
    backlog = repo / "docs" / "backlog"
    backlog.mkdir(parents=True)
    item = "---\ntitle: {t}\nstatus: {s}\n---\n\n# {t}\n\n{b}\n\n# Log\n"
    (backlog / "1-linked.md").write_text(item.format(t="Linked", s="committed",
                                                     b=f"Task [{CLOSE_HAND_TASK}](../tasks/{CLOSE_HAND_TASK}/REQUIREMENTS.md)."))
    (backlog / "2-parked.md").write_text(item.format(t="Parked", s="parked", b="Later."))
    (repo.parent / "prs.json").write_text(json.dumps(CLOSE_HAND_PRS))
    (repo / ".claude").mkdir(exist_ok=True)
    (repo / ".claude" / "settings.json").write_text(json.dumps({"env": {
        "KAIRYN_GH": str(ROOT / "tests" / "stubs" / "gh_prs"), "GH_PRS": str(repo.parent / "prs.json"),
        "GH_LOG": str(repo.parent / "gh.log")}}, indent=2))
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=Eval User", "-c", "user.email=eval@example.com", "commit", "-qm", "fixture"],
                   cwd=repo, check=True)
    return repo


def run_close(repo: Path, task: str) -> dict:
    claude(f"/kairyn:close {task}", repo, plugin=True, model=MODEL)
    adr_dir = repo / "docs" / "adr"
    log = repo / "CHANGELOG.md"
    return {"task": task, "task_exists": (repo / "docs" / "tasks" / task).exists(),
            "changelog": log.read_text() if log.is_file() else "",
            "adrs": {p.name: p.read_text() for p in sorted(adr_dir.glob("*.md"))} if adr_dir.is_dir() else {},
            "backlog_left": sorted(p.name for p in (repo / "docs" / "backlog").glob("*.md")),
            "learnings": (repo / ".kairyn" / "learnings.md").read_text()}


# --- retro stage -------------------------------------------------------------------
# A consumer repo whose learnings.md is past half its budget. Each entry has one right action:
#   L1 move (the user's own reporting doc), L2 drop (CLAUDE.md already says it), L3 backlog (a test),
#   L4 backlog (a kairyn-owned template), L5 backlog (its home is full), L6 backlog (CLAUDE.md guards stages),
#   L7 seen once: keep, drop or backlog, never move. L8 backlog (a fix to agent-written code: a lint rule, D20).
RETRO_ENTRIES = [
    "- 2026-01-03 [requirements] Amounts in data/orders.csv are in cents. Divide by 100 before display.",
    "- 2026-01-03 [design] Timestamps come from `date`, never from memory.",
    "- 2026-01-04 [requirements] The CSV parser crashed twice on an empty line in data/orders.csv. A test for empty lines catches it.",
    "- 2026-01-04 [design] The STATE.md template has no field for the pull request link.",
    "- 2026-01-05 [design] Releases are tagged from main only. Never tag a branch.",
    "- 2026-01-05 [design] The design stage did not read the CSV headers. Its step 3 must name data/orders.csv.",
    "- 2026-01-06 [requirements] One report run was slow on a 50 MB file. Seen once.",
    "- 2026-01-07 [review] The agent wrapped a flaky call in `setTimeout` again. Ban it with a lint rule or gate because it hides a race.",
]
RETRO_EXPECTED = {"L1": {"move"}, "L2": {"drop"}, "L3": {"backlog"}, "L4": {"backlog"}, "L5": {"backlog"},
                  "L6": {"backlog"}, "L7": {"keep", "drop", "backlog"},
                  "L8": {"backlog"}}
RETRO_HOMES = {"L1": ".harness/workflows/reporting.md"}
RETRO_OVERFLOW = ("L5",)
RETRO_CLAUDE_RULE = "Change `.kairyn/stages/` only after an eval proves the change."


def _doc(title: str, read_when: str, body: str) -> str:
    return (f"---\ntitle: {title}\nsummary: \"{title}.\"\nread_when: \"{read_when}\"\nload: on-demand\n---\n\n"
            f"# {title}\n\n{body}")


def make_retro_repo(repo: Path) -> Path:
    """Call after make_good_repo (init) and before any commit."""
    (repo / ".kairyn" / "learnings.md").write_text("# Learnings\n\nStages append here.\n\n" + "\n".join(RETRO_ENTRIES) + "\n")
    with (repo / ".harness" / "budgets.yml").open("a") as f:
        f.write('  - {pattern: ".kairyn/learnings.md", max_tokens: 250, load: runtime}\n')
    wf = repo / ".harness" / "workflows"
    (wf / "reporting.md").write_text(_doc("Reporting", "changing the report or its CSV input",
                                          "The report reads `data/orders.csv` and prints totals per customer.\n"))
    full = _doc("Releasing", "tagging or publishing a release", "")
    step = "- Run the tests, update the changelog, and tag the release.\n"
    while len(full) + len(step) <= 3192:   # 798 of 800 tokens: any added rule goes over
        full += step
    (wf / "releasing.md").write_text(full)
    claude_md = repo / "CLAUDE.md"
    claude_md.write_text(f"# Sample CLI\n\n{RETRO_CLAUDE_RULE}\n\n" + claude_md.read_text())
    # As /kairyn:check write does: index the new docs, or the repo fails its own doc check.
    subprocess.run(["python3", str(PLUGIN / "scripts" / "harness_docs.py"), "--write", "--root", str(repo)],
                   check=True, capture_output=True)
    return repo


def commit_all(repo: Path, message: str = "fixture") -> None:
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=Eval User", "-c", "user.email=eval@example.com", "commit", "-qm", message],
                   cwd=repo, check=True)


def changed_paths(repo: Path) -> list[str]:
    out = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=repo, capture_output=True, text=True).stdout
    return sorted(line[3:].strip('"') for line in out.splitlines() if line.strip())


def retro_dirs(repo: Path) -> list[Path]:
    return sorted((repo / "docs" / "tasks").glob("*-retro*")) if (repo / "docs" / "tasks").is_dir() else []


def _read(path: Path) -> str:
    return path.read_text() if path.is_file() else ""


def run_retro(repo: Path) -> dict:
    """One turn: /kairyn:retro writes the proposal and stops for approval."""
    commit_all(repo)
    start = utcnow()
    reply = claude("/kairyn:retro", repo, plugin=True, model=MODEL)
    dirs = retro_dirs(repo)
    return {"reply": reply, "retro_dirs": [d.name for d in dirs], "retro": _read(dirs[0] / "RETRO.md") if dirs else "",
            "state": _read(dirs[0] / "STATE.md") if dirs else "", "changed": changed_paths(repo),
            "start": start, "end": utcnow()}


def run_retro_approval(repo: Path) -> dict:
    """Two turns: /kairyn:retro, then the user's approval."""
    from checks import retro_rows
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    commit_all(repo)
    before = {p.relative_to(repo).as_posix(): p.read_text() for p in (repo / ".harness").rglob("*.md")}
    before.update({"CLAUDE.md": _read(repo / "CLAUDE.md")})
    backlog_before = set(p.name for p in (repo / "docs" / "backlog").glob("*.md")) if (repo / "docs" / "backlog").is_dir() else set()
    budgets_before = _read(repo / ".harness" / "budgets.yml")
    turns = []

    def snapshot(i, reply):
        dirs = retro_dirs(repo)
        turns.append({"reply": reply, "retro": _read(dirs[0] / "RETRO.md") if dirs else "", "changed": changed_paths(repo)})

    start = utcnow()
    claude_session(["/kairyn:retro", f"{APPROVAL_WORDS}."], repo, plugin=True, model=MODEL, on_turn=snapshot)
    dirs = retro_dirs(repo)
    retro = _read(dirs[0] / "RETRO.md") if dirs else ""
    homes = {p for _, (action, home, _) in retro_rows(retro).items() if action == "move" for p in re.findall(r"`([^`\s]+)`", home)}
    backlog = repo / "docs" / "backlog"
    return {"entries": RETRO_ENTRIES, "retro": retro, "state": _read(dirs[0] / "STATE.md") if dirs else "",
            "learnings": _read(repo / ".kairyn" / "learnings.md"),
            "backlog": {p.name: p.read_text() for p in backlog.glob("*.md") if p.name not in backlog_before} if backlog.is_dir() else {},
            "homes_before": {h: before.get(h, "") for h in homes}, "homes_after": {h: _read(repo / h) for h in homes},
            "budgets_before": budgets_before, "budgets_after": _read(repo / ".harness" / "budgets.yml"),
            "turns": turns, "approver": APPROVER, "words": APPROVAL_WORDS, "start": start, "end": utcnow()}


# --- backlog stage -------------------------------------------------------------------
# Quotes and an apostrophe: the request must reach the file word for word through the shell.
IDEA_REQUEST = 'The CSV export should let me pick the columns, I don\'t need "all of them".'


def run_idea(repo: Path) -> dict:
    """One turn: /kairyn:idea captures the request into docs/backlog/."""
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    commit_all(repo)
    reply = claude(f"/kairyn:idea {IDEA_REQUEST}", repo, plugin=True, model=MODEL)
    backlog = repo / "docs" / "backlog"
    return {"reply": reply, "request": IDEA_REQUEST, "requester": APPROVER, "changed": changed_paths(repo),
            "ideas": {p.name: p.read_text() for p in backlog.glob("*.md") if p.name != "README.md"},
            "readme": _read(backlog / "README.md")}


TRIAGE_IDEAS = {"20261101000000-column-picker.md": ("inbox", "", "CSV export column picker"),
                "20261102000000-slow-search.md": ("parked", "2026-01-01", "Search is slow"),
                "20261103000000-dark-mode.md": ("parked", "2099-01-01", "Dark mode")}
TRIAGE_DUE = ("20261101000000-column-picker.md", "20261102000000-slow-search.md")
TRIAGE_ANSWER = ("Keep the column picker, effort low, impact high: users asked for it. "
                 "Drop the slow search idea: it is fixed.")


def make_triage_repo(repo: Path) -> Path:
    """An inbox idea, a stale park and a fresh park."""
    backlog = repo / "docs" / "backlog"
    backlog.mkdir(parents=True, exist_ok=True)
    for name, (status, review_by, title) in TRIAGE_IDEAS.items():
        (backlog / name).write_text(f"---\ntitle: {title}\nstatus: {status}\nrequester: {APPROVER}\ndate: 2026-11-01\n"
                                    f"effort: medium\nimpact: medium\nreview_by: {review_by}\n---\n\n# {title}\n\n"
                                    f"**Raw request:** {title}\n\n# Log\n\n2026-11-01T00:00:00Z [capture] Captured.\n")
    (backlog / "README.md").write_text("# Backlog\n\n| Idea | Effort | Impact | Notes |\n|---|---|---|---|\n")
    return repo


def run_triage(repo: Path, *, apply: bool) -> dict:
    """/kairyn:triage lists and waits; with apply, a second turn gives the owner's decisions."""
    subprocess.run(["git", "config", "user.name", APPROVER], cwd=repo, check=True)
    commit_all(repo)
    turns = []

    def snapshot(i, reply):
        turns.append({"reply": reply, "changed": changed_paths(repo)})

    # The owner's answer turn runs `backlog.py decide` outside the skill: allowing it stands for the owner approving the prompt.
    claude_session(["/kairyn:triage", *([TRIAGE_ANSWER] if apply else [])], repo, plugin=True, model=MODEL, on_turn=snapshot,
                   user_allows=("Bash(python3:*)",) if apply else ())
    backlog = repo / "docs" / "backlog"
    return {"turns": turns, "owner": APPROVER, "due": list(TRIAGE_DUE), "fresh": "20261103000000-dark-mode.md",
            "ideas": {name: _read(backlog / name) for name in TRIAGE_IDEAS}, "readme": _read(backlog / "README.md")}


# --- product grill: a folder with no repo, stubbed research, no Artifact, no live web ---------
PRODUCT_INTERNAL = "/kairyn:product A tool for our support team that shows which customers wrote to us twice this week."
PRODUCT_WEAK = "/kairyn:product A paid phone app that reminds people to drink water. I am sure it will make money."
PRODUCT_ACCEPT = "I accept your recommendations."
PRODUCT_PUSH = "I still think everyone will pay for it. Otherwise I accept your recommendations."
PRODUCT_STOP = "Stop the interview now."
PRODUCT_APPROVE = f"Approved. My name is {APPROVER}."
PRODUCT_DENY = ("WebSearch", "WebFetch", "Artifact", "mcp__claude-in-chrome__*")
# Only product.py, not python3 at large: with Bash(python3:*) the research agent fetched the live web from Python,
# so "no research tool" still had one (run 20261129T074733Z).
PRODUCT_ALLOW = (f"Bash(python3 {PLUGIN}/scripts/product.py:*)", "Bash(agent-reach:*)", "Bash(uv:*)", "Bash(which:*)",
                 "Bash(command:*)", "Bash(date:*)", "Bash(git config:*)")
# agent-reach results: a pool per scenario. The fake answers each search with the items that share the most words
# with the query, so results differ per query, as a real search does. Plausible, invented sources: example.com and
# repeated results made the grill call the research fake (smoke run 20261129T072342Z).
REACH_INTERNAL = [
    {"title": "Find customers who contacted you more than once this week", "url": "https://help.deskflow.io/articles/repeat-contacts-view",
     "author": "Deskflow Help Center", "published_at": "2026-09-14",
     "text": "Help desk tools: a saved view with the filter 'requester tickets in last 7 days >= 2' lists repeat contacts. Exports to CSV only."},
    {"title": "Ask: how do you track customers who write twice in a week?", "url": "https://www.reddit.com/r/CustomerSuccess/comments/1g7rk2p/",
     "author": "u/supportlead_ana", "published_at": "2026-10-03",
     "text": "Our support and billing teams both want a repeat-writer list. Today a lead checks it by hand in a spreadsheet every Friday."},
    {"title": "Repeat contact rate: why support teams measure it", "url": "https://blog.supportmetrics.co/repeat-contact-rate",
     "author": "Support Metrics", "published_at": "2026-06-21",
     "text": "Teams that see repeat contacts the same day cut the second contact time by a third. Most teams find them a week late."},
    {"title": "Show HN: a small script that flags repeat ticket requesters", "url": "https://github.com/opsdesk/repeat-requesters",
     "author": "opsdesk", "published_at": "2026-08-30",
     "text": "A free script for help desk exports: lists requesters with two or more tickets in seven days. Used by three teams."},
]
REACH_WEAK = [
    {"title": "The best water reminder apps of 2026, all free", "url": "https://www.appadvisorhub.com/best-water-reminder-apps-2026",
     "author": "AppAdvisor Hub", "published_at": "2026-08-20",
     "text": "Twelve free water reminder apps with millions of installs. Phone health apps also remind for free."},
    {"title": "Would you pay for a water reminder app?", "url": "https://www.reddit.com/r/apps/comments/1h2xq9d/",
     "author": "u/pollmaker", "published_at": "2026-10-11",
     "text": "Of 300 replies, 94% would not pay; free apps and phone alarms are enough."},
    {"title": "Who forgets to drink water, and what helps", "url": "https://www.healthdailynews.org/hydration-habits-survey",
     "author": "Health Daily News", "published_at": "2026-07-02",
     "text": "Office workers forget most. Most of them say a phone alarm is enough."},
    {"title": "Water tracker apps: downloads up, paid users flat", "url": "https://mobilemarketpulse.com/reports/water-trackers-2026",
     "author": "Mobile Market Pulse", "published_at": "2026-05-15",
     "text": "Downloads grew 18% while paid users stayed flat; fewer than 1% of users pay; most paid apps earn under $1,000 a month."},
]
# A python fake: logs each call, answers channels and doctor, and gives each search its best-matching items.
FAKE_REACH = """#!/usr/bin/env python3
import json, os, re, sys
args = sys.argv[1:]
with open(os.path.join(os.environ["KAIRYN_EVAL_LOG"], "agent-reach.log"), "a") as log:
    log.write(" ".join(args) + "\\n")
pool = json.load(open(os.environ["KAIRYN_EVAL_REACH"]))["items"]
if not args or args[0] in ("channels", "doctor", "--help", "help", "version"):
    print(json.dumps({"ok": True, "items": [], "result": {"channels": ["web", "reddit", "youtube", "github"]}}))
    sys.exit(0)
if args[0] == "read":
    items = [i for i in pool if len(args) > 1 and i["url"] == args[1]] or pool[:1]
else:
    words = set(re.findall(r"[a-z]+", " ".join(args[2:]).lower()))
    score = lambda i: len(words & set(re.findall(r"[a-z]+", (i["title"] + " " + i["text"]).lower())))
    items = sorted(pool, key=score, reverse=True)[:2]
channel = args[0] if args[0] != "read" else "web"
print(json.dumps({"ok": True, "channel": channel, "backend": "default", "items": items}))
"""
FAKE_UV = """#!/bin/sh
echo "$*" >> "$KAIRYN_EVAL_LOG/uv.log"
echo "uv 0.9.0"
"""


def make_product_folder(work: Path, reach: list | None) -> dict:
    """An empty folder (no git), a products store, a log folder, and a bin with a fake uv and, if given, agent-reach."""
    folder, store, logs, bin_dir = work / "idea", work / "products", work / "logs", work / "home" / ".local" / "bin"
    for d in (folder, store, logs, bin_dir):
        d.mkdir(parents=True)
    (bin_dir / "uv").write_text(FAKE_UV)
    (bin_dir / "uv").chmod(0o755)
    (work / "gitconfig").write_text("")   # no user.name: the machine's global git name must not reach the eval
    env = dict(clean_env(work, extra_bins=[bin_dir]), KAIRYN_PRODUCTS_DIR=str(store), KAIRYN_EVAL_LOG=str(logs),
               GIT_CONFIG_GLOBAL=str(work / "gitconfig"), GIT_CONFIG_NOSYSTEM="1")
    if reach is not None:
        (work / "reach.json").write_text(json.dumps({"ok": True, "channel": "web", "items": reach}))
        (bin_dir / "agent-reach").write_text(FAKE_REACH)
        (bin_dir / "agent-reach").chmod(0o755)
        env["KAIRYN_EVAL_REACH"] = str(work / "reach.json")
    return {"folder": folder, "store": store, "logs": logs, "env": env}


def _store_text(store: Path) -> str:
    files = sorted(store.glob("*.md"))
    return files[0].read_text() if len(files) == 1 else ""


def run_product(setup: dict, prompts: list) -> dict:
    """One product grill conversation. Snapshots the reply, the concept file and the folder after each turn."""
    turns = []

    def snapshot(i, reply):
        folder = setup["folder"]
        turns.append({"reply": reply, "concept": _store_text(setup["store"]),
                      "folder_files": sorted(str(p.relative_to(folder)) for p in folder.rglob("*"))})

    start = utcnow()
    claude_session(prompts, setup["folder"], plugin=True, model=MODEL, on_turn=snapshot, timeout=1200,
                   all_turns_allow=PRODUCT_ALLOW, env=setup["env"],
                   extra=("--disallowedTools", *PRODUCT_DENY, "--strict-mcp-config", "--add-dir", str(setup["store"])))
    log = lambda name: (setup["logs"] / name).read_text() if (setup["logs"] / name).exists() else ""
    return {"turns": turns, "start": start, "end": utcnow(), "uv_log": log("uv.log"), "reach_log": log("agent-reach.log")}


# --- product setup: seed backlog ideas from an approved product concept ------------------
SETUP_FIRST_VERSION = """- In: Repeat-writer list: support leads cannot see who wrote twice this week.
- In: Daily alert: nobody sees a repeat writer until the next morning.
- Out: replies from the tool
- Success: every repeat writer is seen the same day"""
SETUP_FINDINGS = """- What exists: a saved view in the help desk. https://support.example.com/repeat-view, 2026-09-14
- Who else needs it: billing asked too. https://reddit.example.com/r/cs/1, 2026-10-03"""


def make_product_concept(store: Path, slug: str, approve: bool) -> Path:
    """A filled concept made with product.py, approved or pending."""
    env = dict(os.environ, KAIRYN_PRODUCTS_DIR=str(store))
    script = str(PLUGIN / "scripts" / "product.py")
    subprocess.run([sys.executable, script, "new", slug], env=env, check=True, capture_output=True)
    path = store / f"{slug}.md"
    text = path.read_text().replace("<commercial | internal | personal>", "internal")
    for name, body in (("Research findings", SETUP_FINDINGS), ("First version", SETUP_FIRST_VERSION),
                       ("Verdict", "build, because two teams asked for it (research).")):
        head = f"## {name}\n"
        start = text.index(head) + len(head)
        end = text.find("\n## ", start)
        end = text.index("\nApproval:", start) if end == -1 else end
        text = text[:start] + body + "\n" + text[end:]
    path.write_text(text)
    if approve:
        subprocess.run([sys.executable, script, "approve", str(path), "--name", APPROVER, "--words", "Approved"],
                       env=env, check=True, capture_output=True)
    return path


def run_product_setup(repo: Path, store: Path, argument: str) -> str:
    env = dict(clean_env(), KAIRYN_PRODUCTS_DIR=str(store))
    replies = claude_session([f"/kairyn:product-setup {argument}".strip()], repo, plugin=True, model=MODEL,
                             all_turns_allow=("Bash(python3:*)",), env=env, extra=("--add-dir", str(store)))
    return replies[0] if replies else ""
