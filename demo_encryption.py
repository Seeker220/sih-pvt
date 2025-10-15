#!/usr/bin/env python3
"""
QuMail Demo - Programmatic Usage Example
Shows how to use the EncryptionManager without the GUI
"""

import sys
import os

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'qumail'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pqcrypt_module'))

from encryption_manager import EncryptionManager
from pqcrypto import PQCrypto


def demo_level_1_and_2():
    """Demonstrate Level 1 (OTP) and Level 2 (AES) encryption."""
    print("\n" + "=" * 60)
    print("Demo: Level 1 (OTP) and Level 2 (AES)")
    print("=" * 60)
    
    em = EncryptionManager("http://localhost:8001")
    
    alice_email = "alice@company.com"
    bob_email = "bob@company.com"
    
    # Level 1: One-Time Pad
    print("\n--- Level 1: Quantum Secure (OTP) ---")
    message = "This is a quantum-secure message using OTP!"
    
    print(f"Original: {message}")
    encrypted = em.encrypt(
        message, 1,
        sender_email=alice_email,
        recipient_email=bob_email
    )
    print(f"Encrypted (first 80 chars): {encrypted[:80]}...")
    
    decrypted = em.decrypt(
        encrypted, 1,
        sender_email=alice_email,
        recipient_email=bob_email
    )
    print(f"Decrypted: {decrypted}")
    
    # Level 2: AES-256
    print("\n--- Level 2: Quantum-aided AES ---")
    message = "This message is encrypted with AES-256!"
    
    print(f"Original: {message}")
    encrypted = em.encrypt(
        message, 2,
        sender_email=alice_email,
        recipient_email=bob_email
    )
    print(f"Encrypted (first 80 chars): {encrypted[:80]}...")
    
    decrypted = em.decrypt(
        encrypted, 2,
        sender_email=alice_email,
        recipient_email=bob_email
    )
    print(f"Decrypted: {decrypted}")


def demo_level_3():
    """Demonstrate Level 3 (PQC) encryption."""
    print("\n" + "=" * 60)
    print("Demo: Level 3 (Post-Quantum Cryptography)")
    print("=" * 60)
    
    em = EncryptionManager("http://localhost:8001")
    crypto = PQCrypto(512)
    
    # Generate keys for Alice and Bob
    print("\nGenerating PQC keys for Alice and Bob...")
    alice_keys = crypto.generate_full_keypair()
    bob_keys = crypto.generate_full_keypair()
    print("✓ Keys generated")
    
    # Alice sends to Bob
    print("\n--- Alice sending to Bob ---")
    message = "This is a post-quantum secure message with digital signatures!"
    
    print(f"Original: {message}")
    encrypted = em.encrypt(
        message, 3,
        recipient_public_key=bob_keys['encryption_public'],
        recipient_signing_key=bob_keys['signing_public'],
        sender_signing_private_key=alice_keys['signing_private']
    )
    print(f"Encrypted (first 80 chars): {encrypted[:80]}...")
    print(f"Total encrypted size: {len(encrypted)} characters")
    
    # Bob decrypts
    decrypted = em.decrypt(
        encrypted, 3,
        recipient_private_key=bob_keys['encryption_private'],
        sender_verification_key=alice_keys['signing_public']
    )
    print(f"Decrypted: {decrypted}")
    print("✓ Signature verified!")


def demo_level_4():
    """Demonstrate Level 4 (No Security) encryption."""
    print("\n" + "=" * 60)
    print("Demo: Level 4 (No Security)")
    print("=" * 60)
    
    em = EncryptionManager("http://localhost:8001")
    
    message = "This is a plaintext message (no encryption)."
    
    print(f"\nOriginal: {message}")
    encrypted = em.encrypt(message, 4)
    print(f"Encrypted (first 80 chars): {encrypted[:80]}...")
    
    decrypted = em.decrypt(encrypted, 4)
    print(f"Decrypted: {decrypted}")


def main():
    """Run all demos."""
    print("\n" + "=" * 60)
    print("  QuMail EncryptionManager Demo")
    print("  Programmatic Usage Examples")
    print("=" * 60)
    
    import requests
    try:
        requests.get("http://localhost:8001/", timeout=2)
        print("\n✓ Key Manager is running")
    except:
        print("\n✗ Key Manager is not running!")
        print("\nPlease start the Key Manager first:")
        print("  python key_manager/key_manager.py")
        return 1
    
    # Run demos
    demo_level_4()
    demo_level_1_and_2()
    demo_level_3()
    
    print("\n" + "=" * 60)
    print("  Demo Complete!")
    print("=" * 60)
    print("\nAll four security levels demonstrated successfully!")
    print("\nTo use QuMail GUI:")
    print("  python qumail/qumail_app.py")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    sys.exit(main())
