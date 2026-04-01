"""
Instagram DM Sender - Sends approved replies via Instagram Direct Messages
Part of Personal AI Employee Hackathon 0 - Phase 3: Auto-send System
"""

# import os
# import re
# import time
# import logging
# from pathlib import Path
# from datetime import datetime
# from dotenv import load_dotenv
# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# load_dotenv()

# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# )

# class InstagramDMSender:
#     """Sends approved Instagram DM replies"""

#     def __init__(self, vault_path: str, session_path: str, email: str, password: str):
#         self.vault_path = Path(vault_path)
#         self.session_path = Path(session_path)
#         self.email = email
#         self.password = password
#         self.logger = logging.getLogger('InstagramDMSender')

#         # Folders
#         self.approved = self.vault_path / 'Approved'
#         self.done = self.vault_path / 'Done'
#         self.logs = self.vault_path / 'Logs'
#         self.rejected = self.vault_path / 'Rejected'

#         # Browser state
#         self.playwright = None
#         self.browser = None
#         self.page = None

#     def _init_browser(self):
#         """Initialize persistent browser"""
#         try:
#             self.logger.info('Initializing browser...')
#             self.playwright = sync_playwright().start()

#             self.browser = self.playwright.chromium.launch_persistent_context(
#                 str(self.session_path),
#                 headless=False,
#                 args=[
#                     '--disable-blink-features=AutomationControlled',
#                     '--disable-dev-shm-usage',
#                     '--no-sandbox',
#                     '--start-maximized'
#                 ],
#                 user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
#                 viewport={'width': 1920, 'height': 1080},
#                 timeout=60000
#             )

#             self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
#             self.logger.info('Browser initialized')

#             # Login
#             self._ensure_logged_in()
#             return True

#         except Exception as e:
#             self.logger.error(f'Browser initialization failed: {e}')
#             self._cleanup_browser()
#             return False

#     def _cleanup_browser(self):
#         """Cleanup browser resources"""
#         try:
#             if self.browser:
#                 self.browser.close()
#             if self.playwright:
#                 self.playwright.stop()
#             self.logger.info('Browser closed')
#         except Exception as e:
#             self.logger.error(f'Cleanup error: {e}')

#     def _ensure_logged_in(self):
#         """Ensure logged into Instagram"""
#         try:
#             self.page.goto('https://www.instagram.com/', timeout=60000)
#             self.page.wait_for_timeout(3000)

#             if self.page.locator('svg[aria-label="Home"]').count() > 0:
#                 self.logger.info('Already logged in')
#                 return

#             # Login if needed
#             if self.page.locator('input[name="username"]').is_visible(timeout=5000):
#                 self.logger.info('Logging in...')
#                 self.page.fill('input[name="username"]', self.email)
#                 self.page.fill('input[name="password"]', self.password)
#                 self.page.click('button[type="submit"]')
#                 self.page.wait_for_timeout(5000)

#                 # Handle 2FA if needed
#                 if 'checkpoint' in self.page.url or 'two_factor' in self.page.url:
#                     self.logger.warning('2FA required - please complete manually')
#                     input('Press Enter after completing 2FA...')

#                 self.logger.info('Login successful')

#         except Exception as e:
#             self.logger.error(f'Login error: {e}')
#             raise

#     def _parse_approval_file(self, filepath: Path) -> dict:
#         """Parse approval file to extract sender and reply"""
#         try:
#             content = filepath.read_text(encoding='utf-8')

#             # Extract sender
#             sender_match = re.search(r'\*\*From\*\*:\s*(.+)', content)
#             sender = sender_match.group(1).strip() if sender_match else None

#             # Extract proposed reply (between ``` markers or after "Proposed Reply")
#             reply_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)
#             if not reply_match:
#                 reply_match = re.search(r'proposed_reply:\s*(.+)', content, re.IGNORECASE)

#             reply = reply_match.group(1).strip() if reply_match else None

#             if not sender or not reply:
#                 self.logger.error(f'Could not parse sender or reply from {filepath.name}')
#                 return None

#             return {
#                 'sender': sender,
#                 'reply': reply,
#                 'filepath': filepath
#             }

#         except Exception as e:
#             self.logger.error(f'Error parsing {filepath.name}: {e}')
#             return None

#     def send_dm(self, sender: str, message: str) -> bool:
#         """Send DM to specified user"""
#         try:
#             self.logger.info(f'Sending DM to {sender}...')

#             # Go to messages
#             self.page.goto('https://www.instagram.com/direct/inbox/', timeout=30000)
#             self.page.wait_for_timeout(3000)

#             # Search for conversation with sender
#             # Try clicking on existing conversation
#             conversations = self.page.locator('a[role="link"]').all()

#             found = False
#             for conv in conversations[:10]:
#                 try:
#                     text = conv.inner_text()
#                     if sender.lower() in text.lower():
#                         self.logger.info(f'Found conversation with {sender}')
#                         conv.click(timeout=5000)
#                         self.page.wait_for_timeout(3000)
#                         found = True
#                         break
#                 except:
#                     continue

#             if not found:
#                 self.logger.warning(f'Could not find conversation with {sender}')
#                 return False

#             # Find message input and send
#             message_input_selectors = [
#                 'textarea[placeholder*="Message"]',
#                 'textarea[aria-label*="Message"]',
#                 'div[contenteditable="true"]',
#             ]

#             sent = False
#             for selector in message_input_selectors:
#                 try:
#                     input_field = self.page.locator(selector).first
#                     if input_field.is_visible(timeout=3000):
#                         self.logger.info(f'Found message input: {selector}')
#                         input_field.fill(message)
#                         self.page.wait_for_timeout(1000)

#                         # Press Enter to send
#                         input_field.press('Enter')
#                         self.page.wait_for_timeout(2000)

#                         self.logger.info(f'✓ Message sent to {sender}')
#                         sent = True
#                         break
#                 except Exception as e:
#                     self.logger.debug(f'Selector {selector} failed: {e}')
#                     continue

#             return sent

#         except Exception as e:
#             self.logger.error(f'Error sending DM: {e}')
#             return False

#     def process_approved_replies(self):
#         """Process all approved reply files"""
#         if not self.approved.exists():
#             self.logger.warning(f'Approved folder not found: {self.approved}')
#             return

#         # Find all Instagram reply approval files
#         reply_files = list(self.approved.glob('REPLY_INSTAGRAM_*.md'))

#         if not reply_files:
#             self.logger.info('No approved Instagram replies found')
#             return

#         self.logger.info(f'Found {len(reply_files)} approved reply(ies)')

#         # Initialize browser once
#         if not self._init_browser():
#             self.logger.error('Failed to initialize browser')
#             return

#         try:
#             for reply_file in reply_files:
#                 self.logger.info(f'Processing: {reply_file.name}')

#                 # Parse approval file
#                 approval_data = self._parse_approval_file(reply_file)
#                 if not approval_data:
#                     self.logger.error(f'Skipping {reply_file.name} - parse failed')
#                     continue

#                 # Send DM
#                 success = self.send_dm(approval_data['sender'], approval_data['reply'])

#                 if success:
#                     # Move to Done
#                     done_path = self.done / reply_file.name
#                     reply_file.rename(done_path)
#                     self.logger.info(f'✓ Moved to Done: {reply_file.name}')

#                     # Log action
#                     self._log_action(approval_data, success=True)
#                 else:
#                     # Move to Rejected
#                     rejected_path = self.rejected / reply_file.name
#                     reply_file.rename(rejected_path)
#                     self.logger.warning(f'✗ Moved to Rejected: {reply_file.name}')

#                     # Log failure
#                     self._log_action(approval_data, success=False)

#                 # Wait between messages
#                 time.sleep(3)

#         finally:
#             self._cleanup_browser()

#     def _log_action(self, approval_data: dict, success: bool):
#         """Log the send action"""
#         try:
#             log_entry = {
#                 'timestamp': datetime.now().isoformat(),
#                 'action': 'instagram_dm_send',
#                 'sender': approval_data['sender'],
#                 'message': approval_data['reply'],
#                 'success': success,
#                 'file': approval_data['filepath'].name
#             }

#             # Append to today's log file
#             log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

#             logs = []
#             if log_file.exists():
#                 logs = json.loads(log_file.read_text())

#             logs.append(log_entry)
#             log_file.write_text(json.dumps(logs, indent=2))

#             self.logger.info(f'Logged action to {log_file.name}')

#         except Exception as e:
#             self.logger.error(f'Failed to log action: {e}')


# def main():
#     """Main entry point"""
#     vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
#     session_path = os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session')
#     email = os.getenv('INSTAGRAM_EMAIL') or os.getenv('FACEBOOK_EMAIL')
#     password = os.getenv('INSTAGRAM_PASSWORD') or os.getenv('FACEBOOK_PASSWORD')

#     if not email or not password:
#         print('ERROR: INSTAGRAM_EMAIL and INSTAGRAM_PASSWORD must be set')
#         return

#     sender = InstagramDMSender(vault_path, session_path, email, password)

#     print('=' * 60)
#     print('Instagram DM Sender - Phase 3: Auto-send')
#     print('=' * 60)
#     print(f'Vault: {vault_path}')
#     print(f'Approved folder: {sender.approved}')
#     print('=' * 60)
#     print()

#     sender.process_approved_replies()

#     print('\nDone!')


# if __name__ == '__main__':
#     import json
#     main()





    # main()


"""
Instagram DM Sender - Sends approved replies via Instagram Direct Messages
Part of Personal AI Employee Hackathon 0 - Phase 3: Auto-send System
"""

import os
import re
import time
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class InstagramDMSender:
    """Sends approved Instagram DM replies"""

    def __init__(self, vault_path: str, session_path: str, email: str, password: str):
        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path)
        self.email = email
        self.password = password
        self.logger = logging.getLogger('InstagramDMSender')

        # Folders
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.rejected = self.vault_path / 'Rejected'

        # Browser state
        self.playwright = None
        self.browser = None
        self.page = None

    def _init_browser(self):
        """Initialize persistent browser"""
        try:
            self.logger.info('Initializing browser...')
            self.playwright = sync_playwright().start()

            self.browser = self.playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=False,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--start-maximized'
                ],
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                viewport={'width': 1920, 'height': 1080},
                timeout=60000
            )

            self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
            self.logger.info('Browser initialized')

            # Login
            self._ensure_logged_in()
            return True

        except Exception as e:
            self.logger.error(f'Browser initialization failed: {e}')
            self._cleanup_browser()
            return False

    def _cleanup_browser(self):
        """Cleanup browser resources"""
        try:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            self.logger.info('Browser closed')
        except Exception as e:
            self.logger.error(f'Cleanup error: {e}')

    def _ensure_logged_in(self):
        """Ensure logged into Instagram"""
        try:
            self.page.goto('https://www.instagram.com/', timeout=60000)
            self.page.wait_for_timeout(3000)

            if self.page.locator('svg[aria-label="Home"]').count() > 0:
                self.logger.info('Already logged in')
                return

            # Login if needed
            if self.page.locator('input[name="username"]').is_visible(timeout=5000):
                self.logger.info('Logging in...')
                self.page.fill('input[name="username"]', self.email)
                self.page.fill('input[name="password"]', self.password)
                self.page.click('button[type="submit"]')
                self.page.wait_for_timeout(5000)

                # Handle 2FA if needed
                if 'checkpoint' in self.page.url or 'two_factor' in self.page.url:
                    self.logger.warning('2FA required - please complete manually')
                    input('Press Enter after completing 2FA...')

                self.logger.info('Login successful')

        except Exception as e:
            self.logger.error(f'Login error: {e}')
            raise

    def _parse_approval_file(self, filepath: Path) -> dict:
        """Parse approval file to extract sender and reply"""
        try:
            content = filepath.read_text(encoding='utf-8')

            # Extract sender
            sender_match = re.search(r'\*\*From\*\*:\s*(.+)', content)
            sender = sender_match.group(1).strip() if sender_match else None

            # Extract proposed reply (between ``` markers or after "Proposed Reply")
            reply_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)
            if not reply_match:
                reply_match = re.search(r'proposed_reply:\s*(.+)', content, re.IGNORECASE)

            reply = reply_match.group(1).strip() if reply_match else None

            if not sender or not reply:
                self.logger.error(f'Could not parse sender or reply from {filepath.name}')
                return None

            return {
                'sender': sender,
                'reply': reply,
                'filepath': filepath
            }

        except Exception as e:
            self.logger.error(f'Error parsing {filepath.name}: {e}')
            return None

    def send_dm(self, sender: str, message: str) -> bool:
        """Send DM to specified user"""
        try:
            self.logger.info(f'Sending DM to {sender}...')

            # Go to messages
            self.page.goto('https://www.instagram.com/direct/inbox/', timeout=30000)
            self.page.wait_for_timeout(3000)

            # Search for conversation with sender
            # Try clicking on existing conversation
            conversations = self.page.locator('a[role="link"]').all()

            found = False
            for conv in conversations[:10]:
                try:
                    text = conv.inner_text()
                    if sender.lower() in text.lower():
                        self.logger.info(f'Found conversation with {sender}')
                        conv.click(timeout=5000)
                        self.page.wait_for_timeout(3000)
                        found = True
                        break
                except:
                    continue

            if not found:
                self.logger.warning(f'Could not find conversation with {sender}')
                return False

            # Find message input and send
            message_input_selectors = [
                'textarea[placeholder*="Message"]',
                'textarea[aria-label*="Message"]',
                'div[contenteditable="true"]',
            ]

            sent = False
            for selector in message_input_selectors:
                try:
                    input_field = self.page.locator(selector).first
                    if input_field.is_visible(timeout=3000):
                        self.logger.info(f'Found message input: {selector}')
                        input_field.fill(message)
                        self.page.wait_for_timeout(1000)

                        # Press Enter to send
                        input_field.press('Enter')
                        self.page.wait_for_timeout(2000)

                        self.logger.info(f'✓ Message sent to {sender}')
                        sent = True
                        break
                except Exception as e:
                    self.logger.debug(f'Selector {selector} failed: {e}')
                    continue

            return sent

        except Exception as e:
            self.logger.error(f'Error sending DM: {e}')
            return False

    def process_approved_replies(self):
        """Process all approved reply files"""
        if not self.approved.exists():
            self.logger.warning(f'Approved folder not found: {self.approved}')
            return

        # Find all Instagram reply approval files
        reply_files = list(self.approved.glob('REPLY_INSTAGRAM_*.md'))

        if not reply_files:
            self.logger.info('No approved Instagram replies found')
            return

        self.logger.info(f'Found {len(reply_files)} approved reply(ies)')

        # Initialize browser once
        if not self._init_browser():
            self.logger.error('Failed to initialize browser')
            return

        try:
            for reply_file in reply_files:
                self.logger.info(f'Processing: {reply_file.name}')

                # Parse approval file
                approval_data = self._parse_approval_file(reply_file)
                if not approval_data:
                    self.logger.error(f'Skipping {reply_file.name} - parse failed')
                    continue

                # Send DM
                success = self.send_dm(approval_data['sender'], approval_data['reply'])

                if success:
                    # Move to Done
                    done_path = self.done / reply_file.name
                    reply_file.rename(done_path)
                    self.logger.info(f'✓ Moved to Done: {reply_file.name}')

                    # Log action
                    self._log_action(approval_data, success=True)
                else:
                    # Move to Rejected
                    rejected_path = self.rejected / reply_file.name
                    reply_file.rename(rejected_path)
                    self.logger.warning(f'✗ Moved to Rejected: {reply_file.name}')

                    # Log failure
                    self._log_action(approval_data, success=False)

                # Wait between messages
                time.sleep(3)

        finally:
            self._cleanup_browser()

    def _log_action(self, approval_data: dict, success: bool):
        """Log the send action"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action': 'instagram_dm_send',
                'sender': approval_data['sender'],
                'message': approval_data['reply'],
                'success': success,
                'file': approval_data['filepath'].name
            }

            # Append to today's log file
            log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

            logs = []
            if log_file.exists():
                logs = json.loads(log_file.read_text())

            logs.append(log_entry)
            log_file.write_text(json.dumps(logs, indent=2))

            self.logger.info(f'Logged action to {log_file.name}')

        except Exception as e:
            self.logger.error(f'Failed to log action: {e}')


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    session_path = os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session')
    email = os.getenv('INSTAGRAM_EMAIL') or os.getenv('FACEBOOK_EMAIL')
    password = os.getenv('INSTAGRAM_PASSWORD') or os.getenv('FACEBOOK_PASSWORD')

    if not email or not password:
        print('ERROR: INSTAGRAM_EMAIL and INSTAGRAM_PASSWORD must be set')
        return

    sender = InstagramDMSender(vault_path, session_path, email, password)

    print('=' * 60)
    print('Instagram DM Sender - Phase 3: Auto-send')
    print('=' * 60)
    print(f'Vault: {vault_path}')
    print(f'Approved folder: {sender.approved}')
    print('=' * 60)
    print()

    sender.process_approved_replies()

    print('\nDone!')


if __name__ == '__main__':
    import json
    main()


