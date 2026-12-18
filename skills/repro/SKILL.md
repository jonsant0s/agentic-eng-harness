---
name: repro
description: Reproduce a ticket's bug locally before planning a fix. Finds the root cause, seeds the minimum data to trigger it, runs the real code path with a control, captures evidence (before/after queries, log lines, API responses, rendered screenshots), and reports in a short Setup / Verify / Result form. Never changes app code. Use for "/repro <ticket>" or when /ship-ticket offers "Repro first?".
---

# Repro

Goal: prove the bug exists, show exactly what triggers it, and leave a repro that can be rerun after the fix. Don't edit app code. Don't commit, branch, or push.

Read the harness profile first (`~/.agent-harness/profile/profile.md` → Local stack).

## Step 1 — Read the ticket

The ticket and its comments. Pull out the claimed wrong behaviour, the expected behaviour, and any code pointers.

## Step 2 — Find the root cause in code

- Grep the pointers, read the function and every caller. Cite `file:line`.
- Write down the **trigger condition**: the data shape that makes the bug fire. Check ordering, filters and early returns that decide it.
- Find the **real entry point** that runs this code; prefer an endpoint or job trigger that calls the production function over calling helpers.
- Note the **log lines** the path emits, especially skip/early-return ones. That's what you grep for later to show which branch ran.
- Note the **writes** the path makes (tables, columns, soft deletes), so you know what to snapshot before and after.

## Step 3 — Local environment

Database shell, backend start, ready line and sign-in: profile → Local stack.

Start the backend from the checkout you're testing (in a worktree it runs that worktree's branch, not the main checkout's). If the default port is taken, use a port derived from the ticket number (e.g. 8 + its last 3 digits) and point every request at it.

## Step 4 — Inspect existing data before seeding

- Look for data that already has most of the setup. Reuse it.
- Check **why existing data doesn't already trigger the bug**. Inspect child rows too, not just the parent.
- Note every gate on the way to the buggy code (status checks, flags, filters): each one can silently drop the case.

## Step 5 — Seed the minimum

- Write the seed as a SQL file in your scratch folder, with fixed, recognisable ids and rows named `<ticket> repro - ...`.
- **Write the cleanup SQL right after seeding**, deleting exactly the seeded ids.
- If you must change an existing row, record the original value first and restore it in the same command that runs the action.
- Seed the smallest thing that hits the trigger condition.

## Step 6 — Run the real path, with a control

- **Control:** run once without the trigger and show the correct result.
- **Trigger:** add the triggering row(s), run again, show the wrong result.
- Same entry point, same record, back to back: that's the proof of cause.
- Poll for the output rather than sleeping blindly (sends are often async).

## Step 7 — Capture evidence

Pick what proves this bug, usually more than one:
- **DB state:** the same read-only query before and after the trigger, only the columns that matter. For "should not exist" bugs, show the count. Save the queries so the fix is checked with the exact same SQL.
- **Logs:** note the log length before the run, then grep only the new lines for the run's ids and the messages from Step 2. Quote the 1–3 lines that show the branch taken. An expected line that's missing is evidence too.
- **API responses:** status code and the relevant fields, for control and trigger.
- **Emails / pages:** screenshot the rendered HTML (`../local-qa/scripts/screenshot.sh <html> <png>` or the profile's screenshot tool) and look at each image before claiming it shows something.

If the run silently produced nothing, the logs are the first place to look: find the gate that dropped it before changing the seed.

## Step 8 — Report

```
**Reproduced.** <one line: who got what, expected what>

**Setup:** <what was seeded and why it triggers>
**Run:** <entry point called>

| Row / output | Result | Correct? |
|---|---|---|
| control | ... | ✅ |
| trigger | ... | ❌ |

**Root cause:** <file:line> - <one or two sentences>
**Impact:** <who it hurts today, how often, how badly>
**Evidence:** <before/after results, the 1–3 log lines, or screenshot paths>
**State left behind:** <seeded rows + cleanup file, restored rows, servers running?>
```

If it does **not** reproduce, say so plainly, list what was tried and which gate stopped it. Then offer to post it to the ticket.

## Step 9 — Ticket comment (only when asked)

Match the engineer's own QA comments (read 1–2 first). Default shape:

```
Repro (local, test data `<id>`):

Setup:
- [X] <state>
- [X] <seeded trigger>

Verify:
- [X] <control case>
Result: <screenshot>
- [X] <trigger case>
Result: <screenshot>

Cause:
* <one bullet>
```

Backend/DB-heavy repros use the Test overview / Setup payloads / Verify layout from the `local-qa` skill instead.

## After the fix

The seed and cleanup files are the regression check: rerun Step 6 on the fix branch and compare.

## Rules

- Never edit app code, commit or push.
- Every finding states its impact.
- Use a real scripting language for multi-value loops (some shells don't word-split variables).
- Headless browser screenshots can hang after writing the file; always run them with a timeout (`screenshot.sh` does).
- Stored timestamps may be UTC while `now()` in a seed uses the database session timezone: order seeded rows relative to each other, not to the clock.
