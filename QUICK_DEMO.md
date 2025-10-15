# QuMail Security Levels - Quick Demo Reference

This is a quick reference guide for demonstrating all 4 security levels. For detailed instructions, see [DEMO_GUIDE.md](DEMO_GUIDE.md).

## Prerequisites (One-Time Setup)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start Key Manager (keep running)
python key_manager/key_manager.py
```

---

## Level 4: No Security (Plaintext)

**Demo in 1 minute**:

1. Start QuMail: `python qumail/qumail_app.py`
2. Login with Gmail credentials
3. Click **Compose**
4. Fill in: recipient, subject "Test - Level 4", message "Hello World"
5. Select: **"Level 4: No Security"**
6. Click **Send**
7. Check recipient's email → **Plain text visible**

**Key Point**: Message is sent as plain text, readable by any email client.

---

## Level 1: Quantum Secure (OTP)

**Demo in 2 minutes**:

1. QuMail → **Compose**
2. Fill in: recipient, subject "Test - Level 1", message
3. Select: **"Level 1: Quantum Secure (OTP)"**
4. Click **Send**
5. Check recipient's inbox → **Encrypted base64 text**
6. Recipient opens QuMail → Double-click email → **Decrypted!**

**Key Point**: 
- Uses One-Time Pad with quantum keys from Key Manager
- Both users need QuMail and same Key Manager
- Perfect secrecy encryption

**To Verify**: Check Key Manager logs showing key requests for both users.

---

## Level 2: Quantum-aided AES

**Demo in 2 minutes**:

1. QuMail → **Compose**
2. Fill in: recipient, subject "Test - Level 2", message
3. Select: **"Level 2: Quantum-aided AES"**
4. Click **Send**
5. Check recipient's inbox → **Encrypted base64 text**
6. Recipient opens QuMail → Double-click email → **Decrypted!**

**Key Point**:
- Uses AES-256 with quantum-derived keys
- Faster than Level 1, still quantum-resistant
- Good for daily secure communication

---

## Level 3: Post-Quantum Cryptography (PQC)

**Demo in 5 minutes**:

### Step 1: Generate Keypairs (One-Time)
```bash
# Generate for both users
python pqc_toolkit.py generate alice
python pqc_toolkit.py generate bob

# Output:
# alice_public_keys.json, alice_private_keys.json
# bob_public_keys.json, bob_private_keys.json
```

### Step 2: Send Encrypted Email
1. QuMail → **Compose**
2. Fill in: recipient (bob@example.com), subject "Test - Level 3", message
3. Select: **"Level 3: Post-Quantum Crypto (PQC)"**
4. **Recipient PQC Public Key** field appears
5. Click **Browse...** → Select `bob_public_keys.json`
6. Click **Send**

### Step 3: Decrypt with PQC Toolkit
```bash
# Bob saves the encrypted body to a file
echo "eyJ2ZXJzaW9uIjog..." > encrypted_msg.txt

# Bob decrypts with his private key and Alice's public key
python pqc_toolkit.py decrypt encrypted_msg.txt \
    bob_private_keys.json \
    alice_public_keys.json
```

**Key Point**:
- Uses NIST-standardized ML-KEM + ML-DSA
- No Key Manager needed
- Works like traditional public key crypto but quantum-resistant
- Digital signature proves sender identity

---

## Folder Navigation

**Demo in 30 seconds**:

1. QuMail shows folders on left sidebar:
   - INBOX
   - Sent Mail
   - Drafts
   - Trash
   - All Mail

2. Click any folder → View emails in that folder
3. Security levels shown: `[Level X]` prefix
4. Double-click → View/decrypt email

---

## Security Level Detection

**Demo in 30 seconds**:

1. Send emails with different security levels
2. Check inbox:
   ```
   [Level 1] Subject - From: sender@test.com
   [Level 2] Subject - From: user@test.com
   [Level 3] Subject - From: alice@test.com
   [Level 4] Subject - From: friend@gmail.com
   ```
3. QuMail auto-detects level from:
   - `X-QuMail-Security-Level` header (if present)
   - Message body analysis (base64-encoded JSON)
   - Defaults to Level 4 for non-QuMail emails

---

## Complete Demo Script (10 minutes)

### Part 1: Setup (2 min)
```bash
# Terminal 1: Start Key Manager
python key_manager/key_manager.py

# Terminal 2: Start QuMail
python qumail/qumail_app.py
# Login with Gmail credentials
```

### Part 2: Level 4 Demo (1 min)
- Compose → Level 4 → Send
- Show: Recipient sees plain text

### Part 3: Level 1 Demo (2 min)
- Compose → Level 1 → Send
- Show: Recipient sees encrypted text
- QuMail → Refresh → Double-click → Decrypted!

### Part 4: Level 2 Demo (2 min)
- Compose → Level 2 → Send
- Show: Similar to Level 1 but faster

### Part 5: Level 3 Demo (3 min)
```bash
# Generate keys (if not done)
python pqc_toolkit.py generate alice
python pqc_toolkit.py generate bob
```
- Compose → Level 3 → Browse for bob's public key → Send
- Save encrypted body to file
- Decrypt with toolkit:
  ```bash
  python pqc_toolkit.py decrypt msg.txt bob_private_keys.json alice_public_keys.json
  ```

### Part 6: Folder Navigation (30 sec)
- Click different folders
- Show security levels in all folders

---

## Key Talking Points

### Level 4 (No Security)
✅ **Compatible**: Works with any email client
✅ **Fast**: No overhead
❌ **Not Secure**: Plain text visible

**Use Case**: Public information, non-sensitive data

### Level 1 (Quantum Secure OTP)
✅ **Perfect Secrecy**: Information-theoretically secure
✅ **Quantum Keys**: Uses quantum key distribution
❌ **Requires KM**: Both users need Key Manager

**Use Case**: Maximum security, top-secret communications

### Level 2 (Quantum-aided AES)
✅ **Fast**: AES-256 encryption
✅ **Quantum-Resistant**: Keys from quantum source
✅ **Practical**: Best for daily use

**Use Case**: Secure daily communications, business emails

### Level 3 (Post-Quantum Crypto)
✅ **NIST Standard**: FIPS 203 + 204
✅ **No Pre-shared Keys**: Public key infrastructure
✅ **Authenticated**: Digital signatures
✅ **Future-Proof**: Quantum computer resistant

**Use Case**: Secure communication without shared infrastructure

---

## Troubleshooting Quick Fixes

### "Failed to fetch key from Key Manager"
```bash
# Check if Key Manager is running
curl http://localhost:8001/api/v1/health
# If not: python key_manager/key_manager.py
```

### "Gmail login failed"
- Use App Password, not regular password
- Generate at: https://myaccount.google.com/apppasswords

### "PQC keys not found"
```bash
# Generate new keys
python pqc_toolkit.py generate username
```

### "No emails showing"
- Click **Refresh** button
- Try different folders (Sent, All Mail)

---

## Testing Checklist

Before demo, verify:
- [ ] Key Manager running (`http://localhost:8001`)
- [ ] QuMail starts without errors
- [ ] Gmail App Password works
- [ ] Level 4 sends plain text
- [ ] Level 1 encrypts/decrypts
- [ ] Level 2 encrypts/decrypts
- [ ] Level 3 keys generated
- [ ] PQC Toolkit decrypts Level 3
- [ ] Folders show all messages
- [ ] Security levels detected correctly

---

## One-Line Demos

### Level 4
```bash
python -c "from qumail.encryption_manager import EncryptionManager; em = EncryptionManager(); print(em.encrypt('Hello', 4))"
# Output: Hello
```

### Level 1
```bash
python -c "from qumail.encryption_manager import EncryptionManager; em = EncryptionManager(); enc = em.encrypt('Secret', 1, sender_email='a@test.com', recipient_email='b@test.com'); dec = em.decrypt(enc, 1, sender_email='a@test.com', recipient_email='b@test.com'); print('OK' if dec == 'Secret' else 'FAIL')"
# Output: OK
```

### Level 3
```bash
python pqc_toolkit.py generate alice && python pqc_toolkit.py generate bob && python -c "from qumail.encryption_manager import EncryptionManager; from pqcrypt_module.pqcrypto import PQCrypto; crypto = PQCrypto(512); ak = crypto.load_keys_from_file('alice_private_keys.json'); bk = crypto.load_keys_from_file('bob_private_keys.json'); em = EncryptionManager(); enc = em.encrypt('PQC Test', 3, recipient_public_key=bk['encryption_public'], recipient_signing_key=bk['signing_public'], sender_signing_private_key=ak['signing_private']); dec = em.decrypt(enc, 3, recipient_private_key=bk['encryption_private'], sender_verification_key=ak['signing_public']); print('OK' if dec == 'PQC Test' else 'FAIL')"
# Output: OK
```

---

## Resources

- **Full Guide**: [DEMO_GUIDE.md](DEMO_GUIDE.md)
- **PQC Toolkit**: [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md)
- **Setup Guide**: [SETUP.md](SETUP.md)
- **Implementation Details**: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

**Built for SIH 2025 | Problem Statement SIH25179**
**Quick Demo Guide v1.0**
