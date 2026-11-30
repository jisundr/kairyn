---
task: 2026-11-30-gate-released-release-hashes
stage: build
summary: "Red and green evidence for T1 and T2, run by hand: uv run pytest tests/test_release_hashes.py tests/test_github_files.py at each commit."
---

# Build

Built by hand on `feat/gate-released-release-hashes`, not by `afk.py`. Each exit is `uv run pytest -q tests/test_release_hashes.py tests/test_github_files.py` in a clean worktree at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | 921481a | 2 (import error: no `base_hashes`) | 1544cd2 | 0 |
| T2 | a34bfc4 | 1 (`fetch-depth: 0` missing) | 3dd7405 | 0 |

Fix round: f72df60 moves the new import into the existing `release_hashes` import line, so the change adds no `# noqa` line of its own.
