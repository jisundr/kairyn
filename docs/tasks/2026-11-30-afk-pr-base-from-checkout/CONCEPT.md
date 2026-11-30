---
task: 2026-11-30-afk-pr-base-from-checkout
stage: grill
summary: "afk.py takes the pull request base and the review diff base from the repo's default branch on origin, fetched fresh."
---

# Concept: afk.py opens the pull request against the checkout's branch

## Concept
Today afk.py takes the pull request base and the review diff base from the home checkout. The pull request base is the branch of the home checkout (afk.py:950). The diff base is the merge base with the home checkout HEAD (afk.py:599). Both bases change to the repo's default branch on origin. afk.py looks up the default branch name and fetches it fresh, so the base is `origin/<default>`. The branch of the home checkout has no effect, and no flag overrides the base.

## Decisions
- D1: The pull request base is the repo's default branch. (user)
- D2: The review diff base is the merge base with `origin/<default>`, the same default branch as D1. (user)
- D3: afk.py fetches the default branch from origin before it uses it, so the base is current. (user)
- D4: afk.py looks up the default branch name. It does not hardcode `main`. (user)
- D5: The branch of the home checkout has no effect on either base. (user)
- D6: No flag or afk.yml key overrides the base. (user)
- D7: A new task branch starts at `origin/<default>`, fetched fresh. With no origin, it starts at the home checkout HEAD. (user, at requirements approval)

## Terms
| Term | Meaning |
|---|---|
| home checkout | The checkout from which a person runs afk.py. |
| default branch | The branch that origin names as its HEAD, for example `main`. |
| pull request base | The `--base` branch of `gh pr create`. |
| diff base | The commit from `Run.base()`: the start of the change that the review, flags and backstop read. |

## Open branches
- None

Approval: Jayson De los Reyes, 2026-11-30T13:13:31Z, "Grill answers: PR base and review diff base both = the repo's default branch, fetched fresh (origin/<default>, looked up, not hardcoded), whatever branch the home checkout is on. No override flag." (via the coordinator)
