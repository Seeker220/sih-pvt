"""
Key Manager (KM) Simulator
ETSI GS QKD 014 Compliant REST API for Quantum Key Distribution

This simulator provides cryptographically secure random keys and simulates
key synchronization between two users as if they were using a real QKD system.

Author: QuMail MVP Team
Date: 2025-10-15
Version: 1.0.0
Standard: ETSI GS QKD 014
"""

from fastapi import FastAPI, HTTPException, Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict
import os
import base64
from datetime import datetime
import uvicorn
import json
import logging
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
ENABLE_PERSISTENCE = os.getenv("ENABLE_PERSISTENCE", "true").lower() == "true"
KEY_STORAGE_PATH = os.getenv("KEY_STORAGE_PATH", "key_manager/key_storage.json")
# Master key for encrypting storage (in production, use secure key management)
MASTER_KEY_PASSWORD = os.getenv("MASTER_KEY_PASSWORD", "QuMail-MVP-2025-Demo-Key")

app = FastAPI(
    title="Key Manager Simulator",
    description="ETSI GS QKD 014 Compliant Key Distribution API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for key synchronization between users
# Format: {key_id: {"key": bytes, "timestamp": datetime, "key_size": int}}
key_storage: Dict[str, Dict] = {}


class KeyMetadata(BaseModel):
    """Key metadata according to ETSI GS QKD 014"""
    key_ID: str = Field(..., description="Unique identifier for the key")
    key: str = Field(..., description="Base64-encoded key material")
    key_size: int = Field(..., description="Size of key in bits")
    timestamp: str = Field(..., description="ISO 8601 timestamp")


class KeyResponse(BaseModel):
    """ETSI GS QKD 014 compliant key response"""
    keys: list[KeyMetadata] = Field(..., description="List of keys")


def derive_master_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    """
    Derive a master key from password using PBKDF2.
    
    Args:
        password: Master password
        salt: Salt for key derivation (generated if None)
    
    Returns:
        Tuple of (master_key, salt)
    """
    if salt is None:
        salt = b"QuMail-KM-Salt-2025"  # Fixed salt for MVP (use random in production)
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,  # 256 bits for AES-256
        salt=salt,
        iterations=100000,
    )
    key = kdf.derive(password.encode('utf-8'))
    return key, salt


def encrypt_storage_data(data: dict, master_key: bytes) -> bytes:
    """
    Encrypt storage data using AES-256-GCM.
    
    Args:
        data: Dictionary to encrypt
        master_key: 256-bit encryption key
    
    Returns:
        Encrypted data (nonce + ciphertext + tag)
    """
    # Serialize to JSON
    json_data = json.dumps(data, ensure_ascii=False)
    plaintext = json_data.encode('utf-8')
    
    # Encrypt with AES-GCM
    aesgcm = AESGCM(master_key)
    nonce = os.urandom(12)  # 96-bit nonce for GCM
    ciphertext = aesgcm.encrypt(nonce, plaintext, None)
    
    # Return nonce + ciphertext
    return nonce + ciphertext


def decrypt_storage_data(encrypted_data: bytes, master_key: bytes) -> dict:
    """
    Decrypt storage data using AES-256-GCM.
    
    Args:
        encrypted_data: Encrypted data (nonce + ciphertext + tag)
        master_key: 256-bit encryption key
    
    Returns:
        Decrypted dictionary
    """
    # Extract nonce and ciphertext
    nonce = encrypted_data[:12]
    ciphertext = encrypted_data[12:]
    
    # Decrypt
    aesgcm = AESGCM(master_key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    
    # Deserialize JSON
    json_data = plaintext.decode('utf-8')
    return json.loads(json_data)


def save_keys_to_disk():
    """
    Save key_storage to disk in encrypted format.
    
    Format: {"key_id": {"key": "base64_encoded_key", "timestamp": "ISO_timestamp", "key_size": 256}}
    """
    if not ENABLE_PERSISTENCE:
        return
    
    try:
        # Prepare data for storage (convert bytes to base64)
        storage_data = {}
        for key_id, key_data in key_storage.items():
            storage_data[key_id] = {
                "key": base64.b64encode(key_data["key"]).decode('ascii'),
                "timestamp": key_data["timestamp"],
                "key_size": key_data["key_size"]
            }
        
        # Derive master key
        master_key, _ = derive_master_key(MASTER_KEY_PASSWORD)
        
        # Encrypt storage data
        encrypted_data = encrypt_storage_data(storage_data, master_key)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(KEY_STORAGE_PATH) if os.path.dirname(KEY_STORAGE_PATH) else ".", exist_ok=True)
        
        # Write to file
        with open(KEY_STORAGE_PATH, 'wb') as f:
            f.write(encrypted_data)
        
        logger.info(f"Saved {len(key_storage)} keys to disk at {KEY_STORAGE_PATH}")
    except Exception as e:
        logger.error(f"Failed to save keys to disk: {e}")


def load_keys_from_disk():
    """
    Load key_storage from disk.
    
    Loads encrypted keys from disk and decrypts them into memory.
    Handles corrupted files gracefully.
    """
    if not ENABLE_PERSISTENCE:
        logger.info("Persistent storage disabled")
        return
    
    if not os.path.exists(KEY_STORAGE_PATH):
        logger.info(f"No existing key storage found at {KEY_STORAGE_PATH}")
        return
    
    try:
        # Read encrypted data
        with open(KEY_STORAGE_PATH, 'rb') as f:
            encrypted_data = f.read()
        
        # Derive master key
        master_key, _ = derive_master_key(MASTER_KEY_PASSWORD)
        
        # Decrypt storage data
        storage_data = decrypt_storage_data(encrypted_data, master_key)
        
        # Convert base64 keys back to bytes and load into memory
        for key_id, key_data in storage_data.items():
            key_storage[key_id] = {
                "key": base64.b64decode(key_data["key"]),
                "timestamp": key_data["timestamp"],
                "key_size": key_data["key_size"]
            }
        
        logger.info(f"Loaded {len(key_storage)} keys from disk")
    except Exception as e:
        logger.error(f"Failed to load keys from disk (file may be corrupted): {e}")
        logger.info("Starting with empty key storage")
        # Continue with empty storage


def generate_key_id(user1: str, user2: str) -> str:
    """Generate a consistent key ID for a pair of users"""
    # Sort users to ensure same key ID regardless of order
    users = sorted([user1.lower(), user2.lower()])
    return f"{users[0]}-{users[1]}"


def generate_secure_key(key_size_bits: int = 256) -> bytes:
    """Generate cryptographically secure random key"""
    key_size_bytes = key_size_bits // 8
    return os.urandom(key_size_bytes)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Key Manager Simulator",
        "version": "1.0.0",
        "standard": "ETSI GS QKD 014",
        "status": "operational",
        "persistence": "enabled" if ENABLE_PERSISTENCE else "disabled"
    }


@app.on_event("startup")
async def startup_event():
    """Load keys from disk on startup"""
    logger.info("=" * 60)
    logger.info("Key Manager Simulator - Starting up")
    logger.info("=" * 60)
    logger.info(f"Persistence: {'ENABLED' if ENABLE_PERSISTENCE else 'DISABLED'}")
    if ENABLE_PERSISTENCE:
        logger.info(f"Storage path: {KEY_STORAGE_PATH}")
        load_keys_from_disk()
    logger.info("=" * 60)


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_keys": len(key_storage),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/v1/keys/{key_id}/dec_keys", response_model=KeyResponse)
async def get_decryption_keys(
    key_id: str = Path(..., description="Key identifier (format: user1-user2)"),
    key_size: Optional[int] = 256
):
    """
    Get decryption keys according to ETSI GS QKD 014 standard.
    
    This endpoint simulates QKD key distribution. For a given key_id (representing
    a pair of users), it returns the same key to both users, simulating synchronized
    quantum key distribution.
    
    Args:
        key_id: Identifier for the key (e.g., "alice-bob")
        key_size: Size of key in bits (default: 256)
    
    Returns:
        KeyResponse: ETSI GS QKD 014 compliant key response
    """
    try:
        # Validate key size
        if key_size not in [128, 192, 256, 512]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid key size. Supported sizes: 128, 192, 256, 512 bits"
            )
        
        # Check if key already exists for this pair
        if key_id in key_storage:
            # Return existing key (simulating synchronized QKD)
            stored_key = key_storage[key_id]
            key_material = stored_key["key"]
            logger.info(f"Retrieved existing key for {key_id}")
        else:
            # Generate new key
            key_material = generate_secure_key(key_size)
            
            # Store key for synchronization
            key_storage[key_id] = {
                "key": key_material,
                "timestamp": datetime.now().isoformat(),
                "key_size": key_size
            }
            
            # Save to disk
            save_keys_to_disk()
            logger.info(f"Generated new key for {key_id}")
        
        # Prepare ETSI-compliant response
        key_b64 = base64.b64encode(key_material).decode('ascii')
        
        response = KeyResponse(
            keys=[
                KeyMetadata(
                    key_ID=key_id,
                    key=key_b64,
                    key_size=key_size,
                    timestamp=key_storage[key_id]["timestamp"]
                )
            ]
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Key generation failed: {str(e)}"
        )


@app.post("/api/v1/keys/{key_id}/release")
async def release_key(key_id: str = Path(..., description="Key identifier to release")):
    """
    Release a key from storage (simulating key consumption in QKD).
    After release, a new key will be generated on next request.
    
    Args:
        key_id: Identifier for the key to release
    
    Returns:
        Status message
    """
    if key_id in key_storage:
        del key_storage[key_id]
        # Save to disk
        save_keys_to_disk()
        logger.info(f"Released key {key_id}")
        return {
            "status": "success",
            "message": f"Key {key_id} released successfully",
            "timestamp": datetime.now().isoformat()
        }
    else:
        raise HTTPException(
            status_code=404,
            detail=f"Key {key_id} not found"
        )


@app.get("/api/v1/keys/active")
async def list_active_keys():
    """
    List all active keys in storage (for debugging/monitoring).
    
    Returns:
        List of active key IDs
    """
    return {
        "active_keys": list(key_storage.keys()),
        "count": len(key_storage),
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    print("=" * 60)
    print("Key Manager Simulator")
    print("ETSI GS QKD 014 Compliant")
    print("=" * 60)
    print("Starting server on http://localhost:8001")
    print("API Documentation: http://localhost:8001/docs")
    print("=" * 60)
    print(f"Persistent Storage: {'ENABLED' if ENABLE_PERSISTENCE else 'DISABLED'}")
    if ENABLE_PERSISTENCE:
        print(f"Storage Path: {KEY_STORAGE_PATH}")
        print("Note: Keys are encrypted at rest with AES-256")
        print("      This simulates QKD key storage for MVP demo")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
