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
# Format: {key_id: {"key": bytes, "timestamp": datetime, "users": [user1, user2]}}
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
        "status": "operational"
    }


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
        else:
            # Generate new key
            key_material = generate_secure_key(key_size)
            
            # Store key for synchronization
            key_storage[key_id] = {
                "key": key_material,
                "timestamp": datetime.now().isoformat(),
                "key_size": key_size
            }
        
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
    
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
