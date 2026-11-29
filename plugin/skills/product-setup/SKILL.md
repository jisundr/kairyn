---
name: product-setup
description: Turn an approved /kairyn:product concept into inbox backlog ideas, one per First version "In" line. Use when a kairyn repo starts work on an approved product.
argument-hint: "<concept file path or Artifact link>"
model: sonnet
allowed-tools: Bash(python3:*), Read, Write, Glob
---

Set up the backlog from an approved product concept: $ARGUMENTS

`product.py` is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/product.py`; `backlog.py` is `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py`.

1. No `.kairyn/` here: tell the user to run `git init` and `/kairyn:init`, and stop.
2. No argument: run `product.py list`, show the approved concepts, ask which one, and stop.
3. An Artifact link: read it and save its Markdown to a temporary file. Use that file below.
4. Run `product.py ideas <file>`. On `FAIL:`, report the line (for example, not approved) and stop.
5. Per idea it prints, run `backlog.py capture` once from the repo root: `--slug` from the title, `--title`, `--problem` and `--request` from the idea, and your proposed `--effort` and `--impact`.
6. Report each file it made. Change no concept file, and triage nothing.
