---
task: 2026-11-30-ban-git-diff-main-in-test-plans
stage: design
summary: "A regex lint in afk.py reads the DESIGN.md Test plan; readiness and the design gate fail a bare main diff."
---

# Design: Ban git diff main in Test plan commands

## Approach
Option A. One function `bare_main_problems(design)` in `plugin/scripts/afk.py` reads only the `## Test plan` section. `readiness()` calls it before the first build session, and `gate_design()` adds its problems. It is the smallest change that meets R1-R7, and it is scripted, not a model instruction. No stage file changes, so no model-judged eval has a changed input from the stages.

The function reads the lines from `## Test plan` to the next `## ` heading or `Approval:` line. A line matches if it has either:
- `git diff`, then options, then the argument `main` with no `/` or word character next to it;
- a range `main..` or `main...` with no `/`, `.`, `-` or word character before `main`.

It returns one problem per matching line: ``DESIGN.md Test plan: `<match>` diffs against the local main, which can be stale: use `origin/main` or the merge base, `git merge-base HEAD origin/main` ``.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | Regex lint in `plugin/scripts/afk.py`, run by `readiness()` and `gate_design()`. | Small: one function, two calls, one test file. | The rule is found only at `/kairyn:build`, not while the model writes the design. |
| B | A and a rule in `plugin/stages/_slices.md` and `evals/checks.py`, so the design stage avoids a bare main. | Medium: a stage change needs the design eval first (repo rule) and costs tokens. | More files; the eval cost for a rule the script already enforces. |
| C | A new `design_lint.py` that the design stage runs before it asks for approval. | Large: new script, stage edit, eval. | The model can skip a step; the script in A runs every time. |

A3 named `_slices.md`. Option A does not edit it: the readiness message tells the author the fix, and a stage edit needs a model-judged eval first. The harness doc `afk-run.md` names the rule.

## Tasks
- T1: `bare_main_problems()` in `plugin/scripts/afk.py`, with pure tests. Files: `plugin/scripts/afk.py`, `tests/test_afk_bare_main.py` (new). after: none. Done: `uv run pytest tests/test_afk_bare_main.py -k problems` exits 0.
- T2: call it from `readiness()` and `gate_design()`; document it in `.harness/workflows/afk-run.md`. Files: `plugin/scripts/afk.py`, `tests/test_afk_bare_main.py`, `.harness/workflows/afk-run.md`. after: T1. Done: `uv run pytest` exits 0.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 `git diff main -- x.py` gives one problem naming `origin/main` and the merge base | T1 | `tests/test_afk_bare_main.py::test_problems_git_diff_main` |
| AC2 `main...HEAD` and `main..HEAD` each give one problem | T1 | `tests/test_afk_bare_main.py::test_problems_bare_main_ranges` |
| AC3 `origin/main...HEAD`, the merge base and "the main checkout" give none | T1 | `tests/test_afk_bare_main.py::test_problems_allow_remote_merge_base_and_prose` |
| AC4 a bare main in a `Done:` command under `## Tasks` gives none | T1 | `tests/test_afk_bare_main.py::test_problems_read_only_the_test_plan` |
| AC5 afk.py at `stage: build` blocks at readiness, runs no session, logs the problem | T2 | `tests/test_afk_bare_main.py::test_readiness_blocks_a_bare_main_test_plan` |
| AC6 the design gate fails when a bare main row is added after build | T2 | `tests/test_afk_bare_main.py::test_design_gate_fails_a_bare_main_test_plan` |
| AC7 `uv run pytest` passes | T2 | `uv run pytest` |

Approval: Jayson De los Reyes (via the coordinator), 2026-11-30T13:19:58Z, "Approve"
