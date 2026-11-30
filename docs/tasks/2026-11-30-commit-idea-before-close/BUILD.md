---
task: 2026-11-30-commit-idea-before-close
stage: build
summary: "Red and green evidence for T1-T4, built by hand (no afk.py run) by the dispatched worker."
---

# Build

Built by hand, not by `afk.py`: the owner capped this idea at $5 of evals and agents. Each exit is the done command at that commit.

| Task | Test commit | Red exit | Feat commit | Green exit |
|---|---|---|---|---|
| T1, T2 | d984bde | 1 | 1c7da0b | 0 |
| T3 | f09779f | 1 | 4846eae | 0 |
| T4 | none: version, hashes, docs | - | 75bf931 | 0 (`uv run pytest`, 1013 passed) |
