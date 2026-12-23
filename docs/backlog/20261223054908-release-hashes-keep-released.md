---
title: "release_hashes.py --write keeps released entries"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: low
impact: medium
review_by:
---

# release_hashes.py --write keeps released entries

**Raw request:** `release_hashes.py --write` changes the afk.yml hashes of versions that are already released, probably because the git history was rewritten, so each version bump needs them restored by hand from main. (reported by the agent that built PR #8, via the coordinator, 2026-12-23)

**Problem (AI draft):** Confirmed on 1985ed1 with a run that wrote nothing: the output differs from main in 40 released versions, 0.9.0 to 0.26.5, only for .kairyn/templates/afk.yml, with 41 hashes added and 41 removed. Cause, as good as confirmed: `collect()` hashes each file as it is in the git history now (scripts/release_hashes.py:54-71), and the history was rewritten with git filter-repo on or before 2026-12-11 (4f22943). main records 7 distinct afk.yml hashes, but only 4 of them match a version of that file in today's history, so the rewrite changed the file's old content. The recorded hashes are the ones to keep: they match what users installed. A test catches the change (tests/test_release_hashes.py, test_no_released_entry_changed), and pull-request.md says to restore by hand. Proposal: `--write` takes each released entry from `base_hashes()` as it is and computes only versions new on the branch; then drop the restore step from the doc. It could also skip the old commits: a full run took 48 s. Script tests only.

# Log

2026-12-23T05:49:08Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort low, impact medium proposed by the AI.
