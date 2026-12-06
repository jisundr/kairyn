---
task: 2026-12-06-decide-checks-status
stage: build
summary: "Red and green evidence for T1-T2, built by hand (no afk.py run) by the dispatched worker."
---

# Build

Built by hand, not by `afk.py`: the owner capped this idea at $5 and ruled out evals. Each exit is the done command at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | be18e47 | 1 (13 failed) | a8b4fef | 0 |
| T2 | none: version, hashes, manifest | - | 30d7998 | 0 (`uv run pytest`, 1072 passed) |

`test_decide_has_no_override_flag` passed at be18e47 too: it guards R5, which the code already met.
