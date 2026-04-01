"""
Gmail Sender - Send emails using Gmail API
Uses same credentials as gmail_watcher.py
"""

import os
import base64
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Gmail API libraries not installed. Run: pip install -r requirements.txt")
    exit(1)

# Gmail API scopes - need send permission
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailSender:
    """Send emails using Gmail API"""

    def __init__(self, credentials_path: str, token_path: str = 'token_sender.json'):
        """
        Initialize Gmail sender

        Args:
            credentials_path: Path to Gmail OAuth credentials JSON
            token_path: Path to store authentication token
        """
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth"""
        creds = None

        # Load existing token
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
            except Exception as e:
                print(f"Failed to load credentials: {e}")

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    print("Refreshed expired credentials")
                except Exception as e:
                    print(f"Failed to refresh credentials: {e}")
                    creds = None

            if not creds:
                if not self.credentials_path.exists():
                    raise FileNotFoundError(f"Gmail credentials not found at {self.credentials_path}")

                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
                print("Obtained new credentials via OAuth flow")

            # Save credentials
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
                print(f"Saved credentials to {self.token_path}")

        # Build service
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            print("Gmail API service initialized for sending")
        except Exception as e:
            print(f"Failed to build Gmail service: {e}")
            raise

    def send_email(self, to: str, subject: str, body: str, from_email: str = 'me') -> bool:
        """
        Send an email

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text or HTML)
            from_email: Sender email (default: 'me' = authenticated user)

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart('alternative')
            message['To'] = to
            message['Subject'] = subject

            # Add body as both plain text and HTML
            text_part = MIMEText(body, 'plain')
            html_part = MIMEText(body, 'html')
            message.attach(text_part)
            message.attach(html_part)

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send message
            send_message = self.service.users().messages().send(
                userId=from_email,
                body={'raw': raw_message}
            ).execute()

            print(f"✅ Email sent successfully! Message ID: {send_message['id']}")
            return True

        except HttpError as error:
            print(f"❌ Gmail API error: {error}")
            return False
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False


def test_send():
    """Test email sending"""
    import sys
    from dotenv import load_dotenv

    load_dotenv()

    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH',
                                 'client_secret_613852748888-28hb70il72umi1q0ncnnae3rdkboe0mt.apps.googleusercontent.com.json')

    if len(sys.argv) < 4:
        print("Usage: python gmail_sender.py <to_email> <subject> <body>")
        print("Example: python gmail_sender.py test@example.com 'Test Subject' 'Test body'")
        return

    to_email = sys.argv[1]
    subject = sys.argv[2]
    body = sys.argv[3]

    print(f"Sending email to: {to_email}")
    print(f"Subject: {subject}")
    print(f"Body: {body[:50]}...")

    sender = GmailSender(credentials_path)
    success = sender.send_email(to_email, subject, body)

    if success:
        print("✅ Test email sent successfully!")
    else:
        print("❌ Failed to send test email")


if __name__ == '__main__':
    test_send()
