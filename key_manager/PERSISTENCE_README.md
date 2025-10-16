# Key Manager Persistent Storage

## Overview

The Key Manager now includes **persistent key storage** to simulate real Quantum Key Distribution (QKD) hardware behavior. This ensures that Level 1 (Quantum Secure) and Level 2 (Quantum-aided AES) encrypted messages remain decryptable even after the Key Manager server restarts.

## Features

### ✅ What's Implemented

1. **Encrypted Storage at Rest**
   - Keys are saved to `key_manager/key_storage.json`
   - Encrypted using AES-256-GCM
   - Master key derived with PBKDF2-HMAC-SHA256 (100,000 iterations)

2. **Automatic Key Management**
   - Auto-save after key generation
   - Auto-save after key release
   - Auto-load on server startup

3. **Graceful Error Handling**
   - Corrupted storage files don't crash the server
   - Server starts with empty storage if file is corrupted
   - Errors are logged for debugging

4. **Configuration Options**
   ```bash
   # Enable/disable persistence (default: enabled)
   export ENABLE_PERSISTENCE=true
   
   # Custom storage path (default: key_manager/key_storage.json)
   export KEY_STORAGE_PATH=/path/to/storage.json
   
   # Master key password (default: hardcoded for MVP)
   export MASTER_KEY_PASSWORD=your-secure-password
   
   # Note: Set environment variables before starting the server, or use inline:
   ENABLE_PERSISTENCE=true python key_manager/key_manager.py
   ```

## Storage Format

### Before Encryption (Logical Format)
```json
{
  "alice-bob": {
    "key": "base64_encoded_key_material",
    "timestamp": "2025-10-16T18:07:28.629227",
    "key_size": 256
  },
  "charlie-dave": {
    "key": "base64_encoded_key_material",
    "timestamp": "2025-10-16T18:08:15.123456",
    "key_size": 256
  }
}
```

### On Disk (Encrypted Format)
The file `key_storage.json` contains:
- 12-byte nonce (GCM IV)
- Encrypted data (ciphertext)
- 16-byte authentication tag (GCM)

**Example** (first few bytes in hex):
```
400b 6f2f dc77 5f0f 3bc5 b24c a9e4 f55f
1ecd 726c 6014 97a0 ebee 6a53 aad4 9d95
...
```

## Usage

### Running the Key Manager

```bash
# Start with default settings
python key_manager/key_manager.py

# Start with custom settings
export ENABLE_PERSISTENCE=true
export KEY_STORAGE_PATH=/secure/path/keys.json
python key_manager/key_manager.py
```

### Testing Persistence

```bash
# Run comprehensive test suite
python test_persistence.py

# Run interactive demo
python demo_persistence.py

# Run all QuMail tests
python test_qumail.py
```

## How It Works

### Key Generation Flow
```
1. Client requests key for alice-bob
2. Key Manager generates quantum key (or retrieves existing)
3. Key is stored in memory (key_storage dict)
4. save_keys_to_disk() is called:
   a. Convert keys to JSON-serializable format
   b. Derive master key from password
   c. Encrypt JSON with AES-256-GCM
   d. Write encrypted data to disk
5. Return key to client
```

### Server Restart Flow
```
1. Server starts
2. load_keys_from_disk() is called:
   a. Check if storage file exists
   b. Read encrypted data
   c. Derive master key from password
   d. Decrypt data using AES-256-GCM
   e. Load keys into memory (key_storage dict)
3. Server ready - old keys are available
```

### Key Release Flow
```
1. Client releases key alice-bob
2. Key is removed from memory
3. save_keys_to_disk() is called
4. Updated storage is encrypted and saved
5. Key is no longer available
```

## Security Considerations

### MVP Security (Current Implementation)
✅ **What's Secure:**
- Keys encrypted at rest (AES-256-GCM)
- Strong key derivation (PBKDF2 with 100K iterations)
- Authenticated encryption (prevents tampering)
- Keys never stored in plaintext on disk

⚠️ **What's NOT Secure (MVP Limitations):**
- Master password is hardcoded in code
- No key rotation policy
- No access control on storage file
- No audit logging
- Fixed salt for key derivation

### Production Security Requirements

For production deployment, you MUST:

1. **Secure Master Key Management**
   ```python
   # Use HSM or vault instead of hardcoded password
   from azure.keyvault.secrets import SecretClient
   master_key = vault_client.get_secret("km-master-key")
   ```

2. **File Access Control**
   ```bash
   # Restrict file permissions
   chmod 600 key_storage.json
   chown keymanager:keymanager key_storage.json
   ```

3. **Audit Logging**
   ```python
   # Log all key access
   logger.audit(f"Key {key_id} accessed by {user_id} from {ip_address}")
   ```

4. **Key Rotation**
   ```python
   # Rotate master key periodically
   if master_key_age > MAX_KEY_AGE:
       rotate_master_key()
   ```

5. **Real QKD Integration**
   ```python
   # Replace file storage with QKD hardware API
   from qkd_driver import QKDInterface
   qkd = QKDInterface()
   key = qkd.fetch_key(key_size)
   ```

## Simulating QKD Hardware

This persistent storage simulates how real QKD hardware would work:

| Real QKD System | MVP Simulation |
|----------------|----------------|
| Keys stored in QKD device memory | Keys stored in encrypted file |
| Hardware security (tamper-proof) | Software encryption (AES-256) |
| Keys persist in device | Keys persist on disk |
| Access via ETSI API | Same ETSI API |
| Hardware key protection | File system protection |

**Why This Matters:**
- Real QKD devices maintain keys in secure memory
- If the device restarts, keys are still available
- This allows encrypted messages to be decrypted later
- Our simulation provides the same user experience

## Testing Results

All tests passing ✅

```bash
$ python test_persistence.py
======================================================================
  Test Summary
======================================================================
Persistence Test                         ✓ PASSED
Corrupted Storage Test                   ✓ PASSED

======================================================================
  ALL TESTS PASSED! ✓
======================================================================
```

## Troubleshooting

### Problem: Keys not persisting after restart

**Check:**
1. `ENABLE_PERSISTENCE=true` (check environment)
2. Storage file exists: `ls -l key_manager/key_storage.json`
3. Check logs for "Loaded N keys from disk"

### Problem: Decryption fails after restart

**Possible causes:**
1. Master password changed (use same password!)
2. Storage file corrupted (check logs for errors)
3. Storage file deleted or moved

**Solution:**
```bash
# Check server logs
grep "Loaded.*keys from disk" key_manager.log

# Verify storage file exists
file key_manager/key_storage.json
# Should show: "data" (encrypted binary)
```

### Problem: Storage file corrupted

**What happens:**
- Server logs: "Failed to load keys from disk (file may be corrupted)"
- Server starts with empty storage
- Old encrypted messages become unreadable

**Solution:**
```bash
# Remove corrupted file
rm key_manager/key_storage.json

# Restart server (will create new storage)
python key_manager/key_manager.py
```

**Note:** This will lose all existing keys. In production, use backups!

## Files Added/Modified

### New Files
- `test_persistence.py` - Comprehensive test suite
- `demo_persistence.py` - Interactive demo
- `key_manager/PERSISTENCE_README.md` - This file

### Modified Files
- `key_manager/key_manager.py` - Added persistence logic
- `SETUP.md` - Updated documentation
- `DISTRIBUTED_ARCHITECTURE.md` - Added MVP persistence notes
- `.gitignore` - Added `key_manager/key_storage.json`

## References

- [ETSI GS QKD 014](https://www.etsi.org/deliver/etsi_gs/QKD/001_099/014/01.01.01_60/gs_QKD014v010101p.pdf) - QKD Key Delivery API
- [NIST SP 800-38D](https://csrc.nist.gov/publications/detail/sp/800-38d/final) - AES-GCM Specification
- [NIST SP 800-132](https://csrc.nist.gov/publications/detail/sp/800-132/final) - PBKDF2 Recommendations

## License

Same as parent project (QuMail MVP)

---

**For questions or issues, check the main README.md or SETUP.md**
