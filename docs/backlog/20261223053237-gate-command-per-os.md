---
title: "A gate can have a command per operating system"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: low
impact: low
review_by:
---

# A gate can have a command per operating system

**Raw request:** There is no per-OS gate command (for example a Mac and a Windows variant). (reported by an agent working on a Tauri + Vite repo, via the coordinator, 2026-12-23)

**Problem (AI draft):** Confirmed on 1985ed1: each gate is one `<name>: <command>` line (plugin/stages/GATES.md:12), run with `shell=True` (plugin/scripts/afk.py:525-529), and afk.py never looks at the OS. No ADR or harness doc rules it out. A repo whose checks differ on Mac and Windows must put the choice in its own script, for example `testing: python3 scripts/check.py`; a script run confirmed that this works today. Proposal: first document that workaround in the afk.yml template. Only if it is not enough, let a gate take a map such as `macos:`, `windows:` and `default:`, where no match is `not set`, never a pass. Impact is low because of the workaround, and no kairyn CI job runs on Windows. Script tests only.

# Log

2026-12-23T05:32:37Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort low, impact low proposed by the AI.
