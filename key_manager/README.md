# Key Manager Simulator

ETSI GS QKD 014 Compliant REST API for Quantum Key Distribution

## Overview

This Key Manager (KM) simulator provides cryptographically secure random keys and simulates key synchronization between users, mimicking a real Quantum Key Distribution (QKD) system.

## Features

- **ETSI GS QKD 014 Compliant**: Follows the standard for key delivery APIs
- **Secure Key Generation**: Uses `os.urandom()` for cryptographically secure random keys
- **Key Synchronization**: Simulates synchronized key distribution between user pairs
- **RESTful API**: FastAPI-based HTTP API

## Endpoints

### `GET /api/v1/keys/{key_id}/dec_keys`

Retrieve decryption keys for a given key ID.

**Parameters:**
- `key_id`: Identifier for the key pair (e.g., "alice-bob")
- `key_size`: Size of key in bits (128, 192, 256, or 512)

**Response:**
```json
{
  "keys": [
    {
      "key_ID": "alice-bob",
      "key": "base64-encoded-key",
      "key_size": 256,
      "timestamp": "2025-10-15T18:53:33.326395"
    }
  ]
}
```

### `POST /api/v1/keys/{key_id}/release`

Release a key from storage (simulates key consumption).

### `GET /api/v1/keys/active`

List all active keys in storage (for monitoring).

### `GET /api/v1/health`

Health check endpoint.

## Running

```bash
python key_manager.py
```

The server starts on `http://localhost:8001`

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Usage Example

```bash
# Get a key for alice-bob pair
curl http://localhost:8001/api/v1/keys/alice-bob/dec_keys?key_size=256

# Release the key
curl -X POST http://localhost:8001/api/v1/keys/alice-bob/release

# Check health
curl http://localhost:8001/api/v1/health
```

## Note

This is a simulator for development and testing. In production, this would be replaced with a real QKD system that distributes quantum-entangled keys.
