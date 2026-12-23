---
title: "A script checks the requirement numbers of each acceptance criterion"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: low
impact: medium
review_by:
---

# A script checks the requirement numbers of each acceptance criterion

**Raw request:** A script check that each acceptance criterion ends with only requirement numbers that exist in the file. criteria.py already reads each criterion in a Stop hook and in afk.py readiness, so it could flag a bad one cheaply, instead of relying on the wording of the requirements stage. On Opus 5.6 the old wording gave 14/20, the new wording 10/10. (reported by the agent that built PR #8, via the coordinator, 2026-12-23)

**Problem (AI draft):** Confirmed on 1985ed1 with a script run: `criteria.py check` prints nothing and exits 0 for criteria that end with `(R1, Performance)`, `(Performance)`, an R9 the file does not have, or no brackets. It looks only for vague words (plugin/scripts/criteria.py:70-72). The rule is only stage text (plugin/stages/REQUIREMENTS.md, step 7), and only the `traceable` eval check tests it (evals/promptfoo/asserts.py:105). Proposal: `problems()` also fails a criterion that does not end with `(R<n>, ...)`, or that names a requirement the file does not define. The Stop hook (criteria.py:84) and readiness (afk.py:947) call it already, so both get it; the hook's reason text needs a line for the new failure. Readiness would also block an older approved file that breaks the rule, so decide if the check applies there. Script tests only. Differs from requirements-assumption-citations, which is about the sources a requirement cites.

# Log

2026-12-23T05:49:08Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort low, impact medium proposed by the AI.
