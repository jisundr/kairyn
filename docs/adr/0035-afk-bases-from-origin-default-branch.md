# 35. afk.py takes its bases from origin's default branch

Date: 2026-12-01

## Status
Accepted

## Context
Task 2026-11-30-afk-pr-base-from-checkout. afk.py took the pull request base from the branch of the home checkout, and the review diff base from the merge base with the home checkout HEAD. A home checkout on another branch, or behind origin, gave a wrong base.

## Decision
- The pull request base, the review diff base and the start of a new task branch come from origin's default branch, fetched fresh (D1-D3, D7).
- afk.py looks up the name with `git ls-remote --symref origin HEAD`. It does not hardcode `main` (D4). Option A: not `gh repo view`, which needs `gh` for the diff base, and not `git remote set-head`, which writes a ref in the person's repo.
- The branch of the home checkout has no effect. No flag or afk.yml key overrides the base (D5, D6).
- With no origin, the bases come from the home checkout HEAD, as before.

## Consequences
- Each run with an origin runs `git ls-remote` and `git fetch`. A slow or down remote, or a remote with no HEAD, blocks the run with a line that names the repo.
- A test bare remote needs `git symbolic-ref HEAD refs/heads/main`, or the lookup blocks.
