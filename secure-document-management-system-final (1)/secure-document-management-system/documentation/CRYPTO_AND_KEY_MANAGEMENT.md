# Cryptographic Design and Key Lifecycle

## Document encryption
- Algorithm: AES-256-GCM.
- Each upload receives a fresh random 256-bit DEK and a fresh 96-bit nonce.
- The file is encrypted using AES-GCM with the fixed application context string `SDMS-FILE-v1` as associated data.
- The DEK is wrapped using AES-256-GCM under the 256-bit master key, with a separate fresh 96-bit nonce and associated data `SDMS-DEK-v1`.
- Ciphertext, wrapped DEK, both nonces, and a SHA-256 digest of the original plaintext are recorded/stored separately.
- The server releases plaintext only after authenticated decryption and digest comparison succeed.

## Key lifecycle
1. **Generation:** DEKs are generated independently for each file using the cryptographic library's secure random generator. A local master key is generated on first run unless `MASTER_KEY` is configured.
2. **Storage:** DEKs are never stored in plaintext; they are wrapped in the database. The master key is stored in the ignored local `instance/` directory or supplied through a protected environment configuration.
3. **Use:** The application unwraps a DEK only during document decryption/replacement.
4. **Backup:** Back up the master key separately and securely. Database backups without the matching key cannot restore access.
5. **Rotation:** This prototype does not implement automated key rotation. A production design should re-wrap DEKs under a new master key using a controlled migration.
6. **Destruction:** Deleting a document removes its metadata and ciphertext, but backups and filesystem remnants may persist. Secure erasure is not guaranteed.

## Other secrets
- `FLASK_SECRET_KEY` protects Flask sessions. If omitted, a random local secret is generated in `instance/flask_secret.key`.
- `AUDIT_KEY` authenticates audit records. If omitted, a value derived from the Flask secret is used. Production should configure a separate random secret and protect it independently.

## Important limitation
Loss of the master key makes stored documents unrecoverable. Anyone who obtains both the database and master key can decrypt documents. Use a KMS/HSM or equivalent managed key service for production.
