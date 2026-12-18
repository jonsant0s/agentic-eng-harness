---
name: post-deploy-qa
description: Write a post-deploy QA plan for a shipped ticket and post it as one ticket comment (header with env / flag / test data / risk, A. Test Strategy, B.N sections with Why / Context / Actions / Verification + read-only queries and rollback, phased rollout only for writes to a customer's own system or bulk sends that have a dry run or per-customer switch, C. Approvals, D. Test Data, Query Index). Starts cold from /ship-ticket's handoff line in its own session. Never runs anything against prod. Use for "/post-deploy-qa <ticket>", "prod QA plan", "post-deploy test plan".
---

# Post-Deploy QA

Goal: a plan someone else can pick up and run in prod after the deploy, without asking the engineer anything. Every case says why it exists, what state to set, what to do, and what proves it worked. The plan is written, not executed. Never call prod APIs or run queries against prod.

Read the harness profile (`~/.agent-harness/profile/profile.md` → Prod and post-deploy). Format reference: `example.md` in this folder, or the engineer's own in `profile/style/examples/post-deploy-qa.md` if present. Match its shape, headings and voice.

## Step 1 — Read what shipped

- It usually runs in its own session, started from `/ship-ticket`'s handoff line (`/post-deploy-qa <ticket> (PR #NNNN, branch …, local QA comment: …)`), with nothing else in context. Use what the line gives you; don't check out the branch.
- The ticket and its comments. A local QA comment already lists the cases and queries: reuse them.
- The diff: the PR's diff, or every PR's on a stacked ticket. With no PR yet, fetch the branch and diff it against the main branch. Say which one you planned against.
- If the ticket has a planner plan, skim it for the cases it names (no-op cases, invariants, rollout notes).
- Turn **every arm** of each behaviour-deciding branch into a case, including unchanged and off/fallback arms. These become the B sections.
- For each piece of state a case needs, find **when it gets written**, not just where it's read. Put that in the section's Context.

## Step 2 — Ask only what the code can't tell you

One question round, max 4, recommended option first. Typical gaps:
- Test data id (default: the one in the engineer's last plan or local QA comment, if there is one)
- Owners per section (default: the engineer for setup and DB/backend checks; ask who runs the user-facing flow)
- Approvers (default: the ticket's author and the PR's reviewers)
- Test environment (default `Prod`)

Skip it if every answer is known.

## Step 3 — Write the plan

Use this skeleton. Drop a section only when it's empty. Never add new top-level sections.

```
**Test environment:** `Prod`
**Feature flag:** `<FLAG>` (or `None`, or the setting that gates it)
**Test data:** `<id>`
**Risk level:** <Low/Medium/High> - <one line why>

---

### A. Test Strategy

- **Test levels:** Manual
- **In scope:**
    - <one bullet per behaviour>
- **Out of scope:** <only if something nearby looks in scope but isn't>

---

### B.1. Pre-Testing Setup (<owner>)

Why: <what this setup makes possible>

Context:
- <what the state needs to be and why, including when it gets snapshotted>

Actions:
- [ ]  <step>, with the exact payload when it's an API call

Verification:
- [ ]  <what proves setup worked>

---

### B.2. <Case or group of cases> (<owner>)

Why: <what goes wrong for the user if this is broken>

Context:
- <the rule being tested, with real field / column names>

Actions:
- [ ]  **<State in bold>**: <action>, confirm <result>
    - Confirm <response / message text, quoted exactly>
    - Screenshot:

Verification:
- [ ]  <check>

<read-only query>

<one line saying how to read the result>

Rollback query (if issues occur):
<only when the section changes state>

---

### C. Approvals
- [ ]  <name>

### D. Test Data
<csv or payloads>

### Query Index
**<what it returns> (`<param>`, `<param>`)**
<reusable read-only query the B sections point to>
```

### Writing rules

- **Why / Context / Actions / Verification** on every B section, in that order. Why is one line about the user impact.
- **Actions are unticked checkboxes**; sub-checks nest under the action.
- Quote user-facing copy exactly; read it from the code.
- A `Screenshot:` placeholder under any action whose result is visual.
- **Queries:** read-only, with placeholders for ids the tester fills in, following the profile's dialect and soft-delete rules. Each gets a line saying how to read it. A needed write goes in Actions with its revert next to it.
- **API calls:** in the profile's hand-run format (default: `METHOD` label, the path alone in a code block, the JSON body), with the real field names from the request model. For config writes: read first, change only the field, give the revert.
- **Rollback:** every B section that changes state ends with a rollback block that puts it back.
- **Phased rollout:** only when the change writes to a customer's own system or starts sending to real people in bulk, *and* it has a dry-run mode or a per-customer switch to phase with. Then the B sections are phases: verify it's off, dry run, observe the scheduled run, real writes for one customer, observe for a few days, then the next. Each phase says what must be stable before the next. Otherwise, no phases.
- **Query Index:** when two or more B sections use the same query, put it once here with its parameters in the heading and point to it. Drop the section otherwise.
- **Toggles / flags:** every case that flips one says to restore it; the last section ends with everything restored.
- **Test data:** one person per case, using the profile's test email pattern. If several people run the plan, one block of rows per person. Import columns must match what the importer expects; check the import code if unsure.
- If the feature is an LLM conversation, add a "Suggested answers" list under D so testers give consistent inputs.
- Plain words, short bullets, no filler, no em dashes outside quoted copy.

## Step 4 — Show, then post

- Show the full plan in chat first. Wait for a go or edits.
- Post it as **one** ticket comment. Tweaks edit the same comment.
- Give the comment's link. If a PR exists, ask "Add the plan link to PR #NNNN?" and on yes run the `pr` skill in update mode to add `Post-deploy QA plan: <link>` after the change bullets.
- If the engineer says don't touch the ticket, give the text in chat only.

## Step 5 — While the plan is being run (optional)

- If asked to walk through it, one step per message; wait for "done" or results.
- With results: tick boxes and fill placeholders in the same comment. For a failure, add a short `Result:` line with what happened, its impact, and whether it's a bug in the change, a setup mistake, or a gap in the plan.
- When the profile's Workflow → Recall cards is on, once the plan is done, save one recall card on what prod actually showed (a surprise, a failure and its cause, or the case that mattered most): `python3 -I ~/.agent-harness/skills/recall/deck.py add --ticket <ticket> --source post-deploy --prompt "…" --answer "…"`.

## Rules

- Never run anything against prod.
- Never invent ids, copy or field names. Leave a `<placeholder>` and list it at the end of your message.
- One comment per plan.
