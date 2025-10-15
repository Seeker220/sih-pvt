"""
PQCrypto Message Encryptor
Encrypts message for recipient and signs with sender's private key

Author: Seeker220
Date: 2025-10-02 14:56:28
"""

from pqcrypto import PQCrypto
import sys
import os


def encrypt_and_sign_message(sender_name: str, recipient_name: str, message: str):
    """Encrypt message for recipient and sign with sender's private key."""
    print(f"Encrypting message from {sender_name} to {recipient_name}")
    print("=" * 60)

    # Initialize crypto system
    crypto = PQCrypto(512)

    # Load sender's private keys
    sender_private_file = f"{sender_name}_private_keys.json"
    if not os.path.exists(sender_private_file):
        raise FileNotFoundError(f"Sender's private keys not found: {sender_private_file}")

    sender_keys = crypto.load_keys_from_file(sender_private_file)
    print(f"Loaded {sender_name}'s private keys")

    # Load recipient's public keys
    recipient_public_file = f"{recipient_name}_public_keys.json"
    if not os.path.exists(recipient_public_file):
        raise FileNotFoundError(f"Recipient's public keys not found: {recipient_public_file}")

    recipient_public_keys = crypto.load_keys_from_file(recipient_public_file)
    print(f"Loaded {recipient_name}'s public keys")

    # Display message
    print(f"\nMessage to encrypt:")
    print(f"   Length: {len(message)} characters")

    # Encrypt message using recipient's public key
    print(f"\nEncrypting message for {recipient_name}...")
    encrypted_data = crypto.encrypt(message, recipient_public_keys['encryption_public'])
    print(f"Message encrypted:")
    print(f"   KEM ciphertext: {len(encrypted_data['kem_ciphertext'])} bytes")
    print(f"   Encrypted message: {len(encrypted_data['encrypted_message'])} bytes")

    # Sign message using sender's private key
    print(f"\nSigning message with {sender_name}'s private key...")
    signature = crypto.sign_message(message, sender_keys['signing_private'])
    print(f"Message signed:")
    print(f"   Signature: {len(signature)} bytes (ML-DSA-44)")

    # Save encrypted message with signature and metadata
    output_filename = f"encrypted_message_from_{sender_name}_to_{recipient_name}.json"
    crypto.save_encrypted_message_to_file(
        encrypted_data,
        output_filename,
        sender_info=f"{sender_name}@PQC-Demo",
        signature=signature
    )
    print(f"\nEncrypted message saved to: {output_filename}")

    print(f"\nSend this file to {recipient_name}:")
    print(f"   * {output_filename}")

    return output_filename


def main():
    """Main encryption function."""
    print("PQCrypto Message Encryptor")
    print("=" * 50)
    print("Using ML-KEM-512 + ML-DSA-44")
    print("Hybrid Encryption + Digital Signatures")
    print("Current User: Seeker220")
    print("Date: 2025-10-02 14:56:28")
    print("=" * 50)

    try:
        # Get parameters from command line or prompt
        if len(sys.argv) >= 4:
            sender_name = sys.argv[1]
            recipient_name = sys.argv[2]
            message = " ".join(sys.argv[3:])
        else:
            print("\nEnter encryption details:")
            sender_name = input("Your name (sender): ").strip()
            recipient_name = input("Recipient name: ").strip()
            message = input("Message to encrypt: ").strip()

        # Validate inputs
        if not sender_name or not recipient_name or not message:
            print("Error: All fields are required")
            return

        # Perform encryption and signing
        output_file = encrypt_and_sign_message(sender_name, recipient_name, message)

        print(f"\nEncryption and signing complete!")
        print(f"\nSummary:")
        print(f"   From: {sender_name}")
        print(f"   To: {recipient_name}")
        print(f"   Output: {output_file}")

        print(f"\nExample usage:")
        print(f'   python encrypt_message.py computer1 computer2 "Hello World!"')

    except FileNotFoundError as e:
        print(f"\nFile not found: {e}")
        print("Make sure you have:")
        print("   1. Generated keys using keygen.py")
        print("   2. Obtained recipient's public key file")

    except Exception as e:
        print(f"\nError during encryption: {e}")
        print("Check that all required files exist and are valid")


if __name__ == "__main__":
    main()