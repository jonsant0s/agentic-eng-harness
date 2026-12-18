# Example: comment plan (synthetic)

A small, one-PR change posted as a ticket comment. Match its labels, numbering and density; don't copy its content.

---

Summary Implementation:

A digest is built from:

1. **Which searches are due**: each member's digest day and frequency.
2. **Which matches count**: matches created since the last digest.
3. **What gets sent**: one email per member, grouped by search.

**For these members, send these matches, grouped this way**

Current behaviour of the weekly digest pipeline:

1. Fetch every member whose digest day is today
2. Collect their matches since the last digest
3. Send one email, even when there are zero matches

The ask:

* Members with zero new matches shouldn't get an empty digest.

The key finding is:

* `DigestService.buildDigest` already returns an empty list for them
* The send step doesn't check it, and `last_digest_at` is still bumped, so skipping is safe as long as we don't bump it

Pre-req (for setup):

* A member with a saved search and no matches since their last digest
* A member with at least one new match, as the control

Implementation:

1. In `DigestJob.sendFor`, return early when the digest is empty (no email, `last_digest_at` unchanged)
2. Log `Skipping empty digest for member <id>` so the skip is visible
3. Tests: `DigestJobTest` empty digest sends nothing and leaves `last_digest_at`; one match still sends
