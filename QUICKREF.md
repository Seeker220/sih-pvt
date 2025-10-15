# QuMail Developer Quick Reference

## Quick Commands

### Start the Application
```bash
# Linux/macOS
./start_qumail.sh

# Windows
start_qumail.bat

# Manual (2 terminals)
python key_manager/key_manager.py    # Terminal 1
python qumail/qumail_app.py          # Terminal 2
```

### Testing
```bash
# Run full test suite
python test_qumail.py

# Run demo
python demo_encryption.py
```

### Individual Component Testing
```bash
# Test Key Manager
python key_manager/key_manager.py
curl http://localhost:8001/api/v1/keys/alice-bob/dec_keys

# Test PQCrypto
cd pqcrypt_module
python keygen.py alice
python keygen.py bob
python encrypt_message.py alice bob "Test"
python decrypt_message.py bob alice encrypted_message_from_alice_to_bob.json
```

## API Endpoints (Key Manager)

Base URL: `http://localhost:8001`

### Get Keys
```
GET /api/v1/keys/{key_id}/dec_keys?key_size=256
```

Response:
```json
{
  "keys": [
    {
      "key_ID": "alice-bob",
      "key": "base64-encoded-key",
      "key_size": 256,
      "timestamp": "2025-10-15T..."
    }
  ]
}
```

### Health Check
```
GET /api/v1/health
```

### Release Key
```
POST /api/v1/keys/{key_id}/release
```

### List Active Keys
```
GET /api/v1/keys/active
```

## EncryptionManager Usage

### Import
```python
from qumail.encryption_manager import EncryptionManager

em = EncryptionManager("http://localhost:8001")
```

### Level 1 (OTP)
```python
encrypted = em.encrypt(
    "Message", 1,
    sender_email="alice@test.com",
    recipient_email="bob@test.com"
)

decrypted = em.decrypt(
    encrypted, 1,
    sender_email="alice@test.com",
    recipient_email="bob@test.com"
)
```

### Level 2 (AES)
```python
encrypted = em.encrypt(
    "Message", 2,
    sender_email="alice@test.com",
    recipient_email="bob@test.com"
)

decrypted = em.decrypt(
    encrypted, 2,
    sender_email="alice@test.com",
    recipient_email="bob@test.com"
)
```

### Level 3 (PQC)
```python
from pqcrypto import PQCrypto

crypto = PQCrypto(512)
alice_keys = crypto.generate_full_keypair()
bob_keys = crypto.generate_full_keypair()

encrypted = em.encrypt(
    "Message", 3,
    recipient_public_key=bob_keys['encryption_public'],
    recipient_signing_key=bob_keys['signing_public'],
    sender_signing_private_key=alice_keys['signing_private']
)

decrypted = em.decrypt(
    encrypted, 3,
    recipient_private_key=bob_keys['encryption_private'],
    sender_verification_key=alice_keys['signing_public']
)
```

### Level 4 (Plaintext)
```python
encrypted = em.encrypt("Message", 4)
decrypted = em.decrypt(encrypted, 4)
```

## PQCrypto Module Usage

### Generate Keys
```python
from pqcrypto import PQCrypto

crypto = PQCrypto(512)  # or 768, 1024
keys = crypto.generate_full_keypair()
# keys['encryption_public']
# keys['encryption_private']
# keys['signing_public']
# keys['signing_private']
```

### Encrypt/Decrypt
```python
encrypted = crypto.encrypt("Message", recipient_public_key)
# encrypted['kem_ciphertext']
# encrypted['encrypted_message']

decrypted = crypto.decrypt(
    encrypted['kem_ciphertext'],
    encrypted['encrypted_message'],
    recipient_private_key
)
```

### Sign/Verify
```python
signature = crypto.sign_message("Message", signing_private_key)

is_valid = crypto.verify_signature(
    "Message",
    signature,
    signing_public_key
)
```

### Save/Load Keys
```python
# Save
crypto.save_keys_to_file(keys, "alice_keys.json")

# Load
loaded_keys = crypto.load_keys_from_file("alice_keys.json")
```

## Email Configuration

### Gmail Setup
1. Enable 2FA: https://myaccount.google.com/security
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use in QuMail login:
   - Email: your.email@gmail.com
   - Password: 16-char app password
   - IMAP: imap.gmail.com
   - SMTP: smtp.gmail.com

### Other Providers
- **Outlook**: 
  - IMAP: outlook.office365.com
  - SMTP: smtp.office365.com
- **Yahoo**: 
  - IMAP: imap.mail.yahoo.com
  - SMTP: smtp.mail.yahoo.com

## Directory Structure

```
~/.qumail/keys/          # User PQC keys (auto-generated)
  ├── username_public_keys.json
  └── username_private_keys.json
```

## Troubleshooting

### Key Manager not responding
```bash
# Check if running
curl http://localhost:8001/

# Check port
lsof -i :8001  # Linux/macOS
netstat -ano | findstr :8001  # Windows

# Restart
pkill -f key_manager.py
python key_manager/key_manager.py
```

### Email login fails
- Verify App Password (not regular password)
- Check 2FA is enabled
- Try regenerating App Password
- Test IMAP/SMTP separately with telnet

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.8+
```

## Performance Notes

- Level 1 (OTP): ~1ms encryption + KM request (~50ms total)
- Level 2 (AES): ~0.5ms encryption + KM request (~50ms total)
- Level 3 (PQC): ~10-20ms encryption (no KM request)
- Level 4: ~0.1ms (no encryption)

## Security Levels Comparison

| Level | Algorithm | Key Source | Speed | Quantum Safe |
|-------|-----------|------------|-------|--------------|
| 1 | OTP (XOR) | KM | Medium | Yes |
| 2 | AES-256 | KM | Fast | Yes (key distribution) |
| 3 | ML-KEM+ML-DSA | PQC | Medium | Yes |
| 4 | None | N/A | Instant | No |

## Common Issues

**"Failed to fetch key from Key Manager"**
- Ensure Key Manager is running on port 8001
- Check KM URL in login window
- Verify network connectivity

**"Signature verification failed"**
- Wrong sender verification key
- Message was modified
- Corrupted encryption data

**"Email not received"**
- Wait 30-60 seconds
- Check spam folder
- Verify SMTP settings

## Development Tips

1. **Test with self-emails** first (send to your own address)
2. **Use Level 4** for initial testing (faster, easier to debug)
3. **Check logs** in terminal for detailed errors
4. **Keep Key Manager running** during development
5. **Clear keys** from KM if testing key sync: 
   ```bash
   curl -X POST http://localhost:8001/api/v1/keys/alice-bob/release
   ```

## Resources

- ETSI QKD Standards: https://www.etsi.org/technologies/quantum-key-distribution
- NIST PQC: https://csrc.nist.gov/projects/post-quantum-cryptography
- ML-KEM Spec: https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf
- ML-DSA Spec: https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf

---

For detailed setup: See [SETUP.md](SETUP.md)
