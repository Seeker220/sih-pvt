# QuMail Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                              │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              QuMail Desktop Application                      │  │
│  │                    (qumail_app.py)                          │  │
│  │                                                              │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │  │
│  │  │Login Window  │  │Main Window   │  │Compose Window│     │  │
│  │  │              │  │              │  │              │     │  │
│  │  │• Email       │  │• Inbox List  │  │• To/Subject  │     │  │
│  │  │• Password    │  │• IMAP Fetch  │  │• Message     │     │  │
│  │  │• KM URL      │  │• View Email  │  │• Level 1-4   │     │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘     │  │
│  │                                                              │  │
│  │  Technology: PyQt6                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ Uses
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CRYPTOGRAPHIC LAYER                              │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              EncryptionManager Module                        │  │
│  │              (encryption_manager.py)                        │  │
│  │                                                              │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │  │
│  │  │ Level 1  │  │ Level 2  │  │ Level 3  │  │ Level 4  │  │  │
│  │  │   OTP    │  │  AES-256 │  │   PQC    │  │   None   │  │  │
│  │  │          │  │          │  │          │  │          │  │  │
│  │  │• XOR     │  │• AES-CBC │  │• ML-KEM  │  │• Plain   │  │  │
│  │  │• KM keys │  │• KM keys │  │• ML-DSA  │  │• text    │  │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │  │
│  │                                                              │  │
│  │  Methods:                                                    │  │
│  │  • encrypt(message, level, **kwargs)                        │  │
│  │  • decrypt(ciphertext, level, **kwargs)                     │  │
│  │  • pack_pqc_data() / unpack_pqc_data()                      │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
           │                              │                  │
           │ Level 1 & 2                 │ Level 3          │
           ▼                              ▼                  │
┌────────────────────────┐    ┌────────────────────────┐   │
│  Key Manager (KM)      │    │  PQCrypto Module       │   │
│  (key_manager.py)      │    │  (pqcrypto.py)         │   │
│                        │    │                        │   │
│  ┌──────────────────┐ │    │  ┌──────────────────┐ │   │
│  │ ETSI GS QKD 014  │ │    │  │ ML-KEM-512       │ │   │
│  │ REST API         │ │    │  │ (FIPS 203)       │ │   │
│  │                  │ │    │  ├──────────────────┤ │   │
│  │• GET /dec_keys   │ │    │  │ ML-DSA-44        │ │   │
│  │• POST /release   │ │    │  │ (FIPS 204)       │ │   │
│  │• GET /active     │ │    │  ├──────────────────┤ │   │
│  │• GET /health     │ │    │  │ AES-128 Fernet   │ │   │
│  │                  │ │    │  └──────────────────┘ │   │
│  └──────────────────┘ │    │                        │   │
│                        │    │  • Hybrid encryption   │   │
│  • os.urandom()        │    │  • Key encapsulation   │   │
│  • Key sync (pairs)    │    │  • Digital signatures  │   │
│  • Port 8001           │    │  • 512/768/1024 bits   │   │
│                        │    │                        │   │
│  Technology: FastAPI   │    │  Technology:           │   │
│                        │    │  kyber-py,             │   │
│                        │    │  dilithium-py          │   │
└────────────────────────┘    └────────────────────────┘   │
                                                            │
                                                            │
                                                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      EMAIL INFRASTRUCTURE                           │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │                    Email Protocols                           │  │
│  │                                                              │  │
│  │  ┌────────────────────┐         ┌────────────────────┐     │  │
│  │  │  SMTP (Send)       │         │  IMAP (Receive)    │     │  │
│  │  │                    │         │                    │     │  │
│  │  │• smtp.gmail.com    │         │• imap.gmail.com    │     │  │
│  │  │• Port 465 (SSL)    │         │• Port 993 (SSL)    │     │  │
│  │  │• App Password      │         │• App Password      │     │  │
│  │  └────────────────────┘         └────────────────────┘     │  │
│  │                                                              │  │
│  │  Custom Header: X-QuMail-Security-Level                     │  │
│  │  Encrypted Body: Base64-encoded JSON payload                │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘


MESSAGE FLOW EXAMPLE (Level 2 - AES):
────────────────────────────────────

Alice sends to Bob:
1. User types message in QuMail
2. EncryptionManager.encrypt(msg, 2, sender=alice, recipient=bob)
3. EncryptionManager requests key from KM: /api/v1/keys/alice-bob/dec_keys
4. KM generates/returns quantum key (256 bits)
5. EncryptionManager encrypts with AES-256-CBC
6. QuMail sends email via SMTP with encrypted payload
7. Email arrives in Bob's inbox

Bob receives and decrypts:
1. QuMail fetches email via IMAP
2. Reads X-QuMail-Security-Level header (=2)
3. EncryptionManager.decrypt(ciphertext, 2, sender=alice, recipient=bob)
4. EncryptionManager requests same key from KM: /api/v1/keys/alice-bob/dec_keys
5. KM returns same synchronized key (for this pair)
6. EncryptionManager decrypts with AES-256-CBC
7. QuMail displays plaintext message to Bob


SECURITY LEVEL COMPARISON:
──────────────────────────

┌────────┬─────────────┬────────────┬──────────┬──────────────────┐
│ Level  │ Algorithm   │ Key Source │ Speed    │ Quantum Resistant│
├────────┼─────────────┼────────────┼──────────┼──────────────────┤
│   1    │ OTP (XOR)   │    KM      │ Medium   │      Yes         │
│   2    │ AES-256     │    KM      │ Fast     │ Yes (key dist.)  │
│   3    │ ML-KEM+DSA  │    PQC     │ Medium   │      Yes         │
│   4    │ None        │    N/A     │ Instant  │      No          │
└────────┴─────────────┴────────────┴──────────┴──────────────────┘


FILE STRUCTURE:
──────────────

sih-pvt/
├── key_manager/
│   ├── key_manager.py         (214 lines) - ETSI GS QKD 014 API
│   ├── requirements.txt
│   └── README.md
│
├── qumail/
│   ├── qumail_app.py          (566 lines) - PyQt6 desktop app
│   ├── encryption_manager.py  (510 lines) - Master crypto module
│   ├── __init__.py
│   └── README.md
│
├── pqcrypt_module/
│   ├── pqcrypto.py            (386 lines) - ML-KEM + ML-DSA
│   ├── keygen.py
│   ├── encrypt_message.py
│   ├── decrypt_message.py
│   ├── requirements.txt
│   └── README.md
│
├── test_qumail.py             (294 lines) - Integration tests
├── demo_encryption.py         - Demo/examples
├── start_qumail.sh            - Linux/macOS launcher
├── start_qumail.bat           - Windows launcher
├── requirements.txt           - All dependencies
│
├── README.md                  - Project overview
├── SETUP.md                   - Installation guide
├── QUICKREF.md                - Developer reference
└── PROJECT_SUMMARY.md         - Complete summary


TECHNOLOGY STACK:
────────────────

Python 3.8+
├── GUI: PyQt6
├── API: FastAPI + Uvicorn
├── PQC: kyber-py + dilithium-py
├── Crypto: cryptography (AES, padding, etc.)
├── HTTP: requests
└── Email: imaplib + smtplib (built-in)


STANDARDS & COMPLIANCE:
──────────────────────

✅ ETSI GS QKD 014 - Key delivery API
✅ FIPS 203 - ML-KEM (Module-Lattice Key Encapsulation)
✅ FIPS 204 - ML-DSA (Module-Lattice Digital Signature)
✅ RFC 5321 - SMTP protocol
✅ RFC 3501 - IMAP protocol
```
