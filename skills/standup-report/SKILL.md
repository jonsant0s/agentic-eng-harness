---
name: standup-report
description: Draft a Yesterday/Today standup update from the day's commits, PRs (authored, merged, reviewed) and ticket activity, in the engineer's format. Read-only. Use for "/standup-report", "what did I do today", "standup notes".
---

# Standup report

A short, paste-ready list of what got done. Read-only: never commits, comments or posts.

Read the harness profile (`~/.agent-harness/profile/profile.md`: repo, code host login, ticket tracker) and the format in `profile/style/standup.md` if it exists, else the default below.

## Step 1: Pick the day

Default to today. If the args name a day ("yesterday", "friday", a date), use that. Every query below is scoped to that one day.

## Step 2: Gather

- **Commits:** the engineer's commits that day across branches.
- **Own PRs:** PRs they authored, updated that day. Count one as merged only if it merged that day.
- **Reviews:** PRs they reviewed that day (not their own), keeping only ones with a review submitted that day.
- **Tickets:** their tickets completed or created that day. An update alone doesn't count; bots and merges update tickets too.

## Step 3: Write it

Default format:

```
**Yesterday:**

- <operational / customer config work first, one plain line>
- Merged and QA'd:
  - <plain-English description> (<ticket>)
- Wrote a draft plan for <thing> (<ticket>)
- Reviewed PRs

**Today:**

- <one or two bullets from open tickets>
```

- The header says **Yesterday:** when it's posted the next morning.
- Merged tickets go under one "Merged and QA'd" bullet, one sub-bullet each.
- Leave out no-ticket PRs, demo branches and small cleanups unless asked.
- Reviews become one "Reviewed PRs" line, no numbers or authors.
- New tickets with no code yet usually mean planning work: "Wrote a draft plan for …".
- Output only the list. No questions, caveats or options.

## Step 4: Edit

Apply each edit and reprint the whole list each time, so the final version is easy to copy.
