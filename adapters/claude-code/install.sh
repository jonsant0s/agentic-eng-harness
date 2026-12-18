#!/bin/bash
# Install the harness for Claude Code.
#   - links this repo to ~/.agent-harness (where skills look for the profile and scripts)
#   - links each skill into ~/.claude/skills/<name>
# Never overwrites: if a skill with the same name already exists (e.g. your work copies),
# it's skipped and listed. Remove or rename those yourself if you want the repo version.
set -eu
repo="$(cd "$(dirname "$0")/../.." && pwd)"

if [ -e "$HOME/.agent-harness" ] && [ "$(readlink "$HOME/.agent-harness")" != "$repo" ]; then
  echo "~/.agent-harness already exists and isn't this repo; leaving it alone." >&2
  exit 1
fi
ln -sfn "$repo" "$HOME/.agent-harness"

mkdir -p "$HOME/.claude/skills"
skipped=()
for dir in "$repo"/skills/*/; do
  name="$(basename "$dir")"
  target="$HOME/.claude/skills/$name"
  if [ -e "$target" ] && [ "$(readlink "$target")" != "${dir%/}" ]; then
    skipped+=("$name"); continue
  fi
  ln -sfn "${dir%/}" "$target"
  echo "linked $name"
done

[ ${#skipped[@]} -gt 0 ] && echo "skipped (already exist, not ours): ${skipped[*]}"
[ -f "$repo/profile/profile.md" ] || echo "next: cp profile/profile.example.md profile/profile.md and fill it in"
echo "next: add the hook in settings.json (see adapters/claude-code/README.md)"
