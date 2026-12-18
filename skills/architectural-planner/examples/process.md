# Example: process plan (synthetic)

A workflow people follow, broken into tickets. Match its headings and density; don't copy its content.

---

**Goal:** Support staff can set up a new book club partner **without an engineer.**

**What we currently do:**

1. Create the partner through an API call
2. Upload their logo by hand
3. Write their welcome email copy in a config file
4. Import a test member list
5. Send a test welcome email
6. Check the partner page renders
7. Turn the partner live

**Obvious gaps:**

1. **Needs an engineer.** Support should be able to do all of it
2. **No test mode.** A test member gets the real welcome email
3. **Email copy lives in code.** Every wording change is a deploy

### Proposed setup flow in the admin tool:

1. Create the partner (name, logo, slug)
2. Write the welcome email in the Email tab, starting from the default copy
3. Import members, with a "test member" flag
4. **Send a test welcome** to any address
5. Launch: turn on welcome emails, clear the test flags

**What we already have:**

> - Partner create endpoint
> - Logo upload endpoint
> - Member import
> - Email templates per partner (backend only)

**Implementation:**

1. Partner setup page in the admin tool ([ABC-501](https://tracker.example.com/ABC-501))
2. Email tab: edit the welcome template, start from the default ([ABC-502](https://tracker.example.com/ABC-502))
   - a preview pane with sample member data
3. "Test member" flag on import, excluded from real sends ([ABC-503](https://tracker.example.com/ABC-503))
4. Send test welcome ([ABC-504](https://tracker.example.com/ABC-504)):
   - takes an email address, sends with `is_test = true`
5. Launch card ([ABC-505](https://tracker.example.com/ABC-505)):
   - shows the checklist and what Launch will change, then turns on welcome emails

**Open questions:**

1. When a partner is relaunched, should test members be removed or kept and flagged?
2. What happens when support deletes a template a partner still uses: block it, or fall back to the default?
