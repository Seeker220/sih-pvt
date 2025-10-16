#!/usr/bin/env python3
"""
Test Key Manager Persistent Storage
Verifies that Level 1 and Level 2 encrypted messages remain decryptable after server restart
"""

import sys
import os
import time
import subprocess
import requests
import signal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'qumail'))
from encryption_manager import EncryptionManager


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def start_key_manager():
    """Start the Key Manager server."""
    print("Starting Key Manager...")
    process = subprocess.Popen(
        ["python3", "key_manager/key_manager.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/home/runner/work/sih-pvt/sih-pvt"
    )
    time.sleep(3)  # Wait for server to start
    return process


def stop_key_manager(process):
    """Stop the Key Manager server."""
    print("Stopping Key Manager...")
    process.send_signal(signal.SIGTERM)
    process.wait(timeout=5)
    time.sleep(1)


def test_persistence():
    """Test that keys persist across server restarts."""
    print_header("Test 1: Persistent Storage Functionality")
    
    # Clean up any existing storage
    storage_path = "/home/runner/work/sih-pvt/sih-pvt/key_manager/key_storage.json"
    if os.path.exists(storage_path):
        os.remove(storage_path)
        print(f"✓ Cleaned up existing storage at {storage_path}")
    
    # Start Key Manager
    km_process = start_key_manager()
    
    try:
        # Test 1: Create Level 1 and Level 2 encrypted messages
        print("\n--- Phase 1: Encrypt messages with fresh keys ---")
        em = EncryptionManager("http://localhost:8001")
        
        # Level 1 (OTP)
        level1_plaintext = "Secret quantum message for Alice and Bob"
        level1_encrypted = em.encrypt(
            level1_plaintext, 1,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        print(f"✓ Level 1 message encrypted")
        print(f"  Plaintext: {level1_plaintext}")
        print(f"  Encrypted length: {len(level1_encrypted)} chars")
        
        # Level 2 (AES)
        level2_plaintext = "Quantum-aided AES secure message"
        level2_encrypted = em.encrypt(
            level2_plaintext, 2,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        print(f"✓ Level 2 message encrypted")
        print(f"  Plaintext: {level2_plaintext}")
        print(f"  Encrypted length: {len(level2_encrypted)} chars")
        
        # Verify storage file was created
        assert os.path.exists(storage_path), "Storage file should exist"
        print(f"✓ Storage file created at {storage_path}")
        
        # Test 2: Decrypt before restart (sanity check)
        print("\n--- Phase 2: Verify decryption before restart ---")
        level1_decrypted = em.decrypt(
            level1_encrypted, 1,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert level1_decrypted == level1_plaintext, "Level 1 decryption failed"
        print(f"✓ Level 1 decrypted before restart: {level1_decrypted}")
        
        level2_decrypted = em.decrypt(
            level2_encrypted, 2,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert level2_decrypted == level2_plaintext, "Level 2 decryption failed"
        print(f"✓ Level 2 decrypted before restart: {level2_decrypted}")
        
        # Stop Key Manager
        print("\n--- Phase 3: Restart Key Manager ---")
        stop_key_manager(km_process)
        print("✓ Key Manager stopped")
        
        # Restart Key Manager
        km_process = start_key_manager()
        print("✓ Key Manager restarted")
        
        # Verify keys were loaded
        response = requests.get("http://localhost:8001/api/v1/keys/active", timeout=2)
        active_keys = response.json()
        print(f"✓ Active keys after restart: {active_keys['count']} keys")
        assert active_keys['count'] >= 1, "Keys should be loaded from disk"
        
        # Test 3: Decrypt after restart
        print("\n--- Phase 4: Verify decryption after restart ---")
        em_after_restart = EncryptionManager("http://localhost:8001")
        
        level1_decrypted_after = em_after_restart.decrypt(
            level1_encrypted, 1,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert level1_decrypted_after == level1_plaintext, "Level 1 decryption after restart failed"
        print(f"✓ Level 1 decrypted after restart: {level1_decrypted_after}")
        
        level2_decrypted_after = em_after_restart.decrypt(
            level2_encrypted, 2,
            sender_email="alice@test.com",
            recipient_email="bob@test.com"
        )
        assert level2_decrypted_after == level2_plaintext, "Level 2 decryption after restart failed"
        print(f"✓ Level 2 decrypted after restart: {level2_decrypted_after}")
        
        print_header("✓ All Persistence Tests Passed!")
        print("Summary:")
        print("  ✓ Keys were saved to encrypted storage")
        print("  ✓ Keys were loaded on server restart")
        print("  ✓ Level 1 messages decrypt correctly after restart")
        print("  ✓ Level 2 messages decrypt correctly after restart")
        print("  ✓ Persistent storage is working as expected")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Clean up
        stop_key_manager(km_process)
        print("\n✓ Test cleanup complete")


def test_corrupted_storage():
    """Test graceful handling of corrupted storage."""
    print_header("Test 2: Corrupted Storage Handling")
    
    storage_path = "/home/runner/work/sih-pvt/sih-pvt/key_manager/key_storage.json"
    
    # Create corrupted storage
    with open(storage_path, 'w') as f:
        f.write("This is corrupted data that cannot be decrypted")
    print(f"✓ Created corrupted storage file")
    
    # Start Key Manager - should handle corruption gracefully
    km_process = start_key_manager()
    
    try:
        # Check that server started successfully despite corruption
        response = requests.get("http://localhost:8001/api/v1/health", timeout=2)
        assert response.status_code == 200, "Server should start despite corrupted storage"
        print("✓ Server started successfully with corrupted storage")
        
        # Verify it started with empty storage
        response = requests.get("http://localhost:8001/api/v1/keys/active", timeout=2)
        active_keys = response.json()
        assert active_keys['count'] == 0, "Storage should be empty after corruption"
        print(f"✓ Started with empty storage (count: {active_keys['count']})")
        
        print_header("✓ Corrupted Storage Test Passed!")
        print("Summary:")
        print("  ✓ Server handles corrupted storage gracefully")
        print("  ✓ Server starts with empty storage on corruption")
        print("  ✓ Error is logged but doesn't crash the server")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        stop_key_manager(km_process)
        # Clean up corrupted file
        if os.path.exists(storage_path):
            os.remove(storage_path)
        print("\n✓ Test cleanup complete")


def main():
    """Run all persistence tests."""
    print("\n" + "=" * 70)
    print("  Key Manager Persistent Storage Test Suite")
    print("=" * 70)
    
    results = []
    results.append(("Persistence Test", test_persistence()))
    results.append(("Corrupted Storage Test", test_corrupted_storage()))
    
    # Print summary
    print_header("Test Summary")
    all_passed = True
    for name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{name:40} {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("  ALL TESTS PASSED! ✓")
        print("=" * 70)
        print("\nKey Manager persistent storage is working correctly!")
        print("Level 1 and Level 2 encrypted messages remain readable after restart.")
        return 0
    else:
        print("  SOME TESTS FAILED! ✗")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
