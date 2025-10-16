# QuMail Electron Setup Guide

Complete guide for setting up and running the QuMail Electron application.

## 🎯 What's New in Electron Version

### Improvements Over PyQt Version

1. **Better Error Handling**: Proper error messages for invalid credentials (no more crashes!)
2. **Modern UI/UX**: 
   - Beautiful gradient backgrounds
   - Smooth animations and transitions
   - Responsive design
   - Clean, professional interface
3. **Web Technologies**: Built with HTML/CSS/JavaScript
4. **Cross-Platform**: Easier deployment on Windows, macOS, and Linux
5. **Backend Separation**: Python backend runs as separate API server
6. **Enhanced Security Display**: Clear security level badges for each email

### Architecture

```
┌─────────────────────────────────────────┐
│     Electron App (Frontend)             │
│     HTML/CSS/JavaScript                 │
└─────────────┬───────────────────────────┘
              │ HTTP API
              ▼
┌─────────────────────────────────────────┐
│     Python Backend (FastAPI)            │
│     Port: 8002                          │
└─────────────┬───────────────────────────┘
              │
    ┌─────────┴─────────┐
    ▼                   ▼
┌──────────┐    ┌──────────────────┐
│   Key    │    │  Encryption      │
│  Manager │    │  Manager         │
│ Port:8001│    │  (All 4 Levels)  │
└──────────┘    └──────────────────┘
```

## 📋 Prerequisites

### Required Software

1. **Python 3.8+**
   ```bash
   python3 --version  # Should show 3.8 or higher
   ```

2. **Node.js 16+**
   - Download from: https://nodejs.org/
   - Recommended: LTS version
   ```bash
   node --version  # Should show 16.x or higher
   npm --version   # Should show 8.x or higher
   ```

3. **Git** (for cloning the repository)

### Email Account Setup

For Gmail users (most common):

1. **Enable 2-Factor Authentication**
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification

2. **Generate App Password**
   - Go to: https://myaccount.google.com/apppasswords
   - Select app: "Mail"
   - Select device: "Other (Custom name)"
   - Name it: "QuMail"
   - Copy the 16-character password

## 🚀 Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/Seeker220/sih-pvt.git
cd sih-pvt
```

### Step 2: Install Python Dependencies

Create a virtual environment (recommended):

```bash
# On Linux/macOS
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Step 3: Install Node.js Dependencies

```bash
cd electron-app/frontend
npm install
cd ../..
```

## 🎮 Running the Application

### Method 1: Automatic Launch (Recommended)

The launcher scripts will start all required services automatically.

**Linux/macOS:**
```bash
./start_qumail_electron.sh
```

**Windows:**
```batch
start_qumail_electron.bat
```

### Method 2: Manual Launch (For Development)

Start each component in separate terminals:

**Terminal 1 - Key Manager:**
```bash
python key_manager/key_manager.py
```
Wait for: `Uvicorn running on http://0.0.0.0:8001`

**Terminal 2 - Backend API:**
```bash
cd electron-app/backend
python server.py
```
Wait for: `Uvicorn running on http://127.0.0.1:8002`

**Terminal 3 - Electron App:**
```bash
cd electron-app/frontend
npm start
```

## 📱 Using the Application

### First Login

1. **Launch the application** using one of the methods above

2. **Enter credentials** in the login screen:
   - **Email**: your.email@gmail.com
   - **App Password**: Your 16-character Gmail app password
   - **IMAP Server**: imap.gmail.com (default)
   - **SMTP Server**: smtp.gmail.com (default)
   - **KM Server URL**: http://localhost:8001 (default)

3. **Click "Login"**
   - If credentials are invalid, you'll see a clear error message
   - No crashes! The app handles errors gracefully

### Navigating the Interface

#### Sidebar (Left)
- **📥 Inbox**: View received emails
- **📤 Sent**: View sent emails
- **📝 Drafts**: Access draft emails
- **🗑️ Trash**: View deleted emails

#### Main Area
- **Compose Button**: Create new email
- **Refresh Button**: Reload current folder
- **Email List**: Click any email to view details

#### Security Levels

Emails show color-coded security badges:

- 🟢 **Level 1: OTP** - Quantum Secure (One-Time Pad)
- 🔵 **Level 2: AES** - Quantum-aided AES-256
- 🟣 **Level 3: PQC** - Post-Quantum Cryptography
- 🔴 **Level 4: None** - Plaintext (No encryption)

### Composing Emails

1. Click **"Compose"** button
2. Fill in:
   - **To**: Recipient email address
   - **Subject**: Email subject
   - **Security Level**: Choose from dropdown
   - **Message**: Your email content
3. For **Level 3 (PQC)**, you'll need to provide recipient's public key file path
4. Click **"Send"**

### Reading Emails

1. Click on any email in the list
2. The app will automatically:
   - Display email metadata (from, subject, date, security level)
   - Attempt to decrypt encrypted messages
   - Show decrypted content if successful
3. For **Level 3** emails, automatic decryption works if sender's public key is available

## 🔧 Troubleshooting

### Backend Won't Start

**Problem**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**:
```bash
pip install -r requirements.txt
# or specifically:
pip install fastapi uvicorn pydantic kyber-py dilithium-py cryptography requests
```

### Electron App Won't Start

**Problem**: "Cannot find module 'electron'"

**Solution**:
```bash
cd electron-app/frontend
npm install
```

### Login Fails with "Connection Refused"

**Problem**: Backend or Key Manager not running

**Solution**:
1. Check if Key Manager is running: `curl http://localhost:8001/health`
2. Check if Backend is running: `curl http://127.0.0.1:8002/health`
3. Start missing services manually (see Method 2 above)

### Login Fails with "Invalid Credentials"

**Problem**: Incorrect email or app password

**Solutions**:
- Verify email address is correct
- For Gmail, ensure you're using **App Password**, not regular password
- Check if 2FA is enabled on your Google account
- Regenerate App Password if needed

### Port Already in Use

**Problem**: "Address already in use" error

**Solution**:
```bash
# Find and kill process on port 8002 (Backend)
lsof -ti:8002 | xargs kill -9

# Find and kill process on port 8001 (Key Manager)
lsof -ti:8001 | xargs kill -9
```

### Cannot Decrypt Level 3 Emails

**Problem**: "Sender's public key file not found"

**Solution**:
1. Generate your keypair: `python pqc_toolkit.py generate <your-username>`
2. Share your public key file with others
3. Obtain sender's public key file
4. Place it in: `~/.qumail/keys/<sender>_public_keys.json`

## 🧪 Testing

### Test Backend Health

```bash
curl http://127.0.0.1:8002/health
# Expected: {"status":"healthy"}
```

### Test Login Endpoint

```bash
curl -X POST http://127.0.0.1:8002/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass",
    "imap_server": "imap.gmail.com",
    "smtp_server": "smtp.gmail.com",
    "km_url": "http://localhost:8001"
  }'
```

## 🎨 UI Features

### Modern Design Elements

- **Gradient Background**: Purple-blue gradient for login screen
- **Card-Based Layout**: Clean cards for email items
- **Hover Effects**: Smooth hover animations on buttons and emails
- **Modal Dialogs**: Modern modals for compose and view actions
- **Color-Coded Security**: Visual indicators for security levels
- **Responsive Layout**: Adapts to different window sizes

### Keyboard Shortcuts

- **Ctrl/Cmd + R**: Refresh current folder
- **Ctrl/Cmd + N**: Compose new email (when implemented)
- **ESC**: Close modal dialogs

## 📁 Project Structure

```
electron-app/
├── backend/
│   ├── server.py           # FastAPI backend server
│   └── requirements.txt    # Backend dependencies
└── frontend/
    ├── main.js             # Electron main process
    ├── preload.js          # Electron preload script
    ├── renderer.js         # Frontend JavaScript logic
    ├── index.html          # Main UI structure
    ├── styles.css          # UI styling
    ├── package.json        # Node.js dependencies
    └── assets/
        └── icon.png        # App icon
```

## 🔒 Security Considerations

### Production Deployment

⚠️ **Important**: This is an MVP for demonstration. For production use:

1. **Use HTTPS** for backend API
2. **Add authentication tokens** for API endpoints
3. **Implement rate limiting** to prevent abuse
4. **Use environment variables** for sensitive configuration
5. **Enable CORS properly** with specific origins
6. **Add input validation** and sanitization
7. **Implement proper logging** and monitoring
8. **Use real QKD hardware** instead of simulator

### Data Storage

- User keys are stored in: `~/.qumail/keys/`
- Private keys should be protected with filesystem permissions
- Consider encrypting key files at rest

## 🆘 Support

### Common Questions

**Q: Can I use Outlook or other email providers?**
A: Yes! Just change the IMAP/SMTP server addresses during login.

**Q: Do both sender and receiver need QuMail?**
A: For encryption to work, yes. But receivers can decrypt using the PQC toolkit.

**Q: Is this production-ready?**
A: No, this is an MVP for demonstration. See Security Considerations section.

**Q: Can I change the UI theme?**
A: Yes! Edit `electron-app/frontend/styles.css` to customize colors and styling.

### Getting Help

1. Check this documentation thoroughly
2. Review [electron-app/README.md](electron-app/README.md)
3. Check main [README.md](README.md) for general QuMail information
4. Review [DEMO_GUIDE.md](DEMO_GUIDE.md) for testing security levels

## 📝 Development

### Running in Development Mode

```bash
cd electron-app/frontend
npm run dev
```

This opens the Electron app with DevTools enabled for debugging.

### Modifying the UI

1. **HTML Structure**: Edit `index.html`
2. **Styling**: Edit `styles.css`
3. **Logic**: Edit `renderer.js`
4. **Backend API**: Edit `backend/server.py`

### Adding New Features

1. Add backend endpoint in `backend/server.py`
2. Add frontend UI in `index.html` and `styles.css`
3. Add frontend logic in `renderer.js`
4. Test thoroughly

## 📜 License

MIT License - See LICENSE file for details

---

**Built for SIH 2025 | Quantum Security for Everyone 🔐**
