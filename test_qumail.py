#!/usr/bin/env python3
"""
QuMail MVP Integration Test Suite
Tests all components of the QuMail application
"""

import sys
import os
import time
import subprocess
import requests

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'qumail'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pqcrypt_module'))

from encryption_manager import EncryptionManager
from pqcrypto import PQCrypto


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def test_key_manager():
    """Test Key Manager server."""
    print_header("Testing Key Manager")
    
    try:
        # Test root endpoint
        response = requests.get("http://localhost:8001/", timeout=2)
        assert response.status_code == 200
        data = response.json()
        assert data['service'] == "Key Manager Simulator"
        print("✓ Key Manager root endpoint works")
        
        # Test health endpoint
        response = requests.get("http://localhost:8001/api/v1/health", timeout=2)
        assert response.status_code == 200
        print("✓ Key Manager health endpoint works")
        
        # Test key generation
        response = requests.get(
            "http://localhost:8001/api/v1/keys/test-user1-test-user2/dec_keys",
            params={"key_size": 256},
            timeout=2
        )
        assert response.status_code == 200
        data = response.json()
        assert 'keys' in data
        assert len(data['keys']) > 0
        print("✓ Key Manager key generation works")
        
        return True
    except Exception as e:
        print(f"✗ Key Manager test failed: {e}")
        return False


def test_pqcrypto_module():
    """Test PQCrypto module."""
    print_header("Testing PQCrypto Module")
    
    try:
        crypto = PQCrypto(512)
        print("✓ PQCrypto initialized")
        
        # Generate keys
        keys = crypto.generate_full_keypair()
        assert 'encryption_public' in keys
        assert 'encryption_private' in keys
        assert 'signing_public' in keys
        assert 'signing_private' in keys
        print("✓ Keypair generation works")
        
        # Test encryption/decryption
        message = "Test message for PQC"
        encrypted = crypto.encrypt(message, keys['encryption_public'])
        decrypted = crypto.decrypt(
            encrypted['kem_ciphertext'],
            encrypted['encrypted_message'],
            keys['encryption_private']
        )
        assert decrypted == message
        print("✓ Encryption/decryption works")
        
        # Test signing/verification
        signature = crypto.sign_message(message, keys['signing_private'])
        is_valid = crypto.verify_signature(message, signature, keys['signing_public'])
        assert is_valid
        print("✓ Signing/verification works")
        
        return True
    except Exception as e:
        print(f"✗ PQCrypto test failed: {e}")
        return False


def test_encryption_manager():
    """Test EncryptionManager with all security levels."""
    print_header("Testing EncryptionManager")
    
    try:
        em = EncryptionManager("http://localhost:8001")
        print("✓ EncryptionManager initialized")
        
        # Test Level 4 (No Security)
        print("\nTesting Level 4 (No Security)...")
        msg = "Level 4 test message"
        encrypted = em.encrypt(msg, 4)
        decrypted = em.decrypt(encrypted, 4)
        assert decrypted == msg
        print("✓ Level 4 encryption/decryption works")
        
        # Test Level 1 (OTP)
        print("\nTesting Level 1 (OTP)...")
        msg = "Level 1 quantum secure message"
        encrypted = em.encrypt(
            msg, 1,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        decrypted = em.decrypt(
            encrypted, 1,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert decrypted == msg
        print("✓ Level 1 encryption/decryption works")
        
        # Test Level 2 (AES)
        print("\nTesting Level 2 (AES-256)...")
        msg = "Level 2 AES encrypted message"
        encrypted = em.encrypt(
            msg, 2,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        decrypted = em.decrypt(
            encrypted, 2,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert decrypted == msg
        print("✓ Level 2 encryption/decryption works")
        
        # Test Level 3 (PQC)
        print("\nTesting Level 3 (PQC)...")
        crypto = PQCrypto(512)
        alice_keys = crypto.generate_full_keypair()
        bob_keys = crypto.generate_full_keypair()
        
        msg = "Level 3 post-quantum message"
        encrypted = em.encrypt(
            msg, 3,
            recipient_public_key=bob_keys['encryption_public'],
            recipient_signing_key=bob_keys['signing_public'],
            sender_signing_private_key=alice_keys['signing_private']
        )
        decrypted = em.decrypt(
            encrypted, 3,
            recipient_private_key=bob_keys['encryption_private'],
            sender_verification_key=alice_keys['signing_public']
        )
        assert decrypted == msg
        print("✓ Level 3 encryption/decryption works")
        
        return True
    except Exception as e:
        print(f"✗ EncryptionManager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("  QuMail MVP Integration Test Suite")
    print("=" * 60)
    
    # Check if Key Manager is running
    print("\nChecking Key Manager availability...")
    try:
        response = requests.get("http://localhost:8001/", timeout=2)
        print("✓ Key Manager is running")
    except:
        print("✗ Key Manager is not running!")
        print("\nPlease start the Key Manager first:")
        print("  python key_manager/key_manager.py")
        return 1
    
    # Run tests
    results = []
    results.append(("Key Manager", test_key_manager()))
    results.append(("PQCrypto Module", test_pqcrypto_module()))
    results.append(("EncryptionManager", test_encryption_manager()))
    
    # Print summary
    print_header("Test Summary")
    all_passed = True
    for name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{name:30} {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("  ALL TESTS PASSED! ✓")
        print("=" * 60)
        print("\nQuMail MVP is ready to use!")
        print("Run: python qumail/qumail_app.py")
        return 0
    else:
        print("  SOME TESTS FAILED! ✗")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
