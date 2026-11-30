---
title: retro.py fits says FITS for a pinned stage file
status: committed
requester: Jayson De los Reyes
date: 2026-11-29
effort: low
impact: medium
review_by:
---

# retro.py fits says FITS for a pinned stage file

**Raw request:** Found in the 2026-11-29 retro: `retro.py fits .kairyn/stages/_slices.md` printed `FITS`, but `tests/test_dev_harness.py` requires this repo's `_slices.md` and `DESIGN.md` to match `plugin/stages/`. The move failed pytest.

**Problem (AI draft):** fits does not report a file that a test pins to the shipped copy. We know it improved when fits prints `KAIRYN-OWNED` for such a file.

# Log

- 2026-11-29T09:25:15Z [capture] From the 2026-11-29 retro, approved by Jayson De los Reyes through the coordinator. Status inbox. Effort low, impact medium proposed by the AI.
2026-11-29T23:41:04Z [triage] Kept: fits knows only plugin-owned homes (retro.py:43), not files a test pins. Status triaged. Effort low, impact medium confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
2026-11-30T13:13:08Z [commit] Committed by Jayson De los Reyes. Task docs/tasks/2026-11-30-retro-fits-misses-pinned-stages/. Status committed.
