# Harness profile

Copy this file to `profile/profile.md` (gitignored) and fill it in for the environment you're working in: a job, a side project, a client. Every skill reads it instead of hard-coding tools, commands or conventions. Leave a field as `none` when it doesn't apply; skills skip what's `none`.

## You

- **Name the skills call you:** <e.g. "the engineer", or your first name>
- **Git author / code host login:** <e.g. jane-doe>
- **Your style files:** `profile/style/` (gitignored). See the README, "Teach it your style".

## Workflow

Optional steps you can switch off. Each is `on` or `off`; a missing field counts as `on`. The approval points (requirements, build plan, "local QA, then draft PR?") and "nothing leaves your machine without a yes" can't be switched off.

- **Guess-first checkpoints (planner, /ship-ticket without a plan):** on
- **Reconstruct step in /ship-ticket:** on
- **Recall cards (from /reconstruct, the /ship-ticket wrap, /post-deploy-qa):** on
- **Repro offer for bug tickets:** on
- **Local QA before the PR:** on
- **Post-deploy QA handoff:** on

## Tickets

- **Tracker:** <Linear / Jira / GitHub Issues / none>
- **Ticket id pattern:** <e.g. `ABC-123`, regex `[A-Z]+-[0-9]+`>
- **Read a ticket and its comments:** <tool or command, e.g. Linear MCP `get_issue` + `list_comments`, `gh issue view <n> --comments`>
- **Post a comment / link a doc on a ticket:** <tool or command>
- **"In progress" state name:** <e.g. In Progress, or none>
- **Find the ticket from the branch:** <e.g. `git branch --show-current | grep -oiE 'abc-[0-9]+'`>

## Plans and docs

- **Where full plans live:** <e.g. Notion → Engineering Wiki → Project Plans → <Feature>; or `docs/plans/` in the repo; or none>
- **Small plans:** <e.g. a comment on the ticket>
- **How the planner reads and writes docs there:** <tool, e.g. Notion MCP fetch / create-pages>
- **Architecture decision records:** <e.g. `docs/adr/`, a Notion page, none>
- **Domain glossary / context docs:** <e.g. `CONTEXT.md` per area, none>
- **Local knowledge notes:** <e.g. `~/.agent-harness-notes/<area>.md`, none>
- **QA plan linked on a ticket:** <where a ticket's QA plan is linked from (a description section, a link titled "QA plan") and how to edit it (doc tool vs ticket comment), or none>
- **Ticket description section for the plan link:** <e.g. add `## Implementation Plan` above the `## QA` section>

## Code conventions

- **The "how we write code here" doc:** <e.g. `docs/conventions.md`, `CONTRIBUTING.md`, none>
- **Review rubric (failure modes, blocker rules):** <e.g. `docs/review-checklist.md`, none>
- **Anti-patterns / comment policy:** <path or none>
- **Doc comments:** <e.g. "KDoc: 1-2 line description, then @param / @return, before annotations"; "JSDoc"; "none unless asked">
- **Where new files may go, and when a new file is OK:** <short rule or a doc section>
- **Soft-delete / multi-tenant rules every query must follow:** <e.g. "`AND deleted_date IS NULL` on soft-deletable tables", none>
- **Auth rule for new endpoints:** <e.g. "add an entry in `SecurityConfiguration`, else 403", none>

## Build and test

- **Build order (layers):** <e.g. migration → entity → repository → service → controller → frontend → tests>
- **Create a migration:** <command, or none>. Migrations are schema only; backfills: <where they go>
- **Format:** <e.g. `./gradlew ktlintFormat`, `npm run lint -- --fix`>
- **Compile / type-check:** <command>
- **Run one unit test class:** <e.g. `./gradlew :test --tests '<Class>Test'`, `npx vitest run <file>`>
- **Run one integration test class:** <command, or none>
- **Run the full unit suite:** <command>
- **Leave to CI:** <e.g. the full integration suite, coverage>
- **Where tests go:** <e.g. one `<Class>Test` per class with nested groups per method; test data from `<fixtures file>`>
- **Static analysis to skip unless asked:** <e.g. detekt, none>
- **Test paths left out of diff size (small-diff skip, slice cap):** <e.g. `src/test`, `src/integrationTest`, `*.test.ts`>

## Local stack (for /local-qa and /repro)

- **Start the backend:** <command or script; never print secrets>
- **Backend ready when the log says:** <e.g. `Started Application`>
- **Backend port per worktree:** <e.g. 8 + the ticket number's last 3 digits, so parallel worktrees don't collide, or none>
- **Confirm which checkout the backend built:** <e.g. the startup log's working directory, or none>
- **Database shell:** <e.g. `mysql -u<user> <db>` with the password from an env var>
- **Sign in for API calls:** <the steps, e.g. GET /csrf/token → POST /auth/sign-in as <local test user> → send the token header; keep a cookie jar>
- **Local test user:** <local-only seed user, never a real account>
- **Test email pattern:** <e.g. `you+<ticket>-<n>@example.com`>
- **Test-send endpoints or jobs:** <e.g. an internal "send test email" endpoint, none>
- **Where logs go, and how log lines are tagged:** <e.g. `backend.log`, fields like `loggedFrom`>
- **Browser driver:** <e.g. agent-browser, Playwright, none>
- **Screenshot an HTML file:** <e.g. `scripts/screenshot.sh` with your Chrome path>

## Pull requests

- **Code host CLI:** <e.g. `gh`>
- **PR template headers (exact):** <e.g. `## Describe your changes` and `## Checklist before requesting a review`>
- **Checklist (exact lines):** <paste>
- **Extra required lines:** <e.g. a CI gate's `QA plan: partial — covers …` line, none>
- **Title pattern:** <e.g. `ABC-123 <what it does>`; stacked: `ABC-123 <Feature> - <thing> PR N/M: <part>`>
- **Open as draft:** yes
- **Link the PR on the ticket:** <how, or none>
- **Upload PR screenshots:** <e.g. the code host's web UI in your signed-in browser via the browser driver, or "I upload them myself">

## Prod and post-deploy

- **How you run API calls by hand:** <e.g. Postman: METHOD label, path in a code block, raw JSON body; never curl>
- **Prod data questions:** <e.g. "show me a read-only SELECT in chat; I run it">
- **SQL dialect notes:** <e.g. MySQL, `UUID_TO_BIN('<id>')` for binary ids>
- **Where post-deploy QA plans go:** <e.g. one ticket comment>
- **Feature flags / per-org switches:** <how they're named and toggled>
- **How test users / test customers are marked:** <e.g. an `is_test` flag on the account, used by Go-live and checklists, or none>
- **Audit / history tables (for /start-debug):** <e.g. `<table>_aud` joined to a revision table with timestamp + user, or none>
- **Data sources and sync history (for /start-debug):** <which vendors or imports write records, and where their connect/remove dates and job runs are recorded, or none>

## Session tools

- **Start a separate session:** <e.g. "new Claude Desktop session", "new Codex session">
- **Render diagrams in chat:** <e.g. a visualize tool in Claude Desktop, or "Mermaid blocks">
- **Scheduled tasks (for the optional /recall nudge):** <e.g. Claude Desktop scheduled tasks, cron + a notifier, none>
- **Transcripts for token measurement:** <e.g. `~/.claude/projects/<project>/*.jsonl`, none>
