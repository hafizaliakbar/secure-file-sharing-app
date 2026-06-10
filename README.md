# Secure File Sharing App

A desktop application for **end-to-end encrypted file sharing**, built in Python. Files are encrypted per-recipient using hybrid AES-256-GCM + RSA-2048 cryptography, with multi-factor authentication, integrity verification, and tamper-evident audit logging.

> Built as the Information Security final project at COMSATS University Islamabad (Lahore Campus) by **Hafiz Ali Akbar** and **Fakeha Mazhar**.

## Screenshots

<img width="1919" height="1044" alt="image" src="https://github.com/user-attachments/assets/5b103b37-0c0c-48de-9cba-4c9d083a4ac9" />
<img width="1919" height="1043" alt="image" src="https://github.com/user-attachments/assets/a70db60a-0803-4f03-981b-47c97daea8bd" />


## Features

- **User registration & login** backed by SQLite, with SHA-512 salted password hashing
- **Multi-factor authentication** via 6-digit email OTP
- **Per-recipient file encryption** — encrypt a file so only the intended recipient can open it
- **Secure package creation & import** — share encrypted bundles with metadata
- **Integrity verification** — SHA-512 hashes detect any tampering
- **Audit logging** — every security-relevant action is recorded
- **Admin panel** — user management and password resets
- **Modern dark-theme GUI** built with CustomTkinter

## Security Design

| Concern | Approach |
|---|---|
| Confidentiality | Hybrid encryption: file content encrypted with AES-256-GCM; the AES key is encrypted with the recipient's RSA-2048 public key, so only their private key can recover it |
| Authentication | SHA-512 password hashing with per-user salt; email OTP as a second factor |
| Integrity | SHA-512 file hashes verified on decryption; AES-GCM provides authenticated encryption |
| Authorization | Files are encrypted per recipient — possession of the ciphertext alone is useless without the matching private key |
| Accountability | Append-only audit log of logins, encryptions, decryptions, and admin actions |
| Secrets management | No credentials in source code — SMTP credentials are read from environment variables (see `.env.example`) |

**Known limitations (honest threat-model notes):** private keys are stored unencrypted on the local machine (no passphrase protection or HSM); OTP delivery depends on email security; the SQLite database is not encrypted at rest. These are documented as future hardening work.

## Project Structure

```
secure-file-sharing-app/
├── main.py                     # Application entry point
├── admin_panel.py              # Admin user-management panel
├── demo.py                     # Scripted demo of core flows
├── config.json                 # App configuration (paths, security settings, UI)
├── gui/
│   └── main_gui.py             # CustomTkinter interface
└── core_modules/
    ├── authentication/         # Login, registration, email OTP (MFA)
    ├── encryption_decryption/  # AES-256-GCM + RSA-2048 hybrid encryption
    ├── file_sharing/           # Secure package creation and import
    ├── integrity_verification/ # SHA-512 integrity checks
    └── audit_logging/          # Tamper-evident activity log
```

## Getting Started

**Requirements:** Python 3.10+

```bash
# 1. Clone and enter the project
git clone https://github.com/<your-username>/secure-file-sharing-app.git
cd secure-file-sharing-app

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure email OTP (required for MFA)
#    See .env.example — set SFS_SENDER_EMAIL and SFS_SENDER_PASSWORD
#    using a Gmail App Password.

# 4. Run
python main.py
```

The SQLite database and key folders are created automatically on first run.

## Tech Stack

Python · PyCryptodome (AES-256-GCM, RSA-2048, SHA-512) · CustomTkinter · SQLite
