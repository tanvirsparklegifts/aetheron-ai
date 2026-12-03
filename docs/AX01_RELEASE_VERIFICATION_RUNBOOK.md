# AX-01 Release Verification Runbook

**Status:** Verification procedure only; no test is considered passed until its evidence is recorded.
**Applies to:** PR #4 (private file import) and PR #5 (saved-conversation loading).
**Release rule:** Keep both pull requests in Draft and keep file intake unavailable in production until every applicable gate below passes.

## 1. Safety and test environment

- Use a dedicated non-production environment with the same relevant authentication, database RLS, and storage-policy configuration as production.
- Use two separate test identities, **User A** and **User B**. Do not use real customer files or personal data.
- Use synthetic files with unique, harmless contents (for example, `aetheron-user-a-test.txt` and `aetheron-user-b-test.txt`).
- Record environment name, application build/commit SHA, browser and version, UTC timestamp, tester, and test-account labels. Never record passwords, access tokens, cookies, signed URLs, or secret values.
- Keep browser developer tools/network logs free of exported credentials. Redact authorization headers and query-string tokens before attaching evidence.
- Stop immediately if a test exposes another user's data, a service-role credential in the browser, or an unexpected production write. Preserve redacted evidence and report the incident; do not continue probing.

## 2. PR #5 — saved-conversation loading

Run each scenario with an authenticated test account that has at least two saved conversations with distinguishable synthetic messages.

### C5-01 — successful history load

1. Sign in and open conversation A.
2. Confirm the conversation title/selection and message history correspond to A.
3. Open conversation B.
4. Confirm B's messages replace A's messages; no message from A remains.
5. Refresh and reopen B; confirm the same history is rendered.

**Pass:** Each selected conversation renders only its own persisted history, including after refresh.

### C5-02 — failed history load clears stale state

1. Open a conversation with known messages and confirm they are visible.
2. Using a controlled test-only network failure or mocked API response, make the next history request fail.
3. Select another conversation and wait for the request to fail.
4. Confirm the UI does not continue showing the previous conversation's messages as if they belonged to the newly selected conversation.
5. Confirm the selected-conversation state is cleared or displays an explicit error state consistent with the implementation.

**Pass:** Failed loading never leaves stale messages associated with the failed selection.

### C5-03 — send is blocked while loading

1. Throttle or pause the history response in the test environment.
2. Select a conversation and, while its history request is pending, attempt to submit a message.
3. Confirm the send action is disabled or safely rejected.
4. Release the response and confirm normal sending resumes only after loading completes.

**Pass:** No message is submitted against an unresolved or stale conversation context.

## 3. PR #4 — private file import and tenant isolation

### F4-01 — authenticated upload, list, and download

1. Sign in as User A and upload the synthetic A file.
2. Confirm the upload succeeds and the file appears in A's own file list.
3. Download it through the application and compare its contents with the original.
4. Repeat with User B and the synthetic B file.

**Pass:** Each user can upload, list, and download their own file with byte-for-byte content integrity.

### F4-02 — cross-user isolation

1. While signed in as User A, record the A file's visible metadata and object identifier from the UI/test fixture.
2. Sign in as User B in a separate browser profile/session.
3. Attempt to list A's files through the normal UI and the authenticated API/RLS path.
4. Attempt to access A's metadata and object using the test harness with B's own authenticated session (do not copy or reuse A's access token).
5. Attempt deletion of A's object/metadata as User B.
6. Repeat in the opposite direction: User A must not access B's file.

**Pass:** Neither identity can list, read, download, or delete the other identity's files. Expected denial is a non-success response or an empty owner-scoped result, as appropriate; it must not disclose file metadata.

### F4-03 — signed download URL expiry

1. As the file owner, request a download URL and record only its creation timestamp and configured expiry in the evidence (never paste the URL into the report).
2. Immediately use the URL in the isolated test harness and confirm the download works.
3. Wait beyond the configured 60-second lifetime, then retry the same URL.
4. Confirm the expired URL is rejected and a fresh owner-authorized request is required.

**Pass:** The link works before expiry and is rejected after the 60-second lifetime. Do not treat an HTTP cache hit as proof of authorization; use a fresh request with caching disabled.

### F4-04 — deletion and cleanup

1. As User A, delete A's test file through the application.
2. Confirm the metadata row is no longer visible to A.
3. Confirm the underlying object is removed or that any documented cleanup state is visible and bounded.
4. Repeat with a controlled storage failure during upload, if the test environment supports safe failure injection.
5. Confirm a failed upload does not leave an orphaned object or metadata record; if cleanup is asynchronous, record the expected cleanup mechanism and verify its completion.

**Pass:** Successful deletion removes both metadata and object. Failed uploads do not leave untracked data beyond the documented cleanup window.

### F4-05 — account switching

1. Sign in as User A and confirm only A's file list is shown.
2. Sign out and sign in as User B in the same browser profile.
3. Confirm A's cached metadata and download actions are not visible or usable in B's session.
4. Repeat B-to-A.
5. If the app supports multiple tabs, repeat with one tab changing accounts while another tab is open.

**Pass:** Account changes invalidate or refresh user-scoped state; no prior-account file metadata or actions remain accessible.

## 4. Evidence record

Create one record per scenario using this template:

| Field | Value |
|---|---|
| Scenario ID | C5-01 / C5-02 / C5-03 / F4-01 ... F4-05 |
| Result | PASS / FAIL / BLOCKED / NOT RUN |
| Environment | Non-production environment identifier |
| Build / commit SHA | Exact tested SHA |
| Browser | Name and version |
| Test identities | User A / User B labels only |
| Timestamp | UTC |
| Evidence | Redacted screenshot, test output, or request/response summary |
| Defect / follow-up | Issue or PR link, if applicable |

A scenario marked **BLOCKED** or **NOT RUN** is not a pass. A screenshot alone is insufficient for tenant-isolation or URL-expiry claims; retain redacted request/response evidence from the controlled test harness.

## 5. Release decision

- Keep PR #4 and PR #5 as Draft until all relevant scenarios pass and evidence is attached to the corresponding PR.
- Any cross-tenant access, stale conversation display, credential exposure, or failed cleanup is a release blocker.
- Re-run the relevant scenarios after changes to authentication, RLS/storage policies, signed-link generation, conversation loading, or account-switch behavior.
- This runbook does not itself execute tests and does not certify production readiness. CI success is not a substitute for authenticated browser and two-user security verification.
