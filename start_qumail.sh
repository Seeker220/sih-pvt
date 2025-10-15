#!/bin/bash
# QuMail Quick Start Script

echo "=========================================="
echo "QuMail - Quantum Secure Email Client"
echo "Quick Start Script"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python3 -c "import PyQt6" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

echo ""
echo "=========================================="
echo "Starting Key Manager on port 8001..."
echo "=========================================="
echo ""

# Start Key Manager in background
python3 key_manager/key_manager.py &
KM_PID=$!

# Wait for Key Manager to start
sleep 3

echo ""
echo "=========================================="
echo "Key Manager is running (PID: $KM_PID)"
echo "API Docs: http://localhost:8001/docs"
echo "=========================================="
echo ""
echo "Starting QuMail Desktop Application..."
echo ""

# Start QuMail
python3 qumail/qumail_app.py

# Cleanup: Stop Key Manager when QuMail exits
echo ""
echo "Shutting down Key Manager..."
kill $KM_PID
echo "Done!"
