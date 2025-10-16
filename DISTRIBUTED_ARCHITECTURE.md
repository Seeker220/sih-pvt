# Distributed Architecture and Production Deployment Guide

## Table of Contents
1. [Overview](#overview)
2. [Current MVP Architecture (Localhost)](#current-mvp-architecture-localhost)
3. [Distributed Production Architecture](#distributed-production-architecture)
4. [Key Distribution Strategies](#key-distribution-strategies)
5. [Post-Quantum Cryptography Key Exchange](#post-quantum-cryptography-key-exchange)
6. [Quantum Key Distribution (QKD) Integration](#quantum-key-distribution-qkd-integration)
7. [Security Considerations](#security-considerations)
8. [Implementation Roadmap](#implementation-roadmap)

---

## Overview

QuMail MVP is designed as a proof-of-concept that demonstrates quantum-secure email communication using four security levels. The current implementation runs on localhost for demonstration purposes. This document outlines the architecture required for production deployment across distributed systems.

---

## Current MVP Architecture (Localhost)

### How It Works

In the MVP, all components run on a single machine (localhost):

```
┌────────────────────────────────────────────────┐
│           Single Machine (localhost)           │
│                                                 │
│  ┌─────────────┐        ┌─────────────┐       │
│  │  QuMail GUI │───────▶│ Key Manager │       │
│  │             │        │  (Port 8001)│       │
│  └─────────────┘        └─────────────┘       │
│         │                      │               │
│         │                      ▼               │
│         ▼               key_storage.json       │
│  ┌─────────────┐       (AES-256 encrypted)    │
│  │IMAP/SMTP    │                               │
│  │Email Server │                               │
│  └─────────────┘                               │
│                                                 │
└────────────────────────────────────────────────┘
```

### MVP Persistent Storage (New)

**Key Manager now maintains persistent storage**:
- Quantum keys (Level 1 & 2) are saved to disk: `key_manager/key_storage.json`
- Storage is encrypted at rest using AES-256-GCM
- Keys automatically load on server startup
- This simulates how real QKD hardware stores keys in secure memory

**Benefits**:
- ✅ Encrypted messages remain readable after Key Manager restarts
- ✅ Simulates real QKD system behavior (keys persist in hardware)
- ✅ Enables realistic testing of Level 1 and Level 2 encryption
- ✅ Graceful handling of corrupted storage (starts fresh)

**Implementation Details**:
```python
# Storage format (before encryption):
{
  "alice-bob": {
    "key": "base64_encoded_key",
    "timestamp": "2025-10-16T18:07:28.629227",
    "key_size": 256
  }
}

# Encryption: AES-256-GCM with PBKDF2-derived master key
# On disk: binary encrypted data (not human-readable)
```

**Configuration**:
- `ENABLE_PERSISTENCE=true` (default: enabled for MVP)
- `KEY_STORAGE_PATH=key_manager/key_storage.json`
- `MASTER_KEY_PASSWORD` (hardcoded for MVP, use vault in production)

**Production Considerations**:
- 🔒 Use Hardware Security Module (HSM) for master key
- 🔐 Implement key rotation policies
- 📝 Add audit logging for key access
- 🔄 Integrate with real QKD hardware key storage APIs

### Security Levels on Localhost

1. **Level 1 (OTP) and Level 2 (AES-256)**:
   - Both users access the SAME Key Manager instance on localhost
   - The Key Manager generates and returns identical keys for both users
   - **This works on localhost** because both Alice and Bob are accessing `http://localhost:8001`
   - **Will NOT work** across different computers since each would have their own localhost

2. **Level 3 (PQC)**:
   - Uses public-key cryptography with ML-KEM and ML-DSA
   - Keys are stored in local files (`~/.qumail/keys/`)
   - **Works across different computers** because:
     - Each user has their own keypair
     - Public keys can be shared out-of-band
     - No centralized key server is required
   - Recipients use sender's public key for encryption
   - Decryption uses recipient's private key (never shared)

3. **Level 4 (No Security)**:
   - Plain text transmission
   - Works everywhere (but provides no security)

### Testing with Two Users on Localhost

When testing Alice and Bob on the same laptop:
- Both connect to `http://localhost:8001` (same Key Manager)
- Level 1 & 2 work because they fetch the SAME quantum keys
- Level 3 works because each has their own keypair files

---

## Distributed Production Architecture

### Network Topology

For production deployment across multiple locations:

```
┌─────────────────────┐                  ┌─────────────────────┐
│  Alice's Computer   │                  │   Bob's Computer    │
│  (Location A)       │                  │   (Location B)      │
│                     │                  │                     │
│  ┌──────────────┐   │                  │   ┌──────────────┐  │
│  │ QuMail GUI   │   │                  │   │ QuMail GUI   │  │
│  └──────────────┘   │                  │   └──────────────┘  │
│         │            │                  │          │          │
│         ▼            │                  │          ▼          │
│  ┌──────────────┐   │                  │   ┌──────────────┐  │
│  │ IMAP/SMTP    │◀──┼──────────────────┼──▶│ IMAP/SMTP    │  │
│  └──────────────┘   │                  │   └──────────────┘  │
│         │            │                  │          │          │
│         │            │                  │          │          │
│         ▼            │                  │          ▼          │
│  ┌──────────────┐   │     Internet     │   ┌──────────────┐  │
│  │ Local KM     │   │        or        │   │ Local KM     │  │
│  │ Client/Proxy │───┼─────QKD Link─────┼───│ Client/Proxy │  │
│  └──────────────┘   │                  │   └──────────────┘  │
│                     │                  │                     │
└─────────────────────┘                  └─────────────────────┘
                            │
                            │
                            ▼
                ┌──────────────────────┐
                │ Centralized Key      │
                │ Distribution Server  │
                │ (KDS)                │
                │                      │
                │ - Key Synchronization│
                │ - QKD Integration    │
                │ - Key Database       │
                └──────────────────────┘
```

### Challenges with Levels 1 & 2 in Distribution

**Problem**: Level 1 (OTP) and Level 2 (AES-256) require both sender and receiver to have the SAME quantum keys.

**Why localhost works**:
- Both users connect to `http://localhost:8001`
- The Key Manager returns synchronized keys

**Why different computers DON'T work by default**:
- Each computer has its own `localhost` (127.0.0.1)
- Alice's localhost ≠ Bob's localhost
- Two separate Key Manager instances would generate DIFFERENT keys

---

## Key Distribution Strategies

### Strategy 1: Centralized Key Distribution Server (KDS)

**Architecture**:
```
QuMail (Alice) ──▶ https://kds.qumail.example.com/api/v1/keys/alice-bob
QuMail (Bob)   ──▶ https://kds.qumail.example.com/api/v1/keys/alice-bob
```

**Implementation**:
1. Deploy the Key Manager as a centralized server
2. Use HTTPS for secure communication
3. Both users connect to the same server URL
4. The KDS maintains a database of user pairs and their quantum keys

**Configuration**:
```python
# In QuMail configuration
KM_URL = "https://kds.qumail.example.com"
```

**Pros**:
- Simple to implement
- Centralized key management
- Works with existing MVP code (just change URL)

**Cons**:
- Single point of failure
- Requires trust in the central server
- Key transmission over network (needs PQC protection)

### Strategy 2: Quantum Key Distribution (QKD) Network

**Architecture**:
```
┌─────────────┐                          ┌─────────────┐
│ Alice's KM  │◀────QKD Network──────────▶│  Bob's KM   │
│   Node      │   (Fiber Optic Link)      │   Node      │
└─────────────┘                          └─────────────┘
```

**Implementation**:
1. Each user has a local Key Manager node
2. Nodes are connected via QKD hardware (e.g., IDQ or Toshiba QKD systems)
3. Quantum keys are distributed point-to-point
4. Local nodes synchronize keys automatically

**Pros**:
- True quantum security (QKD provides information-theoretic security)
- No centralized server needed
- Keys never traverse untrusted networks

**Cons**:
- Requires expensive QKD hardware
- Limited to direct connections or trusted node networks
- Complex infrastructure

### Strategy 3: Hybrid Approach (Recommended for Production)

**Architecture**:
```
┌──────────────────────────────────────────────────────┐
│         Hybrid Key Distribution System               │
│                                                       │
│  ┌─────────────┐         ┌─────────────┐            │
│  │   Level 1   │◀───────▶│     QKD     │            │
│  │   Level 2   │         │   Network   │            │
│  └─────────────┘         └─────────────┘            │
│                                                       │
│  ┌─────────────┐         ┌─────────────┐            │
│  │   Level 3   │◀───────▶│     PKI     │            │
│  │    (PQC)    │         │   + DNSSEC  │            │
│  └─────────────┘         └─────────────┘            │
│                                                       │
└──────────────────────────────────────────────────────┘
```

**Implementation**:

**For Levels 1 & 2 (Quantum Keys)**:
- Use QKD network for high-security users
- OR use centralized KDS with PQC-protected channels
- OR use pre-shared quantum keys (loaded locally)

**For Level 3 (PQC Public Keys)**:
- Use public key infrastructure (PKI)
- Distribute public keys via:
  - Email with digital signatures
  - Secure key servers (HTTPS)
  - DNSSEC-protected DNS records
  - Blockchain-based key registry
  - In-person exchange via QR codes

---

## Post-Quantum Cryptography Key Exchange

### Level 3 Key Distribution (ML-KEM + ML-DSA)

Level 3 uses asymmetric cryptography and does NOT require a quantum key distribution system.

### Key Generation and Distribution

**1. Key Generation** (Already Implemented):
```bash
# Alice generates her keypair
python pqc_toolkit.py generate alice

# Output:
# - alice_public_keys.json   (can be shared)
# - alice_private_keys.json  (NEVER share)
```

**2. Public Key Distribution Methods**:

#### Method A: Email-Based Exchange
```
Step 1: Alice generates keypair
Step 2: Alice sends alice_public_keys.json to Bob via email
Step 3: Bob sends bob_public_keys.json to Alice via email
Step 4: Both users import keys into QuMail
```

**Verification**: Use fingerprint verification
```bash
python pqc_toolkit.py fingerprint alice_public_keys.json
# Output: SHA256 hash for verification via phone/SMS
```

#### Method B: Centralized Key Server
```
┌────────────────────────────────────────┐
│   PQC Public Key Server (HTTPS)       │
│                                        │
│   GET /api/keys/alice@example.com     │
│   Returns: alice_public_keys.json     │
│                                        │
│   - HTTPS (TLS 1.3)                   │
│   - Certificate Pinning               │
│   - Key Signing (ML-DSA signatures)   │
└────────────────────────────────────────┘
```

#### Method C: DNSSEC + DANE
Store PQC public keys in DNS records:
```
alice._pqc.example.com. IN TLSA (
    3 1 1 <ML-KEM-512-public-key-hash>
)
```

#### Method D: Blockchain/Distributed Ledger
- Store public keys on a blockchain
- Immutable, verifiable, decentralized
- Examples: Ethereum, Hyperledger, or custom chain

#### Method E: In-Person Exchange
- QR code containing public key
- NFC transfer
- USB key exchange
- Best for high-security scenarios

### Security Considerations for Level 3

**Threat Model**:
1. **Man-in-the-Middle (MITM)**: 
   - Attacker could substitute public keys
   - **Mitigation**: Fingerprint verification out-of-band

2. **Key Server Compromise**:
   - Attacker gains access to key server
   - **Mitigation**: Key signing + transparency logs

3. **Quantum Computer Attack**:
   - NOT a threat - ML-KEM is quantum-resistant
   - Level 3 is secure against quantum attacks

**Best Practices**:
1. Always verify public key fingerprints
2. Use multiple verification channels (email + phone)
3. Implement key rotation policies
4. Use signed keys (ML-DSA signatures)
5. Monitor key server logs for unauthorized changes

---

## Quantum Key Distribution (QKD) Integration

### What is QKD?

Quantum Key Distribution uses quantum mechanics to distribute cryptographic keys with information-theoretic security. Any attempt to eavesdrop disturbs the quantum states, revealing the attack.

### QKD for Levels 1 & 2

**Current MVP**: Simulated QKD (Key Manager generates pseudo-random keys)

**Production QKD**: Real quantum hardware (e.g., IDQ Clavis, Toshiba QKD, QuantumCTek)

### Integration Architecture

```
┌────────────────────────────────────────────────────┐
│              QKD Hardware Layer                    │
│                                                     │
│  ┌────────────┐  Fiber   ┌────────────┐           │
│  │  Alice's   │◀─Optic──▶│   Bob's    │           │
│  │ QKD Device │  Link    │ QKD Device │           │
│  └────────────┘          └────────────┘           │
│        │                        │                  │
│        │                        │                  │
│        ▼                        ▼                  │
│  ┌────────────┐          ┌────────────┐           │
│  │  Key       │          │  Key       │           │
│  │  Manager   │          │  Manager   │           │
│  │  (Alice)   │          │  (Bob)     │           │
│  └────────────┘          └────────────┘           │
│        │                        │                  │
│        ▼                        ▼                  │
│  ┌────────────┐          ┌────────────┐           │
│  │  QuMail    │          │  QuMail    │           │
│  │  (Alice)   │          │  (Bob)     │           │
│  └────────────┘          └────────────┘           │
│                                                     │
└────────────────────────────────────────────────────┘
```

### Implementation Steps

**1. Hardware Deployment**:
- Install QKD transmitter at Alice's location
- Install QKD receiver at Bob's location
- Connect with dedicated fiber optic cable

**2. Key Manager Integration**:
```python
# Modify key_manager.py to interface with QKD hardware

from qkd_driver import QKDInterface  # Hardware vendor SDK

class KeyManager:
    def __init__(self):
        self.qkd = QKDInterface()  # Connect to QKD device
    
    def get_qkd_key(self, key_id, key_size):
        # Fetch key from QKD hardware
        key = self.qkd.fetch_key(key_size)
        return key
```

**3. ETSI QKD 014 API Compliance**:
The current Key Manager already follows ETSI GS QKD 014 standard:
- `/api/v1/keys/{key_id}/dec_keys` endpoint
- Supports key_size parameter
- Returns keys in base64 format

**4. Key Synchronization**:
QKD devices generate identical keys on both sides:
- Alice's QKD device generates key K
- Bob's QKD device receives and reconstructs key K
- Both Key Managers store K indexed by user pair

**5. Security Enhancements**:
- Use authenticated encryption (AES-GCM) for key storage
- Implement key lifetimes and automatic rotation
- Log all key accesses for auditing
- Use Hardware Security Modules (HSMs) for key storage

### QKD Network Architecture

**Point-to-Point QKD**:
```
Alice ◀───QKD───▶ Bob
```
- Direct fiber connection
- Maximum security
- Limited to two endpoints

**Trusted Node Network**:
```
Alice ◀─QKD─▶ Node1 ◀─QKD─▶ Node2 ◀─QKD─▶ Bob
```
- Keys are decrypted and re-encrypted at trusted nodes
- Extends range beyond single QKD link
- Nodes must be physically secured

**Quantum Network (Future)**:
```
Alice ◀───Quantum Internet───▶ Bob
```
- Quantum repeaters (still in research)
- End-to-end quantum entanglement
- No trusted nodes needed

---

## Security Considerations

### Key Protection in Transit

**Problem**: How do we protect keys when transmitted over the network?

**Solutions**:

1. **For Quantum Keys (Levels 1 & 2)**:
   - **Option A**: QKD hardware (quantum-secure by design)
   - **Option B**: PQC-encrypted channels (use ML-KEM to encrypt key transmission)
   - **Option C**: Pre-shared keys (loaded locally, never transmitted)

2. **For PQC Public Keys (Level 3)**:
   - Public keys can be transmitted in the clear
   - Use digital signatures (ML-DSA) to ensure authenticity
   - Verify fingerprints out-of-band

### Key Storage Security

**Requirements**:
- Encrypt private keys at rest (AES-256)
- Use Hardware Security Modules (HSMs) in production
- Implement access controls (OS-level permissions)
- Secure deletion of used one-time pad keys

**MVP Implementation** (Key Manager Persistent Storage):
The Key Manager now implements encrypted storage for quantum keys:
- Keys saved to `key_manager/key_storage.json`
- Encrypted with AES-256-GCM before writing to disk
- Master key derived from password using PBKDF2-HMAC-SHA256
- Automatic load on startup, auto-save on key operations
- Graceful handling of corrupted files

**Implementation Example**:
```python
# Current MVP implementation in key_manager.py:
# 1. Derive master key from password
master_key = PBKDF2HMAC(algorithm=hashes.SHA256(), 
                        length=32, salt=SALT, 
                        iterations=100000)

# 2. Encrypt storage data with AES-GCM
aesgcm = AESGCM(master_key)
nonce = os.urandom(12)
ciphertext = aesgcm.encrypt(nonce, plaintext, None)

# 3. Save to disk: nonce + ciphertext
with open('key_storage.json', 'wb') as f:
    f.write(nonce + ciphertext)
```

**Production Upgrade Path**:
```python
# For production, replace file storage with HSM:
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Use HSM for key storage and encryption
hsm = HSMInterface()
encrypted_key = hsm.encrypt(key_material)
hsm.store_key(key_id, encrypted_key)
```

### Trust Model

**Current MVP**:
- Users trust the Key Manager simulator
- Keys stored in memory (not persistent)
- No authentication

**Production Requirements**:
1. **Mutual Authentication**:
   - Users authenticate to Key Manager (username/password + 2FA)
   - Key Manager authenticates to users (TLS certificates)

2. **Zero-Trust Architecture**:
   - Assume network is hostile
   - Encrypt all communications
   - Verify all inputs

3. **Audit Logging**:
   - Log all key requests
   - Monitor for anomalies
   - Alert on suspicious activity

### Quantum Threat Timeline

**Current Status (2025)**:
- Large-scale quantum computers don't exist yet
- PQC algorithms (ML-KEM, ML-DSA) are quantum-resistant
- Harvest now, decrypt later (HNDL) attacks are a concern

**Recommendations**:
1. **Immediate**: Use Level 3 (PQC) for all sensitive communications
2. **Short-term**: Implement QKD for critical users (government, finance)
3. **Long-term**: Transition all users to quantum-secure methods

**"Harvest Now, Decrypt Later" Mitigation**:
- Attackers may record encrypted traffic today
- Decrypt it later when quantum computers are available
- **Solution**: Use PQC (Level 3) NOW for forward secrecy

---

## Implementation Roadmap

### Phase 1: MVP (Current) - Localhost Demonstration
**Status**: ✅ Complete
- Single-machine deployment
- All 4 security levels functional
- Key Manager simulator
- PyQt6 GUI

### Phase 2: Centralized KDS (3-6 months)
**Goals**:
- Deploy Key Manager as cloud service
- HTTPS API with authentication
- PostgreSQL database for key storage
- User registration and management

**Deliverables**:
1. Cloud-hosted Key Distribution Server
2. User authentication system
3. Web dashboard for key management
4. Docker containerization

### Phase 3: PQC Public Key Infrastructure (6-9 months)
**Goals**:
- Public key registry
- Key signing and verification
- Certificate transparency logs
- DNSSEC integration

**Deliverables**:
1. PQC Public Key Server (HTTPS API)
2. Key verification tools
3. Browser extension for key lookup
4. Mobile app for key exchange via QR codes

### Phase 4: QKD Integration (9-18 months)
**Goals**:
- Interface with commercial QKD hardware
- Trusted node network deployment
- Key synchronization protocols
- HSM integration

**Deliverables**:
1. QKD hardware drivers
2. Trusted node software
3. Network monitoring dashboard
4. SLA guarantees for key availability

### Phase 5: Quantum Network (18-36 months)
**Goals**:
- Research quantum repeaters
- Develop quantum internet protocols
- Collaborate with quantum network projects

**Deliverables**:
1. Quantum network protocol specification
2. Prototype quantum repeater integration
3. Research papers and publications
4. Standards contributions (IETF, ETSI)

---

## Conclusion

**Current MVP Status**:
- ✅ **Level 1 & 2 work on localhost** (same Key Manager)
- ✅ **Level 3 works across different computers** (public-key crypto)
- ✅ **Level 4 works everywhere** (no encryption)

**For Production Deployment**:
1. **Level 1 & 2**: Need centralized KDS or QKD network
2. **Level 3**: Need PKI for public key distribution
3. **Security**: Use PQC to protect all key transmissions
4. **QKD**: Provides ultimate security but requires expensive infrastructure

**Recommended Path Forward**:
1. Start with **centralized KDS** for Levels 1 & 2 (easy to deploy)
2. Build **PKI for Level 3** public keys (essential for scale)
3. Pilot **QKD integration** with select high-security users
4. Research **quantum networks** for future-proof architecture

**Key Takeaway**: 
The MVP demonstrates the concepts, but production requires robust key management infrastructure. Post-Quantum Cryptography (Level 3) is ready for deployment NOW, while full QKD integration (Levels 1 & 2) requires more investment in hardware and infrastructure.

---

## Additional Resources

### Standards and Specifications
- [ETSI GS QKD 014](https://www.etsi.org/deliver/etsi_gs/QKD/001_099/014/01.01.01_60/gs_QKD014v010101p.pdf) - Key Delivery API
- [NIST FIPS 203](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf) - ML-KEM
- [NIST FIPS 204](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf) - ML-DSA
- [RFC 8555](https://datatracker.ietf.org/doc/html/rfc8555) - ACME (for automated certificate management)

### QKD Vendors
- [ID Quantique (IDQ)](https://www.idquantique.com/)
- [Toshiba QKD](https://www.toshiba.eu/quantum/)
- [QuantumCTek](http://www.quantum-info.com/en/)
- [Qubitekk](https://qubitekk.com/)

### Research Projects
- [SECOQC](https://www.secoqc.net/) - European Quantum Communication
- [Tokyo QKD Network](https://www.nict.go.jp/en/quantum/) - Japan's quantum network
- [Quantum Internet Alliance](https://quantum-internet.team/) - EU research initiative

---

**Document Version**: 1.0  
**Last Updated**: October 2025  
**Maintainers**: QuMail Team
