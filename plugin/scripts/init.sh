#!/usr/bin/env bash
# Deterministic core of `/kairyn:init`: set up kairyn in a repo.
#   .kairyn/   stages, templates, learnings, afk.yml
#   docs/tasks/
#   .harness/  workflow docs and budgets (existing files are kept)
#   CLAUDE.md  created, or a marked kairyn block appended (the rest is never touched)
#   .gitignore created, or each missing local-file entry appended (the rest is never touched)
#   .kairyn/manifest.json and .kairyn/.base/  the version and a copy of each file init wrote
# Usage: init.sh [repo-dir]   (default: current directory)
# Never overwrites: if .kairyn/ already exists it changes nothing and exits 0.
set -eu

repo="${1:-.}"
plugin="$(cd "$(dirname "$0")/.." && pwd)"

if [ -d "$repo/.kairyn" ]; then
  echo "ALREADY INITIALIZED: .kairyn/ exists, nothing changed"
  ls -A "$repo/.kairyn"
  exit 0
fi

mkdir -p "$repo/.kairyn/stages" "$repo/.kairyn/templates" "$repo/docs/tasks"
cp "$plugin"/stages/* "$repo/.kairyn/stages/"
cp "$plugin"/templates/* "$repo/.kairyn/templates/"
# Repo paths of the files init writes; kairyn_files.py records them at the end.
installed=()
for kind in stages templates; do
  for src in "$plugin/$kind"/*; do installed+=(".kairyn/$kind/$(basename "$src")"); done
done
printf '# Learnings\n\nStages append here.\n' > "$repo/.kairyn/learnings.md"
# The AFK run settings belong to the repo from the start: no manifest record, so upgrades never touch them.
cp "$plugin/templates/afk.yml" "$repo/.kairyn/afk.yml"

# .harness/: add files that do not exist yet; never overwrite a user's file.
harness="$plugin/harness"
while read -r f; do
  f="${f#./}"
  if [ -e "$repo/.harness/$f" ]; then
    echo "KEPT: .harness/$f already exists"
  else
    mkdir -p "$(dirname "$repo/.harness/$f")"
    cp "$harness/.harness/$f" "$repo/.harness/$f"
    installed+=(".harness/$f")
  fi
done < <(cd "$harness/.harness" && find . -type f | sort)

# CLAUDE.md: create it, or append the kairyn block once. Nothing else is touched.
if [ ! -e "$repo/CLAUDE.md" ]; then
  cp "$harness/CLAUDE.block.md" "$repo/CLAUDE.md"
  installed+=("CLAUDE.md#kairyn")
elif ! grep -q '<!-- kairyn:start -->' "$repo/CLAUDE.md"; then
  printf '\n' >> "$repo/CLAUDE.md"
  cat "$harness/CLAUDE.block.md" >> "$repo/CLAUDE.md"
  installed+=("CLAUDE.md#kairyn")
fi

# .gitignore: add each generated local file that is not listed yet. Nothing else is touched.
gitignore="$repo/.gitignore"
for entry in .kairyn/backlog.html .session/ .harness/budgets.html; do
  if [ ! -e "$gitignore" ] || ! grep -qxF "$entry" "$gitignore"; then
    if [ -s "$gitignore" ] && [ -n "$(tail -c 1 "$gitignore")" ]; then printf '\n' >> "$gitignore"; fi
    printf '%s\n' "$entry" >> "$gitignore"
  fi
done

python3 "$plugin/scripts/kairyn_files.py" manifest "$repo" "${installed[@]}"

echo "CREATED: .kairyn/ (stages, templates, learnings, manifest.json, .base/), docs/tasks, .harness/, CLAUDE.md block, .gitignore entries"
