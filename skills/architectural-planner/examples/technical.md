# Example: technical plan (synthetic)

A made-up feature in a made-up app, written in the house shape. Match its headings, bullet shapes and density; don't copy its content.

---

**Status:** Approved 2026-01-15
**Ticket:** [ABC-412](https://tracker.example.com/ABC-412)

### A. Summary

**Current state**

1. **A saved search can't be edited** - members delete it and create a new one, which loses its history.
   <u>Problem:</u> Members with long-running searches ("mystery, under 300 pages") want to tweak a filter without starting over.
2. **Matching runs nightly per search** - `MatchingJob` reads every active `saved_search` and writes `search_match` rows.
3. **Digests count matches since the last send** - `DigestService` uses `search_match.created_at`, so a re-run looks like new matches.

**Requirements**

- Members can edit a saved search's name and filters:
  - <u>Web</u>: pencil on the search card → the filter form opens prefilled → Save / Cancel
  - <u>Mobile</u>: long-press the card → Edit → same form in a sheet
- Saving re-runs matching for that search right away; old matches that no longer fit are soft-deleted
- The next digest only lists matches that are new since the edit
- Saving an unchanged search doesn't re-run matching
- Nothing is hard-deleted. Existing searches keep working with no change. No backfill.

### B. Architecture & Design

```mermaid
flowchart LR
  A["PATCH /searches/{id}"] --> B{"Filters changed?"}
  B -- no --> Z["No-op"]
  B -- yes --> C["Validate filters"]
  C --> D["Save + soft-delete stale matches (one transaction)"]
  D --> E["Queue MatchingJob for this search"]
```

**Key Observations**

- **Re-run through the normal path, not a second matcher:** the edit queues the same `MatchingJob` a new search uses, so there's one place matching rules live.
- **Soft delete, not hard delete:** keeps match history for support, and every reader already filters `deleted_at IS NULL`.
- **Digest window from `last_edited_at`, not `created_at`:** otherwise every re-run match looks new and members get a flood.

  | Option | Problem |
  | --- | --- |
  | Re-run without touching old matches | Stale matches stay in the member's list |
  | Hard-delete old matches | Support can't see why a book stopped showing |
  | Soft-delete + `last_edited_at` | Clean list, history kept, digest stays quiet |

### C. Implementation

**PR 1. `last_edited_at` on saved searches**

```sql
ALTER TABLE saved_search ADD COLUMN last_edited_at TIMESTAMP NULL;
```

- Nullable; existing rows stay null and the digest falls back to `created_at`.

**PR 2. Edit endpoint + re-run**

- 2.1 `PATCH /members/{member_id}/searches/{search_id}` (+ the auth allow-list entry, else 403):
  ```json
  { "name": "Short mysteries", "filters": { "genre": "mystery", "max_pages": 300 } }
  ```
- 2.2 `SavedSearchService.editSearch`:
  - Search must belong to the member
  - Same name and filters → return as is (no re-run)
  - Validate filters (known keys, `max_pages` > 0)
  - In one transaction: save, set `last_edited_at`, soft-delete matches that no longer fit; then queue `MatchingJob` for this search
- 2.3 `DigestService.newMatchesSince`: uses `last_edited_at ?: created_at`.

**PR 3. Edit UI**

- Web: pencil on the card, prefilled form, Save disabled until something changes
- Mobile: long-press → Edit → sheet with the same form
- Failed save → refetch the search and show what the server has

**Tests (in their respective PRs)**

- `SavedSearchServiceTest`: unchanged filters don't re-run; another member's search is rejected; stale matches soft-deleted, fitting ones kept
- `DigestServiceTest`: after an edit, only matches newer than `last_edited_at` are listed
- `SavedSearchControllerIntegrationTest`: PATCH returns the updated search; 404 for someone else's search

**Known gaps / follow-ups**

- Editing many searches at once isn't supported (ABC-430)
