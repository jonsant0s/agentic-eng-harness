---
name: reconstruct
description: Comprehension check. Asks the engineer to reconstruct an implementation from memory (the flow from entry point to result, one "why X, not Y", one "what happens when", one "who breaks this next"), scores each answer for correctness and for clarity (could a teammate follow it?), and turns misses and key decisions into spaced-repetition cards for /recall. Runs inside /ship-ticket right after the build, before self-review and QA; also works on any branch or PR. Use for "/reconstruct [PR or branch]", or "quiz me on this", "can I explain this", "test my recall".
---

# Reconstruct

The engineer has to explain their work clearly. This checks whether they can rebuild it from memory, out loud, before the code gets reviewed or QA'd. It builds their understanding; it doesn't grade them.

## Step 1 — Know the answer yourself, silently

The diff for this ticket (in `/ship-ticket`: the branch diff and the approved plan; standalone: the PR or branch they name). Work out, with `file:line`, but **don't show any of it yet**:
- the main path from the entry point (endpoint, job, UI action) to the result (row written, email sent, screen shown)
- the plan's biggest decision and what it was chosen over
- one edge or failure case the code handles (a no-op, a guard, a rollback)
- one rule other code must keep following, and who's most likely to break it

## Step 2 — Ask, one at a time

Plain chat, no multiple choice, no hints, their answer first. Wait for each.

1. "From memory, no peeking: walk me from `<entry point>` to `<result>`."
2. "Why `<choice>`, not `<alternative>`?"
3. "What happens when `<edge case>`?"
4. "Who breaks this next, and how would they know?"

"skip" moves on; a skipped question still becomes a card.

## Step 3 — Score each answer

Short, three parts, then one clarity line:
- **Got:** what they covered correctly.
- **Missed:** steps or reasons they left out, with `file:line`.
- **Off:** anything they got wrong, with `file:line` and the real behaviour.
- **Clarity:** could a teammate follow it as they said it? One line, e.g. "clear", or "jumped from the controller to the email without saying the job queues it".

After the score, when they missed or got something wrong, offer: "Say it back with that piece in, in your own words?" On yes, listen, then one line: it holds, or the one piece still missing. One round per question, then move on. The card still gets made: saying it back once solidifies it, the card keeps it.

## Step 4 — Make the cards

When the profile's Workflow → Recall cards is off, don't save cards: show the misses and the key decision as a short list to re-read, then go to Step 5.

3–6 cards, from what they missed or got wrong, plus the plan's key decision even if they nailed it. Each card is an **explain-style prompt**, never trivia:
- good: "Explain to a teammate why each account gets its own start date instead of one global date."
- bad: "What's the column name for the start date?"

The answer key is 2–4 lines in plain words, with `file:line` and the PR or ticket link.

Show the cards, then save each:

```bash
python3 -I ~/.agent-harness/skills/recall/deck.py add --ticket <ticket> --source reconstruct --prompt "<prompt>" --answer "<answer key>"
```

## Step 5 — Hand back

One line: how many cards were saved and when the first is due (tomorrow). In `/ship-ticket`, continue to self-review. Fixing their understanding never blocks the ship; a real bug they spot while explaining goes into self-review.

## Rules

- Never show the answer before they've tried. Never ask a question you'd grade as trivia.
- Four questions, not more. If it grows into a quiz, they'll start skipping it.
- Use the codebase's terms (profile → Plans and docs → domain glossary), not analogies.
- Every miss states why it matters ("without it, you'd tell support the alert fires when it doesn't").
