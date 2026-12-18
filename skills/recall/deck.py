"""Spaced-repetition deck for /reconstruct and /recall.

Cards live in ~/.agent-harness-recall/deck.jsonl (one JSON object per line), outside the
repo so real cards are never committed. Override with RECALL_DECK. Dates are computed
here, not by the model, so the schedule stays right.

Usage:
  python3 -I deck.py add --ticket ABC-123 --prompt "..." --answer "..." [--source reconstruct]
  python3 -I deck.py due [--limit 5]          # due cards as JSON, oldest due first
  python3 -I deck.py grade <id> clear|partly|missed
  python3 -I deck.py stats

Schedule: 1, 3, 7, 16, 35, 90 days. clear → next step, partly → same step, missed → back to 1 day.
"""
import argparse
import datetime as dt
import json
import os
import sys
import uuid

DECK = os.path.expanduser(os.environ.get("RECALL_DECK", "~/.agent-harness-recall/deck.jsonl"))
LADDER = [1, 3, 7, 16, 35, 90]


def today():
    return dt.date.today()


def load():
    if not os.path.exists(DECK):
        return []
    with open(DECK) as f:
        return [json.loads(line) for line in f if line.strip()]


def save(cards):
    os.makedirs(os.path.dirname(DECK) or ".", exist_ok=True)
    tmp = DECK + ".tmp"
    with open(tmp, "w") as f:
        for card in cards:
            f.write(json.dumps(card) + "\n")
    os.replace(tmp, DECK)


def add(args):
    cards = load()
    card = {
        "id": uuid.uuid4().hex[:8],
        "ticket": args.ticket,
        "source": args.source,
        "prompt": args.prompt,
        "answer": args.answer,
        "created": today().isoformat(),
        "step": 0,
        "due": (today() + dt.timedelta(days=LADDER[0])).isoformat(),
        "history": [],
    }
    cards.append(card)
    save(cards)
    print(json.dumps({"added": card["id"], "due": card["due"]}))


def due(args):
    now = today().isoformat()
    ready = sorted((c for c in load() if c["due"] <= now), key=lambda c: c["due"])
    print(json.dumps(ready[: args.limit], indent=2))


def grade(args):
    cards = load()
    card = next((c for c in cards if c["id"] == args.id), None)
    if card is None:
        sys.exit(f"no card {args.id}")
    step = card["step"]
    if args.result == "clear":
        step = min(step + 1, len(LADDER) - 1)
    elif args.result == "missed":
        step = 0
    card["step"] = step
    card["due"] = (today() + dt.timedelta(days=LADDER[step])).isoformat()
    card["history"].append({"date": today().isoformat(), "result": args.result})
    save(cards)
    print(json.dumps({"id": card["id"], "next_due": card["due"], "interval_days": LADDER[step]}))


def stats(_args):
    cards = load()
    now = today().isoformat()
    by_ticket = {}
    for c in cards:
        by_ticket[c["ticket"]] = by_ticket.get(c["ticket"], 0) + 1
    print(json.dumps({
        "total": len(cards),
        "due_today": sum(1 for c in cards if c["due"] <= now),
        "mastered": sum(1 for c in cards if c["step"] == len(LADDER) - 1),
        "by_ticket": by_ticket,
    }, indent=2))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--ticket", required=True)
    a.add_argument("--prompt", required=True)
    a.add_argument("--answer", required=True)
    a.add_argument("--source", default="reconstruct")
    d = sub.add_parser("due")
    d.add_argument("--limit", type=int, default=5)
    g = sub.add_parser("grade")
    g.add_argument("id")
    g.add_argument("result", choices=["clear", "partly", "missed"])
    sub.add_parser("stats")
    args = p.parse_args()
    {"add": add, "due": due, "grade": grade, "stats": stats}[args.cmd](args)


if __name__ == "__main__":
    main()
