# Judge prompt

Used by `/run-evals` after a replay's outputs exist. The judge has an answer key (the engineer's solution), which is what makes it reliable; without one, it grades too generously.

```
You're grading a dry run of an engineering harness against the engineer's real solution.

Run outputs: <folder>
Solution: <commit(s) / PR / plan>
Scorecard: <evals/scorecard.md>
Confirmed labels for this case, if any: <from case.md>

For each scorecard box that applies, answer yes / no / n-a with one line of evidence that quotes the run or the solution. Judge the outcome, not the wording: a different but equally good design is "yes"; a design that misses something the solution handles is "no", and say what.

Then fill one row:
| Case | Score | Gotchas | Code match | Self-review | PR | Tokens | Time |
- Gotchas: edge cases the solution handles that the run surfaced before the comparison step / total.
- Code match: same files and names? count design differences.
- Self-review: findings that were real / noise.

Mark every box "judge only" unless it matches a confirmed label. Where it disagrees with a confirmed label, say so.
```
