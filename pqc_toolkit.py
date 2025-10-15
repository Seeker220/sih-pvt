#!/usr/bin/env python3
"""
PQC Toolkit for QuMail Level 3 Encryption
==========================================

This toolkit provides utilities for Post-Quantum Cryptography operations:
1. Generate your own PQC keypairs
2. Export/import keys as JSON files
3. Decrypt Level 3 encrypted messages
4. Manage recipient public keys

Usage:
    python pqc_toolkit.py generate <username>
    python pqc_toolkit.py decrypt <encrypted_file> <your_private_keys> <sender_public_keys>
    python pqc_toolkit.py extract-public <private_keys_file>

Author: QuMail MVP Team
Date: 2025-10-15
Version: 1.0.0
"""

import sys
import os
import json
import base64
import argparse

# Add pqcrypt_module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pqcrypt_module'))
from pqcrypto import PQCrypto


def generate_keypair(username, security_level=512, output_dir="."):
    """
    Generate a new PQC keypair for a user.
    
    Args:
        username: Username for the keypair
        security_level: PQC security level (512, 768, or 1024)
        output_dir: Directory to save key files
    """
    print(f"\n{'=' * 60}")
    print(f"  Generating PQC Keypair for: {username}")
    print(f"  Security Level: {security_level}")
    print(f"{'=' * 60}\n")
    
    # Initialize PQCrypto
    crypto = PQCrypto(security_level)
    
    # Generate keypair
    print("Generating keys... (this may take a moment)")
    keys = crypto.generate_full_keypair()
    
    # Prepare key files (only bytes for crypto.save_keys_to_file)
    public_keys = {
        'encryption_public': keys['encryption_public'],
        'signing_public': keys['signing_public']
    }
    
    private_keys = {
        'encryption_private': keys['encryption_private'],
        'signing_private': keys['signing_private']
    }
    
    # Save keys
    os.makedirs(output_dir, exist_ok=True)
    public_file = os.path.join(output_dir, f"{username}_public_keys.json")
    private_file = os.path.join(output_dir, f"{username}_private_keys.json")
    
    crypto.save_keys_to_file(public_keys, public_file)
    crypto.save_keys_to_file(private_keys, private_file)
    
    # Add metadata to the saved files
    for filepath, keytype in [(public_file, 'public'), (private_file, 'private')]:
        with open(filepath, 'r') as f:
            data = json.load(f)
        data['username'] = username
        data['key_type'] = keytype
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    print(f"✓ Keys generated successfully!")
    print(f"\n  Public Keys:  {public_file}")
    print(f"  Private Keys: {private_file}")
    print(f"\n{'=' * 60}")
    print("  IMPORTANT: Keep your private keys safe!")
    print("  Share ONLY your public keys file with others.")
    print(f"{'=' * 60}\n")
    
    return public_file, private_file


def extract_public_keys(private_keys_file, output_dir="."):
    """
    Extract public keys from a private keys file.
    
    Note: This is only useful if the public keys file was lost.
    Normally, you should just use the public keys file that was
    generated along with the private keys.
    
    Args:
        private_keys_file: Path to private keys JSON file
        output_dir: Directory to save public keys file
    """
    print(f"\n{'=' * 60}")
    print(f"  Extracting Public Keys")
    print(f"{'=' * 60}\n")
    print("Note: This function cannot extract public keys from a")
    print("private keys file. If you lost your public keys file,")
    print("you need to regenerate a new keypair.")
    print()
    print("The public keys file was created alongside the private")
    print(f"keys file with '_public_keys.json' suffix.")
    print(f"\n{'=' * 60}\n")
    
    return None


def decrypt_message(encrypted_file, recipient_private_keys_file, sender_public_keys_file):
    """
    Decrypt a Level 3 encrypted message.
    
    Args:
        encrypted_file: Path to file containing encrypted message
        recipient_private_keys_file: Path to recipient's private keys
        sender_public_keys_file: Path to sender's public keys
    """
    print(f"\n{'=' * 60}")
    print(f"  Decrypting Level 3 Message")
    print(f"{'=' * 60}\n")
    
    try:
        # Read encrypted message
        with open(encrypted_file, 'r') as f:
            encrypted_data = f.read().strip()
        
        # Load recipient private keys
        crypto = PQCrypto(512)
        recipient_keys = crypto.load_keys_from_file(recipient_private_keys_file)
        sender_keys = crypto.load_keys_from_file(sender_public_keys_file)
        
        # Unpack encrypted data
        payload = json.loads(base64.b64decode(encrypted_data.encode('ascii')).decode('utf-8'))
        
        if payload.get('level') != 3:
            print(f"Error: This is not a Level 3 encrypted message (found level {payload.get('level')})")
            return None
        
        print(f"  Algorithm: {payload.get('algorithm')}")
        print(f"  Security Level: {payload.get('security_level')}")
        print()
        
        # Extract encryption data
        kem_ciphertext = base64.b64decode(payload['kem_ciphertext'].encode('ascii'))
        encrypted_message = base64.b64decode(payload['encrypted_message'].encode('ascii'))
        signature = base64.b64decode(payload['signature'].encode('ascii'))
        
        # Decrypt message
        print("Decrypting message...")
        plaintext = crypto.decrypt(
            kem_ciphertext,
            encrypted_message,
            recipient_keys['encryption_private']
        )
        
        # Verify signature
        print("Verifying signature...")
        is_valid = crypto.verify_signature(
            plaintext,
            signature,
            sender_keys['signing_public']
        )
        
        if not is_valid:
            print("\n⚠️  WARNING: Signature verification failed!")
            print("    The message may have been tampered with.")
            return None
        
        print("✓ Signature verified successfully!")
        print(f"\n{'=' * 60}")
        print("  DECRYPTED MESSAGE:")
        print(f"{'=' * 60}")
        print(plaintext)
        print(f"{'=' * 60}\n")
        
        return plaintext
        
    except Exception as e:
        print(f"\n✗ Decryption failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def main():
    parser = argparse.ArgumentParser(
        description='PQC Toolkit for QuMail Level 3 Encryption',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate new keypair
  python pqc_toolkit.py generate alice
  
  # Generate keypair with custom security level
  python pqc_toolkit.py generate bob --security-level 768
  
  # Extract public keys from private keys file
  python pqc_toolkit.py extract-public alice_private_keys.json
  
  # Decrypt a received message
  python pqc_toolkit.py decrypt encrypted_msg.txt bob_private_keys.json alice_public_keys.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate new PQC keypair')
    gen_parser.add_argument('username', help='Username for the keypair')
    gen_parser.add_argument('--security-level', type=int, choices=[512, 768, 1024],
                           default=512, help='Security level (default: 512)')
    gen_parser.add_argument('--output-dir', default='.',
                           help='Output directory for key files (default: current directory)')
    
    # Extract public keys command
    extract_parser = subparsers.add_parser('extract-public',
                                          help='Extract public keys from private keys file')
    extract_parser.add_argument('private_keys_file', help='Path to private keys JSON file')
    extract_parser.add_argument('--output-dir', default='.',
                               help='Output directory for public keys file (default: current directory)')
    
    # Decrypt command
    decrypt_parser = subparsers.add_parser('decrypt', help='Decrypt a Level 3 encrypted message')
    decrypt_parser.add_argument('encrypted_file', help='Path to file with encrypted message')
    decrypt_parser.add_argument('recipient_private_keys', help='Path to recipient private keys JSON')
    decrypt_parser.add_argument('sender_public_keys', help='Path to sender public keys JSON')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'generate':
        generate_keypair(args.username, args.security_level, args.output_dir)
    elif args.command == 'extract-public':
        extract_public_keys(args.private_keys_file, args.output_dir)
    elif args.command == 'decrypt':
        decrypt_message(args.encrypted_file, args.recipient_private_keys,
                       args.sender_public_keys)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
