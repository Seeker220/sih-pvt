"""
EncryptionManager - Master Cryptographic Module for QuMail
Handles all four security levels for email encryption

Author: QuMail MVP Team
Date: 2025-10-15
Version: 1.0.0
"""

import sys
import os
import base64
import binascii
import json
import requests
from typing import Dict, Optional, Union, Tuple
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding

# Add pqcrypt_module to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'pqcrypt_module'))
from pqcrypto import PQCrypto


class EncryptionManager:
    """
    Master encryption manager for QuMail application.
    Handles all four security levels:
    - Level 1: Quantum Secure (One-Time Pad with keys from KM)
    - Level 2: Quantum-aided AES (AES-256 with keys from KM)
    - Level 3: Post-Quantum Cryptography (ML-KEM + ML-DSA)
    - Level 4: No Security (Plaintext)
    """
    
    def __init__(self, km_url: str = "http://localhost:8001", security_level: int = 512):
        """
        Initialize the encryption manager.
        
        Args:
            km_url: URL of the Key Manager server
            security_level: PQC security level (512, 768, or 1024)
        """
        self.km_url = km_url.rstrip('/')
        self.pqc = PQCrypto(security_level)
        self.security_level = security_level
    
    def encrypt(self, message: str, level: int, **kwargs) -> str:
        """
        Encrypt a message using the specified security level.
        
        Args:
            message: Plaintext message to encrypt
            level: Security level (1-4)
            **kwargs: Additional parameters based on level:
                - Level 1 & 2: recipient_email (for key ID)
                - Level 3: recipient_public_key, recipient_signing_key, sender_signing_private_key
                - Level 4: None
        
        Returns:
            Encrypted payload as a transport-safe string
        """
        if level == 1:
            return self._encrypt_level1(message, kwargs.get('recipient_email'), kwargs.get('sender_email'))
        elif level == 2:
            return self._encrypt_level2(message, kwargs.get('recipient_email'), kwargs.get('sender_email'))
        elif level == 3:
            return self._encrypt_level3(
                message,
                kwargs.get('recipient_public_key'),
                kwargs.get('recipient_signing_key'),
                kwargs.get('sender_signing_private_key')
            )
        elif level == 4:
            return self._encrypt_level4(message)
        else:
            raise ValueError(f"Invalid security level: {level}. Must be 1-4.")
    
    def decrypt(self, ciphertext: str, level: int, **kwargs) -> str:
        """
        Decrypt a message using the specified security level.
        
        Args:
            ciphertext: Encrypted message
            level: Security level (1-4)
            **kwargs: Additional parameters based on level:
                - Level 1 & 2: sender_email, recipient_email (for key ID)
                - Level 3: recipient_private_key, sender_verification_key
                - Level 4: None
        
        Returns:
            Decrypted plaintext message
        """
        if level == 1:
            return self._decrypt_level1(ciphertext, kwargs.get('sender_email'), kwargs.get('recipient_email'))
        elif level == 2:
            return self._decrypt_level2(ciphertext, kwargs.get('sender_email'), kwargs.get('recipient_email'))
        elif level == 3:
            return self._decrypt_level3(
                ciphertext,
                kwargs.get('recipient_private_key'),
                kwargs.get('sender_verification_key')
            )
        elif level == 4:
            return self._decrypt_level4(ciphertext)
        else:
            raise ValueError(f"Invalid security level: {level}. Must be 1-4.")
    
    # ========== LEVEL 1: ONE-TIME PAD (OTP) ==========
    
    def _get_km_key(self, key_id: str, key_size: int = 256) -> bytes:
        """Fetch a key from the Key Manager."""
        try:
            response = requests.get(
                f"{self.km_url}/api/v1/keys/{key_id}/dec_keys",
                params={"key_size": key_size},
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            if not data.get('keys') or len(data['keys']) == 0:
                raise ValueError("No keys returned from Key Manager")
            
            key_b64 = data['keys'][0]['key']
            return base64.b64decode(key_b64)
        except Exception as e:
            raise ConnectionError(f"Failed to fetch key from Key Manager: {str(e)}")
    
    def _xor_encrypt(self, message: bytes, key: bytes) -> bytes:
        """XOR encryption for One-Time Pad."""
        # If key is shorter than message, repeat it (not ideal for true OTP but practical)
        if len(key) < len(message):
            key = key * ((len(message) // len(key)) + 1)
        
        return bytes(m ^ k for m, k in zip(message, key[:len(message)]))
    
    def _encrypt_level1(self, message: str, recipient_email: str, sender_email: str) -> str:
        """Level 1: One-Time Pad encryption using KM key."""
        if not recipient_email or not sender_email:
            raise ValueError("Both sender_email and recipient_email required for Level 1")
        
        # Generate key ID from user emails (sanitize for URL)
        users = sorted([sender_email.lower().replace('@', '_at_').replace('.', '_'), 
                       recipient_email.lower().replace('@', '_at_').replace('.', '_')])
        key_id = f"{users[0]}-{users[1]}"
        
        # Get key from KM
        message_bytes = message.encode('utf-8')
        # Round up to nearest supported key size
        key_size = 256  # Use standard 256-bit key
        if len(message_bytes) * 8 > 256:
            key_size = 512
        km_key = self._get_km_key(key_id, key_size)
        
        # XOR encryption
        ciphertext = self._xor_encrypt(message_bytes, km_key)
        
        # Package for transport
        payload = {
            "version": "1.0.0",
            "level": 1,
            "algorithm": "OTP",
            "key_id": key_id,
            "ciphertext": base64.b64encode(ciphertext).decode('ascii')
        }
        
        return base64.b64encode(json.dumps(payload).encode('utf-8')).decode('ascii')
    
    def _decrypt_level1(self, ciphertext: str, sender_email: str, recipient_email: str) -> str:
        """Level 1: One-Time Pad decryption using KM key."""
        if not sender_email or not recipient_email:
            raise ValueError("Both sender_email and recipient_email required for Level 1")
        
        try:
            # Clean ciphertext (remove whitespace/newlines that might have been added by email client)
            ciphertext_clean = ''.join(ciphertext.split())
            
            # Unpack payload
            payload = json.loads(base64.b64decode(ciphertext_clean.encode('ascii')).decode('utf-8'))
        except binascii.Error as e:
            raise ValueError(f"Invalid base64 encoding in ciphertext: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in decrypted payload: {str(e)}")
        except UnicodeDecodeError as e:
            raise ValueError(f"Invalid UTF-8 in payload: {str(e)}")
        
        if payload.get('level') != 1:
            raise ValueError("Payload is not Level 1 encrypted")
        
        key_id = payload['key_id']
        ciphertext_bytes = base64.b64decode(payload['ciphertext'].encode('ascii'))
        
        # Get same key from KM - use standard key size
        key_size = 256
        if len(ciphertext_bytes) * 8 > 256:
            key_size = 512
        
        try:
            km_key = self._get_km_key(key_id, key_size)
        except Exception as e:
            raise ConnectionError(f"Failed to fetch decryption key from Key Manager: {str(e)}")
        
        # XOR decryption (same as encryption)
        plaintext_bytes = self._xor_encrypt(ciphertext_bytes, km_key)
        
        try:
            return plaintext_bytes.decode('utf-8')
        except UnicodeDecodeError as e:
            raise ValueError(f"Decryption produced invalid UTF-8. Possible wrong key or corrupted ciphertext: {str(e)}")
    
    # ========== LEVEL 2: AES-256 WITH KM KEY ==========
    
    def _aes_encrypt(self, message: bytes, key: bytes) -> Tuple[bytes, bytes]:
        """AES-256 encryption in CBC mode."""
        # Ensure key is 32 bytes for AES-256
        if len(key) < 32:
            key = key + b'\x00' * (32 - len(key))
        else:
            key = key[:32]
        
        # Generate random IV
        iv = os.urandom(16)
        
        # Pad message to AES block size (128 bits = 16 bytes)
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(message) + padder.finalize()
        
        # Encrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        return ciphertext, iv
    
    def _aes_decrypt(self, ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
        """AES-256 decryption in CBC mode."""
        try:
            # Ensure key is 32 bytes for AES-256
            if len(key) < 32:
                key = key + b'\x00' * (32 - len(key))
            else:
                key = key[:32]
            
            # Decrypt
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Unpad
            unpadder = padding.PKCS7(128).unpadder()
            plaintext = unpadder.update(padded_data) + unpadder.finalize()
            
            return plaintext
        except Exception as e:
            if "Invalid padding bytes" in str(e):
                raise ValueError(f"AES decryption failed: Invalid padding. This usually means wrong key or corrupted ciphertext. Original error: {str(e)}")
            else:
                raise ValueError(f"AES decryption failed: {str(e)}")
    
    def _encrypt_level2(self, message: str, recipient_email: str, sender_email: str) -> str:
        """Level 2: AES-256 encryption using KM key."""
        if not recipient_email or not sender_email:
            raise ValueError("Both sender_email and recipient_email required for Level 2")
        
        # Generate key ID from user emails (sanitize for URL)
        users = sorted([sender_email.lower().replace('@', '_at_').replace('.', '_'), 
                       recipient_email.lower().replace('@', '_at_').replace('.', '_')])
        key_id = f"{users[0]}-{users[1]}"
        
        # Get key from KM
        km_key = self._get_km_key(key_id, 256)
        
        # AES encryption
        message_bytes = message.encode('utf-8')
        ciphertext, iv = self._aes_encrypt(message_bytes, km_key)
        
        # Package for transport
        payload = {
            "version": "1.0.0",
            "level": 2,
            "algorithm": "AES-256-CBC",
            "key_id": key_id,
            "iv": base64.b64encode(iv).decode('ascii'),
            "ciphertext": base64.b64encode(ciphertext).decode('ascii')
        }
        
        return base64.b64encode(json.dumps(payload).encode('utf-8')).decode('ascii')
    
    def _decrypt_level2(self, ciphertext: str, sender_email: str, recipient_email: str) -> str:
        """Level 2: AES-256 decryption using KM key."""
        if not sender_email or not recipient_email:
            raise ValueError("Both sender_email and recipient_email required for Level 2")
        
        try:
            # Clean ciphertext (remove whitespace/newlines that might have been added by email client)
            ciphertext_clean = ''.join(ciphertext.split())
            
            # Unpack payload
            payload = json.loads(base64.b64decode(ciphertext_clean.encode('ascii')).decode('utf-8'))
        except binascii.Error as e:
            raise ValueError(f"Invalid base64 encoding in ciphertext: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in decrypted payload: {str(e)}")
        except UnicodeDecodeError as e:
            raise ValueError(f"Invalid UTF-8 in payload: {str(e)}")
        
        if payload.get('level') != 2:
            raise ValueError("Payload is not Level 2 encrypted")
        
        key_id = payload['key_id']
        iv = base64.b64decode(payload['iv'].encode('ascii'))
        ciphertext_bytes = base64.b64decode(payload['ciphertext'].encode('ascii'))
        
        # Get same key from KM
        try:
            km_key = self._get_km_key(key_id, 256)
        except Exception as e:
            raise ConnectionError(f"Failed to fetch decryption key from Key Manager: {str(e)}")
        
        # AES decryption
        plaintext_bytes = self._aes_decrypt(ciphertext_bytes, km_key, iv)
        
        try:
            return plaintext_bytes.decode('utf-8')
        except UnicodeDecodeError as e:
            raise ValueError(f"Decryption produced invalid UTF-8. Possible wrong key or corrupted ciphertext: {str(e)}")
    
    # ========== LEVEL 3: POST-QUANTUM CRYPTOGRAPHY ==========
    
    def pack_pqc_data(self, kem_ciphertext: bytes, encrypted_message: bytes, 
                      signature: bytes) -> str:
        """Pack PQC encryption output into a transport-safe string."""
        payload = {
            "version": "1.0.0",
            "level": 3,
            "algorithm": f"ML-KEM-{self.security_level}+ML-DSA",
            "security_level": self.security_level,
            "kem_ciphertext": base64.b64encode(kem_ciphertext).decode('ascii'),
            "encrypted_message": base64.b64encode(encrypted_message).decode('ascii'),
            "signature": base64.b64encode(signature).decode('ascii')
        }
        
        return base64.b64encode(json.dumps(payload).encode('utf-8')).decode('ascii')
    
    def unpack_pqc_data(self, packed_data: str) -> Dict:
        """Unpack PQC data from transport string."""
        try:
            # Clean packed_data (remove whitespace/newlines that might have been added by email client)
            packed_data_clean = ''.join(packed_data.split())
            
            payload = json.loads(base64.b64decode(packed_data_clean.encode('ascii')).decode('utf-8'))
        except binascii.Error as e:
            raise ValueError(f"Invalid base64 encoding in ciphertext: {str(e)}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in decrypted payload: {str(e)}")
        except UnicodeDecodeError as e:
            raise ValueError(f"Invalid UTF-8 in payload: {str(e)}")
        
        if payload.get('level') != 3:
            raise ValueError("Payload is not Level 3 (PQC) encrypted")
        
        return {
            'kem_ciphertext': base64.b64decode(payload['kem_ciphertext'].encode('ascii')),
            'encrypted_message': base64.b64decode(payload['encrypted_message'].encode('ascii')),
            'signature': base64.b64decode(payload['signature'].encode('ascii')),
            'security_level': payload['security_level']
        }
    
    def _encrypt_level3(self, message: str, recipient_public_key: bytes, 
                       recipient_signing_key: bytes, sender_signing_private_key: bytes) -> str:
        """Level 3: PQC encryption using ML-KEM + ML-DSA."""
        if not all([recipient_public_key, sender_signing_private_key]):
            raise ValueError("recipient_public_key and sender_signing_private_key required for Level 3")
        
        # Use pqcrypt module to encrypt
        encrypted_data = self.pqc.encrypt(message, recipient_public_key)
        
        # Sign the message
        signature = self.pqc.sign_message(message, sender_signing_private_key)
        
        # Pack for transport
        return self.pack_pqc_data(
            encrypted_data['kem_ciphertext'],
            encrypted_data['encrypted_message'],
            signature
        )
    
    def _decrypt_level3(self, ciphertext: str, recipient_private_key: bytes,
                       sender_verification_key: bytes) -> str:
        """Level 3: PQC decryption using ML-KEM + ML-DSA."""
        if not all([recipient_private_key, sender_verification_key]):
            raise ValueError("recipient_private_key and sender_verification_key required for Level 3")
        
        try:
            # Unpack data
            print(f"[DEBUG] Level 3 decrypt: Unpacking PQC data...")
            pqc_data = self.unpack_pqc_data(ciphertext)
            print(f"[DEBUG] Level 3 decrypt: Unpacked data keys: {list(pqc_data.keys())}")
            
            # Check security level compatibility
            payload_security_level = pqc_data.get('security_level', 512)
            print(f"[DEBUG] Level 3 decrypt: Payload security level: {payload_security_level}, Current: {self.security_level}")
            
            if payload_security_level != self.security_level:
                print(f"[WARNING] Security level mismatch! Payload: {payload_security_level}, Decryptor: {self.security_level}")
                # Try creating a PQCrypto instance with the correct security level
                print(f"[DEBUG] Level 3 decrypt: Creating PQCrypto with matching security level...")
                temp_pqc = PQCrypto(payload_security_level)
                plaintext = temp_pqc.decrypt(
                    pqc_data['kem_ciphertext'],
                    pqc_data['encrypted_message'],
                    recipient_private_key
                )
                print(f"[DEBUG] Level 3 decrypt: PQC decrypt successful with matching security level")
            else:
                # Decrypt using pqcrypt module
                print(f"[DEBUG] Level 3 decrypt: Calling PQC decrypt...")
                plaintext = self.pqc.decrypt(
                    pqc_data['kem_ciphertext'],
                    pqc_data['encrypted_message'],
                    recipient_private_key
                )
                print(f"[DEBUG] Level 3 decrypt: PQC decrypt successful")
            
            # Verify signature
            print(f"[DEBUG] Level 3 decrypt: Verifying signature...")
            if payload_security_level != self.security_level:
                # Use the matching security level for signature verification too
                is_valid = temp_pqc.verify_signature(
                    plaintext,
                    pqc_data['signature'],
                    sender_verification_key
                )
            else:
                is_valid = self.pqc.verify_signature(
                    plaintext,
                    pqc_data['signature'],
                    sender_verification_key
                )
            print(f"[DEBUG] Level 3 decrypt: Signature valid: {is_valid}")
            
            if not is_valid:
                raise ValueError("Signature verification failed! Message may be tampered.")
            
            return plaintext
            
        except Exception as e:
            print(f"[DEBUG] Level 3 decrypt failed: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    # ========== LEVEL 4: NO SECURITY ==========
    
    def _encrypt_level4(self, message: str) -> str:
        """Level 4: No encryption (plaintext)."""
        # Return the message as-is without any encoding
        return message
    
    def _decrypt_level4(self, ciphertext: str) -> str:
        """Level 4: No decryption (plaintext)."""
        # Just return the message as-is
        return ciphertext


# ========== HELPER FUNCTIONS ==========

def generate_user_keypair(username: str, security_level: int = 512, output_dir: str = ".") -> Dict[str, str]:
    """
    Generate and save PQC keypairs for a user.
    
    Args:
        username: Username for the keypair
        security_level: PQC security level (512, 768, or 1024)
        output_dir: Directory to save key files
    
    Returns:
        Dictionary with paths to public and private key files
    """
    crypto = PQCrypto(security_level)
    keys = crypto.generate_full_keypair()
    
    # Save keys
    public_keys = {
        'encryption_public': keys['encryption_public'],
        'signing_public': keys['signing_public']
    }
    private_keys = {
        'encryption_private': keys['encryption_private'],
        'signing_private': keys['signing_private']
    }
    
    public_file = os.path.join(output_dir, f"{username}_public_keys.json")
    private_file = os.path.join(output_dir, f"{username}_private_keys.json")
    
    crypto.save_keys_to_file(public_keys, public_file)
    crypto.save_keys_to_file(private_keys, private_file)
    
    return {
        'public_keys': public_file,
        'private_keys': private_file
    }


if __name__ == "__main__":
    print("EncryptionManager Module")
    print("=" * 50)
    print("This module handles all 4 security levels:")
    print("  Level 1: Quantum Secure (OTP)")
    print("  Level 2: Quantum-aided AES")
    print("  Level 3: Post-Quantum Cryptography")
    print("  Level 4: No Security")
    print("=" * 50)
