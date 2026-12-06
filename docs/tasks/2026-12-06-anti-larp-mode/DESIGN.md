---
task: 2026-12-06-anti-larp-mode
stage: design
summary: "Option A: plugin/scripts/evidence.py, a Stop hook that reads the final message and the session log and blocks an unbacked claim."
---

# Design: Anti-larp mode, slice 1: the evidence check

## Approach
Option A. `plugin/hooks/hooks.json` runs `plugin/scripts/evidence.py hook` first under `Stop`. It is off only when `--root` has no `.kairyn/` (R1, R10).

The hook reads `last_assistant_message`, else the last assistant text in `transcript_path`. It removes fenced blocks, quote lines (`>`) and quoted text, and puts code spans aside. It splits the rest into sentences at line ends and at `.`, `!` or `?`. A sentence is a claim if it has a claim word (R2). A question, or a negation (`not`, `no`, `n't`, `never`) up to 3 words before the claim word, makes it no claim (R3).

It reads the log once, and parses only lines with `"tool_use"` or `"tool_result"`. Each `Bash` `tool_use` gives a run: its command, and its result from the `tool_result` with the same id. The run fails if the result has `is_error`; the exit code comes from its `Exit code N` text. A run with `run_in_background` has no exit code in its result, so it backs no claim.

Each code span in a claim is a named command. A span matches a run when both are equal after normalization. Normalization collapses whitespace and removes leading `cd <dir> &&` and `rtk proxy ` or `rtk ` (A4, R12). A claim passes when at least one span ran and each span that ran is backed. Backed means its last run passed and is not masked; for "fixed", a failed run also came before that last run (R6, R7, R8). Masked means a `|` outside quotes, or a `; true` or `; :` at the end (R7).

When a claim fails, the hook prints `{"decision": "block", "reason": ...}`. The reason has one line per claim: the sentence, its commands, what is missing (R9). It also blocks when `stop_hook_active` is true. Any error: no output, exit 0 (R11).

Block cap (owner, at design approval): `.session/evidence/<session id>.json` counts blocks in a row. A stop that passes resets it. At the 4th failing stop in a row, the hook does not block. It prints `{"systemMessage": ...}`, a warning that names each claim it could not back, and resets the count. `.session/` is git-ignored (`milestones.session_dir`).

Design change (owner, 2026-12-06, option A): the block reason tells the worker to repeat its whole final message, with the command added to each claim. Else a one-line reply to the block replaced the report, and the `check` eval failed 3/10.

The script docstring is the documentation: `CLAUDE.md` is at its budget. Close adds the `CHANGELOG.md` line.

## Options
| Option | What | Cost | Risk |
|---|---|---|---|
| A (smallest thing) | `evidence.py` Stop hook, docs in its docstring. | 1 script, 1 test file, version bump. | Claim words can be dodged (K1). |
| B | A, plus a CLAUDE.md block rule: "name the command". | A, plus the `init` eval. | A wording rule: D2 says not enough alone. |
| C | afk.py checks each session's result. | afk.py only. | Misses interactive sessions: fails A1. |

## Tasks
- T1: Tracer bullet: claim parsing, "names no command", "did not run", a backed claim, the `Stop` entry. Files: `plugin/scripts/evidence.py` (new), `plugin/hooks/hooks.json`, `tests/test_evidence.py` (new), `tests/fixtures/evidence/` (new). Done: `uv run pytest tests/test_evidence.py` exits 0.
- T2: Run outcomes: failed exit, masked exit, background run, "fixed" fail then pass, `cd` and `rtk` normalization. Files: `plugin/scripts/evidence.py`, `tests/test_evidence.py`. after: T1. Done: `uv run pytest tests/test_evidence.py` exits 0.
- T3: Edges: the block cap, no `.kairyn/`, `KAIRYN_MILESTONES=off`, a missing or broken log, a 20 MB log in under 1 s. Files: `plugin/scripts/evidence.py`, `tests/test_evidence.py`. after: T2. Done: `uv run pytest tests/test_evidence.py tests/test_python39.py` exits 0.
- T4: Version 0.26.0, release hashes, this repo's manifest. Files: `plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`, `.kairyn/.base/`. after: T3. Done: `uv run pytest` exits 0.

Evals: no eval tests the new hook. The `check`, `init`, `milestones` and `tasks` evals depend on `plugin/scripts/*` or `hooks.json`, so the evals gate lists them. Before any paid run, ask the owner with its cost.

## Test plan
| Criterion | Task | Test |
|---|---|---|
| AC1 hook runs on fixture log and message | T1 | `test_evidence.py`: run `evidence.py hook` with `stop.json` and a written JSONL log |
| AC2 claim words, negation, question, code, quote | T1 | table test of sentences: claim or not |
| AC3 no command named | T1 | block reason has "names no command" |
| AC4 command never ran | T1 | block reason names the command |
| AC5 last run failed | T2 | block reason has the exit code |
| AC6 piped or masked | T2 | `pytest | tail` and `pytest; true` block |
| AC7 fixed fail then pass | T2 | fail then pass: no block; pass only: block |
| AC8 backed claim, no claims | T1 | no output |
| AC9 milestones off, no `.kairyn/` | T3 | env `KAIRYN_MILESTONES=off` blocks; no `.kairyn/`: no output |
| AC10 missing or broken log | T3 | exit 0, no output |
| AC11 rtk both directions | T2 | `git status` vs logged `rtk git status`; `rtk proxy pytest` vs logged `pytest` |
| AC12 20 MB under 1 s | T3 | timed test on a generated log |
| AC13 hooks.json `Stop` entry, validate | T1 | test reads `hooks.json`; `claude plugin validate plugin` |
| Block cap (design) | T3 | 3 blocks, then a warning that names the claims; a pass resets the count |
| Repeat the whole message (design change) | fix | the reason asks for the whole final message again; `check` eval |

Approval: Jayson De los Reyes, 2026-12-06T08:33:32Z, "Design option A approved, with one change: cap repeated blocks. After 3 blocks in a row in the same session, the hook lets the stop through and prints a warning naming the claims it could not back (owner, via the coordinator, 2026-12-06)"
