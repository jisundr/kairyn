---
task: 2026-11-30-ban-git-diff-main-in-test-plans
stage: build
summary: "Red and green evidence for T1 and T2, built by hand on feat/ban-git-diff-main."
---

# Build

Built by hand, not by afk.py. Exit codes of each slice's done command.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1 | e3775d0 | 1 | cb86964 | 0 |
| T2 | 41bb3d3 | 1 | 427cea1 | 0 |

## Fix round
- Review: `git diff HEAD main` was not found. Test commit 3463460 is red; fix commit 3cd877c is green.
- Version 0.25.0 (`plugin/.claude-plugin/plugin.json`, `plugin/release-hashes.json`, `.kairyn/manifest.json`): CI `version-bump` needs it for a `plugin/` change. DESIGN.md does not name these files.
