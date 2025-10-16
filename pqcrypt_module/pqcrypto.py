"""
PQCrypto - Post-Quantum Cryptography Library
ML-KEM (FIPS 203) + ML-DSA (FIPS 204) Implementation

Author: Seeker220
Date: 2025-10-02 14:56:28
Version: 1.0.0
"""

from kyber_py.ml_kem import ML_KEM_512, ML_KEM_768, ML_KEM_1024
from dilithium_py.dilithium import Dilithium2, Dilithium3, Dilithium5
from cryptography.fernet import Fernet
import base64
import json
import os
from typing import Tuple, Dict, Union, Optional
from datetime import datetime


class PQCrypto:
    """
    Post-Quantum Cryptography class with ML-KEM encryption and ML-DSA signatures.

    Uses ML-KEM (FIPS 203) for key encapsulation and ML-DSA (FIPS 204) for digital signatures.
    Provides complete post-quantum security for communications.
    """

    def __init__(self, security_level: int = 512):
        """
        Initialize with ML-KEM and ML-DSA security levels.

        Args:
            security_level (int): Security level (512, 768, or 1024)
                - 512: ML-KEM-512 + ML-DSA-44 (Dilithium2)
                - 768: ML-KEM-768 + ML-DSA-65 (Dilithium3)
                - 1024: ML-KEM-1024 + ML-DSA-87 (Dilithium5)
        """
        self.security_level = security_level

        # Select appropriate algorithms based on security level
        if security_level == 512:
            self.ml_kem = ML_KEM_512
            self.ml_dsa = Dilithium2
            self.dsa_name = "ML-DSA-44"
        elif security_level == 768:
            self.ml_kem = ML_KEM_768
            self.ml_dsa = Dilithium3
            self.dsa_name = "ML-DSA-65"
        elif security_level == 1024:
            self.ml_kem = ML_KEM_1024
            self.ml_dsa = Dilithium5
            self.dsa_name = "ML-DSA-87"
        else:
            raise ValueError(f"Unsupported security level: {security_level}. Use 512, 768, or 1024.")

    def generate_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate a new ML-KEM keypair for encryption.

        Returns:
            Tuple[bytes, bytes]: (encapsulation_key, decapsulation_key)
        """
        ek, dk = self.ml_kem.keygen()
        return ek, dk

    def generate_signing_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate a new ML-DSA keypair for digital signatures.

        Returns:
            Tuple[bytes, bytes]: (verification_key, signing_key)
        """
        vk, sk = self.ml_dsa.keygen()
        return vk, sk

    def generate_full_keypair(self) -> Dict[str, bytes]:
        """
        Generate both encryption and signing keypairs.

        Returns:
            Dict containing all four keys:
            - encryption_public: ML-KEM public key
            - encryption_private: ML-KEM private key
            - signing_public: ML-DSA verification key
            - signing_private: ML-DSA signing key
        """
        # Generate encryption keypair
        enc_pub, enc_priv = self.generate_keypair()

        # Generate signing keypair
        sign_pub, sign_priv = self.generate_signing_keypair()

        return {
            'encryption_public': enc_pub,
            'encryption_private': enc_priv,
            'signing_public': sign_pub,
            'signing_private': sign_priv
        }

    def encrypt(self, message: Union[str, bytes], public_key: bytes) -> Dict[str, bytes]:
        """
        Encrypt a message using ML-KEM + AES hybrid encryption.

        Args:
            message: Message to encrypt (string or bytes)
            public_key: Recipient's ML-KEM public key

        Returns:
            Dict containing kem_ciphertext and encrypted_message
        """
        try:
            # Convert string to bytes if needed
            if isinstance(message, str):
                message_bytes = message.encode('utf-8')
            else:
                message_bytes = message

            # Step 1: Use ML-KEM to establish shared secret
            shared_secret, kem_ciphertext = self.ml_kem.encaps(public_key)

            # Step 2: Use shared secret for AES encryption
            symmetric_key = base64.urlsafe_b64encode(shared_secret)
            cipher = Fernet(symmetric_key)
            encrypted_message = cipher.encrypt(message_bytes)

            return {
                'kem_ciphertext': kem_ciphertext,
                'encrypted_message': encrypted_message
            }

        except Exception as e:
            raise ValueError(f"Encryption failed: {str(e)}")

    def decrypt(self, kem_ciphertext: bytes, encrypted_message: bytes, private_key: bytes) -> str:
        """
        Decrypt a message using ML-KEM + AES hybrid decryption.

        Args:
            kem_ciphertext: KEM ciphertext for key recovery
            encrypted_message: AES-encrypted message
            private_key: Your ML-KEM private key

        Returns:
            Decrypted message as string
        """
        try:
            print(f"[DEBUG] PQC decrypt: KEM ciphertext length: {len(kem_ciphertext)}")
            print(f"[DEBUG] PQC decrypt: Encrypted message length: {len(encrypted_message)}")
            print(f"[DEBUG] PQC decrypt: Private key length: {len(private_key)}")
            
            # Step 1: Recover shared secret using ML-KEM
            print(f"[DEBUG] PQC decrypt: Calling ML-KEM decaps...")
            recovered_secret = self.ml_kem.decaps(private_key, kem_ciphertext)
            print(f"[DEBUG] PQC decrypt: ML-KEM decaps successful, secret length: {len(recovered_secret)}")

            # Step 2: Use recovered secret for AES decryption
            print(f"[DEBUG] PQC decrypt: Creating Fernet cipher...")
            symmetric_key = base64.urlsafe_b64encode(recovered_secret)
            print(f"[DEBUG] PQC decrypt: Symmetric key (first 16 bytes): {symmetric_key[:16]}")
            cipher = Fernet(symmetric_key)
            
            print(f"[DEBUG] PQC decrypt: Decrypting with Fernet...")
            print(f"[DEBUG] PQC decrypt: Encrypted message preview: {encrypted_message[:50]}...")
            decrypted_bytes = cipher.decrypt(encrypted_message)
            print(f"[DEBUG] PQC decrypt: Fernet decrypt successful")
            
            decrypted_message = decrypted_bytes.decode('utf-8')
            print(f"[DEBUG] PQC decrypt: UTF-8 decode successful")

            return decrypted_message

        except Exception as e:
            error_str = str(e)
            print(f"[DEBUG] PQC decrypt exception: {error_str}")
            import traceback
            traceback.print_exc()
            
            if "InvalidToken" in error_str or "Signature did not match digest" in error_str:
                raise ValueError(f"PQC decryption failed: Invalid token or signature mismatch. This usually means wrong private key, corrupted ciphertext, or encrypted with different key. Original error: {error_str}")
            elif "DecryptionFailedException" in error_str:
                raise ValueError(f"PQC decryption failed: ML-KEM decapsulation failed. Check private key and KEM ciphertext. Original error: {error_str}")
            else:
                raise ValueError(f"PQC decryption failed: {error_str}")

    def decrypt_from_dict(self, encrypted_data: Dict[str, bytes], private_key: bytes) -> str:
        """
        Convenience method to decrypt from the dictionary returned by encrypt().

        Args:
            encrypted_data: Output from encrypt() method
            private_key: Your ML-KEM private key

        Returns:
            Decrypted message
        """
        return self.decrypt(
            encrypted_data['kem_ciphertext'],
            encrypted_data['encrypted_message'],
            private_key
        )

    def sign_message(self, message: Union[str, bytes], signing_private_key: bytes) -> bytes:
        """
        Sign a message using ML-DSA (FIPS 204).

        Args:
            message: Message to sign
            signing_private_key: Your ML-DSA private signing key

        Returns:
            Digital signature bytes
        """
        if isinstance(message, str):
            message_bytes = message.encode('utf-8')
        else:
            message_bytes = message

        signature = self.ml_dsa.sign(signing_private_key, message_bytes)
        return signature

    def verify_signature(self, message: Union[str, bytes], signature: bytes,
                        signing_public_key: bytes) -> bool:
        """
        Verify an ML-DSA signature.

        Args:
            message: Original message
            signature: Signature to verify
            signing_public_key: Signer's ML-DSA public key

        Returns:
            True if signature is valid, False otherwise
        """
        if isinstance(message, str):
            message_bytes = message.encode('utf-8')
        else:
            message_bytes = message

        try:
            is_valid = self.ml_dsa.verify(signing_public_key, message_bytes, signature)
            return is_valid
        except Exception:
            return False

    # === FILE I/O METHODS ===

    def save_keys_to_file(self, keypairs: Dict[str, bytes], filename: str):
        """
        Save keypairs to JSON file with base64 encoding.

        Args:
            keypairs: Dictionary of key names to key bytes
            filename: Output filename
        """
        # Convert bytes to base64 strings for JSON serialization
        encoded_keys = {}
        for key_name, key_bytes in keypairs.items():
            encoded_keys[key_name] = base64.b64encode(key_bytes).decode('ascii')

        key_data = {
            'version': '1.0.0',
            'algorithm': f'ML-KEM-{self.security_level} + {self.dsa_name}',
            'security_level': self.security_level,
            'timestamp': datetime.now().isoformat(),
            'created_by': 'PQCrypto Library v1.0.0',
            'keys': encoded_keys
        }

        with open(filename, 'w') as f:
            json.dump(key_data, f, indent=2)

    def load_keys_from_file(self, filename: str) -> Dict[str, bytes]:
        """
        Load keypairs from JSON file.

        Args:
            filename: Input filename

        Returns:
            Dictionary of key names to key bytes
        """
        if not os.path.exists(filename):
            raise FileNotFoundError(f"Key file {filename} not found")

        with open(filename, 'r') as f:
            key_data = json.load(f)

        # Convert base64 strings back to bytes
        decoded_keys = {}
        for key_name, key_string in key_data['keys'].items():
            decoded_keys[key_name] = base64.b64decode(key_string.encode('ascii'))

        return decoded_keys

    def save_encrypted_message_to_file(self, encrypted_data: Dict[str, bytes], filename: str,
                                     sender_info: str = "Unknown", signature: bytes = None):
        """
        Save encrypted message and metadata to JSON file.

        Args:
            encrypted_data: Output from encrypt() method
            filename: Output filename
            sender_info: Information about the sender
            signature: Optional ML-DSA signature
        """
        message_data = {
            'version': '1.0.0',
            'timestamp': datetime.now().isoformat(),
            'sender': sender_info,
            'algorithm': f'ML-KEM-{self.security_level} + {self.dsa_name}',
            'security_level': self.security_level,
            'kem_ciphertext': base64.b64encode(encrypted_data['kem_ciphertext']).decode('ascii'),
            'encrypted_message': base64.b64encode(encrypted_data['encrypted_message']).decode('ascii'),
            'signature': base64.b64encode(signature).decode('ascii') if signature else None
        }

        with open(filename, 'w') as f:
            json.dump(message_data, f, indent=2)

    def load_encrypted_message_from_file(self, filename: str) -> Dict:
        """
        Load encrypted message from JSON file.

        Args:
            filename: Input filename

        Returns:
            Dictionary with decrypted message components and metadata
        """
        if not os.path.exists(filename):
            raise FileNotFoundError(f"Message file {filename} not found")

        with open(filename, 'r') as f:
            message_data = json.load(f)

        # Convert base64 strings back to bytes
        result = {
            'kem_ciphertext': base64.b64decode(message_data['kem_ciphertext'].encode('ascii')),
            'encrypted_message': base64.b64decode(message_data['encrypted_message'].encode('ascii')),
            'sender': message_data['sender'],
            'timestamp': message_data['timestamp'],
            'algorithm': message_data.get('algorithm', 'Unknown'),
            'security_level': message_data['security_level'],
            'signature': base64.b64decode(message_data['signature'].encode('ascii')) if message_data.get('signature') else None
        }

        return result

    def get_info(self) -> Dict[str, Union[str, int]]:
        """Get information about this PQCrypto instance."""
        return {
            'version': '1.0.0',
            'encryption_algorithm': f'ML-KEM-{self.security_level}',
            'signature_algorithm': self.dsa_name,
            'security_level': self.security_level,
            'symmetric_cipher': 'AES-128 (via Fernet)',
            'quantum_resistant': True,
            'standards': ['FIPS 203', 'FIPS 204'],
            'author': 'Seeker220',
            'created': '2025-10-02 14:56:28'
        }


# === CONVENIENCE FUNCTIONS ===

def quick_encrypt(message: str, public_key: bytes, security_level: int = 512) -> Dict[str, bytes]:
    """Quick encryption without creating a class instance."""
    crypto = PQCrypto(security_level)
    return crypto.encrypt(message, public_key)


def quick_decrypt(kem_ciphertext: bytes, encrypted_message: bytes, private_key: bytes,
                 security_level: int = 512) -> str:
    """Quick decryption without creating a class instance."""
    crypto = PQCrypto(security_level)
    return crypto.decrypt(kem_ciphertext, encrypted_message, private_key)


def quick_keypair(security_level: int = 512) -> Tuple[bytes, bytes]:
    """Quick keypair generation without creating a class instance."""
    crypto = PQCrypto(security_level)
    return crypto.generate_keypair()


def quick_sign(message: str, signing_key: bytes, security_level: int = 512) -> bytes:
    """Quick message signing without creating a class instance."""
    crypto = PQCrypto(security_level)
    return crypto.sign_message(message, signing_key)


def quick_verify(message: str, signature: bytes, public_key: bytes, security_level: int = 512) -> bool:
    """Quick signature verification without creating a class instance."""
    crypto = PQCrypto(security_level)
    return crypto.verify_signature(message, signature, public_key)


if __name__ == "__main__":
    # Basic module test
    print("PQCrypto Library v1.0.0")
    print("=" * 40)

    crypto = PQCrypto(512)
    info = crypto.get_info()

    print("Library Information:")
    for key, value in info.items():
        print(f"   {key}: {value}")

    print("\nModule loaded successfully!")
    print("Import this module in your applications")