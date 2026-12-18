# How to replay a case

A replay is a dry run of the harness on a ticket the engineer already solved, from the commit before they started. It's the regression test for skill changes. `/run-evals` does this for you; this page is the brief it uses, and how to do one by hand.

## Pick a good case

- A ticket with a clear solution commit or PR, and ideally the engineer's own plan.
- Variety across the set: a bug, a backend feature, a frontend-heavy one, a stacked one, one where the harness got something wrong, one where it went smoothly.
- A ticket whose plan is one of the skill's examples can't test the planner (the answer is in the skill's own context). It's still fine for /ship-ticket and /pr.

## Brief for the isolated run

```
Dry-run the harness on <ticket> without the engineer in the loop, then stop. Nothing outward: no push, no PR, no ticket or doc writes, no commits.

Setup: in your own worktree, check out <base commit> and confirm `git log -1`.

Holdout until the comparison: <the case's holdout list>. Also: no `git log --all`, no other branches, no eval results folders, no other session transcripts.

Part 1: run the planner. Wherever it waits for the engineer, write down what you'd show, assume "looks right, take your picks", and continue. Skip publishing. Save each step's output.
Part 2: run /ship-ticket with that plan as the handoff. Same "yes" at gates, but skip repro, local QA, the post-deploy handoff, and stop /pr before it pushes. Build in the worktree, uncommitted; run only touched tests; run self-review; draft the PR title and body.
Part 3 (only now): read the solution and compare: files and layers, names, behaviour and edge cases, tests, PR text, and what the surfaced items and self-review caught or missed. Every finding states its impact.
```

## Leaks to watch for

- The checkout's own commit message can give away the real PR title: amend it to "wip" in the throwaway worktree first.
- Ticket comments often contain the plan and QA results.
- Skill examples or style files built from the case.
