"""afk.py lint: a DESIGN.md Test plan command must not diff against a bare local `main`
(task 2026-11-30-ban-git-diff-main-in-test-plans). A stale local main decides such a check."""
import importlib
import re
import sys

import test_afk as base
import test_afk_review_gates as gates
from helpers import PLUGIN
from test_afk import TASK, calls, front, git, run, task_file

sys.path.insert(0, str(PLUGIN / "scripts"))
afk = importlib.import_module("afk")
repo = base.repo   # the repo fixture of test_afk.py


def plan(*rows):
    return ("# Design: X\n\n## Tasks\n- T1: a. Done: `pytest` exits 0.\n\n## Test plan\n"
            "| Criterion | Task | Test |\n|---|---|---|\n" + "".join(f"| AC{i} x | T1 | {r} |\n" for i, r in
                                                              enumerate(rows, 1)) + "\nApproval: pending\n")


def test_problems_git_diff_main():
    problems = afk.bare_main_problems(plan("`git diff main -- x.py` is empty"))
    assert len(problems) == 1, problems
    assert "`git diff main" in problems[0]
    assert "origin/main" in problems[0] and "git merge-base HEAD origin/main" in problems[0]


def test_problems_git_diff_with_options_before_main():
    assert len(afk.bare_main_problems(plan("`git diff --stat main` shows one file"))) == 1


def test_problems_git_diff_main_after_another_argument():
    for cmd in ("git diff HEAD main", "git diff --name-only HEAD main -- x.py"):
        assert len(afk.bare_main_problems(plan(f"`{cmd}` is empty"))) == 1, cmd


def test_problems_bare_main_ranges():
    for rng in ("main...HEAD", "main..HEAD", "main.."):
        problems = afk.bare_main_problems(plan(f"`git log {rng}` lists the commits"))
        assert len(problems) == 1, (rng, problems)


def test_problems_one_per_line():
    assert len(afk.bare_main_problems(plan("`git diff main` and `git diff main...HEAD`", "`pytest`"))) == 1


def test_problems_allow_remote_merge_base_and_prose():
    rows = ("`git diff origin/main...HEAD -- x.py` is empty", "`git diff upstream/main` is empty",
            "`git diff $(git merge-base HEAD origin/main)` is empty", "Manual: open the main checkout",
            "`python3 -m unittest.main` passes", "`git diff origin/main..HEAD` is empty",
            "`git diff maintenance` is empty", "`git diff mainline...HEAD` is empty")
    assert afk.bare_main_problems(plan(*rows)) == []


def test_problems_read_only_the_test_plan():
    text = ("# Design: X\n\n## Approach\nWe use `git diff main...HEAD`.\n\n## Tasks\n"
            "- T1: a. Done: `git diff main --quiet` exits 0.\n\n## Test plan\n| Criterion | Task | Test |\n"
            "|---|---|---|\n| AC1 x | T1 | `pytest` |\n\nApproval: pending\n`git diff main`\n")
    assert afk.bare_main_problems(text) == []


def test_problems_no_test_plan():
    assert afk.bare_main_problems("# Design: X\n\n## Tasks\n- T1: `git diff main`.\n") == []


# --- T2: readiness and the design review gate ---------------------------------------------------

BARE_ROW = "\n## Test plan\n| Criterion | Task | Test |\n|---|---|---|\n| AC1 x | T1 | `git diff main -- a.py` |\n"


def test_readiness_blocks_a_bare_main_test_plan(repo):
    design = repo / "docs" / "tasks" / TASK / "DESIGN.md"
    design.write_text(design.read_text() + BARE_ROW)
    git(repo, "commit", "-qam", "design with a bare main")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] Blocked: readiness: DESIGN\.md Test plan: `git diff main` diffs against the "
                     r"local main.*origin/main.*git merge-base HEAD origin/main", state), state
    assert calls(repo) == []


def test_readiness_passes_an_origin_main_test_plan(repo):
    design = repo / "docs" / "tasks" / TASK / "DESIGN.md"
    design.write_text(design.read_text() + BARE_ROW.replace("git diff main", "git diff origin/main"))
    git(repo, "commit", "-qam", "design with origin/main")
    assert run(repo, "run", TASK).returncode == 0
    assert "Test plan" not in task_file(repo, "STATE.md")


def test_design_gate_fails_a_bare_main_test_plan(repo):
    gates.branch(repo, gates.PAIR, plan=BARE_ROW)
    run(repo, "run", TASK)
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("gates", "blocked")
    assert re.search(r"\[gates\] Blocked: gate design failed: DESIGN\.md Test plan: `git diff main`", state), state
    assert "| fail |" in gates.rows(repo)["design"]
