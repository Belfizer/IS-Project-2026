# Design Decision Records

## DDR-01 — Encrypt files before storage
- **Problem:** A person who obtains the storage directory must not immediately read uploaded documents.
- **Alternatives:** Plaintext files; database BLOBs without encryption; encrypted files on disk.
- **Decision:** Encrypt file bytes with AES-256-GCM before writing them to disk.
- **Reason / concepts:** Confidentiality, authenticated encryption, defense in depth, data minimization.
- **Trade-offs:** Encryption adds processing and key-management complexity; a compromised application/key can still decrypt data.

## DDR-02 — Per-file DEK wrapped by a master key
- **Problem:** Avoid using one raw encryption key directly for every document and support future re-wrapping.
- **Alternatives:** One global file key; password-derived per-user key; random per-file DEK with key wrapping.
- **Decision:** Generate a random DEK for each file and wrap it using a master key.
- **Reason / concepts:** Envelope encryption, key separation, cryptographic randomness.
- **Trade-offs:** Master-key loss prevents recovery; rotation and managed key storage are not automated in this prototype.

## DDR-03 — Owner/editor/viewer authorization
- **Problem:** Users must have different levels of document access.
- **Alternatives:** All authenticated users can read; role-based access only; per-document owner/editor/viewer permissions.
- **Decision:** Enforce owner/editor/viewer permissions on the server for every document action.
- **Reason / concepts:** Least privilege, authorization, IDOR prevention, default deny.
- **Trade-offs:** Permission management adds database and UI complexity; future endpoints must call authorization checks.

## DDR-04 — Explicit sharing with revocation and optional expiry
- **Problem:** Owners need controlled sharing and the ability to end future access.
- **Alternatives:** Public links; permanent account-wide access; explicit recipient permissions with expiry and revocation.
- **Decision:** Owner grants a registered user viewer/editor permission, optionally expiring; owner can revoke it.
- **Reason / concepts:** Least privilege, access lifecycle, accountability.
- **Trade-offs:** Revocation blocks future server access but cannot recall already downloaded copies.

## DDR-05 — HMAC-linked audit trail
- **Problem:** Security actions need an accountability record and basic tamper detection.
- **Alternatives:** Unlinked text logs; plain hash chain; keyed HMAC chain.
- **Decision:** Store sequential audit entries linked by previous hash and authenticated with HMAC; administrator can verify.
- **Reason / concepts:** Integrity, accountability, tamper evidence.
- **Trade-offs:** A privileged attacker with database and audit secret can rewrite local history; external append-only storage and independently anchored chain heads are needed for stronger guarantees.

## DDR-06 — SQLite for the coursework prototype
- **Problem:** Persist identities, metadata, permissions, and audit records without complex deployment.
- **Alternatives:** In-memory data; flat files; SQLite; network database server.
- **Decision:** Use SQLite for a self-contained local demonstration.
- **Reason / concepts:** Persistence, simple relational constraints, transactional updates.
- **Trade-offs:** Not designed here for high concurrency, distributed deployment, or enterprise operations; production should use a managed database with backups and access controls.
