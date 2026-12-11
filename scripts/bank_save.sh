#!/usr/bin/env bash
# Save the screenplays written ahead (bank/ folders and the bank's own spend logs) to the repository.
# Called by pipeline.py after each screenplay and once at the end of a bank run.
set -u
git config user.name "github-actions[bot]"
git config user.email "41898283+github-actions[bot]@users.noreply.github.com"
for d in bank channels/tech/bank; do [ -e "$d" ] && git add -A -- "$d"; done
git diff --cached --quiet && exit 0
git commit -qm "chore: screenplays written ahead [skip ci]"
for i in 1 2 3 4 5; do
  git pull --rebase --autostash -q origin "$(git rev-parse --abbrev-ref HEAD)" && git push -q && exit 0
  git rebase --abort 2>/dev/null; sleep $((i * 7))
done
echo "::warning::could not save the screenplays written ahead"; exit 1
