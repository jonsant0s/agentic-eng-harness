---
name: start-review
description: Review a teammate's PR the way the engineer does: pattern-first, low noise, every finding traced through real code before it's reported. Triages trivial fixes to a 3-line verdict; otherwise reports Context → Original ask → Before / After → Review order → Gaps between PR and ticket → Comments the engineer could leave (with snippets and how to spot them) → Deeper risks, judged against the profile's code-conventions doc. Terminal analysis only; never drafts or posts comments. Use for "/start-review <PR>", "review #1234", "lgtm right?".
---

# Start Review

Review someone else's PR: pattern-first, low noise, every point backed by code you actually read. The output is a verdict and findings the engineer turns into their own comments. Never draft, suggest or post review comments, and never approve or request changes.

Read the harness profile (`~/.agent-harness/profile/profile.md` → Code conventions).

## Step 1: Resolve the PR

The PR from the argument (number or URL), else the current branch's PR. Read its metadata, body and diff, and read files at the PR's head commit (fetch the head sha, then show `<sha>:<path>`; in zsh write `"${SHA}:path"` with braces, or the `:a` modifier mangles it). Ticket id from the branch or title; read the ticket and its comments.

## Step 2: Triage

**Straightforward fix** (small diff, one clear cause, obviously matches the ticket): confirm it addresses the ask, glance for one real problem, report in 3–5 lines with a verdict. Don't go digging for findings. "Nothing to add" is a valid, good review.

**Needs a real read:** everything else. Continue.

## Step 3: Review

Read before judging:
- the profile's code-conventions doc (the main lens), anti-patterns doc, and review rubric (only the triggers this diff fires)
- the callers, callees and siblings of every changed function, in the checkout and at PR head

### Trace the trigger (before judging correctness)

For every new or changed entry point (CI workflow trigger, endpoint, cron, batch job, event listener, a service method with new callers):
1. **Go one step up.** Open what fires it and read *its* trigger: the listened-to workflow's trigger, every caller of the method, what schedules the job. Write one sentence: "this fires when ___, which happens when ___". If you can't fill in the second blank, keep tracing.
2. **List every kind of input that arrives.** E.g. PR branch vs main, bot PRs, manual dispatch, partial reruns; tenants with the setting on vs off; prod vs dev data. Note which ones the author built and tested for, and which ones the PR body never mentions.
3. **Check fixed assumptions further down against each input.** Hard-coded branch names, constants, defaults, a missing filter (branch filter, tenant check, soft-delete rule), comments saying "always"/"only". A case where the assumption is false is a correctness lead; apply the verification rule below.

Also ask what the author's evidence didn't cover: one successful run proves the common case and says nothing about the cases next to it.

### System-level checks

Run these on every "needs a real read" review. When the diff mixes concurrency (coroutines, async annotations, executors, blocking bridges) with ORM reads or saves, check that first.
- **Upstream:** what calls the changed code, how often, and with how much data (one tenant vs all, a cron over every record).
- **Downstream:** what the change writes or triggers (emails, writes to other systems, other services) and who breaks if it now behaves differently.
- **Memory:** unbounded queries, load-everything calls, or collections built over every tenant or record with no paging.
- **ORM / DB:** entity state, flush/commit timing, lazy loading outside a session, N+1.
- **ORM session across async:** an entity loaded on one thread and read or saved on another ends up detached or stale.

Findings here usually land in the deeper risks tier.

What to look for, in priority order:
1. **Ticket gaps:** every requirement in the ticket (including "make sure X", "should be X") has code that satisfies it. Anything the PR doesn't do, or does differently, is a gap unless the PR body descopes it.
2. **Correctness:** a concrete input that produces a wrong result. Name the input and the result.
3. **Patterns:** deviations from the conventions doc in *new or changed* code (layering, error handling, where flags are read, query rules, test layout and test data, logic duplicated instead of shared). Old untouched code that differs is not a finding.
4. **Simplification:** two near-identical blocks that could be one, a rule re-implemented in a second place that can drift.

### Verification rule (non-negotiable)

Before a finding goes in the report, trace it and confirm:
- **It's reachable.** Find the actual caller or UI path that triggers it. If the control is hidden in that state, or every caller already guards it, drop it or mark it theoretical.
- **It's introduced or worsened by this PR.** Check the removed lines and the main branch. Pre-existing behaviour is "worth a follow-up ticket", never a blocker here.
- **The direction is right,** and the impact is stated: which way the failure goes (a flag flips true→false, an alert fires falsely vs stays silent) and how bad it is for whom.

A wrong finding costs more than a missed one. Output from automated reviewers is leads to verify, not results.

### Two tiers: comments the engineer would leave vs deeper risks

The engineer only posts what they can see and defend from the diff. Sort every verified finding into one of two tiers.

**Comments (the main output).** Spottable by a careful reader from the diff plus one hop (the changed function, its direct caller or callee). No prod data, no flags, no multi-file tracing needed to see it. Typical ones:
- **Repeated or redundant work.** The same lookup made twice in a row, or recomputed inside a loop when the value never changes, when the result could be passed in. Check overloads: a public wrapper that re-resolves something the caller already has, when an internal overload takes it as a parameter.
- **A name that only fits one case or hides what comes back.** If the name describes the rare branch and the common branch returns something else, flag it.
- **A name that breaks the neighbours' convention.** Compare it with sibling methods the same callers use (e.g. `matchingX(job)` next to `getMatchingY(job)`).
- Pattern deviations and ticket gaps also count here when they're visible from the diff.

For each one, give a **Spot it** line: the exact clue in the diff that gives it away (the two calls, the `if` branch, the neighbouring name), so the engineer can see it and own the comment.

**Deeper risks (secondary).** Anything that needed prod queries, flag or config knowledge, or more than one hop of tracing to confirm. Still verify and report them, but:
- in their own section after the comments, never mixed in
- lead with the impact, then at most 3 lines of cause in domain terms
- add **Verify it yourself**: the one line to read and the one or two read-only queries that confirm it
- add **Could live instead in**: the rollout or follow-up ticket where it can be tracked if it doesn't belong on the PR
- never count them toward the verdict unless they break something today

### Not a nitpicker

If the code makes sense and follows the patterns, don't invent feedback. Skip naming taste (a name that's merely not your favourite), comment wording, formatting, "could also add a test for X" when X is well covered, and style the linter owns. Naming that hides behaviour or breaks the neighbours' convention is not taste: it belongs in the comments tier. Cap nits at 3.

## Step 4: Report (in the terminal)

Omit a section only if it has nothing in it.

```
## #<num> <title>, by <author>

**Context of PR**
<2–3 lines: what the PR does and how, in plain words>

**Original ask (<ticket>)**
<2–3 lines: the problem and what done looks like>

**Before / After**
<visual diagram (see rules), then 1 line: the one step that changed and why it matters>

**Review order**
<1 line: the path to follow>

**<Flow name>**
1. [File](repo/relative/path/File) – <what to read in it, functions in call order with →, and anything to know first, e.g. "moved, not new">
2. ...

**Tests (to confirm behaviour)**
N. <test class → nested group, per test file>

If you only have time for three, read #x, #y and #z.

**Gaps between PR and ticket**
- <requirement> → <what the PR does instead / doesn't do>, `path:line`
(or: "None, the PR covers the ask.")

**Comments you could leave**
### 1. <severity>: <one-line issue>, `path:line`
**Impact:** <who or what it hurts and how badly>
**Spot it:** <the clue in the diff>
Current:
<the real snippet from PR head>
Suggested:
<the suggested shape, short>

**Deeper risks (verify before raising)**
### A. <one-line risk>, `path:line`
**Impact:** <who is hurt, how many, when it bites>
**Why:** <≤3 lines, domain terms>
**Verify it yourself:** <the line to read + the read-only query(s)>
**Could live instead in:** <rollout / follow-up ticket>

**Verdict**: Approve / Approve with comments / Request changes, plus one line why. Based on the comments tier unless a deeper risk breaks something today.
```

Rules for the report:
- **Before / After** is a visual diagram, never ASCII or a text block: render it with the session's diagram/visual tool (profile → Session tools). Two columns ("Before" left, "After" right), stacked boxes per side joined by arrows, the same number of steps on each side so rows line up; neutral boxes for plain steps, red for bad outcomes, green for good. Box title ≤5 words plus a ≤5-word subtitle, in product words (who acts, what happens, what they see). Trace the flow from the removed and added lines, not the PR body alone, and show only the path that changed. If no visual tool is available, skip the section and say so. Skip it for straightforward fixes.
- **Review order** lists every changed file once, entry point first: start each flow at what fires it and follow the calls down to helpers, repositories, then frontend, tests last. One bold heading per flow, numbered continuously across groups, each file a repo-relative link. Tiny files (one-line type or enum additions) go first when the rest depends on them, or share one line at the end of their group. Point at a finding's file when it has one. End with the three files that carry the change. Skip it for straightforward fixes.
- Every finding, in both tiers, opens with its **Impact** line before any mechanism.
- Comments come first and are the bulk of the report. If there are only deeper risks, say "Nothing to comment from the diff" and still list them.
- Every code point shows the real snippet from PR head, not paraphrase.
- Severity is in the heading wording ("blocker:", "worth fixing:", "nit:").
- Short lines, plain words: the snippet carries the detail, the prose says why.
- Refer to the author by handle; use they/them.

### Product-facing wording

Prose in the report, and in follow-up explanations in the same review ("explain #2"), describes behaviour the way product or support would say it, not the way the code says it. Code names belong only in snippets and `path:line` references.
- Say who is affected and what they see ("a user with no location on file isn't matched to remote jobs"), not the exception or method that causes it.
- Use the product's domain terms (profile → domain glossary), not internal identifiers or abbreviations.
- When a code term is unavoidable, name it once next to the plain description, then keep using the plain one.

## Rules

- Terminal analysis only. Never draft, suggest or post comments, and never approve or request changes on the engineer's behalf.
- Every finding states its impact.
