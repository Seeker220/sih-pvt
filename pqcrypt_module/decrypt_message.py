"""
PQCrypto Message Decryptor
Verifies signature and decrypts received message

Author: Seeker220
Date: 2025-10-02 14:56:28
"""

from pqcrypto import PQCrypto
import sys
import os
import json


def verify_and_decrypt_message(recipient_name: str, sender_name: str, encrypted_file: str):
    """Verify signature and decrypt received message."""
    print(f"Processing message for {recipient_name} from {sender_name}")
    print("=" * 60)

    # Initialize crypto system
    crypto = PQCrypto(512)

    # Load recipient's private keys
    recipient_private_file = f"{recipient_name}_private_keys.json"
    if not os.path.exists(recipient_private_file):
        raise FileNotFoundError(f"Recipient's private keys not found: {recipient_private_file}")

    recipient_keys = crypto.load_keys_from_file(recipient_private_file)
    print(f"Loaded {recipient_name}'s private keys")

    # Load sender's public keys
    sender_public_file = f"{sender_name}_public_keys.json"
    if not os.path.exists(sender_public_file):
        raise FileNotFoundError(f"Sender's public keys not found: {sender_public_file}")

    sender_public_keys = crypto.load_keys_from_file(sender_public_file)
    print(f"Loaded {sender_name}'s public keys")

    # Load encrypted message
    if not os.path.exists(encrypted_file):
        raise FileNotFoundError(f"Encrypted message file not found: {encrypted_file}")

    message_data = crypto.load_encrypted_message_from_file(encrypted_file)
    print(f"Loaded encrypted message from {encrypted_file}")

    # Display message metadata
    print(f"\nMessage metadata:")
    print(f"   From: {message_data['sender']}")
    print(f"   Timestamp: {message_data['timestamp']}")
    print(f"   Algorithm: {message_data['algorithm']}")
    print(f"   Has signature: {'Yes' if message_data['signature'] else 'No'}")

    # Decrypt the message first
    print(f"\nDecrypting message...")
    try:
        decrypted_message = crypto.decrypt(
            message_data['kem_ciphertext'],
            message_data['encrypted_message'],
            recipient_keys['encryption_private']
        )
        print(f"Message decrypted successfully")
        print(f"   Length: {len(decrypted_message)} characters")
    except Exception as e:
        print(f"Decryption failed: {e}")
        return None, False

    # Verify signature if present
    signature_valid = False
    if message_data['signature']:
        print(f"\nVerifying signature from {sender_name}...")
        try:
            signature_valid = crypto.verify_signature(
                decrypted_message,
                message_data['signature'],
                sender_public_keys['signing_public']
            )

            if signature_valid:
                print(f"Signature verification: VALID")
                print(f"   Algorithm: ML-DSA-44")
                print(f"   Signed by: {sender_name}")
            else:
                print(f"Signature verification: INVALID")
                print(f"   WARNING: Message may have been tampered with!")

        except Exception as e:
            print(f"Signature verification failed: {e}")
            signature_valid = False
    else:
        print(f"\nNo signature found - message authenticity cannot be verified")

    # Display final results
    print(f"\nDECRYPTED MESSAGE:")
    print(f"=" * 40)
    print(f"{decrypted_message}")
    print(f"=" * 40)

    print(f"\nSecurity verification:")
    print(f"   Encryption: Message decrypted successfully")
    print(f"   Signature: {'Valid signature' if signature_valid else 'Invalid/missing signature'}")
    print(f"   Authenticity: {'Confirmed' if signature_valid else 'Cannot verify'}")

    return decrypted_message, signature_valid


def list_encrypted_files():
    """List available encrypted message files."""
    files = [f for f in os.listdir('.') if f.startswith('encrypted_message_') and f.endswith('.json')]
    if files:
        print("\nAvailable encrypted message files:")
        for i, file in enumerate(files, 1):
            print(f"   {i}. {file}")
    return files


def main():
    """Main decryption function."""
    print("PQCrypto Message Decryptor")
    print("=" * 50)
    print("Using ML-KEM-512 + ML-DSA-44")
    print("Signature Verification + Decryption")
    print("Current User: Seeker220")
    print("Date: 2025-10-02 14:56:28")
    print("=" * 50)

    try:
        # Get parameters from command line or prompt
        if len(sys.argv) >= 4:
            recipient_name = sys.argv[1]
            sender_name = sys.argv[2]
            encrypted_file = sys.argv[3]
        else:
            print("\nEnter decryption details:")
            recipient_name = input("Your name (recipient): ").strip()
            sender_name = input("Sender name: ").strip()

            # Show available files
            available_files = list_encrypted_files()
            if available_files:
                try:
                    choice = int(input(f"\nSelect file (1-{len(available_files)}): ")) - 1
                    if 0 <= choice < len(available_files):
                        encrypted_file = available_files[choice]
                    else:
                        encrypted_file = input("Or enter filename manually: ").strip()
                except ValueError:
                    encrypted_file = input("Enter encrypted message filename: ").strip()
            else:
                encrypted_file = input("Enter encrypted message filename: ").strip()

        # Validate inputs
        if not recipient_name or not sender_name or not encrypted_file:
            print("Error: All fields are required")
            return

        # Perform signature verification and decryption
        decrypted_message, signature_valid = verify_and_decrypt_message(
            recipient_name, sender_name, encrypted_file
        )

        if decrypted_message is not None:
            print(f"\nMessage processing complete!")
            print(f"\nSummary:")
            print(f"   Recipient: {recipient_name}")
            print(f"   Sender: {sender_name}")
            print(f"   Message file: {encrypted_file}")
            print(f"   Security status: {'Fully verified' if signature_valid else 'Decrypted but unverified'}")

        print(f"\nExample usage:")
        print(f'   python decrypt_message.py computer2 computer1 encrypted_message_from_computer1_to_computer2.json')

    except FileNotFoundError as e:
        print(f"\nFile not found: {e}")
        print("Make sure you have:")
        print("   1. Generated your private keys using keygen.py")
        print("   2. Obtained sender's public key file")
        print("   3. Received the encrypted message file")

    except Exception as e:
        print(f"\nError during decryption: {e}")
        print("Check that all required files exist and are valid")


if __name__ == "__main__":
    main()