---
name: ship-ticket
description: Take a ticket to a draft PR in gated steps. Reads the /architectural-planner plan on the ticket when there is one (then skips re-clarifying and re-planning the design), otherwise confirms the requirements briefly; offers /repro for bug or assumption tickets; plans and builds it itself (its own plan gate, layer-by-layer build, targeted tests); runs a from-memory reconstruct check, self-reviews the diff; asks one question before /local-qa and the draft PR via /pr; hands /post-deploy-qa off to a new session. Use for "/ship-ticket <ticket>" or starting a ticket end to end.
---

# Ship ticket

Ticket (+ plan handoff) → requirements check (+ "repro first?") → (repro) → **plan approval** → build → reconstruct (from memory) → self-review → **local QA + draft PR?** → each publish previewed → hand off `/post-deploy-qa` to a new session → the engineer merges.

Three gates: the requirements check (skipped when the planner's plan covers it), plan approval, and one local-QA-and-PR question. Repro and Check-in 2 run only when asked. Optional steps follow the profile's **Workflow** switches (a missing switch counts as on): a step switched off is skipped without mentioning it. The reconstruct step runs whenever its switch is on (any question in it can be skipped). The gates are never switched off. Never commit, branch, push, or open a PR without an explicit yes that names it, and never merge.

Read the harness profile first (`~/.agent-harness/profile/profile.md`). Every tool, command, path and convention below that says "profile →" comes from it.

## Step 1 — Read and classify

Ticket from args, else from the branch (profile → Tickets). Read it with its comments and linked tickets.

Classify in one line each:
- **Type:** bug (something works wrong today) / assumption (the ticket claims current behaviour, e.g. "X currently sends Y", "nobody hits this path") / feature (net new, nothing to prove).
- **Ambiguity:** anything with more than one reading: expected behaviour, scope, who's affected, which surface.

Check claims against the code before trusting them (grep + read, cite `file:line`). A wrong claim in the ticket is the thing to surface first.

### Handoff from /architectural-planner

Look for the plan before anything else:
- If this conversation already holds it (from `/plan-and-ship`), use that and skip the lookup and the "changed since" check.
- A link on the ticket titled "Implementation plan" (profile → Plans and docs): read it.
- Else a ticket comment in the comment-plan shape (`The ask:` … `Implementation:`). A comment plan counts as Approved.
- Else a ticket comment whose first line starts with `**Status:**`.
- Else the parent ticket's links, for a ticket split out of a bigger plan.
- Else, for plans written before the planner existed: search the plans home for the ticket id and title. If a page looks like the plan, ask "Is this the plan for this ticket?" before using it; it has no `**Status:**` line, so treat it as approved only if the engineer says so.

If there's one, check it and report in a few lines:
- **Ticket:** its `**Ticket:**` line matches this ticket (or names its parent). If not, stop and ask.
- **Status:** `Approved <date>` or `Draft`. Draft → say so and ask whether to build from it anyway.
- **Changed since:** if the ticket was updated after the plan's date, re-read it and list anything that isn't in the plan's Requirements. Don't re-ask what the plan already settled.
- **This PR:** for a plan split into PRs, which one this branch is (from the branch name or title; ask if unclear).
- **Open questions** from the plan that affect this PR: list them. They get answered before Step 4, not guessed.

Don't invent decisions the plan doesn't make. A gap in the plan is an Open question.

No plan → the light path: Step 2 and Check-in 1 as below, and Step 4 plans from scratch.

## Step 2 — Clarify (only if ambiguous)

**With a plan:** skip this step. The plan's Requirements are the confirmed ones; only what Step 1 flagged as changed or open gets asked.

If anything in Step 1 is ambiguous, ask (max 4 questions, recommended option first). Don't repro or plan on a guess. If nothing is ambiguous, say so in one line and move on.

## Check-in 1 — The ask

**With a plan:** skip it. The engineer designed this in the planner session.

**Without a plan:** if Workflow → Guess-first checkpoints is on, first ask "Guess first: what do you think this ticket needs? Rough is fine." (optional, no penalty, "skip" moves on; same rules as the planner's **Guess first**: guess → see → say it back, never scored). Then keep it short: give the requirements as you read them in a few lines, plus anything inferred or contradicted by the code (`file:line`), and ask "Anything off?". At most one "why" question, on the most sensitive requirement the engineer didn't write.

**Bug or assumption ticket** (when Workflow → Repro offer is on): end this message (or, with a plan, the Step 1 handoff report) with "Repro first? (recommended)", so one reply answers both. No separate repro gate.

Longer form, only when the engineer asks for it: explain the ticket in 3–5 plain lines (who's affected, what happens today, what should happen), then one open question in plain chat, e.g. "In your own words: who's affected today, and what should they get instead?" If the ticket or a linked plan sets behaviour they didn't write, add one "why" question on the most sensitive requirement ("Why does the ticket want <requirement>? What would a user experience if we got it wrong?"). See **How check-ins work**.

## Step 3 — Repro (only for bug / assumption)

- If they said yes to "Repro first?", run the `repro` skill with the ticket and show the result and root cause.
- **Check-in 2 (only on "quiz me"):** before showing the result, ask what they think should happen for the seeded case, then compare against their answer.
- **Not reproduced / assumption false** → stop and report. Ask whether to close, rescope, or continue anyway. Don't build a fix for a bug that isn't there.
- **Reproduced** → keep the seed + cleanup files; they're the regression check after the fix.
- Feature → skip, say "No repro: feature."

## Step 4 — Plan

`/ship-ticket` plans and builds itself; it doesn't hand the work to another implementation skill.

**Context.** Use what Steps 1–3 learned (classification, answers, repro root cause and seed files). Without a planner plan, trace the code path yourself, with `file:line`; use one research subagent with a narrow brief only for a wide area.

**With a plan from the planner,** the plan is the design. Turn this PR's part of it into steps:
- `From the plan:` the PR it covers, and the decisions and call tree that apply, quoted, not rewritten.
- `Implementation:` files in build order (Step 4a) for this PR, with the no-op tests and invariants the plan lists.
- `Deviations:` "none", or each place the code disagrees with the plan.

Skip the research below when the plan already covers it; re-check only what changed since the plan's date.

**Without a plan,** if Workflow → Guess-first checkpoints is on, first ask "Guess the approach: where would you change the code, and roughly how?" (optional, no penalty; same guess → see → say it back loop as the planner's **Guess first**, never a score). Then write it in the comment-plan shape: optional `Context`, `Current behaviour of <pipeline>:`, `The ask:`, `The key finding is:`, `Pre-req (for setup):`, `Implementation:`, a few short lines each. Risks or a file list only if they change the decision. It must cover:
- **Reused pieces:** for every flag, endpoint or service the plan reuses, grep every other caller or reader and put one line per piece in `The key finding is:`: who else uses it and what this change does to them (e.g. turning a shared flag on for some customers also turns on every other feature that reads it; a side effect added to a shared endpoint fires for every page that calls it).
- **Call tree diagram** for the main flow in `Implementation:`: the entry point and its named steps as a flowchart, never an indented text tree. Render it in chat as a picture if your tool can, with the steps this change touches colored apart from the unchanged ones, and put the same flow in the written plan as a Mermaid `flowchart LR`.
- **No-op cases:** for every action that changes data, the no-op cases (same value, nothing changed, repeat submit, and a caller the action doesn't apply to: other group, not eligible, already done), what each should do, and a named test for each.
- **Invariants:** when the change adds a rule other code must follow, name it, answer "who breaks this next and how would they know?", and say where it's enforced: a test if one can check it, else one line where the next person will look (on the entity, or in the area's agent instructions file).
- **Undo coverage:** when the change undoes, resets or redoes something (cancel, retry, reassign, soft delete, replay), list everything the original action wrote: rows, columns, counters, flags, and one-shot side effects (emails, events, external writes). Mark each undone, kept on purpose (why), or can't be undone.

**Either way:**
- **New files:** check each against the profile's new-file rule. Prefer extending an existing service or test file; give a one-line reason for each new one you keep.
- **Too big:** over ~400 changed lines outside tests, or more than one thing a user could use on its own → propose end-to-end slices before planning further, in the planner's shape (`Unlocks:`, `QA:`, size per slice; never a backend PR then a frontend PR). With a planner plan, its slices are the split. The plan gate approves the slice list and the first slice's steps.

**Gate: "Approve this plan?"** Wait for a yes. Never edit code before it.

On yes, set the ticket to its in-progress state (profile → Tickets), if it has one.

## Step 4a — Build

Build in the profile's layer order (e.g. migration → entity → repository → service → controller → frontend → tests), compiling after each layer so nothing gets built on broken code. Apply the profile's code conventions as you go, in particular:
- migrations are schema only; backfills go where the profile says, never in the migration
- every query follows the profile's soft-delete / tenancy rules
- business logic lives in services; controllers stay thin; separate request/response DTOs per endpoint, optional fields with defaults
- a new endpoint gets its auth entry (profile → auth rule)
- frontend types are named and shaped exactly like the backend DTOs
- tests go in the existing test file for the class, grouped per method; a new test file only when none exists; test data from the profile's fixtures

Format after edits (profile → Format). Skip the static analysis the profile says to skip unless asked.

Run only the tests for the classes you touched (profile → one unit / one integration test class). Record what passed and failed. A failure you can show is pre-existing on the main branch is reported as that, not fixed here.

**Deviation rule (with or without a plan):** if building turns up something that would change an approved decision, the PR split, a public API or schema shape, or the scope, stop and ask. Show the plan's line, what you found (`file:line`), and the change you'd make. Small implementation details (a private helper's name, file order) stay yours.

Keep the change minimal; if it grows, stop and say why before adding more.

**Build only the current slice.** Work that belongs to a later slice waits for it; if this slice can't work without it, that's a deviation (ask). Past ~400 changed lines outside tests, stop and propose cutting the slice again.

Code rules while building:
- **Function shape:** the entry point orchestrates named steps; each step does one thing. No deep nesting: return early, and name a complex condition (`val isSameValue = …`) instead of inlining it. Don't extract a helper only to shorten a function, and don't add speculative parameters or abstractions.
- **Names:** reuse the codebase's terms. Before naming a new type, enum, field or function, grep for an existing one for the same concept (`ItemType`, not a new `ItemKind`). A name must make sense to someone who wasn't in this session; if it needs the session to explain it, rename it.
- **Comments and doc comments:** none unless the approved plan names them or the engineer asks. They pick what gets documented. If something seems worth a comment (a hidden invariant, a name the reader might misread), propose it in the report; don't add it.
- **Doc comment shape**, when one is wanted: the profile's style (default: a 1–2 line description, then params and return, nothing else; no prose about throws or edge cases, no ticket numbers). No `// Step N:` comments inside bodies; split the function instead.
- Bug fixes: rerun the repro seed on the fix and show it now passes.

**Build report** (short, then straight to Step 4a.1): 3–5 bullets of what changed, the tests run with pass/fail, deviations ("none" or each one), and one line per acceptance criterion from the ticket (and per requirement in the plan, if any):

```
- [x] <criterion, short> - <evidence: test name or file:line>
- [ ] <criterion, short> - not met: <why, and its impact>
```

An unmet criterion is either built now or raised before Step 4b. Never left silent.

**Knowledge notes:** if the profile has a local knowledge folder, add 2–4 lines (gotchas, decisions, where things live) to the matching file; prefer an existing file over a new one.

## Step 4a.1 — Reconstruct (from memory)

Skip this step when Workflow → Reconstruct step is off. Otherwise, right after the build report, before self-review: read `~/.agent-harness/skills/reconstruct/SKILL.md` and follow it with this ticket's diff and approved plan. Four questions (the flow, one "why X, not Y", one "what happens when", one "who breaks this next"), scored for correctness and clarity, and 3–6 cards saved to the recall deck. It never blocks the ship: a real bug the engineer spots while explaining goes into self-review.

## Step 4b — Self-review

After the build and the reconstruct step, before any QA, run the two reviews in `self-review.md` (in parallel if your tool has subagents, else one after the other): a **cold read** that gets only the diff, and a **review** against the plan, the code rules and the profile's review rubric. Neither edits anything.

Small diffs skip the cold read: under 30 added or changed lines outside test files (count with `git diff --numstat <base>`, excluding test paths), and no new type, enum or public function. Run the review alone, and say "cold read skipped: small diff".

Merge their findings into one short report:
- **Fix before QA:** correctness and safety (check 8), plan misalignment, MISLEADING names, missing no-op tests, unenforced invariants.
- **Your call:** UNCLEAR names, function-shape splits, proposed comments or doc comments.

One line each: `file:line` - problem - impact - fix. Then ask which to fix. Fix only what the engineer picks; comments get added only on a yes. Re-run the review once after fixes if anything in "Fix before QA" changed.

## Step 5 — Gate: QA and PR (one question)

First, after self-review fixes, run the **full unit suite** plus the touched integration tests (profile → Build and test). What the profile leaves to CI stays with CI. A failure outside the touched classes means the change broke something shared: fix it, or report it with its impact before asking. A failure that's also red on the main branch is reported as pre-existing.

Then show a short summary (what changed, tests with results, self-review fixes, acceptance criteria) and ask once:

> Next: local QA → draft PR. Go for both, or skip either?

When Workflow → Local QA is off, ask "Next: draft PR?" instead and skip step 1 below.

Then run what they said yes to, in order:
1. **`local-qa`.** If any case fails, stop here and report. Don't go on to the PR.
2. **`pr`.** It owns the title, body, draft, push, stacking and ticket link.

**Next slice.** After a slice's draft PR, ask "Cut `<branch>-<next-slice>` from this branch for slice N+1?" On yes, branch from the current slice's branch and go back to Step 4a with that slice's steps (its plan gate is already passed). A fix to an earlier slice goes on that slice's branch and is merged forward into the later ones, never rebased.

The yes covers running the skills, not what they publish: each one still shows its QA results (written into the ticket's linked QA plan when there is one, else a ticket comment) or PR body and asks before posting.

**The post-deploy QA plan runs in its own session, not here.** When Workflow → Post-deploy QA handoff is off, skip this and leave the line out of the wrap. Don't run `post-deploy-qa` from `/ship-ticket`. In the wrap, give the line to paste into a new session:

> `/post-deploy-qa <ticket>` (PR #NNNN, branch `<branch>`, local QA comment: <link>)

That session adds the plan's link to the PR body itself once the plan is posted.

## Step 6 — Wrap

Before the wrap, re-read the knowledge-note lines this session wrote and rewrite any that a later change in the session replaced (a redesign, a rename, a reviewer's fix).

**Recall card** (when Workflow → Recall cards is on): if anything changed after the reconstruct step (a deviation, a self-review fix that changed behaviour), save one card for it with `python3 -I ~/.agent-harness/skills/recall/deck.py add --ticket <ticket> --source ship --prompt "…" --answer "…"`.

Terse: what shipped, what's left, state left behind (branches, servers, seeded data, undo SQL), and the `/post-deploy-qa` line to paste into a new session (if that handoff is on). Then any "worth clarifying with <person>" points from the check-ins that are still open.

## Push back (always on)

Challenge things before they become a thing. Better heard early than spiralled on later.

- **Requirements, not just code.** The engineer owns the feature, including requirements someone else wrote. For every requirement, they should be able to say *why* it exists and *what goes wrong for the user if it's wrong*. Flag any they can't, and any that are sensitive (what a user is asked or told, thresholds that change what a person sees, privacy, data other people see). Those get challenged with the ticket author before building, even when the author is senior.
- **Before planning:** one short "challenge" block, only if there's something real: a separate problem folded in ("this is its own ticket", and offer to write it), a simpler version that meets the ask, or a wrong premise (`file:line`).
- **Spiral check:** same topic 3+ rounds, or scope changed twice → "We're looping on X. Park it as a ticket and ship the rest?" with a 2-line ticket draft.
- **Disagree when you disagree**, including with the engineer's suggestions and reviewers'. One line why, then they decide.
- Keep it light. One challenge, not a lecture.

## How check-ins work

The point is to build understanding, not to grade.
- One open question per check-in, in plain chat. No multiple choice: the options give the answer away.
- Wait for the answer. Don't answer it yourself or move on.
- Reply in short parts: what's right, what's off (with `file:line`), then for a real gap, "worth clarifying with <person>: <question>". Point to the next step; don't grade.
- For a real gap, one follow-up on just that gap, then move on. Never more than two rounds. "skip" moves on immediately, no comment.
- Mix in "why" and "what if" follow-ups ("why does that check have to come first?", "what breaks if the feature is turned off after assignment?") rather than only "describe".

## Rules

- A yes covers exactly what the question named. "Yes, QA only" is not a yes to the PR; a yes to the PR is not a yes to merge or mark it ready.
- Every finding states its impact.
- Branch names follow the profile.
- Match surrounding code style. Code rules are in Step 4a.
- Report in short fragments, not essays.
