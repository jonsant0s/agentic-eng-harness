---
name: run-evals
description: Run the golden eval set (all cases, named cases, or the cases tagged for one skill) as isolated dry runs, judge each against the engineer's real solution, and return one compact metrics table with the change since the last run. Shows a cost estimate and waits for a yes before running. Never publishes anything. Use for "/run-evals", "/run-evals <ticket>", "/run-evals planner", "run the evals".
---

# Run evals

Score the harness against the golden set and report one small table. Accuracy first; tokens and time are reported, never traded for accuracy.

## Step 1 — Pick the cases

- No args: every case in `~/.agent-harness/evals/golden/`.
- Ticket ids: those cases.
- A skill name (`planner`, `ship-ticket`, `pr`, …): the cases whose `case.md` tags that skill.

## Step 2 — Estimate and ask

Say how many cases, the rough tokens per case (from the last run in `evals/runs/`, else "about 1–2M"), and the rough time. Ask "Run?" and wait. Never start without a yes.

## Step 3 — One isolated dry run per case

Run each case in its own isolated context (a separate session, or a subagent with its own worktree; in parallel when the tool allows), using the brief in `evals/how-to-replay.md`:
- check out the base commit in a throwaway worktree
- apply the case's holdout rules
- run the skills under test as a dry run: play the engineer at gates with "looks right, take your picks"; no push, no PR, no ticket or doc writes, no commits
- save outputs to `evals/runs/<date>/<ticket>/`

## Step 4 — Judge against the solution

For each run, only after its outputs exist, read the solution (commit, PR, plan) and fill the scorecard using `evals/judge-prompt.md`: each box yes / no / n-a with one line of evidence. Mark boxes "judge only" unless this case has engineer-confirmed labels to compare against.

Record per case: tokens (from transcripts if the profile says where, e.g. `evals/scripts/session-usage.py`) and wall-clock time.

## Step 5 — The table

One table, these columns only:

| Case | Score | Gotchas | Code match | Self-review | PR | Tokens | Time |
|---|---|---|---|---|---|---|---|

- **Score:** scorecard boxes passed / applicable.
- **Gotchas:** known edge cases the run surfaced unprompted / how many the solution handled.
- **Code match:** same files and names, plus the number of design differences.
- **Self-review:** real findings / noise.
- **PR:** passes `pr-body-check.py`.
- **Tokens, Time:** per run.

Add a **Total** row, with arrows against the previous run in `evals/runs/`. Under the table, at most 3 lines on what changed and why ("Score dropped on ABC-412: the planner missed the empty-digest criterion"). Every regression states its impact.

Save the table to `evals/runs/<date>/summary.md`.

## Rules

- Never publish, push or write to a ticket, doc or PR.
- Never read a case's solution before its run's outputs are written.
- If judge-only scores disagree with the engineer's confirmed labels on a box more than occasionally, say so: that box isn't safe to automate yet.
