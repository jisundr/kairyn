# Learnings

Stages append here.
- 2026-11-26 [close] After a plugin version bump, run `python3 plugin/scripts/upgrade.py --root .` in this repo. `test_dev_harness.py` fails until `.kairyn/manifest.json` has the new version.
- 2026-11-26 [close] Build adds no `CHANGELOG.md` line: `close.py close --entry` writes it after the merge.
- 2026-11-26 [close] Run `plugin/scripts/budgets.py` before an eval: a cut to a file over its budget makes the eval pass stale, and the eval runs again.
- 2026-11-26 [close] The close skill names the installed plugin's `close.py`, which can predate this repo's. In this repo, run `plugin/scripts/close.py`.
- 2026-11-28 [build] Grill rounds can cover every open branch before a scripted stop. A multi-turn grill eval must accept an early restatement, not count question turns.
- 2026-11-28 [review] Ban `git diff main` in Test plan commands with a lint rule or gate because a stale local `main` makes the check fail or pass for reasons outside the change; use `origin/main` or the merge base.
- 2026-11-28 [close] A `Manual:` Test plan row must be runnable before merge: the sessions gate wants a `Run AC<n>:` line. A check that only close can make is not `Manual:`.
- 2026-11-28 [close] `afk.py` opens the pull request against the branch of the checkout it runs from. Run it from a checkout on `main`, or open the pull request with `gh pr create --base main`.
- 2026-11-28 [close] A fix-round test edit fails the commits gate. Fold it into the red `test(T<n>)` commit with a scripted rebase.
- 2026-11-28 [close] Close deletes only an idea with `status: committed`. Set it when the owner approves the task's work, or the idea stays after close.
- 2026-11-28 [close] A clone without `scripts/merge_learnings.py --install` gets a conflict on `learnings.md`: keep both sides' new lines, and drop the lines a retro removed.
- 2026-11-28 [review] Ban changes to a released entry of `plugin/release-hashes.json` with a contract gate check, because a regenerate after a rebase put back extra 0.21.3 hashes that review 1 removed, and no review saw it.
- 2026-11-28 [close] afk.py diffs the task branch from its merge base with the home checkout's HEAD. Keep the home checkout on the current main, or the review reads merged work as the task's.
- 2026-11-28 [close] A skill's `allowed-tools` cover only its own turn. A command on the user's next turn needs a permission prompt; its eval allows it with `user_allows`.
- 2026-11-28 [close] Name in DESIGN.md each non-code file the earlier stages change, such as the idea file grill edits, or a fix round reverts it as unplanned.
- 2026-11-29 [grill] A plugin cannot set the Claude Code status line: only user, project or local settings can. A hook shows the user only a one-off message, never a list that stays on screen.
- 2026-11-29 [requirements] During `/kairyn:build`, the live `STATE.md` is in `<git common dir>/kairyn/worktrees/<task>/`, not in the home checkout. A reader of task state must look there first.
- 2026-11-29 [design] A plugin install path has its version in it, and an update deletes the old folder 14 days later. A setting outside the plugin that runs a plugin script must find the newest install at run time.
- 2026-11-29 [review] Ban a merge with an eval-only criterion and no eval run with a gate because AC10 (the tasks eval) had no evidence at review.
- 2026-11-29 [review] Ban a watcher that ends on `status` before `afk.py` resumes with a test because a resumed run is `blocked` until line 998, so the watcher can end at once.
- 2026-11-29 [review] Ban a 3.9 criterion that is timed only on the `uv` Python with a gate because AC11 ran only an import on 3.9.
- 2026-11-29 [review] Ban an approval step that replaces every `Approval: pending` with a lint rule because it broke R4's text in REQUIREMENTS.md.
- 2026-11-29 [review] Ban README.md edits that DESIGN.md does not name with the design gate because T4 cut three unplanned lines.
