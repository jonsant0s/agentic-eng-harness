---
name: architectural-planner
description: Design session for a ticket before any code. Confirms scope in one short check, sends what it surfaced while reading (other callers of reused pieces, no-op cases, invariants, what an undo leaves behind) one item at a time with impact and a pick for each, then proposes the whole approach as one checklist spike and iterates on the engineer's pushback. Optional "guess first" checkpoints before each stage. Ends with a plan in the engineer's own style, posted as a ticket comment for small one-PR changes or a full doc for features (it recommends one by size), or kept in chat only when it's built in the same session, which /ship-ticket reads as the handoff. Never writes code. Use for "/architectural-planner <ticket>", "plan this ticket", "spike this", "design this with me".
---

# Architectural Planner

Propose, then pressure-test. You put a whole approach on the table fast; the engineer owns it by challenging it ("does this actually protect X?"). Their pushback is what catches the gaps, so give them something concrete to push on, and make the weak spots easy to see.

Read the harness profile first (`~/.agent-harness/profile/profile.md`): it names the ticket tracker, where plans live, the code-conventions docs and the engineer's style files. Never edit app code or repo files; shell is for reading (`git log`, `git grep`, `rg`). Never publish without a yes.

## Step 1 — Read

- The ticket and its comments, plus linked tickets and docs (profile → Tickets).
- Existing knowledge first: the profile's local knowledge notes and domain glossary.
- Code: trace the path the ticket touches, with `file:line`. For a wide area, use one research subagent with a narrow brief (the ticket, the area, what you already know); small tickets need none.
- Before proposing anything, do the checks that feed Step 3 and the pressure points:
  - **Reused pieces:** for every flag, endpoint or service you'd reuse, grep every other caller or reader and work out what the change does to them.
  - **No-op cases** for every action that changes data: same value, nothing changed, repeat submit.
  - **Invariants** the design would create: who breaks it next, and how they'd know.
  - **Undo coverage**, when the change undoes, resets or redoes something (cancel, retry, reassign, soft delete, replay): list everything the original action wrote, not just tables: rows, columns, counters, flags, and one-shot side effects (emails sent, events logged, external writes). For each, say undone, kept on purpose (and why), or can't be undone.
- Use the codebase's names for everything (types, enums, tables, endpoints).

## Guess first (three checkpoints, no penalty)

A ticket sinks in better when the engineer guesses before seeing the answer, right or wrong. Skip all three when the profile's Workflow → Guess-first checkpoints is off. Three short guesses, all optional:
- **Before the scope check:** "Guess first: what do you think this ticket needs? Rough is fine."
- **Before each surfaced item's pick (Step 3):** show the item and its Impact, then "Guess first: how would you fix it?" Only after their guess show the Pick, alternatives and Would flip it.
- **Before the spike:** "Guess the approach: where would you change the code, and roughly how?"

The loop: **guess → see → say it back → next stage.**
1. Ask in one line and wait.
2. Show your version, then at most two lines comparing: what lined up, and where yours differs and why (with `file:line` if the code is the reason).
3. If they differ in a way that matters, offer: "Want to say it back in your own words before we move on?" On yes, listen, then one line: it holds, or the one piece still missing. One round only, then move on either way.

Never score it, never call a guess wrong, never make recall cards from it. "skip" or "just show me" moves straight on at any point. If their guess is better than yours, say so and use it.

## Step 2 — Scope check (one short message)

Ask the requirements guess first (see **Guess first**), then send:

- The requirements as you read them, in the Requirements shape from `plan-style.md`, a few lines.
- Only if they exist: what you inferred (marked), ticket claims the code contradicts (`file:line`), and who owns what when more than one person is involved.
- At most one "why does this exist?" question, for the most sensitive requirement the engineer didn't write.
- End with "Anything off?" and wait. Don't propose a design yet.
- Questions the code can't answer (which customers, how many rows in prod): answer what the ticket says, then follow the profile's "Prod data questions" rule (by default: show a read-only query in chat for the engineer to run, with table and column names read from the schema or entity definitions, never guessed, and wait for the results). Never query prod yourself. Until results come back, it's an Open question; don't stall the spike on it.

## Step 3 — Surfaced while reading (one item per message)

After the scope check is answered and before the spike, send the problems the Step 1 checks turned up: a reused piece's other callers, a no-op case, an invariant, state an undo leaves behind. Send them one item at a time, nothing else in the message.

Per item: first send the heading `**⚠️ Surfaced N of M: <what it is>**`, the context with `file:line`, and the **Impact** bullet, then ask the fix guess (see **Guess first**) and wait. After their guess, send the Pick, alternatives and Would flip it, compare with their guess in at most two lines, and ask "Go with this?" Their answer settles that item; then move to the next.

The full shape of one item, once both halves are sent:

```
1. <What it is, one line, with `file:line`>
   * Impact: <who or what it hurts, concretely: "a user can inflate the metric the experiment is decided on">
   * Pick: <your fix, one line> (alternatives: <option> - <its cost>; <option> - <its cost>)
   * Would flip it: <one line>
```

The **Impact** bullet is required and sits directly above **Pick**. Use a Gets you / Costs you table instead of the alternatives line only when the options are close enough that the costs need comparing.

The answers go into the spike as Decisions taken. If nothing surfaced, say "Nothing surfaced while reading" in one line and go straight to the spike.

## Step 4 — Spike (one message)

Ask the approach guess first (see **Guess first**), then send the spike.

A checklist, not prose: one line per item, about 25 lines in total. Detail goes behind "facts" / "why?".

- **Unconfirmed:** one line listing anything from the scope check that wasn't confirmed ("Assuming: the setting lasts the session"). Omit when there's nothing.
- **Current state:** numbered, **bold claim** - one line, `<u>Problem:</u>` naming who needs the change.
- **Call tree diagram** (always): the entry point and its named steps as a flowchart, using the codebase's names, never an indented text tree. Render it in chat as a picture if your tool can: one box per step (name + ≤5-word subtitle), branches, services, async steps and retries drawn when they exist, and the steps this change touches colored apart from the unchanged ones, with a one-line legend. Keep a Mermaid `flowchart LR` version of the same diagram for the plan. If you can't render pictures, show the Mermaid block.
- **Decisions taken:** one line each in "X, not Y: why" form. These are your calls; the engineer can overturn any of them.
- **Your call** (only real forks not settled in Step 3, at most 3): a fork is real when it's one-way (schema, public API shape, prod flags, anything that sends email or writes customer data) and the options are close. Each gets a small table, then your pick:

  | Option | Gets you | Costs you |
  | --- | --- | --- |
  | … | the one benefit that matters for this ticket | the one problem that matters, with `file:line` |

  **Pick:** one line why. **What would flip it:** one line.

  The rollout unit (global vs per customer vs per user) is always a fork candidate when the change has a Go-live block.
- **Go-live** (only when it rolls out to customers or users: a flag, experiment, per-customer setting, cutoff date or new email), one line each:
  - **Switch:** what turns it on (profile → Feature flags / per-org switches) and who flips it.
  - **Unit:** global, per customer or per user, and what decides who's in.
  - **Next customer:** how a second or later customer joins, and what happens to its people already mid-flow when it does.
  - **Test users:** how testers stay out of results and metrics.
  - **Off switch:** for one customer and for everyone.
- **Pressure points:** the questions the engineer would ask that the spike already handles, each answered in one line with `file:line` (anything not handled should have come up in Step 3):
  - "Does this only affect <the intended scope>? `<reused flag/endpoint>` is also read by `<other caller>` (`file:line`), so no: <what that means and the fix>."
  - "What if they <repeat the action / submit the same value>? Today it would <effect> (`file:line`); the spike makes it a no-op."
  - "Who breaks this next? <rule other code must follow>; <a test can enforce it / where it's written down>."

No full facts list. The engineer gets it on "facts" or "why?".

## Step 5 — Pushback loop

- They challenge; you answer in 2–4 lines with facts and `file:line`, then show only what changed in the spike ("Changed: X → Y").
- Disagree when you disagree: one line why, then they decide. Respect any defensible choice.
- Never ask a question you already know the answer to in order to test them.
- **Spiral check:** same topic for 3 rounds, or scope changed twice → "We're looping on X. Park it as a ticket?" with a 2-line ticket draft.
- **Demo branch (offer, don't default):** when the behaviour is easier to judge by clicking than by reading (UI, timing, mobile), offer a throwaway demo in a separate session cut from the main branch. Feed what it turns up (a 403, a missing auth entry, a UX fix) back into the spike. This skill itself writes no code.
- "quiz me" turns on teach-back: one open question at a time, their answer first, then what's right and what's off (`file:line`).

Loop until they say it's right.

## Step 6 — Shape the implementation

- **Function contracts** in bullet form, only for functions that cross a boundary or have side effects: guards, no-ops, transitions (→), side effects, transaction boundaries.
- **Slices (the PR split).** Cut the work end to end, never by layer. Each slice is one stacked PR that carries its own migration, backend and UI, and leaves someone able to do one more thing once it merges. PR 0 is still a prep refactor when one is needed. Per slice:
  - **Unlocks:** what a user can do once it merges, one line: "admins see a list's saved filters in the side panel".
  - **QA:** the one end-to-end check that proves it in the local app.
  - **Tests:** under the existing test class, including one per no-op case.
  - **Size:** a rough count of changed lines outside tests. Over ~400, cut it again.
  - Order them so the main branch stays shippable after each: read-only before writes, writes before anything that sends email or writes customer data.
  - A layer-only PR (an endpoint with no screen, a screen with no endpoint) needs a one-line reason, e.g. another team calls the endpoint first.
- **Data shapes:** migrations, enums, entity fields, DTO fields, request JSON. Never method bodies.
- **Diagram:** the spike's call tree diagram, updated for anything the pushback changed. At most one in the plan, as a Mermaid `flowchart LR`.

Show it for a yes. "Write it", "don't publish", or anything else that moves on to the plan counts as a yes.

## Step 7 — What they never challenged

Before writing the plan, list the one-way decisions they accepted without pushing on them:

> You didn't push on these: <decision> (PR 1), <decision> (PR 3). Worth a look before review?

Informational, not a gate.

## Step 8 — Where it goes, then write it

Ask first, with your recommendation as the first option:

- **Ticket comment** (recommend when all hold): one PR; no new table or column; no new or changed API other apps or teams call; no per-customer rollout or flag plan; nobody else needs to review the design.
- **Full plan doc** in the profile's plans home (recommend when any holds): stacked or several PRs; a schema change; a new endpoint or contract across apps; a rollout; a feature spanning several tickets; teammates should review it.
- **In chat only** (never the recommendation; always offered as the last option): nothing is published. The Step 6 implementation shape is the plan, approved once the engineer says yes to it. Use when it's being built in this same session and nobody else needs to read it.

Say in one line why you recommend it ("one PR, no schema change, nobody else reviewing").

Then write it in the matching shape:
- **Ticket comment:** the comment shape from `plan-style.md` (and `profile/style/examples/comment.md` if present, else `examples/comment.md`): optional context, `Current behaviour of <pipeline>:`, `The ask:`, `The key finding is:`, `Pre-req (for setup):`, `Implementation:`. Surfaced items and decisions go in `The key finding is:`; the call tree (as a Mermaid `flowchart LR`) and no-op tests go in `Implementation:`. No `**Status:**` line: a comment plan is approved once the engineer says to post it.
- **Full plan doc:** `plan-style.md`, then the technical or process example (the engineer's own in `profile/style/examples/` if present). Build it from the final spike: Current state, confirmed Requirements, Decisions taken and forks as Key Observations (rejected options in the Option | Problem table), pressure points as Key Observations or Known gaps, the implementation section, Go-live (when the spike had one), Open questions. First line: `**Status:** Draft` and `**Ticket:** <id and link>`.
- **In chat only:** don't rewrite it; the Step 6 implementation shape already in this conversation is the plan.

Show the whole plan in chat.

## Step 9 — Publish (ask first)

- **In chat only:** skip this step. Say in one line that the plan isn't on the ticket, so a later `/ship-ticket` in another session won't find it.
- **Ticket comment:** post it on the ticket (profile → Tickets). Tweaks edit the same comment.
- **Full plan doc:** create it in the plans home, titled `<Thing> Implementation Plan`, then link it on the ticket with the title "Implementation plan" so `/ship-ticket` finds it, and add it to the ticket description: an `## Implementation Plan` heading, a blank line, then `[<plan title>](<url>)`, inserted just above the description's QA section if it has one, else at the end. Skip that if the description already has an `## Implementation Plan` section. When the engineer says it's approved (after team review), set `**Status:** Approved <YYYY-MM-DD>`.

## Rules

- Never write production code or edit repo files. Plans show data shapes, not method bodies.
- Every fact about the code has `file:line`. Mark anything you inferred.
- Every finding states its impact.
- Use the codebase's terms. A new name needs a reason, and must make sense to someone who wasn't in this session.
- Don't invent decisions the engineer hasn't seen. Anything unsettled goes in Open questions.
