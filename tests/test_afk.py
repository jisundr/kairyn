"""afk.py: the script that runs the build, gates and review stages AFK (task 2026-11-23-build-stage).

Tests run afk.py against tests/stubs/claude, so they cost no tokens. Test names carry the
design slice (`slice1` ... `slice6`) so each slice's done condition is `pytest -k slice<n>`.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from helpers import PLUGIN, ROOT

AFK = PLUGIN / "scripts" / "afk.py"
STUB = ROOT / "tests" / "stubs" / "claude"
TASK = "2026-01-05-feature"
# Runs every check_*.py, so it passes on the base commit (no checks yet) and after build.
GOOD_GATE = 'python3 -c "import glob; [__import__(f[:-3]) for f in sorted(glob.glob(\'check_*.py\'))]"'

STATE = """---
task: {task}
title: Feature
stage: build
status: in-progress
stages:
  requirements: done
  design: done
  build: pending
  gates: pending
  review: pending
created: 2026-01-05T09:00:00Z
updated: 2026-01-05T09:20:00Z
---

# Log

2026-01-05T09:20:00Z [design] Approved by Eval User.
"""

DESIGN = """---
task: {task}
stage: design
summary: "two slices"
---

# Design: Feature

## Tasks
- T1: Tracer bullet. Files: `check_t1.py`, `feature_t1.py` (new). Done: `python3 check_t1.py` exits 0.
- T2: Widen it. Files: `check_t2.py`, `feature_t2.py` (new). after: T1. Done: `python3 check_t2.py` exits 0.

Approval: Eval User, 2026-01-05T09:20:00Z, "Approve"
"""


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    for k, v in (("user.name", "Eval User"), ("user.email", "eval@example.com")):
        git(root, "config", k, v)
    task = root / "docs" / "tasks" / TASK
    task.mkdir(parents=True)
    (task / "STATE.md").write_text(STATE.format(task=TASK))
    (task / "DESIGN.md").write_text(DESIGN.format(task=TASK))
    (root / ".kairyn").mkdir()
    (root / ".kairyn" / "afk.yml").write_text(f"gates:\n  testing: {GOOD_GATE}\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    return root


def run(repo, *args, mode="good", log=None):
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(log or repo.parent / "stub.log"),
           "STUB_MODE": mode}
    return subprocess.run([sys.executable, str(AFK), *args, "--root", str(repo)], capture_output=True, text=True,
                          env=env)


def worktree(repo):
    return repo / ".git" / "kairyn" / "worktrees" / TASK


def task_file(repo, name):
    return (worktree(repo) / "docs" / "tasks" / TASK / name).read_text()


def front(text, key):
    m = re.search(rf"^{key}:\s*(\S+)", text, re.M)
    return m.group(1) if m else None


def calls(repo):
    log = repo.parent / "stub.log"
    return log.read_text().splitlines() if log.exists() else []


# --- slice 1: tracer bullet ------------------------------------------------------------------


def test_slice1_task_graph_orders_by_blockers():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    text = "## Tasks\n- T1: a. after: T3. Done: `x1` exits 0.\n- T2: b. Done: `x2` exits 0.\n- T3: c. Done: `x3` exits 0.\n"
    assert [t.id for t in afk.task_graph(text)] == ["T2", "T3", "T1"]
    assert afk.task_graph(text)[0].done == "x2"


def test_slice1_task_graph_rejects_a_cycle_and_a_missing_done():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    with pytest.raises(ValueError, match="cycle"):
        afk.task_graph("- T1: a. after: T2. Done: `x` exits 0.\n- T2: b. after: T1. Done: `y` exits 0.\n")
    with pytest.raises(ValueError, match="T1 has no done command"):
        afk.task_graph("- T1: a.\n")


def test_slice1_afk_yml_sections():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    data = afk.parse_afk("# limits\nlimits:\n  build_usd: 10\ngates:\n  testing: pytest -q  # all\n  security:\n"
                         "approval:\n  - '**/migrations/**'\n")
    assert data == {"limits": {"build_usd": 10}, "gates": {"testing": "pytest -q", "security": ""},
                    "approval": ["**/migrations/**"]}
    assert list(data["gates"]) == ["testing", "security"]


def test_slice1_order_resume(repo):
    result = run(repo, "run", TASK)
    assert result.returncode == 0, result.stdout + result.stderr
    prompts = [p for p in calls(repo) if "reviewer" not in p]
    assert [re.search(r"\bT\d\b", p).group(0) for p in prompts[:4]] == ["T1", "T1", "T2", "T2"]
    assert all("BUILD.md" in p for p in prompts[:4]) and "REVIEW.md" in prompts[4] and len(prompts) == 5
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked")
    assert re.search(r"^  build: done$", state, re.M) and re.search(r"^  gates: done$", state, re.M)
    assert git(worktree(repo), "branch", "--show-current").strip() == f"kairyn/{TASK}"
    # A blocked task does not run again.
    again = run(repo, "run", TASK)
    assert again.returncode == 0 and len(calls(repo)) == 6
    assert "blocked" in again.stdout


def test_slice1_resumes_at_the_stage_in_state(repo):
    run(repo, "run", TASK)
    wt = worktree(repo)
    state = wt / "docs" / "tasks" / TASK / "STATE.md"
    text = state.read_text().replace("stage: review", "stage: gates").replace("status: blocked", "status: in-progress")
    state.write_text(text)
    (repo.parent / "stub.log").unlink()
    assert run(repo, "run", TASK).returncode == 0
    prompts = calls(repo)
    assert len(prompts) == 1 and "REVIEW.md" in prompts[0], "resume at gates runs no build session"


def test_slice1_red_green(repo):
    assert run(repo, "run", TASK).returncode == 0
    build = task_file(repo, "BUILD.md")
    assert front(build, "stage") == "build"
    row = next(line for line in build.splitlines() if line.startswith("| T1 |"))
    cells = [c.strip() for c in row.strip("|").split("|")]
    test_sha, red, feat_sha, green = cells[1], cells[2], cells[3], cells[4]
    log = git(worktree(repo), "log", "--format=%h %s")
    assert f"{test_sha} test(T1)" in log and f"{feat_sha} feat(T1)" in log
    assert red != "0" and green == "0"


def test_slice1_a_red_check_that_passes_fails_build(repo):
    result = run(repo, "run", TASK, mode="no_red")
    assert result.returncode == 0, result.stderr
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] .*T1.*red check", state)
    assert len(calls(repo)) == 1, "the run stops at the first failed slice"


def sequenced_done(repo, tmp_path, codes):
    """T1's done command returns each of `codes` in order (red check, then the green checks) and logs each run."""
    script = tmp_path / "seq.py"
    script.write_text("import sys, pathlib\n"
                      "d = pathlib.Path(sys.argv[1])\n"
                      "codes = (d / 'codes').read_text().split()\n"
                      "n = len((d / 'runs').read_text().splitlines()) if (d / 'runs').exists() else 0\n"
                      "with open(d / 'runs', 'a') as f: f.write('run\\n')\n"
                      "sys.exit(int(codes[min(n, len(codes) - 1)]))\n")
    (tmp_path / "codes").write_text(" ".join(map(str, codes)))
    (repo / "docs" / "tasks" / TASK / "DESIGN.md").write_text(
        DESIGN.format(task=TASK).replace("`python3 check_t1.py`", f"`python3 {script} {tmp_path}`"))
    git(repo, "commit", "-qam", "sequenced done command")
    return tmp_path / "runs"


@pytest.mark.parametrize("codes, first, second", [((1, 0, 1), 0, 1), ((1, 1, 0), 1, 0), ((1, 1, 2), 1, 2)])
def test_flaky_green_check_blocks_with_both_exit_codes(repo, tmp_path, codes, first, second):
    """R1, R2, R5: two green runs whose exit codes differ block as flaky, and write no BUILD.md row."""
    sequenced_done(repo, tmp_path, codes)
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(rf"\[build\] Blocked: T1: flaky: green check exited {first}, then {second} at \w+", state)
    assert not re.search(r"^\| T1 \|", task_file(repo, "BUILD.md"), re.M)


def test_flaky_same_failure_twice_is_a_plain_failure(repo, tmp_path):
    """R3: the same non-zero code at both green runs blocks as before, not as flaky."""
    sequenced_done(repo, tmp_path, (1, 1, 1))
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert re.search(r"\[build\] Blocked: T1: green check exited 1 at \w+", state)
    assert "flaky" not in state


def test_flaky_check_runs_the_green_check_twice(repo, tmp_path):
    """R1, R4: red once, green twice; both 0 write the row with green 0."""
    runs = sequenced_done(repo, tmp_path, (1, 0, 0))
    assert run(repo, "run", TASK).returncode == 0
    assert len(runs.read_text().splitlines()) == 3
    row = next(line for line in task_file(repo, "BUILD.md").splitlines() if line.startswith("| T1 |"))
    assert row.rstrip().endswith("| 0 |")


def test_slice1_gate(repo):
    assert run(repo, "run", TASK).returncode == 0
    gates = task_file(repo, "GATES.md")
    assert re.search(r"^\| testing \| pass \| 0 \|", gates, re.M)


def test_slice1_failing_gate_blocks(repo):
    gate = "python3 -c \"import os, sys; sys.exit(3 if os.path.exists('feature_t1.py') else 0)\""
    (repo / ".kairyn" / "afk.yml").write_text(f"gates:\n  testing: {gate}\n")
    git(repo, "commit", "-qam", "failing gate")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("gates", "blocked")
    assert re.search(r"\[gates\] .*testing", state)
    assert "REVIEW.md" not in " ".join(calls(repo))


def test_slice1_approve(repo):
    run(repo, "run", TASK)
    result = run(repo, "approve", TASK, "--words", "Ship it")
    assert result.returncode == 0, result.stdout + result.stderr
    review = task_file(repo, "REVIEW.md")
    assert re.search(r'^Decision: Eval User, \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ, "Ship it"$', review, re.M)
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "done")
    assert re.search(r"^  review: done$", state, re.M)


def test_slice1_approve_needs_a_pending_decision(repo):
    result = run(repo, "approve", TASK, "--words", "Ship it")
    assert result.returncode == 1 and result.stdout.startswith("FAIL:")


# --- slice 2: reviewer, one fix round, flags ---------------------------------------------------


def reviewer_calls(repo):
    return [p for p in calls(repo) if "reviewer" in p]


def test_slice2_reviewer_runs_read_only_after_build(repo):
    assert run(repo, "run", TASK).returncode == 0
    prompts = calls(repo)
    order = ["T1" if "T1" in p and "BUILD.md" in p else "T2" if "T2" in p and "BUILD.md" in p else
             "reviewer" if "reviewer" in p else "review" for p in prompts]
    assert order == ["T1", "T1", "T2", "T2", "reviewer", "review"]
    args = (repo.parent / "stub.log.args").read_text().splitlines()[4]
    assert "--disallowedTools" in args and "Edit" in args and "Write" in args
    assert "bypassPermissions" not in args
    assert "Findings: none" in task_file(repo, "BUILD.md")


def test_slice2_fix_round_clears_a_finding(repo):
    assert run(repo, "run", TASK, mode="review_fixable").returncode == 0
    assert sum("fix round" in p and "reviewer" not in p for p in calls(repo)) == 1 and len(reviewer_calls(repo)) == 2
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked"), "the run reached review"
    assert "fix: cover VALUE 0" in git(worktree(repo), "log", "--format=%s")
    assert "feature_t1.VALUE has no test for 0." in task_file(repo, "BUILD.md")


def test_slice2_escalates(repo):
    """D3: one fix round only. A finding that stays blocks the run with the finding."""
    assert run(repo, "run", TASK, mode="review_stuck").returncode == 0
    assert sum("fix round" in p and "reviewer" not in p for p in calls(repo)) == 1 and len(reviewer_calls(repo)) == 2
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] Blocked: .*fix round.*feature_t1.VALUE has no test for 0", state)


def test_slice2_fix_round_must_stay_green(repo, tmp_path):
    """D3: after the fix round each done command must still exit 0."""
    (repo / "docs" / "tasks" / TASK / "DESIGN.md").write_text(
        DESIGN.format(task=TASK).replace("`python3 check_t2.py`", "`python3 check_t2.py && grep -vq fixed feature_t1.py`"))
    git(repo, "commit", "-qam", "green check that the fix breaks")
    assert run(repo, "run", TASK, mode="review_fixable").returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] Blocked: .*T2.*after the fix round", state)


def test_slice2_flags(repo):
    """D12, D19: a feat commit that edits a test file, and an added escape hatch, are listed for the reviewer."""
    assert run(repo, "run", TASK, mode="weaken").returncode == 0
    build = task_file(repo, "BUILD.md")
    assert re.search(r"test edit: `check_t1.py` in feat\(T1\)", build)
    assert "check_t1.py" in reviewer_calls(repo)[0]


def test_slice2_escape_hatch_flag(repo):
    assert run(repo, "run", TASK, mode="noqa").returncode == 0
    build = task_file(repo, "BUILD.md")
    assert re.search(r"escape hatch: `feature_t1.py:1` `# noqa` in feat\(T1\)", build)
    assert "# noqa" in reviewer_calls(repo)[0]


def test_slice2_escape_hatches_come_from_afk_yml():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    assert "# noqa" in afk.escape_patterns({})
    assert afk.escape_patterns({"escape_hatches": ["TODO"]}) == ["TODO"]


def test_slice2_review_and_retro_turn_findings_into_constraints():
    """D20: review writes leftover findings to learnings as constraints; retro sends them to the backlog."""
    review = (PLUGIN / "stages" / "REVIEW.md").read_text()
    assert "learnings.md" in review.split("## Learnings", 1)[1] and "lint rule" in review
    steps = (PLUGIN / "stages" / "RETRO.md").read_text().split("## Steps", 1)[1]
    assert "agent-written code" in steps and "lint rule" in steps


# --- slice 3: readiness check and limits -------------------------------------------------------


def set_afk(repo, text):
    (repo / ".kairyn" / "afk.yml").write_text(text)
    git(repo, "commit", "-qam", "afk.yml")


def test_slice3_readiness_needs_a_testing_command(repo):
    set_afk(repo, "gates:\n  testing:\n  security:\n")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] Blocked: readiness: .*testing", state) and calls(repo) == []


def set_security_need(repo, need):
    task = repo / "docs" / "tasks" / TASK / "REQUIREMENTS.md"
    task.write_text(f"# Requirements: Feature\n\n## Non-functional needs\n- Performance:\n- Security: {need}\n"
                    "- Observability:\n\n## Acceptance criteria\n- [ ] AC1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "requirements")


@pytest.mark.parametrize("security", ["", "\n  security:"])
def test_slice3_readiness_needs_a_security_gate_for_a_security_need(repo, security):
    """A task whose requirements name a security need cannot pass every gate with security not set."""
    set_security_need(repo, "The token never reaches a log line. (request)")
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  contract: true{security}\n")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert front(state, "status") == "blocked"
    assert re.search(r"\[build\] Blocked: readiness: REQUIREMENTS.md names a security need, "
                     r"but the security gate in .kairyn/afk.yml has no command", state)
    assert calls(repo) == []


@pytest.mark.parametrize("need,security", [("not applicable: no input crosses a trust boundary", ""),
                                           ("", ""), ("<need>", ""),
                                           ("The token never reaches a log line. (request)", "\n  security: true")])
def test_slice3_readiness_passes_without_a_security_need_or_with_a_gate(repo, need, security):
    set_security_need(repo, need)
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  contract: true{security}\n")
    assert run(repo, "run", TASK).returncode == 0
    assert "Blocked: readiness" not in task_file(repo, "STATE.md")
    assert calls(repo)


def test_slice3_readiness_needs_gates_green_on_the_base(repo):
    set_afk(repo, "gates:\n  testing: python3 -c 'raise SystemExit(4)'\n")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert re.search(r"\[build\] Blocked: readiness: gate testing exits 4 on the base commit", state)
    assert calls(repo) == []


def test_slice3_readiness_needs_a_clean_worktree(repo):
    run(repo, "run", TASK, mode="review_stuck")
    wt = worktree(repo)
    (wt / "feature_t1.py").write_text("VALUE = 9\n")
    state = wt / "docs" / "tasks" / TASK / "STATE.md"
    state.write_text(state.read_text().replace("status: blocked", "status: in-progress"))
    n = len(calls(repo))
    assert run(repo, "run", TASK).returncode == 0
    assert re.search(r"\[build\] Blocked: readiness: the worktree has changes: feature_t1.py", task_file(repo, "STATE.md"))
    assert len(calls(repo)) == n


def test_slice3_readiness_ignores_untracked_files(repo):
    """The tracer run left __pycache__/ in the worktree; that must not block a resume."""
    run(repo, "run", TASK, mode="review_stuck")
    wt = worktree(repo)
    (wt / "__pycache__").mkdir(exist_ok=True)
    (wt / "__pycache__" / "x.pyc").write_text("")
    state = wt / "docs" / "tasks" / TASK / "STATE.md"
    state.write_text(state.read_text().replace("status: blocked", "status: in-progress"))
    run(repo, "run", TASK, mode="good")
    assert "readiness" not in task_file(repo, "STATE.md")


def args_log(repo):
    return (repo.parent / "stub.log.args").read_text().splitlines()


def test_slice3_limits_stage_cost(repo):
    set_afk(repo, f"limits:\n  build_usd: 10\n  run_usd: 20\ngates:\n  testing: {GOOD_GATE}\n")
    r = subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], capture_output=True, text=True,
                       env={**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(repo.parent / "stub.log"),
                            "STUB_COST": "6"})
    assert r.returncode == 0, r.stderr
    budgets = [re.search(r"--max-budget-usd (\S+)", a).group(1) for a in args_log(repo)]
    assert budgets[:2] == ["10.00", "4.00"], "each session gets what is left of the stage cap"
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"Blocked: limit build_usd \$10 reached: spent \$12\.00 in build, \$12\.00 in this run\. "
                     r"Last failed command: `python3 check_t1.py` exit 1 at the red check", state)


def test_slice3_limits_run_cost(repo):
    set_afk(repo, f"limits:\n  build_usd: 10\n  run_usd: 5\ngates:\n  testing: {GOOD_GATE}\n")
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(repo.parent / "stub.log"), "STUB_COST": "3"}
    subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], env=env, capture_output=True)
    assert re.search(r"Blocked: limit run_usd \$5 reached: spent \$6\.00", task_file(repo, "STATE.md"))


def test_slice3_limits_stage_time(repo):
    set_afk(repo, f"limits:\n  stage_minutes: 0.01\ngates:\n  testing: {GOOD_GATE}\n")
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(repo.parent / "stub.log"), "STUB_SLEEP": "3"}
    subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], env=env, capture_output=True)
    assert re.search(r"Blocked: limit stage_minutes 0.01 reached in build", task_file(repo, "STATE.md"))


def test_slice3_limit_names_the_last_failed_command(repo):
    """D8: a limit logs the last failed command with its output."""
    set_afk(repo, f"limits:\n  build_usd: 1\ngates:\n  testing: {GOOD_GATE}\n")
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(repo.parent / "stub.log"), "STUB_COST": "2"}
    subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], env=env, capture_output=True)
    state = task_file(repo, "STATE.md")
    assert re.search(r"Last failed command: `python3 check_t1.py` exit 1 at the red check: .*ModuleNotFoundError", state)


def test_slice3_stage_cost_is_logged(repo):
    assert run(repo, "run", TASK).returncode == 0
    assert re.search(r"\[build\] All 2 tasks green\. Cost \$1\.25\. Models: [^\n]*Next: gates\.",
                     task_file(repo, "STATE.md"))


def test_slice3_afk_yml_template_parses_with_defaults():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    data = afk.parse_afk((PLUGIN / "templates" / "afk.yml").read_text())
    assert data["limits"] == afk.DEFAULT_LIMITS
    assert list(data["gates"]) == ["testing", "contract", "accessibility", "performance", "observability", "security"]
    assert set(data["gates"].values()) == {""}
    assert afk.escape_patterns(data) == afk.DEFAULT_ESCAPES


def test_template_has_an_empty_evals_section():
    """ship-evals-gate R6: the template shows the evals gate settings, empty, each with a comment."""
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    text = (PLUGIN / "templates" / "afk.yml").read_text()
    assert afk.parse_afk(text)["evals"] == {"command": "", "paths": ""}
    block = text[:text.index("\nevals:")].rsplit("\n\n", 1)[-1]
    assert "command" in block and "paths" in block and block.startswith("#"), block


def test_slice3_a_session_that_runs_out_of_budget_is_a_limit(repo):
    """The real CLI exits 1 with subtype error_max_budget_usd and an empty result (tracer run 2026-11-23)."""
    run(repo, "run", TASK, mode="budget")
    state = task_file(repo, "STATE.md")
    assert re.search(r"Blocked: limit build_usd \$10 reached in a session: Reached maximum budget \(\$0\.01\)\. "
                     r"Spent \$0\.13 in build", state)


# --- slice 4: approval gates ---------------------------------------------------------------------


def mark_t2_for_approval(repo):
    design = repo / "docs" / "tasks" / TASK / "DESIGN.md"
    design.write_text(design.read_text().replace("- T2: Widen it.", "- T2: Widen it (approval)."))
    git(repo, "commit", "-qam", "mark T2")


def test_slice4_task_graph_reads_approval_marks():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    graph = afk.task_graph("- T1: a. Done: `x` exits 0.\n- T2: b (approval). after: T1. Done: `y` exits 0.\n")
    assert [t.approval for t in graph] == [False, True]


def test_slice4_approval(repo):
    """D10: build stops before a marked slice; approve records the line and the next run builds it."""
    mark_t2_for_approval(repo)
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(r"\[build\] Blocked: T2 is marked \(approval\)", state)
    assert not any("T2" in p for p in calls(repo)), "no session runs for T2 before the approval"
    result = run(repo, "approve", TASK, "--slice", "T2", "--words", "Migration is fine")
    assert result.returncode == 0, result.stdout
    assert re.search(r'^Approval T2: Eval User, \d{4}-\d\d-\d\dT[\d:]+Z, "Migration is fine"$', task_file(repo, "BUILD.md"),
                     re.M)
    assert front(task_file(repo, "STATE.md"), "status") == "in-progress"
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked")


def test_slice4_approve_a_slice_needs_a_marked_slice(repo):
    run(repo, "run", TASK)
    result = run(repo, "approve", TASK, "--slice", "T9", "--words", "ok")
    assert result.returncode == 1 and "T9" in result.stdout


def test_slice4_backstop(repo):
    """D10: a changed path that matches approval: with no approval blocks before the next stage."""
    set_afk(repo, f"approval:\n  - '**/feature_t2.py'\ngates:\n  testing: {GOOD_GATE}\n")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("gates", "blocked")
    assert re.search(r"\[gates\] Blocked: approval: `feature_t2.py` matches `\*\*/feature_t2.py` in feat\(T2\)", state)
    assert not any("REVIEW.md" in p for p in calls(repo))
    assert run(repo, "approve", TASK, "--slice", "T2", "--words", "ok").returncode == 0
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked")


def test_slice4_path_patterns():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    assert afk.path_matches("db/migrations/001.sql", "**/migrations/**")
    assert afk.path_matches("migrations/001.sql", "**/migrations/**")
    assert not afk.path_matches("src/app.py", "**/migrations/**")


# --- executable config: built-in approval paths (task 2026-12-06-gate-executable-config) -------

BUILT_IN_BLOCK = (r"\[gates\] Blocked: approval: `\.github/workflows/ci\.yml` matches built-in "
                  r"`\.github/workflows/\*\*` in feat\(T2\) with no approval\. Run /kairyn:build \S+ approve T2")


def name_ci_in_design(repo):
    """DESIGN.md names the workflow file, so the design gate passes after the approval."""
    design = repo / "docs" / "tasks" / TASK / "DESIGN.md"
    design.write_text(design.read_text().replace("`feature_t2.py` (new).", "`feature_t2.py` (new), `.github/workflows/ci.yml`."))
    git(repo, "commit", "-qam", "name ci.yml")


def test_exec_config_blocks_with_no_afk_yml_line(repo):
    """R1, R3, R7: with no afk.yml approval: line, a slice that changes a workflow blocks before gates."""
    name_ci_in_design(repo)
    assert run(repo, "run", TASK, mode="exec_config").returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("gates", "blocked")
    assert re.search(BUILT_IN_BLOCK, state), state
    assert not any("REVIEW.md" in p for p in calls(repo))


def test_exec_config_approve_lets_the_run_go_on(repo):
    """R4: the existing approve command lets the next run pass the backstop."""
    name_ci_in_design(repo)
    run(repo, "run", TASK, mode="exec_config")
    assert re.search(BUILT_IN_BLOCK, task_file(repo, "STATE.md"))
    assert run(repo, "approve", TASK, "--slice", "T2", "--words", "CI change is fine").returncode == 0
    assert run(repo, "run", TASK, mode="exec_config").returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked")


def test_exec_config_builtin_globs():
    """R2, R6: the built-in globs match executable config at any depth, and nothing else."""
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    def hit(path):
        return any(afk.path_matches(path, p) for p in afk.BUILTIN_APPROVAL)
    for path in (".claude/settings.json", ".claude/settings.local.json", ".claude/hooks/guard.sh",
                 ".github/workflows/ci.yml", ".githooks/pre-commit", ".husky/pre-push", "Makefile",
                 "web/Makefile", "package.json", "web/app/package.json"):
        assert hit(path), path
    for path in ("src/app.py", "docs/Makefile.md", "package.json.bak", ".claude/skills/x/SKILL.md", "README.md"):
        assert not hit(path), path


def test_exec_config_afk_yml_adds_but_does_not_replace(repo):
    """R5, D3: an afk.yml approval: list with another glob does not turn off the built-in globs."""
    name_ci_in_design(repo)
    set_afk(repo, f"approval:\n  - '**/other.py'\ngates:\n  testing: {GOOD_GATE}\n")
    run(repo, "run", TASK, mode="exec_config")
    assert re.search(BUILT_IN_BLOCK, task_file(repo, "STATE.md"))


def test_exec_config_afk_yml_glob_still_blocks(repo):
    """R5: an afk.yml glob still blocks, and its line does not say built-in."""
    set_afk(repo, f"approval:\n  - '**/feature_t2.py'\ngates:\n  testing: {GOOD_GATE}\n")
    run(repo, "run", TASK)
    state = task_file(repo, "STATE.md")
    assert re.search(r"\[gates\] Blocked: approval: `feature_t2\.py` matches `\*\*/feature_t2\.py` in feat\(T2\)", state)
    assert "built-in" not in state


def test_exec_config_no_listed_path_reaches_review(repo):
    """R6: a run that changes no listed path needs no approval."""
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "blocked")
    assert "approval" not in state.split("---", 2)[2].lower()


def test_slice4_design_marks_approval_slices():
    slices = (PLUGIN / "stages" / "_slices.md").read_text()
    assert "(approval)" in slices and "approval:" in slices


# --- slice 5: the full gate chain ---------------------------------------------------------------

SIX = ("testing", "contract", "accessibility", "performance", "observability", "security")


def gate_rows(repo, built_in=False):
    """GATES.md rows; without built_in, the rows of the afk.yml gates only (the review gates come first)."""
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in task_file(repo, "GATES.md").splitlines()
            if line.startswith("| ") and not line.startswith("| Gate")]
    return rows if built_in else [r for r in rows if r[0] not in ("design", "commits", "sessions", "evals")]


def test_slice5_gates(repo):
    """D9: gates run in order; the exit code decides; an empty command is `not set`, never a pass."""
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  contract:\n  accessibility:\n  performance: true\n"
                  "  observability:\n  security: true\n")
    assert run(repo, "run", TASK).returncode == 0
    rows = gate_rows(repo)
    assert [r[0] for r in gate_rows(repo, built_in=True)] == ["design", "commits", "sessions", "evals", *SIX]
    assert [r[0] for r in rows] == list(SIX)
    assert [r[1] for r in rows] == ["pass", "not set", "not set", "pass", "not set", "pass"]
    assert front(task_file(repo, "STATE.md"), "stage") == "review"
    assert re.search(r"\[gates\] 3 pass, 3 not set: contract, accessibility, observability\.", task_file(repo, "STATE.md"))


def test_slice5_security_runs_last(repo):
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  security: true\n  performance: true\n")
    assert run(repo, "run", TASK).returncode == 0
    assert re.search(r"Blocked: readiness: the security gate must be last", task_file(repo, "STATE.md"))
    assert calls(repo) == []


def test_slice5_ai_check_runs_after_its_command(repo):
    """D9: an AI check runs inside a gate only after the gate's command passes, read-only."""
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  observability: true\n  security:\n"
                  "checks:\n  observability: Each new code path writes a log line.\n  security: No secret in the diff.\n")
    assert run(repo, "run", TASK).returncode == 0
    checks = [p for p in calls(repo) if "gate check" in p]
    assert len(checks) == 1 and "Each new code path writes a log line." in checks[0], "no check for a not set gate"
    args = [a for a, p in zip(args_log(repo), calls(repo)) if "gate check" in p][0]
    assert "--disallowedTools" in args
    assert gate_rows(repo)[1][:4] == ["observability", "pass", "0", "check: pass"]


def test_slice5_a_failed_ai_check_fails_the_gate(repo):
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  observability: true\n"
                  "checks:\n  observability: Each new code path writes a log line.\n")
    assert run(repo, "run", TASK, mode="gate_fail").returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("gates", "blocked")
    assert re.search(r"Blocked: gate observability check failed: no log line for the new path", state)
    assert gate_rows(repo)[1][:4] == ["observability", "fail", "0", "check: no log line for the new path"]


# --- slice 6: push, pull request, merge, install -------------------------------------------------

GH = ROOT / "tests" / "stubs" / "gh"


def with_remote(repo):
    remote = repo.parent / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    git(remote, "symbolic-ref", "HEAD", "refs/heads/main")   # origin's default branch, as GitHub has one
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-q", "origin", "main")
    return remote


def run_gh(repo, *args, mode="good", gh_mode=""):
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "KAIRYN_GH": str(GH), "STUB_LOG": str(repo.parent / "stub.log"),
           "STUB_MODE": mode, "GH_LOG": str(repo.parent / "gh.log"), "GH_MODE": gh_mode}
    return subprocess.run([sys.executable, str(AFK), *args, "--root", str(repo)], capture_output=True, text=True,
                          env=env)


def gh_calls(repo):
    log = repo.parent / "gh.log"
    return log.read_text().splitlines() if log.exists() else []


def test_slice6_gh(repo):
    """D11: build ends with a push and one pull request; review posts REVIEW.md; approve merges."""
    remote = with_remote(repo)
    assert run_gh(repo, "run", TASK).returncode == 0
    calls_ = gh_calls(repo)
    assert any(c.startswith(f"pr create --base main --head kairyn/{TASK}") for c in calls_)
    assert sum(c.startswith("pr create") for c in calls_) == 1
    assert any(c.startswith(f"pr comment kairyn/{TASK} --body-file ") and c.endswith("REVIEW.md") for c in calls_)
    branch_tip = subprocess.run(["git", "-C", str(remote), "rev-parse", f"kairyn/{TASK}"], capture_output=True,
                                text=True).stdout.strip()
    assert branch_tip == git(worktree(repo), "rev-parse", "HEAD").strip(), "the pushed branch has the review commit"
    assert "https://github.com/example/repo/pull/1" in task_file(repo, "STATE.md")
    result = run_gh(repo, "approve", TASK, "--words", "Ship it")
    assert result.returncode == 0, result.stdout + result.stderr
    assert gh_calls(repo)[-1] == f"pr merge kairyn/{TASK} --merge"
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("review", "done")


def test_slice6_merge_failure_blocks(repo):
    with_remote(repo)
    run_gh(repo, "run", TASK)
    result = run_gh(repo, "approve", TASK, "--words", "Ship it", gh_mode="merge_fail")
    assert result.returncode == 1 and "base branch policy" in result.stdout
    state = task_file(repo, "STATE.md")
    assert front(state, "status") == "blocked"
    assert re.search(r'^Decision: Eval User, .*"Ship it"$', task_file(repo, "REVIEW.md"), re.M)
    assert re.search(r"\[review\] Blocked: gh pr merge failed: .*base branch policy", state)


def test_slice6_no_remote(repo):
    """D11: with no remote, nothing is pushed and approve only records the decision."""
    assert run_gh(repo, "run", TASK).returncode == 0
    assert gh_calls(repo) == []
    assert re.search(r"\[build\] No remote: no push and no pull request\.", task_file(repo, "STATE.md"))
    assert run_gh(repo, "approve", TASK, "--words", "Ship it").returncode == 0
    assert gh_calls(repo) == [] and front(task_file(repo, "STATE.md"), "status") == "done"


def test_slice6_no_gh(repo):
    with_remote(repo)
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "KAIRYN_GH": str(repo.parent / "missing-gh"),
           "STUB_LOG": str(repo.parent / "stub.log")}
    subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], env=env, capture_output=True)
    state = task_file(repo, "STATE.md")
    assert re.search(r"\[build\] Pushed kairyn/2026-01-05-feature\. No gh: no pull request\.", state)
    assert front(state, "stage") == "review"


def test_slice6_init(tmp_path):
    """R16: init creates .kairyn/afk.yml from the template; afk.py creates it in a repo set up before."""
    from helpers import make_good_repo
    repo = make_good_repo(tmp_path / "fresh")
    assert (repo / ".kairyn" / "afk.yml").read_text() == (PLUGIN / "templates" / "afk.yml").read_text()


def test_slice6_init_keeps_an_edited_afk_yml(tmp_path):
    from helpers import make_good_repo
    repo = make_good_repo(tmp_path / "fresh")
    (repo / ".kairyn" / "afk.yml").write_text("gates:\n  testing: make test\n")
    subprocess.run(["bash", str(PLUGIN / "scripts" / "init.sh"), str(repo)], check=True, capture_output=True)
    assert (repo / ".kairyn" / "afk.yml").read_text() == "gates:\n  testing: make test\n"


def test_slice6_afk_creates_a_missing_afk_yml(repo):
    """An upgraded repo has the template but no .kairyn/afk.yml: the run creates it and stops before a worktree."""
    (repo / ".kairyn" / "afk.yml").unlink()
    (repo / ".kairyn" / "templates").mkdir()
    (repo / ".kairyn" / "templates" / "afk.yml").write_text((PLUGIN / "templates" / "afk.yml").read_text())
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "upgraded repo")
    result = run(repo, "run", TASK)
    assert result.returncode == 1 and "Created .kairyn/afk.yml" in result.stdout
    assert (repo / ".kairyn" / "afk.yml").is_file() and not worktree(repo).exists()


# --- slice 8: review fixes from the real reviewer run (2026-11-23) --------------------------------


def test_slice8_reviewer_gets_the_diff_in_its_prompt(repo):
    """A PreToolUse hook (rtk) rewrote `git diff`, so the read-only reviewer could not run it. afk.py passes the diff."""
    run(repo, "run", TASK)
    prompt = reviewer_calls(repo)[0]
    assert "+VALUE = 1" in prompt and "check_t1.py" in prompt
    assert "docs/tasks/" not in prompt.split("Diff:", 1)[1], "the task's own files are not part of the diff"


def test_slice8_gate_check_gets_the_diff_in_its_prompt(repo):
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  observability: true\n"
                  "checks:\n  observability: Each new code path writes a log line.\n")
    run(repo, "run", TASK)
    check = next(p for p in calls(repo) if "gate check" in p)
    assert "+VALUE = 1" in check


def test_slice8_second_review_treats_fixes_as_in_scope(repo):
    run(repo, "run", TASK, mode="review_fixable")
    second = reviewer_calls(repo)[1]
    assert "feature_t1.VALUE has no test for 0." in second and "in scope" in second


def test_slice8_adding_to_a_test_file_is_not_a_test_edit(repo):
    run(repo, "run", TASK, mode="add_test")
    assert "test edit" not in task_file(repo, "BUILD.md")


def test_slice8_diff_is_cut_when_long():
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    text = afk.clip_diff("x" * 100, limit=40, stat=" a.py | 2 +-")
    assert len(text) < 200 and "a.py" in text and "cut" in text


# --- first-mate hub T1: afk.py mirrors STATE.md log lines to the milestone log ------------------


def test_afk_update_mirrors_state_log_line(repo):
    (repo / ".kairyn" / "milestones.yml").write_text("write:\n  log: .session/milestones.log\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "milestones on")
    assert run(repo, "run", TASK).returncode == 0
    log = (repo / ".session" / "milestones.log").read_text().splitlines()
    state = task_file(repo, "STATE.md")
    assert re.search(rf"^\S+Z \[{TASK}\] build: Build started\.$", log[0]), log
    for line in log:
        stamp, _, rest = line.partition(f" [{TASK}] ")
        stage, _, text = rest.partition(": ")
        assert f"{stamp} [{stage}] {text}" in state, line
    assert len(log) == len(re.findall(r"^- \S+Z \[(?:build|gates|review)\] ", state, re.M)), "one milestone per afk.py log line"


def test_afk_writes_no_milestones_without_settings(repo):
    assert run(repo, "run", TASK).returncode == 0
    assert not (repo / ".session").exists()


def test_afk_sessions_run_with_milestone_hooks_off(repo):
    assert run(repo, "run", TASK).returncode == 0
    seen = (repo.parent / "stub.log.env").read_text().splitlines()
    assert seen and set(seen) == {"KAIRYN_MILESTONES=off"}, seen


def test_afk_run_goes_on_when_milestones_cannot_be_written(repo):
    """F3: a bad milestones.yml or a log path with no write access never stops an AFK run."""
    for text in ("write:\n  this line has no colon\n", "write:\n  log: /proc/no-such-dir/milestones.log\n"):
        (repo / ".kairyn" / "milestones.yml").write_text(text)
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "bad milestones settings")
        out = run(repo, "run", TASK)
        assert out.returncode == 0 and "Traceback" not in out.stdout + out.stderr, out.stderr
        assert "Build started." in task_file(repo, "STATE.md")



# --- task 2026-11-26-split-build-routing ----------------------------------------------------


def sessions(repo):
    """(prompt, --model) of each stub call, in order."""
    return [(p, re.search(r"--model (\S+)", a).group(1)) for p, a in zip(calls(repo), args_log(repo))]


def build_parts(repo):
    """(T<n>, part, model) of each build session; fix rounds left out."""
    return [(re.search(r"\bT\d+\b", p).group(0), "tests" if "tests part" in p else "code" if "code part" in p else "?", m)
            for p, m in sessions(repo) if "BUILD.md" in p and "fix round" not in p]


def test_build_runs_tests_part_on_opus_then_code_part_on_sonnet(repo):
    """R1, R4, D3, D5: Opus writes the test commit, Sonnet the code; each prompt names its one commit."""
    assert run(repo, "run", TASK).returncode == 0
    assert build_parts(repo) == [("T1", "tests", "opus"), ("T1", "code", "sonnet"),
                                 ("T2", "tests", "opus"), ("T2", "code", "sonnet")]
    prompts = [p for p, _ in sessions(repo) if "BUILD.md" in p]
    test_sha = next(line.split()[0] for line in git(worktree(repo), "log", "--format=%h %s").splitlines()
                    if line.split(" ", 1)[1].startswith("test(T1)"))
    assert "`test(T1)`" in prompts[0] and "feat(T1)" not in prompts[0]
    assert "`feat(T1)`" in prompts[1] and test_sha in prompts[1]


@pytest.mark.parametrize("mode,reason", [("no_test", r"no test\(T1\) commit"), ("no_red", r"red check passed")])
def test_build_blocks_before_code_without_a_red_test(repo, mode, reason):
    """R2, R3: no test commit, or a test that passes at it, blocks before the Sonnet code part."""
    assert run(repo, "run", TASK, mode=mode).returncode == 0
    state = task_file(repo, "STATE.md")
    assert (front(state, "stage"), front(state, "status")) == ("build", "blocked")
    assert re.search(rf"\[build\] Blocked: T1: {reason}", state)
    assert build_parts(repo) == [("T1", "tests", "opus")], "no code part runs"


def test_resume_with_red_test_runs_only_the_code_part(repo):
    """R6, A1: a resume does not write a red test again."""
    assert run(repo, "run", TASK, mode="no_feat").returncode == 0
    assert re.search(r"\[build\] Blocked: T1: no feat\(T1\) commit", task_file(repo, "STATE.md"))
    for suffix in ("", ".args", ".cwd", ".env"):
        Path(str(repo.parent / "stub.log") + suffix).unlink()
    assert run(repo, "run", TASK).returncode == 0
    assert build_parts(repo) == [("T1", "code", "sonnet"), ("T2", "tests", "opus"), ("T2", "code", "sonnet")]
    subjects = git(worktree(repo), "log", "--format=%s").splitlines()
    assert sum(s.startswith("test(T1)") for s in subjects) == 1


def test_afk_roles_run_on_their_models(repo):
    """R7, R8, A2: the fix round on Sonnet, the reviewer Opus, a gate check Sonnet, the review Opus."""
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  observability: true\n"
                  "checks:\n  observability: Each new code path writes a log line.\n")
    assert run(repo, "run", TASK, mode="review_fixable").returncode == 0

    def models(test):
        return {m for p, m in sessions(repo) if test(p)}
    assert models(lambda p: "fix round" in p and "reviewer" not in p) == {"sonnet"}
    assert models(lambda p: "reviewer" in p) == {"opus"}
    assert models(lambda p: "gate check" in p) == {"sonnet"}
    assert models(lambda p: "REVIEW.md" in p and "reviewer" not in p) == {"opus"}


def test_each_afk_role_has_a_model():
    """D5: a role with no MODELS entry would run on a silent default."""
    import afk
    roles = set(re.findall(r'self\.claude\(\s*"([\w-]+)"', AFK.read_text()))
    assert roles and roles <= set(afk.MODELS), f"roles with no model: {roles - set(afk.MODELS)}"
    assert afk.MODELS == {"build-tests": "opus", "build-code": "sonnet", "reviewer": "opus", "gate": "sonnet",
                          "review": "opus"}


def test_build_stage_names_tests_and_code_parts():
    """R9: each session reads which steps are its own; the code part changes no test file."""
    text = (PLUGIN / "stages" / "BUILD.md").read_text()
    assert re.search(r"tests part.*steps 1-3", text, re.I) and re.search(r"code part.*steps 4-6", text, re.I)
    assert re.search(r"code part.*changes? no test file", text, re.I | re.S)


@pytest.mark.parametrize("path", ["plugin/scripts/afk.py", ".harness/workflows/afk-run.md",
                                  "plugin/harness/.harness/workflows/afk-run.md"])
def test_afk_docs_name_build_parts(path):
    """R11: each doc names the two build parts and their models."""
    text = (ROOT / path).read_text()
    assert re.search(r"tests part[^.\n]*Opus", text) and re.search(r"code part[^.\n]*Sonnet", text), path


# --- task 2026-12-06-clean-eval-env (T4) ------------------------------------------------------


def efforts(repo):
    """The --effort of each stub call, None where none was passed."""
    return [(re.search(r"--effort (\S+)", a) or [None, None])[1] for a in args_log(repo)]


def test_afk_efforts_table_has_the_models_keys():
    """R4, D7: one effort per MODELS role, each medium."""
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    assert afk.EFFORTS == {role: "medium" for role in afk.MODELS}


def test_afk_passes_effort_from_table(repo):
    """R4, AC5: each AFK session gets --effort medium."""
    assert run(repo, "run", TASK).returncode == 0
    seen = efforts(repo)
    assert seen and set(seen) == {"medium"}, seen


def test_afk_env_drops_effort_env(repo):
    """R9, AC10: CLAUDE_CODE_EFFORT_LEVEL would beat --effort, so no session gets it."""
    env = {**os.environ, "KAIRYN_CLAUDE": str(STUB), "STUB_LOG": str(repo.parent / "stub.log"),
           "CLAUDE_CODE_EFFORT_LEVEL": "high"}
    r = subprocess.run([sys.executable, str(AFK), "run", TASK, "--root", str(repo)], capture_output=True, text=True,
                       env=env)
    assert r.returncode == 0, r.stderr
    seen = (repo.parent / "stub.log.effort").read_text().splitlines()
    assert seen and set(seen) == {"CLAUDE_CODE_EFFORT_LEVEL="}, seen


def set_settings(repo, name, level):
    (repo / ".claude").mkdir(exist_ok=True)
    (repo / ".claude" / name).write_text(f'{{"effortLevel": "{level}"}}\n')
    git(repo, "add", "-f", f".claude/{name}")   # -f: a global gitignore can list settings.local.json
    git(repo, "commit", "-qm", f"{name} effortLevel {level}")


@pytest.mark.parametrize("files,level", [((("settings.json", "high"),), "high"),
                                         ((("settings.json", "high"), ("settings.local.json", "low")), "low")])
def test_afk_respects_project_effort(repo, files, level):
    """R10, AC6: a project effortLevel (local first) means no --effort, and the cost line logs that level."""
    for name, value in files:
        set_settings(repo, name, value)
    assert run(repo, "run", TASK).returncode == 0
    seen = efforts(repo)
    assert seen and set(seen) == {None}, seen
    state = task_file(repo, "STATE.md")
    assert re.search(rf"\[build\] All 2 tasks green\. Cost \$[\d.]+\. Models: claude-opus-5-5 \({level}, project setting\), "
                     rf"claude-sonnet-5-5 \({level}, project setting\)\. Next: gates\.", state), state


def test_afk_project_effort_reads_local_then_project(tmp_path):
    """R10: settings.local.json first, then settings.json, else None."""
    sys.path.insert(0, str(PLUGIN / "scripts"))
    import afk
    assert afk.project_effort(tmp_path) is None
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").write_text('{"effortLevel": "high"}')
    assert afk.project_effort(tmp_path) == "high"
    (tmp_path / ".claude" / "settings.local.json").write_text('{"model": "opus"}')
    assert afk.project_effort(tmp_path) == "high"
    (tmp_path / ".claude" / "settings.local.json").write_text('{"effortLevel": "low"}')
    assert afk.project_effort(tmp_path) == "low"


def test_afk_cost_lines_name_models(repo):
    """R5, AC7: the build, gates and review cost lines name each model ID from modelUsage, with its effort."""
    set_afk(repo, f"gates:\n  testing: {GOOD_GATE}\n  observability: true\n"
                  "checks:\n  observability: Each new code path writes a log line.\n")
    assert run(repo, "run", TASK).returncode == 0
    state = task_file(repo, "STATE.md")
    assert re.search(r"\[build\] All 2 tasks green\. Cost \$[\d.]+\. "
                     r"Models: claude-opus-5-5 \(medium\), claude-sonnet-5-5 \(medium\)\. Next: gates\.", state), state
    assert re.search(r"\[gates\] [^\n]*Cost \$[\d.]+\. Models: claude-sonnet-5-5 \(medium\)\. Next: review\.", state), state
    assert re.search(r"\[review\] Cost \$[\d.]+\. Models: claude-opus-5-5 \(medium\)\. Waiting for the merge", state), state


# --- task 2026-12-06-clean-eval-env (T5) ------------------------------------------------------


def test_afk_run_doc_names_efforts():
    """T5, R4, R10, R5: afk-run.md says each session gets --effort from EFFORTS (medium), a project
    effortLevel wins with no --effort, and the Cost $ lines name model IDs with their effort."""
    text = (ROOT / ".harness/workflows/afk-run.md").read_text()
    assert re.search(r"`--effort`[^\n]*`EFFORTS`[^\n]*medium|`EFFORTS`[^\n]*`--effort`[^\n]*medium", text)
    assert re.search(r"`effortLevel`[^\n]*`\.claude/settings\.local\.json`[^\n]*`\.claude/settings\.json`", text)
    assert re.search(r"`effortLevel`[^\n]*no `--effort`", text)
    assert re.search(r"`Cost \$`[^\n]*model ID[^\n]*effort", text)
