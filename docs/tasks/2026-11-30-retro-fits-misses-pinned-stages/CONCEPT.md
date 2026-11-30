---
task: 2026-11-30-retro-fits-misses-pinned-stages
stage: grill
summary: "fits prints KAIRYN-OWNED for a file a test pins to its shipped copy. It reads the pinned list from the source the test reads."
---

# Concept: fits knows the pinned stage files

## Concept
`retro.py fits` prints `KAIRYN-OWNED` for a file that a test pins to its shipped copy in `plugin/`. Today it prints `FITS` for this repo's `.kairyn/stages/_slices.md` and `DESIGN.md`, and a move into them fails pytest. fits and `tests/test_dev_harness.py` read the pinned files from one shared list. Thus the two cannot drift.

## Decisions
- D1: fits reads the pinned files from the same shared source that `tests/test_dev_harness.py` uses: one list, so they cannot drift. (user)
- D2: For a pinned file, fits prints `KAIRYN-OWNED`, not `FITS`. The change is at `retro.py:43`. (user)

## Terms
| Term | Meaning |
|---|---|
| pinned file | A repo file that a test requires to match its shipped copy in `plugin/`. |
| fits | The `retro.py fits <home> --add <text>` command. |

## Open branches
- None.

Approval: Jayson De los Reyes, 2026-11-30T13:13:17Z, "grill answers approved by the owner via the coordinator, 2026-11-30"
