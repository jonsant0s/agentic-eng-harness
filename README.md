# Agentic engineering harness

A set of skills for an AI coding agent (Claude Code, or Codex with an adapter) that take a ticket from "what are we building?" to a draft pull request, without taking the decisions away from you.

**You decide. The agent investigates, drafts and checks. Everything it claims comes with evidence.**

**What's a skill?** A skill is a written playbook (a `SKILL.md` file) that teaches the agent how to do one job your way. You start one by typing its name, like `/ship-ticket ABC-123`, and the agent follows its steps instead of improvising.

If you're new here, read **To keep you accountable for your work**, **Start here**, then **A ticket, start to finish**. Come back to the skill sections when you need one.

---

## To keep you accountable for your work

With LLMs, it's easy to fire off a one-shot prompt and ship whatever comes back. Whatever your workplace expects, you still own your decisions: when something breaks and you have to explain why it was built that way, "the AI did it" isn't an answer.

So the harness builds in a self-accountability loop. At a few moments it asks for **your guess first** (what the ticket needs, how you'd build it, what you'd do about a risk), then shows its answer. The gap between the two builds your **intuition**, and that's what lets you explain your rationale when it counts. If you're in a rush, you can always say "skip".

---

## Start here

**The easy way:** open Claude Code (or Codex) in a terminal and say:

```text
Clone <this repo's GitHub URL> and walk me through setting it up.
```

It will install the skills and help you fill in your profile by asking about your tools and which optional steps you want. Or do it by hand:

1. **Install it** (about 10 minutes): follow [Setup](#setup).
2. **Fill in your profile:** `profile/profile.md` tells the skills about your tools (ticket tracker, test commands, PR template). Nothing works well until this is done.
3. **Try it on a small ticket:** run `/plan-and-ship <ticket>` and follow along. It asks before every step that matters, so you can't break anything by trying.

You don't need to memorise the skills. Most days you'll use three: `/architectural-planner`, `/ship-ticket` and `/recall`.

---

## A ticket, start to finish

```mermaid
flowchart LR
  T(["Ticket"]) --> P["/architectural-planner<br/>design it with you"]
  P --> S["/ship-ticket<br/>build, check, draft PR"]
  S --> D["/post-deploy-qa<br/>prod test plan"]
  S -.->|"what you learned"| R["/recall<br/>remember it later"]
```

**1. Plan it** with `/architectural-planner <ticket>`. A conversation, not a form:
- It asks you to **guess** what the ticket needs, then shows what it found. Guessing first helps it stick; there's no score.
- It sends anything risky it spotted while reading the code (for example "this flag is also used by another feature"), one at a time, each with **who it would hurt** and its suggested fix.
- It proposes the whole approach as one short checklist (the **spike**). You push back until it's right.
- It writes the plan: a ticket comment for small changes, a full doc for bigger ones, or chat only.

**2. Build it** with `/ship-ticket <ticket>`:
- It reads the plan and shows you its build steps. **Nothing gets coded until you say yes.**
- It builds layer by layer and runs the tests for what it touched, then checks each acceptance criterion off with evidence.
- **Reconstruct:** you explain the change back from memory (four short questions). Anything you missed becomes a recall card.
- **Self-review:** two reviewers look at the code: one with fresh eyes, one against the plan and the team's rules.
- It runs the unit tests, then asks one question: "Local QA, then draft PR?"

**3. Test in prod** with `/post-deploy-qa`, in a new session, using the line `/ship-ticket` gives you at the end.

**4. Remember it** with `/recall`: a few minutes on weekdays, explaining past work out loud.

In a hurry? `/plan-and-ship <ticket>` runs steps 1 and 2 back to back in one session.

---

## The skills

### Plan and build

#### `/architectural-planner <ticket>`
- **What it's for:** designing a change with you before any code exists.
- **When:** any ticket bigger than a one-line fix.
- **What it asks you:** a guess at the requirements and the approach, a decision on each risk it found, and pushback on its plan.
- **What you get:** a plan in your style, saved where you choose.
- **It never:** writes code, or posts the plan without asking.

#### `/ship-ticket <ticket>`
- **What it's for:** taking a planned ticket to a draft PR.
- **When:** after planning, or straight away for a small ticket (it plans briefly itself if there's no plan).
- **What it asks you:** approve the build plan, explain the change from memory, pick which review findings to fix, then "local QA, then draft PR?".
- **What you get:** working code with tests, a build report, a QA checklist, a draft PR.
- **It never:** commits, pushes or opens a PR without your yes, or merges.

#### `/plan-and-ship <ticket>`
Runs the planner and `/ship-ticket` in one session and passes the plan between them. Same steps and same questions as running them separately.

#### `/pr`
- **What it's for:** opening a draft PR, or refreshing the description of one that exists.
- **What you get:** a title and body in your team's format, screenshots placed under their headers, the PR linked on the ticket.
- **It never:** opens a non-draft PR, force-pushes, or posts before showing you the body.

### Test and debug

#### `/local-qa`
- **What it's for:** proving the change works on your machine, on the real code path.
- **What it does:** turns every branch of the new logic into a test case, runs each one, and saves evidence (database before/after, API responses, logs, screenshots).
- **What you get:** a results table, and the results written into the ticket's QA plan (or a checklist comment).

#### `/post-deploy-qa <ticket>`
- **What it's for:** a step-by-step plan for checking the change in production.
- **What you get:** one ticket comment with what to check, how, and how to undo each step.
- **It never:** runs anything against production itself.

#### `/repro <ticket>`
- **What it's for:** proving a bug exists before anyone fixes it.
- **What you get:** the root cause, a minimal setup that triggers it, before/after evidence, and a cleanup script.

#### `/start-debug`
- **What it's for:** "the data looks wrong and we don't know why".
- **What it does:** follows one real example through its history using read-only queries **you** run, finds the code that decided it, and sizes how many records are affected.
- **What you get:** a timeline, the cause, the impact, and a safe fix script to review. Hands off to `/repro` once the trigger is clear.

### Learn and remember

#### `/reconstruct`
- **What it's for:** checking you can explain your own change before others review it.
- **What it asks you:** the flow from start to finish, one "why this, not that", one "what happens when", one "who could break this later".
- **What you get:** what you got, what you missed, whether a teammate could follow it, and recall cards for the gaps.
- **Runs automatically** inside `/ship-ticket`. You can also run it on any PR.

#### `/recall`
- **What it's for:** keeping past work explainable weeks later.
- **What it does:** asks up to 5 cards (about 10 minutes), each framed for a different listener: a teammate, a junior engineer, Product, standup. Cards come back after 1, 3, 7, 16, 35 and 90 days, sooner if you miss them.
- **Where cards live:** `~/.agent-harness-recall/deck.jsonl`, outside the repo, so they're never committed.
- **Optional:** a weekday reminder that only fires when cards are due.

### Everyday

| Skill | What it's for |
|---|---|
| `/start-review <PR>` | Reviewing a teammate's PR. Gives you findings to turn into your own comments; never posts anything. |
| `/standup-report` | Drafts "Yesterday / Today" from your commits, PRs and tickets. |
| `/explain-code` | Explains code with an analogy, a diagram and a common gotcha. |

### Improve the harness

| Skill | What it's for |
|---|---|
| `/capture-eval` | At the end of an interesting ticket: saves it as a test case for the harness, from the corrections you made, and suggests at most 3 skill fixes. |
| `/run-evals` | Replays saved cases to check a skill change didn't make things worse. Shows the cost and asks first. |

See [Keeping it healthy](#keeping-it-healthy).

---

## Ground rules

These hold in every skill:
- **Three approval points, not twenty:** requirements (skipped when a plan covers them), the build plan, and "local QA, then draft PR?".
- **Nothing leaves your machine without a yes:** no push, PR, ticket comment, doc or production query.
- **Nothing is ever merged for you.**
- **Every problem it reports says who it hurts and how badly.** If it can't say, it isn't ready to report.
- **Claims about code point at the line** (`file:line`). Guesses are marked as guesses.
- **Production data:** it shows you a read-only query; you run it and paste the result.

---

## Setup

```bash
git clone <this repo> ~/code/agentic-eng-harness
cd ~/code/agentic-eng-harness
scripts/install-git-hooks.sh                         # leak scan on every commit
cp profile/profile.example.md profile/profile.md     # then fill it in
cp profile/pr-rules.example.json profile/pr-rules.json
cp profile/leak-denylist.example.txt profile/leak-denylist.txt
adapters/claude-code/install.sh                      # Codex: see adapters/codex/
```

Then add the PR guard hook from `adapters/claude-code/README.md`. It blocks a PR that isn't a draft or doesn't follow your PR format.

The installer never overwrites a skill you already have with the same name.

---

## Making it yours

### Your profile (required)
`profile/profile.md` holds everything specific to where you work: the ticket tracker, where plans live, the code conventions doc, build and test commands, how to start the app locally, the PR template, how production checks are done. Skills read it instead of guessing. Mark anything that doesn't apply as `none`.

### Optional steps (switch off what you don't need)
The **Workflow** section of your profile turns optional steps on or off. Everything is on by default:

| Switch | When it's off |
|---|---|
| Guess-first checkpoints | The planner and `/ship-ticket` show their answer straight away. |
| Reconstruct step | `/ship-ticket` goes from the build straight to self-review. |
| Recall cards | Nothing is added to your deck. `/reconstruct` lists what you missed instead. |
| Repro offer | `/ship-ticket` stops offering `/repro` on bug tickets. |
| Local QA | The last question becomes "Draft PR?". |
| Post-deploy QA handoff | `/ship-ticket` stops giving you the `/post-deploy-qa` line. |

Any skill still works if you type its name. The switches only control what runs automatically. The approval points can't be switched off.

Turning off guessing, reconstruct and recall together brings back the one-shot workflow described in **To keep you accountable for your work**. That's your call; just make it on purpose.

### Your style (optional)
Add files to `profile/style/` to make output read like you. Each one replaces the default:

| File | What to put in it |
|---|---|
| `plan-style.md` | How you write plans. Easiest way: give the agent 3–5 of your best plans and ask what they have in common. |
| `examples/technical.md`, `examples/process.md`, `examples/comment.md` | One real plan of yours per kind. |
| `pr-style.md` | Your PR voice and shape, from 3–5 of your PRs. |
| `qa-style.md`, `standup.md` | Your QA wording and standup format. |
| `checklist-format.md` | Your checklist shape (default: `checklist-format.md` at the repo root). |
| `examples/post-deploy-qa.md` | One of your production QA plans. |

Real examples beat rules: the agent copies a document far better than it follows a list.

Everything in `profile/` except the `*.example` files is gitignored and stays on your machine.

---

## Keeping it healthy

The skills improve from real use, not guesswork:
1. When a ticket goes notably well or badly, run **`/capture-eval`**. It saves the ticket as a test case and labels it from the corrections you made.
2. A correction you've made once goes on a watch list. Only one that repeats (or breaks an existing rule) becomes a skill change, and only with your yes.
3. After changing a skill, run **`/run-evals <skill>`** to replay its cases and compare with last time.

**Accuracy comes first.** Speed and token cost are measured, but never traded for correctness.

Details: `evals/how-to-replay.md`, `evals/scorecard.md`, `evals/judge-prompt.md`, `evals/golden-case.md`.

---

## Safety

- **Leak scan on every commit** (`scripts/leak-scan.sh`): secrets, IDs and anything on your private deny-list (company and customer names, internal domains, ticket prefixes).
- **Real data stays local:** profiles, style files, saved eval cases and recall cards are never committed. Only made-up examples are.

---

## Words you'll see

| Word | Meaning |
|---|---|
| **Spike** | The planner's one-screen proposal: current state, approach, decisions, open choices. |
| **Surfaced while reading** | Risks the planner found in the code before proposing anything. |
| **Slice** | One PR that delivers something usable end to end, about 400 lines at most. |
| **Acceptance criteria (AC)** | The ticket's "done when" list. `/ship-ticket` checks each one with evidence. |
| **Go-live** | How a change turns on: what switch, for whom, how the next customer joins, how to turn it off. |
| **Golden case** | A finished ticket saved so the harness can be re-tested on it. |
| **Recall card** | A short "explain this" prompt about your own work, brought back over time. |

---

## Folder map

```text
skills/               one folder per skill (SKILL.md + any helpers)
profile/              *.example templates; your real profile and style (gitignored)
checklist-format.md   the default checklist format
hooks/                pr-guard.py (blocks PRs that break your format)
evals/                scorecard, replay guide, judge prompt, scripts; saved cases and runs (gitignored)
adapters/             claude-code/ and codex/ install notes
scripts/              leak-scan.sh, install-git-hooks.sh
```
