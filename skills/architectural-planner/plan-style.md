# Plan style

The default plan style. It was distilled from one engineer's real plans and works well as a starting point. To make plans read like yours, follow "Teach it your style" in the README: put 3-5 of your own plans in `profile/style/examples/` and a short `profile/style/plan-style.md` with your rules. When those exist, they win over this file.

## Pick the kind first

- **Technical plan** (a feature or change in the code): `examples/technical.md`.
  `### A. Summary` (Current state, Requirements) → `### B. Architecture & Design` (diagram, Key Observations) → `### C. Implementation` (by PR) → Tests → Go-live (when it rolls out to customers or users) → Known gaps / follow-ups.
- **Process plan** (a workflow people follow, broken into tickets): `examples/process.md`.
  Goal → What we currently do → Obvious gaps → Proposed flow → What we already have → Implementation (one ticket per step) → Open questions.
- **Comment plan** (one PR, posted on the ticket): `examples/comment.md`.
  Optional context → `Current behaviour of <pipeline>:` → `The ask:` → `The key finding is:` → `Pre-req (for setup):` → `Implementation:`.

## First line (full plan docs)

`**Status:** Draft` or `**Status:** Approved <YYYY-MM-DD>`, then `**Ticket:** <id and link>`. `/ship-ticket` reads both.

## Current state

- Numbered. Each item: **bold claim** - one line of detail (file, column or enum names in backticks).
- When the item is the reason for the work, add `<u>Problem:</u>` on the next line, naming who needs it: "Members want to edit a saved search instead of recreating it."

## Requirements

- What a user or the system observably does, not how the code does it.
- Split by surface with underlined labels when they differ: <u>Desktop</u>, <u>Mobile</u>, <u>Email</u>.
- Concrete examples inline: "Member saves 'mystery, under 300 pages' → gets one digest a week, not one per match".
- No-op cases are requirements: "Saving an unchanged search doesn't re-run matching."
- End with the constraints: "Nothing is hard-deleted. Existing searches keep working. No backfill."

## Key Observations

- Each decision is one bullet with a bold lead in "X, not Y:" or "Why X:" form, then one line of reasoning.
  - "**Soft delete, not hard delete:** keeps the history, and every reader already filters deleted rows."
  - "**Re-run through the normal path:** after an edit, matching goes through the same job as a new search, so there's no second code path."
- Reused pieces get a line: who else uses it and what this change does to them.
- Invariants get a line: the rule, who breaks it next, and where it's enforced.
- Background a reader needs goes in a nested `Context:` bullet or a small table.

## Rejected options

A table with only the problem that rules each one out:

| Option | Problem |
| --- | --- |
| Store filters as one JSON blob | Nothing can index or validate it, and every reader re-parses it |

The chosen option's row says why it works.

## Implementation

- One PR per end-to-end slice, matching the stack: `**PR 0. <name> (refactor)**`, `**PR 1. <what it unlocks>**`. A prep refactor is PR 0. Each slice runs migration through UI, never "backend PR" then "frontend PR".
- Each PR opens with `Unlocks:` (what someone can do once it merges) and `QA:` (the one end-to-end check), then its steps.
- Numbered sub-steps (`2.1`, `2.2`) when a PR has several parts. Each names the real class, method, endpoint or table.
- Function behaviour as bullets, not prose. This is the function contract:
  - guards: "Search must belong to the member"
  - no-ops: "Same filters → return as is (no re-run)"
  - transitions with →: "`status` → `PAUSED` when the member unsubscribes, else stays `ACTIVE`"
  - side effects: "Soft-deletes the old matches, then queues one matching job"
  - transaction boundaries: "save and soft-delete in one transaction, then queue the job"
- Show data shapes: migration SQL, enum and entity definitions, DTO fields, the request JSON. Never method bodies. A one-line before/after snippet is fine when the point is the line that changes.
- Gotchas inline where they bite: "(+ the auth allow-list entry, else 403)".
- Process plans: one numbered step per ticket, with the ticket link in parentheses and 1–3 sub-bullets of what it includes.

## Tests

`**Tests (in their respective PRs)**`, grouped under the existing test class, one scenario per line:
- `SavedSearchServiceTest`: unchanged filters don't re-run matching; a search from another member is rejected

## Go-live

Only when the change rolls out to customers or users. The spike's Go-live lines (switch, unit, next customer, test users, off switch), then the go-live checklist for each customer, in order:
1. Testers are marked as test users, or the customer still is a test account
2. Turn it on for the customer (targeting, per-customer setting)
3. Then the first real sends or invites

## Open questions and known gaps

- Open questions are numbered decisions with the options named: "What happens when a member deletes a list a saved search still uses: block it, or warn and drop the filter?"
- Known gaps / follow-ups: one bullet each, with the ticket if there is one.

## Diagrams

At most one, and only when control or data flow is the point. `flowchart LR` with real endpoint and method names. Credit someone else's diagram ("Sourced from: <name>").

## Voice and length

- Plain words, short bullets, code names in backticks, customer or user names where they explain the why.
- About one page for a 4-PR feature. No Overview, Risks matrix, Timeline, Success metrics or Glossary sections.
- No em dashes; use " - " or a colon.
