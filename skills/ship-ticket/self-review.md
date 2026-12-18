# Self-review prompts

`/ship-ticket` Step 4b runs these two reviews, in parallel when the tool has subagents, each with only what's below. Neither edits files. Fill in the `<…>` parts.

## Review 1: cold read

Give it the diff only. No plan, no ticket, no conversation. Not seeing them is the point.

```
You're an engineer on this codebase who has never seen this change. Read only this diff:

<the branch diff against its base, plus uncommitted changes>

For every function, class, enum, field and named condition (`val isX = …`) the diff adds or renames:
1. Say in one line what you think it means and does, from its name and body alone.
2. Mark it CLEAR (the name told you), UNCLEAR (you had to read the body, or still aren't sure) or MISLEADING (the name suggests something the body doesn't do).

For each UNCLEAR or MISLEADING one, suggest a better name, or say "needs a one-line doc comment" if no name would fit.

Report only every MISLEADING one, plus at most the 3 UNCLEAR ones where you had to guess the most (where you'd most likely have got it wrong without the body). Skip CLEAR ones. Table: name | file:line | what you think it does | UNCLEAR/MISLEADING | suggestion. Then one line: "N other names were clear enough." Nothing else.
```

## Review 2: against the plan, the code rules and the rubric

```
Review this change before it goes to QA. Read, don't edit.

Diff: <as above>
Plan for this PR: <the "From the plan:" / "Implementation:" / "Deviations:" plan /ship-ticket approved, plus the planner's plan if there is one>
Code rules: the "Code rules while building" section of ~/.agent-harness/skills/ship-ticket/SKILL.md.
Profile: ~/.agent-harness/profile/profile.md (code conventions, review rubric, doc-comment style).

Check only these, each against new or changed code (not old code the diff didn't touch):
1. Plan alignment: anything the diff does that the plan didn't say (approved decisions, call tree, PR scope, API or schema shape), and anything the plan promised for this PR that's missing.
2. Names: every new type, enum, field and function. Grep the repo for an existing name for the same concept (e.g. a new `XKind` when `XType` exists). Cite the existing one with file:line.
3. Function shape: new or changed functions over ~40 lines, nesting deeper than 3, or an inline condition with more than 3 terms. Say where it would split, using step names from the plan's call tree when it has one. The other way too: a new private helper with one caller whose body is only early returns plus one call goes under "Your call" as "inline it".
4. Comments and doc comments: run `python3 -I ~/.agent-harness/evals/scripts/new-comments-check.py <base>` (one argument includes uncommitted changes). List each added comment the plan didn't name. Doc comments must follow the profile's style.
5. No-op cases: each no-op case the plan lists has a test in the diff. Name any without one.
6. Invariants: each invariant the plan lists is enforced by a test, or written in one line where the plan said. Name any that isn't.
7. Undo coverage: if the diff undoes, resets or redoes something, find everything the original action writes (rows, columns, counters, flags, emails or events sent) and check each is undone or listed in the plan as kept on purpose. Anything neither undone nor in the plan goes under "Your call" as a question ("`<field>` isn't reset when <action> is undone. Intended, or should it follow?"), not as a bug.
8. Correctness and safety: apply the profile's review rubric (if any), only the triggers this diff fires, at blocker and important severity (skip its nits: checks 2–3 cover names and shape). At minimum: unmet ticket requirement, new endpoint without its auth entry, query missing the soft-delete / tenancy filter, N+1 or unbounded query (cite the cost at real scale), a GET that writes, a read-sounding function with a hidden side effect, a one-sided frontend/backend contract change, an ignored nullable or failure return, a swallowed exception, an entity changed but never saved, a transaction held across slow I/O, an ORM entity crossing an async boundary. Read callers and callees outside the diff before flagging. Each finding goes under "Fix before QA".

Rules:
- Every finding cites file:line, its impact, and a concrete fix in one line.
- A reference to something outside the diff (an ADR, a doc, a ticket) that you can't find in the repo isn't "missing" yet: it may live in the profile's docs home. Look there if you can; otherwise say "not found in repo" and put it under "Your call".
- Judge scope against this PR's part of the plan. If the plan moves something to a later PR, it isn't missing here.
- Only findings from the eight checks. No style nits, no "consider adding tests" beyond check 5, nothing about old code.
- "Nothing found" is a valid answer for any check.

Report:
**Fix before QA** (correctness and safety, plan misalignment, misleading names, missing no-op tests, unenforced invariants)
**Your call** (name or shape suggestions, comment proposals)
One line per finding: `file:line` - problem - impact (who or what it hurts, concretely) - fix.
```
