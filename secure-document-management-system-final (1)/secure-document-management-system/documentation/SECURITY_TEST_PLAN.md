# Security Test Plan and Evidence Record

Run tests only against the local coursework instance and sample files/accounts. The automated suite is in `tests/` and is run with `pytest -q`.

| # | Scenario from project brief | Procedure | Expected secure behavior | Evidence to capture |
|---|---|---|---|---|
| 1 | Unauthorized document access | Login as Charlie, request Alice's document ID directly | API denies access (404) and no file is returned | Charlie document list and denied request result |
| 2 | Identifier manipulation | Change a valid document ID in the download URL | Access check is repeated; unrelated/nonexistent document is denied | Request URL and response |
| 3 | Storage exposure | Inspect the corresponding `.enc` file for a unique plaintext marker | Marker is absent; stored content is ciphertext | Storage file name/size and marker check (do not expose keys) |
| 4 | External document modification | Flip a byte in a copy/test ciphertext, then request download | GCM/digest check fails; server returns 409 and releases no file | Integrity failure response and audit event |
| 5 | Privilege misuse | Share as editor/viewer, then attempt owner-only deletion or sharing | Server denies operation | User role/permission and denied response |
| 6 | Permission revocation | Share with Bob, verify access, revoke, retry download | Before revocation access works; afterward it is denied | Share list before/after and Bob's denied result |
| 7 | Audit tampering | Alter an audit record in a disposable test database and verify chain | Verification reports tampering | Verification result and failed record ID |

## Manual observations supplied during live demonstration
The user reported successful login, upload, download with original content preserved, Bob's shared access, Charlie's lack of access, and Bob losing access after revocation. These are manual observations; attach screenshots from the actual run to the final submission. The storage-exposure, ciphertext-modification, privilege-misuse, and audit-tampering scenarios still require explicit evidence.

## Automated test execution
From the project root:
```powershell
pip install -r requirements-dev.txt
pytest -q
```
Record the date, environment, test count, pass/fail output, and any deviations here after running locally. Do not claim a test passed unless the output confirms it.
