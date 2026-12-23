---
title: "UI tasks get a design brief, state criteria and an AI-slop check"
status: parked
requester: "Jayson De los Reyes"
date: 2026-12-09
effort: high
impact: medium
review_by: 2027-03-10
---

# UI tasks get a design brief, state criteria and an AI-slop check

**Raw request:** From the knowledge-base sync of 2026-12-09 (KB e997294..8736297), owner chose to capture

**Problem (AI draft):** No stage has steps for UI work. Smallest slice (effort low): the test plan needs criteria for the empty, error and confirmation states of a changed screen, or 'none, because ...'. Later: a design brief block in DESIGN.md and a UI review checklist. Needs requirements and design evals. Overlap: the states slice could join test-plan-edge-cases (parked, in the _slices.md task); related parked UI ideas: phone-width-browser-test, headless-chrome-min-width. Source: `03 Playbooks/SDLC/02 Designing a Solution.md` to `05`, `03 Playbooks/Testing/01` and `02`, `03 Playbooks/Design/01` to `07`.

**Gap report 2026-12-23 (an agent working on a Tauri + Vite repo, via the coordinator):** afk.yml has no design or UI gate key. Confirmed in part on 1985ed1: the template ships six gates and none is for UI (plugin/templates/afk.yml, `gates:`), and the built-in `design` gate checks DESIGN.md against the changed files, not the look of a screen (plugin/scripts/afk.py:570-588). But afk.py runs any gate name (afk.py:904), so `ui: <command>` works today; a script run confirmed it. What is missing is a documented example. An AI check in `checks:` runs only after its gate has a command that passes.

# Log

2026-12-09T01:52:44Z [capture] Captured for Jayson De los Reyes. Status inbox. Effort high, impact medium proposed by the AI.
2026-12-10T01:24:29Z [triage] Parked: High effort; no UI work in kairyn now. Status parked. Review by 2027-03-10. Decided by Jayson De los Reyes.
2026-12-23T05:32:37Z [note] Gap report added by an agent, via the coordinator. No status change.
