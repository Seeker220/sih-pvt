"""
PQCrypto Key Generator
Generates ML-KEM + ML-DSA keypairs for secure communication

Author: Seeker220
Date: 2025-10-02 14:56:28
"""

from pqcrypto import PQCrypto
import sys
import os


def generate_keys_for_user(user_name: str):
    """Generate complete keypair for a user."""
    print(f"Generating post-quantum keypair for {user_name}")
    print("=" * 50)

    # Initialize crypto system
    crypto = PQCrypto(512)

    # Generate complete keypair
    keys = crypto.generate_full_keypair()

    # Display key information
    print(f"Generated ML-KEM-512 encryption keypair:")
    print(f"   Public key:  {len(keys['encryption_public'])} bytes")
    print(f"   Private key: {len(keys['encryption_private'])} bytes")

    print(f"Generated ML-DSA-44 signing keypair:")
    print(f"   Public key:  {len(keys['signing_public'])} bytes")
    print(f"   Private key: {len(keys['signing_private'])} bytes")

    # Save private keys (keep secret)
    private_filename = f"{user_name}_private_keys.json"
    crypto.save_keys_to_file(keys, private_filename)
    print(f"Private keys saved to: {private_filename}")

    # Save public keys (share with others)
    public_keys = {
        'encryption_public': keys['encryption_public'],
        'signing_public': keys['signing_public']
    }
    public_filename = f"{user_name}_public_keys.json"
    crypto.save_keys_to_file(public_keys, public_filename)
    print(f"Public keys saved to: {public_filename}")

    print(f"\nFiles created for {user_name}:")
    print(f"   * {private_filename} (KEEP SECRET)")
    print(f"   * {public_filename} (SHARE THIS)")

    return private_filename, public_filename


def main():
    """Main key generation function."""
    print("PQCrypto Key Generator")
    print("=" * 50)
    print("Using ML-KEM-512 + ML-DSA-44")
    print("Post-Quantum Security Standard")
    print("Current User: Seeker220")
    print("Date: 2025-10-02 14:56:28")
    print("=" * 50)

    # Get user name from command line or prompt
    if len(sys.argv) > 1:
        user_name = sys.argv[1]
    else:
        user_name = input("\nEnter user name (e.g., computer1, computer2, alice, bob): ").strip()

        if not user_name:
            print("Error: User name cannot be empty")
            return

    try:
        # Generate keys for the user
        private_file, public_file = generate_keys_for_user(user_name)

        print(f"\nKey generation complete!")
        print(f"\nNext steps:")
        print(f"   1. Keep {private_file} secure on this computer")
        print(f"   2. Share {public_file} with communication partners")
        print(f"   3. Collect public key files from partners")
        print(f"\nExample usage:")
        print(f"   python keygen.py computer1")
        print(f"   python keygen.py computer2")

    except Exception as e:
        print(f"\nError generating keys: {e}")
        print("Check that required packages are installed:")
        print("   pip install kyber-py dilithium-py cryptography")


if __name__ == "__main__":
    main()