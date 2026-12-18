"""Check a diff against case B1: added comments and KDoc length.

Usage: python3 -I new-comments-check.py <base> [<head>]
Without <head>, compares <base> with the working tree (uncommitted changes included).
Run from inside the repo checkout. Lists every added comment line in source files (COMMENT_CHECK_GLOBS)
files (COMMENT_CHECK_GLOBS), and every doc comment whose description runs past 2 lines. Exits with the number
of added comment lines, so 0 means clean.
"""
import os
import re
import subprocess
import sys

EXTENSIONS = tuple(os.environ.get("COMMENT_CHECK_GLOBS", "*.kt *.java *.ts *.tsx *.js *.py *.go").split())
MAX_KDOC_DESCRIPTION = 2


def added_lines(base, head):
    """Yield (path, text) for every added line in the diff."""
    revs = [base, head] if head else [base]
    diff = subprocess.run(
        ["git", "diff", "--unified=0", *revs, "--", *EXTENSIONS],
        capture_output=True, text=True, check=True,
    ).stdout
    path = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path:
            yield path, line[1:]


def main():
    base = sys.argv[1]
    head = sys.argv[2] if len(sys.argv) > 2 else None
    comments, long_kdocs = [], []
    kdoc = None
    for path, text in added_lines(base, head):
        stripped = text.strip()
        if stripped.startswith("/**"):
            kdoc = {"path": path, "description": 0}
        if kdoc is not None:
            comments.append((path, stripped))
            body = stripped.lstrip("/*").strip()
            if body and not body.startswith("@"):
                kdoc["description"] += 1
            if stripped.endswith("*/"):
                if kdoc["description"] > MAX_KDOC_DESCRIPTION:
                    long_kdocs.append(kdoc)
                kdoc = None
        elif re.match(r"^(//|/\*|\*)", stripped):
            comments.append((path, stripped))

    print(f"Added comment lines: {len(comments)}")
    for path, text in comments:
        print(f"  {path}: {text}")
    print(f"KDocs over {MAX_KDOC_DESCRIPTION} description lines: {len(long_kdocs)}")
    for k in long_kdocs:
        print(f"  {k['path']}: {k['description']} lines")
    sys.exit(len(comments))


if __name__ == "__main__":
    main()
