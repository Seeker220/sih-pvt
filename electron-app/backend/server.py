"""
QuMail Backend Server - FastAPI
Exposes email and encryption functionality to ElectronJS frontend
"""

import sys
import os
import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
import json
import base64
import binascii
import logging
from typing import Optional, List, Dict

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add parent directories to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from qumail.encryption_manager import EncryptionManager, generate_user_keypair
from pqcrypt_module.pqcrypto import PQCrypto

app = FastAPI(
    title="QuMail Backend API",
    version="1.0.0",
    description="Backend API for QuMail Electron App"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global encryption manager
encryption_manager = None
user_keys = {}

def detect_ciphertext_format(ciphertext: str) -> int:
    """
    Detect the actual encryption format of a ciphertext by examining its structure.
    
    Returns:
        int: Security level (1-4) or 0 if cannot detect
    """
    if not ciphertext or not ciphertext.strip():
        return 4  # Plaintext or empty
    
    try:
        # Remove whitespace/newlines that might have been added by email client
        ciphertext_clean = ''.join(ciphertext.split())
        
        # Try to decode as base64
        try:
            decoded = base64.b64decode(ciphertext_clean.encode('ascii'))
            payload = json.loads(decoded.decode('utf-8'))
            
            # Check if it's a valid QuMail payload
            if isinstance(payload, dict) and 'level' in payload:
                return payload['level']
                
        except (binascii.Error, json.JSONDecodeError, UnicodeDecodeError):
            pass
        
        # If base64 decode fails, check for obvious patterns
        if ciphertext_clean.startswith('ey'):  # Common base64 prefix
            return 3  # Likely encrypted but format unclear, assume PQC
        
        # If it looks like regular text
        if all(ord(c) < 128 for c in ciphertext[:100]):  # ASCII chars
            return 4  # Plaintext
            
        return 0  # Cannot detect
        
    except Exception as e:
        logger.error(f"Error detecting ciphertext format: {e}")
        return 0

def try_decrypt_with_fallback(
    ciphertext: str,
    requested_level: int,
    sender_email: str = None,
    recipient_email: str = None,
    recipient_private_key_file: str = None,
    sender_public_key_file: str = None
) -> str:
    """
    Try to decrypt with the requested level, then fallback to other levels if needed.
    """
    global encryption_manager, user_keys
    
    # Prepare decryption attempts in order of preference
    attempts = []
    
    # Primary attempt: Use requested level
    attempts.append(("Requested Level", requested_level))
    
    # Detect actual format and add as secondary attempt if different
    detected_level = detect_ciphertext_format(ciphertext)
    if detected_level > 0 and detected_level != requested_level:
        attempts.append(("Detected Format", detected_level))
    
    # Add fallback attempts for common cases
    for level in [3, 2, 1, 4]:  # PQC, AES, OTP, Plaintext
        if level not in [requested_level, detected_level]:
            attempts.append(("Fallback", level))
    
    last_error = None
    
    for attempt_name, level in attempts:
        try:
            print(f"[DEBUG] Trying {attempt_name} - Level {level}")
            
            if level == 1 or level == 2:
                if not sender_email or not recipient_email:
                    print(f"  Skipping Level {level}: Missing email addresses")
                    continue
                
                decrypted = encryption_manager.decrypt(
                    ciphertext,
                    level,
                    sender_email=sender_email,
                    recipient_email=recipient_email
                )
                print(f"  SUCCESS: Decrypted with Level {level}")
                return decrypted
                
            elif level == 3:
                # Try automatic decryption with loaded keys first
                if 'encryption_private' in user_keys:
                    try:
                        print(f"    Found user encryption_private key")
                        # Try to load sender's public key from standard location
                        if sender_email:
                            sender_email_user = sender_email.split('@')[0]
                            print(f"    Sender email: {sender_email}, user: {sender_email_user}")
                            sender_public_file = os.path.join(
                                os.path.expanduser('~'), '.qumail', 'keys',
                                f"{sender_email_user}_public_keys.json"
                            )
                            
                            print(f"    Looking for sender key file: {sender_public_file}")
                            if os.path.exists(sender_public_file):
                                print(f"    Found sender key file, loading...")
                                sender_keys = PQCrypto(512).load_keys_from_file(sender_public_file)
                                print(f"    Loaded sender keys: {list(sender_keys.keys())}")
                                
                                decrypted = encryption_manager.decrypt(
                                    ciphertext,
                                    3,
                                    recipient_private_key=user_keys['encryption_private'],
                                    sender_verification_key=sender_keys['signing_public']
                                )
                                print(f"  SUCCESS: Decrypted with Level 3 (auto keys)")
                                return decrypted
                            else:
                                print(f"    Sender key file not found at {sender_public_file}")
                        else:
                            print(f"    No sender_email provided for Level 3 auto decryption")
                    except Exception as e:
                        print(f"  Failed Level 3 auto decryption: {str(e)}")
                        import traceback
                        traceback.print_exc()
                else:
                    print(f"    No encryption_private key in user_keys: {list(user_keys.keys())}")
                
                # Try manual decryption with provided key files
                if recipient_private_key_file and sender_public_key_file:
                    try:
                        crypto = PQCrypto(512)
                        recipient_keys = crypto.load_keys_from_file(recipient_private_key_file)
                        sender_keys = crypto.load_keys_from_file(sender_public_key_file)
                        
                        decrypted = encryption_manager.decrypt(
                            ciphertext,
                            3,
                            recipient_private_key=recipient_keys['encryption_private'],
                            sender_verification_key=sender_keys['signing_public']
                        )
                        print(f"  SUCCESS: Decrypted with Level 3 (manual keys)")
                        return decrypted
                    except Exception as e:
                        print(f"  Failed Level 3 manual decryption: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        
            elif level == 4:
                decrypted = encryption_manager.decrypt(ciphertext, level)
                print(f"  SUCCESS: Decrypted with Level 4 (plaintext)")
                return decrypted
                
        except Exception as e:
            error_msg = str(e)
            print(f"  FAILED Level {level}: {error_msg}")
            last_error = e
            continue
    
    # If all attempts failed
    if last_error:
        raise last_error
    else:
        raise ValueError("Could not decrypt message with any security level")

# Pydantic models
class LoginRequest(BaseModel):
    email: str
    password: str
    imap_server: str
    smtp_server: str
    km_url: str

class SendEmailRequest(BaseModel):
    to: str
    subject: str
    message: str
    security_level: int
    from_email: str
    smtp_server: str
    password: str
    sender_email: Optional[str] = None
    recipient_pqc_key_file: Optional[str] = None

class FetchEmailsRequest(BaseModel):
    email: str
    password: str
    imap_server: str
    folder: str = "INBOX"

class DecryptRequest(BaseModel):
    ciphertext: str
    security_level: int
    sender_email: Optional[str] = None
    recipient_email: Optional[str] = None
    recipient_private_key_file: Optional[str] = None
    sender_public_key_file: Optional[str] = None

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "QuMail Backend API", "status": "running"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/api/login")
async def login(request: LoginRequest):
    """Test email credentials and initialize encryption manager"""
    global encryption_manager, user_keys
    
    try:
        # Test IMAP connection
        mail = imaplib.IMAP4_SSL(request.imap_server)
        mail.login(request.email, request.password)
        mail.logout()
        
        # Initialize encryption manager
        encryption_manager = EncryptionManager(request.km_url)
        
        # Initialize user keys
        username = request.email.split('@')[0]
        keys_dir = os.path.join(os.path.expanduser('~'), '.qumail', 'keys')
        os.makedirs(keys_dir, exist_ok=True)
        
        public_key_file = os.path.join(keys_dir, f"{username}_public_keys.json")
        private_key_file = os.path.join(keys_dir, f"{username}_private_keys.json")
        
        crypto = PQCrypto(512)
        
        if not os.path.exists(private_key_file):
            # Generate new keys
            generate_user_keypair(username, 512, keys_dir)
            print(f"Generated new keys for {username}")
        
        # Load keys
        try:
            public_keys = crypto.load_keys_from_file(public_key_file)
            private_keys = crypto.load_keys_from_file(private_key_file)
            user_keys = {**public_keys, **private_keys}
            print(f"[DEBUG] Loaded user keys: {list(user_keys.keys())}")
        except Exception as e:
            print(f"[DEBUG] Failed to load keys: {e}")
            user_keys = {}
        
        return {
            "success": True,
            "message": "Login successful",
            "user": request.email,
            "keys_initialized": bool(user_keys)
        }
    
    except imaplib.IMAP4.error as e:
        raise HTTPException(
            status_code=401,
            detail=f"IMAP login failed: {str(e)}. Please check your credentials."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Login error: {str(e)}"
        )

@app.post("/api/send-email")
async def send_email(request: SendEmailRequest):
    """Send an encrypted email"""
    global encryption_manager, user_keys
    
    if not encryption_manager:
        raise HTTPException(status_code=400, detail="Not logged in. Please login first.")
    
    try:
        # Encrypt message based on security level
        if request.security_level == 1 or request.security_level == 2:
            encrypted_message = encryption_manager.encrypt(
                request.message,
                request.security_level,
                recipient_email=request.to,
                sender_email=request.from_email
            )
        elif request.security_level == 3:
            # For PQC, we need recipient's public keys
            if not request.recipient_pqc_key_file:
                raise HTTPException(
                    status_code=400,
                    detail="Level 3 encryption requires recipient's public keys file path"
                )
            
            # Load recipient's public keys
            crypto = PQCrypto(512)
            recipient_keys = crypto.load_keys_from_file(request.recipient_pqc_key_file)
            
            # Ensure we have user's private signing key
            if 'signing_private' not in user_keys:
                raise HTTPException(
                    status_code=400,
                    detail="Your signing private key is not available"
                )
            
            encrypted_message = encryption_manager.encrypt(
                request.message, 3,
                recipient_public_key=recipient_keys['encryption_public'],
                recipient_signing_key=recipient_keys['signing_public'],
                sender_signing_private_key=user_keys['signing_private']
            )
        elif request.security_level == 4:
            encrypted_message = encryption_manager.encrypt(request.message, request.security_level)
        else:
            raise HTTPException(status_code=400, detail="Invalid security level")
        
        # Create email
        msg = MIMEMultipart()
        msg['From'] = request.from_email
        msg['To'] = request.to
        msg['Subject'] = request.subject
        msg['X-QuMail-Security-Level'] = str(request.security_level)
        
        msg.attach(MIMEText(encrypted_message, 'plain'))
        
        # Send via SMTP
        with smtplib.SMTP_SSL(request.smtp_server, 465) as server:
            server.login(request.from_email, request.password)
            server.send_message(msg)
        
        return {
            "success": True,
            "message": f"Email sent successfully with Security Level {request.security_level}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

@app.post("/api/fetch-emails")
async def fetch_emails(request: FetchEmailsRequest):
    """Fetch emails from IMAP server"""
    try:
        mail = imaplib.IMAP4_SSL(request.imap_server)
        mail.login(request.email, request.password)
        
        # Select folder
        status, data = mail.select(f'"{request.folder}"' if ' ' in request.folder or '/' in request.folder else request.folder)
        if status != 'OK':
            raise Exception(f"Failed to select folder '{request.folder}'")
        
        # Search for emails
        status, messages = mail.search(None, 'ALL')
        email_ids = messages[0].split()
        
        emails = []
        # Fetch last 20 emails
        for email_id in email_ids[-20:]:
            status, msg_data = mail.fetch(email_id, '(RFC822)')
            
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Decode subject
                    subject = msg['subject']
                    if subject:
                        decoded_subject = decode_header(subject)[0]
                        if isinstance(decoded_subject[0], bytes):
                            subject = decoded_subject[0].decode(decoded_subject[1] or 'utf-8')
                        else:
                            subject = decoded_subject[0]
                    
                    # Get security level
                    security_level = msg.get('X-QuMail-Security-Level', '4')
                    
                    # Get body
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                try:
                                    body = part.get_payload(decode=True).decode()
                                    break
                                except:
                                    pass
                    else:
                        try:
                            body = msg.get_payload(decode=True).decode()
                        except:
                            body = msg.get_payload()
                    
                    emails.append({
                        'id': email_id.decode(),
                        'from': msg['from'],
                        'subject': subject or "(No Subject)",
                        'date': msg['date'],
                        'security_level': security_level,
                        'body': body
                    })
        
        mail.close()
        mail.logout()
        
        return {
            "success": True,
            "emails": emails[::-1],  # Newest first
            "count": len(emails)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch emails: {str(e)}")

@app.post("/api/decrypt")
async def decrypt_message(request: DecryptRequest):
    """Decrypt an encrypted message"""
    global encryption_manager, user_keys
    
    if not encryption_manager:
        raise HTTPException(status_code=400, detail="Not logged in. Please login first.")
    
    try:
        # Debug logging
        print(f"[DEBUG] Decryption request:")
        print(f"  Security Level: {request.security_level}")
        print(f"  Sender Email: {request.sender_email}")
        print(f"  Recipient Email: {request.recipient_email}")
        print(f"  Ciphertext length: {len(request.ciphertext) if request.ciphertext else 0}")
        if request.ciphertext:
            print(f"  Ciphertext preview: {request.ciphertext[:100]}...")
            
        # Try to detect actual format
        actual_format = detect_ciphertext_format(request.ciphertext)
        print(f"  Detected format: {actual_format}")
        
        if actual_format != request.security_level:
            print(f"  WARNING: Detected format ({actual_format}) != requested level ({request.security_level})")

        # Try decryption with automatic fallback
        decrypted = try_decrypt_with_fallback(
            request.ciphertext,
            request.security_level,
            sender_email=request.sender_email,
            recipient_email=request.recipient_email,
            recipient_private_key_file=request.recipient_private_key_file,
            sender_public_key_file=request.sender_public_key_file
        )
        
        return {
            "success": True,
            "decrypted": decrypted
        }
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Decryption failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)
