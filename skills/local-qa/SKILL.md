---
name: local-qa
description: QA a finished ticket end to end on the local stack (seed test data, run the real path, verify with screenshots, DB queries and log checks), then write the results into the ticket's linked QA plan (or, when it has none, a short checklist on the ticket) in the engineer's voice. Batches shell work into one setup script plus one script per case. Use after implementation, before or alongside the PR. Never pushes code.
---

# Local QA

Goal: prove each case of the ticket works on the real code path locally, then leave a QA checklist on the ticket that someone can rerun in prod. Purely local: no commits, no pushes, no PR edits.

Read the harness profile first (`~/.agent-harness/profile/profile.md` → Local stack, Prod and post-deploy).

## Step 1 — List the cases

- The ticket (profile → Tickets) and the branch diff against its base.
- Find the branch points that decide behaviour (the condition, the flag check) and turn **every arm into one case**, including the "unchanged" arms and the off/fallback arm.
- Add the no-op cases for every action that changes data: the ones the plan lists, plus same value, nothing changed and repeat submit if the plan missed any. Each is its own case with the expected "nothing happens" result (no new row, no second email).
- One case = one state to set + one person/record + one expected result. Show the list and wait for a go.

## Step 2 — Local stack

- Database shell, backend start command, ready line and sign-in steps: profile → Local stack. Never print secrets.
- Run the backend from the ticket's own checkout (its worktree), on a port derived from the ticket number (e.g. 8 + its last 3 digits), so it can't clash with another session's backend; point every request at that port. Confirm which checkout it built from before trusting any result; if it isn't the ticket's, stop.
- Start front-end apps only if a case needs clicking through them.
- Background servers can die at a tool's time limit. Say so when it happens; don't silently restart.

## Step 3 — Set up the data

- Reuse local test data the engineer names. Before changing any setting, record the original value and write the **undo SQL** straight away.
- One person/record per case, using the profile's test email pattern.
- Set each case's state **before** the action that snapshots it. Know what gets written when (e.g. an assignment created only at import), so "off" cases are set up in the right order.
- Prefer real entry points (the real endpoint, the job trigger, the profile's test-send endpoint) over calling helpers.

## Step 4 — Run each case and verify

**Batch the shell work: one setup script, then one script per case.** Every separate call re-reads the whole session, so 40–60 small commands cost far more than 10–15 bigger ones.
- **Look up first:** find the request DTOs, endpoints, tables and log lines all cases need, in one go.
- **`<scratch>/qa/setup.py`, run once:** check the backend is up (or start it and wait for the ready line), sign in, seed every case's state, and write the undo SQL. Print the ids it created.
- **`<scratch>/qa/case_<n>.py`, one call per case:** the before query, the action, the after query, and the log check. Print each under a label (`REQUEST`, `RESPONSE`, `DB BEFORE`, `DB AFTER`, `LOG`) so the output is the evidence. Stop at the first failing step and print which one failed.
- **Read each case's output before running the next.** If it surprises you, change the next script first; don't run them all blind.
- Screenshots stay one at a time: take each, then look at the image before calling the case a pass.
- Copy every passing UI screenshot to `<scratch>/qa/screenshots/` with a readable name (`case<n>-<what it shows>-<desktop|mobile>.<ext>`), so `/pr` can put them under the PR's `### <situation>` headers. Keep only clean frames: retake one caught mid-animation or mid-load.
- Write the scripts in Python, not shell loops (zsh doesn't word-split `$var`).

Pick the verification that matches what the ticket changes. Most tickets need more than one.

**User-facing (emails, pages):**
- Drive every UI case yourself with the profile's browser driver, desktop and mobile viewport, screenshot each, and look at each image. Don't hand the engineer links to click; fall back to links only if the driver is broken, and say so.
- For emails, dump the rendered HTML and screenshot it (`scripts/screenshot.sh <html> <png>`). If local email is sandboxed, say "rendered", not "received".

**DB (migrations, writes, backfills, soft deletes):**
- One read-only query per case that proves the expected state: the exact rows/columns the code should write, plus a count of rows it must *not* touch. Follow the profile's soft-delete / tenancy rules.
- Run it before and after the action; side by side is the proof.
- Migrations: the column/index exists, existing rows got the right default, the migration is recorded as run.
- Save every query to `<scratch>/qa-queries.sql` so they can be rerun in prod.

**Backend (jobs, endpoints, branching logic):**
- Hit the real entry point. When you show it, write the request the way the profile says the engineer runs calls by hand (default: `METHOD /path` plus the raw JSON body), then the response status and body.
- Check the log line each case should produce (profile → logs). Confirm the right line fires and the wrong one doesn't.
- Check for errors around the call, scoped to the time of the run.
- If a path silently skips with no log line, say so: that path is invisible in prod.

## Step 5 — Report

```
| Case | Person/record | Expected | Got | ✅/❌ |
|---|---|---|---|---|
```

Then screenshot paths, and **state left behind**: settings changed, seeded rows, undo SQL path, servers running or not. Don't revert unless asked. Every ❌ states its impact.

## Step 6 — Write the results where the ticket's QA plan lives

**If the ticket links a QA plan** (profile → Plans and docs; usually a doc linked from the ticket description), the results go **in that plan**, not in a ticket comment:
- Map every case you ran to the plan's items first and show the mapping in chat: covered (and by which test or case), partly covered, not done. Name the gap and its impact for anything not fully covered, and fix what's cheap before writing.
- In the plan: tick each item that's proven and add a `Result:` line under it with the evidence (test name, DB result, rendered screenshot). Items you couldn't run stay unticked with one line saying why ("blocked on ABC-123", "needs a deployed env, local email is sandboxed").
- Cases you ran that the plan didn't list go in a short `Local QA results` section at the end, in the checklist shape below.
- Fix stale wording in the plan only where it would mislead the next reader (e.g. a renamed field), and say so in chat.
- Show the edits in chat and publish only on the engineer's yes.

**If the ticket has no QA plan,** post the checklist below on the ticket.

### Ticket checklist (no QA plan on the ticket)

Follow the checklist format: `profile/style/checklist-format.md` if it exists, else `~/.agent-harness/checklist-format.md`. Read 1–2 of the engineer's recent QA comments first and match the wording (and `profile/style/qa-style.md` if it exists). Short, no em dashes, no filler. Default shape:

```
### QA checklist (test data `<id>`)

- [ ] <setting to turn on>
- [ ] Set the <state> first, then <action>
- [ ] <state> + <test email 1>, gets <expected>
- [ ] <state> + <test email 2>, gets <expected>
```

- Order inside a line: state + email (or record), then the result.
- Under each check item, a `Result:` with the screenshot inline (uploaded through the ticket tracker). Optional short `Cause:` bullets when something failed.
- Chat-style cases (an endpoint that answers with generated text): keep the request ```json payload under the item, then three plain lines, no log blocks: `Responded with: "<what the user sees>"`, the outcome in words, and `DB: \`column = value\``.
- DB/backend cases: put the check in the line (`- [ ] Run the job, the query returns 3 rows` or `- [ ] Logs show "Skipping … for <id>"`). Long SQL goes in a code block under the item, one per case.
- Backend/DB-heavy tickets use code blocks, not tables: a **Test overview** (what the call does, the endpoint, each seeded entity with a one-line "why it exists" and how it was created, the ids as bullets), **Setup payloads** (the exact JSON of each create call; say when something was auto-created and by which code path), and **Verify** (one item per behaviour with the request, payload, Expected, and Actual as response JSON plus a small DB-state block, and how to read it).
- Post once; edit the same comment for tweaks, never a new comment. If the engineer says don't touch the ticket, give the text in chat.

## Prod QA helpers

When the engineer QAs in prod, hand them exact payloads, not instructions, in the profile's hand-run format.
- Walk through one step per message and wait for "done" or results. Each step: the action or endpoint, the verify query (schema already resolved), and which screenshot to attach.
- Config changes: read first, then build the write from their pasted response with only the needed field changed. Give the revert too.
- Resends: use the profile's test-send endpoint, with the id the endpoint actually takes (check its request model, not the name you'd guess).
- Point out gates that silently skip a case (a setting disabled, a flag off at snapshot time).
- Read-only queries only (from `qa-queries.sql`), with prod ids filled in. Never hand over writes for prod unless asked, and then give the revert next to it.
- Log checks: the exact log field value and message text to search for, any labels to filter by (profile → logs), and which result means pass.

## Rules

- Never commit, push, or edit PRs. Never restart servers or revert data unless asked.
- Every finding states its impact.
