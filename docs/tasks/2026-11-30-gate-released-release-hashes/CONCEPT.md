---
task: 2026-11-30-gate-released-release-hashes
stage: grill
summary: "A pytest fails when a released version's entry in plugin/release-hashes.json differs from that file at the release."
---

# Concept: Gate changes to a released entry of release-hashes.json

## Concept
A pytest compares each released version's entry in `plugin/release-hashes.json` with the same entry in that file at the merge base with `origin/main` (D1, D4). It fails on any difference: an added, removed or changed path or hash (D1). Released means merged to main: each version in the file at that merge base is released, and only versions new on the branch can change (D2, D4). The check is a plain pytest, not a model instruction (D3).

## Decisions
- D1: A pytest compares every released version's entry in `plugin/release-hashes.json` with that file at the version's release tag, and fails on any difference. (user)
- D2: Unreleased (new) versions can change freely. (user)
- D3: The gate is a test in `tests/`, so `uv run pytest` and CI run it. (user accepted)
- D4: Changed by the owner on 2026-11-30, "Merged to main (recommended)": no release tags exist, so released means merged to main. The reference is `plugin/release-hashes.json` at the merge base with `origin/main`. The CI `tests` job gets `fetch-depth: 0`. In a shallow clone the test skips with a reason. This replaces the tag in D1. (user)

## Terms
| Term | Meaning |
|---|---|
| entry | The `{path: [sha256, ...]}` map of one version in `plugin/release-hashes.json`. |
| released version | A version whose entry is in `plugin/release-hashes.json` at the merge base with `origin/main` (D4). |
| reference | `plugin/release-hashes.json` at the merge base of `HEAD` and `origin/main`. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-11-30T13:13:54Z, "Grill answers approved by the owner, via the coordinator, 2026-11-30"
