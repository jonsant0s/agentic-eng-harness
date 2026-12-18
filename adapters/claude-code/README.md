# Claude Code

## Install

```bash
adapters/claude-code/install.sh
```

It links this repo to `~/.agent-harness` and each skill into `~/.claude/skills/`. It never overwrites a skill that already exists, so a machine that has its own copies (e.g. a work setup) keeps them.

## PR guard hook

Add to `~/.claude/settings.json` (merge with what's there):

```json
{
  "attribution": { "pr": "" },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python3 -I ~/.agent-harness/hooks/pr-guard.py" }
        ]
      }
    ]
  }
}
```

`"attribution": { "pr": "" }` stops Claude Code adding its footer to PR bodies; commit trailers are unaffected.

Check it's live with a harmless command: `echo gh pr create --title test --body-file x.md` should be blocked with "open PRs as drafts".

## Tool notes

- Subagents (`Agent`) run self-review's two reviews in parallel and `/run-evals` replays.
- Claude Desktop: the planner can render diagrams with the visualize tool; `/ship-ticket`'s post-deploy handoff is "paste this into a new Desktop session".
- `evals/scripts/session-usage.py` reads `~/.claude/projects/<project>/*.jsonl` for token counts.
