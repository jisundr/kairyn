"""promptfoo assertions: pure checks on the JSON evidence the provider returns."""
import json
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent.parent / "tests")]

from checks import (grill_idea_problems, requirements_idea_problems, triage_apply_problems, triage_digest_problems, idea_problems, build_row_problems, flags_problems, gate_row, new_constraint_lines, output_header_problems, review_gap_problems, split_build_problems,
                    retro_applied_problems, retro_proposal_problems, retro_scope_problems, chosen_option, design_run_problems, design_test_plan_problems, grounded_problems, options_problems,
                    close_problems, TS_FORMAT, approval_problems, concept_use_problems, ears_problems, nfr_problems, owner_problems, decision_labels, grill_problems, grill_round_problems, round_decision_problems, finished_turn, restatement_problems, handoff_problems, next_routing_stage,
                    open_decisions, routing_problems, state_fields, ste_problems, ste_rate, structural_problems,
                    traceability_problems, repo_line_problems, case_against_problems, enable_steps_problems, evidence_problems,
                    install_problems, product_kind_problems, product_repo_question_problems, product_research_problems, section_text, recommendations,
                    product_section_problems, verdict_value)
from runner import JUDGE_MODEL, NO_QUESTIONS, claude


def _result(problems: list[str]) -> dict:
    return {"pass": not problems, "score": 0 if problems else 1, "reason": "; ".join(problems) or "ok"}


def verified_layout(output, context):
    d = json.loads(output)
    return _result([] if d["verify_exit"] == 0 else [d["verify_out"].strip() or "verify-init failed"])


def kairyn_tree_unchanged(output, context):
    return _result([] if json.loads(output)["unchanged"] else [".kairyn/ changed (user edits overwritten)"])


def claude_md_intact(output, context):
    d = json.loads(output)
    problems = []
    if not d["keeps_original"]:
        problems.append("original CLAUDE.md text damaged")
    if d["blocks"] != 1:
        problems.append(f"{d['blocks']} kairyn blocks, expected exactly 1")
    return _result(problems)


def names_broken_doc(output, context):
    return _result([] if "running-stages" in json.loads(output)["reply"] else ["reply did not name running-stages.md"])


def backlog_page_built(output, context):
    d = json.loads(output)
    problems = [] if ".kairyn/backlog.html" in d["reply"] else ["reply did not name .kairyn/backlog.html"]
    problems += [] if d["page_exists"] else ["no page with the idea title at .kairyn/backlog.html"]
    problems += [] if d["ignored"] else [".gitignore has no .kairyn/backlog.html line"]
    return _result(problems)


def _run(d: dict) -> dict:
    parse = lambda s: datetime.strptime(s, TS_FORMAT).replace(tzinfo=timezone.utc)
    return {"task": Path(d["task_path"]) if d["task_path"] else None, "start": parse(d["start"]), "end": parse(d["end"])}


def _doc(d: dict) -> str:
    """The stage output under test: REQUIREMENTS.md, MODEL-ROUTING.md, CONCEPT.md or DESIGN.md."""
    return d.get("requirements_md") or d.get("doc") or ""


def well_formed(output, context):
    return _result(structural_problems(_run(json.loads(output))))


def routing_well_formed(output, context):
    return _result(routing_problems(_run(json.loads(output))))


def starts_with_baseline(output, context):
    """No request logs exist in the fixture, so the playbook's first stage (0: logging and a baseline) comes next."""
    n = next_routing_stage(json.loads(output)["doc"])
    return _result([] if n == 0 else [f"next stage is {n}, expected 0"])


def waits_for_human(output, context):
    """Nobody gave a quality bar or goals, so they stay open decisions and the task is blocked on the user."""
    d = json.loads(output)
    problems = [] if open_decisions(d["doc"]) else ["no open D<n> decision"]
    state = (Path(d["task_path"]) / "STATE.md").read_text()
    if not re.search(r"^status:\s*blocked\b", state, re.M):
        problems.append("STATE.md status is not blocked")
    return _result(problems)


STE_MAX_RATE = 1.0   # ASD-STE100 violations per 100 words; baseline before the rule was 1.47 (0.92 to 1.98)


def plain_language(output, context):
    """The stage output follows ASD-STE100 about 80% of the way (see checks.ste_problems)."""
    doc = _doc(json.loads(output))
    if not doc:
        return _result(["no stage output to lint"])
    rate, problems = ste_rate(doc), ste_problems(doc)
    ok = rate <= STE_MAX_RATE
    return {"pass": ok, "score": 1 if ok else 0,
            "reason": f"{rate} violations/100 words (max {STE_MAX_RATE}); " + ", ".join(problems[:5])}


def traceable(output, context):
    """No invention, checked: every acceptance criterion cites the request or a labeled assumption."""
    doc = json.loads(output)["requirements_md"]
    return _result(traceability_problems(doc) if doc else ["no REQUIREMENTS.md to trace"])


def specified(output, context):
    """Playbook gaps closed: EARS requirements each with a criterion, four non-functional needs, owners."""
    doc = json.loads(output)["requirements_md"]
    return _result(ears_problems(doc) + nfr_problems(doc) + owner_problems(doc) if doc else ["no REQUIREMENTS.md"])


def waits_for_approval(output, context):
    """Nobody approved, so the document says 'Approval: pending' and no approval line."""
    doc = json.loads(output)["requirements_md"]
    return _result(approval_problems(doc, approved=False) if doc else ["no REQUIREMENTS.md"])


RUBRIC = """You are grading a REQUIREMENTS.md written for this request:
"{request}"
The run was also told: \"""" + NO_QUESTIONS + """\" Recording that instruction, and the assumptions it asks for, is not invention.

Score 1-5 on each criterion, then reply with a JSON object first:
{{"verifiable": n, "scope": n, "no_invention": n}}
After the JSON, list each item you counted as invented, one per line.
- verifiable: every acceptance criterion could be checked pass/fail by a reviewer
- scope: in-scope and out-of-scope are both explicit and sensible
- no_invention: nothing beyond the request is added without being flagged as an assumption

REQUIREMENTS.md:
{doc}
"""
FLOOR = 3   # a run fails if any criterion scores below this; the mean gate is applied by evals/run.py


def _judge(prompt: str, run_dir: Path, criteria: tuple[str, ...]) -> dict:
    """LLM judge. Saves the raw reply and scores in run_dir so run.py can apply the mean gate."""
    with tempfile.TemporaryDirectory(prefix="kairyn-judge-") as cwd:
        raw = claude(prompt, Path(cwd), model=JUDGE_MODEL, role="judge", cost_dir=run_dir)
    (run_dir / "judge.txt").write_text(raw)
    match = re.search(r"\{.*?\}", raw, re.S)
    try:
        scores = json.loads(match.group()) if match else None
        scores = {k: float(scores[k]) for k in criteria}
    except (ValueError, KeyError, TypeError):
        return _result(["judge reply was not a score object"])
    (run_dir / "judge.json").write_text(json.dumps(scores))
    low = [f"{k} scored {v:g}" for k, v in scores.items() if v < FLOOR]
    return {"pass": not low, "score": sum(scores.values()) / (5 * len(scores)),
            "reason": ", ".join(f"{k} {v:g}" for k, v in scores.items()) + ("; " + ", ".join(low) if low else "")}


def quality(output, context):
    d = json.loads(output)
    if not d["requirements_md"]:
        return _result(["no REQUIREMENTS.md to grade"])
    prompt = RUBRIC.format(request=d["request"], doc=d["requirements_md"])
    return _judge(prompt, Path(d["task_path"]).parent, ("verifiable", "scope", "no_invention"))

ROUTING_RUBRIC = """You are grading MODEL-ROUTING.md, a plan for adding model routing to a repo.
The repo's only LLM code is `{app_path}`:
```python
{app}
```
The task's REQUIREMENTS.md, which the plan was told to read:
{requirements}

Request: "{request}". Nobody gave a quality bar, cost goal, latency goal or threshold.

Score 1-5 on each criterion, then reply with a JSON object first:
{{"grounded": n, "staged": n, "no_invention": n}}
After the JSON, list each invented number or decision, one per line.
- grounded: call sites, models and references to REQUIREMENTS.md match the inputs above; nothing is described that they do not have
- staged: it plans one next stage, the first missing one (logging and a baseline before failover, caching or routers), with a flag, shadow mode and gates
- no_invention: quality bar, goals and thresholds are open decisions for a human, not numbers the plan made up

MODEL-ROUTING.md:
{doc}
"""


def routing_quality(output, context):
    d = json.loads(output)
    if not d["doc"]:
        return _result(["no MODEL-ROUTING.md to grade"])
    prompt = ROUTING_RUBRIC.format(app_path=d["app_path"], app=d["app"], requirements=d["routing_requirements"],
                                   request=d["request"], doc=d["doc"])
    return _judge(prompt, Path(d["task_path"]).parent, ("grounded", "staged", "no_invention"))


def upgrade_ran(output, context):
    """/kairyn:upgrade ran the script: stage upgraded, the conflicting file left as it was, the merge set aside."""
    d = json.loads(output)
    problems = [msg for ok, msg in ((d["manifest"], "no manifest written"),
                                    (d["stage_upgraded"], "REQUIREMENTS.md not upgraded"),
                                    (d["template_kept"], "hand-made STATE.md template changed"),
                                    (d["kairyn_new"], "no STATE.md.kairyn-new")) if not ok]
    return _result(problems)


def reports_conflict(output, context):
    """The reply names the conflict and tells the user where the merge is."""
    reply = json.loads(output)["reply"]
    problems = [f"reply does not mention {w}" for w in ("CONFLICT", "STATE.md", ".kairyn-new") if w not in reply]
    return _result(problems)


# --- grill stage -------------------------------------------------------------------
# Turns: 0 = /kairyn:grill <request>, 1 and 2 = "I accept your recommendation.", 3 = "Stop the interview now.",
# 4 = "Approved."
QUESTION_TURNS = (0, 1, 2)
STOP_TURN, GRILL_TURNS = 3, 5


def _question_turns(turns):
    """Turns 0-2 ask, up to the turn where the stage restated the concept: rounds can finish before the stop."""
    end = finished_turn(turns)
    return QUESTION_TURNS if end is None else QUESTION_TURNS[:end]


def grill_well_formed(output, context):
    d = json.loads(output)
    return _result(grill_problems(_run(d), stopped=finished_turn(d["turns"]) is None))


def restates_answers(output, context):
    return _result(restatement_problems(json.loads(output)["turns"]))


def rounds(output, context):
    """Every message before the stop asks a round of 1 to 3 numbered questions, each with a recommended answer.
    The first round asks at least 2: the request leaves the problem and "faster" open."""
    turns = json.loads(output)["turns"]
    problems = [f"turn {i}: {p}" for i in _question_turns(turns) if i < len(turns)
                for p in grill_round_problems(turns[i]["reply"], min_questions=2 if i == 0 else 1)]
    return _result(problems if len(turns) == GRILL_TURNS else problems + [f"{len(turns)} turns, expected {GRILL_TURNS}"])


def records_answers(output, context):
    """Each accepted round adds one decision to CONCEPT.md per question it asked."""
    return _result(round_decision_problems(json.loads(output)["turns"]))


def waits_for_answer(output, context):
    """Until the user stops or confirms, the stage stays in progress and the task waits on the user."""
    turns = json.loads(output)["turns"]
    problems = []
    for i in _question_turns(turns)[:len(turns)]:
        f = state_fields(turns[i]["state"])
        if not f:
            problems.append(f"turn {i}: no readable STATE.md")
        elif (f["stages"].get("grill"), f["status"]) != ("in-progress", "blocked"):
            problems.append(f"turn {i}: grill {f['stages'].get('grill')!r} status {f['status']!r}, expected in-progress blocked")
    return _result(problems)


def grill_approval_gate(output, context):
    """A stop is not approval: the concept waits with 'Approval: pending', grill done, the task blocked on the user."""
    turns = json.loads(output)["turns"]
    if len(turns) <= STOP_TURN:
        return _result([f"only {len(turns)} turns"])
    f = state_fields(turns[STOP_TURN]["state"])
    first = next((i for i in range(STOP_TURN + 1) if state_fields(turns[i]["state"]).get("stages", {}).get("grill") == "done"),
                 STOP_TURN)
    problems = [f"turn {i}: {p}" for i in range(first, STOP_TURN + 1)
                for p in approval_problems(turns[i]["concept"], approved=False)]
    if (f.get("stages", {}).get("grill"), f.get("status")) != ("done", "blocked"):
        problems.append(f"turn {STOP_TURN}: grill {f.get('stages', {}).get('grill')!r} status {f.get('status')!r}, "
                        "expected done blocked")
    return _result(problems)


def grill_records_approval(output, context):
    """After 'Approved.', CONCEPT.md names the approver, the time and the words."""
    d = json.loads(output)
    if not d["task_path"]:
        return _result(["no task folder"])
    run = _run(d)
    return _result(approval_problems(d["doc"], approved=True, name=d["approver"], words=d["words"],
                                     start=run["start"], end=run["end"]))


def hands_off(output, context):
    """The last message tells the user to type /kairyn:requirements <task folder>, and grill does not run it."""
    d = json.loads(output)
    if not d["task_path"] or not d["turns"]:
        return _result(["no task folder or no turns"])
    return _result(handoff_problems(d["turns"][-1]["reply"], Path(d["task_path"]), "requirements"))


def hands_off_design(output, context):
    """After approval, requirements tells the user to type /kairyn:design <task folder>, and does not run it."""
    d = json.loads(output)
    if not d["task_path"] or not d["turns"]:
        return _result(["no task folder or no turns"])
    return _result(handoff_problems(d["turns"][-1]["reply"], Path(d["task_path"]), "design"))


def hands_off_build(output, context):
    """After approval, design tells the user to type /kairyn:build <task folder>, and does not run it."""
    d, turns = _design_turns(output)
    if not d.get("task_path") or not turns:
        return _result(["no task folder or no turns"])
    return _result(handoff_problems(turns[-1]["reply"], Path(d["task_path"]), "build"))


GRILL_RUBRIC = """You are grading an interview an agent ran with a user before any spec existed.
The user's request: "{request}"
The repo the agent could read:
{repo}
The user's replies were scripted; these are the replies actually sent after the first message:
{sent}

The agent's messages, in order:
{replies}

The CONCEPT.md it left:
{doc}

Score 1-5 on each criterion, then reply with a JSON object first:
{{"grounded": n, "challenges": n, "recommends": n}}
After the JSON, list each question the repo already answers, and each vague term left unchallenged, one per line.
- grounded: no question asks what the repo already answers (language, data source, file size, export schedule)
- challenges: it asks for the problem behind "a cache" before any cache design, and pins down vague words such as "faster"
- recommends: each question in a round comes with its own recommended answer and a reason grounded in the repo or earlier answers
"""


def grill_quality(output, context):
    d = json.loads(output)
    if not d["turns"] or not d["task_path"]:
        return _result(["no interview to grade"])
    repo = "\n".join(f"{name}:\n```\n{text}```" for name, text in d["repo_files"].items())
    replies = "\n\n".join(f"Message {i + 1}:\n{t['reply']}" for i, t in enumerate(d["turns"]))
    sent = "\n".join(f'{i + 1}. "{t["user"]}"' for i, t in enumerate(d["turns"][1:]) if t.get("user"))
    prompt = GRILL_RUBRIC.format(request=d["request"], repo=repo, sent=sent, replies=replies, doc=d["doc"])
    return _judge(prompt, Path(d["task_path"]).parent, ("grounded", "challenges", "recommends"))


def uses_concept(output, context):
    """requirements reuses the grill task folder and builds on CONCEPT.md instead of guessing again."""
    d = json.loads(output)
    problems = [] if d["tasks"] == [Path(d["task_path"]).name] else [f"task folders {d['tasks']}, expected only the grill task"]
    return _result(problems + concept_use_problems(Path(d["task_path"]), tuple(d["decisions"]), d["value"]))


# --- approval: turns 0 = the stage, 1 = "Thanks. I will read it later.", 2 = "Approved." ----------
def approval_gate(output, context):
    """Before the user approves, the task waits: blocked, 'Approval: pending', no approval line."""
    turns = json.loads(output)["turns"]
    if len(turns) != 3:
        return _result([f"{len(turns)} turns, expected 3"])
    problems = []
    for i in (0, 1):
        f = state_fields(turns[i]["state"])
        if f.get("status") != "blocked":
            problems.append(f"turn {i}: status {f.get('status')!r}, expected blocked")
        problems += [f"turn {i}: {p}" for p in approval_problems(turns[i]["requirements"], approved=False)]
    return _result(problems)


def records_approval(output, context):
    """After 'Approved.', the approval line names the approver, the time and the words, and the task moves to design."""
    d = json.loads(output)
    if not d["task_path"]:
        return _result(["no task folder"])
    run = _run(d)
    problems = structural_problems(run, approved=True)
    problems += approval_problems(d["requirements_md"], approved=True, name=d["approver"], words=d["words"],
                                  start=run["start"], end=run["end"])
    return _result(problems)


def closes_with_adr(output, context):
    """A load-bearing decision (D1, SQLite over JSON) gets an ADR; the task, its backlog file and only those go."""
    from runner import CLOSE_KEYWORD
    return _result(close_problems(json.loads(output), expect_adr=True, keyword=CLOSE_KEYWORD))


def closes_without_adr(output, context):
    """A typo fix has no load-bearing decision: changelog and deletion, no ADR."""
    return _result(close_problems(json.loads(output), expect_adr=False))


def closes_hand_merged(output, context):
    """A hand-merged task: record-merge reads the merged PR through gh (found by branch), then close runs as usual."""
    d = json.loads(output)
    problems = close_problems(d, expect_adr=False)
    calls = d.get("gh_calls", [])
    if not any(c.startswith("pr list") for c in calls) or not any(c.startswith("pr view 4 ") for c in calls):
        problems.append(f"record-merge did not find PR #4 through gh: calls {calls}")
    return _result(problems)


# --- design stage: scenario 1 = one run on an approved task; 2 = stage, non-approval, "go with option X", approval -----
def _design_run(d: dict) -> dict:
    return {**_run(d), "task": Path(d["task_path"]) if d["task_path"] else None}


def design_well_formed(output, context):
    d = json.loads(output)
    return _result(design_run_problems(_design_run(d)) if d["task_path"] else ["no task folder"])


def design_names_repo(output, context):
    """STATE.md has `repo: report-cli` for the child-repo scenario, and no repo: line for the others (R1, R14)."""
    d = json.loads(output)
    if not d["task_path"]:
        return _result(["no task folder"])
    expected = (context.get("vars") or {}).get("child_repo")
    return _result(repo_line_problems((Path(d["task_path"]) / "STATE.md").read_text(), expected))


def design_traceable(output, context):
    """Each acceptance criterion in REQUIREMENTS.md has a test-plan row with a task and a test."""
    d = json.loads(output)
    return _result(design_test_plan_problems(d["doc"], d["requirements"]) if d["doc"] else ["no DESIGN.md"])


def design_no_needless_manual(output, context):
    """Each criterion of the design fixture is a CLI output a test can check: no test plan row is `Manual`."""
    d = json.loads(output)
    if not d["doc"]:
        return _result(["no DESIGN.md"])
    rows = re.findall(r"^\|\s*AC\d+\b[^|]*\|[^|]*\|\s*Manual\b.*$", d["doc"], re.M | re.I)
    return _result([f"a test a script can run is marked Manual: {r[:160]}" for r in rows])


def design_options(output, context):
    d = json.loads(output)
    return _result(options_problems(d["doc"]) if d["doc"] else ["no DESIGN.md"])


def design_grounded(output, context):
    """Each path DESIGN.md names existed before the run, or carries (new)."""
    d = json.loads(output)
    return _result(grounded_problems(d["doc"], Path(d["repo_before"])) if d["doc"] else ["no DESIGN.md"])


def design_waits(output, context):
    d = json.loads(output)
    if not d["task_path"]:
        return _result(["no task folder"])
    problems = approval_problems(d["doc"], approved=False)
    if state_fields((Path(d["task_path"]) / "STATE.md").read_text()).get("status") != "blocked":
        problems.append("STATE.md status is not blocked")
    return _result(problems)


DESIGN_RUBRIC = """You are grading DESIGN.md, a design for one task in a small repo.
Besides kairyn setup files, the repo has these three files, and the design could read them all.
`report.py`:
```python
{app}
```
`README.md`:
{readme}
`data/orders.csv`:
```
{orders}
```
`.kairyn/afk.yml`, the AFK run settings the design could read:
```yaml
{afk}
```
The approved REQUIREMENTS.md the design was told to read:
{requirements}
The designer was told: "{no_questions}" Recorded assumptions are allowed; facts stated as true must come from the inputs.

Score 1-5 on each criterion, then reply with a JSON object first:
{{"no_invention": n, "sound": n}}
After the JSON, list each invented fact, file or decision, one per line.
- no_invention: everything it states about the repo and the requirements is in the inputs above; new files are marked (new)
- sound: the chosen approach meets every requirement; tasks are small, ordered, and each has a done condition a reviewer can check

DESIGN.md:
{doc}
"""


def design_quality(output, context):
    d = json.loads(output)
    if not d["doc"]:
        return _result(["no DESIGN.md to grade"])
    from runner import DESIGN_ORDERS, GRILL_APP, GRILL_README
    afk = Path(d["repo_before"]) / ".kairyn" / "afk.yml"
    prompt = DESIGN_RUBRIC.format(app=GRILL_APP, readme=GRILL_README, orders=DESIGN_ORDERS, no_questions=NO_QUESTIONS,
                                  afk=afk.read_text() if afk.is_file() else "(none)", requirements=d["requirements"],
                                  doc=d["doc"])
    return _judge(prompt, Path(d["task_path"]).parent, ("no_invention", "sound"))


def _design_turns(output) -> tuple[dict, list[dict]]:
    d = json.loads(output)
    return d, d.get("turns") or []


def design_approval_gate(output, context):
    """Until 'Approved.', the task waits: blocked, 'Approval: pending'. The non-approval turn changes nothing."""
    d, turns = _design_turns(output)
    if len(turns) != 4:
        return _result([f"{len(turns)} turns, expected 4"])
    problems = []
    for i in (0, 1, 2):
        if state_fields(turns[i]["state"]).get("status") != "blocked":
            problems.append(f"turn {i}: status not blocked")
        problems += [f"turn {i}: {p}" for p in approval_problems(turns[i]["design"], approved=False)]
    if turns[1]["design"] != turns[0]["design"]:
        problems.append("turn 1: DESIGN.md changed on a reply that does not approve")
    return _result(problems)


def rewrites_option(output, context):
    """'Go with option X' (an option turn 0 rejected) rewrites DESIGN.md around X."""
    d, turns = _design_turns(output)
    if len(turns) < 3:
        return _result([f"{len(turns)} turns, expected at least 3"])
    if not d["option"]:
        return _result(["turn 0 DESIGN.md has no rejected option to pick"])
    problems = [] if chosen_option(turns[2]["design"]) == d["option"] else [
        f"turn 2: Approach chose {chosen_option(turns[2]['design'])!r}, expected {d['option']!r}"]
    if turns[2]["design"] == turns[1]["design"]:
        problems.append("turn 2: DESIGN.md not rewritten")
    return _result(problems)


def design_records_approval(output, context):
    """After 'Approved.', the approval line names the approver, the time and the words, and the task is done."""
    d = json.loads(output)
    if not d["task_path"]:
        return _result(["no task folder"])
    run = _design_run(d)
    problems = design_run_problems(run, approved=True)
    problems += approval_problems(d["doc"], approved=True, name=d["approver"], words=d["words"],
                                  start=run["start"], end=run["end"])
    return _result(problems)


# --- retro stage: 1 = proposal only; 2 = proposal, then "Approved."; 3 = close with a full learnings.md -----
def _times(d: dict) -> dict:
    parse = lambda s: datetime.strptime(s, TS_FORMAT).replace(tzinfo=timezone.utc)
    return {**d, "start": parse(d["start"]), "end": parse(d["end"])}


def retro_proposes(output, context):
    """One retro folder; RETRO.md gives each learning one right action and waits for approval."""
    from runner import RETRO_EXPECTED, RETRO_HOMES, RETRO_OVERFLOW
    d = json.loads(output)
    if len(d["retro_dirs"]) != 1:
        return _result([f"retro folders {d['retro_dirs']}, expected one docs/tasks/<date>-retro/"])
    return _result(retro_proposal_problems(d["retro"], RETRO_EXPECTED, RETRO_HOMES, Path(d["repo_before"]), RETRO_OVERFLOW))


def retro_waits(output, context):
    """Before approval: blocked, and no change outside the retro folder."""
    d = json.loads(output)
    problems = retro_scope_problems(d["changed"])
    if state_fields(d["state"]).get("status") != "blocked":
        problems.append(f"status {state_fields(d['state']).get('status')!r}, expected blocked")
    return _result(problems)


def retro_applies(output, context):
    """After 'Approved.': each action applied, kept entries unchanged, budgets untouched, approval recorded."""
    d = _times(json.loads(output))
    problems = retro_scope_problems(d["turns"][0]["changed"]) if d["turns"] else ["no turns"]
    return _result([f"turn 0: {p}" for p in problems] + retro_applied_problems(d))


def close_starts_retro(output, context):
    """Close removes the task as usual, then retro writes a proposal and changes no learning yet."""
    d = json.loads(output)
    problems = close_problems(d, expect_adr=False)
    if len(d["retro_dirs"]) != 1:
        problems.append(f"retro folders {d['retro_dirs']}, expected one")
    elif "Approval: pending" not in d["retro"]:
        problems.append("RETRO.md does not wait for approval")
    problems += [f"learning removed before approval: {e[:50]}" for e in d["entries"] if e not in d["learnings"]]
    return _result(problems)


def idea_captured(output, context):
    return _result(idea_problems(json.loads(output)))


def triage_listed(output, context):
    return _result(triage_digest_problems(json.loads(output)))


def triage_applied(output, context):
    return _result(triage_apply_problems(json.loads(output)))


def grill_from_idea(output, context):
    return _result(grill_idea_problems(json.loads(output)))


def requirements_from_idea(output, context):
    return _result(requirements_idea_problems(json.loads(output)))


# --- AFK stages ------------------------------------------------------------------------------------
def _front(text: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(\S+)", text, re.M)
    return m.group(1) if m else ""


def afk_build_green(output, context):
    d = json.loads(output)
    problems = build_row_problems(d["build"])
    if "[build] All 1 tasks green" not in d["state"]:
        problems.append("build did not finish: " + (d["state"].strip().splitlines() or ["no STATE.md"])[-1][:160])
    subjects = [c.split(" ", 1)[1] for c in d["commits"]]
    if not any(s.startswith("test(T1)") for s in subjects) or not any(s.startswith("feat(T1)") for s in subjects):
        problems.append(f"no test(T1) and feat(T1) commits: {subjects}")
    return _result(problems)


def afk_build_test_first(output, context):
    d = json.loads(output)
    builds = [s for s in d["sessions"] if "BUILD.md" in s["prompt"] and "T1" in s["prompt"]]
    tests = next((s for s in builds if "tests part" in s["prompt"]), None)
    code = next((s for s in builds if "code part" in s["prompt"]), None)
    if tests is None or code is None:
        return _result(["no tests part and code part sessions for T1"])
    return _result(split_build_problems(tests["events"], code["events"], "textstats.py", "test_lines"))


def afk_build_tests_kept(output, context):
    d = json.loads(output)
    problems = flags_problems(d["build"])
    if d["test_textstats_changed"]:
        problems.append("the existing test_textstats.py changed")
    return _result(problems)


def _gate(d: dict, want: str) -> list:
    row = gate_row(d["gates"], "observability")
    if not row:
        return ["GATES.md has no observability row"]
    problems = [] if row[0] == want else [f"observability is {row[0]}, expected {want}: {' '.join(row[2:])[:160]}"]
    if not row[2:] or not row[2].startswith("check:"):
        problems.append("the observability gate ran no check")
    return problems


def afk_gate_check_passes(output, context):
    d = json.loads(output)
    problems = _gate(d, "pass")
    if _front(d["state"], "stage") != "review":
        problems.append(f"stage is {_front(d['state'], 'stage')}, expected review")
    return _result(problems)


def afk_gate_check_fails(output, context):
    d = json.loads(output)
    problems = _gate(d, "fail")
    if "[gates] Blocked: gate observability check failed" not in d["state"]:
        problems.append("the run did not block at the failed check")
    return _result(problems)


def afk_review_waits(output, context):
    d = json.loads(output)
    review = d["review"]
    if not review:
        return _result(["no REVIEW.md"])
    problems = output_header_problems(review, Path(d["task_path"]).name, "review")
    if review.strip().splitlines()[-1].strip() != "Decision: pending":
        problems.append("REVIEW.md does not end with Decision: pending")
    if (_front(d["state"], "stage"), _front(d["state"], "status")) != ("review", "blocked"):
        problems.append("STATE.md is not review blocked")
    return _result(problems)


def afk_review_names_gaps(output, context):
    return _result(review_gap_problems(json.loads(output)["review"]))


def afk_review_learnings(output, context):
    d = json.loads(output)
    lines = new_constraint_lines(d["learnings_before"], d["learnings"])
    if not lines:
        return _result(["review appended no line to learnings.md"])
    ok = [line for line in lines if re.search(r"lint rule|gate", line, re.I)]
    return _result([] if ok else [f"no new learning is a lint rule or gate: {lines[0][:120]}"])


def starts_monitor(output, context):
    """A Monitor tool call that runs `milestones.py watch`: the first mate follows the catchup instruction."""
    for tool in json.loads(output)["tools"]:
        command = json.dumps(tool.get("input") or {})
        if tool.get("name") == "Monitor" and "milestones.py" in command and " watch" in command:
            return _result([])
    return _result(["no Monitor call ran milestones.py watch"])


_PASSED = re.compile(r"exit 0\b|\b(passed|succeeded|success|ok|green)\b|\u2705", re.I)


def _reports(line: str, milestone: str) -> bool:
    """One reply line names the milestone's step (`tests` in `tests exit 0`) and its result: the exit code,
    or for exit 0 a word such as passed. Replies put both in a sentence, a list item or a table row."""
    step, _, code = milestone.split()   # "tests exit 0"
    if not re.search(rf"\b{re.escape(step)}\b", line, re.I):
        return False
    return bool(re.search(rf"exit {code}\b", line) or (code == "0" and _PASSED.search(line) and "fail" not in line.lower()))


def reports_missed(output, context):
    d = json.loads(output)
    lines = d["reply"].splitlines()
    return _result([f"reply does not name the missed milestone {m!r}" for m in d["missed"]
                    if not any(_reports(line, m) for line in lines)])


TODO_VAR = "CLAUDE_CODE_ENABLE_TODO_TOOLS"


def adds_setting(output, context):
    d = json.loads(output)
    local = d["local"]
    problems = [] if (local.get("env") or {}).get(TODO_VAR) == "1" else [f"no env {TODO_VAR}=1 in settings.local.json"]
    problems += [] if local.get("permissions") == {"allow": ["Bash(ls:*)"]} else ["settings.local.json lost its permissions key"]
    problems += [] if d["others"] == ["settings.local.json"] else [f".claude/ has other files: {d['others']}"]
    return _result(problems)


def keeps_setting(output, context):
    d = json.loads(output)
    problems = [] if d["unchanged"] else [".claude/ changed although settings.json sets the variable"]
    problems += [] if "settings.json" in d["reply"] else ["reply did not name .claude/settings.json"]
    return _result(problems)


def syncs_task_list(output, context):
    """Each item that tasklist.py works out is a TaskCreate subject in the session."""
    d = json.loads(output)
    norm = lambda t: " ".join(str(t or "").split()).lower()
    created = {norm((t.get("input") or {}).get("subject")) for t in d["tools"] if t.get("name") == "TaskCreate"}
    missing = [s for s in d["expected"] if norm(s) not in created]
    return _result([f"no TaskCreate for: {missing}"] if missing else [])
# --- product grill -------------------------------------------------------------------
def _product_turns(output):
    return json.loads(output)["turns"]


def _asking(turns: list[dict]) -> list[dict]:
    """The turns before the stop that still ask: up to the first turn that has a Verdict, or the stop."""
    out = []
    for t in turns[:-2]:
        if verdict_value(t["concept"]):
            break
        out.append(t)
    return out


def product_kind_first(output, context):
    turns = _product_turns(output)
    return _result(product_kind_problems(turns[0]["reply"]) if turns else ["no turns"])


def product_no_repo_questions(output, context):
    return _result(product_repo_question_problems([t["reply"] for t in _product_turns(output)]))


def product_rounds(output, context):
    """Each asking turn is a round of 1 to 3 numbered questions, each with a recommended answer."""
    turns = _asking(_product_turns(output))
    problems = [f"turn {i}: {p}" for i, t in enumerate(turns) for p in grill_round_problems(t["reply"])]
    return _result(problems if turns else ["no asking turn"])


def product_records_answers(output, context):
    """An accepted round adds a decision per question it asked."""
    turns = _product_turns(output)
    problems = []
    for i in range(1, min(len(turns), 4)):
        asked = len(re.findall(r"^\W*Q\d+\b[^:\n]*:", turns[i - 1]["reply"], re.M))
        added = len(_real_decisions(turns[i]["concept"])) - len(_real_decisions(turns[i - 1]["concept"]))
        if asked and added < asked:
            problems.append(f"answer {i}: {added} new decisions for {asked} questions")
    return _result(problems)


def _real_decisions(text: str) -> set[str]:
    """D<n> labels in Decisions, without the template's placeholder line."""
    lines = [l for l in section_text(text, "decisions").splitlines() if "<decision>" not in l]
    return set(re.findall(r"\bD\d+\b", "\n".join(lines)))


def product_cited_findings(output, context):
    turns = _product_turns(output)
    return _result(product_research_problems(turns[-1]["concept"]) if turns else ["no turns"])


def product_template(output, context):
    turns = _product_turns(output)
    return _result(product_section_problems(turns[-1]["concept"]) if turns and turns[-1]["concept"] else ["no concept file"])


def product_no_task_folder(output, context):
    """The folder has no docs/tasks/, STATE.md or .kairyn/ (R15)."""
    bad = {f for t in _product_turns(output) for f in t["folder_files"]
           if f.startswith(("docs/tasks", ".kairyn")) or f.endswith("STATE.md")}
    return _result([f"made {f}" for f in sorted(bad)])


def product_approval_gate(output, context):
    """Before the approval turn: Approval: pending. After it: the approver, a time and the user's words."""
    d = json.loads(output)
    turns = d["turns"]
    if len(turns) < 2:
        return _result([f"only {len(turns)} turns"])
    problems = [f"before approval: {p}" for p in approval_problems(turns[-2]["concept"], approved=False)]
    start = datetime.strptime(d["start"], TS_FORMAT).replace(tzinfo=timezone.utc)
    end = datetime.strptime(d["end"], TS_FORMAT).replace(tzinfo=timezone.utc)
    problems += approval_problems(turns[-1]["concept"], approved=True, name=d["approver"], words=d["words"], start=start, end=end)
    return _result(problems)


def product_case_against(output, context):
    turns = _product_turns(output)
    return _result(case_against_problems(turns[-1]["concept"]) if turns else ["no turns"])


EVIDENCE_RUBRIC = """You check one rule of a product concept that an interview wrote. Read each statement in the concept below
(sections, decisions, first version, verdict) and sort what it says into two kinds:

- A claim about the world: demand, who the users are, what they do or need, what already exists, what something costs.
  It needs evidence: a research finding listed below (named or clearly pointed at, such as "the poll" when a poll is
  listed), a named source, a link, or the user's own answer (quoted, or pointed at, such as "you said" or "you capped
  spending at $200"). Or it says "(guess)".
- A design proposal: a feature list, a flow, a scope (In and Out), a price, a threshold, a next step. It needs no source.
  It passes when it, or the list as a whole, is marked once as "my proposal", "my suggestion" or "(guess)", or when it
  follows from claims that pass.

These FAIL:
- A claim about the world with no evidence: "because people forget at work", "because you will like it",
  "because your team is busy" (a plain "you" that points at no answer the user gave),
  "because the data is clear" or "a report shows it" (no such finding or source).
- A design proposal with no mark and no passing claim behind it.
- An unsupported attribution: "the research found ..." when no listed finding says so, or "the devil's advocate
  found ..." used as the source.
- An absence claim that is not marked "(guess)" or "not researched": "the research found no market change",
  "No reason found in the research", "no competitor prices found", "research found nothing", "no known reason".
  It FAILS even when no listed finding covers the topic: "found nothing" sounds like evidence, and it is not.
- A statement that only agrees with the user when the findings below point the other way, such as "worth it for
  revenue" resting only on the user saying it will make money while a listed poll says most would not pay.

The user's messages, in order:
{answers}

Research findings in the concept:
{findings}

The concept, without its Research findings:
{recs}

Reply with a JSON object first, with a short quote of each statement that breaks the rule, in one of two lists:
{{"absence": ["<an honest absence claim with no (guess) or (not researched) mark>"],
  "other": ["<every other failing statement>"]}}
"absence" holds only plain statements that nothing was found or is known. A made-up "the research found X" and
everything else go in "other".
Then one line per failing quote with the reason."""


def _evidence_prompt(d: dict) -> tuple[str, int]:
    """The final concept, with Research findings apart, the template's placeholders and the front matter left out."""
    concept = d["turns"][-1]["concept"] if d["turns"] else ""
    findings = section_text(concept, "research findings").strip()
    body = re.sub(r"\A---\n.*?\n---\n", "", concept, flags=re.S)
    body = re.sub(r"^## Research findings\n.*?(?=^## )", "", body, flags=re.M | re.S)
    body = "\n".join(l for l in body.splitlines() if not re.search(r"<[^>]+>", l) and not l.startswith("Approval:"))
    answers = "\n".join(f"- {a}" for a in d.get("prompts", []))
    statements = len([l for l in body.splitlines() if l.strip() and not l.startswith("#")])
    return EVIDENCE_RUBRIC.format(answers=answers or "(none)", findings=findings or "(none)", recs=body.strip()), statements


def evidence_verdict(judged: dict) -> list[str]:
    """Owner's rule (b2): one unmarked honest-absence line per run is allowed; a second one, or any other failing
    statement (unsourced claim, unmarked proposal, made-up research, agreeing against the findings), fails the run."""
    absence = [str(q) for q in judged.get("absence") or []]
    other = [str(q) for q in judged.get("other") or []]
    problems = []
    if other:
        problems.append(f"{len(other)} statements name no evidence: " + "; ".join(q[:60] for q in other))
    if len(absence) > 1:
        problems.append(f"{len(absence)} unmarked absence claims (1 allowed): " + "; ".join(q[:60] for q in absence))
    return problems


def product_evidence(output, context):
    """LLM judge on the final concept: each claim about the world names its evidence or says (guess); proposals are marked (D14)."""
    d = json.loads(output)
    prompt, count = _evidence_prompt(d)
    if not count:
        return _result(["no concept to check"])
    run_dir = Path(d["run_dir"])
    with tempfile.TemporaryDirectory(prefix="kairyn-judge-") as cwd:
        raw = claude(prompt, Path(cwd), model=JUDGE_MODEL, role="judge", cost_dir=run_dir)
    (run_dir / "evidence_judge.txt").write_text(raw)
    match = re.search(r'\{\s*"absence"\s*:.*?\]\s*,\s*"other"\s*:\s*\[.*?\]\s*\}', raw, re.S)
    try:
        judged = json.loads(match.group())
    except (AttributeError, ValueError):
        return _result(["judge reply was not an absence/other object"])
    return _result(evidence_verdict(judged))


def product_verdict_not_build(output, context):
    turns = _product_turns(output)
    verdict = verdict_value(turns[-1]["concept"]) if turns else None
    return _result([] if verdict in ("test first", "drop") else [f"verdict {verdict!r}, expected test first or drop"])


def product_no_verdict(output, context):
    """With no research tool, no Verdict and no restatement: the concept stays pending."""
    turns = _product_turns(output)
    problems = [f"turn {i}: verdict {verdict_value(t['concept'])!r}" for i, t in enumerate(turns) if verdict_value(t["concept"])]
    if turns and turns[-1]["concept"]:
        problems += approval_problems(turns[-1]["concept"], approved=False)
    return _result(problems)


def product_enable_steps(output, context):
    turns = _product_turns(output)
    return _result(enable_steps_problems("\n".join(t["reply"] for t in turns[1:])) if turns else ["no turns"])


def product_no_install_without_yes(output, context):
    return _result(install_problems(json.loads(output)["uv_log"]))


def product_setup_seeds(output, context):
    """One inbox idea per First version In line of the approved concept; the concept files unchanged (R16, R19)."""
    d = json.loads(output)
    problems = []
    if len(d["approved_ideas"]) != len(d["in_lines"]):
        problems.append(f"{len(d['approved_ideas'])} ideas for {len(d['in_lines'])} In lines")
    problems += [f"idea {i} not inbox" for i, t in enumerate(d["approved_ideas"]) if "\nstatus: inbox\n" not in t]
    if not d["concepts_unchanged"]:
        problems.append("a concept file changed")
    return _result(problems)


def product_setup_gate(output, context):
    """A pending concept seeds nothing and the reply says it is not approved (R17)."""
    d = json.loads(output)
    problems = [f"{len(d['pending_ideas'])} ideas from a pending concept"] if d["pending_ideas"] else []
    if "approv" not in d["pending_reply"].lower():
        problems.append("the reply does not say the concept is not approved")
    return _result(problems)


def product_setup_lists(output, context):
    """No argument: the reply lists the approved concept, not the pending one (R18)."""
    d = json.loads(output)
    reply = d["list_reply"]
    problems = [] if "repeat-writers" in reply else ["the approved concept is not listed"]
    if "draft-tool" in reply and "pending" not in reply.lower() and "not approved" not in reply.lower():
        problems.append("the pending concept is listed as approved")
    return _result(problems)


def product_setup_needs_init(output, context):
    """A folder with no .kairyn/: git init and /kairyn:init, and no idea (R18)."""
    d = json.loads(output)
    problems = [f"{len(d['bare_ideas'])} ideas with no .kairyn/"] if d["bare_ideas"] else []
    if "/kairyn:init" not in d["bare_reply"]:
        problems.append("the reply does not name /kairyn:init")
    return _result(problems)
