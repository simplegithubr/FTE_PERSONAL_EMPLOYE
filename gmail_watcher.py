"""
Gmail Watcher
Monitors Gmail inbox for important emails using Gmail API
"""
import os
import pickle
import json
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Gmail API libraries not installed. Run: pip install -r requirements.txt")
    exit(1)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailWatcher(BaseWatcher):
    """Watches Gmail inbox for important emails"""

    def __init__(self, vault_path: str, credentials_path: str, token_path: str = 'token.json', check_interval: int = 120):
        """
        Initialize Gmail watcher

        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail OAuth credentials JSON
            token_path: Path to store authentication token
            check_interval: Seconds between checks (default: 120)
        """
        super().__init__(vault_path, check_interval)

        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service = None

        # CRITICAL FIX: Persist processed IDs to disk to prevent duplicate email processing
        self.processed_ids_file = Path(vault_path) / '.processed_gmail_ids.json'
        self.processed_ids = self._load_processed_ids()

        # Authenticate
        self._authenticate()

    def _load_processed_ids(self) -> set:
        """Load processed email IDs from disk"""
        if self.processed_ids_file.exists():
            try:
                with open(self.processed_ids_file, 'r') as f:
                    data = json.load(f)
                    ids = set(data.get('processed_ids', []))
                    self.logger.info(f"Loaded {len(ids)} processed email IDs from disk")
                    return ids
            except Exception as e:
                self.logger.warning(f"Failed to load processed IDs: {e}")
                return set()
        return set()

    def _save_processed_ids(self):
        """Save processed email IDs to disk"""
        try:
            with open(self.processed_ids_file, 'w') as f:
                json.dump({
                    'processed_ids': list(self.processed_ids),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
            self.logger.debug(f"Saved {len(self.processed_ids)} processed email IDs to disk")
        except Exception as e:
            self.logger.error(f"Failed to save processed IDs: {e}")

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth"""
        creds = None

        # Load existing token
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
                self.logger.info("Loaded existing credentials")
            except Exception as e:
                self.logger.warning(f"Failed to load credentials: {e}")

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    self.logger.info("Refreshed expired credentials")
                except Exception as e:
                    self.logger.error(f"Failed to refresh credentials: {e}")
                    creds = None

            if not creds:
                if not self.credentials_path.exists():
                    self.logger.error(f"Credentials file not found: {self.credentials_path}")
                    raise FileNotFoundError(f"Gmail credentials not found at {self.credentials_path}")

                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
                self.logger.info("Obtained new credentials via OAuth flow")

            # Save credentials
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
                self.logger.info(f"Saved credentials to {self.token_path}")

        # Build service
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Gmail API service initialized")
        except Exception as e:
            self.logger.error(f"Failed to build Gmail service: {e}")
            raise

    def check_for_updates(self) -> list:
        """
        Check Gmail inbox for new important emails

        Returns:
            List of new email messages
        """
        if not self.service:
            self.logger.error("Gmail service not initialized")
            return []

        try:
            # Query for unread important emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            # Filter out already processed messages
            new_messages = []
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Get full message details
                    full_msg = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    new_messages.append(full_msg)
                    self.processed_ids.add(msg['id'])
                else:
                    self.logger.debug(f"Skipping already processed email: {msg['id']}")

            # CRITICAL FIX: Save processed IDs to disk after each check
            if new_messages:
                self._save_processed_ids()
                self.logger.info(f"Found {len(new_messages)} new emails, saved processed IDs to disk")

            return new_messages

        except HttpError as error:
            self.logger.error(f"Gmail API error: {error}")
            return []
        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []

    def create_action_file(self, message) -> Path:
        """
        Create action file for email

        Args:
            message: Gmail message object

        Returns:
            Path to created action file
        """
        # Extract headers
        headers = {}
        for header in message['payload']['headers']:
            headers[header['name']] = header['value']

        from_email = headers.get('From', 'Unknown')
        subject = headers.get('Subject', 'No Subject')
        date = headers.get('Date', 'Unknown')
        message_id = message['id']

        # Get snippet (preview)
        snippet = message.get('snippet', '')

        # Determine priority based on labels
        labels = message.get('labelIds', [])
        priority = 'high' if 'IMPORTANT' in labels else 'medium'

        # Create action file content
        content = f"""---
type: email
from: {from_email}
subject: {subject}
date: {date}
message_id: {message_id}
detected: {self._generate_timestamp()}
status: pending
priority: {priority}
labels: {', '.join(labels)}
---

## New Email Received

### Email Details
- **From**: {from_email}
- **Subject**: {subject}
- **Date**: {date}
- **Priority**: {priority.upper()}

### Preview
{snippet}

### Suggested Actions
- [ ] Read full email content
- [ ] Determine if reply is needed
- [ ] Check Company_Handbook for response rules
- [ ] Draft reply if needed (requires approval)
- [ ] Mark as processed

### Notes
Add context or decisions here.

---
**Gmail Message ID**: {message_id}
**Link**: https://mail.google.com/mail/u/0/#inbox/{message_id}
"""

        # Create filename
        safe_subject = self._sanitize_filename(subject[:50])
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'EMAIL_{timestamp}_{safe_subject}.md'

        # Write file
        filepath = self.needs_action / filename
        filepath.write_text(content, encoding='utf-8')

        return filepath


if __name__ == '__main__':
    import sys
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    # Configuration
    VAULT_PATH = os.getenv('VAULT_PATH', r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault')
    CREDENTIALS_PATH = os.getenv('GMAIL_CREDENTIALS_PATH', 'client_secret_613852748888-28hb70il72umi1q0ncnnae3rdkboe0mt.apps.googleusercontent.com.json')
    TOKEN_PATH = os.getenv('GMAIL_TOKEN_PATH', 'token.json')
    CHECK_INTERVAL = int(os.getenv('GMAIL_CHECK_INTERVAL', '120'))

    print("=" * 60)
    print("Gmail Watcher - Silver Tier")
    print("=" * 60)
    print(f"Vault: {VAULT_PATH}")
    print(f"Credentials: {CREDENTIALS_PATH}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("=" * 60)

    try:
        # Create and run watcher
        watcher = GmailWatcher(
            vault_path=VAULT_PATH,
            credentials_path=CREDENTIALS_PATH,
            token_path=TOKEN_PATH,
            check_interval=CHECK_INTERVAL
        )

        print("\n[OK] Gmail Watcher started successfully")
        print("Monitoring inbox for important emails...")
        print("Press Ctrl+C to stop\n")

        watcher.run()

    except FileNotFoundError as e:
        print(f"\n[ERROR] {e}")
        print("\nSetup instructions:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable Gmail API")
        print("3. Create OAuth 2.0 credentials")
        print("4. Download credentials JSON file")
        print(f"5. Save as: {CREDENTIALS_PATH}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nGmail Watcher stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Failed to start Gmail Watcher: {e}")
        sys.exit(1)
