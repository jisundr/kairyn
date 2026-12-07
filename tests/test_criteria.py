"""criteria.py: an acceptance criterion with a vague word and no number, limit or unit fails
(task 2026-12-06-vague-criteria-check)."""
import ast
import importlib
import json
import subprocess
import sys

import pytest

from helpers import PLUGIN

SCRIPT = PLUGIN / "scripts" / "criteria.py"
HOOKS = PLUGIN / "hooks" / "hooks.json"
sys.path.insert(0, str(PLUGIN / "scripts"))

WORDS = ["fast", "quick", "easy", "simple", "intuitive", "user-friendly", "seamless", "robust", "efficient",
         "flexible"]
FORMS = ["faster", "fastest", "quickly", "quicker", "easily", "easier", "simpler", "simply", "efficiently",
         "robustly", "seamlessly", "flexibly"]


def criteria_module():
    return importlib.import_module("criteria")


def requirements(*criteria, approval="Approval: pending", before=""):
    items = "".join(f"- [ ] {c}\n" for c in criteria)
    return (f"---\ntask: t\nstage: requirements\n---\n\n# Requirements: X\n\n## Requirements\n- R1: x.\n{before}\n"
            f"## Acceptance criteria\n{items}\n## Open questions and answers\n- None\n\n{approval}\n")


def check(tmp_path, text):
    path = tmp_path / "REQUIREMENTS.md"
    path.write_text(text)
    return subprocess.run([sys.executable, str(SCRIPT), "check", str(path)], capture_output=True, text=True), path


def fails(out):
    return [line for line in out.splitlines() if line.startswith("FAIL:")]


# --- T1: the check ------------------------------------------------------------------------------

@pytest.mark.parametrize("word", WORDS)
def test_each_listed_word_fails_once(tmp_path, word):
    result, _ = check(tmp_path, requirements(f"The setup is {word} for the user (R1)"))
    assert result.returncode == 1, result
    lines = fails(result.stdout)
    assert len(lines) == 1, lines
    assert f'"{word}"' in lines[0]


@pytest.mark.parametrize("form", FORMS)
def test_each_form_fails_once(tmp_path, form):
    result, _ = check(tmp_path, requirements(f"The tool runs {form} on the repo (R1)"))
    assert result.returncode == 1, result
    lines = fails(result.stdout)
    assert len(lines) == 1, lines
    assert f'"{form}"' in lines[0]


def test_more_efficient_fails_on_its_listed_word(tmp_path):
    result, _ = check(tmp_path, requirements("The new path is more efficient (R1)"))
    assert result.returncode == 1 and '"efficient"' in result.stdout


@pytest.mark.parametrize("criterion", [
    "The page loads fast, under 2 s (R1)",
    "Setup is easy: at most 3 steps (R1)",
    "The check is quick: it takes less than one second (R1)",
    "The report is simple, with no more than five lines (R1)",
    "The cache is efficient: 90% hits (R1)",
])
def test_number_limit_or_unit_passes(tmp_path, criterion):
    result, _ = check(tmp_path, requirements(criterion))
    assert (result.returncode, result.stdout) == (0, ""), result


def test_fail_line_names_file_criterion_text_and_word(tmp_path):
    result, path = check(tmp_path, requirements("The CLI prints a table (R1)", "The CLI is intuitive (R3)"))
    line = fails(result.stdout)[0]
    assert str(path) in line
    assert "criterion 2" in line
    assert "The CLI is intuitive (R3)" in line
    assert '"intuitive"' in line


def test_code_span_and_reference_are_not_read(tmp_path):
    result, _ = check(tmp_path, requirements("`--fast` flag sets the mode (R1)"))
    assert (result.returncode, result.stdout) == (0, ""), result
    result, _ = check(tmp_path, requirements("The UI is simple (R12)"))
    assert len(fails(result.stdout)) == 1, result.stdout
    result, _ = check(tmp_path, requirements("The UI is simple (R1, A2, D3)"))
    assert len(fails(result.stdout)) == 1, result.stdout


def test_only_acceptance_criteria_are_read(tmp_path):
    result, _ = check(tmp_path, requirements("The CLI prints a table (R1)", before="- R2: The CLI shall be fast.\n"))
    assert (result.returncode, result.stdout) == (0, ""), result


def test_whole_words_only(tmp_path):
    result, _ = check(tmp_path, requirements("The breakfast menu shows an easygoing robustness note (R1)"))
    assert (result.returncode, result.stdout) == (0, ""), result


def test_one_line_per_distinct_word(tmp_path):
    result, _ = check(tmp_path, requirements("Fast, fast and easy (R1)"))
    assert len(fails(result.stdout)) == 2, result.stdout


def test_problems_api():
    problems = criteria_module().problems(requirements("The UI is simple (R1)"), "X.md")
    assert problems == ['FAIL: X.md: criterion 1: "The UI is simple (R1)": vague word "simple" with no number, '
                        'limit or unit']


def test_criteria_imports_standard_library_only():
    tree = ast.parse(SCRIPT.read_text())
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert names <= set(sys.stdlib_module_names), names - set(sys.stdlib_module_names)


# --- T3: the Stop hook --------------------------------------------------------------------------

def task(root, text, name="2026-01-05-x"):
    folder = root / "docs" / "tasks" / name
    folder.mkdir(parents=True)
    (folder / "REQUIREMENTS.md").write_text(text)
    return folder


def hook(root, active=False):
    event = json.dumps({"hook_event_name": "Stop", "stop_hook_active": active})
    return subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(root)], input=event,
                          capture_output=True, text=True)


def test_hook_blocks_a_pending_vague_criterion(tmp_path):
    task(tmp_path, requirements("The UI is simple (R1)"))
    result = hook(tmp_path)
    assert result.returncode == 0, result.stderr
    out = json.loads(result.stdout)
    assert out["decision"] == "block"
    assert 'criterion 1: "The UI is simple (R1)": vague word "simple"' in out["reason"]


def test_hook_is_silent_when_clean_or_approved(tmp_path):
    task(tmp_path, requirements("The CLI prints a table (R1)"), "2026-01-05-clean")
    task(tmp_path, requirements("The UI is simple (R1)", approval='Approval: A, 2026-01-05T09:00:00Z, "ok"'),
         "2026-01-05-approved")
    result = hook(tmp_path)
    assert (result.returncode, result.stdout) == (0, ""), result


def test_hook_does_not_block_twice(tmp_path):
    task(tmp_path, requirements("The UI is simple (R1)"))
    result = hook(tmp_path, active=True)
    assert (result.returncode, result.stdout) == (0, ""), result


def test_hook_never_fails_the_turn(tmp_path):
    result = subprocess.run([sys.executable, str(SCRIPT), "hook", "--root", str(tmp_path)], input="not json",
                            capture_output=True, text=True)
    assert (result.returncode, result.stdout) == (0, ""), result


def test_hooks_json_runs_criteria_hook_at_stop():
    stop = json.loads(HOOKS.read_text())["hooks"]["Stop"]
    commands = [h["command"] for group in stop for h in group["hooks"]]
    assert any("scripts/criteria.py\" hook" in c and "$CLAUDE_PROJECT_DIR" in c for c in commands), commands
