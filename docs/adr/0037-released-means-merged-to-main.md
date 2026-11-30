# 37. A released hash entry is one merged to main

Date: 2026-12-01

## Status
Accepted

## Context
Task 2026-11-30-gate-released-release-hashes. A released entry of `plugin/release-hashes.json` must never change, but only a doc said so. The owner first asked to compare each entry with the file at its release tag (D1). No release tags exist.

## Decision
- Released means merged to main (D4). A pytest compares each version in `plugin/release-hashes.json` at the merge base with `origin/main` with the current file, and fails on any added, removed or changed path or hash.
- A version new on the branch changes freely (D2).
- The gate is a test in `tests/`, so `uv run pytest` and CI run it (D3). Option A: not a separate CI job, which local pytest does not run.
- The CI `tests` job checks out full history (`fetch-depth: 0`).

## Consequences
- With no `origin/main`, no merge base or no file at it, the test skips with the ref in the reason. A wrong ref also skips, not fails.
- To fix a failure, restore the entry from `git show origin/main:plugin/release-hashes.json`.
