---
name: plan-and-ship
description: The fast path. Runs /architectural-planner and then /ship-ticket on the same ticket in one session, handing the plan straight from one to the other. Every step, gate and publish of both skills stays exactly as it is when they run separately; only the handoff between them is automatic. Use for "/plan-and-ship <ticket>", "plan and ship this", "spin this up quick", "do the whole thing in one go".
---

# Plan and Ship

The two skills back to back in one session. Nothing is skipped or merged: the engineer still answers the planner's scope check, surfaced items and spike, picks where the plan goes, and passes `/ship-ticket`'s gates. What changes is that `/ship-ticket` takes the plan from this conversation instead of finding it on the ticket.

## Step 1 — Plan

Run the `architectural-planner` skill with the ticket and follow it through Step 9, including publishing the plan where the engineer picks (ticket comment, full plan doc, or in chat only, which publishes nothing). The published plan is the record; teammates and later sessions read it there.

If they stop the planner partway ("just build it"), don't publish anything: ask whether to continue to `/ship-ticket` with the spike as the plan, or stop.

## Step 2 — Bridge

Before `/ship-ticket`, say in two lines what's being handed over:
- where the plan lives (comment or doc link) and its status: a posted comment counts as approved; a full plan doc is Approved only if they said so, else Draft; an in-chat plan is approved once they said yes to the implementation shape
- which PR of the plan this session builds, when the plan has several (ask if unclear)

A Draft plan doc stops here with "Build from the Draft anyway, or wait for review?" A wait ends the session; they run `/ship-ticket` later on its own.

## Step 3 — Ship

Read `~/.agent-harness/skills/ship-ticket/SKILL.md` and follow it from the top, with the ticket, and the plan already in this conversation (the published link plus the final plan text) as its handoff. Go by the file, not a skill name in the list: a built-in or plugin skill can share or shadow the name. `/ship-ticket` then runs exactly as written: it uses the plan as its handoff, skips re-clarifying and re-planning, and keeps its gates (plan approval, self-review, local QA + draft PR, each publish previewed) and its post-deploy handoff to a new session.

If that file can't be read, stop and say so. Never build the plan by hand instead: doing so silently skips the self-review, the full test suite and the gates.

## Rules

- Same behaviour as running the two skills separately. If they ever disagree with this file, the two skills win.
- This session gets long. If planning ran long (lots of pushback, a big spike), suggest running `/ship-ticket` in a fresh session instead: the published plan carries everything it needs.
