# Learnings

Stages append here.
- 2026-11-29 [requirements] A skill for a folder with no repo cannot read `.kairyn/stages/`. Its stage comes from the plugin, so no repo can edit it. (2026-11-29-product-grill)
- 2026-11-29 [design] Plugin agents ignore `mcpServers`, `hooks` and `permissionMode`, but `tools:` can name MCP tools the session has. A subagent cannot ask the user; the skill that starts it asks. (2026-11-29-product-grill)
- 2026-11-29 [review] A skill's `Bash(<cli>:*)` pre-approves every subcommand, also login and uninstall. Ban a wide CLI pattern in shipped skills with a test because it skips the user's yes. (2026-11-29-product-grill)
- 2026-11-29 [close] An eval that takes a tool away must also take the user's installed copy off PATH: the product evals found the real `agent-reach` and used its quota. (2026-11-29-product-grill)
- 2026-11-30 [requirements] No script runs at a design approval: it happens in chat. The first scripted point after it is the readiness step of afk.py. (2026-11-30-ban-git-diff-main-in-test-plans)
- 2026-11-30 [build] A repo harness doc at its budget takes a new rule only with cuts elsewhere: plan the cut words in design. (2026-11-30-ban-git-diff-main-in-test-plans)
- 2026-11-30 [build] afk.py reads origin's default branch with `git ls-remote --symref origin HEAD`. A test bare remote needs `git symbolic-ref HEAD refs/heads/main`, or the lookup blocks. (2026-11-30-afk-pr-base-from-checkout)
- 2026-11-30 [review] `retro.py fits` reads `.harness/pinned.txt`: a new file a test pins to `plugin/` goes on that list, or a retro can move a learning into it. (2026-11-30-retro-fits-misses-pinned-stages)
- 2026-12-01 [close] A plugin script that imports another adds a dependency to evals: name the imported script in the `# depends:` header of each eval yaml of the importer. (2026-11-30-commit-idea-before-close)
- 2026-12-06 [review] Workers pipe test output (`| tail`) by habit. The evidence check counts no piped run, so a claim needs the plain command run in the session. (2026-12-06-anti-larp-mode)
- 2026-12-06 [build] A model fills a template line literally: `keep … | drop because <reason>` lost the reason in 10 of 10 eval replies, read as part of drop. Group the choices (`{…} because <reason>`) and check the filled line with the script that will parse it. (2026-12-06-triage-permission-prompt)
- 2026-12-06 [build] This repo's `.kairyn/stages/` are not in its manifest, so `upgrade.py` prints KEPT for them. After a `plugin/stages/` change, copy the file by hand. (2026-12-06-triage-permission-prompt)
