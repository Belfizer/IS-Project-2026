# Secure Document Management System — CS3002

A Flask-based educational prototype for the Information Security project. It provides encrypted document storage, document-level authorization, controlled sharing/revocation, integrity checks, and a tamper-evident audit chain. The accompanying `documentation/` folder maps the design to the supplied project brief.

## Requirements
- Python 3.10 or newer
- Windows, Linux, or macOS

## Run on Windows
1. Extract the ZIP.
2. Open PowerShell in the `secure-document-management-system` folder.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\activate
   ```
4. Install dependencies and start the application:
   ```powershell
   pip install -r requirements.txt
   python run.py
   ```
5. Open `http://127.0.0.1:5000`.

On first run, local random secrets are generated in `instance/`. That directory is excluded from Git. Back up the master key securely: losing it makes encrypted files unrecoverable. Never upload `instance/`, `.env`, real documents, or secrets to GitHub.

## Demo accounts
- `admin` / `Admin123!`
- `alice` / `Alice123!`
- `bob` / `Bob123!`
- `charlie` / `Charlie123!`

These are demonstration credentials only. Change/remove them before any deployment beyond a controlled local demo. New registrations receive the ordinary `user` role.

## Run automated security tests
```powershell
pip install -r requirements-dev.txt
pytest -q
```
The tests cover unauthorized access and identifier manipulation, ciphertext storage, external ciphertext modification, privilege misuse, permission revocation, audit tampering, administrator isolation, and CSRF enforcement. Run them locally and retain the actual terminal output as submission evidence.

## Implemented controls
- Salted scrypt password hashing.
- HTTP-only, SameSite=Strict session cookie and CSRF tokens on state-changing API requests.
- AES-256-GCM encryption before file storage; random per-file DEK wrapped by a 256-bit master key.
- GCM authentication plus SHA-256 reference digest before download.
- Server-side owner/editor/viewer authorization; administrator does not automatically read private documents.
- Owner-controlled sharing, optional expiry, and revocation.
- HMAC-linked audit records and administrator verification.
- Random server-generated storage names, extension allow-list, and request size limit.

## Important limitations
This is a local teaching prototype, not a production service. It does not provide MFA, login rate limiting, malware scanning, managed KMS/HSM, automated key rotation, external immutable audit anchoring, high availability, or production deployment hardening. A host-level attacker who obtains the database and encryption key can decrypt documents. Local audit-chain verification cannot reliably detect all forms of tail truncation without an independently stored checkpoint. Revocation cannot recall files already downloaded. Use HTTPS, secure cookies, managed secrets, backups, monitoring, and an independently protected audit service before production use.

## Project documentation
See `documentation/` for architecture, threat model, cryptographic design/key lifecycle, access-control design, security test plan, and six design decision records. The test plan identifies which screenshots and local test results must be added by the team.
