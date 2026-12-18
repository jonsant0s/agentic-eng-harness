"""Check PR titles and bodies against the engineer's PR rules.

Usage: python3 -I pr-body-check.py <pr-number>... [--ticket-title "<title>"]
       python3 -I pr-body-check.py --body-file <body.md> --title "<title>" [--ticket-title "<title>"]   (dry run, no PR)

Rules come from ~/.agent-harness/profile/pr-rules.json (else pr-rules.example.json).
PR mode needs the `gh` CLI and runs from inside the repo. Exits with the number of failed checks.
"""
import json
import os
import re
import subprocess
import sys

HARNESS = os.path.expanduser(os.environ.get("AGENT_HARNESS", "~/.agent-harness"))


def load_rules():
    for name in ("pr-rules.json", "pr-rules.example.json"):
        path = os.path.join(HARNESS, "profile", name)
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    return {}


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def opened_as_draft(pr, is_draft):
    """Still a draft, or the timeline shows it was marked ready for review later."""
    if is_draft:
        return True
    events = gh("api", f"repos/{{owner}}/{{repo}}/issues/{pr}/timeline", "--paginate",
                "-q", '.[] | select(.event=="ready_for_review") | .event')
    return bool(events.strip())


def change_bullets(body, headers):
    top = body.split(headers[-1])[0] if headers else body
    return [l for l in top.splitlines() if re.match(r"^\s*[-*] (?!\[)", l)]


def grade(label, title, body, drafted, ticket_title, rules):
    headers = rules.get("required_headers", [])
    allowed = tuple(rules.get("em_dash_allowed_line_prefixes", []))
    prose = "\n".join(l for l in body.splitlines() if not (allowed and l.startswith(allowed)))
    results = [(f"header {h!r}", h in body) for h in headers]
    results.append((f"bullets <= {rules.get('max_change_bullets', 5)}",
                    len(change_bullets(body, headers)) <= rules.get("max_change_bullets", 5)))
    if rules.get("no_em_dash"):
        results.append(("no em dash", "—" not in prose))
    results += [(f"no {f!r}", f not in body) for f in rules.get("forbidden", [])]
    if drafted is not None and rules.get("require_draft", True):
        results.append(("opened as draft", drafted))
    if ticket_title:
        ticket = re.search(r"[A-Z]+-\d+", title)
        default = f"{ticket.group(0)} {ticket_title}" if ticket else None
        results.append(("title is not the ticket title", title.strip() != default))
    part = re.search(r"\b(\d+)/(\d+)\b", title)
    if part and int(part.group(1)) < int(part.group(2)):
        later = re.search(r"(\d+/\d+|lands? later|comes? in|follow-?up)", body, re.I)
        results.append(("stacked PR says what lands later", bool(later)))

    print(f"{label} {title}")
    for name, ok in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    return sum(1 for _, ok in results if not ok)


def take(args, flag):
    if flag not in args:
        return None
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main():
    rules = load_rules()
    args = sys.argv[1:]
    ticket_title = take(args, "--ticket-title")
    body_file = take(args, "--body-file")
    if body_file:
        with open(body_file) as f:
            sys.exit(grade("(dry run)", take(args, "--title") or "", f.read(), None, ticket_title, rules))
    failed = 0
    for pr in args:
        data = json.loads(gh("pr", "view", pr, "--json", "number,title,body,isDraft"))
        failed += grade(f"#{data['number']}", data["title"], data["body"],
                        opened_as_draft(pr, data["isDraft"]), ticket_title, rules)
    sys.exit(failed)


if __name__ == "__main__":
    main()
