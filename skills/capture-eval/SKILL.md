---
name: capture-eval
description: Optional, called at the end of a ticket session. Turns the work just done into a golden eval case (ticket, base and solution commits, plan, holdout notes), pre-fills the scorecard from the engineer's corrections (in the conversation, in the code, in published text), and proposes at most 3 skill fixes for approval. Never writes to memory; one-off corrections go on a watch list. Use for "/capture-eval", "save this as an eval", "capture this run".
---

# Capture eval

Turn this session's ticket into a golden case, labelled from the engineer's own corrections, plus a short list of fixes they can approve. Nothing changes in any skill without a yes.

Golden cases live in `~/.agent-harness/evals/golden/<ticket>/` (gitignored: they hold real commits and plans). Format: `evals/golden-case.md`. Scorecard boxes: `evals/scorecard.md`.

## Step 1 — Identify the case

From the session and the repo:
- **Ticket** and its title.
- **Base commit:** where the work started (the merge-base of the branch with the main branch, or the commit before the first change).
- **Solution:** the final commit(s) or PR(s) the engineer accepted.
- **Plan:** the planner's plan link, if any.
- **Skills used** in this session (planner, ship-ticket, local-qa, pr, …).

If any of these is unclear, ask once. Don't guess commits.

## Step 2 — Collect the corrections

Each correction is "the harness did X; the engineer wanted Y", with a quote or `file:line` as evidence.
- **In the conversation:** every pushback, redirect or rejection ("too long", "highlight it as an edge case", "no, allow-list"). If the session was compacted and your tool keeps transcripts (profile → Session tools), read the transcript for the early part.
- **In the code:** the diff between what the harness wrote and what was committed (renames, splits, deleted comments, moved files). These count even if never said out loud.
- **In published text:** the PR body or ticket comment as the harness posted it vs how it reads now.

Drop pure preference noise ("let's call it later"); keep anything a skill rule could have prevented.

## Step 3 — Pre-fill the scorecard

For each box in `evals/scorecard.md` that applies to the skills used, write yes / no / n-a with one line of evidence ("no: changed deny-list → allow-list in the spike"). Show the scorecard and ask the engineer to confirm or flip each box. Their answer is the label; record which boxes they flipped.

## Step 4 — Write the golden case

Write `evals/golden/<ticket>/case.md` per `evals/golden-case.md`: replay info (base, solution, plan), **holdout rules** (what a replay must not read: the solution commit and branch, ticket comments after the plan, the plan itself if it's a planner case, any skill example built from this ticket), the confirmed scorecard, and the corrections list.

## Step 5 — Propose fixes (at most 3)

For each correction, decide:
- **Fix now** if it's a clear violation of an existing rule, or the same correction already appears in 2+ golden cases (search `evals/golden/*/case.md` and `evals/watch-list.md`).
- **Watch list** otherwise: append one line to `evals/watch-list.md` (create it from `watch-list.example.md`; date, ticket, correction, skill). A one-off doesn't rewrite a skill.

For each fix (max 3, most impactful first):

```
1. <skill / file>: <the edit, one line>
   * From: "<the correction, quoted>" (<ticket>)
   * Impact if unfixed: <what goes wrong next time, for whom>
   * Checked by: <golden cases that would catch a regression>
```

Ask which to apply. Apply only those, then say which replay to run (`/run-evals <ticket>` or the tagged skill) to confirm the fix didn't break anything.

## Rules

- Never write to memory. Corrections become skill fixes or watch-list lines.
- Never change a skill without the engineer's yes.
- Never copy real case data into anything that gets committed.
- Every fix states its impact.
