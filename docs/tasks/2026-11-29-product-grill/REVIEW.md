---
task: 2026-11-29-product-grill
stage: review
summary: "All 7 criteria have a test or eval; 3 findings fixed at review; evals and the AC6 manual run still pending."
---

# Review: A grill for a product idea without a repo

## Criteria
| Criterion | Evidence |
|---|---|
| AC1 Internal-tool grill: kind first, no repo or business question, rounds | Eval `product`: `kind_first`, `no_repo_questions`, `rounds`. Pending: no run yet. |
| AC2 Answers and cited findings in the file, no `docs/tasks/` | `tests/test_product.py` check cases (pass); eval `product`: `records_answers`, `cited_findings`, `no_task_folder` (pending) |
| AC3 Weak idea: case against, evidence, verdict not build | Eval `product_weak`: `case_against`, `evidence`, `verdict_not_build` (pending) |
| AC4 Approval pending, then the user's words | `tests/test_product.py` approve cases (pass); eval `product`: `approval_gate` (pending) |
| AC5 No research tool: no verdict, enable steps, no install without a yes | Eval `product_no_research` (pending). A fake `uv` logs any install. |
| AC6 File unchanged, Artifact link, template sections | `tests/test_product.py` no-overwrite and section cases (pass); eval `product`: `template` (pending). Artifact link: Manual, not run: finding F4. |
| AC7 Setup: one idea per In line, approval gate, list, init message | `tests/test_product.py` ideas and list cases (pass); eval `product_setup` (pending) |

## Gates
- evals: pending. `product`, `check`, `init` and `upgrade` have no pass at the current hash.
- sessions: AC6 has no `Run AC6:` line.
- accessibility, performance, observability, security: not set.

## Risky files
- `plugin/stages/PRODUCT.md`: at 496 of 500 tokens; each rule of the grill is here. A lost rule breaks research or the approval gate.
- `plugin/scripts/product.py`: the research check and the approval line. A bug lets a Verdict through with no research.
- `plugin/agents/product-research.md`: it runs Bash. It must run only `agent-reach` search and read.
- `evals/promptfoo/asserts.py`: a weak check passes a broken grill.

## Findings
- F1: The `product` skill pre-approved `Bash(agent-reach:*)`. That covers `agent-reach login`, `update` and `uninstall` with no prompt. Fixed: removed; `agent-reach setup` after a yes now gets a permission prompt too.
- F2: `product_records_answers` counted the template's placeholder `D1` as a decision, so round 1 showed one decision too few. Fixed, with a test.
- F3: The `product` eval allowed 45 minutes for 7 turns of up to 15 minutes each. Fixed: 120 minutes.
- F4: AC6's Artifact link has no evidence. The owner runs `/kairyn:product` signed in to claude.ai, opens the link, and adds a `Run AC6:` line.
- F5: `DESIGN.md` did not name `evals/checks.py`, `tests/test_product_checks.py`, the idea file and this repo's `.kairyn/` upgrade files. Fixed: named, marked "Added at review".
- F6: Two commits went in with one failing test each (`053884c`, `22b82d6`); see `BUILD.md`. The next commit fixed each.
- F7: Smoke 2 (`20261129T073023Z-smoke2`): on "Stop the interview now." the grill did not restate or write a Verdict, so it could not record the approval. Fixed: step 7 of `PRODUCT.md` now restates when no topic is open or the user says stop, as the code grill does.
- F8: The evidence check knew only `(guess)`, links and a few words. Fixed, with tests: it takes a guess mark, a link, the research, a named source ("the Deskflow article"), a D or Q number, or a real reference to the user's answer ("you said", a quote). A plain "you" or "data" fails. Step 2 of `PRODUCT.md` now names what evidence to give.
- F9: `.harness/workflows/running-stages.md` is plugin-owned (`plugin/harness/`); the T5 edit to it was reverted by `/kairyn:upgrade`. Dropped: the README names the new commands.
- F10: The keyword evidence check kept missing new phrasings. Replaced by an LLM judge (owner's run). Calibrated: it failed all 5 bad lines and passed all 4 good ones. On the saved 10-run transcripts it passed 5/10 and 5/10. Most misses were a First version list with no evidence; some cited research that no finding holds. Fixed: step 2 of `PRODUCT.md` (lists too, claim only what a finding says).
- F11: The setup skill's `.kairyn/` check was instructions only: with `ls` denied it captured ideas into a bare repo (run 20261129T112659Z, 2/10). Fixed: `product.py ideas` refuses a folder with no `.kairyn/`.
- F12: Known failing evals, kept: evidence 3/10 (product) and 2/10 (product_weak), kind_first 7/10, product_no_research no_verdict 0/10 (the eval found the user's real `agent-reach`). Follow-up: [product grill hardening](../../backlog/20261129120217-product-grill-hardening.md).

Owner's decision on the gate, 2026-11-29T12:02:27Z: merge with the evals gate red. Why: the grill works end to end, and setup, approval, research gating, the case against, verdicts, the no-install rule and the template pass at 10. The strict evidence rule is not reliable within the stage's 500-token budget. Eval spend reached $94.53 of the $100 cap. The remaining fixes are a scripted label check and eval isolation, tracked as a backlog idea.

Decision: pending
