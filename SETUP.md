# QuMail MVP - Setup and Installation Guide

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Running the Application](#running-the-application)
6. [Usage Guide](#usage-guide)
7. [Troubleshooting](#troubleshooting)

---

## Overview

**QuMail** is a Quantum Secure Email Client Application that integrates multiple encryption security levels:
- **Level 1**: Quantum Secure (One-Time Pad with QKD keys)
- **Level 2**: Quantum-aided AES-256
- **Level 3**: Post-Quantum Cryptography (ML-KEM + ML-DSA)
- **Level 4**: No Security (Plaintext)

The application consists of three main components:
1. **Key Manager (KM) Simulator** - Simulates ETSI GS QKD 014 compliant key distribution
2. **EncryptionManager Module** - Handles all cryptographic operations
3. **QuMail Desktop Application** - PyQt6-based GUI client

---

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB
- **Storage**: 500MB free space

### Email Account Requirements
For Gmail users, you need:
1. A Gmail account
2. **App Password** (NOT your regular Gmail password)
   - Enable 2-Factor Authentication on your Google account
   - Generate an App Password at: https://myaccount.google.com/apppasswords
   - Select "Mail" as the app and your device as the device type
   - Google will generate a 16-character password - save this!

For other email providers:
- IMAP and SMTP access must be enabled
- Use provider's IMAP/SMTP server addresses

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Seeker220/sih-pvt.git
cd sih-pvt
```

### Step 2: Create a Virtual Environment (Recommended)

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages including:
- PyQt6 (GUI framework)
- FastAPI & Uvicorn (Key Manager server)
- kyber-py & dilithium-py (Post-Quantum Cryptography)
- cryptography (AES encryption)
- requests (HTTP client)

### Step 4: Verify Installation

```bash
python -c "import PyQt6; from pqcrypto import PQCrypto; print('Installation successful!')"
```

If you see "Installation successful!", you're ready to go!

---

## Configuration

### No External Services Required!

**Good news**: You do NOT need to set up any external services like Vercel, Supabase, or cloud databases. Everything runs locally on your machine.

The Key Manager (KM) server runs locally and simulates a real QKD system.

---

## Running the Application

### Step 1: Start the Key Manager Server

Open a **new terminal window** (keep it running while using QuMail):

```bash
# Make sure you're in the virtual environment
cd sih-pvt
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Start the Key Manager
python key_manager/key_manager.py
```

You should see:
```
============================================================
Key Manager Simulator
ETSI GS QKD 014 Compliant
============================================================
Starting server on http://localhost:8001
API Documentation: http://localhost:8001/docs
============================================================
INFO:     Started server process [...]
INFO:     Uvicorn running on http://0.0.0.0:8001
```

**Keep this terminal window open!** The Key Manager must run in the background.

You can verify it's working by opening http://localhost:8001/docs in your browser.

### Step 2: Launch QuMail Desktop Application

Open a **second terminal window**:

```bash
# Navigate to project directory
cd sih-pvt
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Launch QuMail GUI
python qumail/qumail_app.py
```

The QuMail login window should appear!

---

## Usage Guide

### First Time Setup

1. **Login Window** will appear with the following fields:

   - **Email Address**: Your full email (e.g., `yourname@gmail.com`)
   - **App Password**: Your 16-character Gmail App Password (e.g., `abcd efgh ijkl mnop`)
   - **IMAP Server**: `imap.gmail.com` (pre-filled for Gmail)
   - **SMTP Server**: `smtp.gmail.com` (pre-filled for Gmail)
   - **KM Server URL**: `http://localhost:8001` (pre-filled)

2. Click **Login**

   - QuMail will test your email connection
   - If successful, the main window opens
   - PQC keys are automatically generated for your account (stored in `~/.qumail/keys/`)

### Sending Secure Emails

1. Click the **"Compose"** button in the main window

2. Fill in the compose form:
   - **To**: Recipient's email address
   - **Subject**: Email subject line
   - **Security Level**: Choose from dropdown:
     - Level 1: Quantum Secure (OTP) - Uses Key Manager
     - Level 2: Quantum-aided AES - Uses Key Manager
     - Level 3: Post-Quantum Crypto (PQC) - ⚠️ Requires recipient's public keys
     - Level 4: No Security - Plaintext
   - **Message**: Type your message

3. Click **"Send"**

**Recommendation for MVP**: Use **Level 1, 2, or 4** for testing. Level 3 requires key exchange setup.

### Reading Emails

1. The inbox shows all emails with their security level in brackets

2. Click **"Refresh"** to fetch new emails

3. **Double-click any email** to view it

4. QuMail automatically attempts to decrypt encrypted emails:
   - Level 1 & 2: Fetches keys from Key Manager
   - Level 4: Displays plaintext
   - Failed decryption shows the encrypted payload

### Security Levels Explained

| Level | Name | Description | Use Case |
|-------|------|-------------|----------|
| 1 | Quantum Secure (OTP) | One-Time Pad using quantum keys from KM | Maximum theoretical security |
| 2 | Quantum-aided AES | AES-256 encryption with quantum-derived keys | Fast, quantum-resistant symmetric encryption |
| 3 | Post-Quantum Crypto | ML-KEM + ML-DSA (NIST standards) | Digital signatures + quantum-safe key exchange |
| 4 | No Security | Plaintext | Testing or non-sensitive messages |

---

## Testing the Complete Workflow

### Test Scenario: Send Email to Yourself

1. **Start Key Manager** (Terminal 1):
   ```bash
   python key_manager/key_manager.py
   ```

2. **Launch QuMail** (Terminal 2):
   ```bash
   python qumail/qumail_app.py
   ```

3. **Login** with your Gmail credentials

4. **Compose** a new email:
   - To: Your own email address
   - Subject: "Test QuMail Level 2 Encryption"
   - Security Level: Level 2
   - Message: "Hello from QuMail!"
   - Click Send

5. **Refresh** inbox (wait 10-20 seconds for email to arrive)

6. **View** the email - it should decrypt automatically!

---

## Troubleshooting

### Email Login Issues

**Problem**: "Authentication failed" or "Login failed"

**Solutions**:
1. Verify you're using an **App Password**, not your regular Gmail password
2. Ensure 2-Factor Authentication is enabled on your Google account
3. Generate a new App Password if the old one doesn't work
4. Check that "Less secure app access" is not blocking you (though App Passwords should bypass this)

### Key Manager Connection Error

**Problem**: "Failed to fetch key from Key Manager"

**Solutions**:
1. Ensure Key Manager is running: http://localhost:8001/docs should load
2. Check that the KM URL in login is exactly: `http://localhost:8001`
3. Restart the Key Manager server
4. Check for port conflicts (another app using port 8001)

### PyQt6 Import Error

**Problem**: "No module named 'PyQt6'"

**Solutions**:
```bash
# Reinstall PyQt6
pip uninstall PyQt6
pip install PyQt6
```

On Linux, you may need system dependencies:
```bash
sudo apt-get install python3-pyqt6
```

### Email Not Received

**Problem**: Sent email doesn't appear in inbox

**Solutions**:
1. Wait 30-60 seconds for email to process
2. Check Spam/Junk folder
3. Try sending to a different email address
4. Verify SMTP settings are correct

### Decryption Failed

**Problem**: "Decryption failed" when viewing email

**Possible Causes**:
1. Level 1 or 2: Key Manager not running or different key generated
2. Level 3: Recipient keys not available
3. Email was sent with a different account's keys

**For MVP Testing**: Stick to Level 1, 2, or 4. These work reliably without key exchange.

---

## Project Structure

```
sih-pvt/
├── key_manager/
│   ├── key_manager.py          # ETSI GS QKD 014 simulator
│   └── requirements.txt
├── qumail/
│   ├── qumail_app.py           # Desktop GUI application
│   └── encryption_manager.py   # Master crypto module
├── pqcrypt_module/
│   ├── pqcrypto.py            # PQC implementation
│   ├── keygen.py
│   ├── encrypt_message.py
│   └── decrypt_message.py
├── requirements.txt            # All dependencies
├── SETUP.md                    # This file
└── README.md
```

---

## Key Storage

User keys are automatically stored in:
- **Windows**: `C:\Users\<username>\.qumail\keys\`
- **macOS/Linux**: `~/.qumail/keys/`

Files include:
- `<username>_private_keys.json` (Keep secret!)
- `<username>_public_keys.json` (Can be shared)

### Key Manager Persistent Storage (MVP)

**New in this version**: The Key Manager now stores quantum keys persistently to disk, simulating real QKD hardware behavior.

**Features**:
- Keys are automatically saved to `key_manager/key_storage.json`
- Encrypted at rest using AES-256-GCM
- Keys persist across server restarts
- Level 1 and Level 2 encrypted messages remain readable after restart

**Configuration** (via environment variables):
```bash
# Enable/disable persistence (default: enabled)
export ENABLE_PERSISTENCE=true

# Custom storage path (default: key_manager/key_storage.json)
export KEY_STORAGE_PATH=/path/to/storage.json

# Master key password (default: built-in for MVP)
export MASTER_KEY_PASSWORD=your-secure-password
```

**Security Notes**:
- ⚠️ For MVP demo purposes, the master key is hardcoded
- 🔒 In production, use secure key management (HSM, vault, etc.)
- 📝 This simulates how a real QKD system would store keys locally
- 🔄 Keys are encrypted before saving and decrypted on load

**How it works**:
1. When a quantum key is generated (Level 1 or 2), it's saved to disk
2. The storage file is encrypted with AES-256-GCM
3. On server restart, keys are automatically loaded from disk
4. Both sender and receiver get the same key, even after restart

---

## API Documentation

While the Key Manager is running, visit:
- **API Docs**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/api/v1/health

---

## Development Notes

### Testing Individual Components

**Test Key Manager**:
```bash
python key_manager/key_manager.py
# Visit http://localhost:8001/docs
```

**Test EncryptionManager**:
```bash
cd qumail
python
>>> from encryption_manager import EncryptionManager
>>> em = EncryptionManager()
>>> encrypted = em.encrypt("Hello", 4)
>>> em.decrypt(encrypted, 4)
'Hello'
```

**Test PQCrypto Module**:
```bash
cd pqcrypt_module
python keygen.py testuser
python encrypt_message.py testuser testuser "Hello World"
python decrypt_message.py testuser testuser encrypted_message_from_testuser_to_testuser.json
```

---

## Security Considerations

⚠️ **Important**: This is a **Minimum Viable Product (MVP)** for demonstration purposes.

**MVP Persistent Storage**: 
- The Key Manager now stores quantum keys to disk (encrypted with AES-256)
- This simulates how real QKD hardware maintains keys in secure storage
- Keys persist across server restarts, ensuring encrypted messages remain readable
- Storage file: `key_manager/key_storage.json` (encrypted, do not edit manually)

For production use, you must:
1. Implement secure key storage (hardware security modules)
2. Use a real QKD system instead of the simulator
3. Implement proper key distribution infrastructure
4. Add certificate validation for email servers
5. Implement secure key exchange for Level 3 (PQC)
6. Add proper error handling and logging
7. Conduct security audits
8. Use proper secret management for the master encryption key (vault, HSM)

---

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the API documentation at http://localhost:8001/docs
3. Check the terminal output for error messages
4. Ensure all prerequisites are met

---

## Credits

**SIH 2025 Team**
- Problem Statement: SIH25179
- Technology: Quantum Security & Post-Quantum Cryptography
- Standards: ETSI GS QKD 014, FIPS 203, FIPS 204

---

## Next Steps for Full Product

1. **Key Exchange Protocol**: Implement public key infrastructure for Level 3
2. **File Attachments**: Add support for encrypting email attachments
3. **Multi-recipient**: Support for group emails with shared keys
4. **Key Rotation**: Automatic key refresh from KM
5. **Mobile App**: iOS/Android clients
6. **Web Interface**: Browser-based email client
7. **Integration**: Support for Outlook, Yahoo Mail, etc.

---

**You're all set! Enjoy using QuMail - Quantum Secure Email Client! 🚀🔐**
