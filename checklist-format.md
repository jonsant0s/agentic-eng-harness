> Default format. When `profile/style/checklist-format.md` exists, it overrides this file.

# Checklist format

The one format for every checklist the skills post or show: ticket comments, setup walkthroughs, rollouts, launch and QA checklists.

## Shape

````
### <Name> checklist (<scope>)

In <Where>:

- [ ] <what to do>: <the exact value or setting>
- [ ] Verify <check>: <what it should show>

In DB:

- [ ] Verify <check>: <what it should show>

```sql
<only when this step needs a query>
```
````

## Rules

- **One `###` header**, named for what it is ("Launch checklist (any account)", "Setup checklist (test account)"). A long flow may use one `###` per phase (Upload, Audiences, Jobs, Email), and nothing deeper. No intro paragraph, no "Context", "Why" or "Notes" section. Exception: a standalone doc (a rollout plan) opens with one `**Purpose:**` line or two above the header: what running the checklist does and when to run it.
- **Every line is a checkbox step.** One action or one check per box, one line each. Check steps start with **Verify**.
- **Where it happens is a plain label line above its steps**, not a prefix on each step, written as navigation: `In <tool>, go to <page> and click <item>:` (e.g. `In the flag tool, go to **Feature Flags** and click <name>:`), or just `In <API client>:` / `In DB:` when there's nowhere to navigate. No → breadcrumbs. Group consecutive steps in the same place under one label; repeat the label when the order switches back.
- **The expected result goes on the same line**, after a colon or "should": "Test the flag, the account id should PASS". No separate Expected / Actual blocks.
- **Queries, API bodies and copy only when the step needs them**, in a code block directly under that step. API steps follow the profile's hand-run format (profile → Prod and post-deploy).
- **Placeholders** for values that change per run: `<account_id>`, `<DOC_1_ID>`. Write one generic list rather than repeating steps per account.
- **Mark one-time steps** with "(one time)" at the end, so a list that runs per account still holds them.
- **Gotchas go inline** in the step they affect, half a sentence: "set the start date **after** it's in the flag". Bold only the word that would cause the mistake.
- **Results:** when the engineer pastes back ids or results, fill them into that step (a short table or the value inline) and tick the box. Don't add a results section.
- **Open questions** go as an unticked step ("- [ ] Confirm with <owner>: ..."), never a paragraph.
- No em dashes, no filler, no restating what a step already says. If a line doesn't change what the engineer does, cut it.
- Show it in chat first, post only when told, then edit the same comment.
