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
from typing import Optional, List, Dict

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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
        except:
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
        if request.security_level == 1 or request.security_level == 2:
            if not request.sender_email or not request.recipient_email:
                raise HTTPException(
                    status_code=400,
                    detail="sender_email and recipient_email required for Level 1 & 2"
                )
            
            decrypted = encryption_manager.decrypt(
                request.ciphertext,
                request.security_level,
                sender_email=request.sender_email,
                recipient_email=request.recipient_email
            )
        elif request.security_level == 3:
            if not request.recipient_private_key_file or not request.sender_public_key_file:
                # Try automatic decryption with loaded keys
                if 'encryption_private' not in user_keys:
                    raise HTTPException(
                        status_code=400,
                        detail="Recipient private key not available"
                    )
                
                # Try to load sender's public key from standard location
                if request.sender_email:
                    sender_email_user = request.sender_email.split('@')[0]
                    sender_public_file = os.path.join(
                        os.path.expanduser('~'), '.qumail', 'keys',
                        f"{sender_email_user}_public_keys.json"
                    )
                    
                    if os.path.exists(sender_public_file):
                        sender_keys = PQCrypto(512).load_keys_from_file(sender_public_file)
                        decrypted = encryption_manager.decrypt(
                            request.ciphertext,
                            3,
                            recipient_private_key=user_keys['encryption_private'],
                            sender_verification_key=sender_keys['signing_public']
                        )
                    else:
                        raise HTTPException(
                            status_code=400,
                            detail="Sender's public key file not found. Manual decryption required."
                        )
                else:
                    raise HTTPException(
                        status_code=400,
                        detail="recipient_private_key_file and sender_public_key_file required for Level 3"
                    )
            else:
                # Manual decryption with provided key files
                crypto = PQCrypto(512)
                recipient_keys = crypto.load_keys_from_file(request.recipient_private_key_file)
                sender_keys = crypto.load_keys_from_file(request.sender_public_key_file)
                
                decrypted = encryption_manager.decrypt(
                    request.ciphertext,
                    3,
                    recipient_private_key=recipient_keys['encryption_private'],
                    sender_verification_key=sender_keys['signing_public']
                )
        elif request.security_level == 4:
            decrypted = encryption_manager.decrypt(request.ciphertext, request.security_level)
        else:
            raise HTTPException(status_code=400, detail="Invalid security level")
        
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
