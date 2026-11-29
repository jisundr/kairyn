"""tasklist.py: the kairyn task list in Claude Code's task list (task 2026-11-29-status-checklist).

The script works out the items from the task files. Its Stop hook gives Claude the exact task calls,
once, when the items differ from what it last gave that session.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from helpers import PLUGIN

SCRIPT = PLUGIN / "scripts" / "tasklist.py"
sys.path.insert(0, str(PLUGIN / "scripts"))
HOOK_FIXTURES = Path(__file__).parent / "fixtures" / "hooks"   # real Claude Code payloads

STAGES = ("grill", "requirements", "design", "build", "gates", "review")


def state(stage="design", status="in-progress", done=("grill", "requirements"), updated="2026-11-29T08:00:00Z",
          log="- 2026-11-29T08:00:00Z [design] Waiting for owner approval."):
    lines = ["---", "task: t", "title: \"T\"", f"stage: {stage}", f"status: {status}", "stages:"]
    for name in STAGES:
        value = "done" if name in done else ("in-progress" if name == stage else "pending")
        lines.append(f"  {name}: {value}")
    lines += ["created: 2026-11-29T07:00:00Z", f"updated: {updated}", "---", "", "# Log", "", log, ""]
    return "\n".join(lines)


def kairyn_repo(tmp_path, tasks=None):
    """A repo with .kairyn/ and task folders: {name: STATE.md text}."""
    repo = tmp_path / "repo"
    (repo / ".kairyn").mkdir(parents=True)
    for name, text in (tasks or {}).items():
        folder = repo / "docs" / "tasks" / name
        folder.mkdir(parents=True)
        (folder / "STATE.md").write_text(text)
    return repo


def stop_event(session="11111111-1111-1111-1111-111111111111", active=False):
    event = json.loads((HOOK_FIXTURES / "stop.json").read_text())
    event.update(session_id=session, stop_hook_active=active)
    return event


def hook(repo, payload, env=None):
    """Run `tasklist.py hook` the way hooks.json does: the hook JSON on stdin, --root the project."""
    base = {k: v for k, v in os.environ.items() if k not in ("KAIRYN_MILESTONES", "CLAUDE_CODE_ENABLE_TODO_TOOLS")}
    env = {"CLAUDE_CODE_ENABLE_TODO_TOOLS": "1", **(env or {})}
    return subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(repo)], input=json.dumps(payload),
                          capture_output=True, text=True, env={**base, **env}, cwd=repo)


def decision(result):
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    return json.loads(result.stdout) if result.stdout.strip() else None


# --- T1: stage items through the Stop hook ------------------------------------------------------


def test_stage_items_follow_stages_in_order(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    items = tasklist.items(repo)
    stages = [i for i in items if i["key"].startswith("stage:")]
    assert [i["key"] for i in stages] == [f"stage:{s}" for s in STAGES]
    assert [i["status"] for i in stages] == ["completed", "completed", "in_progress", "pending", "pending", "pending"]
    assert all(i["subject"].startswith("kairyn ") for i in items)
    assert stages[0]["blocked_by"] == []
    for before, after in zip(stages, stages[1:]):
        assert after["blocked_by"] == [before["key"]]


def test_the_open_task_with_the_latest_update_wins(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {
        "2026-11-28-old": state(stage="requirements", done=("grill",), updated="2026-11-28T10:00:00Z"),
        "2026-11-29-new": state(stage="design", updated="2026-11-29T09:00:00Z"),
        "2026-11-29-closed": state(stage="review", status="done", done=STAGES, updated="2026-11-29T10:00:00Z"),
    })
    assert tasklist.open_task(repo).name == "2026-11-29-new"
    design = next(i for i in tasklist.items(repo) if i["key"] == "stage:design")
    assert design["status"] == "in_progress"


def test_no_open_task_gives_no_items(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-closed": state(status="done", done=STAGES)})
    assert tasklist.items(repo) == []
    assert tasklist.items(kairyn_repo(tmp_path / "empty")) == []


def test_a_changed_list_blocks_once_with_the_calls(tmp_path):
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    first = decision(hook(repo, stop_event()))
    assert first["decision"] == "block"
    for stage in STAGES:
        assert f'create "kairyn {stage}"' in first["reason"]
    assert "TaskCreate" in first["reason"] and "TaskList" in first["reason"]
    assert decision(hook(repo, stop_event())) is None   # same items: no block
    record = repo / ".session" / "tasklist" / "11111111-1111-1111-1111-111111111111.json"
    assert record.is_file() and (repo / ".session" / ".gitignore").read_text().strip() == "*"


def test_a_change_gives_only_the_update(tmp_path):
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    decision(hook(repo, stop_event()))
    (repo / "docs" / "tasks" / "2026-11-29-a" / "STATE.md").write_text(
        state(stage="build", done=("grill", "requirements", "design"), updated="2026-11-29T09:00:00Z"))
    reason = decision(hook(repo, stop_event()))["reason"]
    assert 'update "kairyn design"' in reason and 'update "kairyn build"' in reason
    assert "create" not in reason.split("\n", 1)[1]
    assert 'update "kairyn grill"' not in reason


def test_a_new_session_gets_the_whole_list(tmp_path):
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    decision(hook(repo, stop_event()))
    other = decision(hook(repo, stop_event(session="22222222-2222-2222-2222-222222222222")))
    assert all(f'create "kairyn {stage}"' in other["reason"] for stage in STAGES)


def test_no_block_when_active_off_or_tools_not_on(tmp_path):
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    assert decision(hook(repo, stop_event(active=True))) is None
    assert decision(hook(repo, stop_event(), env={"KAIRYN_MILESTONES": "off"})) is None
    assert decision(hook(repo, stop_event(), env={"CLAUDE_CODE_ENABLE_TODO_TOOLS": "0"})) is None
    assert not (repo / ".session").exists()
    assert decision(hook(repo, stop_event())) is not None   # nothing was recorded by the skipped runs


def test_no_kairyn_folder_or_bad_input_does_nothing(tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    assert decision(hook(plain, stop_event())) is None
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    result = subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(repo)], input="not json",
                            capture_output=True, text=True, env={**os.environ, "CLAUDE_CODE_ENABLE_TODO_TOOLS": "1"})
    assert result.returncode == 0 and result.stdout == "" and "Traceback" not in result.stderr


def test_plugin_registers_the_stop_hook():
    hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]
    commands = [h["command"] for group in hooks["Stop"] for h in group["hooks"]]
    assert any("scripts/tasklist.py\" hook" in c and "CLAUDE_PROJECT_DIR" in c for c in commands)
