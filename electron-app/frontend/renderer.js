// QuMail Electron Renderer Process
let backendUrl = 'http://127.0.0.1:8002';
let currentUser = null;
let currentCredentials = null;
let currentFolder = 'INBOX';
let currentEmails = [];

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  try {
    backendUrl = await window.electron.getBackendUrl();
  } catch (e) {
    console.warn('Using default backend URL');
  }
  
  setupEventListeners();
});

function setupEventListeners() {
  // Login form
  const loginForm = document.getElementById('login-form');
  loginForm.addEventListener('submit', handleLogin);
  
  // Main screen buttons
  document.getElementById('compose-btn').addEventListener('click', showComposeModal);
  document.getElementById('refresh-btn').addEventListener('click', fetchEmails);
  document.getElementById('logout-btn').addEventListener('click', handleLogout);
  
  // Folder navigation
  const folderItems = document.querySelectorAll('.folder-item');
  folderItems.forEach(item => {
    item.addEventListener('click', () => {
      const folder = item.getAttribute('data-folder');
      selectFolder(folder);
    });
  });
  
  // Compose modal
  const composeModal = document.getElementById('compose-modal');
  const composeForm = document.getElementById('compose-form');
  const composeSecurity = document.getElementById('compose-security');
  
  composeForm.addEventListener('submit', handleSendEmail);
  composeSecurity.addEventListener('change', togglePQCKeyField);
  
  // Modal close buttons
  document.querySelectorAll('.modal-close, .modal-cancel').forEach(btn => {
    btn.addEventListener('click', () => {
      closeAllModals();
    });
  });
}

async function handleLogin(e) {
  e.preventDefault();
  
  const formData = new FormData(e.target);
  const credentials = {
    email: formData.get('email'),
    password: formData.get('password'),
    imap_server: formData.get('imap_server'),
    smtp_server: formData.get('smtp_server'),
    km_url: formData.get('km_url')
  };
  
  // Show loading
  const submitBtn = e.target.querySelector('button[type="submit"]');
  const originalText = submitBtn.textContent;
  submitBtn.textContent = 'Logging in...';
  submitBtn.disabled = true;
  
  const errorDiv = document.getElementById('login-error');
  errorDiv.classList.add('hidden');
  
  try {
    const response = await fetch(`${backendUrl}/api/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentials)
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Login failed');
    }
    
    const result = await response.json();
    
    if (result.success) {
      currentUser = result.user;
      currentCredentials = credentials;
      
      // Switch to main screen
      showMainScreen();
      
      // Fetch emails
      await fetchEmails();
    }
  } catch (error) {
    console.error('Login error:', error);
    errorDiv.textContent = error.message;
    errorDiv.classList.remove('hidden');
  } finally {
    submitBtn.textContent = originalText;
    submitBtn.disabled = false;
  }
}

function showMainScreen() {
  document.getElementById('login-screen').classList.remove('active');
  document.getElementById('main-screen').classList.add('active');
  document.getElementById('user-email').textContent = currentUser;
}

function handleLogout() {
  currentUser = null;
  currentCredentials = null;
  currentEmails = [];
  
  // Reset forms
  document.getElementById('login-form').reset();
  document.getElementById('email-list').innerHTML = '';
  
  // Switch to login screen
  document.getElementById('main-screen').classList.remove('active');
  document.getElementById('login-screen').classList.add('active');
}

function selectFolder(folder) {
  currentFolder = folder;
  
  // Update UI
  document.querySelectorAll('.folder-item').forEach(item => {
    item.classList.remove('active');
    if (item.getAttribute('data-folder') === folder) {
      item.classList.add('active');
    }
  });
  
  // Update folder name
  const folderName = folder.replace('[Gmail]/', '').replace('INBOX', 'Inbox');
  document.getElementById('folder-name').textContent = folderName;
  
  // Fetch emails for this folder
  fetchEmails();
}

async function fetchEmails() {
  const loadingIndicator = document.getElementById('loading-indicator');
  const emailList = document.getElementById('email-list');
  const noEmails = document.getElementById('no-emails');
  const statusMessage = document.getElementById('status-message');
  
  loadingIndicator.classList.remove('hidden');
  emailList.innerHTML = '';
  noEmails.classList.add('hidden');
  statusMessage.textContent = 'Fetching emails...';
  
  try {
    const response = await fetch(`${backendUrl}/api/fetch-emails`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: currentCredentials.email,
        password: currentCredentials.password,
        imap_server: currentCredentials.imap_server,
        folder: currentFolder
      })
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch emails');
    }
    
    const result = await response.json();
    currentEmails = result.emails;
    
    if (currentEmails.length === 0) {
      noEmails.classList.remove('hidden');
    } else {
      renderEmails(currentEmails);
    }
    
    statusMessage.textContent = `Loaded ${currentEmails.length} email(s)`;
  } catch (error) {
    console.error('Fetch emails error:', error);
    statusMessage.textContent = 'Error fetching emails';
    alert(`Failed to fetch emails: ${error.message}`);
  } finally {
    loadingIndicator.classList.add('hidden');
  }
}

function renderEmails(emails) {
  const emailList = document.getElementById('email-list');
  emailList.innerHTML = '';
  
  emails.forEach((email, index) => {
    const li = document.createElement('li');
    li.className = 'email-item';
    li.onclick = () => viewEmail(index);
    
    const securityLevel = email.security_level || '4';
    const securityLabel = getSecurityLabel(securityLevel);
    
    li.innerHTML = `
      <div class="email-item-header">
        <span class="email-from">${escapeHtml(email.from)}</span>
        <span class="email-date">${escapeHtml(email.date)}</span>
      </div>
      <div class="email-subject">${escapeHtml(email.subject)}</div>
      <span class="security-badge security-level-${securityLevel}">${securityLabel}</span>
    `;
    
    emailList.appendChild(li);
  });
}

function getSecurityLabel(level) {
  const labels = {
    '1': 'Level 1: OTP',
    '2': 'Level 2: AES',
    '3': 'Level 3: PQC',
    '4': 'Level 4: None'
  };
  return labels[level] || 'Unknown';
}

async function viewEmail(index) {
  const email = currentEmails[index];
  const modal = document.getElementById('view-modal');
  
  document.getElementById('view-from').textContent = email.from;
  document.getElementById('view-subject').textContent = email.subject;
  document.getElementById('view-date').textContent = email.date;
  
  const securityBadge = document.getElementById('view-security');
  const securityLevel = email.security_level || '4';
  securityBadge.textContent = getSecurityLabel(securityLevel);
  securityBadge.className = `security-badge security-level-${securityLevel}`;
  
  // Try to decrypt the email
  let body = email.body;
  
  if (securityLevel !== '4') {
    try {
      // Extract sender email
      const senderEmail = email.from.match(/<(.+)>/)?.[1] || email.from;
      
      const decryptResponse = await fetch(`${backendUrl}/api/decrypt`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ciphertext: email.body,
          security_level: parseInt(securityLevel),
          sender_email: senderEmail,
          recipient_email: currentCredentials.email
        })
      });
      
      if (decryptResponse.ok) {
        const decryptResult = await decryptResponse.json();
        body = `[DECRYPTED - ${getSecurityLabel(securityLevel)}]\n\n${decryptResult.decrypted}`;
      } else {
        body = `[ENCRYPTED - ${getSecurityLabel(securityLevel)}]\n\nCould not automatically decrypt. ${body.substring(0, 100)}...`;
      }
    } catch (error) {
      console.error('Decryption error:', error);
      body = `[DECRYPTION FAILED: ${error.message}]\n\n${body}`;
    }
  }
  
  document.getElementById('view-body').textContent = body;
  modal.classList.remove('hidden');
}

function showComposeModal() {
  document.getElementById('compose-modal').classList.remove('hidden');
  document.getElementById('compose-form').reset();
  document.getElementById('compose-error').classList.add('hidden');
  document.getElementById('pqc-key-group').classList.add('hidden');
}

function togglePQCKeyField() {
  const securityLevel = document.getElementById('compose-security').value;
  const pqcKeyGroup = document.getElementById('pqc-key-group');
  
  if (securityLevel === '3') {
    pqcKeyGroup.classList.remove('hidden');
  } else {
    pqcKeyGroup.classList.add('hidden');
  }
}

async function handleSendEmail(e) {
  e.preventDefault();
  
  const formData = new FormData(e.target);
  const to = document.getElementById('compose-to').value;
  const subject = document.getElementById('compose-subject').value;
  const message = document.getElementById('compose-message').value;
  const security_level = parseInt(document.getElementById('compose-security').value);
  const pqc_key = document.getElementById('compose-pqc-key').value;
  
  const submitBtn = e.target.querySelector('button[type="submit"]');
  const originalText = submitBtn.textContent;
  submitBtn.textContent = 'Sending...';
  submitBtn.disabled = true;
  
  const errorDiv = document.getElementById('compose-error');
  errorDiv.classList.add('hidden');
  
  try {
    const requestBody = {
      to,
      subject,
      message,
      security_level,
      from_email: currentCredentials.email,
      smtp_server: currentCredentials.smtp_server,
      password: currentCredentials.password,
      sender_email: currentCredentials.email
    };
    
    if (security_level === 3 && pqc_key) {
      requestBody.recipient_pqc_key_file = pqc_key;
    }
    
    const response = await fetch(`${backendUrl}/api/send-email`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(requestBody)
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to send email');
    }
    
    const result = await response.json();
    
    alert(result.message);
    closeAllModals();
    
    // Refresh email list
    await fetchEmails();
  } catch (error) {
    console.error('Send email error:', error);
    errorDiv.textContent = error.message;
    errorDiv.classList.remove('hidden');
  } finally {
    submitBtn.textContent = originalText;
    submitBtn.disabled = false;
  }
}

function closeAllModals() {
  document.querySelectorAll('.modal').forEach(modal => {
    modal.classList.add('hidden');
  });
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}
