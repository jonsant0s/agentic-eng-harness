"""Pre-tool hook: keep `gh pr create` / `gh pr edit` in the engineer's PR rules.

Rules come from ~/.agent-harness/profile/pr-rules.json (else pr-rules.example.json).
Blocks (exit 2, reason on stderr) when:
- `gh pr create` has no --draft (if require_draft)
- a body is passed inline instead of with --body-file
- the body file misses a required header, contains a forbidden string, or has an
  em dash outside the allowed line prefixes (if no_em_dash)

Reads the tool call as JSON on stdin with the shell command at tool_input.command
(Claude Code's PreToolUse format). See adapters/ for other tools.
"""
import json
import os
import shlex
import sys

HARNESS = os.path.expanduser(os.environ.get("AGENT_HARNESS", "~/.agent-harness"))


def load_rules():
    for name in ("pr-rules.json", "pr-rules.example.json"):
        path = os.path.join(HARNESS, "profile", name)
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    return {}


def block(reason):
    print(f"pr-guard: {reason}", file=sys.stderr)
    sys.exit(2)


def gh_pr_args(command):
    """Args after `gh pr create|edit`, or None when the command isn't one."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        tokens = command.split()
    for i in range(len(tokens) - 2):
        if tokens[i:i + 2] == ["gh", "pr"] and tokens[i + 2] in ("create", "edit"):
            rest = tokens[i + 3:]
            end = next((j for j, t in enumerate(rest) if t in ("&&", "||", ";", "|")), len(rest))
            return tokens[i + 2], rest[:end]
    return None


def flag_value(args, *names):
    for i, arg in enumerate(args):
        for name in names:
            if arg == name and i + 1 < len(args):
                return args[i + 1]
            if arg.startswith(name + "="):
                return arg.split("=", 1)[1]
    return None


def check_body(path, rules):
    try:
        with open(path) as f:
            body = f.read()
    except OSError:
        block(f"can't read body file {path}; write the body to a file first")
    if rules.get("no_em_dash"):
        allowed = tuple(rules.get("em_dash_allowed_line_prefixes", []))
        dash_lines = [l for l in body.splitlines() if "—" in l and not (allowed and l.startswith(allowed))]
        if dash_lines:
            block(f"em dash in the body, e.g. {dash_lines[0].strip()!r}; rewrite without it")
    for text in rules.get("forbidden", []):
        if text in body:
            block(f"remove {text!r} from the body")
    missing = [h for h in rules.get("required_headers", []) if h not in body]
    if missing:
        block(f"body is missing {', '.join(missing)}; follow the PR style")


def main():
    rules = load_rules()
    event = json.load(sys.stdin)
    parsed = gh_pr_args(event.get("tool_input", {}).get("command", ""))
    if not parsed:
        return
    action, args = parsed

    if action == "create" and rules.get("require_draft", True) and not ({"--draft", "-d"} & set(args)):
        block("open PRs as drafts: add --draft")
    if flag_value(args, "--body", "-b") is not None:
        block("pass the body with --body-file so it can be checked")

    body_file = flag_value(args, "--body-file", "-F")
    if body_file:
        check_body(os.path.join(event.get("cwd", ""), os.path.expanduser(body_file)), rules)


if __name__ == "__main__":
    main()
