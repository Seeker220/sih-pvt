# QuMail Electron App

This is the ElectronJS version of QuMail - Quantum Secure Email Client.

## Architecture

```
electron-app/
├── backend/              # Python FastAPI backend server
│   ├── server.py         # Main API server
│   └── requirements.txt  # Python dependencies
└── frontend/             # Electron/HTML/CSS/JS frontend
    ├── main.js           # Electron main process
    ├── preload.js        # Electron preload script
    ├── renderer.js       # Frontend logic
    ├── index.html        # Main UI
    ├── styles.css        # Styling
    └── package.json      # Node.js dependencies
```

## Features

- **Modern UI**: Clean, responsive interface built with HTML5/CSS3
- **Enhanced Security**: All 4 security levels supported
  - Level 1: Quantum Secure (OTP)
  - Level 2: Quantum-aided AES
  - Level 3: Post-Quantum Cryptography
  - Level 4: No Security (Plaintext)
- **Error Handling**: Proper error messages for invalid credentials
- **Cross-platform**: Works on Windows, macOS, and Linux

## Installation

### Prerequisites

1. **Python 3.8+** with required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. **Node.js 16+** from https://nodejs.org/

### Setup

1. Install npm dependencies:
   ```bash
   cd electron-app/frontend
   npm install
   ```

## Running the App

### Linux/macOS

From the project root:
```bash
./start_qumail_electron.sh
```

### Windows

From the project root:
```batch
start_qumail_electron.bat
```

### Manual Start

**Terminal 1 - Start Key Manager:**
```bash
python key_manager/key_manager.py
```

**Terminal 2 - Start Backend API:**
```bash
cd electron-app/backend
python server.py
```

**Terminal 3 - Start Electron App:**
```bash
cd electron-app/frontend
npm start
```

## Backend API Endpoints

The backend server runs on `http://127.0.0.1:8002` and provides:

- `POST /api/login` - Authenticate user and initialize encryption
- `POST /api/send-email` - Send encrypted email
- `POST /api/fetch-emails` - Fetch emails from IMAP server
- `POST /api/decrypt` - Decrypt encrypted messages
- `GET /health` - Health check

## Development

To run in development mode with DevTools:
```bash
cd electron-app/frontend
npm run dev
```

## Differences from PyQt Version

1. **Web Technologies**: Uses HTML/CSS/JavaScript instead of PyQt6
2. **Better Error Handling**: Proper handling of invalid credentials
3. **Modern UI**: More polished and responsive design
4. **Backend Separation**: Python backend runs as a separate API server
5. **Cross-platform**: Easier deployment on different platforms

## Troubleshooting

### Backend not starting
- Ensure Python 3.8+ is installed
- Install dependencies: `pip install -r requirements.txt`
- Check if port 8002 is available

### Electron app not starting
- Ensure Node.js is installed
- Install dependencies: `cd electron-app/frontend && npm install`
- Check console for errors

### Login fails
- Verify email credentials
- For Gmail, use App Password (not regular password)
- Ensure Key Manager is running on port 8001

## License

MIT License - See LICENSE file for details
