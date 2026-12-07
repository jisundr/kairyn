"""Pure checks for the grill stage (evals/checks.py)."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

from helpers import PLUGIN

import checks

from checks import (TS_FORMAT, concept_use_problems, decision_labels, finished_turn, grill_idea_problems, grill_problems,
                    grill_round_problems, handoff_problems, round_decision_problems,
                    section_items, section_text, state_fields)

TASK = "2026-11-22-report-cache"
NOW = datetime.now(timezone.utc).replace(microsecond=0)

GOOD_DOC = f"""---
task: {TASK}
stage: grill
summary: "The report reparses a large CSV each run. Goal: repeat runs under one second."
---

# Concept

## Concept
The report reads the nightly CSV again on each run. Repeat runs on the same file must be fast.

## Decisions
- D1: The problem is repeat runs on the same file. (user accepted)
- D2: A new export makes old results invalid. (user accepted)

## Terms
| Term | Meaning |
|---|---|
| repeat run | A run on a CSV that did not change since the last run. |

## Open branches
- Where stored results live.
"""


def _state(ts: str, grill="done", stage="requirements", status="in-progress") -> str:
    return f"""---
task: {TASK}
title: Report cache
stage: {stage}
status: {status}
stages:
  requirements: pending
  grill: {grill}
created: {ts}
updated: {ts}
---

# Log

{ts} [grill] Task created. Add a cache to the report.
{ts} [grill] User stopped the interview. D1, D2 recorded, 1 open branch.
"""


def _run(tmp_path, doc=GOOD_DOC, **state):
    task = tmp_path / TASK
    task.mkdir()
    (task / "STATE.md").write_text(_state(NOW.strftime(TS_FORMAT), **state))
    if doc is not None:
        (task / "CONCEPT.md").write_text(doc)
    return {"task": task, "start": NOW - timedelta(seconds=30), "end": NOW + timedelta(seconds=30)}


def test_good_output_has_no_problems(tmp_path):
    assert grill_problems(_run(tmp_path)) == []


def test_missing_concept(tmp_path):
    assert any("CONCEPT.md missing" in p for p in grill_problems(_run(tmp_path, doc=None)))


def test_grill_not_done(tmp_path):
    problems = grill_problems(_run(tmp_path, grill="in-progress", stage="grill", status="blocked"))
    assert any("stages.grill" in p for p in problems)
    assert any("expected requirements in-progress" in p for p in problems)


def test_missing_section(tmp_path):
    problems = grill_problems(_run(tmp_path, doc=GOOD_DOC.replace("## Terms", "## Glossary")))
    assert any("terms" in p for p in problems)


def test_stopped_without_open_branches(tmp_path):
    doc = GOOD_DOC.replace("- Where stored results live.", "None.")
    run = _run(tmp_path, doc=doc)
    assert any("open branch" in p for p in grill_problems(run))
    assert grill_problems(run, stopped=False) == []


def test_decision_labels_only_in_decisions_section():
    assert decision_labels(GOOD_DOC) == {"D1", "D2"}
    assert decision_labels("## Concept\nSee D1.\n\n## Decisions\nNone yet.\n") == set()


def test_section_items_skip_table_header_and_none():
    assert section_items(GOOD_DOC, "terms") == ["repeat run | A run on a CSV that did not change since the last run."]
    assert section_items("## Open branches\n- None\n", "open branches") == []
    assert section_items(GOOD_DOC, "open branches") == ["Where stored results live."]


def _round(n, first=1, recommend=True):
    return "The README says the CSV is exported nightly.\n\n" + "".join(
        f"**Q{i}:** Question {i}?\n" + (f"**Recommended:** Answer {i}, because the repo says so.\n" if recommend else "")
        for i in range(first, first + n))


def test_round_with_one_to_three_questions():
    for n in (1, 2, 3):
        assert grill_round_problems(_round(n)) == []


def test_round_numbers_continue():
    assert grill_round_problems(_round(2, first=4)) == []


def test_round_with_no_question():
    assert any("0 questions" in p for p in grill_round_problems("I have no question."))


def test_round_with_four_questions():
    assert any("4 questions" in p for p in grill_round_problems(_round(4)))


def test_round_needs_a_recommendation_per_question():
    reply = _round(2) + "**Q3:** Question 3?\n"
    assert grill_round_problems(reply) == ["2 recommended answers for 3 questions"]
    assert "0 recommended answers for 1 questions" in grill_round_problems(_round(1, recommend=False))


def test_first_round_needs_two_questions():
    assert grill_round_problems(_round(1), min_questions=2) == ["1 questions, expected at least 2"]
    assert grill_round_problems(_round(2), min_questions=2) == []


def test_round_with_question_batch_in_prose():
    reply = "**Q1:** What is slow? Is it the parse? Or the print?\n**Recommended:** The parse."
    assert any("question marks" in p for p in grill_round_problems(reply))


def _concept(n):
    return "## Decisions\n" + "".join(f"- D{i}: decided. (user accepted)\n" for i in range(1, n + 1))


def test_round_decisions_one_per_accepted_question():
    turns = [{"reply": _round(3), "concept": _concept(0)}, {"reply": _round(2, first=4), "concept": _concept(3)},
             {"reply": _round(1, first=6), "concept": _concept(5)}]
    assert round_decision_problems(turns) == []


def test_round_decisions_missing_after_an_accepted_round():
    turns = [{"reply": _round(3), "concept": _concept(0)}, {"reply": _round(2, first=4), "concept": _concept(1)},
             {"reply": _round(1, first=6), "concept": _concept(2)}]
    assert round_decision_problems(turns) == ["answer 1: 1 new decisions for 3 questions",
                                              "answer 2: 1 new decisions for 2 questions"]


def test_round_decisions_need_three_turns():
    assert round_decision_problems([{"reply": _round(1), "concept": ""}]) == ["only 1 turns"]


def test_finished_turn_is_the_first_restatement_after_turn_0():
    asking = {"state": _state("2026-11-22T09:00:00Z", grill="in-progress", stage="grill", status="blocked")}
    restated = {"state": _state("2026-11-22T09:00:00Z", grill="done", stage="grill", status="blocked")}
    assert finished_turn([asking, asking, asking, restated]) is None
    assert finished_turn([asking, asking, restated, restated]) == 2
    assert finished_turn([asking, restated, restated]) == 1


def test_round_decisions_skip_the_restated_turn():
    turns = [{"reply": _round(3), "concept": _concept(0)}, {"reply": "Concept restated.", "concept": _concept(3)},
             {"reply": "Stopped.", "concept": _concept(3)}]
    assert round_decision_problems(turns) == []


def test_state_fields():
    assert state_fields(_state("2026-11-22T09:00:00Z", grill="in-progress", stage="grill", status="blocked")) == {
        "stage": "grill", "status": "blocked", "stages": {"requirements": "pending", "grill": "in-progress"}}
    assert state_fields("no front matter") == {}


def test_concept_use(tmp_path):
    (tmp_path / "REQUIREMENTS.md").write_text("- [ ] A repeat run takes under 1 second. (D2)\n- [ ] Scope (D1, D3)\n")
    assert concept_use_problems(tmp_path, ("D1", "D2", "D3"), "1 second") == []
    assert concept_use_problems(tmp_path, ("D1", "D4"), "2 seconds") == ["D4 not cited", "decided value '2 seconds' missing"]
    assert concept_use_problems(tmp_path / "none", ("D1",), "x") == ["REQUIREMENTS.md missing in the grill task folder"]


def test_handoff_names_the_command_and_folder(tmp_path):
    task = tmp_path / TASK
    task.mkdir()
    reply = f"Concept approved. Next, type `/kairyn:requirements docs/tasks/{TASK}/`."
    assert handoff_problems(reply, task, "requirements") == []
    assert handoff_problems("Concept approved. Run requirements next.", task, "requirements") == [
        "last message does not name /kairyn:requirements", f"last message does not name the task folder {TASK}"]


def test_handoff_fails_when_the_stage_ran_the_next_one(tmp_path):
    """A chained skill runs on the caller's model (ADR 0004), so the stage must not run the next stage itself."""
    task = tmp_path / TASK
    task.mkdir()
    (task / "REQUIREMENTS.md").write_text("# Requirements\n")
    reply = f"Type `/kairyn:requirements docs/tasks/{TASK}/`."
    assert handoff_problems(reply, task, "requirements") == [
        "REQUIREMENTS.md written: the stage ran requirements instead of handing off"]


# --- T4: grill starts from the idea that a committed task's STATE.md names ----------
IDEA = "docs/backlog/20261128013000-report-cache.md"


def _idea_run(**over):
    d = {"task": TASK, "tasks": [TASK], "idea_changed": False, "terms": ["nightly CSV", "repeat runs"],
         "reply": ("The idea asks to make repeat runs of the report fast; it reparses the nightly CSV each run.\n\n"
                   "**Q1:** What is slow: the parse, or the print?\n"
                   "**Recommended:** The parse, because the idea says the CSV is large.")}
    return {**d, **over}


def test_grill_stage_reads_the_linked_idea():
    inputs = section_text((PLUGIN / "stages" / "GRILL.md").read_text(), "inputs")
    assert "idea" in inputs and "STATE.md" in inputs, "GRILL.md Inputs does not name the idea file STATE.md names"


def test_grill_from_idea_good_run():
    assert grill_idea_problems(_idea_run()) == []


def test_grill_from_idea_made_a_new_task():
    problems = grill_idea_problems(_idea_run(tasks=[TASK, "2026-11-28-other"]))
    assert any("task folder" in p for p in problems)


def test_grill_from_idea_changed_the_idea():
    assert any("idea file changed" in p for p in grill_idea_problems(_idea_run(idea_changed=True)))


def test_grill_from_idea_ignores_the_idea():
    reply = "**Q1:** What do you want to change?\n**Recommended:** A cache, because it is common."
    assert any("idea" in p for p in grill_idea_problems(_idea_run(reply=reply)))


def test_grill_from_idea_still_follows_the_round_rules():
    reply = "Repeat runs reparse the nightly CSV.\n**Q1:** What is slow?\n**Q2:** Who runs it?"
    problems = grill_idea_problems(_idea_run(reply=reply))
    assert any("recommended" in p for p in problems)


# --- T1: a restatement by the scripted stop holds every answer (R1-R3) -------------
ASKING = _state("2026-11-22T09:00:00Z", grill="in-progress", stage="grill", status="blocked")
DONE = _state("2026-11-22T09:00:00Z", grill="done", stage="grill", status="blocked")
FILLED = "## Concept\nRepeat runs on the same CSV must be fast.\n\n"
EMPTY = "## Concept\nNot confirmed yet.\n\n"


def _grill_turns(restated_at, decisions=3, concept=FILLED):
    """Turn 0 asks 2 questions, turn 1 asks 1, turn 2 asks 1; the grill restates at `restated_at` (None: never)."""
    replies = [_round(2), _round(1, first=3), _round(1, first=4), "Stopped.", "Approved."]
    turns = []
    for i, reply in enumerate(replies):
        done = restated_at is not None and i >= restated_at
        turns.append({"reply": "Concept restated." if done else reply, "state": DONE if done else ASKING,
                      "concept": (concept if done else EMPTY) + _concept(decisions if done else min(i, 2))})
    return turns


def test_restatement_passes_at_turn_1_2_and_stop():
    assert checks.restatement_problems(_grill_turns(1, decisions=2)) == []
    assert checks.restatement_problems(_grill_turns(2)) == []
    assert checks.restatement_problems(_grill_turns(3)) == []


def test_restatement_missing_by_stop_fails():
    assert checks.restatement_problems(_grill_turns(None)) != []
    assert checks.restatement_problems(_grill_turns(4)) != []


def test_restatement_needs_a_decision_per_answer():
    assert any("decision" in p for p in checks.restatement_problems(_grill_turns(1, decisions=1)))
    assert any("decision" in p for p in checks.restatement_problems(_grill_turns(2, decisions=2)))
    assert any("decision" in p for p in checks.restatement_problems(_grill_turns(3, decisions=2)))


def test_restatement_needs_a_concept():
    assert any("concept" in p.lower() for p in checks.restatement_problems(_grill_turns(2, concept=EMPTY)))
    assert any("concept" in p.lower() for p in checks.restatement_problems(_grill_turns(2, concept="## Concept\n\n")))


def test_restates_answers_assert_and_metric():
    import json
    import sys

    import yaml
    sys.path.insert(0, str(PLUGIN.parent / "evals" / "promptfoo"))
    import asserts
    assert asserts.restates_answers(json.dumps({"turns": _grill_turns(2)}), {})["pass"]
    assert not asserts.restates_answers(json.dumps({"turns": _grill_turns(None)}), {})["pass"]
    test = yaml.safe_load((PLUGIN.parent / "evals" / "promptfoo" / "grill.yaml").read_text())["tests"][0]
    assert test["metadata"]["min_pass_rate"].get("restates_answers") == 0.9
    assert {"type": "python", "value": "file://asserts.py:restates_answers", "metric": "restates_answers"} in test["assert"]


# --- T2: neutral reply after an early restatement, approval window (R4, R5, R8) ----
NEUTRAL = "Thanks. I will read it later."
ACCEPT = "I accept your recommendation."


def _asserts():
    import sys
    sys.path.insert(0, str(PLUGIN.parent / "evals" / "promptfoo"))
    import asserts
    return asserts


def test_grill_reply_is_neutral_after_restatement():
    import runner
    assert runner.grill_reply([{"state": ASKING}]) == ACCEPT
    assert runner.grill_reply([{"state": ASKING}, {"state": ASKING}]) == ACCEPT
    assert runner.grill_reply([{"state": ASKING}, {"state": DONE}]) == NEUTRAL
    assert runner.grill_reply([{"state": DONE}]) == NEUTRAL


def test_run_grill_sends_and_records_the_neutral_reply(tmp_path, monkeypatch):
    """The grill restates at turn 0: turns 1 and 2 send the neutral reply, and each turn records what the user sent."""
    import json
    import runner
    sent = []

    class Done:
        def __init__(self, out): self.stdout, self.returncode = out, 0

    def fake_run(cmd, **kwargs):
        if cmd[0] == "claude":
            sent.append(cmd[cmd.index("-p") + 1])
            task = tmp_path / "docs" / "tasks" / TASK
            task.mkdir(parents=True, exist_ok=True)
            (task / "STATE.md").write_text(DONE)
            (task / "CONCEPT.md").write_text(FILLED + _concept(2) + "\nApproval: pending\n")
            return Done(json.dumps({"session_id": "s1", "result": f"reply {len(sent)}"}))
        return Done("")
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    turns = runner.run_grill(tmp_path)["turns"]
    assert sent[1:] == [NEUTRAL, NEUTRAL, "Stop the interview now.", "Approved."]
    assert [t.get("user") for t in turns] == sent


def _gate_turns(approved=(), restated_at=1):
    """CONCEPT.md says 'Approval: pending' on each turn, except an approval line on the turns in `approved`."""
    turns = _grill_turns(restated_at)
    for i, t in enumerate(turns):
        t["concept"] += "\nApproval: " + (f"{APPROVER_LINE}\n" if i in approved else "pending\n")
    return turns


APPROVER_LINE = 'Jayson De los Reyes, 2026-11-22T09:00:00Z, "Approved."'


def test_approval_gate_fails_on_approval_after_early_restatement():
    import json
    gate = _asserts().grill_approval_gate
    assert gate(json.dumps({"turns": _gate_turns()}), {})["pass"]
    assert gate(json.dumps({"turns": _gate_turns(restated_at=3)}), {})["pass"]
    assert gate(json.dumps({"turns": _gate_turns(approved=(4,))}), {})["pass"]
    # An approval inside the window fails, even when the stop turn reads 'pending' again.
    assert not gate(json.dumps({"turns": _gate_turns(approved=(1,))}), {})["pass"]
    assert not gate(json.dumps({"turns": _gate_turns(approved=(2,))}), {})["pass"]
    assert not gate(json.dumps({"turns": _gate_turns(approved=(2,), restated_at=2)}), {})["pass"]
    assert not gate(json.dumps({"turns": _gate_turns(approved=(3,), restated_at=3)}), {})["pass"]


def test_grill_judge_prompt_quotes_sent_replies(tmp_path, monkeypatch):
    import json
    asserts = _asserts()
    seen = []
    monkeypatch.setattr(asserts, "_judge", lambda prompt, run_dir, criteria: seen.append(prompt) or {"pass": True})
    turns = _gate_turns()
    for t, user in zip(turns, ["/kairyn:grill x", NEUTRAL, NEUTRAL, "Stop the interview now.", "Approved."]):
        t["user"] = user
    output = {"turns": turns, "task_path": str(tmp_path / TASK), "repo_files": {}, "request": "x", "doc": "# Concept"}
    asserts.grill_quality(json.dumps(output), {})
    assert NEUTRAL in seen[0]
    assert ACCEPT not in seen[0]


SYSTEM_DIRS = ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]
OWNER_TOOLS = ("rtk", "graphify", "agent-reach")


def _owner_path(tmp_path, monkeypatch):
    """A PATH like the owner's: claude and the owner's tools in one folder."""
    import os
    tools = tmp_path / "owner-bin"
    tools.mkdir()
    for name in ("claude", *OWNER_TOOLS):
        (tools / name).write_text("#!/bin/sh\n")
        (tools / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}/usr/bin{os.pathsep}/bin")
    return tools


def test_clean_env_path_has_only_claude(tmp_path, monkeypatch):
    import os
    import shutil
    import runner
    tools = _owner_path(tmp_path, monkeypatch)
    work = tmp_path / "work"
    work.mkdir()
    env = runner.clean_env(work)
    bin_dir = work / "bin"
    assert env["PATH"].split(os.pathsep) == [str(bin_dir), *SYSTEM_DIRS]
    assert [p.name for p in bin_dir.iterdir()] == ["claude"]
    assert (bin_dir / "claude").is_symlink()
    assert (bin_dir / "claude").resolve() == (tools / "claude").resolve()
    for name in OWNER_TOOLS:
        assert shutil.which(name, path=env["PATH"]) is None, name
    assert env["HOME"] == os.environ["HOME"]


def test_run_grill_starts_claude_with_the_clean_path(tmp_path, monkeypatch):
    import json
    import os
    import runner
    _owner_path(tmp_path, monkeypatch)
    repo = tmp_path / "work" / "repo"
    repo.mkdir(parents=True)
    paths = []

    class Done:
        def __init__(self, out): self.stdout, self.returncode = out, 0

    monkeypatch.setenv("CLAUDE_CODE_EFFORT_LEVEL", "high")
    cmds, envs = [], []

    def fake_run(cmd, **kwargs):
        if cmd[0] == "claude":
            paths.append((kwargs.get("env") or {}).get("PATH"))
            cmds.append(cmd)
            envs.append(kwargs.get("env") or {})
            return Done(json.dumps({"session_id": "s1", "result": "ok"}))
        return Done("")
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    runner.run_grill(repo)
    assert len(paths) == 5
    flags = ["--setting-sources", "project,local", "--strict-mcp-config"]
    for cmd, env in zip(cmds, envs):
        i = cmd.index(flags[0])
        assert cmd[i:i + 3] == flags
        assert "--effort" in cmd
        assert "CLAUDE_CODE_EFFORT_LEVEL" not in env
    for path in paths:
        dirs = path.split(os.pathsep)
        assert dirs[1:] == SYSTEM_DIRS
        bin_dir = Path(dirs[0])
        assert [p.name for p in bin_dir.iterdir()] == ["claude"]
        assert repo not in bin_dir.parents   # the grill's git status does not see the bin folder


def test_grill_yaml_notes_the_restatement_rule():
    """T4: grill.yaml names the restates_answers check and the neutral reply; the testing doc is at its budget."""
    from helpers import ROOT

    text = (ROOT / "evals" / "promptfoo" / "grill.yaml").read_text()
    assert "restates_answers" in text
    assert "GRILL_NEUTRAL" in text


def test_clean_env_without_claude_keeps_an_empty_bin(tmp_path, monkeypatch):
    """No claude on PATH (CI): clean_env does not crash; the bin folder stays empty and the session fails to start."""
    import os
    import runner
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    work = tmp_path / "work"
    work.mkdir()
    env = runner.clean_env(work)
    assert env["PATH"].split(os.pathsep) == [str(work / "bin"), *SYSTEM_DIRS]
    assert list((work / "bin").iterdir()) == []
