"""afk.py readiness blocks a task whose REQUIREMENTS.md has a vague acceptance criterion
(task 2026-12-06-vague-criteria-check)."""
import re

import test_afk as base
from test_afk import TASK, calls, front, git, run, task_file

repo = base.repo   # the repo fixture of test_afk.py


def set_criteria(repo, *criteria):
    path = repo / "docs" / "tasks" / TASK / "REQUIREMENTS.md"
    path.write_text("# Requirements: Feature\n\n## Acceptance criteria\n" + "".join(f"- [ ] {c}\n" for c in criteria))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "requirements")


def test_readiness_blocks_a_vague_criterion(repo):
    set_criteria(repo, "The CLI prints a table (R1)", "The CLI is intuitive (R2)")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r'\[build\] Blocked: readiness: FAIL: .*REQUIREMENTS\.md: criterion 2: '
                     r'"The CLI is intuitive \(R2\)": vague word "intuitive"', state), state
    assert calls(repo) == []


def test_readiness_passes_a_measurable_criterion(repo):
    set_criteria(repo, "The CLI is fast: under 2 s (R1)")
    assert run(repo, "run", TASK).returncode == 0
    assert "vague word" not in task_file(repo, "STATE.md")
