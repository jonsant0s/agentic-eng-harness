---
name: pr
description: Opens a draft PR for the current branch in the engineer's own title and description style (style.md, overridden by profile/style/pr-style.md), pushes, and links it on the ticket; or, when the PR already exists, refreshes its description from the latest diff. Use for "/pr", when /ship-ticket reaches its PR gate, or "open a PR", "update the PR description", "refresh the PR body".
---

# PR

Create a draft PR for the current branch, or refresh an existing PR's description. Never merge, never mark ready for review, never force-push.

Read the harness profile (`~/.agent-harness/profile/profile.md` → Pull requests) and the style: `profile/style/pr-style.md` if it exists, else `style.md` in this folder.

## Step 1 — Detect mode and gather context

The current branch, its commits and diff stat against its base, `git status`, its upstream, and whether a PR already exists for it (profile → code host CLI, e.g. `gh pr list --head <branch>`).

- No PR for the branch → **create** (Step C1).
- PR exists → **update** (Step U1). Never create a duplicate.

Uncommitted changes: warn, don't block.

## Create

### C1 — Ticket, stack and split

- Ticket from the branch (profile → Tickets); read it for context. Its title is input, not the PR title.
- **Stacked?** The branch's base isn't the main branch (it was cut from another open PR's branch). Base the PR on that parent branch, and note the part number and what lands in later parts.
- **Split?** Another open PR on the same ticket. If the profile lists an extra required line for split PRs (e.g. a QA-plan coverage line), ask once which items this PR covers, offering the item labels from the ticket's linked QA plan when it's readable, and write the line exactly as the profile says. No sibling, or "all of them" → no line. Never guess the items.

### C2 — Title and body

Read the style file and 2–3 of the engineer's latest PRs, then write the title and body from the branch diff (or the parent branch for a stack). Write the body to a temp file in the scratchpad.

Implementation plan: look for one linked on the ticket (an "Implementation Plan" section in the description, or a link or attachment titled "Implementation plan"; profile → Plans and docs). If there is one, the body opens with an `### Implementation Plan` block linking it (see the style file). Every PR on the ticket gets it, stacked parts included. No plan → no block.

Show the title and body in chat and ask: "Open this as a draft?" If they say "show it here" or "don't create it", stop with the text.

### C3 — Push

- No upstream → push and set it.
- Behind remote → warn and stop. Never force-push.
- Ahead → push.

### C4 — Create, always draft

Create it as a draft, with the body from the file and the right base. Capture the number and URL.

### C5 — Link on the ticket

Link the PR on the ticket (profile → Pull requests). If it fails, say so; the PR still exists.

### C6 — Confirm

```
Draft PR #NNNN: <title>
<url>
Base: <base> | Linked: <ticket>
```

Visible change → put the screenshots in the PR body yourself, under their headers. The engineer's yes to open the PR covers this; don't ask again.
- Map each `### <situation>` header to one screenshot from this session's QA (local-qa's `<scratchpad>/qa/screenshots/`, or browser-tool captures). Use only clean frames: no modal mid-fade, no half-loaded page. Retake any that aren't, if the servers are still up.
- Copy them into `<scratchpad>/pr-<num>-screenshots/`, named `<n> <header text>.<ext>` in header order.
- Upload them through the code host's web UI in the engineer's signed-in browser (profile → Local stack → browser driver): open the PR, find the new-comment box's file input, and set all the files on it in one call. Never click the input; that opens a native picker.
- Read the hosted image URLs back from the comment textarea once the uploads finish (wait a few seconds).
- Clear that textarea so no stray comment is left. **Never submit the comment.**
- Rebuild the body from the live one (the engineer may have edited it on the code host), add `<img width="600" alt="<header text>" src="<url>" />` on its own line under each matching `### <header>`, and save from a body file. Write the body file path out in full and make the create/edit command the only command in that shell call, or the PR guard hook can't read it.
- Reload the PR and check every image loaded. Close the browser tab you used.
- No screenshot for a header → leave the header empty and say which one and how to get it. If the browser is unavailable, open the folder with the files selected and list header → file in chat.

## Update

Only the description changes. Title, reviewers, labels, base and draft status are the engineer's to change.

- **U1 — Push first** (C3 rules) so the body matches the remote diff.
- **U2 — Rewrite the body** per C2 from the latest diff, starting from the live body (the engineer may have hand-edited it). Keep any screenshots, the checklist state, an existing `### Implementation Plan` block and an existing `Post-deploy QA plan:` line. Add the `### Implementation Plan` block if the ticket has a plan and the body lacks it. When called from `/post-deploy-qa` with a plan link, only add that line after the summary and leave the rest as is. Show it and ask before saving.
- **U3 — Save** from the body file, then confirm with the number and URL.

## Rules

- Always a draft. The engineer marks it ready.
- Body always from a file, never inline.
- If the harness hook (`hooks/pr-guard.py`) blocks the command (non-draft create, em dash outside an allowed line, a forbidden footer, a missing header), fix the body; don't work around it.
- One yes per action: a yes to the body is not a yes to merge or mark ready.
