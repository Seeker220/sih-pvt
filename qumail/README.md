# QuMail Application

The main QuMail desktop application and encryption manager.

## Components

- `qumail_app.py` - PyQt6-based desktop GUI application
- `encryption_manager.py` - Master cryptographic module handling all 4 security levels

## Running

```bash
python qumail_app.py
```

Make sure the Key Manager is running first!

## Encryption Levels

1. **Level 1: Quantum Secure (OTP)** - One-Time Pad with keys from KM
2. **Level 2: Quantum-aided AES** - AES-256 with keys from KM
3. **Level 3: Post-Quantum Crypto** - ML-KEM + ML-DSA
4. **Level 4: No Security** - Plaintext

## Dependencies

- PyQt6
- requests
- cryptography
- pqcrypt_module (../pqcrypt_module)
