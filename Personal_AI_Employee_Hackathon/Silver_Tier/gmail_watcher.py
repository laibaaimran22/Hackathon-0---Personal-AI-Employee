"""
Setup: Place credentials.json here. Run once to auth.
"""

import os
import time
import pickle
from pathlib import Path
import imaplib
import email
from email.header import decode_header
import google.auth
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
import shutil


# Define the required scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
SHARED_DIR = PROJECT_DIR / "Shared"
REPO_ROOT = PROJECT_DIR.parent

def _load_env_files():
    candidates = [
        BASE_DIR / ".env",
        PROJECT_DIR / "Shared" / ".env",
        PROJECT_DIR / "Gold_Tier" / ".env",
        PROJECT_DIR / ".env",
        REPO_ROOT / ".env",
    ]
    for env_path in candidates:
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            key = key.strip()
            value = value.strip()
            if not key:
                continue
            if value and ((value[0] == value[-1]) and value[0] in ("'", '"')):
                value = value[1:-1]
            os.environ.setdefault(key, value)


_load_env_files()


def _first_existing_path(candidates):
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None

def _credentials_from_env():
    client_id = os.getenv("GMAIL_CLIENT_ID")
    client_secret = os.getenv("GMAIL_CLIENT_SECRET")
    refresh_token = os.getenv("GMAIL_REFRESH_TOKEN")
    if not (client_id and client_secret and refresh_token):
        return None
    return Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )

def _decode_header_value(raw):
    if not raw:
        return ""
    parts = decode_header(raw)
    decoded = []
    for value, enc in parts:
        if isinstance(value, bytes):
            decoded.append(value.decode(enc or "utf-8", errors="ignore"))
        else:
            decoded.append(value)
    return "".join(decoded)


def authenticate_imap():
    user = os.getenv("GMAIL_USER")
    app_password = os.getenv("GMAIL_APP_PASSWORD") or os.getenv("GMAIL_PASSWORD")
    if not (user and app_password):
        raise RuntimeError("IMAP auth unavailable. Set GMAIL_USER and GMAIL_APP_PASSWORD.")
    client = imaplib.IMAP4_SSL("imap.gmail.com")
    client.login(user, app_password)
    return client


def get_unread_emails_imap(client):
    client.select("INBOX")
    status, data = client.search(None, "UNSEEN")
    if status != "OK" or not data or not data[0]:
        return []

    emails = []
    for num in data[0].split():
        status, msg_data = client.fetch(num, "(RFC822)")
        if status != "OK" or not msg_data:
            continue
        raw = msg_data[0][1]
        msg = email.message_from_bytes(raw)

        subject = _decode_header_value(msg.get("Subject", ""))
        sender = _decode_header_value(msg.get("From", ""))
        snippet = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                disp = str(part.get("Content-Disposition") or "")
                if ctype == "text/plain" and "attachment" not in disp:
                    payload = part.get_payload(decode=True) or b""
                    snippet = payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
                    break
        else:
            payload = msg.get_payload(decode=True) or b""
            snippet = payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")

        emails.append({
            "subject": subject,
            "sender": sender,
            "body_snippet": snippet[:500],
            "id": num.decode("utf-8", errors="ignore"),
            "_imap_num": num,
        })
    return emails


def mark_as_read_imap(client, imap_num):
    client.store(imap_num, "+FLAGS", "\\Seen")


def authenticate_gmail():
    """Authenticate and return the Gmail service object."""
    creds = None

    token_candidates = [
        BASE_DIR / "token.json",
        SHARED_DIR / "token.json",
        REPO_ROOT / "token.json",
        Path.cwd() / "token.json",
    ]
    credentials_candidates = [
        BASE_DIR / "credentials.json",
        SHARED_DIR / "credentials.json",
        REPO_ROOT / "credentials.json",
        Path.cwd() / "credentials.json",
    ]

    token_path = _first_existing_path(token_candidates)
    credentials_path = _first_existing_path(credentials_candidates)

    # Token file stores the user's access and refresh tokens
    if token_path:
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    allow_interactive = os.getenv("GMAIL_ALLOW_INTERACTIVE_AUTH", "0").strip() == "1"

    # If there are no (valid) credentials available, refresh or use non-interactive env creds first.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                creds = None

        if not creds or not creds.valid:
            creds = _credentials_from_env()
            if creds:
                creds.refresh(Request())

        if (not creds or not creds.valid) and allow_interactive:
            if not credentials_path:
                raise FileNotFoundError(
                    "credentials.json not found. Checked Silver_Tier, Shared, and current directory."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
            creds = flow.run_local_server(port=0)

        if not creds or not creds.valid:
            raise RuntimeError(
                "Gmail auth unavailable. Provide valid token.json or env vars "
                "(GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, GMAIL_REFRESH_TOKEN). "
                "Interactive auth is disabled by default."
            )

        # Save the credentials for the next run
        write_token_path = SHARED_DIR / "token.json"
        write_token_path.parent.mkdir(exist_ok=True)
        with open(write_token_path, 'w', encoding='utf-8') as token:
            token.write(creds.to_json())
    
    # Build the Gmail service
    service = build('gmail', 'v1', credentials=creds)
    return service

def get_unread_emails(service):
    """Get unread emails from the inbox."""
    try:
        # Query for unread emails
        results = service.users().messages().list(
            userId='me',
            q='is:unread'
        ).execute()
        
        messages = results.get('messages', [])
        return messages
    except Exception as error:
        print(f'An error occurred: {error}')
        return []

def get_email_details(service, msg_id):
    """Get details of a specific email."""
    try:
        message = service.users().messages().get(userId='me', id=msg_id).execute()
        
        # Extract headers
        headers = message['payload']['headers']
        subject = ''
        sender = ''
        
        for header in headers:
            if header['name'] == 'Subject':
                subject = header['value']
            elif header['name'] == 'From':
                sender = header['value']
        
        # Extract body snippet
        snippet = message.get('snippet', '')
        
        return {
            'subject': subject,
            'sender': sender,
            'body_snippet': snippet,
            'id': msg_id
        }
    except Exception as error:
        print(f'An error occurred while getting email details: {error}')
        return None

def create_markdown_file(email_data):
    """Create a markdown file in the needs_action folder for the email."""
    needs_action_path = BASE_DIR / 'needs_action'
    needs_action_path.mkdir(exist_ok=True)
    
    # Sanitize filename
    filename = f"email_{email_data['id']}.md"
    filepath = needs_action_path / filename
    
    # Create markdown content
    markdown_content = f"""# Email from {email_data['sender']}

## Subject
{email_data['subject']}

## Body Snippet
{email_data['body_snippet']}

## Metadata
- Email ID: {email_data['id']}
- Status: unread
- Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    # Write the markdown file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    print(f"Created markdown file for email: {email_data['subject']}")

def mark_as_read(service, msg_id):
    """Mark an email as read."""
    try:
        # Modify the message to remove the UNREAD label
        service.users().messages().modify(
            userId='me',
            id=msg_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
        print(f"Marked email as read: {msg_id}")
    except Exception as error:
        print(f'An error occurred while marking email as read: {error}')

def main():
    """Main function to run the Gmail watcher."""
    print("Starting Gmail watcher...")
    print("Monitoring for new unread emails...")
    
    # Authenticate with retry loop; prefer OAuth, fallback to IMAP app password.
    mode = None
    service = None
    imap_client = None
    while mode is None:
        try:
            service = authenticate_gmail()
            mode = "oauth"
            print("Gmail watcher auth mode: OAuth")
        except Exception as oauth_error:
            print(f"OAuth auth failed: {oauth_error}")
            try:
                imap_client = authenticate_imap()
                mode = "imap"
                print("Gmail watcher auth mode: IMAP fallback")
            except Exception as imap_error:
                print(f"IMAP auth failed: {imap_error}")
                print("Retrying auth in 120 seconds...")
                time.sleep(120)
    
    # Track processed emails to avoid duplicates
    processed_emails = set()
    
    try:
        while True:
            print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Checking for new unread emails...")
            
            if mode == "oauth":
                unread_messages = get_unread_emails(service)
            else:
                unread_messages = get_unread_emails_imap(imap_client)
            
            if unread_messages:
                print(f"Found {len(unread_messages)} unread emails")
                
                for msg in unread_messages:
                    msg_id = msg['id']
                    
                    # Skip if already processed in this session
                    if msg_id in processed_emails:
                        continue
                    
                    # Get email details
                    email_data = get_email_details(service, msg_id)
                    
                    if email_data:
                        print(f"Processing email: {email_data['subject']}")
                        
                        # Create markdown file in needs_action folder
                        create_markdown_file(email_data)
                        
                        if mode == "oauth":
                            mark_as_read(service, msg_id)
                        else:
                            mark_as_read_imap(imap_client, email_data.get("_imap_num"))
                        
                        # Add to processed set
                        processed_emails.add(msg_id)
            else:
                print("No new unread emails found")
            
            # Wait for 60 seconds before next check
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\nGmail watcher stopped by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == '__main__':
    main()
