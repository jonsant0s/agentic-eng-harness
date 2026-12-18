# PR style (default)

A short, plain default. To make PRs read like yours, write `profile/style/pr-style.md` (see "Teach it your style" in the README); it replaces this file. Either way, read 2–3 of the engineer's latest PRs first and match them, but the rules here (or theirs) win over anything a recent PR got wrong (headers, em dashes, footer).

## Title

Says what the change does. Never the ticket title as-is. Follow the profile's title pattern, e.g.:
- Single PR: `ABC-123 Saved searches skip members who opted out`
- Stacked: `ABC-123 Saved Searches PR 2/3: Matching job`. The part names what the slice unlocks ("Read-only audience tab"), never a layer ("Backend", "Frontend"). A prep PR is `PR 0/M` or `Pre:`.
- Follow-up: `ABC-123 Saved Searches - Wider filter panel on small screens`

## Body

Use the profile's PR template headers exactly. Inside them:

```
<Template's description header>

<Only when the ticket has an implementation plan (from the pr skill):>
### Implementation Plan

[<plan title>](<plan url>)

<Summary: one or two plain sentences saying what changed and what people see now.>

<One small sketch in a fenced block, 3 to 6 lines: a `diff` of the file tree or call tree, or a component tree.>

<Stacked only: "Part N/M, stacked on #NNNN." The direct parent PR only. Add what lands later in the same line: "Editing comes in 3/3.">
<Split only: the profile's required coverage line, exactly as written there>

<Post-deploy QA plan: <link>, added later by /post-deploy-qa>

## Evidence

- **Before:** <one line: what was wrong or missing>
  **After:** <one line: test or QA result; leave empty when screenshots follow>

### <situation>

## Merge Danger

**Door:** <two-way or one-way>. <one sentence: how to undo it, migration or not>

**Blast Radius:** <one line: who or what it can affect>

<Template's checklist header and lines, unchanged>
```

- Each section is a sentence or two; the sketch 3 to 6 lines.
- Plain English first, mechanism after. Say "an admin can delete an item without SQL", not "`applyConfig` takes `deleted_item_ids`". Code names can follow, in backticks.
- Evidence states only what was actually tested or seen. Never claim a test you didn't see pass.
- One `### <situation>` header per screenshot (e.g. `### Desktop`, `### Mobile - Before`), under Evidence as the After, only when something visible changed. The pr skill fills them in.
- A small table only when several cases differ.
- Code names in backticks.

## Voice

- Straight to the point. Say what it does, not how hard it was.
- Casual, first person is fine.
- Follow-ups name what came first: "Follow-up to #NNNN."

## Don't

- No "Summary", "Testing", "Risks" or "Files changed" sections unless the template has them.
- No test counts, no file-by-file lists, no diagrams beyond the one small sketch, no implementation walkthroughs.
- No em dashes (except inside a profile-required line that has one). No filler ("This PR introduces…", "comprehensive", "robust").
- No tool attribution footer.
- Don't edit the checklist wording.
