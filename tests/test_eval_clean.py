"""T1: evals/clean.py builds every eval claude call: clean PATH, no user settings, pinned model and effort."""
import os
from pathlib import Path

SYSTEM_DIRS = ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]
OWNER_TOOLS = ("rtk", "graphify", "agent-reach")
FLAGS = ["--setting-sources", "project,local", "--strict-mcp-config"]

# A stub claude that logs its argv, PATH and CLAUDE_CODE_EFFORT_LEVEL, one block per call, then answers in JSON.
STUB = """#!/bin/sh
{
  echo "---"
  for a in "$@"; do echo "ARG $a"; done
  echo "PATH $PATH"
  echo "EFFORT_ENV ${CLAUDE_CODE_EFFORT_LEVEL-unset}"
} >> "$CLAUDE_STUB_LOG"
echo '{"session_id": "s1", "result": "ok", "total_cost_usd": 0}'
"""


def _owner_path(tmp_path, monkeypatch):
    """A PATH like the owner's: the stub claude and the owner's tools in one folder, and an effort env set."""
    tools = tmp_path / "owner-bin"
    tools.mkdir()
    (tools / "claude").write_text(STUB)
    for name in OWNER_TOOLS:
        (tools / name).write_text("#!/bin/sh\n")
    for p in tools.iterdir():
        p.chmod(0o755)
    log = tmp_path / "claude.log"
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}/usr/bin{os.pathsep}/bin")
    monkeypatch.setenv("CLAUDE_STUB_LOG", str(log))
    monkeypatch.setenv("CLAUDE_CODE_EFFORT_LEVEL", "high")
    monkeypatch.delenv("KAIRYN_MODEL", raising=False)
    monkeypatch.delenv("KAIRYN_EFFORT", raising=False)
    return tools, log


def _calls(log: Path) -> list[dict]:
    calls = []
    for block in log.read_text().split("---\n")[1:]:
        call = {"args": []}
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            if key == "ARG":
                call["args"].append(value)
            else:
                call[key] = value
        calls.append(call)
    return calls


def _flag(args: list, name: str) -> list:
    return [args[i + 1] for i, a in enumerate(args) if a == name]


def _assert_clean(call: dict, extra_bins=()):
    dirs = call["PATH"].split(os.pathsep)
    assert dirs[1:] == [*map(str, extra_bins), *SYSTEM_DIRS]
    assert [p.name for p in Path(dirs[0]).iterdir()] == ["claude"]
    for name in OWNER_TOOLS:
        assert all(not (Path(d) / name).exists() for d in dirs), name
    args = call["args"]
    i = args.index(FLAGS[0])
    assert args[i:i + 3] == FLAGS
    assert call["EFFORT_ENV"] == "unset"


def test_clean_flags():
    import clean
    assert list(clean.CLEAN_FLAGS) == FLAGS
    assert list(clean.SYSTEM_DIRS) == SYSTEM_DIRS


def test_claude_cmd_defaults_and_env(monkeypatch):
    import clean
    monkeypatch.delenv("KAIRYN_MODEL", raising=False)
    monkeypatch.delenv("KAIRYN_EFFORT", raising=False)
    cmd = clean.claude_cmd("-p", "hi")
    assert cmd[0] == "claude"
    assert cmd[1:3] == ["-p", "hi"]
    i = cmd.index(FLAGS[0])
    assert cmd[i:i + 3] == FLAGS
    assert _flag(cmd, "--model") == ["opus"]
    assert _flag(cmd, "--effort") == ["medium"]

    monkeypatch.setenv("KAIRYN_MODEL", "sonnet")
    monkeypatch.setenv("KAIRYN_EFFORT", "high")
    cmd = clean.claude_cmd("-p", "hi")
    assert _flag(cmd, "--model") == ["sonnet"]
    assert _flag(cmd, "--effort") == ["high"]


def test_claude_cmd_keeps_an_explicit_model_once(monkeypatch):
    """A caller's own --model (the judge's) wins and is passed once."""
    import clean
    monkeypatch.setenv("KAIRYN_MODEL", "sonnet")
    cmd = clean.claude_cmd("-p", "hi", "--model", "haiku")
    assert _flag(cmd, "--model") == ["haiku"]


def test_clean_env_drops_effort_env(tmp_path, monkeypatch):
    import clean
    _owner_path(tmp_path, monkeypatch)
    env = clean.clean_env(tmp_path)
    assert "CLAUDE_CODE_EFFORT_LEVEL" not in env
    assert env["HOME"] == os.environ["HOME"]


def test_clean_env_path_has_only_claude_and_extra_bins(tmp_path, monkeypatch):
    import clean
    tools, _ = _owner_path(tmp_path, monkeypatch)
    fake = tmp_path / "fake-tools"
    fake.mkdir()
    env = clean.clean_env(tmp_path / "work", extra_bins=[fake])
    dirs = env["PATH"].split(os.pathsep)
    assert dirs == [dirs[0], str(fake), *SYSTEM_DIRS]
    bin_dir = Path(dirs[0])
    assert [p.name for p in bin_dir.iterdir()] == ["claude"]
    assert (bin_dir / "claude").resolve() == (tools / "claude").resolve()


def test_clean_env_without_work_uses_a_temp_folder(tmp_path, monkeypatch):
    import clean
    _owner_path(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    first, second = clean.clean_env(), clean.clean_env()
    assert first["PATH"] == second["PATH"]
    bin_dir = Path(first["PATH"].split(os.pathsep)[0])
    assert [p.name for p in bin_dir.iterdir()] == ["claude"]
    assert tmp_path not in bin_dir.parents


def test_runner_clean_env_is_the_helper():
    import clean
    import runner
    assert runner.clean_env is clean.clean_env


def test_runner_claude_uses_clean_path(tmp_path, monkeypatch):
    import runner
    _, log = _owner_path(tmp_path, monkeypatch)
    assert runner.claude("hi", tmp_path) == "ok"
    [call] = _calls(log)
    _assert_clean(call)
    assert _flag(call["args"], "--model") == ["opus"]
    assert _flag(call["args"], "--effort") == ["medium"]


def test_runner_claude_session_uses_clean_path(tmp_path, monkeypatch):
    import runner
    _, log = _owner_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_EFFORT", "low")
    assert runner.claude_session(["one", "two"], tmp_path) == ["ok", "ok"]
    calls = _calls(log)
    assert len(calls) == 2
    for call in calls:
        _assert_clean(call)
        assert _flag(call["args"], "--model") == ["opus"]
        assert _flag(call["args"], "--effort") == ["low"]
    assert _flag(calls[1]["args"], "--resume") == ["s1"]
