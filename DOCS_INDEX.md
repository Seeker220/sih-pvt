# QuMail Documentation Index

Welcome to the QuMail documentation! This index will help you find the right documentation for your needs.

## 🚀 Getting Started

**New to QuMail?** Start here:
1. [README.md](README.md) - Project overview and features
2. [SETUP.md](SETUP.md) - Installation and configuration guide
3. [QUICK_DEMO.md](QUICK_DEMO.md) - Quick demo reference (10 minutes)

## 📖 User Guides

### For End Users

- **[DEMO_GUIDE.md](DEMO_GUIDE.md)** - Comprehensive guide for all 4 security levels
  - Step-by-step instructions
  - Expected results and verification
  - How each level works
  - Cross-user scenarios
  - Troubleshooting

- **[QUICK_DEMO.md](QUICK_DEMO.md)** - Quick reference for demos
  - 1-page overview
  - 10-minute complete demo script
  - One-line test commands
  - Testing checklist

### For PQC (Level 3) Users

- **[PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md)** - PQC Toolkit documentation
  - Keypair generation
  - Key management
  - Decryption utility
  - Security best practices
  - Troubleshooting

## 🔧 Technical Documentation

### For Developers

- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Technical implementation details
  - Changes made to fix issues
  - Before/after code comparisons
  - Architecture decisions
  - Testing performed

- **[DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md)** - Production deployment guide
  - Localhost vs distributed architecture
  - Key distribution strategies (5 approaches)
  - Post-Quantum Cryptography key exchange
  - QKD integration roadmap
  - Security considerations
  - Implementation phases

### Component Documentation

- **[key_manager/README.md](key_manager/README.md)** - Key Manager API documentation
  - ETSI GS QKD 014 implementation
  - API endpoints
  - Usage examples

- **[qumail/README.md](qumail/README.md)** - QuMail application details
  - Architecture overview
  - Component descriptions

- **[pqcrypt_module/README.md](pqcrypt_module/README.md)** - PQC cryptography
  - ML-KEM and ML-DSA implementation
  - FIPS 203 & 204 compliance
  - Usage examples

## 📋 Quick Reference

### Choose Your Documentation

**I want to...**

- **Get started quickly** → [QUICK_DEMO.md](QUICK_DEMO.md)
- **Understand all features** → [DEMO_GUIDE.md](DEMO_GUIDE.md)
- **Install QuMail** → [SETUP.md](SETUP.md)
- **Use Level 3 (PQC)** → [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md)
- **Understand the code** → [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- **Plan production deployment** → [DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md)
- **Learn about security levels** → [README.md](README.md#features)
- **Troubleshoot issues** → [DEMO_GUIDE.md](DEMO_GUIDE.md#troubleshooting)
- **See API documentation** → [key_manager/README.md](key_manager/README.md)

## 🎯 Documentation by Security Level

### Level 4: No Security (Plaintext)

**Quick Start**: [QUICK_DEMO.md - Level 4](QUICK_DEMO.md#level-4-no-security-plaintext)

**Detailed Guide**: [DEMO_GUIDE.md - Level 4](DEMO_GUIDE.md#level-4-no-security-plaintext)

**Use Case**: Non-sensitive information, public data, compatibility testing

---

### Level 1: Quantum Secure (OTP)

**Quick Start**: [QUICK_DEMO.md - Level 1](QUICK_DEMO.md#level-1-quantum-secure-otp)

**Detailed Guide**: [DEMO_GUIDE.md - Level 1](DEMO_GUIDE.md#level-1-quantum-secure-otp)

**Requirements**: Key Manager must be running

**Use Case**: Maximum security, top-secret communications

---

### Level 2: Quantum-aided AES

**Quick Start**: [QUICK_DEMO.md - Level 2](QUICK_DEMO.md#level-2-quantum-aided-aes)

**Detailed Guide**: [DEMO_GUIDE.md - Level 2](DEMO_GUIDE.md#level-2-quantum-aided-aes)

**Requirements**: Key Manager must be running

**Use Case**: Daily secure communications, business emails

---

### Level 3: Post-Quantum Cryptography (PQC)

**Quick Start**: [QUICK_DEMO.md - Level 3](QUICK_DEMO.md#level-3-post-quantum-cryptography-pqc)

**Detailed Guide**: [DEMO_GUIDE.md - Level 3](DEMO_GUIDE.md#level-3-post-quantum-cryptography-pqc)

**Toolkit Guide**: [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md)

**Requirements**: Keypairs must be generated and exchanged

**Use Case**: Quantum-resistant asymmetric encryption, no shared infrastructure

## 🧪 Testing & Validation

### Running Tests

```bash
# Start Key Manager
python key_manager/key_manager.py

# Run integration tests
python test_qumail.py
```

See [README.md - Testing](README.md#testing) for detailed test instructions.

### Demo Scripts

- **Quick Demo (10 min)**: [QUICK_DEMO.md - Complete Demo Script](QUICK_DEMO.md#complete-demo-script-10-minutes)
- **Full Demo (30+ min)**: [DEMO_GUIDE.md](DEMO_GUIDE.md)

### Verification Checklist

See [QUICK_DEMO.md - Testing Checklist](QUICK_DEMO.md#testing-checklist)

## 🐛 Troubleshooting

### Common Issues

**Key Manager Issues**:
- [DEMO_GUIDE.md - Level 1/2 Decryption Fails](DEMO_GUIDE.md#issue-level-12-decryption-fails)
- [QUICK_DEMO.md - Failed to fetch key](QUICK_DEMO.md#failed-to-fetch-key-from-key-manager)

**PQC Issues**:
- [DEMO_GUIDE.md - Level 3 Encryption/Decryption Fails](DEMO_GUIDE.md#issue-level-3-encryptiondecryption-fails)
- [PQC_TOOLKIT_README.md - Troubleshooting](PQC_TOOLKIT_README.md#troubleshooting)

**Gmail Issues**:
- [DEMO_GUIDE.md - Gmail Login Fails](DEMO_GUIDE.md#issue-gmail-login-fails)
- [QUICK_DEMO.md - Gmail login failed](QUICK_DEMO.md#gmail-login-failed)

**General Issues**:
- [DEMO_GUIDE.md - Troubleshooting](DEMO_GUIDE.md#troubleshooting)
- [QUICK_DEMO.md - Troubleshooting Quick Fixes](QUICK_DEMO.md#troubleshooting-quick-fixes)

## 📚 Additional Resources

### External Resources

- [NIST PQC Standards](https://csrc.nist.gov/News/2024/postquantum-cryptography-fips-approved)
- [ETSI QKD Standards](https://www.etsi.org/technologies/quantum-key-distribution)
- [ML-KEM Documentation (FIPS 203)](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf)
- [ML-DSA Documentation (FIPS 204)](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf)

### Project Resources

- **Project Summary**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Quick Reference**: [QUICKREF.md](QUICKREF.md)

## 📞 Getting Help

### Documentation Hierarchy

1. **Quick answers** → [QUICK_DEMO.md](QUICK_DEMO.md)
2. **Detailed explanations** → [DEMO_GUIDE.md](DEMO_GUIDE.md)
3. **Technical details** → [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
4. **Component docs** → Component-specific README files

### For Specific Topics

| Topic | Document | Section |
|-------|----------|---------|
| Installation | [SETUP.md](SETUP.md) | Installation |
| Level 4 Demo | [QUICK_DEMO.md](QUICK_DEMO.md) | Level 4 |
| Level 1 Demo | [DEMO_GUIDE.md](DEMO_GUIDE.md) | Level 1 |
| Level 2 Demo | [DEMO_GUIDE.md](DEMO_GUIDE.md) | Level 2 |
| Level 3 Demo | [DEMO_GUIDE.md](DEMO_GUIDE.md) | Level 3 |
| PQC Toolkit | [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md) | Usage |
| Key Manager | [key_manager/README.md](key_manager/README.md) | API |
| Security Levels | [README.md](README.md) | Features |
| Folder Support | [DEMO_GUIDE.md](DEMO_GUIDE.md) | Folder Support |
| Troubleshooting | [DEMO_GUIDE.md](DEMO_GUIDE.md) | Troubleshooting |
| Code Changes | [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | Technical Details |
| Production Deploy | [DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md) | Full Guide |

## 🎓 Learning Path

### For New Users

1. Read [README.md](README.md) - Understand what QuMail does
2. Follow [SETUP.md](SETUP.md) - Install and configure
3. Try [QUICK_DEMO.md](QUICK_DEMO.md) - Test basic functionality
4. Explore [DEMO_GUIDE.md](DEMO_GUIDE.md) - Learn all features

### For PQC Users

1. Read [README.md](README.md) - Understand Level 3
2. Install QuMail following [SETUP.md](SETUP.md)
3. Study [PQC_TOOLKIT_README.md](PQC_TOOLKIT_README.md) - Learn toolkit
4. Follow [DEMO_GUIDE.md - Level 3](DEMO_GUIDE.md#level-3-post-quantum-cryptography-pqc)

### For Developers

1. Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Understand changes
2. Review [DISTRIBUTED_ARCHITECTURE.md](DISTRIBUTED_ARCHITECTURE.md) - Production planning
3. Review component docs in subdirectories
4. Study [ARCHITECTURE.md](ARCHITECTURE.md) - System design
5. Check [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Project overview

## 📊 Documentation Statistics

- **Total Documentation Files**: 11+
- **Total Documentation Lines**: 3,600+
- **User Guides**: 3
- **Technical Guides**: 5
- **Component Docs**: 3+
- **Quick References**: 2

## 🔄 Document Update Policy

This documentation is maintained alongside the code. When features change:
1. Code changes are made first
2. Related documentation is updated immediately
3. All affected documents are checked for consistency

Last Updated: October 16, 2025

---

**Built for SIH 2025 | Problem Statement SIH25179**
**Quantum Security for Everyone 🔐**
