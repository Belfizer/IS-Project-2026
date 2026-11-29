# System Architecture

## Purpose and scope
SecureDocs is a local educational prototype for confidential document storage, controlled sharing, integrity checking, and accountability. It is not a production-hosted service.

## Components
- **Browser UI:** HTML, CSS, and JavaScript. Sends authenticated requests to the Flask API.
- **Flask application:** authentication, authorization, document lifecycle, sharing, and audit endpoints.
- **SQLite database:** user records, document metadata, wrapped data-encryption keys, permissions, and audit records.
- **Encrypted file storage:** randomly named `.enc` files. Plain document bytes are encrypted before they are written to this directory.
- **Key files/environment:** local master key wraps per-document data-encryption keys; Flask secret protects session cookies; audit secret authenticates audit-chain entries.

## Main data flow
1. A user authenticates; the server creates a session and CSRF token.
2. On upload, the server validates the filename extension and size, generates a random 256-bit data-encryption key (DEK), encrypts the file with AES-256-GCM, and wraps the DEK using the master key.
3. The encrypted bytes are stored under a random server-generated name. Metadata and wrapped key material are stored in SQLite.
4. On download, the server checks the user's current document permission, unwraps the DEK, authenticates/decrypts the ciphertext, checks the SHA-256 reference digest, and only then returns the file.
5. Sharing creates a document/user permission record. Revocation removes that record, blocking future server-side access.
6. Security-relevant actions append HMAC-linked audit records.

## Trust boundaries
- Browser to Flask API: untrusted network/client boundary; authenticated session and CSRF validation apply.
- Flask process to SQLite: trusted application boundary; database file must be protected by OS permissions.
- Flask process to storage: trusted application boundary; storage contains ciphertext, but deletion/replacement remains a threat.
- Flask process to key files: highly sensitive boundary; anyone obtaining the master key and database can decrypt documents.

## Deployment assumptions
Run locally on a trusted machine for coursework demonstrations. Use HTTPS, secure cookies, a managed key service, separate append-only audit storage, backups, monitoring, malware scanning, MFA, rate limiting, and hardened hosting before any real-world deployment.

## Architecture diagram

```mermaid
flowchart LR
    U[User Browser] -->|HTTPS in production / local HTTP in demo| F[Flask API]
    F --> A[Authentication and Authorization]
    F --> D[Document Service]
    F --> S[Sharing Service]
    F --> L[Audit Service]
    A --> DB[(SQLite: users)]
    D --> DB2[(SQLite: metadata and wrapped DEKs)]
    D --> FS[(Encrypted file storage)]
    D --> K[Master Key]
    S --> DB2
    L --> DB3[(SQLite: HMAC-linked audit records)]
    L --> AK[Audit HMAC Secret]
```

The diagram is a source representation that can be rendered by Mermaid-compatible Markdown viewers.
