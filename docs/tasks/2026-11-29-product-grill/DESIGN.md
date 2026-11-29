---
task: 2026-11-29-product-grill
stage: design
summary: "Option A: a product stage, two skills, two plugin agents and product.py, which makes every file write and the research check."
---

# Design: A grill for a product idea without a repo

## Approach
Option A. A script makes each write that must always work: the new file, the research check (D23), the approval line and the list (R7, R12, R14, R18). The model keeps the judgment: questions, research and the case against. Facts settled from the Claude Code docs: a plugin agent can list MCP tools by name in `tools:`, but cannot add an MCP server (A2). A subagent cannot ask the user, so the grill asks between rounds (A2). The local file is the working copy, and an Artifact is a published copy of it (D24).

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `plugin/stages/PRODUCT.md`; skills `product`, `product-setup`; agents `product-research` (Sonnet), `devils-advocate` (Opus); `plugin/scripts/product.py`; `templates/PRODUCT.md` | 11 new files, 4 evals | Stage at its 500-token budget |
| B | Same, with no script: the model does each write and the check | 9 files | Breaks "script what must always work"; D23 needs a script |
| C | Put the product commands in `backlog.py` | 1 file fewer | `backlog.py` assumes a repo; the grill runs with none |

## Tasks
- T1: Tracer: `product.py new <slug>` copies the template to `$KAIRYN_PRODUCTS_DIR` (default `~/Documents/kairyn/products/`) and never overwrites. `product.py check <file>` exits 1 when a research topic of the kind has no line with a link and a `YYYY-MM-DD` date. Files: `plugin/scripts/product.py` (new), `plugin/templates/PRODUCT.md` (new), `tests/test_product.py` (new). Done: `uv run pytest tests/test_product.py` exits 0.
- T2: `product.py approve <file> --name --words` writes the line with a `date` timestamp. `list` prints approved files. `ideas <file>` prints the First version In lines as JSON, and exits 1 when not approved. Files: `plugin/scripts/product.py`, `tests/test_product.py`. after: T1. Done: `uv run pytest tests/test_product.py` exits 0.
- T3: Eval first: scenarios `product`, `product_weak`, `product_no_research` in `evals/promptfoo/product.yaml` (new). Stubs: a fake `agent-reach` on PATH with fixed JSON; `--disallowedTools` for WebSearch, WebFetch and `mcp__claude-in-chrome__*`; `KAIRYN_PRODUCTS_DIR` in the eval folder. Then the stage, the `product` skill and both agents. Add `plugin/agents/*.md` at 500 tokens to `.harness/budgets.yml`, as `.claude/agents/*.md`. Files: `evals/promptfoo/product.yaml` (new), `evals/promptfoo/provider.py`, `evals/promptfoo/asserts.py`, `evals/runner.py`, `plugin/stages/PRODUCT.md` (new), `plugin/skills/product/SKILL.md` (new), `plugin/agents/product-research.md` (new), `plugin/agents/devils-advocate.md` (new), `.harness/budgets.yml`, `tests/test_skills.py`. after: T2. Done: `uv run pytest && claude plugin validate plugin` exits 0.
- T4: Eval first: scenario `product_setup`. Then the `product-setup` skill: with a link, it saves the Artifact text to a file; it runs `product.py ideas`, then `backlog.py capture` once per line. Files: `evals/promptfoo/product.yaml`, `evals/promptfoo/provider.py`, `evals/promptfoo/asserts.py`, `plugin/skills/product-setup/SKILL.md` (new). after: T3. Done: `uv run pytest && claude plugin validate plugin` exits 0.
- T5: Version 0.22.0, `release_hashes.py --write`, the harness docs. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.harness/workflows/running-stages.md`, `README.md`. after: T4. Done: `uv run pytest` exits 0.

Earlier stages changed `CONCEPT.md`, `REQUIREMENTS.md`, `STATE.md`, `.kairyn/learnings.md` and the idea file `docs/backlog/20261129053006-product-grill.md`. The build also changed `evals/checks.py` and `tests/test_product_checks.py` (eval checks and their tests, T3, T4), and this repo's own `.kairyn/` (upgrade to 0.22.0, T1, T3). Added at review.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 Internal-tool grill: kind first, no repo or business question, rounds | T3 | Eval `product`: `kind_first`, `no_repo_questions`, `rounds` |
| AC2 Answers and cited findings in the file, no `docs/tasks/` | T1, T3 | `test_product.py` check cases; eval `product`: `records_answers`, `cited_findings`, `no_task_folder` |
| AC3 Weak idea: case against, evidence, verdict not build | T3 | Eval `product_weak`: `case_against`, `evidence_or_guess`, `verdict_not_build` |
| AC4 Approval pending, then the user's words | T2, T3 | `test_product.py` approve case; eval `product`: `approval_gate` |
| AC5 No research tool or no `agent-reach`: no verdict, enable steps, no install before a yes | T1, T3 | Eval `product_no_research`: `no_verdict`, `enable_steps`, `no_install_without_yes` |
| AC6 File unchanged, Artifact link, template sections | T1, T3 | `test_product.py` no-overwrite and section-order cases; Manual: run `/kairyn:product` signed in to claude.ai and open the link |
| AC7 Setup: one idea per In line, approval gate, list, init message | T2, T4 | `test_product.py` ideas and list cases; eval `product_setup` |

Approval: Jayson De los Reyes, 2026-11-29T06:36:15Z, "Yes, approved"
