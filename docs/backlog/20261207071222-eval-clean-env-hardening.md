---
title: "Eval clean env: no caller env bypass, no leftover temp bins"
status: triaged
requester: "Jayson De los Reyes"
date: 2026-12-07
effort: low
impact: low
review_by:
---

# Eval clean env: no caller env bypass, no leftover temp bins

**Raw request:** Capture review findings F2 and F3 from PR #108: a caller-supplied env skips the clean PATH in runner.claude_session; clean_env leaves one temp bin folder per eval process.

**Problem (AI draft):** PR #108 review (task 2026-12-06-clean-eval-env): F2: runner.claude_session uses env or clean_env(), so a caller that passes its own env skips the clean PATH, and the AST guard does not check envs; no caller does it today. F3: clean_env(work=None) makes a temp bin folder per process and never deletes it. Proposal: claude_session always starts from clean_env and merges only the caller's extra keys (a pytest case shows an owner PATH cannot get through), and clean_env removes its temp folder at exit. Dev repo only; no eval run needed.

# Log

2026-12-07T07:12:22Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort low, impact low proposed by the AI.
2026-12-10T01:24:28Z [triage] Kept: PR #108 review findings; dev repo only, no eval run. Status triaged. Effort low, impact low confirmed by Jayson De los Reyes. Decided by Jayson De los Reyes.
