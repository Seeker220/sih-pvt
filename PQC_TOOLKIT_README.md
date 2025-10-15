# PQC Toolkit - Post-Quantum Cryptography Utility

A standalone command-line toolkit for Post-Quantum Cryptography operations in QuMail. This toolkit enables users to generate keypairs, manage keys, and decrypt Level 3 encrypted messages.

## Features

- 🔑 Generate PQC keypairs (ML-KEM + ML-DSA)
- 💾 Export/import keys as JSON files
- 🔓 Decrypt Level 3 encrypted messages
- ✅ Verify digital signatures
- 📦 Portable and easy to share

## Installation

The toolkit is included with QuMail. Ensure you have the required dependencies:

```bash
pip install kyber-py dilithium-py cryptography
```

## Usage

### Generate New Keypair

Generate a new PQC keypair for a user:

```bash
python pqc_toolkit.py generate <username>
```

**Example:**
```bash
python pqc_toolkit.py generate alice
```

**Output:**
```
============================================================
  Generating PQC Keypair for: alice
  Security Level: 512
============================================================

Generating keys... (this may take a moment)
✓ Keys generated successfully!

  Public Keys:  alice_public_keys.json
  Private Keys: alice_private_keys.json

============================================================
  IMPORTANT: Keep your private keys safe!
  Share ONLY your public keys file with others.
============================================================
```

This creates two files:
- `alice_public_keys.json` - Share this with others who want to send you encrypted messages
- `alice_private_keys.json` - **Keep this secret!** Used to decrypt messages sent to you

### Generate with Custom Security Level

You can specify different security levels (512, 768, or 1024 bits):

```bash
python pqc_toolkit.py generate bob --security-level 768
```

Higher security levels provide stronger encryption but take longer to process.

### Generate in Custom Directory

Save keys to a specific directory:

```bash
python pqc_toolkit.py generate charlie --output-dir ~/my_keys
```

### Decrypt a Message

Decrypt a Level 3 encrypted message:

```bash
python pqc_toolkit.py decrypt <encrypted_file> <your_private_keys> <sender_public_keys>
```

**Example:**
```bash
python pqc_toolkit.py decrypt encrypted_message.txt bob_private_keys.json alice_public_keys.json
```

**Output:**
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
Hello Bob! This is a secret message.
============================================================
```

## Key File Format

Key files are JSON format with base64-encoded keys:

### Public Keys File (`username_public_keys.json`)
```json
{
  "version": "1.0.0",
  "algorithm": "ML-KEM-512 + ML-DSA-44",
  "security_level": 512,
  "timestamp": "2025-10-15T20:30:00.000000",
  "created_by": "PQCrypto Library v1.0.0",
  "username": "alice",
  "key_type": "public",
  "keys": {
    "encryption_public": "base64-encoded-key...",
    "signing_public": "base64-encoded-key..."
  }
}
```

### Private Keys File (`username_private_keys.json`)
```json
{
  "version": "1.0.0",
  "algorithm": "ML-KEM-512 + ML-DSA-44",
  "security_level": 512,
  "timestamp": "2025-10-15T20:30:00.000000",
  "created_by": "PQCrypto Library v1.0.0",
  "username": "alice",
  "key_type": "private",
  "keys": {
    "encryption_private": "base64-encoded-key...",
    "signing_private": "base64-encoded-key..."
  }
}
```

## Workflow Examples

### Scenario 1: Alice Sends Encrypted Email to Bob

1. **Bob generates his keypair:**
   ```bash
   python pqc_toolkit.py generate bob
   ```

2. **Bob shares his public keys with Alice:**
   - Send `bob_public_keys.json` to Alice via email, USB, etc.
   - **Never** share `bob_private_keys.json`

3. **Alice generates her keypair:**
   ```bash
   python pqc_toolkit.py generate alice
   ```

4. **Alice sends encrypted email using QuMail:**
   - Open QuMail
   - Compose new email
   - Select "Level 3: Post-Quantum Crypto (PQC)"
   - Browse and select `bob_public_keys.json`
   - Send email

5. **Bob receives and decrypts:**
   - Bob receives encrypted email
   - Saves the encrypted body to `message.txt`
   - Decrypts using toolkit:
     ```bash
     python pqc_toolkit.py decrypt message.txt bob_private_keys.json alice_public_keys.json
     ```

### Scenario 2: Setting Up for Two-Way Communication

1. **Both users generate keypairs:**
   ```bash
   # Alice's computer
   python pqc_toolkit.py generate alice
   
   # Bob's computer
   python pqc_toolkit.py generate bob
   ```

2. **Exchange public keys:**
   - Alice sends `alice_public_keys.json` to Bob
   - Bob sends `bob_public_keys.json` to Alice
   - Both keep their private keys secure

3. **Now both can send encrypted messages:**
   - Alice uses Bob's public keys to encrypt
   - Bob uses Alice's public keys to encrypt
   - Each decrypts with their own private keys

## Security Best Practices

### DO:
✅ Generate unique keypairs for each user/device
✅ Store private keys in a secure location
✅ Set proper file permissions on private keys (chmod 600)
✅ Regularly backup private keys (encrypted)
✅ Use strong passwords for key file storage
✅ Verify sender's signature after decryption

### DON'T:
❌ Share your private keys with anyone
❌ Store private keys in version control (Git)
❌ Send private keys via email or insecure channels
❌ Reuse keypairs across multiple systems
❌ Store private keys on shared computers
❌ Ignore signature verification failures

## Key Management Tips

### Organizing Keys

Create a dedicated directory for keys:
```bash
mkdir -p ~/.qumail/keys
chmod 700 ~/.qumail/keys
python pqc_toolkit.py generate myname --output-dir ~/.qumail/keys
```

### Backup Keys

Backup your private keys to a secure location:
```bash
# Encrypt before backup
gpg -c myname_private_keys.json
# Store the .gpg file securely
```

### Sharing Public Keys

Share public keys easily:
```bash
# Via email
mail -s "My Public Keys" friend@example.com < myname_public_keys.json

# Via file sharing
cp myname_public_keys.json /path/to/shared/folder/

# Via QR code (for mobile)
qrencode -o mykeys.png < myname_public_keys.json
```

## Technical Details

### Algorithms Used

- **ML-KEM (FIPS 203)**: Module-Lattice-Based Key Encapsulation Mechanism
  - ML-KEM-512: NIST Security Level 1 (AES-128 equivalent)
  - ML-KEM-768: NIST Security Level 3 (AES-192 equivalent)
  - ML-KEM-1024: NIST Security Level 5 (AES-256 equivalent)

- **ML-DSA (FIPS 204)**: Module-Lattice-Based Digital Signature Algorithm
  - ML-DSA-44 (Dilithium2): Used with ML-KEM-512
  - ML-DSA-65 (Dilithium3): Used with ML-KEM-768
  - ML-DSA-87 (Dilithium5): Used with ML-KEM-1024

### Security Guarantees

- **Post-Quantum Secure**: Resistant to attacks by quantum computers
- **NIST Standardized**: Based on FIPS 203 and FIPS 204
- **Authenticated Encryption**: Digital signatures prove sender identity
- **Forward Secrecy**: Each message uses unique session keys

### Key Sizes

| Security Level | ML-KEM Public | ML-KEM Private | ML-DSA Public | ML-DSA Private |
|----------------|---------------|----------------|---------------|----------------|
| 512 (Level 1)  | 800 bytes     | 1632 bytes     | 1312 bytes    | 2528 bytes     |
| 768 (Level 3)  | 1184 bytes    | 2400 bytes     | 1952 bytes    | 4000 bytes     |
| 1024 (Level 5) | 1568 bytes    | 3168 bytes     | 2592 bytes    | 4864 bytes     |

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'kyber_py'"

**Solution:** Install required dependencies:
```bash
pip install kyber-py dilithium-py cryptography
```

### Error: "FileNotFoundError: Key file not found"

**Solution:** Check the file path and ensure the file exists:
```bash
ls -la *.json
```

### Error: "Signature verification failed"

**Possible causes:**
1. Wrong sender public keys provided
2. Message was tampered with
3. Key files are corrupted

**Solution:** 
- Verify you're using the correct sender's public keys
- Re-download the message if possible
- Request sender to resend with fresh keys

### Error: "JSONDecodeError: Expecting value"

**Solution:** The key file is not valid JSON. Regenerate:
```bash
python pqc_toolkit.py generate username --output-dir .
```

### Encrypted message won't decrypt

**Checklist:**
- [ ] Using recipient's PRIVATE keys (not public)
- [ ] Using sender's PUBLIC keys (not private)
- [ ] Key files are not corrupted
- [ ] Message file contains the full encrypted text
- [ ] No extra whitespace or line breaks in message file

## Advanced Usage

### Batch Key Generation

Generate keys for multiple users:
```bash
for user in alice bob charlie; do
    python pqc_toolkit.py generate $user --output-dir ./keys/
done
```

### Automated Decryption Script

```bash
#!/bin/bash
# decrypt_all.sh - Decrypt all messages in a directory

for msg in encrypted_messages/*.txt; do
    echo "Decrypting $msg..."
    python pqc_toolkit.py decrypt "$msg" my_private_keys.json sender_public_keys.json
done
```

### Integration with Other Tools

The toolkit can be integrated into automated workflows:
```python
import subprocess
import json

# Generate keypair programmatically
result = subprocess.run([
    'python', 'pqc_toolkit.py', 'generate', 'user1'
], capture_output=True)

# Load keys
with open('user1_public_keys.json') as f:
    public_keys = json.load(f)
```

## FAQ

**Q: Can I use the same keypair on multiple devices?**
A: Yes, but copy the private key file securely (encrypted). Better practice is to generate unique keypairs per device.

**Q: How often should I rotate keys?**
A: For high-security applications, rotate every 3-6 months. For normal use, yearly rotation is sufficient.

**Q: What if I lose my private key?**
A: You cannot decrypt messages encrypted with the corresponding public key. Always keep backups in secure locations.

**Q: Can I convert keys to other formats?**
A: The keys are in a custom JSON format. They cannot be directly converted to standard formats like PEM without custom scripts.

**Q: Is this toolkit compatible with other PQC implementations?**
A: It uses standard ML-KEM and ML-DSA algorithms, but the message format is specific to QuMail.

**Q: Can I use this without QuMail?**
A: Yes! The toolkit is standalone. You can use it to encrypt/decrypt files independently of QuMail.

## Support

For issues or questions:
1. Check the [DEMO_GUIDE.md](DEMO_GUIDE.md) for usage examples
2. Review the [troubleshooting section](#troubleshooting)
3. Check QuMail logs for detailed error messages
4. Ensure all dependencies are installed

## References

- [NIST FIPS 203 (ML-KEM)](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf)
- [NIST FIPS 204 (ML-DSA)](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf)
- [Post-Quantum Cryptography](https://csrc.nist.gov/Projects/post-quantum-cryptography)

---

**Part of QuMail - Quantum Secure Email Client**
**Built for SIH 2025 | Problem Statement SIH25179**
