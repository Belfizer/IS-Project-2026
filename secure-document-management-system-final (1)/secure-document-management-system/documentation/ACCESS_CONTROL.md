# Authentication, Authorization, and Sharing

## Authentication
- Users sign in with username and password.
- Passwords are stored as salted scrypt hashes, not plaintext.
- Flask uses an HTTP-only, SameSite=Strict session cookie.
- A random session CSRF token is required for state-changing API requests. Login and registration are exempt because no authenticated CSRF token exists yet.

## Authorization model
| Role | Read/download | Replace | Share/revoke | Delete |
|---|---:|---:|---:|---:|
| Owner | Yes | Yes | Yes | Yes |
| Editor | Yes | Yes | No | No |
| Viewer | Yes | No | No | No |
| Unshared user | No | No | No | No |
| Administrator | No automatic document access | No automatic access | No automatic access | No automatic access |

Authorization is enforced by the server for each document operation. Hiding a button in the browser is not treated as a security control.

## Sharing lifecycle
1. Owner selects a registered username and viewer/editor permission.
2. Optional expiry may be supplied as a future ISO-8601 timestamp.
3. Server stores one permission per document/user pair.
4. Each request checks the current permission and expiry.
5. Owner can revoke permission; future server requests are denied.

Revocation cannot erase files previously downloaded or copies made outside the system.
