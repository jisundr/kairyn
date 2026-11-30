"""This repo's own dev harness in .claude/: evals run in a forked agent that can run and read, never edit."""
import re

import yaml

from helpers import ROOT, split_front_matter

SKILL = ROOT / ".claude" / "skills" / "run-evals" / "SKILL.md"
AGENT = ROOT / ".claude" / "agents" / "eval-runner.md"


def front(path):
    return yaml.safe_load(split_front_matter(path.read_text())[0])


def tool_names(value):
    items = value if isinstance(value, list) else str(value).split(",")
    return {re.sub(r"\(.*\)", "", t).strip() for t in items if t.strip()}


def test_run_evals_skill_forks_into_the_eval_runner():
    fm = front(SKILL)
    assert fm["name"] == "run-evals"
    assert fm["context"] == "fork"
    assert fm["agent"] == "eval-runner"
    assert fm.get("background", True) is True, "a foreground fork blocks the main session"


def test_eval_runner_can_run_and_read_but_not_edit():
    fm = front(AGENT)
    assert fm["name"] == "eval-runner"
    tools = tool_names(fm["tools"])
    assert {"Bash", "Read"} <= tools
    assert not tools & {"Edit", "Write", "NotebookEdit"}, tools


def test_skill_passes_arguments_to_the_fork():
    assert "$ARGUMENTS" in SKILL.read_text()


def test_eval_runner_starts_detached_and_waits_in_the_foreground():
    """A background Bash job dies with the fork when it ends early; evals/bg.py runs the evals in their own session."""
    text = AGENT.read_text()
    assert "evals/bg.py start" in text and "evals/bg.py wait" in text
    assert "run_in_background" not in text and "Monitor" not in text
    assert "Monitor" not in tool_names(front(AGENT)["tools"])


# --- this repo dogfoods its own plugin (A5) -------------------------------------

def test_this_repo_kairyn_is_upgraded_to_the_plugin_version():
    """/kairyn:upgrade ran on this repo: the manifest has the plugin version and the close stage."""
    import json

    from helpers import PLUGIN
    from kairyn_files import plugin_version

    manifest = json.loads((ROOT / ".kairyn" / "manifest.json").read_text())
    assert manifest["version"] == plugin_version(PLUGIN)
    assert (ROOT / ".kairyn" / "stages" / "CLOSE.md").is_file()
    assert not (ROOT / ".kairyn" / "stages" / "EXIT.md").exists()  # old-name
    assert ".kairyn/stages/CLOSE.md" in manifest["files"]
    assert ".kairyn/stages/EXIT.md" not in manifest["files"]  # old-name



def test_this_repo_takes_the_design_split_at_0_21_4_or_later():
    """T2: the _slices.md move ships in a new version, and this repo's .kairyn/stages has it."""
    import json

    from helpers import PLUGIN
    from kairyn_files import plugin_version
    from retro import pinned_files

    assert tuple(int(p) for p in plugin_version(PLUGIN).split(".")) >= (0, 21, 4)
    manifest = json.loads((ROOT / ".kairyn" / "manifest.json").read_text())
    pinned = pinned_files(ROOT)
    assert pinned, ".harness/pinned.txt lists no file"
    for path in pinned:
        local = ROOT / path
        assert local.is_file(), path
        assert local.read_text() == (PLUGIN / "stages" / local.name).read_text(), path
        assert path in manifest["files"], path


def test_fits_says_kairyn_owned_for_each_pinned_file():
    """A retro must not move a learning into a file a test pins to its shipped copy."""
    from retro import fits, pinned_files

    assert pinned_files(ROOT), ".harness/pinned.txt lists no file"
    for path in pinned_files(ROOT):
        assert fits(ROOT, path, "a learning") == "KAIRYN-OWNED", path
