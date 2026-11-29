# Threat Model

## Assets
1. Document contents and confidentiality.
2. Document integrity and availability.
3. User credentials and authenticated sessions.
4. Master encryption key, Flask session secret, and audit HMAC secret.
5. Document permissions and sharing metadata.
6. Audit history and accountability evidence.

## Actors and threats
- Unauthenticated outsider: attempts login bypass, CSRF, or direct API access.
- Authenticated ordinary user: attempts to access another user's document by guessing/changing IDs or escalating privileges.
- Shared recipient: may retain a downloaded copy after access is revoked.
- Storage/database operator or host intruder: may read, replace, delete, or alter stored data.
- Privileged host attacker: may compromise keys and rewrite local records; this prototype cannot fully defend against an attacker controlling the application host.

## Security controls
| Threat | Control | Residual risk |
|---|---|---|
| Password disclosure from database | Per-password random salt and scrypt hash | Weak user-chosen passwords remain guessable; production needs MFA and rate limiting |
| Unauthorized document access | Server-side owner/viewer/editor checks on each request | Compromised owner account can expose its documents |
| Identifier manipulation / IDOR | Authorization is checked after resolving every document ID | Must retain checks on every future endpoint |
| Plaintext storage exposure | AES-256-GCM encryption before disk write | Master-key compromise exposes documents |
| Ciphertext modification | GCM authentication tag and SHA-256 reference digest | Host attacker may also alter database metadata or keys |
| CSRF | Session-bound random token on state-changing requests; SameSite cookie | XSS or compromised browser can still act as user |
| Unauthorized sharing | Only owner may grant/revoke access | Owner account compromise remains serious |
| Stale access after revocation | Permission removed and checked on every future request | Already downloaded copies cannot be recalled |
| Audit record alteration | HMAC-linked records verified by administrator | Local privileged attacker with database and audit key can rewrite chain; tail truncation needs external anchoring to detect reliably |

## Out of scope / assumptions
The prototype does not provide high availability, multi-factor authentication, malware detection, remote key management, external immutable audit anchoring, or protection from a fully compromised host. Do not use real confidential or regulated documents in the demo.
