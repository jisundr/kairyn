# Triage

The idea rules and triage steps are in [BACKLOG.md](../../.kairyn/stages/BACKLOG.md). The index of triaged ideas is [README.md](README.md). Next and Parked were decided by Jayson De los Reyes, 2026-11-25, 2026-11-26 and 2026-12-07.

## Next

Shipped and closed (see `CHANGELOG.md`): close-matches-plain-task-name, upgrade-help-runs-upgrade, approval-handoff, atomic-state-md, ship-review-gates and the `_approval.md` slice of split-design-stage. The rest of split-design-stage and grill-rounds are high effort and not Next. Dropped: tldr-for-long-docs, instruction-file-checks, init-ships-union-merge (a union merge restores learnings a retro removed).

anti-larp-mode (effort high, impact high; owner via the coordinator, 2026-11-30): committed. Slice 1, the script evidence check for worker claims, shipped in #99. Slice 2, `agent_mode` (`coach`, `default`) and the Coding Challenges flow, is still open and needs the owner's approval of requirements, design and PR.

The 2026-12-07 triage (owner): kept afk-sandbox-check, gate-executable-config, flaky-test-not-green, pin-effort-and-model-id, review-tests-before-code, vague-criteria-check and clean-eval-env; none is Next yet. Do pin-effort-and-model-id and clean-eval-env together: they share one re-baseline eval run.

## Parked

Reviewed by 2027-02-23: release-stage, parallel-slices, pir-stage (needs release-stage), hedge-words-in-backticks, shared-harness-docs, required-checks-app-id, grill-reads-private-notes, several-child-repos, ops-task-close (needs backlog-stage), rerecord-hook-fixtures, grill-reads-other-repo-sessions (with grill-reads-private-notes), headless-chrome-min-width, phone-width-browser-test, more-sessions-cost-more.

Reviewed by 2027-02-26: consumer-learnings-merge-driver (owner, 2026-11-28).

Reviewed by 2027-02-28 (owner, 2026-11-29): design-names-non-code-files and manual-row-runnable-before-merge (one _slices.md task; needs evals), fix-round-test-edit-folds-into-red, py39-criterion-runs-on-39. test-plan-edge-cases joins the _slices.md task (owner, 2026-12-07).

Reviewed by 2027-03-07 (owner, 2026-12-07): build-surfaces-assumptions (after anti-larp slice 2), flag-new-dependencies (after gate-executable-config), model-routing-stage-catch-up.
