"""
PQCrypt Module - Post-Quantum Cryptography Package
ML-KEM (FIPS 203) + ML-DSA (FIPS 204) Implementation

Author: Seeker220
Version: 1.0.0
"""

from .pqcrypto import (
    PQCrypto,
    quick_encrypt,
    quick_decrypt,
    quick_keypair,
    quick_sign,
    quick_verify
)

__version__ = '1.0.0'
__all__ = [
    'PQCrypto',
    'quick_encrypt',
    'quick_decrypt',
    'quick_keypair',
    'quick_sign',
    'quick_verify'
]
