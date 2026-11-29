# Secure Document Management System (SDMS)

A secure web-based document management system developed as a semester project for **Information Security (CS3002)**.

The system provides secure document uploading, storage, retrieval, sharing, and access management. It uses encryption to protect stored documents, access control to prevent unauthorized access, integrity verification to detect modifications, and audit logging to maintain records of user activities.

---

## 1. Project Overview

The Secure Document Management System (SDMS) is designed to demonstrate how information security principles can be applied to a document management application.

Traditional document storage systems may expose sensitive information if unauthorized users gain access to stored files or application resources.

This project addresses these risks through:

- User authentication and session management.
- Role-based and document-level access control.
- AES-256-GCM encryption for document protection.
- Secure storage of encrypted documents.
- SHA-256 integrity verification.
- Document sharing and permission revocation.
- HMAC-based audit logging.

The primary objective is to maintain the **Confidentiality, Integrity, and Availability (CIA)** of managed documents.

## 2. Project Objectives

The main objectives are:

1. Develop a secure document management web application.
2. Authenticate users before allowing access to protected resources.
3. Encrypt documents before storing them on the server.
4. Prevent unauthorized users from accessing other users' documents.
5. Implement document-level permissions for sharing.
6. Detect unauthorized modifications to stored documents.
7. Maintain an audit trail of important system activities.
8. Test the application against common security threats.

## 3. Key Features

### 3.1 User Authentication

- Secure login functionality.
- Session-based user authentication.
- Different user accounts and roles.
- Protected application operations.

### 3.2 Document Management

Authenticated users can:

- Upload documents.
- View their available documents.
- Download documents.
- Delete documents.
- Share documents with other users.
- Manage document permissions.

### 3.3 Document Encryption

Documents are encrypted before being stored on the server.

The project uses:

- **AES-256-GCM:** Authenticated encryption for document confidentiality and integrity.
- **Data Encryption Key (DEK):** A document-specific encryption key.
- **Key Wrapping:** Protects the document encryption key using a master key.
- **SHA-256:** Used for document integrity verification.

The original document is not stored as a directly readable plaintext file in the encrypted storage directory.

### 3.4 Access Control

The system implements document-level authorization.

Supported access levels include:

| Role / Permission | Description |
|---|---|
| Admin | Administrative access |
| Owner | Manages owned documents |
| Viewer | Can access shared documents for viewing/downloading |
| Editor | Has editing-level permission where supported by the application |

The server checks permissions before allowing protected document operations.

### 3.5 Document Sharing

- Document owners can share documents with other registered users.
- Sharing permissions can be assigned.
- Owners can revoke previously granted permissions.
- Revoked users cannot access the document through the application.

**Note:** Revoking access does not delete copies that another user downloaded before revocation.

### 3.6 Integrity Verification

The system uses SHA-256 hashing and authenticated encryption to help detect unauthorized document modifications.

If an encrypted document is modified, the application should reject the corrupted document instead of returning it as a valid download.

### 3.7 Audit Logging

Important user activities are recorded in the audit logs.

Examples include:

- Document uploads.
- Document downloads.
- Document deletions.
- Document sharing.
- Permission-related activities.

The audit mechanism uses an HMAC-based linked chain to help detect unauthorized changes to recorded audit entries.

---

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Client-side interactions |
| AES-256-GCM | Document encryption |
| SHA-256 | Integrity verification |
| HMAC | Audit log integrity |
| Pytest | Automated testing |
| Git & GitHub | Version control and collaboration |

---

## 5. System Architecture

The application follows a web-based client-server architecture.

### Main Components

**1. User Interface**

Users interact with the system through a web browser.

**2. Flask Application**

The Flask backend receives requests and coordinates authentication, authorization, document management, encryption, and audit logging.

**3. Authentication Module**

Verifies user credentials and manages authenticated sessions.

**4. Authorization Module**

Checks whether a user has permission to perform a requested operation on a document.

**5. Document Management Module**

Handles document uploading, downloading, deletion, sharing, and permission revocation.

**6. Cryptographic Module**

Responsible for encryption, decryption, key wrapping, and integrity verification.

**7. SQLite Database**

Stores application information such as:

- User accounts and roles.
- Document metadata.
- Wrapped document encryption keys.
- Encryption-related nonces.
- Sharing permissions.
- Audit records.

**8. Encrypted File Storage**

Stores encrypted document files separately from the database.

**9. Master Key**

Used to protect document encryption keys through key wrapping and unwrapping.

### Architecture Flow

```text
              USERS
                |
                v
          WEB BROWSER
                |
                v
        FLASK APPLICATION
                |
      +---------+----------+
      |         |          |
      v         v          v
 Authentication Access   Document
   Module      Control   Management
                 |          |
                 +-----+----+
                       |
                       v
               CRYPTOGRAPHIC
                  MODULE
                       |
             +---------+---------+
             |                   |
             v                   v
        SQLite Database    Encrypted Storage
             |
             v
         Audit Logs

        Master Key
             |
             v
       Key Protection
```

---

## 6. Security Design

### 6.1 Confidentiality

Documents are encrypted before being written to the storage directory.

If only the encrypted storage files are exposed, their plaintext contents cannot be read directly.

However, if the database and master key are also compromised, an attacker may be able to decrypt the documents.

### 6.2 Integrity

The application uses authenticated encryption and SHA-256-based verification to detect unauthorized modifications.

### 6.3 Availability

Authenticated users can access their documents according to their permissions, provided that the application, database, encryption keys, and storage remain available.

### 6.4 Key Management

The system uses document-specific encryption keys (DEKs).

These keys are protected using a master key rather than being stored as directly usable plaintext keys in the database.

**Important:** The master key must be protected and must not be committed to the public GitHub repository.

### 6.5 Authorization

Authorization checks are performed on the server side.

A user should not be able to gain access to another user's document simply by changing a document identifier in a request.

---

## 7. Project Structure

The project is organized into application modules, database resources, encrypted storage, and security tests.

```text
secure-document-management-system/
│
├── app/
│   ├── __init__.py
│   ├── db.py
│   └── ...
│
├── database/
│   └── app.sqlite3
│
├── storage/
│   └── *.enc
│
├── tests/
│   ├── conftest.py
│   └── test_security.py
│
├── run.py
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** This is a simplified overview. The exact files and additional modules may vary according to the current repository version.

### Important Directories

| Directory | Purpose |
|---|---|
| `app/` | Flask application and backend modules |
| `database/` | SQLite database |
| `storage/` | Encrypted document files |
| `tests/` | Automated security tests |

---

## 8. Installation and Setup Instructions

Follow these steps to run the project locally.

### Prerequisites

Install the following software:

- Python 3
- pip (Python package installer)
- Git (optional, for cloning the repository)
- A modern web browser

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Move into the project directory:

```bash
cd secure-document-management-system
```

If you have downloaded the ZIP file instead, extract it and open the extracted project folder in your terminal.

### Step 2: Create a Virtual Environment

```bash
py -m venv .venv
```

### Step 3: Activate the Virtual Environment

For Windows CMD:

```cmd
.venv\Scripts\activate
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
py -m pip install -r requirements.txt
```

This installs the Python packages required by the application.

### Step 5: Configure Security Settings

Before running the application:

- Configure the master key using the application's supported configuration method.
- Keep secret keys outside the public repository.
- Do not use real confidential documents during testing.
- Do not publish production credentials or database files containing real user information.

Refer to the application configuration and source code for the exact master-key configuration method.

### Step 6: Run the Application

```bash
py run.py
```

After starting the Flask application, open:

```text
http://127.0.0.1:5000
```

The application should now be accessible through your browser.

---

## 9. Demo Accounts and Test Data

The following accounts are provided for local demonstration and security testing.

| Username | Password | Purpose |
|---|---|---|
| admin | Admin123! | Administrative testing |
| alice | Alice123! | Document owner testing |
| bob | Bob123! | Viewer and sharing testing |
| charlie | Charlie123! | Unauthorized access testing |

**Warning:** These are demonstration credentials, not secure production credentials. Change or remove them before any public deployment.

### Recommended Test Documents

Use dummy documents containing no real confidential information.

Example test data:

**File 1: `sample-document.txt`**

```text
This is a sample document for testing
the Secure Document Management System.

Document Owner: Alice
Document Type: Testing
Classification: Dummy Data

No real confidential information is included.
```

**File 2: `integrity-test.txt`**

```text
This document is created for testing
document integrity verification.

Test Purpose: External Modification Detection
```

**File 3: `storage-test.txt`**

```text
MY_SECRET_STORAGE_TEST_2026

This is dummy content used to verify
that plaintext is not directly stored
inside the encrypted storage directory.
```

These files are only for testing the application's security features.

---

## 10. Running Automated Tests

The project includes automated tests using Pytest.

### Step 1: Activate the Virtual Environment

```cmd
.venv\Scripts\activate
```

### Step 2: Run the Tests

```bash
py -m pytest -q
```

The test suite checks the implemented application behavior.

### Expected Result

A successful test execution should display a result similar to:

```text
........
8 passed
```

The exact execution time may vary.

**Note:** Automated tests do not replace manual security testing. Both are important for evaluating the application.

---

## 11. Security Testing and Attack Scenarios

The project evaluates the system against the following security scenarios.

### Test 1: Unauthorized Document Access

**Objective:** Verify that users cannot access documents without permission.

**Procedure:**

1. Log in as Alice.
2. Upload a private document.
3. Log out.
4. Log in as Bob.
5. Attempt to access Alice's private document.

**Expected Result:** The unauthorized request should be rejected.

### Test 2: Identifier Manipulation

**Objective:** Test whether changing a document identifier allows unauthorized access.

**Procedure:**

1. Log in as Bob.
2. Attempt to access Alice's document by changing the document ID in the request.
3. Observe the server response.

**Expected Result:** The application should reject access to documents for which Bob has no permission.

### Test 3: Storage Exposure

**Objective:** Verify that documents are not directly readable in the storage directory.

**Procedure:**

1. Upload a dummy text document.
2. Locate its encrypted file in the `storage/` directory.
3. Search the encrypted file for the unique plaintext marker.

**Expected Result:** The plaintext marker should not be found in the encrypted file.

### Test 4: External Document Modification

**Objective:** Verify that unauthorized modification of an encrypted document is detected.

**Procedure:**

1. Upload `integrity-test.txt`.
2. Stop the Flask application.
3. Back up the original encrypted file.
4. Modify one byte of the encrypted file.
5. Restart the application.
6. Attempt to download the modified document.

**Expected Result:** The application should reject the corrupted document instead of returning it as a valid file.

### Test 5: Privilege Misuse

**Objective:** Verify that a user cannot perform owner-only operations using a lower permission level.

**Procedure:**

1. Alice shares a document with Bob as a viewer.
2. Bob logs in.
3. Bob attempts to perform an owner-only operation, such as deleting Alice's document.

**Expected Result:** The application should reject the unauthorized operation.

### Test 6: Permission Revocation

**Objective:** Verify that revoked users lose access to shared documents.

**Procedure:**

1. Alice shares a document with Bob.
2. Bob accesses the shared document.
3. Alice revokes Bob's permission.
4. Bob attempts to access the document again.

**Expected Result:** Bob should no longer be able to access the document through the application.

### Test 7: Audit Log Tampering

**Objective:** Verify that unauthorized modification of audit records can be detected.

**Procedure:**

1. Generate some application activities.
2. Stop the application.
3. Back up the SQLite database.
4. Modify an existing audit log entry.
5. Restart the application.
6. Verify the audit chain using the application's audit verification mechanism.

**Expected Result:** The audit verification mechanism should detect the modified audit entry.

---

## 12. Security Considerations

The following security practices should be followed:

- Never commit master keys or real passwords to GitHub.
- Never upload real confidential documents to the test environment.
- Use dummy accounts and test documents.
- Keep encrypted storage separate from public web resources.
- Perform authorization checks on the server.
- Keep backups before performing destructive security tests.
- Restore modified test files and databases after testing.
- Use secure configuration before deployment.

---

## 13. Known Limitations

This project is an academic security prototype and is not intended to be used as a production-ready enterprise document management system.

Current limitations include:

1. No multi-factor authentication (MFA).
2. No integration with a dedicated Key Management Service (KMS).
3. No automated master-key rotation.
4. Master-key protection depends on server-side configuration.
5. No external immutable audit-log backup or remote anchoring.
6. No integrated malware scanning for uploaded documents.
7. Revocation cannot recall documents already downloaded by authorized users.
8. Production deployment hardening and monitoring are outside the current prototype scope.

These limitations provide opportunities for future improvements.

---

## 14. Future Improvements

Possible future enhancements include:

- Multi-factor authentication.
- Integration with cloud-based key management services.
- Automated key rotation.
- Stronger audit-log protection using remote immutable storage.
- Malware scanning for uploaded documents.
- Improved monitoring and alerting.
- Secure cloud deployment.
- Additional security testing and penetration testing.

---

## 15. Team Contributions

This project is developed collaboratively by a team of three students.

| Team Member | Contribution |
|---|---|
| Member 1 | [Add name and actual contribution] |
| Member 2 | [Add name and actual contribution] |
| Member 3 | [Add name and actual contribution] |

Each team member should contribute through their own GitHub account and understand the complete project implementation.

---

## 16. Repository Contents

The GitHub repository contains:

- Application source code.
- Database-related resources.
- Automated security tests.
- Setup and execution instructions.
- Dummy test data without real confidential information.
- Project documentation.

Do not upload real passwords, master keys, private documents, or sensitive database backups.

---

## 17. Conclusion

The Secure Document Management System demonstrates the practical application of information security principles in a web-based document management environment.

By combining document encryption, user authentication, document-level access control, integrity verification, permission management, and audit logging, the system provides a foundation for protecting digital documents against common security threats.

The project also demonstrates how security mechanisms can be evaluated through automated tests and controlled adversarial scenarios.

---
