#!/usr/bin/env python3
"""
Test script for Electron Backend API
Tests the API structure and endpoints without requiring external services
"""

import sys
import os
import json

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'electron-app', 'backend'))

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    try:
        from fastapi import FastAPI, HTTPException
        from pydantic import BaseModel
        print("✓ FastAPI and Pydantic can be imported")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_backend_structure():
    """Test the backend server file structure"""
    print("\nTesting backend structure...")
    
    backend_file = os.path.join(os.path.dirname(__file__), 'electron-app', 'backend', 'server.py')
    
    if not os.path.exists(backend_file):
        print(f"✗ Backend file not found: {backend_file}")
        return False
    
    print(f"✓ Backend file exists: {backend_file}")
    
    # Check file content
    with open(backend_file, 'r') as f:
        content = f.read()
    
    required_endpoints = [
        '@app.get("/")',
        '@app.get("/health")',
        '@app.post("/api/login")',
        '@app.post("/api/send-email")',
        '@app.post("/api/fetch-emails")',
        '@app.post("/api/decrypt")'
    ]
    
    missing = []
    for endpoint in required_endpoints:
        if endpoint in content:
            print(f"✓ Found endpoint: {endpoint}")
        else:
            missing.append(endpoint)
            print(f"✗ Missing endpoint: {endpoint}")
    
    return len(missing) == 0

def test_frontend_structure():
    """Test the frontend file structure"""
    print("\nTesting frontend structure...")
    
    frontend_dir = os.path.join(os.path.dirname(__file__), 'electron-app', 'frontend')
    required_files = [
        'main.js',
        'preload.js',
        'renderer.js',
        'index.html',
        'styles.css',
        'package.json'
    ]
    
    all_exist = True
    for filename in required_files:
        filepath = os.path.join(frontend_dir, filename)
        if os.path.exists(filepath):
            print(f"✓ Found: {filename}")
        else:
            print(f"✗ Missing: {filename}")
            all_exist = False
    
    return all_exist

def test_package_json():
    """Test package.json structure"""
    print("\nTesting package.json...")
    
    package_file = os.path.join(os.path.dirname(__file__), 'electron-app', 'frontend', 'package.json')
    
    try:
        with open(package_file, 'r') as f:
            package = json.load(f)
        
        required_fields = ['name', 'version', 'main', 'scripts', 'dependencies']
        missing = []
        
        for field in required_fields:
            if field in package:
                print(f"✓ Found field: {field}")
            else:
                missing.append(field)
                print(f"✗ Missing field: {field}")
        
        # Check dependencies
        if 'dependencies' in package:
            if 'electron' in package['dependencies']:
                print("✓ Electron dependency listed")
            else:
                print("✗ Electron dependency not listed")
                missing.append('electron in dependencies')
        
        return len(missing) == 0
    except Exception as e:
        print(f"✗ Error reading package.json: {e}")
        return False

def test_launcher_scripts():
    """Test launcher scripts exist"""
    print("\nTesting launcher scripts...")
    
    scripts = [
        'start_qumail_electron.sh',
        'start_qumail_electron.bat'
    ]
    
    all_exist = True
    for script in scripts:
        filepath = os.path.join(os.path.dirname(__file__), script)
        if os.path.exists(filepath):
            print(f"✓ Found: {script}")
            # Check if it's executable (for .sh files)
            if script.endswith('.sh'):
                if os.access(filepath, os.X_OK):
                    print(f"  ✓ {script} is executable")
                else:
                    print(f"  ⚠ {script} is not executable (run: chmod +x {script})")
        else:
            print(f"✗ Missing: {script}")
            all_exist = False
    
    return all_exist

def test_documentation():
    """Test documentation files exist"""
    print("\nTesting documentation...")
    
    docs = [
        'electron-app/README.md',
        'ELECTRON_SETUP.md'
    ]
    
    all_exist = True
    for doc in docs:
        filepath = os.path.join(os.path.dirname(__file__), doc)
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"✓ Found: {doc} ({size} bytes)")
        else:
            print(f"✗ Missing: {doc}")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests"""
    print("=" * 60)
    print("  Electron Backend API Structure Tests")
    print("=" * 60)
    
    results = {
        'Imports': test_imports(),
        'Backend Structure': test_backend_structure(),
        'Frontend Structure': test_frontend_structure(),
        'Package.json': test_package_json(),
        'Launcher Scripts': test_launcher_scripts(),
        'Documentation': test_documentation()
    }
    
    print("\n" + "=" * 60)
    print("  Test Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:25} {status}")
    
    print(f"\nOverall: {passed}/{total} test groups passed")
    
    if passed == total:
        print("\n✓ All tests passed! The Electron app structure is correct.")
        print("\nNext steps:")
        print("1. Install npm dependencies: cd electron-app/frontend && npm install")
        print("2. Install Python dependencies: pip install -r requirements.txt")
        print("3. Run the app: ./start_qumail_electron.sh")
        return 0
    else:
        print("\n✗ Some tests failed. Please check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
