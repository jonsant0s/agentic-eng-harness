#!/bin/bash
# Leak scan for this repo. Run before every commit (scripts/install-git-hooks.sh wires it in).
#
# Checks staged files (or the whole tree with --all) for:
#   1. secrets, with gitleaks if it's installed
#   2. generic risky patterns: UUIDs, real-looking emails, private keys, tokens
#   3. your private deny-list: profile/leak-denylist.txt (gitignored), one regex per line,
#      e.g. company names, customer names, internal domains, ticket prefixes.
# Exits 1 on any hit.
set -u
cd "$(git rev-parse --show-toplevel 2>/dev/null || (cd "$(dirname "$0")/.." && pwd))" || exit 1

if [ "${1:-}" = "--all" ]; then
  files=$(git ls-files --cached --others --exclude-standard 2>/dev/null || find . -type f -not -path './.git/*' | sed 's|^\./||')
else
  files=$(git diff --cached --name-only --diff-filter=ACM 2>/dev/null)
fi
files=$(printf '%s\n' "$files" | grep -v -E '^(profile/profile\.md|profile/leak-denylist\.txt|profile/pr-rules\.json|profile/style/|evals/golden/|evals/runs/)' | grep -v -E '(__pycache__|\.DS_Store)' | grep -v '^$')
[ -z "$files" ] && { echo "leak-scan: nothing to scan"; exit 0; }

hits=0
report() { echo "leak-scan: $1"; hits=1; }

if command -v gitleaks >/dev/null 2>&1; then
  if [ "${1:-}" = "--all" ]; then gitleaks detect --no-banner -q || report "gitleaks found secrets"
  else gitleaks protect --staged --no-banner -q || report "gitleaks found secrets"; fi
else
  echo "leak-scan: gitleaks not installed, skipping secret scan (brew install gitleaks)"
fi

generic='[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(api|secret|access)[_-]?key[\"'"'"' ]*[:=]|xox[baprs]-|ghp_[A-Za-z0-9]{20,}'
allow='11111111-2222-3333-4444-555555555555|example\.com|tracker\.example\.com'
while IFS= read -r f; do
  [ -f "$f" ] || continue
  m=$(grep -n -I -E "$generic" "$f" | grep -v -E "$allow")
  [ -n "$m" ] && report "risky pattern in $f:"$'\n'"$m"
done <<< "$files"

deny="profile/leak-denylist.txt"
if [ -f "$deny" ]; then
  while IFS= read -r pattern; do
    [ -z "$pattern" ] || [ "${pattern:0:1}" = "#" ] && continue
    while IFS= read -r f; do
      [ -f "$f" ] || continue
      m=$(grep -n -I -i -E "$pattern" "$f")
      [ -n "$m" ] && report "deny-list match /$pattern/ in $f:"$'\n'"$m"
    done <<< "$files"
  done < "$deny"
else
  echo "leak-scan: no profile/leak-denylist.txt, skipping deny-list (copy profile/leak-denylist.example.txt)"
fi

[ $hits -eq 0 ] && echo "leak-scan: clean"
exit $hits
