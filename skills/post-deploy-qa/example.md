# Example: post-deploy QA plan (synthetic)

The format to match. Screenshots are placeholders; the tester pastes images under `Screenshot:`.

---

**Test environment:** `Prod`

**Feature flag:** `SAVED_SEARCH_EDIT`

**Test data:** member `11111111-2222-3333-4444-555555555555`

**Risk level:** Low - flag gated, no change for members without the flag

---

### A. Test Strategy

- **Test levels:** Manual
- **In scope:**
    - Editing a saved search's filters re-runs matching for that search
    - Saving an unchanged search does nothing
    - The next digest only lists matches newer than the edit
- **Out of scope:** bulk edits (ABC-430)

---

### B.1. Pre-Testing Setup (Owner A)

Why: the cases need a member with a saved search that already has matches.

Context:

- Matching runs nightly, so the search must exist a day before the test to have matches.

Actions:

- [ ]  Turn on `SAVED_SEARCH_EDIT` for the test member
- [ ]  Confirm the search has matches (Query Index → matches for a search)

Verification:

- [ ]  At least 3 live matches for the search

Rollback query (if issues occur):

Turn `SAVED_SEARCH_EDIT` off for the test member.

---

### B.2. Edit re-runs matching (Owner A)

Why: if this breaks, members keep seeing books that no longer fit their search.

Context:

- `PATCH /members/{member_id}/searches/{search_id}` soft-deletes matches that no longer fit and queues matching.

Actions:

- [ ]  **Filters changed**: change `max_pages` from 400 to 300, confirm the card shows the new filter
    - Screenshot:
- [ ]  **Same filters**: save again with no change, confirm nothing re-runs

Verification:

- [ ]  Matches over 300 pages are soft-deleted; the rest stay live

```sql
SELECT book_id, deleted_at FROM search_match WHERE search_id = '<search id>' ORDER BY deleted_at;
```

Rows with `deleted_at` set should all be books over 300 pages.

---

### C. Approvals

- [ ]  Owner A
- [ ]  Owner B

---

### D. Test Data

**Saved search**

```
name,genre,max_pages
Short mysteries,mystery,400
```

---

### Query Index

**Matches for a search (`search_id`)**

```sql
SELECT book_id, created_at, deleted_at FROM search_match WHERE search_id = '<search id>';
```
