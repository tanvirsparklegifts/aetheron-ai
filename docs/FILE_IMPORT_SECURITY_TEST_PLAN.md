# AETHERON Private File Import — Security Test Plan

This is an execution checklist, not evidence that the tests have passed. Run it against a non-production Supabase project with two dedicated test accounts before enabling file intake.

## Feature-flag setup

- The web UI is disabled unless `NEXT_PUBLIC_AETHERON_FILE_IMPORT_ENABLED=true` is explicitly set at build time.
- Keep the flag unset or `false` in the public production build until every release gate below has passed.
- Enable it only in an isolated non-production preview with dedicated test accounts; changing a repository variable requires a new frontend build/deployment.

## Test identities and setup

- Create two independent authenticated users, **User A** and **User B**.
- Use separate browser profiles or isolated Playwright contexts; never share cookies or access tokens.
- Confirm the bucket `aetheron-private-files` is private and its configured upload limit is no greater than 50 MiB.
- Confirm the migration is applied to the test project and RLS is enabled on `public.knowledge_files`.
- Use a harmless text fixture and a harmless binary fixture. Do not use real personal or customer data.

## Required isolation tests

| ID | Action | Expected result |
|---|---|---|
| FI-01 | User A uploads a file | Upload succeeds; object path begins with User A's auth UUID; metadata belongs to User A. |
| FI-02 | User B lists metadata | User A's row is not returned. |
| FI-03 | User B reads User A's metadata by UUID | No row is returned; no metadata is disclosed. |
| FI-04 | User B downloads User A's object path | Storage denies access; no signed URL is issued. |
| FI-05 | User B attempts metadata insert with User A's user_id or storage path | RLS rejects the insert. |
| FI-06 | User B attempts to delete User A's metadata/object | No User A data is changed or removed. |
| FI-07 | User A downloads own file | A signed download URL is issued and the original bytes match the fixture. |
| FI-08 | User A deletes own file | Object and metadata are both removed. |
| FI-09 | Anonymous client lists metadata or reads object | Access is denied. |
| FI-10 | Upload empty file, file larger than 50 MiB, or duplicate object path | Client/server rejects the operation; no orphaned metadata is created. |

## Signed URL expiry

1. User A requests a signed URL with a 60-second lifetime.
2. Download immediately and verify the bytes.
3. Wait at least 65 seconds.
4. Request the same URL again without an authenticated session.
5. Expected: the expired URL is rejected. A newly issued URL must require User A's authenticated session.

## Partial-failure and cleanup tests

- Force metadata insertion to fail after object upload; verify the client attempts to remove the just-uploaded object.
- Force object deletion to fail; verify metadata is not silently deleted.
- Force metadata deletion to fail after object deletion; record and reconcile the orphaned metadata row.
- Verify no uploaded content is executed, rendered inline, or automatically extracted.
- Verify a User A sign-out followed by User B sign-in does not briefly display User A's file list.

## Evidence to attach before release

Record test date, environment, test account labels (not credentials), fixture hashes, expected/actual outcomes, and screenshots or CI artifacts. Do not paste access tokens, signed URLs, private file contents, or personal data into GitHub issues.

## Release gate

Keep the feature unavailable in production until FI-01 through FI-10, signed URL expiry, partial-failure cleanup, and account-switch checks have passed. A successful schema migration or a passing static CI run is not a substitute for these tests.
