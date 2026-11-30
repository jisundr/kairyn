"""afk.py lint: a DESIGN.md Test plan command must not diff against a bare local `main`
(task 2026-11-30-ban-git-diff-main-in-test-plans). A stale local main decides such a check."""
import importlib
import sys

from helpers import PLUGIN

sys.path.insert(0, str(PLUGIN / "scripts"))
afk = importlib.import_module("afk")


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
