# Golden case format

`evals/golden/<ticket>/case.md` (gitignored). Written by `/capture-eval`, read by `/run-evals`.

```
# <ticket>: <title>

Skills: planner, ship, pr        (tags /run-evals filters on)
Captured: <YYYY-MM-DD>

## Replay
- Base commit: <sha> (<one line: why this commit>)
- Solution: <commit(s) / PR(s)>
- Plan: <link or "none">

## Holdout (a replay must not read)
- the solution commit(s), branch and PR
- ticket comments after <date> (the plan and QA live there)
- <any skill example built from this ticket>

## Scorecard (confirmed by the engineer)
- Requirements right first time: yes
- Surfaced gotchas: no - missed that <shared flag> is read by <other feature>
- …
Flipped from the judge: <boxes>

## Corrections
1. Harness: <did X>. Engineer: <wanted Y>. Evidence: "<quote>" / `file:line`. Became: fix in <skill> | watch list.
```
