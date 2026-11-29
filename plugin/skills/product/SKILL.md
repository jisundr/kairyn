---
name: product
description: Grill a product or project idea that has no repo yet (commercial, internal tool or personal tool), with required research and a devil's advocate, into an approved one-page product concept. Use when the user wants to test or shape a new product idea before any code or repo exists.
argument-hint: "<the idea>"
model: sonnet
allowed-tools: Bash(python3:*), Bash(git config:*), Bash(agent-reach:*), Agent, Read, Write, Edit, Glob
---

Follow `${CLAUDE_PLUGIN_ROOT}/stages/PRODUCT.md` exactly for: $ARGUMENTS

- The script is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/product.py`. It works in any folder, with or without git.
- The agents are `product-research` and `devils-advocate`. Only you ask the user; they cannot.
- If the idea is empty, ask for it.
