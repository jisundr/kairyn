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


# --- T2: the waits item, slice items, the worktree copy, +N more, bad files ---------------------

DESIGN = """---
task: t
stage: design
summary: "s"
---

# Design: T

## Tasks
- T1: tracer bullet: the first part. Files: `a.py`. Done: `true` exits 0.
- T2: the second part. Files: `b.py`. after: T1. Done: `true` exits 0.
- T3: the third part. Files: `c.py`. after: T1, T2. Done: `true` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|

Approval: {approval}
"""

BUILD = """# Build

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | aaa1111 | 1 | bbb2222 | 0 |
| T2 | ccc3333 | 1 |  |  |
"""


def by_key(items):
    return {i["key"]: i for i in items}


def write(repo, name, files):
    folder = repo / "docs" / "tasks" / name
    for file, text in files.items():
        (folder / file).write_text(text)


def test_a_blocked_task_names_the_file_that_waits(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state(status="blocked")})
    write(repo, "2026-11-29-a", {"CONCEPT.md": "Approval: Jo, 2026-11-29T07:00:00Z, \"Yes\"\n",
                                 "DESIGN.md": DESIGN.format(approval="pending")})
    items = by_key(tasklist.items(repo))
    assert [items[f"stage:{s}"]["status"] for s in ("grill", "requirements", "design")] == \
        ["completed", "completed", "in_progress"]
    assert items["waits"]["status"] == "in_progress"
    assert "DESIGN.md" in items["waits"]["subject"] and items["waits"]["subject"].startswith("kairyn ")
    assert "CONCEPT.md" not in items["waits"]["subject"]


def test_a_blocked_task_with_no_pending_file_names_the_last_log_line(tmp_path):
    import tasklist
    reason = "Blocked: gh pr create failed because the branch has no commits " + "x" * 100
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state(stage="build", status="blocked",
                                                         done=("grill", "requirements", "design"),
                                                         log=f"- 2026-11-29T08:00:00Z [build] {reason}")})
    waits = by_key(tasklist.items(repo))["waits"]
    assert "gh pr create failed" in waits["subject"]
    assert len(waits["subject"]) <= len("kairyn waits on you: ") + 80


def test_no_waits_item_while_the_task_runs(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state()})
    assert "waits" not in by_key(tasklist.items(repo))


def test_slice_items_from_design_and_build(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state(stage="build", done=("grill", "requirements", "design"))})
    write(repo, "2026-11-29-a", {"DESIGN.md": DESIGN.format(approval="Jo, 2026-11-29T07:00:00Z, \"Yes\""),
                                 "BUILD.md": BUILD})
    items = by_key(tasklist.items(repo))
    t1, t2, t3 = items["slice:T1"], items["slice:T2"], items["slice:T3"]
    assert t1["status"] == "completed" and t1["subject"].startswith("kairyn T1")
    assert t2["status"] == "in_progress" and "red" in t2["subject"]
    assert t3["status"] == "pending" and "red" not in t3["subject"]
    assert t1["blocked_by"] == [] and t2["blocked_by"] == ["slice:T1"]
    assert t3["blocked_by"] == ["slice:T1", "slice:T2"]


def git(*args):
    subprocess.run(["git", *args], check=True, capture_output=True)


def test_the_afk_worktree_copy_wins(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {"2026-11-29-a": state(stage="design")})
    git("init", "-q", "-b", "main", str(repo))
    common = Path(subprocess.run(["git", "-C", str(repo), "rev-parse", "--absolute-git-dir"],
                                 capture_output=True, text=True, check=True).stdout.strip())
    live = common / "kairyn" / "worktrees" / "2026-11-29-a" / "docs" / "tasks" / "2026-11-29-a"
    live.mkdir(parents=True)
    (live / "STATE.md").write_text(state(stage="build", done=("grill", "requirements", "design")))
    items = by_key(tasklist.items(repo))
    assert items["stage:design"]["status"] == "completed" and items["stage:build"]["status"] == "in_progress"


def test_other_open_tasks_give_one_more_item(tmp_path):
    import tasklist
    repo = kairyn_repo(tmp_path, {
        "2026-11-29-a": state(updated="2026-11-29T09:00:00Z"),
        "2026-11-29-b": state(updated="2026-11-29T08:00:00Z"),
        "2026-11-29-c": state(updated="2026-11-29T07:00:00Z"),
    })
    more = by_key(tasklist.items(repo))["more"]
    assert more["status"] == "pending" and "+2 more open kairyn tasks" in more["subject"]
    one = kairyn_repo(tmp_path / "one", {"2026-11-29-a": state()})
    assert "more" not in by_key(tasklist.items(one))


def test_bad_files_give_fewer_items_and_no_traceback(tmp_path):
    repo = kairyn_repo(tmp_path, {"2026-11-29-good": state(updated="2026-11-29T08:00:00Z"),
                                  "2026-11-29-broken": "no front matter here\n"})
    write(repo, "2026-11-29-good", {"DESIGN.md": "---\nbroken", "BUILD.md": "| T1 | not a row"})
    (repo / "docs" / "tasks" / "2026-11-29-bin").mkdir()
    (repo / "docs" / "tasks" / "2026-11-29-bin" / "STATE.md").write_bytes(b"\xff\xfe\x00")
    result = hook(repo, stop_event())
    assert "Traceback" not in result.stderr
    reason = decision(result)["reason"]
    assert 'create "kairyn design"' in reason and "kairyn T1" not in reason


def test_the_hook_ends_in_under_one_second_on_twenty_tasks(tmp_path):
    import time
    tasks = {f"2026-11-{i:02d}-t{i}": state(updated=f"2026-11-{i:02d}T08:00:00Z") for i in range(1, 21)}
    repo = kairyn_repo(tmp_path, tasks)
    for name in tasks:
        write(repo, name, {"DESIGN.md": DESIGN.format(approval="pending"), "BUILD.md": BUILD})
    start = time.monotonic()
    assert decision(hook(repo, stop_event()))["decision"] == "block"
    assert time.monotonic() - start < 1.0


# --- T3: /kairyn:tasks and the session start hint ----------------------------------------------

VAR = "CLAUDE_CODE_ENABLE_TODO_TOOLS"


def run(repo, *args, env=None, stdin=""):
    base = {k: v for k, v in os.environ.items() if k not in (VAR, "CLAUDE_CONFIG_DIR")}
    return subprocess.run([sys.executable, str(SCRIPT), *args, "--root", str(repo)], input=stdin,
                          capture_output=True, text=True, env={**base, **(env or {})}, cwd=repo)


def user_dir(tmp_path, settings=None):
    home = tmp_path / "config"
    home.mkdir(exist_ok=True)
    if settings is not None:
        (home / "settings.json").write_text(json.dumps(settings))
    return {"CLAUDE_CONFIG_DIR": str(home)}


def test_setup_adds_the_variable_and_keeps_other_keys(tmp_path):
    repo = kairyn_repo(tmp_path)
    local = repo / ".claude" / "settings.local.json"
    local.parent.mkdir()
    local.write_text(json.dumps({"permissions": {"allow": ["Bash(ls:*)"]}, "env": {"FOO": "bar"}}))
    result = run(repo, "setup", env=user_dir(tmp_path, {"env": {}}))
    assert result.returncode == 0, result.stderr
    assert "ADDED: .claude/settings.local.json" in result.stdout
    data = json.loads(local.read_text())
    assert data["env"] == {"FOO": "bar", VAR: "1"} and data["permissions"] == {"allow": ["Bash(ls:*)"]}
    assert sorted(p.name for p in (repo / ".claude").iterdir()) == ["settings.local.json"]


def test_setup_creates_the_local_file(tmp_path):
    repo = kairyn_repo(tmp_path)
    result = run(repo, "setup", env=user_dir(tmp_path))
    assert result.returncode == 0 and "ADDED" in result.stdout
    assert json.loads((repo / ".claude" / "settings.local.json").read_text()) == {"env": {VAR: "1"}}


def test_setup_changes_nothing_when_a_settings_file_sets_it(tmp_path):
    for where in ("user", "project", "local"):
        base = tmp_path / where
        repo = kairyn_repo(base)
        (repo / ".claude").mkdir()
        env = user_dir(base, {"env": {VAR: "1"}} if where == "user" else None)
        if where != "user":
            name = "settings.json" if where == "project" else "settings.local.json"
            (repo / ".claude" / name).write_text(json.dumps({"env": {VAR: "1"}}))
        before = {p.name: p.read_text() for p in (repo / ".claude").iterdir()}
        result = run(repo, "setup", env=env)
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith("SET: "), (where, result.stdout)
        assert {p.name: p.read_text() for p in (repo / ".claude").iterdir()} == before, where


def test_hint_shows_the_user_one_line_when_the_variable_is_missing(tmp_path):
    repo = kairyn_repo(tmp_path)
    out = run(repo, "hint", stdin="{}")
    assert out.returncode == 0 and out.stderr == ""
    message = json.loads(out.stdout)["systemMessage"]
    assert "/kairyn:tasks" in message and "\n" not in message
    assert run(repo, "hint", env={VAR: "1"}).stdout == ""
    plain = tmp_path / "plain"
    plain.mkdir()
    assert run(plain, "hint").stdout == ""


def test_plugin_registers_the_hint_and_ships_the_command():
    hooks = json.loads((PLUGIN / "hooks" / "hooks.json").read_text())["hooks"]
    commands = [h["command"] for group in hooks["SessionStart"] for h in group["hooks"]]
    assert any("scripts/tasklist.py\" hint" in c and "CLAUDE_PROJECT_DIR" in c for c in commands)
    text = (PLUGIN / "commands" / "tasks.md").read_text()
    assert "scripts/tasklist.py setup" in text and "model: haiku" in text


def test_the_tasks_eval_exists_with_its_dependencies():
    from pathlib import Path as P
    text = (P(__file__).resolve().parent.parent / "evals" / "promptfoo" / "tasks.yaml").read_text()
    depends = text.splitlines()[0]
    for dep in ("plugin/commands/tasks.md", "plugin/scripts/tasklist.py", "plugin/hooks/hooks.json"):
        assert dep in depends, dep
    for scenario in ("tasks_adds", "tasks_keeps", "tasklist_sync"):
        assert f"scenario: {scenario}" in text, scenario


# --- T4: the build watcher and the release ------------------------------------------------------


def test_the_watcher_prints_one_line_per_change_and_ends_with_the_run(tmp_path):
    import threading
    import time
    name = "2026-11-29-a"
    repo = kairyn_repo(tmp_path, {name: state(stage="build", done=("grill", "requirements", "design"))})
    path = repo / "docs" / "tasks" / name / "STATE.md"
    env = {k: v for k, v in os.environ.items() if k != VAR}
    proc = subprocess.Popen([sys.executable, str(SCRIPT), "watch", name, "--root", str(repo), "--interval", "0.05"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**env, VAR: "1"})

    def edits():
        time.sleep(0.4)   # a log line only: no item changes
        path.write_text(state(stage="build", done=("grill", "requirements", "design"),
                              log="- 2026-11-29T08:01:00Z [build] Build started."))
        time.sleep(0.4)   # build done, gates current: one line
        path.write_text(state(stage="gates", done=("grill", "requirements", "design", "build")))
        time.sleep(0.4)   # the run blocks: the watcher ends
        path.write_text(state(stage="gates", status="blocked", done=("grill", "requirements", "design", "build")))

    threading.Thread(target=edits).start()
    out, err = proc.communicate(timeout=10)
    assert proc.returncode == 0 and "Traceback" not in err
    lines = out.splitlines()
    assert len(lines) == 1, lines
    assert "kairyn build" in lines[0] and "kairyn gates" in lines[0]


def test_the_watcher_prints_nothing_when_the_tools_are_off(tmp_path):
    name = "2026-11-29-a"
    repo = kairyn_repo(tmp_path, {name: state(stage="build", done=("grill", "requirements", "design"))})
    env = {k: v for k, v in os.environ.items() if k != VAR}
    result = subprocess.run([sys.executable, str(SCRIPT), "watch", name, "--root", str(repo), "--interval", "0.05"],
                            capture_output=True, text=True, env=env, timeout=5)
    assert result.returncode == 0 and result.stdout == ""


def test_the_build_skill_starts_the_watcher_with_monitor():
    text = (PLUGIN / "skills" / "build" / "SKILL.md").read_text()
    head = text.split("---", 2)[1]
    assert "Monitor" in [t.strip() for t in head.split("allowed-tools:", 1)[1].splitlines()[0].split(",")]
    assert "scripts/tasklist.py watch" in text and "Monitor" in text.split("---", 2)[2]


def test_release_names_the_command_and_runs_the_script_in_ci():
    from helpers import ROOT
    assert "/kairyn:tasks" in (ROOT / "README.md").read_text()
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert "plugin/scripts/tasklist.py hint" in ci
    version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    assert tuple(int(p) for p in version.split(".")) >= (0, 23, 0)


# --- review fixes: a resumed run, and the hook on Python 3.9 -------------------------------------


def test_the_watcher_waits_for_a_resumed_run_to_start(tmp_path):
    """F2: /kairyn:build starts afk.py, then the watcher. A resumed run is still blocked until afk.py's
    resume checks set in-progress, so the watcher must wait for in-progress before an end can count."""
    import threading
    import time
    name = "2026-11-29-a"
    blocked = state(stage="build", status="blocked", done=("grill", "requirements", "design"))
    repo = kairyn_repo(tmp_path, {name: blocked})
    path = repo / "docs" / "tasks" / name / "STATE.md"
    env = {k: v for k, v in os.environ.items() if k != VAR}
    proc = subprocess.Popen([sys.executable, str(SCRIPT), "watch", name, "--root", str(repo), "--interval", "0.05"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**env, VAR: "1"})

    def edits():
        time.sleep(0.4)   # afk.py resumes
        path.write_text(state(stage="build", done=("grill", "requirements", "design")))
        time.sleep(0.4)
        path.write_text(state(stage="gates", done=("grill", "requirements", "design", "build")))
        time.sleep(0.4)
        path.write_text(state(stage="gates", status="blocked", done=("grill", "requirements", "design", "build")))

    threading.Thread(target=edits).start()
    out, err = proc.communicate(timeout=10)
    assert proc.returncode == 0 and "Traceback" not in err
    assert len(out.splitlines()) == 1 and "kairyn gates" in out


def test_the_watcher_ends_when_the_run_never_starts(tmp_path):
    name = "2026-11-29-a"
    repo = kairyn_repo(tmp_path, {name: state(stage="build", status="blocked", done=("grill", "requirements", "design"))})
    env = {k: v for k, v in os.environ.items() if k != VAR}
    result = subprocess.run([sys.executable, str(SCRIPT), "watch", name, "--root", str(repo), "--interval", "0.05",
                             "--start", "0.3"], capture_output=True, text=True, env={**env, VAR: "1"}, timeout=5)
    assert result.returncode == 0 and result.stdout == ""


def test_the_hook_runs_in_under_one_second_on_python_3_9(tmp_path):
    """F3: AC11 on the interpreter consumers use, not only an import."""
    import time
    import pytest
    from test_python39 import PY39
    if PY39 is None:
        pytest.skip("no Python 3.9 interpreter installed")
    tasks = {f"2026-11-{i:02d}-t{i}": state(updated=f"2026-11-{i:02d}T08:00:00Z") for i in range(1, 21)}
    repo = kairyn_repo(tmp_path, tasks)
    for name in tasks:
        write(repo, name, {"DESIGN.md": DESIGN.format(approval="pending"), "BUILD.md": BUILD})
    env = {**{k: v for k, v in os.environ.items() if k != "KAIRYN_MILESTONES"}, VAR: "1"}
    start = time.monotonic()
    result = subprocess.run([PY39, str(SCRIPT), "hook", "--root", str(repo)], input=json.dumps(stop_event()),
                            capture_output=True, text=True, env=env)
    assert time.monotonic() - start < 1.0
    assert result.returncode == 0 and result.stderr == ""
    assert json.loads(result.stdout)["decision"] == "block"
