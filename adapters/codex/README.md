# Codex

Not verified end to end yet. Check the current Codex docs before relying on any path below.

## Install

1. Link the repo: `ln -sfn "$(pwd)" ~/.agent-harness`
2. Skills: recent Codex versions read `SKILL.md` skills (same `name` / `description` frontmatter). Link each folder in `skills/` into Codex's skills directory (check the docs for the path, e.g. `~/.codex/skills/<name>`).
3. Instructions: add this to your `AGENTS.md` (global or per repo):

   ```
   Engineering harness: skills live in ~/.agent-harness/skills. Before any skill, read ~/.agent-harness/profile/profile.md.
   Every finding states its impact. Never push, open a PR, or publish without an explicit yes.
   ```

If your Codex version doesn't load skills, point `AGENTS.md` at the skill files instead ("for /ship-ticket, follow ~/.agent-harness/skills/ship-ticket/SKILL.md").

## What differs from Claude Code

| Harness piece | Claude Code | Codex |
|---|---|---|
| Parallel reviews / replays | subagents | run them one after the other, or as separate sessions |
| PR guard | PreToolUse hook | no equivalent hook: run `evals/scripts/pr-body-check.py --body-file … --title …` before creating, or wrap `gh` in a shell function that runs `hooks/pr-guard.py` |
| Asking the engineer | an ask tool with options | plain chat questions |
| Diagrams in chat | visualize widget (Desktop) | Mermaid blocks |
| Ticket / doc tools | MCP servers | MCP servers if configured, else the tracker's CLI (profile → Tickets) |
| Token measurement | `session-usage.py` | needs its own parser for Codex logs |

Everything else (the flow, gates, rules, profile, evals) is plain instructions and works the same.
