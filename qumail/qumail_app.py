"""
QuMail - Quantum Secure Email Client Application
Desktop GUI Application using PyQt6

Author: QuMail MVP Team
Date: 2025-10-15
Version: 1.0.0
"""

import sys
import os
import imaplib
import smtplib
import email
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from datetime import datetime
import json
import base64

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QComboBox, QListWidget,
    QMessageBox, QDialog, QFormLayout, QTabWidget, QGroupBox, QListWidgetItem
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

# Add parent directory to path to import encryption_manager
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from qumail.encryption_manager import EncryptionManager, generate_user_keypair
from pqcrypt_module.pqcrypto import PQCrypto


class LoginWindow(QDialog):
    """Login window for email and KM server credentials."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QuMail - Login")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        self.email = None
        self.password = None
        self.km_url = None
        self.imap_server = None
        self.smtp_server = None
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("QuMail Login")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Quantum Secure Email Client")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Email Configuration
        email_group = QGroupBox("Email Configuration")
        email_layout = QFormLayout()
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("your.email@gmail.com")
        email_layout.addRow("Email Address:", self.email_input)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("App Password (not regular password)")
        email_layout.addRow("App Password:", self.password_input)
        
        self.imap_input = QLineEdit()
        self.imap_input.setText("imap.gmail.com")
        email_layout.addRow("IMAP Server:", self.imap_input)
        
        self.smtp_input = QLineEdit()
        self.smtp_input.setText("smtp.gmail.com")
        email_layout.addRow("SMTP Server:", self.smtp_input)
        
        email_group.setLayout(email_layout)
        layout.addWidget(email_group)
        
        # Key Manager Configuration
        km_group = QGroupBox("Key Manager Configuration")
        km_layout = QFormLayout()
        
        self.km_url_input = QLineEdit()
        self.km_url_input.setText("http://localhost:8001")
        km_layout.addRow("KM Server URL:", self.km_url_input)
        
        km_group.setLayout(km_layout)
        layout.addWidget(km_group)
        
        # Instructions
        instructions = QLabel(
            "Note: For Gmail, use an App Password (not your regular password).\n"
            "Generate one at: https://myaccount.google.com/apppasswords"
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(instructions)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)
        login_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(login_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def handle_login(self):
        """Validate and store credentials."""
        self.email = self.email_input.text().strip()
        self.password = self.password_input.text().strip()
        self.km_url = self.km_url_input.text().strip()
        self.imap_server = self.imap_input.text().strip()
        self.smtp_server = self.smtp_input.text().strip()
        
        if not all([self.email, self.password, self.km_url, self.imap_server, self.smtp_server]):
            QMessageBox.warning(self, "Error", "All fields are required!")
            return
        
        # Test IMAP connection with better error handling
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email, self.password)
            mail.logout()
            self.accept()
        except imaplib.IMAP4.error as e:
            # Handle IMAP authentication errors specifically
            error_msg = str(e).lower()
            if 'authentication failed' in error_msg or 'invalid credentials' in error_msg:
                QMessageBox.critical(
                    self, "Login Failed",
                    f"Authentication failed. Please check your credentials.\n\n"
                    f"For Gmail users:\n"
                    f"• You must use an App Password, not your regular password\n"
                    f"• Enable 2-Factor Authentication first\n"
                    f"• Generate App Password at: https://myaccount.google.com/apppasswords\n\n"
                    f"Error details: {str(e)}"
                )
            else:
                QMessageBox.critical(
                    self, "Login Failed",
                    f"Failed to connect to email server:\n{str(e)}\n\n"
                    f"For Gmail, ensure you're using an App Password."
                )
        except socket.gaierror as e:
            # Handle network/DNS errors
            QMessageBox.critical(
                self, "Connection Error",
                f"Cannot connect to server '{self.imap_server}'.\n\n"
                f"Please check:\n"
                f"• Your internet connection\n"
                f"• The IMAP server address is correct\n\n"
                f"Error: {str(e)}"
            )
        except socket.timeout:
            QMessageBox.critical(
                self, "Connection Timeout",
                f"Connection to '{self.imap_server}' timed out.\n\n"
                f"Please check your internet connection and try again."
            )
        except Exception as e:
            # Catch any other unexpected errors
            QMessageBox.critical(
                self, "Login Error",
                f"An unexpected error occurred:\n{str(e)}\n\n"
                f"Error type: {type(e).__name__}\n\n"
                f"For Gmail, ensure you're using an App Password."
            )


class DecryptPQCDialog(QDialog):
    """Dialog for manually decrypting Level 3 (PQC) messages."""
    
    def __init__(self, parent, encrypted_message):
        super().__init__(parent)
        self.setWindowTitle("Decrypt PQC Message")
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        
        self.encrypted_message = encrypted_message
        self.decrypted_text = None
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Decrypt Level 3 (PQC) Message")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)
        
        instructions = QLabel(
            "To decrypt this message, you need:\n"
            "1. Your (recipient's) private keys JSON file\n"
            "2. The sender's public keys JSON file"
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        layout.addSpacing(10)
        
        # Form fields
        form_layout = QFormLayout()
        
        # Recipient private key field
        recipient_key_layout = QHBoxLayout()
        self.recipient_key_input = QLineEdit()
        self.recipient_key_input.setPlaceholderText("Path to your private keys JSON file")
        recipient_key_layout.addWidget(self.recipient_key_input)
        
        recipient_browse = QPushButton("Browse...")
        recipient_browse.clicked.connect(lambda: self.browse_key_file(self.recipient_key_input, "Select Your Private Keys File"))
        recipient_key_layout.addWidget(recipient_browse)
        
        form_layout.addRow("Your Private Keys:", recipient_key_layout)
        
        # Sender public key field
        sender_key_layout = QHBoxLayout()
        self.sender_key_input = QLineEdit()
        self.sender_key_input.setPlaceholderText("Path to sender's public keys JSON file")
        sender_key_layout.addWidget(self.sender_key_input)
        
        sender_browse = QPushButton("Browse...")
        sender_browse.clicked.connect(lambda: self.browse_key_file(self.sender_key_input, "Select Sender's Public Keys File"))
        sender_key_layout.addWidget(sender_browse)
        
        form_layout.addRow("Sender's Public Keys:", sender_key_layout)
        
        layout.addLayout(form_layout)
        
        # Result area
        layout.addWidget(QLabel("Decrypted Message:"))
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("Decrypted message will appear here...")
        layout.addWidget(self.result_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        decrypt_btn = QPushButton("Decrypt")
        decrypt_btn.clicked.connect(self.decrypt_message)
        decrypt_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(close_btn)
        button_layout.addWidget(decrypt_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def browse_key_file(self, line_edit, title):
        """Browse for a key file."""
        from PyQt6.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getOpenFileName(
            self,
            title,
            os.path.expanduser("~"),
            "JSON Files (*.json);;All Files (*)"
        )
        if filename:
            line_edit.setText(filename)
    
    def decrypt_message(self):
        """Decrypt the PQC message."""
        recipient_key_file = self.recipient_key_input.text().strip()
        sender_key_file = self.sender_key_input.text().strip()
        
        if not recipient_key_file or not sender_key_file:
            QMessageBox.warning(self, "Missing Keys", "Please provide both key files!")
            return
        
        if not os.path.exists(recipient_key_file):
            QMessageBox.warning(self, "File Not Found", f"Recipient key file not found:\n{recipient_key_file}")
            return
        
        if not os.path.exists(sender_key_file):
            QMessageBox.warning(self, "File Not Found", f"Sender key file not found:\n{sender_key_file}")
            return
        
        try:
            # Load keys
            crypto = PQCrypto(512)
            recipient_keys = crypto.load_keys_from_file(recipient_key_file)
            sender_keys = crypto.load_keys_from_file(sender_key_file)
            
            # Ensure we have the required keys
            if 'encryption_private' not in recipient_keys:
                QMessageBox.warning(
                    self, "Invalid Key File",
                    "The recipient key file does not contain a private encryption key.\n"
                    "Make sure you selected your PRIVATE keys file."
                )
                return
            
            if 'signing_public' not in sender_keys:
                QMessageBox.warning(
                    self, "Invalid Key File",
                    "The sender key file does not contain a public signing key.\n"
                    "Make sure you selected the sender's PUBLIC keys file."
                )
                return
            
            # Decrypt using EncryptionManager
            em = EncryptionManager()
            decrypted_text = em.decrypt(
                self.encrypted_message,
                3,
                recipient_private_key=recipient_keys['encryption_private'],
                sender_verification_key=sender_keys['signing_public']
            )
            
            self.decrypted_text = decrypted_text
            self.result_text.setPlainText(decrypted_text)
            
            QMessageBox.information(
                self, "Success",
                "Message decrypted and signature verified successfully!"
            )
            
        except Exception as e:
            QMessageBox.critical(
                self, "Decryption Failed",
                f"Failed to decrypt message:\n{str(e)}\n\n"
                f"Make sure you have the correct keys and the message is a valid Level 3 encrypted message."
            )


class ComposeWindow(QDialog):
    """Compose new email window."""
    
    def __init__(self, parent, email_credentials, encryption_manager, user_keys):
        super().__init__(parent)
        self.setWindowTitle("Compose Email")
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)
        
        self.email_credentials = email_credentials
        self.encryption_manager = encryption_manager
        self.user_keys = user_keys
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Compose New Email")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Form fields
        form_layout = QFormLayout()
        
        self.to_input = QLineEdit()
        self.to_input.setPlaceholderText("recipient@example.com")
        form_layout.addRow("To:", self.to_input)
        
        self.subject_input = QLineEdit()
        self.subject_input.setPlaceholderText("Email subject")
        form_layout.addRow("Subject:", self.subject_input)
        
        # Security level dropdown
        self.security_combo = QComboBox()
        self.security_combo.addItems([
            "Level 1: Quantum Secure (OTP)",
            "Level 2: Quantum-aided AES",
            "Level 3: Post-Quantum Crypto (PQC)",
            "Level 4: No Security"
        ])
        self.security_combo.setCurrentIndex(3)  # Default to Level 4
        self.security_combo.currentIndexChanged.connect(self.on_security_level_changed)
        form_layout.addRow("Security Level:", self.security_combo)
        
        # PQC recipient public key field (hidden by default)
        self.pqc_key_layout = QHBoxLayout()
        self.pqc_key_input = QLineEdit()
        self.pqc_key_input.setPlaceholderText("Path to recipient's public keys JSON file")
        self.pqc_key_layout.addWidget(self.pqc_key_input)
        
        self.pqc_key_browse = QPushButton("Browse...")
        self.pqc_key_browse.clicked.connect(self.browse_pqc_key)
        self.pqc_key_layout.addWidget(self.pqc_key_browse)
        
        self.pqc_key_label = QLabel("Recipient PQC Public Key:")
        form_layout.addRow(self.pqc_key_label, self.pqc_key_layout)
        self.pqc_key_label.hide()
        self.pqc_key_input.hide()
        self.pqc_key_browse.hide()
        
        layout.addLayout(form_layout)
        
        # Message body
        layout.addWidget(QLabel("Message:"))
        self.message_body = QTextEdit()
        self.message_body.setPlaceholderText("Type your message here...")
        layout.addWidget(self.message_body)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        send_btn = QPushButton("Send")
        send_btn.clicked.connect(self.send_email)
        send_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(send_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def on_security_level_changed(self, index):
        """Show/hide PQC key field based on security level."""
        if index == 2:  # Level 3
            self.pqc_key_label.show()
            self.pqc_key_input.show()
            self.pqc_key_browse.show()
        else:
            self.pqc_key_label.hide()
            self.pqc_key_input.hide()
            self.pqc_key_browse.hide()
    
    def browse_pqc_key(self):
        """Browse for recipient's public key file."""
        from PyQt6.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select Recipient's Public Keys File",
            os.path.expanduser("~"),
            "JSON Files (*.json);;All Files (*)"
        )
        if filename:
            self.pqc_key_input.setText(filename)
    
    def send_email(self):
        """Send email with selected security level."""
        to_email = self.to_input.text().strip()
        subject = self.subject_input.text().strip()
        message = self.message_body.toPlainText().strip()
        security_level = self.security_combo.currentIndex() + 1
        
        if not all([to_email, subject, message]):
            QMessageBox.warning(self, "Error", "All fields are required!")
            return
        
        try:
            # Encrypt message based on security level
            if security_level == 1 or security_level == 2:
                encrypted_message = self.encryption_manager.encrypt(
                    message,
                    security_level,
                    recipient_email=to_email,
                    sender_email=self.email_credentials['email']
                )
            elif security_level == 3:
                # For PQC, we need recipient's public keys
                pqc_key_file = self.pqc_key_input.text().strip()
                if not pqc_key_file:
                    QMessageBox.warning(
                        self, "PQC Keys Required",
                        "Level 3 encryption requires recipient's public keys.\n\n"
                        "Please provide the path to recipient's public keys JSON file.\n"
                        "You can generate keys using:\n"
                        "  python pqc_toolkit.py generate <username>"
                    )
                    return
                
                # Load recipient's public keys
                from pqcrypt_module.pqcrypto import PQCrypto
                crypto = PQCrypto(512)
                recipient_keys = crypto.load_keys_from_file(pqc_key_file)
                
                # Ensure we have user's private signing key
                if 'signing_private' not in self.user_keys:
                    QMessageBox.warning(
                        self, "Missing Keys",
                        "Your signing private key is not available.\n"
                        "Please ensure you have generated your keypair."
                    )
                    return
                
                encrypted_message = self.encryption_manager.encrypt(
                    message, 3,
                    recipient_public_key=recipient_keys['encryption_public'],
                    recipient_signing_key=recipient_keys['signing_public'],
                    sender_signing_private_key=self.user_keys['signing_private']
                )
            elif security_level == 4:
                encrypted_message = self.encryption_manager.encrypt(message, security_level)
            
            # Create email
            msg = MIMEMultipart()
            msg['From'] = self.email_credentials['email']
            msg['To'] = to_email
            msg['Subject'] = subject
            msg['X-QuMail-Security-Level'] = str(security_level)
            
            msg.attach(MIMEText(encrypted_message, 'plain'))
            
            # Send via SMTP
            with smtplib.SMTP_SSL(self.email_credentials['smtp_server'], 465) as server:
                server.login(self.email_credentials['email'], self.email_credentials['password'])
                server.send_message(msg)
            
            QMessageBox.information(
                self, "Success",
                f"Email sent successfully with Security Level {security_level}!"
            )
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to send email:\n{str(e)}"
            )


class EmailFetchThread(QThread):
    """Background thread for fetching emails."""
    
    emails_fetched = pyqtSignal(list)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, email_credentials, folder='inbox'):
        super().__init__()
        self.email_credentials = email_credentials
        self.folder = folder
    
    def detect_security_level(self, body):
        """Detect security level from message body."""
        try:
            # Try to detect if it's a QuMail encrypted message
            if body and body.strip():
                # Check if it looks like base64
                import re
                if re.match(r'^[A-Za-z0-9+/]+=*$', body.strip()):
                    try:
                        # Try to decode and parse as JSON
                        decoded = base64.b64decode(body.strip().encode('ascii')).decode('utf-8')
                        data = json.loads(decoded)
                        if 'level' in data and 'version' in data:
                            return str(data['level'])
                    except:
                        pass
        except:
            pass
        return None
    
    def run(self):
        """Fetch emails from IMAP server."""
        try:
            mail = imaplib.IMAP4_SSL(self.email_credentials['imap_server'])
            mail.login(self.email_credentials['email'], self.email_credentials['password'])
            
            # Select folder - handle special characters properly
            # Gmail folders need to be quoted if they contain spaces or special chars
            status, data = mail.select(f'"{self.folder}"' if ' ' in self.folder or '/' in self.folder else self.folder)
            if status != 'OK':
                raise Exception(f"Failed to select folder '{self.folder}': {data}")
            
            # Search for recent emails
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
                        
                        # Get security level from header or detect from body
                        security_level = msg.get('X-QuMail-Security-Level')
                        if not security_level or security_level == 'Unknown':
                            # Try to detect from message body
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
                            
                            detected_level = self.detect_security_level(body)
                            if detected_level:
                                security_level = detected_level
                            else:
                                security_level = '4'  # Default to Level 4 for non-QuMail
                        
                        emails.append({
                            'id': email_id.decode(),
                            'from': msg['from'],
                            'subject': subject or "(No Subject)",
                            'date': msg['date'],
                            'security_level': security_level,
                            'message': msg
                        })
            
            mail.close()
            mail.logout()
            
            self.emails_fetched.emit(emails[::-1])  # Reverse to show newest first
            
        except Exception as e:
            self.error_occurred.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, email_credentials, km_url):
        super().__init__()
        self.setWindowTitle("QuMail - Quantum Secure Email Client")
        self.setMinimumSize(900, 600)
        
        self.email_credentials = email_credentials
        self.encryption_manager = EncryptionManager(km_url)
        
        # Generate or load user keys
        self.user_keys = self.init_user_keys()
        
        self.emails = []
        
        self.init_ui()
        self.fetch_emails()
    
    def init_user_keys(self):
        """Initialize user PQC keys."""
        username = self.email_credentials['email'].split('@')[0]
        keys_dir = os.path.join(os.path.expanduser('~'), '.qumail', 'keys')
        os.makedirs(keys_dir, exist_ok=True)
        
        public_key_file = os.path.join(keys_dir, f"{username}_public_keys.json")
        private_key_file = os.path.join(keys_dir, f"{username}_private_keys.json")
        
        crypto = PQCrypto(512)
        
        if not os.path.exists(private_key_file):
            # Generate new keys
            key_files = generate_user_keypair(username, 512, keys_dir)
            print(f"Generated new keys for {username}")
        
        # Load keys
        try:
            public_keys = crypto.load_keys_from_file(public_key_file)
            private_keys = crypto.load_keys_from_file(private_key_file)
            return {**public_keys, **private_keys}
        except:
            return {}
    
    def init_ui(self):
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout()  # Changed to horizontal to add sidebar
        
        # Left sidebar for folders
        sidebar_layout = QVBoxLayout()
        sidebar_label = QLabel("Folders")
        sidebar_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        sidebar_layout.addWidget(sidebar_label)
        
        self.folder_list = QListWidget()
        self.folder_list.setMaximumWidth(200)
        folders = ["INBOX", "[Gmail]/Sent Mail", "[Gmail]/Drafts", "[Gmail]/Trash", "[Gmail]/All Mail"]
        for folder in folders:
            self.folder_list.addItem(folder)
        self.folder_list.setCurrentRow(0)
        self.folder_list.currentItemChanged.connect(self.on_folder_changed)
        sidebar_layout.addWidget(self.folder_list)
        
        layout.addLayout(sidebar_layout)
        
        # Main content area
        main_layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("QuMail")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        user_label = QLabel(f"Logged in as: {self.email_credentials['email']}")
        header_layout.addWidget(user_label)
        
        main_layout.addLayout(header_layout)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        
        compose_btn = QPushButton("Compose")
        compose_btn.clicked.connect(self.open_compose_window)
        compose_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 8px 20px;")
        toolbar_layout.addWidget(compose_btn)
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.fetch_emails)
        toolbar_layout.addWidget(refresh_btn)
        
        toolbar_layout.addStretch()
        
        main_layout.addLayout(toolbar_layout)
        
        # Email list
        self.list_label = QLabel("Inbox")
        self.list_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        main_layout.addWidget(self.list_label)
        
        self.email_list = QListWidget()
        self.email_list.itemDoubleClicked.connect(self.view_email)
        main_layout.addWidget(self.email_list)
        
        # Status bar
        self.status_label = QLabel("Ready")
        main_layout.addWidget(self.status_label)
        
        layout.addLayout(main_layout)
        central_widget.setLayout(layout)
        
        # Store current folder
        self.current_folder = "INBOX"
    
    def on_folder_changed(self, current, previous):
        """Handle folder selection change."""
        if current:
            folder = current.text()
            self.current_folder = folder
            self.list_label.setText(folder)
            self.fetch_emails()
    
    def fetch_emails(self):
        """Fetch emails in background thread."""
        self.status_label.setText("Fetching emails...")
        self.fetch_thread = EmailFetchThread(self.email_credentials, self.current_folder)
        self.fetch_thread.emails_fetched.connect(self.display_emails)
        self.fetch_thread.error_occurred.connect(self.show_fetch_error)
        self.fetch_thread.start()
    
    def display_emails(self, emails):
        """Display fetched emails in list."""
        self.emails = emails
        self.email_list.clear()
        
        for email_data in emails:
            subject = email_data['subject']
            sender = email_data['from']
            security = email_data['security_level']
            
            item_text = f"[Level {security}] {subject} - From: {sender}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, email_data)
            self.email_list.addItem(item)
        
        self.status_label.setText(f"Loaded {len(emails)} emails")
    
    def show_fetch_error(self, error_msg):
        """Show error when fetching fails."""
        self.status_label.setText("Error fetching emails")
        QMessageBox.critical(self, "Error", f"Failed to fetch emails:\n{error_msg}")
    
    def open_compose_window(self):
        """Open compose email dialog."""
        dialog = ComposeWindow(self, self.email_credentials, self.encryption_manager, self.user_keys)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.fetch_emails()
    
    def view_email(self, item):
        """View selected email details."""
        email_data = item.data(Qt.ItemDataRole.UserRole)
        
        # Get email body
        msg = email_data['message']
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                    except:
                        body = part.get_payload()
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                body = msg.get_payload()
        
        # Try to decrypt if it's encrypted
        security_level = email_data['security_level']
        decrypted = False
        
        if security_level != 'Unknown' and security_level != '4':
            try:
                level = int(security_level)
                sender_email = email_data['from'].split('<')[-1].split('>')[0]
                
                if level == 1 or level == 2:
                    decrypted_body = self.encryption_manager.decrypt(
                        body,
                        level,
                        sender_email=sender_email,
                        recipient_email=self.email_credentials['email']
                    )
                    body = f"[DECRYPTED - Level {level}]\n\n{decrypted_body}"
                    decrypted = True
                elif level == 3:
                    # For Level 3, try automatic decryption if keys are available
                    try:
                        sender_email_user = sender_email.split('@')[0]
                        sender_public_file = os.path.join(
                            os.path.expanduser('~'), '.qumail', 'keys', 
                            f"{sender_email_user}_public_keys.json"
                        )
                        
                        if os.path.exists(sender_public_file) and 'encryption_private' in self.user_keys:
                            sender_keys = PQCrypto(512).load_keys_from_file(sender_public_file)
                            decrypted_body = self.encryption_manager.decrypt(
                                body,
                                3,
                                recipient_private_key=self.user_keys['encryption_private'],
                                sender_verification_key=sender_keys['signing_public']
                            )
                            body = f"[DECRYPTED - Level 3 (PQC)]\n\n{decrypted_body}"
                            decrypted = True
                        else:
                            body = f"[ENCRYPTED - Level 3 (PQC)]\n\nThis message is encrypted with Post-Quantum Cryptography.\nClick 'Decrypt PQC' to decrypt manually.\n\n{body[:100]}..."
                    except:
                        body = f"[ENCRYPTED - Level 3 (PQC)]\n\nThis message is encrypted with Post-Quantum Cryptography.\nClick 'Decrypt PQC' to decrypt manually.\n\n{body[:100]}..."
                elif level == 4:
                    decrypted_body = self.encryption_manager.decrypt(body, level)
                    body = f"[PLAINTEXT]\n\n{decrypted_body}"
                    decrypted = True
            except Exception as e:
                body = f"[DECRYPTION FAILED: {str(e)}]\n\n{body}"
        
        # Create custom message box with decrypt button for Level 3
        if security_level == '3' and not decrypted:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Email Details")
            msg_box.setText(f"From: {email_data['from']}\n"
                           f"Subject: {email_data['subject']}\n"
                           f"Date: {email_data['date']}\n"
                           f"Security Level: {security_level} (PQC)\n\n"
                           f"Message:\n{body}")
            msg_box.setDetailedText(body)
            
            # Add custom decrypt button
            decrypt_btn = msg_box.addButton("Decrypt PQC", QMessageBox.ButtonRole.ActionRole)
            msg_box.addButton(QMessageBox.StandardButton.Close)
            
            msg_box.exec()
            
            # Check if decrypt button was clicked
            if msg_box.clickedButton() == decrypt_btn:
                self.open_pqc_decrypt_dialog(email_data, body)
        else:
            # Show regular message box
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Email Details")
            msg_box.setText(f"From: {email_data['from']}\n"
                           f"Subject: {email_data['subject']}\n"
                           f"Date: {email_data['date']}\n"
                           f"Security Level: {security_level}\n\n"
                           f"Message:\n{body}")
            msg_box.setDetailedText(body)
            msg_box.exec()
    
    def open_pqc_decrypt_dialog(self, email_data, encrypted_body):
        """Open the PQC decryption dialog."""
        # Get email body again (raw)
        msg = email_data['message']
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                    except:
                        body = part.get_payload()
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                body = msg.get_payload()
        
        dialog = DecryptPQCDialog(self, body)
        dialog.exec()


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Show login dialog
    login = LoginWindow()
    if login.exec() == QDialog.DialogCode.Accepted:
        email_credentials = {
            'email': login.email,
            'password': login.password,
            'imap_server': login.imap_server,
            'smtp_server': login.smtp_server
        }
        
        # Show main window
        main_window = MainWindow(email_credentials, login.km_url)
        main_window.show()
        
        sys.exit(app.exec())
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
