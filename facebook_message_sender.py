



"""
Facebook Message Sender - Sends replies via Facebook Messenger
Improved version - March 2026
"""

import os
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

class FacebookMessageSender:
    """Sends messages via Facebook Messenger"""

    def __init__(self, vault_path: str, session_path: str, email: str, password: str):
        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path)
        self.email = email
        self.password = password
        self.logger = logging.getLogger('FacebookMessageSender')

        # Folders
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'

        # Create debug folder if not exists
        Path('debug_screenshots').mkdir(exist_ok=True)

    def _ensure_logged_in(self, page):
        """Ensure logged into Facebook"""
        try:
            page.goto('https://www.facebook.com/', timeout=30000)
            page.wait_for_timeout(3000)

            if page.locator('[role="feed"]').count() > 0:
                self.logger.info('Already logged in')
                return

            if page.locator('input[name="email"]').is_visible(timeout=5000):
                self.logger.info('Logging in...')
                page.fill('input[name="email"]', self.email)
                page.fill('input[name="pass"]', self.password)
                page.click('button[name="login"]')
                page.wait_for_timeout(5000)

                if 'checkpoint' in page.url:
                    self.logger.warning('2FA required - complete manually')
                    input('Press Enter after completing verification...')

                self.logger.info('Login successful')

        except Exception as e:
            self.logger.error(f'Login error: {e}')
            raise

    def send_message(self, recipient: str, message: str) -> dict:
        """Send a message via Facebook Messenger - Improved 2026 version"""
        result = {
            'success': False,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-blink-features',
                    ],
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36'
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                self._ensure_logged_in(page)

                self.logger.info('Navigating to Messenger...')
                page.goto('https://www.facebook.com/messages', timeout=30000)
                page.wait_for_timeout(5000)

                # Search and open conversation
                self.logger.info(f'Searching for: {recipient}')
                conversation_found = False

                # Strategy 1: Direct conversation click
                try:
                    self.logger.info('Strategy 1: Looking for existing conversation...')
                    for conv in page.locator(f'text="{recipient}"').all()[:3]:
                        try:
                            conv.click(timeout=3000)
                            page.wait_for_timeout(3000)
                            conversation_found = True
                            self.logger.info('Clicked existing conversation')
                            break
                        except:
                            continue
                except Exception as e:
                    self.logger.info(f'Strategy 1 failed: {e}')

                # Strategy 2: Search box
                if not conversation_found:
                    try:
                        self.logger.info('Strategy 2: Using search box...')
                        search_box = page.locator('[placeholder*="Search"], [aria-label*="Search"], input[type="search"]').first
                        search_box.fill(recipient)
                        page.wait_for_timeout(4000)

                        result_selectors = ['[role="row"]', '[role="listitem"]', 'div[role="button"]']
                        for sel in result_selectors:
                            try:
                                page.locator(sel).first.click(timeout=5000)
                                page.wait_for_timeout(3000)
                                conversation_found = True
                                self.logger.info(f'Clicked search result with: {sel}')
                                break
                            except:
                                continue
                    except Exception as e:
                        self.logger.info(f'Strategy 2 failed: {e}')

                if not conversation_found:
                    raise Exception(f'Could not open conversation with {recipient}')

                # ==================== IMPROVED INPUT HANDLING ====================
                self.logger.info('Waiting for conversation to fully load...')
                page.wait_for_timeout(8000)

                # Click on main chat area to activate it
                try:
                    page.locator('div[role="main"]').first.click(position={"x": 300, "y": 400}, force=True)
                    page.wait_for_timeout(1500)
                except:
                    pass

                self.logger.info('Finding and focusing message input...')

                input_selectors = [
                    'div[role="textbox"][contenteditable="true"]',
                    'div[data-lexical-editor="true"]',
                    '[aria-label="Message"]',
                    'div[contenteditable="true"]',
                    '[role="textbox"]'
                ]

                message_input = None

                for selector in input_selectors:
                    try:
                        locator = page.locator(selector).first
                        if locator.count() == 0:
                            continue

                        self.logger.info(f'Trying selector: {selector}')

                        locator.scroll_into_view_if_needed(timeout=5000)
                        locator.click(force=True, timeout=5000)
                        page.wait_for_timeout(1200)

                        # Test if input is really focused and editable
                        locator.fill("TEST123")
                        page.wait_for_timeout(300)
                        locator.clear()

                        message_input = locator
                        self.logger.info(f'✅ Successfully focused message input using: {selector}')
                        break

                    except Exception as e:
                        self.logger.info(f'Selector {selector} failed: {str(e)[:100]}')
                        continue

                if not message_input:
                    screenshot_path = f'debug_screenshots/message_input_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    page.screenshot(path=screenshot_path)
                    self.logger.info(f'Debug screenshot saved: {screenshot_path}')
                    raise Exception('Could not find or focus message input')

                # ==================== SEND MESSAGE ====================
                self.logger.info('Typing message...')
                message_input.click(force=True)
                page.wait_for_timeout(800)

                message_input.fill(message)
                page.wait_for_timeout(1000)

                self.logger.info('Sending message...')
                message_input.press('Enter')
                page.wait_for_timeout(2500)

                # Fallback send button
                try:
                    send_btn = page.locator('[aria-label*="Send"], button:has-text("Send"), [data-testid="send-button"]').first
                    if send_btn.count() > 0 and send_btn.is_visible():
                        send_btn.click()
                        page.wait_for_timeout(1500)
                except:
                    pass

                result['success'] = True
                result['message'] = 'Message sent successfully'
                self.logger.info('Message sent successfully!')

                # Close browser
                browser.close()

        except Exception as e:
            result['message'] = f'Error: {str(e)}'
            self.logger.error(result['message'])
            # Take final screenshot on error
            try:
                page.screenshot(path=f'debug_screenshots/error_final_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            except:
                pass

        return result

    def process_approved_replies(self):
        """Process approved reply requests"""
        approved_files = list(self.approved.glob('FACEBOOK_REPLY_*.md')) + list(self.approved.glob('FACEBOOK_MSG_*.md'))

        if not approved_files:
            self.logger.info('No approved replies to process')
            return

        self.logger.info(f'Found {len(approved_files)} approved reply(ies)')

        for filepath in approved_files:
            try:
                self.logger.info(f'Processing: {filepath.name}')

                content = filepath.read_text(encoding='utf-8')

                metadata = self.parse_frontmatter(content)
                recipient = metadata.get('sender', 'Unknown Sender')

                reply_text = self.extract_reply_text(content)

                if not reply_text:
                    self.logger.error('No reply text found')
                    continue

                result = self.send_message(recipient, reply_text)

                # Move to Done folder
                done_path = self.done / filepath.name
                filepath.rename(done_path)

                self.logger.info(f'Reply processed: {result["message"]}')

            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')

    def parse_frontmatter(self, content: str) -> dict:
        """Parse YAML frontmatter"""
        metadata = {}
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 2:
                frontmatter = parts[1].strip()
                for line in frontmatter.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
        return metadata

    def extract_reply_text(self, content: str) -> str:
        """Extract reply text from markdown - supports both formats"""
        import re

        # Format 1: Look for "### Proposed Reply" (old format)
        lines = content.split('\n')
        in_reply = False
        reply_lines = []

        for line in lines:
            if '### Proposed Reply' in line or '**Proposed Reply:**' in line:
                in_reply = True
                continue
            elif in_reply and (line.startswith('---') or line.startswith('##')):
                break
            elif in_reply and line.strip():
                reply_lines.append(line.strip())

        if reply_lines:
            return '\n'.join(reply_lines).strip()

        # Format 2: Look for Reply Options (new format)
        # Extract text from code blocks under "#### Option" sections
        # Priority: Option 3 (Custom) > Option 1 > Option 2

        option_pattern = r'#### Option \d+:.*?\n```\n(.*?)\n```'
        matches = re.findall(option_pattern, content, re.DOTALL)

        if matches:
            # Check Option 3 first (Custom Reply)
            option3_match = re.search(r'#### Option 3:.*?\n```\n(.*?)\n```', content, re.DOTALL)
            if option3_match:
                text = option3_match.group(1).strip()
                # If Option 3 is not the default placeholder, use it
                if text and '[Edit this section' not in text:
                    return text

            # Otherwise use Option 1 (Professional Response)
            if matches:
                return matches[0].strip()

        return ''


def main():
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    session_path = os.getenv('FACEBOOK_SESSION_PATH', 'facebook_session')
    email = os.getenv('FACEBOOK_EMAIL')
    password = os.getenv('FACEBOOK_PASSWORD')

    if not email or not password:
        print('ERROR: FACEBOOK_EMAIL and FACEBOOK_PASSWORD must be set in .env')
        return

    sender = FacebookMessageSender(vault_path, session_path, email, password)

    print("=" * 60)
    print("Facebook Message Sender")
    print("=" * 60)
    print(f"Vault: {vault_path}")
    print()

    sender.process_approved_replies()

    print("\nProcessing complete!")


if __name__ == '__main__':
    main()