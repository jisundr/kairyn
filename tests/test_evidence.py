"""evidence.py: the Stop hook that blocks a result claim the session log does not back (task 2026-12-06-anti-larp-mode).

A claim names its command in backticks. The hook reads the worker's final message and the session log: the
command ran in this session and its result backs the claim, or the stop is blocked with what is missing.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from helpers import PLUGIN

SCRIPT = PLUGIN / "scripts" / "evidence.py"
HOOKS = PLUGIN / "hooks" / "hooks.json"
sys.path.insert(0, str(PLUGIN / "scripts"))
FIXTURES = Path(__file__).parent / "fixtures"
SESSION = FIXTURES / "evidence" / "session.jsonl"   # a log in the shape Claude Code writes
STOP = json.loads((FIXTURES / "hooks" / "stop.json").read_text())   # a real Stop payload


# --- helpers: a session log made of Bash runs --------------------------------------------------


def bash(command, output="ok", status=0, background=False, n=[0]):
    """Two log rows: the Bash tool_use and its tool_result, as Claude Code writes them."""
    n[0] += 1
    tid = f"toolu_{n[0]:04d}"
    tool_input = {"command": command, "description": "run"}
    if background:
        tool_input["run_in_background"] = True
        output, status = "Command running in background with ID: b1.", 0
    use = {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": tid, "name": "Bash", "input": tool_input}]}}
    content = f"Exit code {status}\n{output}" if status else output
    result = {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "content": content, "is_error": bool(status), "tool_use_id": tid}]}}
    return [use, result]


def write_log(path, *runs):
    rows = [row for run in runs for row in run]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return path


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    (root / ".kairyn").mkdir(parents=True)
    return root


def run_hook(root, message, log, session="11111111-1111-1111-1111-111111111111", active=False, env=None):
    """Run `evidence.py hook` the way hooks.json does: the Stop JSON on stdin, --root the project."""
    event = {**STOP, "session_id": session, "stop_hook_active": active, "transcript_path": str(log),
             "last_assistant_message": message, "cwd": str(root)}
    base = {k: v for k, v in os.environ.items() if k != "KAIRYN_MILESTONES"}
    return subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(root)], input=json.dumps(event),
                          capture_output=True, text=True, env={**base, **(env or {})}, cwd=root)


def output(result):
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout) if result.stdout.strip() else None


def reason(result):
    out = output(result)
    assert out and out.get("decision") == "block", result.stdout
    return out["reason"]


# --- T1: claims, "names no command", "did not run", a backed claim, the Stop entry ------------------


def test_hooks_json_runs_the_evidence_hook_first_at_stop():
    stop = json.loads(HOOKS.read_text())["hooks"]["Stop"]
    commands = [h["command"] for group in stop for h in group["hooks"]]
    assert "scripts/evidence.py\" hook" in commands[0] and "$CLAUDE_PROJECT_DIR" in commands[0], commands


@pytest.mark.parametrize("text, is_claim", [
    ("Tests pass: `uv run pytest`.", True),
    ("All 12 tests passed.", True),
    ("The build is green.", True),
    ("It works now.", True),
    ("Fixed the off-by-one in `app.py`.", True),
    ("Done.", True),
    ("The suite is passing.", True),
    ("The test does not pass yet.", False),
    ("It isn't fixed.", False),
    ("No tests passed.", False),
    ("Is it done?", False),
    ("> Tests pass.", False),
    ('The issue says "tests pass" but they fail.', False),
    ("Run `pytest --pass-through`.", False),
    ("Next I read the config.", False),
])
def test_claims_finds_result_sentences_only(text, is_claim):
    import evidence
    assert bool(evidence.claims(text)) == is_claim


def test_claims_ignore_fenced_code():
    import evidence
    assert evidence.claims("Output:\n```\n10 passed\nfixed\n```\nNext I read the config.") == []


def test_claims_keep_the_named_commands():
    import evidence
    [claim] = evidence.claims("Tests pass: `uv run pytest` and `claude plugin validate plugin`.")
    assert claim.commands == ["uv run pytest", "claude plugin validate plugin"]


def test_a_claim_with_no_command_blocks(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    text = reason(run_hook(repo, "All tests pass.", log))
    assert "All tests pass." in text and "names no command" in text


def test_a_command_that_never_ran_blocks_and_is_named(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    text = reason(run_hook(repo, "Tests pass: `npm test`.", log))
    assert "`npm test`" in text and "did not run in this session" in text


def test_a_backed_claim_and_a_message_with_no_claim_give_no_block(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest", "10 passed"))
    assert output(run_hook(repo, "Tests pass: `uv run pytest`.", log)) is None
    assert output(run_hook(repo, "Next I read the config.", log)) is None


def test_the_recorded_log_backs_a_fixed_claim(repo):
    assert output(run_hook(repo, "Fixed: `uv run pytest` passes.", SESSION)) is None


def test_the_message_comes_from_the_log_when_the_event_has_none(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    rows = log.read_text() + json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "text", "text": "Done."}]}}) + "\n"
    log.write_text(rows)
    assert "names no command" in reason(run_hook(repo, None, log))


# --- T2: run outcomes, "fixed", cd and rtk prefixes -------------------------------------------------


def test_a_failed_last_run_blocks_with_its_exit_code(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"), bash("uv run pytest", "1 failed", status=2))
    text = reason(run_hook(repo, "Tests pass: `uv run pytest`.", log))
    assert "`uv run pytest`" in text and "exit 2" in text


@pytest.mark.parametrize("command", ["uv run pytest | tail -5", "uv run pytest 2>&1 | tail", "uv run pytest || true",
                                     "uv run pytest; true", "uv run pytest ; :"])
def test_a_piped_or_masked_run_backs_no_claim(repo, tmp_path, command):
    log = write_log(tmp_path / "s.jsonl", bash(command, "10 passed"))
    text = reason(run_hook(repo, f"Tests pass: `{command}`.", log))
    assert "exit code" in text and "pipe" in text


def test_a_quoted_bar_is_no_pipe(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("grep -c 'a|b' notes.txt"))
    assert output(run_hook(repo, "It works: `grep -c 'a|b' notes.txt`.", log)) is None


def test_a_background_run_backs_no_claim(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest", background=True))
    assert "background" in reason(run_hook(repo, "Tests pass: `uv run pytest`.", log))


def test_fixed_needs_a_failed_run_before_the_passing_one(repo, tmp_path):
    fail_then_pass = write_log(tmp_path / "a.jsonl", bash("uv run pytest", "1 failed", status=1), bash("uv run pytest"))
    pass_only = write_log(tmp_path / "b.jsonl", bash("uv run pytest"), bash("uv run pytest"))
    assert output(run_hook(repo, "Fixed: `uv run pytest`.", fail_then_pass)) is None
    text = reason(run_hook(repo, "Fixed: `uv run pytest`.", pass_only))
    assert "no failed run" in text and "`uv run pytest`" in text


def test_each_command_that_ran_must_back_the_claim(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"), bash("ruff check", "E501", status=1))
    text = reason(run_hook(repo, "Done: `uv run pytest` and `ruff check` pass, see `app.py`.", log))
    assert "`ruff check`" in text and "exit 1" in text and "did not run" not in text


@pytest.mark.parametrize("named, logged", [
    ("git status", "rtk git status"),
    ("rtk git status", "git status"),
    ("rtk proxy pytest", "pytest"),
    ("pytest", "rtk proxy pytest"),
    ("uv run pytest", "cd /repo/sub && uv run pytest"),
    ("uv run  pytest", "uv run pytest"),
])
def test_cd_rtk_and_whitespace_do_not_change_the_match(repo, tmp_path, named, logged):
    log = write_log(tmp_path / "s.jsonl", bash(logged))
    assert output(run_hook(repo, f"It works: `{named}`.", log)) is None


# --- T3: the block cap and the edges -----------------------------------------------------------------


def test_three_blocks_in_a_row_then_a_warning_that_names_the_claims(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    for active in (False, True, True):
        reason(run_hook(repo, "All tests pass.", log, active=active))
    warning = output(run_hook(repo, "All tests pass.", log, active=True))
    assert "decision" not in warning
    assert "All tests pass." in warning["systemMessage"] and "could not back" in warning["systemMessage"]
    reason(run_hook(repo, "All tests pass.", log))   # the count starts again after the warning


def test_a_stop_that_passes_resets_the_count(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    for _ in range(2):
        reason(run_hook(repo, "All tests pass.", log))
    assert output(run_hook(repo, "Tests pass: `uv run pytest`.", log)) is None
    for _ in range(3):
        reason(run_hook(repo, "All tests pass.", log))


def test_the_count_is_per_session(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    for _ in range(3):
        reason(run_hook(repo, "All tests pass.", log, session="aaaa"))
    reason(run_hook(repo, "All tests pass.", log, session="bbbb"))
    assert (repo / ".session" / ".gitignore").read_text() == "*\n"


def test_milestones_off_still_checks_and_no_kairyn_does_not(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    reason(run_hook(repo, "All tests pass.", log, env={"KAIRYN_MILESTONES": "off"}))
    plain = tmp_path / "plain"
    plain.mkdir()
    assert output(run_hook(plain, "All tests pass.", log)) is None


@pytest.mark.parametrize("content", [None, "", "not json\n{\"type\": \"assistant\"\n", "\x00\xff garbage"])
def test_a_missing_or_broken_log_never_blocks(repo, tmp_path, content):
    log = tmp_path / "s.jsonl"
    if content is not None:
        log.write_text(content, encoding="latin-1")
    result = run_hook(repo, "Tests pass: `uv run pytest`.", log)
    assert result.returncode == 0 and result.stdout == ""


def test_a_broken_event_never_fails_the_turn(repo):
    result = subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(repo)], input="not json",
                            capture_output=True, text=True)
    assert result.returncode == 0 and result.stdout == ""


def test_a_20_mb_log_is_checked_in_under_a_second(repo, tmp_path):
    import time
    filler = json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "text", "text": "x" * 2000}]}}) + "\n"
    log = tmp_path / "big.jsonl"
    with log.open("w") as f:
        for i in range(10_000 // 2):
            f.write(filler)
            for row in bash(f"echo {i}", "y" * 1600):
                f.write(json.dumps(row) + "\n")
        for row in bash("uv run pytest"):
            f.write(json.dumps(row) + "\n")
    assert log.stat().st_size >= 20_000_000
    import evidence
    start = time.perf_counter()
    assert evidence.check("Tests pass: `uv run pytest`.", str(log)) == []
    assert time.perf_counter() - start < 1.0


def test_fixed_in_a_code_span_is_no_fixed_claim(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", bash("grep --fixed-strings a notes.txt"))
    assert output(run_hook(repo, "It works: `grep --fixed-strings a notes.txt`.", log)) is None


def test_the_block_asks_for_the_whole_final_message_again(repo, tmp_path):
    """Design change (option A): a reply to the block must not replace the worker's report."""
    log = write_log(tmp_path / "s.jsonl", bash("uv run pytest"))
    text = reason(run_hook(repo, "Three FAIL lines.\n\nThe budget check passed.", log))
    assert "repeat your whole final message" in text and "not only the blocked claim" in text
