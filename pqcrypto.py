"""
PQCrypto Module Wrapper
This module provides top-level access to the PQCrypto functionality
located in the pqcrypt_module package.

This allows for multiple import patterns:
1. Direct import: from pqcrypto import PQCrypto
2. Package import: from pqcrypt_module import PQCrypto
3. Module import: from pqcrypt_module.pqcrypto import PQCrypto
"""

from pqcrypt_module.pqcrypto import (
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
