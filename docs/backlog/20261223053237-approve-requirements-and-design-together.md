---
title: "Approve requirements and design in one step"
status: inbox
requester: "an agent, via the coordinator"
date: 2026-12-23
effort: medium
impact: medium
review_by:
---

# Approve requirements and design in one step

**Raw request:** Requirements and design cannot be approved in one step, even when the owner approves both at once. (reported by an agent working on a Tauri + Vite repo, via the coordinator, 2026-12-23)

**Problem (AI draft):** Confirmed, and by design. Design writes nothing while the requirements approval is missing or pending (plugin/stages/DESIGN.md:14), so there is no design to approve yet; each stage then ends in its own stop (_approval.md). ADR 0001: "Requirements wait for approval in chat", because "a later stage could build from a spec that nobody approved". ADR 0006: "Design is a required stage with one approval stop". The next stage is also a command the user types, since "a skill you start runs on your model, not on its own" (_approval.md:8). For a small task this costs two stops and two typed commands. For the owner to judge: keep it, or add an opt-in where design is drafted on pending requirements and one reply writes both `Approval:` lines, each with the same words; build still needs both. Risk: a requirements change then costs a design rewrite. Needs an ADR and evals for both stages. Related: worker-approval-stop.

# Log

2026-12-23T05:32:37Z [capture] Captured for an agent, via the coordinator. Status inbox. Effort medium, impact medium proposed by the AI.
