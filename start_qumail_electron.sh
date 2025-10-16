#!/bin/bash
# QuMail Electron Launcher Script

echo "========================================"
echo "  QuMail - Quantum Secure Email Client"
echo "  Electron Version"
echo "========================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed."
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Check if npm dependencies are installed
if [ ! -d "electron-app/frontend/node_modules" ]; then
    echo "Installing npm dependencies..."
    cd electron-app/frontend
    npm install
    cd ../..
fi

# Start Key Manager in background
echo "Starting Key Manager..."
python3 key_manager/key_manager.py &
KM_PID=$!
sleep 2

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping services..."
    kill $KM_PID 2>/dev/null
    exit 0
}

trap cleanup EXIT INT TERM

# Start Electron app
echo "Starting QuMail Electron App..."
cd electron-app/frontend
npm start

# Wait for processes
wait
