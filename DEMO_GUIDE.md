# QuMail Security Levels - Comprehensive Demo Guide

This guide provides step-by-step instructions for demonstrating and testing all 4 security levels in QuMail.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Setup](#setup)
3. [Level 4: No Security (Plaintext)](#level-4-no-security-plaintext)
4. [Level 1: Quantum Secure (OTP)](#level-1-quantum-secure-otp)
5. [Level 2: Quantum-aided AES](#level-2-quantum-aided-aes)
6. [Level 3: Post-Quantum Cryptography (PQC)](#level-3-post-quantum-cryptography-pqc)
7. [How Decryption Works](#how-decryption-works)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, ensure you have:
- Python 3.8 or higher installed
- All dependencies installed: `pip install -r requirements.txt`
- At least one Gmail account with App Password configured
- Key Manager running: `python key_manager/key_manager.py`

### Gmail App Password Setup
1. Enable 2-Factor Authentication on your Google account
2. Go to https://myaccount.google.com/apppasswords
3. Generate a new App Password for "Mail"
4. Save the 16-character password (you'll need it for login)

---

## Setup

### 1. Start the Key Manager (Required for Levels 1 & 2)

```bash
# Terminal 1
cd /path/to/sih-pvt
python key_manager/key_manager.py
```

You should see:
```
============================================================
Key Manager Simulator
ETSI GS QKD 014 Compliant
============================================================
Starting server on http://localhost:8001
```

Keep this terminal running.

### 2. Start QuMail Application

```bash
# Terminal 2
cd /path/to/sih-pvt
python qumail/qumail_app.py
```

### 3. Login to QuMail

1. Enter your Gmail address (e.g., `yourname@gmail.com`)
2. Enter your Gmail App Password (16 characters, no spaces)
3. IMAP Server: `imap.gmail.com` (default)
4. SMTP Server: `smtp.gmail.com` (default)
5. KM Server URL: `http://localhost:8001` (default)
6. Click **Login**

---

## Level 4: No Security (Plaintext)

**Purpose**: Send emails without any encryption, exactly like regular email.

### Demo Steps:

1. **Compose Email**
   - Click **Compose** button in QuMail
   - Enter recipient email (can be any email address)
   - Subject: `Test Mail - Level 4`
   - Message: `Hello!\nThis is level 4 test mail`
   - Security Level: Select **"Level 4: No Security"**
   - Click **Send**

2. **Verify on Recipient Side**
   - Login to the recipient email account
   - Check inbox for the email
   - **Expected Result**: 
     - Subject appears as: `Test Mail - Level 4`
     - Body appears as plain text: `Hello!\nThis is level 4 test mail`
     - No encryption or encoding visible

3. **What Happens Behind the Scenes**
   - QuMail sends the message exactly as typed
   - No base64 encoding, no JSON wrapping
   - Message is sent as plain MIME text
   - Recipient sees the message in plain text
   - Security Level header `X-QuMail-Security-Level: 4` is added (but hidden from most clients)

### Use Cases for Level 4:
- Non-sensitive information
- Compatibility testing
- Communication with users who don't have QuMail
- Quick messages that don't require security

---

## Level 1: Quantum Secure (OTP)

**Purpose**: Use One-Time Pad encryption with quantum keys from the Key Manager for perfect secrecy.

### Important Notes:
- Both sender and recipient need to be registered with the same Key Manager
- In this MVP, the Key Manager generates synchronized keys for user pairs
- This simulates a real QKD system where quantum keys are distributed

### Demo Steps:

1. **Setup Scenario**
   - For this demo, you can either:
     - **Option A**: Send to another QuMail user on a different computer (real test)
     - **Option B**: Send to yourself to test the encryption (simulation)

2. **Compose Email**
   - Click **Compose** button in QuMail
   - Enter recipient email (e.g., `recipient@gmail.com`)
   - Subject: `Test Mail - Level 1`
   - Message: `Hello! This is a Quantum Secure message using Level 1 OTP encryption.`
   - Security Level: Select **"Level 1: Quantum Secure (OTP)"**
   - Click **Send**

3. **Verify Encrypted Message**
   - Check recipient's email inbox
   - **Expected Result**:
     - Subject appears as: `Test Mail - Level 1`
     - Body is encrypted, showing something like:
       ```
       eyJ2ZXJzaW9uIjogIjEuMC4wIiwgImxldmVsIjogMSwgImFsZ29yaXRobSI6ICJPV...
       ```
     - This is a base64-encoded JSON structure containing:
       - Version information
       - Security level (1)
       - Algorithm (OTP)
       - Key ID (derived from sender/recipient emails)
       - Encrypted ciphertext

4. **Decrypt on Recipient's QuMail**
   - Recipient opens QuMail on their computer
   - Logs in with their credentials
   - Refreshes inbox
   - Double-clicks the email
   - **Expected Result**: QuMail automatically decrypts and shows:
     ```
     [DECRYPTED - Level 1]
     
     Hello! This is a Quantum Secure message using Level 1 OTP encryption.
     ```

### How Level 1 Works:

1. **Key Generation**:
   - When you send to `alice@test.com` from `bob@test.com`
   - QuMail creates a key ID: `alice_at_test_com-bob_at_test_com`
   - Requests a quantum key from Key Manager at `http://localhost:8001/api/v1/keys/alice_at_test_com-bob_at_test_com/dec_keys`

2. **Encryption**:
   - Message is XORed with the quantum key (One-Time Pad)
   - Result is base64-encoded along with metadata

3. **Decryption**:
   - Recipient's QuMail detects Level 1 encryption
   - Requests the same key from Key Manager using the key ID
   - XORs the ciphertext with the key to recover the message

### Simulation Mode (Current MVP):

In this MVP, we're simulating QKD:
- The Key Manager generates cryptographically secure random keys
- Keys are synchronized for each user pair
- Both sender and recipient get the same key for the same key ID
- This simulates the quantum key distribution process

**To verify it's working:**
- Check Key Manager logs to see key requests
- The same key is used for encryption and decryption
- If keys don't match, decryption will fail with garbled output

---

## Level 2: Quantum-aided AES

**Purpose**: Use AES-256 encryption with quantum-derived keys for fast, secure encryption.

### Demo Steps:

1. **Compose Email**
   - Click **Compose** button in QuMail
   - Enter recipient email
   - Subject: `Test Mail - Level 2`
   - Message: `Hello! This is an AES-256 encrypted message with quantum-derived keys.`
   - Security Level: Select **"Level 2: Quantum-aided AES"**
   - Click **Send**

2. **Verify Encrypted Message**
   - Check recipient's email inbox
   - **Expected Result**:
     - Subject appears as: `Test Mail - Level 2`
     - Body is encrypted with base64-encoded JSON:
       ```
       eyJ2ZXJzaW9uIjogIjEuMC4wIiwgImxldmVsIjogMiwgImFsZ29yaXRobSI6ICJB...
       ```
     - Contains: version, level (2), algorithm (AES-256-CBC), key ID, IV, and ciphertext

3. **Decrypt on Recipient's QuMail**
   - Open email in recipient's QuMail
   - **Expected Result**: Automatically decrypted to show:
     ```
     [DECRYPTED - Level 2]
     
     Hello! This is an AES-256 encrypted message with quantum-derived keys.
     ```

### How Level 2 Works:

1. **Key Derivation**:
   - Like Level 1, requests a quantum key from Key Manager
   - Uses the quantum key to derive an AES-256 key

2. **Encryption**:
   - Generates a random IV (Initialization Vector)
   - Encrypts message with AES-256 in CBC mode
   - Packages ciphertext, IV, and metadata in JSON

3. **Decryption**:
   - Retrieves the same quantum key from Key Manager
   - Derives the AES key
   - Decrypts using AES-256-CBC with the provided IV

### Key Differences from Level 1:
- **Performance**: Much faster for large messages
- **Security**: Computationally secure (vs. information-theoretically secure in Level 1)
- **Practical**: Better for everyday use
- **Quantum-Resistant**: Keys are derived from quantum source

---

## Level 3: Post-Quantum Cryptography (PQC)

**Purpose**: Use NIST-standardized post-quantum algorithms for quantum-resistant asymmetric encryption.

### Important: PQC Toolkit Required

Level 3 requires manual key management. You must:
1. Generate keypairs for both sender and recipient
2. Exchange public keys (keep private keys secret)
3. Provide recipient's public key when composing

### Demo Steps:

#### Step 1: Generate Keypairs

**For Alice (Sender):**
```bash
cd /path/to/sih-pvt
python pqc_toolkit.py generate alice --output-dir ~/qumail_keys
```

Output:
```
============================================================
  Generating PQC Keypair for: alice
  Security Level: 512
============================================================

Generating keys... (this may take a moment)
✓ Keys generated successfully!

  Public Keys:  /home/user/qumail_keys/alice_public_keys.json
  Private Keys: /home/user/qumail_keys/alice_private_keys.json

============================================================
  IMPORTANT: Keep your private keys safe!
  Share ONLY your public keys file with others.
============================================================
```

**For Bob (Recipient):**
```bash
python pqc_toolkit.py generate bob --output-dir ~/qumail_keys
```

#### Step 2: Exchange Public Keys

In a real scenario:
1. Alice sends `alice_public_keys.json` to Bob (via email, USB, etc.)
2. Bob sends `bob_public_keys.json` to Alice
3. Both keep their private keys secure

For testing on one computer, you already have both files.

#### Step 3: Send Encrypted Email

1. **Compose Email in QuMail**
   - Click **Compose**
   - Enter recipient email: `bob@example.com`
   - Subject: `Test Mail - Level 3`
   - Message: `Hello Bob! This is a PQC-encrypted message using ML-KEM-512 + ML-DSA.`
   - Security Level: Select **"Level 3: Post-Quantum Crypto (PQC)"**
   
2. **Provide Recipient's Public Key**
   - The "Recipient PQC Public Key" field appears
   - Click **Browse...** button
   - Select Bob's public key file: `bob_public_keys.json`
   - Click **Send**

3. **Verify Encrypted Message**
   - Check Bob's email inbox
   - **Expected Result**:
     - Subject: `Test Mail - Level 3`
     - Body is encrypted:
       ```
       eyJ2ZXJzaW9uIjogIjEuMC4wIiwgImxldmVsIjogMywgImFsZ29yaXRobSI6ICJN...
       ```
     - Contains: version, level (3), algorithm (ML-KEM-512+ML-DSA), security level, KEM ciphertext, encrypted message, and signature

#### Step 4: Decrypt with PQC Toolkit

Since QuMail auto-decryption requires the recipient to be logged in with their private keys loaded, for this demo we'll use the PQC Toolkit:

1. **Save Encrypted Message to File**
   - Copy the encrypted body text from the email
   - Save to a file: `encrypted_message.txt`

2. **Decrypt Using Toolkit**
   ```bash
   python pqc_toolkit.py decrypt encrypted_message.txt \
       ~/qumail_keys/bob_private_keys.json \
       ~/qumail_keys/alice_public_keys.json
   ```

3. **Expected Output**:
   ```
   ============================================================
     Decrypting Level 3 Message
   ============================================================
   
     Algorithm: ML-KEM-512+ML-DSA
     Security Level: 512
   
   Decrypting message...
   Verifying signature...
   ✓ Signature verified successfully!
   
   ============================================================
     DECRYPTED MESSAGE:
   ============================================================
   Hello Bob! This is a PQC-encrypted message using ML-KEM-512 + ML-DSA.
   ============================================================
   ```

### How Level 3 Works:

1. **Key Encapsulation (ML-KEM-512)**:
   - Alice uses Bob's public encryption key
   - ML-KEM generates a shared secret and encapsulates it
   - The encapsulated key (ciphertext) is sent with the message

2. **Message Encryption**:
   - Shared secret is used to derive an AES key
   - Message is encrypted with AES

3. **Digital Signature (ML-DSA)**:
   - Alice signs the message with her private signing key
   - Signature proves the message came from Alice

4. **Decryption**:
   - Bob uses his private key to decapsulate the shared secret
   - Derives the same AES key
   - Decrypts the message
   - Verifies Alice's signature using her public signing key

### Security Properties:
- **Quantum-Resistant**: Safe against quantum computer attacks
- **Authenticated**: Signature proves sender identity
- **No Key Pre-sharing**: Works with public key infrastructure
- **NIST Standard**: Uses FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA)

---

## How Decryption Works

### Automatic Decryption in QuMail

When you double-click an email in QuMail:

1. **Detection**:
   - QuMail checks the `X-QuMail-Security-Level` header
   - If not found, it attempts to detect the level from message body
   - Looks for base64-encoded JSON with `level` field

2. **Level 1 & 2 Decryption**:
   - Extracts key ID from the encrypted payload
   - Requests the same key from Key Manager
   - Decrypts using OTP or AES-256
   - Displays: `[DECRYPTED - Level X]` followed by the message

3. **Level 3 Decryption**:
   - Requires recipient's private keys to be loaded
   - QuMail auto-generates/loads keys from `~/.qumail/keys/`
   - Uses ML-KEM to recover shared secret
   - Decrypts with AES
   - Verifies sender's signature
   - Displays decrypted message if signature is valid

4. **Level 4**:
   - No decryption needed
   - Message is already in plaintext

### Security Level Indicators

In the inbox, each email shows its security level:
- `[Level 1]` - Quantum Secure (OTP)
- `[Level 2]` - Quantum-aided AES
- `[Level 3]` - Post-Quantum Crypto
- `[Level 4]` - No Security (plaintext)

For emails without QuMail headers, the level is auto-detected from the body, defaulting to Level 4 if detection fails.

---

## Cross-User Scenarios

### Scenario 1: Both Users Have QuMail

**Setup**:
- Alice and Bob both have QuMail installed
- Both are connected to the same Key Manager

**Sending Level 1 or 2**:
1. Alice sends encrypted email to Bob
2. Bob receives encrypted text in his regular email
3. Bob opens QuMail and refreshes inbox
4. Bob double-clicks the email
5. QuMail automatically decrypts using the shared key from Key Manager

**Sending Level 3**:
1. Alice and Bob exchange public keys beforehand
2. Alice composes email with Level 3, providing Bob's public key
3. Bob receives encrypted email
4. Bob can either:
   - View in QuMail (auto-decrypts if his private keys are loaded)
   - Use PQC Toolkit to decrypt manually

### Scenario 2: Recipient Doesn't Have QuMail

**Level 1 & 2**:
- Recipient sees encrypted base64 text
- Cannot decrypt without QuMail and Key Manager access
- Message remains secure

**Level 3**:
- Recipient sees encrypted base64 text
- Can decrypt using PQC Toolkit if they have the private key
- Or can install QuMail and load their private keys

**Level 4**:
- Recipient sees plain text message
- Works like normal email
- No special software needed

### Scenario 3: Sending to Non-QuMail User

**Best Practice**:
- Use **Level 4** for general communication
- Use **Level 3** only if you've pre-shared public keys
- **Don't use Level 1 or 2** unless recipient has QuMail and Key Manager access

---

## Folder Support

QuMail now supports multiple email folders:

### Available Folders:
1. **INBOX** - Incoming messages
2. **[Gmail]/Sent Mail** - Messages you've sent
3. **[Gmail]/Drafts** - Draft messages
4. **[Gmail]/Trash** - Deleted messages
5. **[Gmail]/All Mail** - All messages (Gmail archive)

### Using Folders:
1. Click on any folder in the left sidebar
2. The email list updates to show messages from that folder
3. Security levels are displayed for all messages
4. Double-click any email to view and auto-decrypt

**Note**: Folder names may vary depending on your email provider. For non-Gmail accounts, standard IMAP folders are:
- INBOX
- Sent
- Drafts
- Trash

---

## Troubleshooting

### Issue: Level 1/2 Decryption Fails

**Symptoms**: "Failed to fetch key from Key Manager" or garbled decrypted text

**Solutions**:
1. Check if Key Manager is running:
   ```bash
   curl http://localhost:8001/api/v1/health
   ```
   Should return: `{"status":"healthy",...}`

2. Verify key generation:
   ```bash
   curl "http://localhost:8001/api/v1/keys/test/dec_keys?key_size=256"
   ```
   Should return JSON with `keys` array

3. Restart Key Manager if needed

### Issue: Level 3 Encryption/Decryption Fails

**Symptoms**: "Cannot read properties" or "Signature verification failed"

**Solutions**:
1. Ensure keypairs are generated:
   ```bash
   ls ~/qumail_keys/
   # Should show: alice_private_keys.json, alice_public_keys.json, etc.
   ```

2. Verify JSON files are valid:
   ```bash
   python -m json.tool ~/qumail_keys/alice_public_keys.json
   ```

3. Regenerate keypairs if corrupted:
   ```bash
   python pqc_toolkit.py generate alice --output-dir ~/qumail_keys
   ```

4. Make sure you're using correct key files:
   - Encrypt with recipient's PUBLIC keys
   - Decrypt with recipient's PRIVATE keys and sender's PUBLIC keys

### Issue: Gmail Login Fails

**Symptoms**: "Authentication failed" or "Invalid credentials"

**Solutions**:
1. Verify you're using App Password, not regular password
2. App Password should be 16 characters without spaces
3. Ensure 2FA is enabled on Google account
4. Generate new App Password if needed

### Issue: Emails Not Appearing in Inbox

**Solutions**:
1. Click **Refresh** button
2. Check different folders (might be in Sent or All Mail)
3. Verify IMAP is enabled in Gmail settings
4. Check email filters (messages might be archived/labeled)

### Issue: PQC Toolkit Shows "ModuleNotFoundError"

**Solutions**:
```bash
pip install kyber-py dilithium-py cryptography
```

---

## Summary of Key Differences

| Feature | Level 1 (OTP) | Level 2 (AES) | Level 3 (PQC) | Level 4 (None) |
|---------|---------------|---------------|---------------|----------------|
| **Encryption** | One-Time Pad | AES-256-CBC | ML-KEM-512 + AES | None |
| **Key Source** | Key Manager | Key Manager | User Keypairs | N/A |
| **Security** | Perfect Secrecy | Quantum-Resistant | Post-Quantum | None |
| **Speed** | Moderate | Fast | Moderate | Instant |
| **Setup Required** | Key Manager | Key Manager | Keypair Generation | None |
| **Use Case** | Maximum Security | Daily Use | Asymmetric Security | Public Info |
| **Quantum Safe** | Yes | Yes | Yes | No |
| **Cross-Platform** | Needs QuMail | Needs QuMail | Works with Toolkit | Universal |

---

## Best Practices

1. **For Maximum Security**: Use Level 1 (OTP)
   - Requires Key Manager
   - Perfect forward secrecy
   - Use for highly sensitive data

2. **For Daily Secure Communication**: Use Level 2 (AES)
   - Fast and efficient
   - Quantum-resistant key distribution
   - Good balance of security and performance

3. **For Public Key Infrastructure**: Use Level 3 (PQC)
   - No Key Manager needed
   - NIST-standardized algorithms
   - Best for communication without pre-shared infrastructure

4. **For Public Information**: Use Level 4 (None)
   - No encryption overhead
   - Compatible with all email clients
   - Use when security is not needed

---

## Conclusion

QuMail provides a complete multi-level security architecture for email communication:

- **Level 4** handles compatibility with regular email
- **Level 1 & 2** leverage quantum key distribution for enhanced security
- **Level 3** uses post-quantum cryptography for future-proof encryption

Each level serves specific use cases, giving users flexibility to choose appropriate security for each message.

For production deployment:
1. Replace Key Manager simulator with real QKD hardware
2. Implement public key infrastructure for Level 3
3. Add key management UI for easier key exchange
4. Implement secure key storage (HSM)
5. Add comprehensive logging and auditing

---

**Built for SIH 2025 | Quantum Security for Everyone 🔐**
