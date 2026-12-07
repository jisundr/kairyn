---
task: 2026-12-06-clean-eval-env
stage: build
summary: "Red and green evidence for each T<n>, written by afk.py."
---

# Build

`afk.py` writes one row per `T<n>`: the test commit and its exit (not 0), the feat commit and its exit (0).

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 903d922 | 1 | 3ce207c | 0 |
| T2 | cb9865f | 1 | 12c8560 | 0 |
| T3 | c741be0 | 1 | 03d622a | 0 |
| T4 | 1b39b6a | 1 | a013188 | 0 |
| T5 | 75bd550 | 1 | f11f290 | 0 |
| T6 | e9c5369 | 1 | 50986d7 | 0 |

## Flags
- escape hatch: `.harness/workflows/afk-run.md:17` `# noqa` in feat(T5)

## Review
- Review 1: In `evals/afk_claude.py`, the loop adds `--effort` when it is missing (`elif value: args += [flag, value]`, shown by `Grep "elif value" evals/afk_claude.py`, lines 28-29). DESIGN.md T2 says `KAIRYN_EFFORT` replaces `--effort` "as `KAIRYN_MODEL` does", which means only replacing a flag that is already there. Reading `plugin/scripts/afk.py` lines 488-494 shows afk.py adds `--effort` only under `if level is None`, where `level = project_effort(self.code)`. So from the code, an eval AFK session for a project that sets `effortLevel` (R10) still gets `--effort` whenever `KAIRYN_EFFORT` is set. The same goes for `--model`. I found this by reading the code. I could not run the wrapper to confirm it, because that Bash command needed approval. Reading `tests/test_eval_clean.py` shows no test covers this path: `test_afk_wrapper_keeps_afk_choices` (line 279) runs only with no `KAIRYN_EFFORT` set.; The diff you supplied shows that T5 cuts facts from `.harness/workflows/afk-run.md` and `.harness/workflows/testing-and-evals.md` that have nothing to do with clean sessions, efforts or model IDs, which is outside T5's scope in DESIGN.md. The cut facts are: "else `BLOCKED:`" for a main checkout left on the branch, "the home stays unmerged" when a child merge fails, "A renamed eval needs a fresh pass", "with names, only those" for `--all-evals`, the `evals/bg.py` detach note, and "it imports `tests/helpers.py`". The diff also removes "(planned)" from the merge-decision stop. No requirement or task asks for these changes, and no test guards them.
