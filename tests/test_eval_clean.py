"""T1: evals/clean.py builds every eval claude call: clean PATH, no user settings, pinned model and effort."""
import os
import re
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
    fakes = {str(b) for b in extra_bins}   # a scenario's own fakes (product: agent-reach) are not owner tools
    for name in OWNER_TOOLS:
        assert all(not (Path(d) / name).exists() for d in dirs if d not in fakes), name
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


# --- T2: the other eval paths, and the guard ---------------------------------------


def _provider(tmp_path, monkeypatch):
    """promptfoo loads provider.py by path; load it the same way, with its results under tmp_path."""
    import importlib.util
    from helpers import ROOT
    spec = importlib.util.spec_from_file_location("kairyn_provider_t2", ROOT / "evals" / "promptfoo" / "provider.py")
    provider = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(provider)
    monkeypatch.setattr(provider, "RESULTS", tmp_path / "results")
    return provider


def test_provider_milestones_catchup_uses_clean_path(tmp_path, monkeypatch):
    _, log = _owner_path(tmp_path, monkeypatch)
    provider = _provider(tmp_path, monkeypatch)
    provider.milestones_catchup(tmp_path / "work", "milestones_catchup", "r1")
    [call] = _calls(log)
    _assert_clean(call)
    assert _flag(call["args"], "--model") == ["opus"]
    assert _flag(call["args"], "--effort") == ["medium"]


def test_provider_tasklist_sync_uses_clean_path(tmp_path, monkeypatch):
    _, log = _owner_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_EFFORT", "high")
    provider = _provider(tmp_path, monkeypatch)
    provider.tasklist_sync(tmp_path / "work", "tasklist_sync", "r1")
    [call] = _calls(log)
    _assert_clean(call)
    assert _flag(call["args"], "--model") == ["opus"]
    assert _flag(call["args"], "--effort") == ["high"]


def test_product_env_keeps_fake_tools_only(tmp_path, monkeypatch):
    """The product evals keep their fake uv and agent-reach, and lose every owner tool."""
    import runner
    _owner_path(tmp_path, monkeypatch)
    setup = runner.make_product_folder(tmp_path / "work", reach=[])
    env = setup["env"]
    assert "CLAUDE_CODE_EFFORT_LEVEL" not in env
    dirs = env["PATH"].split(os.pathsep)
    fake = tmp_path / "work" / "home" / ".local" / "bin"
    assert dirs[1:] == [str(fake), *SYSTEM_DIRS]
    assert [p.name for p in Path(dirs[0]).iterdir()] == ["claude"]
    assert sorted(p.name for p in fake.iterdir()) == ["agent-reach", "uv"]
    for name in ("rtk", "graphify"):
        assert all(not (Path(d) / name).exists() for d in dirs), name
    assert env["KAIRYN_PRODUCTS_DIR"] == str(setup["store"])


def test_product_session_uses_clean_path(tmp_path, monkeypatch):
    """A product session started with make_product_folder's env runs claude with the clean PATH plus the fakes."""
    import runner
    _, log = _owner_path(tmp_path, monkeypatch)
    setup = runner.make_product_folder(tmp_path / "work", reach=[])
    runner.claude_session(["hi"], setup["folder"], env=setup["env"])
    [call] = _calls(log)
    _assert_clean(call, extra_bins=[tmp_path / "work" / "home" / ".local" / "bin"])


class _Stop(Exception):
    pass


def test_run_afk_uses_clean_path(tmp_path, monkeypatch):
    """afk.py, and so the AFK wrapper and its claude, start with the clean environment."""
    import afk_fixtures
    _owner_path(tmp_path, monkeypatch)
    seen = {}

    def fake_run(cmd, **kw):
        seen.update(kw.get("env") or {})
        raise _Stop

    monkeypatch.setattr(afk_fixtures.subprocess, "run", fake_run)
    try:
        afk_fixtures.run_afk(tmp_path / "repo", tmp_path / "run")
    except _Stop:
        pass
    assert seen, "run_afk passed no env"
    assert seen["KAIRYN_CLAUDE"] == str(afk_fixtures.WRAPPER)
    assert seen["AFK_EVAL_DIR"] == str(tmp_path / "run")
    assert "CLAUDE_CODE_EFFORT_LEVEL" not in seen
    dirs = seen["PATH"].split(os.pathsep)
    assert dirs[1:] == SYSTEM_DIRS
    assert [p.name for p in Path(dirs[0]).iterdir()] == ["claude"]


def _wrapper(tmp_path, *args: str):
    """Run evals/afk_claude.py the way afk.py does under run_afk: as an executable, with the clean env."""
    import subprocess
    import clean
    from helpers import ROOT
    env = clean.clean_env(tmp_path / "work")
    env["AFK_EVAL_DIR"] = str(tmp_path / "afk")
    proc = subprocess.run([str(ROOT / "evals" / "afk_claude.py"), *args], capture_output=True, text=True, env=env)
    assert proc.returncode == 0, proc.stderr
    return proc


def test_afk_wrapper_adds_clean_flags_and_pins(tmp_path, monkeypatch):
    _, log = _owner_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_MODEL", "sonnet")
    monkeypatch.setenv("KAIRYN_EFFORT", "low")
    _wrapper(tmp_path, "-p", "hi", "--model", "opus", "--effort", "medium", "--output-format", "json")
    [call] = _calls(log)
    _assert_clean(call)
    assert _flag(call["args"], "--model") == ["sonnet"]
    assert _flag(call["args"], "--effort") == ["low"]


def test_afk_wrapper_keeps_afk_choices(tmp_path, monkeypatch):
    """No KAIRYN_MODEL or KAIRYN_EFFORT: afk.py's model and effort stand, and no --effort is added
    where afk.py passed none (a project's own effortLevel)."""
    _, log = _owner_path(tmp_path, monkeypatch)
    _wrapper(tmp_path, "-p", "hi", "--model", "opus", "--effort", "medium", "--output-format", "json")
    _wrapper(tmp_path, "-p", "hi", "--model", "sonnet", "--output-format", "json")
    first, second = _calls(log)
    for call in (first, second):
        _assert_clean(call)
    assert _flag(first["args"], "--model") == ["opus"]
    assert _flag(first["args"], "--effort") == ["medium"]
    assert _flag(second["args"], "--model") == ["sonnet"]
    assert _flag(second["args"], "--effort") == []


def test_afk_wrapper_adds_no_flag_afk_left_out(tmp_path, monkeypatch):
    """KAIRYN_MODEL and KAIRYN_EFFORT replace a flag afk.py passed; they never add one it left out
    (a project's effortLevel means afk.py passes no --effort)."""
    _, log = _owner_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_MODEL", "sonnet")
    monkeypatch.setenv("KAIRYN_EFFORT", "low")
    _wrapper(tmp_path, "-p", "hi", "--output-format", "json")
    [call] = _calls(log)
    _assert_clean(call)
    assert _flag(call["args"], "--model") == []
    assert _flag(call["args"], "--effort") == []


def test_guard_flags_plain_claude_call(tmp_path):
    import clean
    tree = tmp_path / "evals"
    (tree / "sub").mkdir(parents=True)
    (tree / "sub" / "bad.py").write_text(
        "import subprocess\n"
        "\n"
        "subprocess.run([\"claude\", \"-p\", \"hi\"])\n"
        "cmd = ['claude', *ARGS]\n"
        "ok = [\"git\", \"claude\"]\n"
        "name = \"claude\"\n"
    )
    (tree / "clean.py").write_text("CMD = [\"claude\"]\n")
    found = clean.claude_calls(tree)
    assert len(found) == 2, found
    assert found[0].endswith("bad.py:3"), found
    assert found[1].endswith("bad.py:4"), found


def test_guard_flags_tuple_and_which_calls(tmp_path):
    """Review F1: a tuple that starts with "claude" and a shutil.which("claude") lookup also skip claude_cmd."""
    import clean
    tree = tmp_path / "evals"
    tree.mkdir()
    (tree / "bad.py").write_text(
        "import shutil, subprocess\n"
        "subprocess.run((\"claude\", \"-p\", \"hi\"))\n"
        "subprocess.run([shutil.which(\"claude\") or \"claude\", \"-p\"])\n"
        "where = shutil.which(\"git\")\n"
    )
    found = clean.claude_calls(tree)
    assert found == [f"{tree / 'bad.py'}:2", f"{tree / 'bad.py'}:3"], found


def test_guard_passes_evals_tree():
    import clean
    from helpers import ROOT
    assert clean.claude_calls(ROOT / "evals") == []


# --- T3: each cost.jsonl row names the model IDs that answered and the effort ---------

# The stub answers with a result event that has modelUsage, as claude's JSON and stream-json outputs do.
USAGE_STUB = """#!/bin/sh
{
  echo "---"
  for a in "$@"; do echo "ARG $a"; done
  echo "PATH $PATH"
  echo "EFFORT_ENV ${CLAUDE_CODE_EFFORT_LEVEL-unset}"
} >> "$CLAUDE_STUB_LOG"
echo '{"type": "result", "session_id": "s1", "result": "ok", "total_cost_usd": 0.1, "modelUsage": {"claude-opus-5-5": {"costUSD": 0.09}, "claude-haiku-5-5": {"costUSD": 0.01}}}'
"""
MODELS = ["claude-haiku-5-5", "claude-opus-5-5"]


def _usage_path(tmp_path, monkeypatch):
    tools, log = _owner_path(tmp_path, monkeypatch)
    (tools / "claude").write_text(USAGE_STUB)
    return tools, log


def _rows(cost_file: Path) -> list[dict]:
    import json
    return [json.loads(line) for line in cost_file.read_text().splitlines() if line.strip()]


def _with_cost_dir(path, fn):
    import runner
    runner.set_cost_dir(path)
    try:
        return fn()
    finally:
        runner.set_cost_dir(None)


def test_runner_claude_records_models_and_effort(tmp_path, monkeypatch):
    import runner
    _usage_path(tmp_path, monkeypatch)
    runner.claude("hi", tmp_path, cost_dir=tmp_path / "cost")
    [row] = _rows(tmp_path / "cost" / "cost.jsonl")
    assert row["usd"] == 0.1
    assert row["models"] == MODELS
    assert row["effort"] == "medium"


def test_runner_claude_session_records_models_and_effort(tmp_path, monkeypatch):
    import runner
    _usage_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_EFFORT", "low")
    _with_cost_dir(tmp_path / "cost", lambda: runner.claude_session(["one", "two"], tmp_path))
    [row] = _rows(tmp_path / "cost" / "cost.jsonl")
    assert row["models"] == MODELS
    assert row["effort"] == "low"


def test_provider_calls_record_models_and_effort(tmp_path, monkeypatch):
    _usage_path(tmp_path, monkeypatch)
    monkeypatch.setenv("KAIRYN_EFFORT", "high")
    provider = _provider(tmp_path, monkeypatch)
    _with_cost_dir(tmp_path / "cost", lambda: (
        provider.milestones_catchup(tmp_path / "w1", "milestones_catchup", "r1"),
        provider.tasklist_sync(tmp_path / "w2", "tasklist_sync", "r1")))
    rows = _rows(tmp_path / "cost" / "cost.jsonl")
    assert len(rows) == 2
    for row in rows:
        assert row["models"] == MODELS
        assert row["effort"] == "high"


def test_afk_wrapper_records_models_and_effort(tmp_path, monkeypatch):
    _usage_path(tmp_path, monkeypatch)
    _wrapper(tmp_path, "-p", "hi", "--model", "opus", "--effort", "medium", "--output-format", "json")
    [row] = _rows(tmp_path / "afk" / "cost.jsonl")
    assert row["role"] == "afk"
    assert row["models"] == MODELS
    assert row["effort"] == "medium"


# --- T5: the testing-and-evals doc ------------------------------------------------------------


def _evals_doc():
    return (Path(__file__).resolve().parents[1] / ".harness/workflows/testing-and-evals.md").read_text()


def test_evals_doc_names_clean_sessions():
    """T5, R1-R3: the doc says every eval claude call goes through evals/clean.py, with its flags and PATH,
    and that pytest fails on a call that does not."""
    text = _evals_doc()
    assert "`evals/clean.py`" in text
    assert "`--setting-sources project,local`" in text and "`--strict-mcp-config`" in text
    assert re.search(r"PATH[^\n]*only `claude`", text)
    assert re.search(r"`uv run pytest` fails[^\n]*`claude`", text)


def test_evals_doc_names_effort_and_model_settings():
    """T5, R6, R7, R9: KAIRYN_EFFORT (default medium), KAIRYN_MODEL default opus, no CLAUDE_CODE_EFFORT_LEVEL."""
    text = _evals_doc()
    assert re.search(r"`KAIRYN_EFFORT`[^\n]*default `?medium", text)
    assert re.search(r"`KAIRYN_MODEL`[^\n]*default `?opus", text)
    assert "`CLAUDE_CODE_EFFORT_LEVEL`" in text


def test_evals_doc_names_summary_fields():
    """T5, R8: summary.md cost lines name the model IDs and efforts per scenario, from cost.jsonl models and effort."""
    text = _evals_doc()
    assert re.search(r"`summary\.md`[^\n]*model IDs[^\n]*effort", text)
    assert re.search(r"`models`[^\n]*`effort`", text)


def test_product_setup_session_uses_clean_path(tmp_path, monkeypatch):
    """run_product_setup builds its own env (KAIRYN_PRODUCTS_DIR): it must start from the clean env, not os.environ."""
    import runner
    _, log = _owner_path(tmp_path, monkeypatch)
    repo = tmp_path / "work" / "repo"
    repo.mkdir(parents=True)
    runner.run_product_setup(repo, tmp_path / "work" / "products", "")
    [call] = _calls(log)
    _assert_clean(call)


def test_clean_env_survives_a_parallel_run_making_the_link(tmp_path, monkeypatch):
    """Parallel eval runs share one work folder (run 20261207T061800Z: 3 of 10 afk_build runs died with
    FileExistsError). A link another process makes between the check and the create must not crash clean_env."""
    import clean
    tools, _ = _owner_path(tmp_path, monkeypatch)
    work = tmp_path / "shared"
    real_symlink = Path.symlink_to

    def racing_symlink(self, target, *args, **kwargs):
        if self.name == "claude" and not self.is_symlink():
            real_symlink(self, target)   # the other run wins the race
        return real_symlink(self, target, *args, **kwargs)

    monkeypatch.setattr(Path, "symlink_to", racing_symlink)
    env = clean.clean_env(work)
    link = work / "bin" / "claude"
    assert link.is_symlink() and link.resolve() == (tools / "claude").resolve()
    assert [p.name for p in (work / "bin").iterdir()] == ["claude"]
    assert env["PATH"].split(os.pathsep)[0] == str(work / "bin")
