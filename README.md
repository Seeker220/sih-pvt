# QuMail - Quantum Secure Email Client

![SIH 2025](https://img.shields.io/badge/SIH-2025-blue)
![Problem Statement](https://img.shields.io/badge/PS-SIH25179-green)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Status](https://img.shields.io/badge/Status-MVP-orange)

A Quantum Secure Email Client Application implementing multiple security levels including Quantum Key Distribution (QKD), Post-Quantum Cryptography (PQC), and traditional encryption methods.

## 🎯 Problem Statement

**SIH25179**: Quantum Secure Email Client Application

Develop an email client application (QuMail) that integrates Quantum Key Distribution (QKD) service with existing email protocols to enhance email communication security while maintaining compatibility with widely used email servers (Gmail, Yahoo Mail, etc.).

## ✨ Features

### Multi-Level Security Architecture

QuMail provides **four distinct security levels**:

1. **Level 1: Quantum Secure (OTP)**
   - One-Time Pad encryption
   - Uses quantum keys from Key Manager (KM)
   - Provides theoretical perfect secrecy

2. **Level 2: Quantum-aided AES**
   - AES-256 encryption in CBC mode
   - Symmetric keys derived from quantum source
   - Fast and quantum-resistant

3. **Level 3: Post-Quantum Cryptography (PQC)**
   - ML-KEM-512 (FIPS 203) for key encapsulation
   - ML-DSA-44 (FIPS 204) for digital signatures
   - Quantum-resistant asymmetric encryption

4. **Level 4: No Security**
   - Plaintext transmission
   - For testing and non-sensitive communications

### Core Components

#### 1. Key Manager (KM) Simulator
- ETSI GS QKD 014 compliant REST API
- Simulates Quantum Key Distribution
- Provides synchronized keys for user pairs
- Runs on `http://localhost:8001`

#### 2. EncryptionManager Module
- Unified cryptographic interface
- Handles all four security levels
- Integrates with KM and PQCrypto module
- Transport-safe message encoding

#### 3. QuMail Desktop Application

**Two UI Options Available:**

**A. ElectronJS Frontend (Recommended)** - Modern web-based UI
- Clean, responsive HTML/CSS/JS interface
- Better error handling for invalid credentials
- Modern gradient design with smooth animations
- Cross-platform support (Windows, macOS, Linux)
- All security levels supported
- See [electron-app/README.md](electron-app/README.md) for details

**B. PyQt6 GUI** - Traditional desktop application
- Native desktop UI
- Email client (IMAP/SMTP)
- Security level selector
- Automatic encryption/decryption
- Works with Gmail, Outlook, etc.
- Folder support (Inbox, Sent, Drafts, Trash)

#### 4. PQC Toolkit
- Standalone command-line utility
- Generate PQC keypairs (ML-KEM + ML-DSA)
- Decrypt Level 3 encrypted messages
- Verify digital signatures
- Export/import keys as JSON files
- See [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md) for details

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Gmail account with App Password (or other email service)
- 500MB free disk space

### Installation

```bash
# Clone the repository
git clone https://github.com/Seeker220/sih-pvt.git
cd sih-pvt

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running QuMail

#### Option 1: ElectronJS Frontend (Recommended)

**Prerequisites:**
- Node.js 16+ installed from https://nodejs.org/

**On Linux/macOS:**
```bash
./start_qumail_electron.sh
```

**On Windows:**
```batch
start_qumail_electron.bat
```

See [electron-app/README.md](electron-app/README.md) for detailed setup and usage.

#### Option 2: PyQt6 GUI (Classic)

**On Linux/macOS:**
```bash
./start_qumail.sh
```

**On Windows:**
```batch
start_qumail.bat
```

#### Option 2: Manual Start

**Terminal 1 - Start Key Manager:**
```bash
python key_manager/key_manager.py
```

**Terminal 2 - Start QuMail:**
```bash
python qumail/qumail_app.py
```

### First Login

1. Enter your email credentials:
   - **Email**: your.email@gmail.com
   - **App Password**: (16-character Gmail app password)
   - **IMAP Server**: imap.gmail.com
   - **SMTP Server**: smtp.gmail.com
   - **KM Server**: http://localhost:8001

2. Click **Login**

3. Start sending secure emails!

For detailed setup instructions, see **[SETUP.md](SETUP.md)**

## 📚 Documentation

- **[SETUP.md](SETUP.md)** - Complete installation and usage guide
- **[DEMO_GUIDE.md](DEMO_GUIDE.md)** - Comprehensive demo guide for all 4 security levels
- **[DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md)** - Production deployment and distributed key management guide
- **[PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md)** - PQC Toolkit usage guide
- **[key_manager/README.md](key_manager/README.md)** - Key Manager API documentation
- **[qumail/README.md](qumail/README.md)** - QuMail application details
- **[pqcrypt_module/README.md](pqcrypt_module/README.md)** - PQC cryptography documentation

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    QuMail Desktop App                   │
│                      (PyQt6 GUI)                        │
└─────────────────────────────────────────────────────────┘
                            │
                            │ Uses
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  EncryptionManager                      │
│    ┌──────────┬──────────┬──────────┬──────────┐      │
│    │ Level 1  │ Level 2  │ Level 3  │ Level 4  │      │
│    │   OTP    │   AES    │   PQC    │   None   │      │
│    └──────────┴──────────┴──────────┴──────────┘      │
└─────────────────────────────────────────────────────────┘
         │                │               │
         ▼                ▼               │
┌──────────────────┐  ┌──────────────────┐
│  Key Manager     │  │  PQCrypto Module │
│  (KM Simulator)  │  │  (ML-KEM+ML-DSA) │
│  ETSI GS QKD 014 │  │  FIPS 203 + 204  │
└──────────────────┘  └──────────────────┘
```

## 🧪 Testing

### Comprehensive Test Suite

Run the full integration test suite:

```bash
# Start Key Manager first
python key_manager/key_manager.py

# In another terminal, run tests
python test_qumail.py
```

This tests:
- Key Manager API endpoints
- PQCrypto module (ML-KEM + ML-DSA)
- EncryptionManager (all 4 security levels)

### Demo All Security Levels

For a comprehensive guide on testing all 4 security levels, see **[DEMO_GUIDE.md](DEMO_GUIDE.md)**.

Quick test of each level:

**Level 4 (Plaintext):**
```bash
python3 << 'EOF'
from qumail.encryption_manager import EncryptionManager
em = EncryptionManager()
msg = "Hello World"
encrypted = em.encrypt(msg, 4)
print(f"Encrypted: {encrypted}")
decrypted = em.decrypt(encrypted, 4)
print(f"Decrypted: {decrypted}")
EOF
```

**Level 1 (OTP):**
```bash
python3 << 'EOF'
from qumail.encryption_manager import EncryptionManager
em = EncryptionManager()
msg = "Secret message"
encrypted = em.encrypt(msg, 1, sender_email="alice@test.com", recipient_email="bob@test.com")
decrypted = em.decrypt(encrypted, 1, sender_email="alice@test.com", recipient_email="bob@test.com")
print(f"Success: {msg == decrypted}")
EOF
```

**Level 3 (PQC):**
```bash
# Generate keypairs
python pqc_toolkit.py generate alice
python pqc_toolkit.py generate bob

# Test encryption/decryption in Python
python3 << 'EOF'
from qumail.encryption_manager import EncryptionManager
from pqcrypt_module.pqcrypto import PQCrypto

crypto = PQCrypto(512)
alice_keys = crypto.load_keys_from_file('alice_private_keys.json')
bob_keys = crypto.load_keys_from_file('bob_private_keys.json')

em = EncryptionManager()
msg = "PQC encrypted message"
encrypted = em.encrypt(msg, 3,
    recipient_public_key=bob_keys['encryption_public'],
    recipient_signing_key=bob_keys['signing_public'],
    sender_signing_private_key=alice_keys['signing_private'])

# Save and decrypt with toolkit
with open('test_msg.txt', 'w') as f:
    f.write(encrypted)
EOF

python pqc_toolkit.py decrypt test_msg.txt bob_private_keys.json alice_public_keys.json
```

### Demo Script

See the EncryptionManager in action:

```bash
# Start Key Manager first
python key_manager/key_manager.py

# In another terminal, run demo
python demo_encryption.py
```

This demonstrates all four security levels with example code.

### Test Key Manager

```bash
# Start the server
python key_manager/key_manager.py

# In another terminal, test the API
curl http://localhost:8001/api/v1/keys/alice-bob/dec_keys
```

### Test PQCrypto Module

```bash
cd pqcrypt_module
python keygen.py alice
python keygen.py bob
python encrypt_message.py alice bob "Secret message"
python decrypt_message.py bob alice encrypted_message_from_alice_to_bob.json
```

## 📁 Project Structure

```
sih-pvt/
├── key_manager/           # Key Manager simulator
│   ├── key_manager.py     # ETSI GS QKD 014 API
│   ├── requirements.txt
│   └── README.md
├── qumail/                # Main application
│   ├── qumail_app.py      # Desktop GUI (PyQt6)
│   ├── encryption_manager.py  # Crypto module
│   ├── __init__.py
│   └── README.md
├── pqcrypt_module/        # Post-Quantum Crypto
│   ├── pqcrypto.py        # ML-KEM + ML-DSA implementation
│   ├── keygen.py          # Key generation utility
│   ├── encrypt_message.py # Encryption utility
│   ├── decrypt_message.py # Decryption utility
│   ├── requirements.txt
│   └── README.md
├── pqc_toolkit.py         # Standalone PQC toolkit
├── requirements.txt       # All dependencies
├── SETUP.md              # Detailed setup guide
├── DEMO_GUIDE.md         # Comprehensive demo guide for all security levels
├── PQC_TOOLKIT_README.md # PQC Toolkit documentation
├── README.md             # This file
├── test_qumail.py        # Integration test suite
├── demo_encryption.py    # Demo/example script
├── start_qumail.sh       # Linux/macOS launcher
└── start_qumail.bat      # Windows launcher
```

### Key Files Explained

- **key_manager.py**: FastAPI server simulating QKD system
- **encryption_manager.py**: Core crypto module with all 4 security levels
- **qumail_app.py**: Main desktop GUI application
- **pqcrypto.py**: PQC implementation (ML-KEM + ML-DSA)
- **pqc_toolkit.py**: Standalone command-line utility for PQC operations
- **test_qumail.py**: Automated test suite
- **demo_encryption.py**: Example usage of EncryptionManager
- **DEMO_GUIDE.md**: Complete guide for testing all security levels

## 🔐 Security Standards

- **ETSI GS QKD 014**: Key delivery API standard
- **FIPS 203**: ML-KEM (Module-Lattice-Based Key Encapsulation)
- **FIPS 204**: ML-DSA (Module-Lattice-Based Digital Signature)
- **AES-256**: Advanced Encryption Standard
- **One-Time Pad**: Information-theoretically secure

## ⚠️ Important Notes

### For Gmail Users

You **MUST** use an App Password, not your regular Gmail password:
1. Enable 2-Factor Authentication
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use the 16-character password in QuMail

### MVP Limitations

This is a **Minimum Viable Product** for demonstration:
- Level 3 (PQC) requires manual key exchange setup
- Key Manager is a simulator (not a real QKD system)
- Not production-ready (requires security hardening)

For production use, implement:
- Real QKD hardware integration
- Secure key storage (HSM)
- Public key infrastructure for Level 3
- Certificate validation
- Comprehensive logging and auditing

### Production Deployment

**Important**: The current MVP runs on localhost. For distributed deployment:

- **Levels 1 & 2** (Quantum Keys): Require centralized Key Distribution Server or QKD network
  - On localhost: Both users access the same Key Manager (works)
  - Different computers: Need shared KDS or QKD hardware (see [DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md))

- **Level 3** (PQC): Works across different computers
  - Uses public-key cryptography (ML-KEM + ML-DSA)
  - Public keys can be exchanged via email, key servers, or in-person
  - No centralized server required

For detailed information on production deployment, key distribution strategies, and QKD integration, see **[DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md)**.

## 🛠️ Technology Stack

- **Python 3.8+**
- **PyQt6** - GUI framework
- **FastAPI** - Key Manager API
- **kyber-py** - ML-KEM implementation
- **dilithium-py** - ML-DSA implementation
- **cryptography** - AES and low-level crypto
- **requests** - HTTP client
- **imaplib/smtplib** - Email protocols (built-in)

## 🤝 Contributing

This is a SIH 2025 project. Contributions should follow:
1. NIST PQC standards
2. ETSI QKD specifications
3. Secure coding practices

## 📞 Support

For issues:
1. Check [SETUP.md](SETUP.md) troubleshooting section
2. Review [API documentation](http://localhost:8001/docs)
3. Check terminal logs for errors

## 📄 License

MIT License - See LICENSE file for details

## 👥 Team

**SIH 2025 Team**
- Problem Statement: SIH25179
- Category: Blockchain & Cybersecurity
- Organization: Industry Personnel

## 🎓 Resources

- [NIST PQC Standards](https://csrc.nist.gov/News/2024/postquantum-cryptography-fips-approved)
- [ETSI QKD Standards](https://www.etsi.org/technologies/quantum-key-distribution)
- [ML-KEM Documentation](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf)
- [ML-DSA Documentation](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf)

---

**Built for SIH 2025 | Quantum Security for Everyone 🔐**
