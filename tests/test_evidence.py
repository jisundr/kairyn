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
