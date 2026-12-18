---
name: start-debug
description: Investigate a data bug that lives in prod history: a customer says our data doesn't match theirs, a sync wrote the wrong value, records "should" have updated but didn't. Anchors on one real example, builds a timeline from audit and source tables via read-only queries the engineer runs, reads the deciding code against real values, sizes impact (and strips false positives), and drafts a safe data fix. Hands off to /repro once the trigger condition is known. Never touches prod and never changes app code. Use for "/start-debug <ticket>", or "why is this data wrong", "customer data doesn't match", "investigate this sync issue", "figure out what happened to <record>".
---

# Start Debug

Goal: explain exactly what happened to the data, with a timeline and the code that decided it, size who else is affected, and leave a safe fix. You never see prod. Every prod question becomes a read-only query in chat; the engineer runs it and pastes results back (profile → Prod and post-deploy).

Read the harness profile first (`~/.agent-harness/profile/profile.md` → Tickets, Prod and post-deploy, Code conventions).

Hard rules:
- Never run anything against prod. Never write probe files. Show queries in chat.
- Never edit app code, commit, branch, or push.
- Every claim is labelled **verified** (cite the query result or `file:line`) or **assumed** (give the query or check that would confirm it). Don't state an assumption as fact; walk it back explicitly if a result contradicts it.
- Every finding states its impact: who it hurts and how badly.

## Step 1 — Anchor on one concrete example

- Read the ticket and its comments, or the file the engineer gives (profile → Tickets). Pull out the claimed mismatch and the source of truth the customer used.
- Pick **one** affected record (a named person or entity) and trace it end to end before sizing anything. Every theory gets tested against this record first.
- Follow the profile's SQL dialect notes (e.g. how binary ids are written in a query).

## Step 2 — Pull every source record for that example

- All rows across every source table for the record, **including soft-deleted ones** (each source's id, the dates that matter, last-modified time, the soft-delete column).
- Multiple sources for one entity (two integrations, a CSV import plus a sync) is the most common root cause. List them explicitly.
- Before relying on a local DB for anything, check how fresh it is (`MAX(<created column>)` on the relevant tables). A stale snapshot can't stand in for prod.

## Step 3 — Build the timeline from data, not memory

- Audit history: the audit/revision tables (profile → Prod and post-deploy → Audit / history tables; skip when `none`): revision time and who made the change (no user usually means a system job). Use `LAG()` to find the revision where a value changed.
- Integration history: when each data source was connected or removed for this account (profile → Prod and post-deploy → Data sources and sync history). Don't guess.
- Process history: job or import runs (type, trigger, start/end), and for file imports, the per-row modified time. That separates "a new file was uploaded" from "old rows were re-read".
- **Match timestamps across tables** to attribute cause (e.g. a source row's modified time equal to the audit revision time).
- Write the timeline as dated bullets: `YYYY-MM-DD: <what happened>, <value before → after>`.

## Step 4 — Read the deciding code against real values

- Find the one function that decides the outcome (a "is this the latest data" gate, a mapper, a filter). Cite `file:line`.
- Walk **each** condition with the example's real values, as a table: rule → values → pass/fail.
- Trace where each compared value comes from (vendor payload → mapper → source table column → snapshot column). Different sources often define the "same" field differently.
- Check `git log -S` / `git log -L` and the PR discussion for the code involved before calling something a bug. Some behaviour is deliberate (cite the PR).
- Output: the **trigger condition** in one sentence (the data shape that makes the bug fire).

## Step 5 — Size the impact, then strip false positives

- Write an aggregate query for "records matching the trigger condition" for the account. Use `COUNT(DISTINCT …)`; joins double-count.
- The first count is never the real one. Split into buckets before reporting:
  - same entity vs an old/other one (e.g. dates match, or the source's end date is after our saved start → same record, not a new one)
  - legitimately different states (on leave, still active under a second record, returned)
  - nothing to fix (the source has no data either)
- Pull 10–20 sample rows of each bucket and sanity check them before trusting the number.
- Then run the same query across all accounts, check each affected account's integration history, and group accounts by cause. Exclude test accounts.

## Step 6 — Report findings

Terse fragments. Sections:

- **What happened**: one line, the customer-visible symptom
- **Timeline**: the example's dated bullets
- **Root cause**: the trigger condition + the deciding code
- **Impact**: counts per bucket that add up to the total, plus other accounts by cause
- **Open questions**: anything still assumed, each with the query that would settle it

## Step 7 — Draft the data fix (if one is needed)

Hand the engineer one SQL script, each step shaped the same way:

```
-- Preview: expect <N>
SELECT ...;

START TRANSACTION;
UPDATE ...;
-- Verify before commit: expect <N>, else ROLLBACK
SELECT ROW_COUNT();   -- or a verify SELECT
COMMIT; -- or ROLLBACK
```

Before handing it over:
- **Check who reads a table before soft-deleting from it.** Prefer the narrowest table that stops the bug (e.g. the source rows the sync reads, not the snapshot rows many places read).
- **Protect the fix from regressing**: remove whatever would re-trigger it (e.g. stale source rows that would win again on a re-read), and size how many records that protects.
- **List side effects**: which columns the next sync overwrites, any status flips that trigger emails or other jobs, and the count of each.
- **Re-sync mechanics**: which endpoint or job, which window is safe, what the source fetch ignores or respects (flags, change detection). Give API calls in the profile's hand-run format (profile → Prod and post-deploy).
- **Post-fix verify query** with the expected leftover count, and explain every leftover row before calling it done.

## Step 8 — Hand off

- If the trigger condition can be seeded locally, end with: "Trigger condition found: <one sentence>. Run `/repro` to reproduce it locally for the code fix?" `/repro` takes the trigger condition as its Step 2 input.
- If the root cause is a design gap rather than a single bug, list the gaps (each with impact) and suggest `/architectural-planner` for the fix.
- Offer to turn the findings into a write-up (a chat thread, a doc in the plans home, or a meeting outline) in the engineer's style.
