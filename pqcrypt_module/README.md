# PQCrypto - Post-Quantum Cryptography Library

A complete implementation of post-quantum secure communication using ML-KEM (FIPS 203) and ML-DSA (FIPS 204) standards.

**Version:** 1.0.0  
**Author:** Seeker220  
**Created:** 2025-10-02 16:29:03 UTC  
**Standards:** FIPS 203, FIPS 204  

## Overview

PQCrypto provides quantum-resistant encryption and digital signatures for secure communications. The library combines three cryptographic primitives to ensure complete security:

- **ML-KEM (Key Encapsulation Mechanism)** - FIPS 203 standard for key exchange
- **AES (Advanced Encryption Standard)** - Symmetric encryption for message data  
- **ML-DSA (Digital Signature Algorithm)** - FIPS 204 standard for authentication

## How It Works

### Hybrid Encryption Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Sender    │    │   Network    │    │ Recipient   │
│             │    │              │    │             │
│ 1. Generate │    │              │    │ 4. Decrypt  │
│    AES key  │    │              │    │    KEM with │
│             │    │              │    │    private  │
│ 2. Encrypt  │    │ KEM Cipher + │    │    key      │
│    AES key  │────┤ AES Cipher + ├────│             │
│    with KEM │    │ Signature    │    │ 5. Use AES  │
│             │    │              │    │    key to   │
│ 3. Sign     │    │              │    │    decrypt  │
│    message  │    │              │    │    message  │
│             │    │              │    │             │
└─────────────┘    └──────────────┘    └─────────────┘
```

### Security Components

1. **Key Encapsulation (ML-KEM)**
   - Establishes shared secret between parties
   - Quantum-resistant key exchange
   - Three security levels: 512, 768, 1024 bits

2. **Symmetric Encryption (AES)**
   - Fast encryption of message data
   - Uses shared secret from ML-KEM
   - Implemented via Fernet (AES-128 + HMAC)

3. **Digital Signatures (ML-DSA)**
   - Proves message authenticity
   - Ensures sender identification
   - Detects message tampering

### Message Flow

```
Original Message
       ↓
   AES Encrypt (using random key)
       ↓
   ML-KEM Encapsulate (encrypt AES key)
       ↓
   ML-DSA Sign (authenticate message)
       ↓
   JSON Package
       ↓
   Network Transmission
       ↓
   ML-DSA Verify (check authenticity)
       ↓
   ML-KEM Decapsulate (recover AES key)
       ↓
   AES Decrypt (recover message)
       ↓
   Original Message
```

## PQCrypto Module Functions

### Core Cryptographic Operations

#### `PQCrypto(security_level=512)`
Initialize the cryptographic system.
- **Parameters:**
  - `security_level`: 512, 768, or 1024 (bits)
- **Returns:** PQCrypto instance

#### `generate_keypair()`
Generate ML-KEM encryption keypair.
- **Returns:** `(public_key, private_key)` tuple

#### `generate_signing_keypair()`
Generate ML-DSA signing keypair.
- **Returns:** `(verification_key, signing_key)` tuple

#### `generate_full_keypair()`
Generate both encryption and signing keypairs.
- **Returns:** Dictionary with all four keys

#### `encrypt(message, public_key)`
Encrypt message using hybrid ML-KEM + AES.
- **Parameters:**
  - `message`: String or bytes to encrypt
  - `public_key`: Recipient's ML-KEM public key
- **Returns:** Dictionary with `kem_ciphertext` and `encrypted_message`

#### `decrypt(kem_ciphertext, encrypted_message, private_key)`
Decrypt message using ML-KEM + AES.
- **Parameters:**
  - `kem_ciphertext`: KEM-encrypted symmetric key
  - `encrypted_message`: AES-encrypted message
  - `private_key`: Your ML-KEM private key
- **Returns:** Decrypted message string

#### `sign_message(message, signing_private_key)`
Create ML-DSA digital signature.
- **Parameters:**
  - `message`: Message to sign
  - `signing_private_key`: Your ML-DSA private key
- **Returns:** Signature bytes

#### `verify_signature(message, signature, signing_public_key)`
Verify ML-DSA digital signature.
- **Parameters:**
  - `message`: Original message
  - `signature`: Signature to verify
  - `signing_public_key`: Signer's ML-DSA public key
- **Returns:** Boolean (True if valid)

### File Operations

#### `save_keys_to_file(keypairs, filename)`
Save keys to JSON file with base64 encoding.

#### `load_keys_from_file(filename)`
Load keys from JSON file.

#### `save_encrypted_message_to_file(encrypted_data, filename, sender_info, signature)`
Save encrypted message with metadata and signature.

#### `load_encrypted_message_from_file(filename)`
Load encrypted message from JSON file.

## Command-Line Tools Usage

### 1. Key Generation (`keygen.py`)

Generate post-quantum keypairs for secure communication.

```bash
# Generate keys for a user
python keygen.py <username>

# Example
python keygen.py alice
python keygen.py bob
```

**Output Files:**
- `{username}_private_keys.json` - Keep secret
- `{username}_public_keys.json` - Share with others

**Example:**
```bash
$ python keygen.py alice
PQCrypto Key Generator
==================================================
Using ML-KEM-512 + ML-DSA-44
Post-Quantum Security Standard
Current User: Seeker220
Date: 2025-10-02 16:29:03
==================================================

Generating post-quantum keypair for alice
==================================================
Generated ML-KEM-512 encryption keypair:
   Public key:  800 bytes
   Private key: 1632 bytes
Generated ML-DSA-44 signing keypair:
   Public key:  1312 bytes
   Private key: 2560 bytes
Private keys saved to: alice_private_keys.json
Public keys saved to: alice_public_keys.json

Files created for alice:
   * alice_private_keys.json (KEEP SECRET)
   * alice_public_keys.json (SHARE THIS)
```

### 2. Message Encryption (`encrypt_message.py`)

Encrypt and sign messages for secure transmission.

```bash
# Encrypt message
python encrypt_message.py <sender> <recipient> "<message>"

# Example
python encrypt_message.py alice bob "Hello from Alice!"
```

**Requirements:**
- Sender's private keys (`{sender}_private_keys.json`)
- Recipient's public keys (`{recipient}_public_keys.json`)

**Output:**
- `encrypted_message_from_{sender}_to_{recipient}.json`

**Example:**
```bash
$ python encrypt_message.py alice bob "Hello from Alice!"
PQCrypto Message Encryptor
==================================================
Using ML-KEM-512 + ML-DSA-44
Hybrid Encryption + Digital Signatures
Current User: Seeker220
Date: 2025-10-02 16:29:03
==================================================

Encrypting message from alice to bob
============================================================
Loaded alice's private keys
Loaded bob's public keys

Message to encrypt:
   Length: 17 characters

Encrypting message for bob...
Message encrypted:
   KEM ciphertext: 768 bytes
   Encrypted message: 73 bytes

Signing message with alice's private key...
Message signed:
   Signature: 2420 bytes (ML-DSA-44)

Encrypted message saved to: encrypted_message_from_alice_to_bob.json

Send this file to bob:
   * encrypted_message_from_alice_to_bob.json
```

### 3. Message Decryption (`decrypt_message.py`)

Verify signatures and decrypt received messages.

```bash
# Decrypt message
python decrypt_message.py <recipient> <sender> <encrypted_file>

# Example
python decrypt_message.py bob alice encrypted_message_from_alice_to_bob.json
```

**Requirements:**
- Recipient's private keys (`{recipient}_private_keys.json`)
- Sender's public keys (`{sender}_public_keys.json`)
- Encrypted message file

**Example:**
```bash
$ python decrypt_message.py bob alice encrypted_message_from_alice_to_bob.json
PQCrypto Message Decryptor
==================================================
Using ML-KEM-512 + ML-DSA-44
Signature Verification + Decryption
Current User: Seeker220
Date: 2025-10-02 16:29:03
==================================================

Processing message for bob from alice
============================================================
Loaded bob's private keys
Loaded alice's public keys
Loaded encrypted message from encrypted_message_from_alice_to_bob.json

Message metadata:
   From: alice@PQC-Demo
   Timestamp: 2025-10-02T16:29:03.123456
   Algorithm: ML-KEM-512 + ML-DSA-44
   Has signature: Yes

Decrypting message...
Message decrypted successfully
   Length: 17 characters

Verifying signature from alice...
Signature verification: VALID
   Algorithm: ML-DSA-44
   Signed by: alice

DECRYPTED MESSAGE:
========================================
Hello from Alice!
========================================

Security verification:
   Encryption: Message decrypted successfully
   Signature: Valid signature
   Authenticity: Confirmed
```

## Complete Workflow Example

### Step 1: Setup (Both parties generate keys)
```bash
# Alice generates her keys
python keygen.py alice

# Bob generates his keys  
python keygen.py bob

# Exchange public key files:
# alice_public_keys.json → Bob
# bob_public_keys.json → Alice
```

### Step 2: Alice sends message to Bob
```bash
# Alice encrypts message for Bob
python encrypt_message.py alice bob "Top secret project details!"

# This creates: encrypted_message_from_alice_to_bob.json
# Alice sends this file to Bob
```

### Step 3: Bob receives and decrypts message
```bash
# Bob decrypts Alice's message
python decrypt_message.py bob alice encrypted_message_from_alice_to_bob.json

# Bob sees the decrypted message with verified authenticity
```

## Security Guarantees

### Post-Quantum Security
- **ML-KEM-512**: Equivalent to AES-128 against quantum attacks
- **ML-DSA-44**: Quantum-resistant digital signatures
- **Forward Secrecy**: New keys for each message exchange

### Authentication
- **Digital Signatures**: Prove sender identity
- **Signature Verification**: Detect message tampering
- **Non-repudiation**: Senders cannot deny sending messages

### Confidentiality
- **Hybrid Encryption**: Combines speed of AES with security of ML-KEM
- **Key Encapsulation**: Secure key distribution without pre-shared secrets
- **Perfect Forward Secrecy**: Past communications remain secure if keys are compromised

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "from pqcrypto import PQCrypto; print('PQCrypto ready!')"
```

## File Formats

### Key Files
```json
{
  "version": "1.0.0",
  "algorithm": "ML-KEM-512 + ML-DSA-44",
  "security_level": 512,
  "timestamp": "2025-10-02T16:29:03.123456",
  "created_by": "PQCrypto Library v1.0.0",
  "keys": {
    "encryption_public": "base64-encoded-key-data",
    "signing_public": "base64-encoded-key-data"
  }
}
```

### Message Files
```json
{
  "version": "1.0.0",
  "timestamp": "2025-10-02T16:29:03.123456",
  "sender": "alice@PQC-Demo",
  "algorithm": "ML-KEM-512 + ML-DSA-44",
  "security_level": 512,
  "kem_ciphertext": "base64-encoded-kem-data",
  "encrypted_message": "base64-encoded-aes-data",
  "signature": "base64-encoded-signature-data"
}
```

## API Reference

### Quick Functions
```python
from pqcrypto import quick_encrypt, quick_decrypt, quick_keypair

# Generate keys
pub_key, priv_key = quick_keypair(512)

# Encrypt message
encrypted = quick_encrypt("Hello World!", pub_key, 512)

# Decrypt message
message = quick_decrypt(encrypted['kem_ciphertext'], 
                       encrypted['encrypted_message'], 
                       priv_key, 512)
```

### Class-based Usage
```python
from pqcrypto import PQCrypto

# Initialize
crypto = PQCrypto(512)

# Generate complete keypair
keys = crypto.generate_full_keypair()

# Save keys
crypto.save_keys_to_file(keys, "my_keys.json")

# Encrypt and sign
encrypted = crypto.encrypt("Secret message", recipient_public_key)
signature = crypto.sign_message("Secret message", my_signing_key)

# Decrypt and verify
message = crypto.decrypt_from_dict(encrypted, my_private_key)
is_valid = crypto.verify_signature(message, signature, sender_public_key)
```

## License

This project is released under the MIT License. See LICENSE file for details.

## Contributing

Contributions are welcome! Please ensure all cryptographic implementations follow FIPS standards and include appropriate test coverage.

## Security Notice

This implementation is for educational and demonstration purposes. For production systems, ensure proper key management, secure key storage, and regular security audits.