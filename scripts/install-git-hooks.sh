#!/bin/bash
# Run once after cloning: wires scripts/leak-scan.sh into git's pre-commit hook.
set -e
cd "$(git rev-parse --show-toplevel)"
printf '#!/bin/bash\nexec scripts/leak-scan.sh\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "pre-commit leak scan installed"
