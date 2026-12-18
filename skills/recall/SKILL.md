---
name: recall
description: Spaced-repetition review of work the engineer has shipped. Pulls up to 5 due cards from their deck (made by /reconstruct, /ship-ticket and /post-deploy-qa), asks each as an explain-it-out-loud prompt to a varied audience (teammate, junior, Product, standup), scores correctness and clarity, shows the answer key, and reschedules (1, 3, 7, 16, 35, 90 days). About 10 minutes. Use for "/recall", or "review my cards", "recall time", "what's due".
---

# Recall

Keeps shipped work explainable weeks later. Short, one card at a time, their words first.

If the profile's Workflow → Recall cards is off, no new cards are being made: say so in one line, then still review any cards already due.

Deck tool: `python3 -I ~/.agent-harness/skills/recall/deck.py` (it does all the date math; don't compute dates yourself). The deck file lives outside the repo, at `~/.agent-harness-recall/deck.jsonl` (override with `RECALL_DECK`), so real cards are never committed.

## Step 1 — What's due

```bash
python3 -I ~/.agent-harness/skills/recall/deck.py due --limit 5
```

Nothing due → say so in one line, with `deck.py stats` (total, mastered), and stop.

## Step 2 — One card at a time

For each card, pick an audience and ask the prompt framed for them. Rotate so a session mixes them:
- **a teammate** reviewing the PR
- **a junior engineer** new to the area (no jargon without explaining it)
- **Product** (what it does for the user and why, no code)
- **standup** (two sentences)

> "Explain to Product: <prompt>"

Wait for their answer. Don't hint.

## Step 3 — Score and show

- **Correct?** What they got right, what's missing or wrong (with `file:line` from the answer key).
- **Clear for that audience?** One line.
- Then show the answer key.

For **partly** or **missed**, after the answer key, offer: "Say it back once, in your own words?" One round, one line of feedback (it holds, or the one piece missing). It doesn't change the grade; it's for the memory.

Grade honestly:
- **clear**: right and easy to follow for that audience
- **partly**: right idea, a missing step or muddled for that audience
- **missed**: wrong, or they couldn't explain it

```bash
python3 -I ~/.agent-harness/skills/recall/deck.py grade <id> <clear|partly|missed>
```

## Step 4 — Wrap

One line: cards done, how many clear, next due date (from the last `grade` output). If the same ticket came up missed twice in a row, suggest re-reading its PR or plan for five minutes.

## Optional weekday nudge

If the engineer asks for a reminder, set up a scheduled task (profile → Session tools) that runs on weekday mornings, calls `deck.py stats`, and notifies only when `due_today` is above 0. It never runs the review itself and stays silent when nothing is due.

## Rules

- At most 5 cards a session. Stop when they say stop.
- Never reveal the answer before they've tried.
- Every gap states why it matters when they explain it to someone.
