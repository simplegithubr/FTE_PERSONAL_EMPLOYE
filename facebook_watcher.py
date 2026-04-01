"""
Facebook Watcher - Monitors Facebook for notifications and messages
Part of Personal AI Employee Hackathon 0 - Gold Tier
"""

import os
import re
import time
import json
import logging
import traceback
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from base_watcher import BaseWatcher

# Load environment variables
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class FacebookWatcher(BaseWatcher):
    """Monitors Facebook for notifications and messages"""

    def __init__(self, vault_path: str, session_path: str, email: str, password: str):
        super().__init__(vault_path, check_interval=180)  # Check every 3 minutes
        self.session_path = Path(session_path)
        self.email = email
        self.password = password

        # CRITICAL FIX: Persist processed notifications to disk
        self.processed_notifications_file = Path(vault_path) / '.processed_facebook_notifications.json'
        self.processed_notifications = self._load_processed_notifications()

        self.logger = logging.getLogger('FacebookWatcher')
        self.debug_screenshots = Path('debug_screenshots')
        self.debug_screenshots.mkdir(exist_ok=True)

        # Additional folders for reply workflow
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.pending_approval.mkdir(exist_ok=True)
        self.approved = self.vault_path / 'Approved'
        self.approved.mkdir(exist_ok=True)
        self.done = self.vault_path / 'Done'
        self.done.mkdir(exist_ok=True)

        # Browser state - will be initialized on first run
        self.playwright = None
        self.browser = None
        self.page = None

    def _load_processed_notifications(self) -> set:
        """Load processed notification IDs from disk"""
        if self.processed_notifications_file.exists():
            try:
                with open(self.processed_notifications_file, 'r') as f:
                    data = json.load(f)
                    ids = set(data.get('processed_ids', []))
                    self.logger.info(f"Loaded {len(ids)} processed Facebook notification IDs from disk")
                    return ids
            except Exception as e:
                self.logger.warning(f"Failed to load processed notifications: {e}")
                return set()
        return set()

    def _save_processed_notifications(self):
        """Save processed notification IDs to disk"""
        try:
            with open(self.processed_notifications_file, 'w') as f:
                json.dump({
                    'processed_ids': list(self.processed_notifications),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
            self.logger.debug(f"Saved {len(self.processed_notifications)} processed notification IDs to disk")
        except Exception as e:
            self.logger.error(f"Failed to save processed notifications: {e}")

    def _init_browser(self):
        """Initialize browser once at startup with retry logic"""
        max_retries = 3
        retry_delay = 5

        for attempt in range(max_retries):
            try:
                self.logger.info(f'Initializing browser (attempt {attempt + 1}/{max_retries})...')
                self.playwright = sync_playwright().start()

                # Launch browser with persistent session - VISIBLE
                self.browser = self.playwright.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,  # Browser will be visible
                    args=[
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ],
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    timeout=60000
                )

                self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()

                self.logger.info('Browser initialized successfully')

                # Login once at startup
                self._ensure_logged_in(self.page)
                return  # Success, exit retry loop

            except Exception as e:
                self.logger.error(f'Failed to initialize browser (attempt {attempt + 1}): {e}')
                self._cleanup_browser()

                if attempt < max_retries - 1:
                    self.logger.info(f'Retrying in {retry_delay} seconds...')
                    time.sleep(retry_delay)
                else:
                    self.logger.error('All browser initialization attempts failed')
                    raise

    def _cleanup_browser(self):
        """Cleanup browser resources"""
        try:
            if self.browser:
                self.logger.info('Closing browser...')
                self.browser.close()
                self.browser = None
            if self.playwright:
                self.playwright.stop()
                self.playwright = None
            self.page = None
            self.logger.info('Browser closed')
        except Exception as e:
            self.logger.error(f'Error during browser cleanup: {e}')

    def _ensure_logged_in(self, page):
        """Ensure user is logged into Facebook"""
        try:
            # Check if already logged in
            page.goto('https://www.facebook.com/', timeout=30000)
            page.wait_for_timeout(3000)

            # If we see login form, need to login
            try:
                email_input = page.locator('input[name="email"]')
                if email_input.is_visible(timeout=5000):
                    self.logger.info('Not logged in, attempting login...')

                    # Fill login form
                    page.fill('input[name="email"]', self.email)
                    page.fill('input[name="pass"]', self.password)
                    page.click('button[name="login"]')

                    # Wait for navigation
                    page.wait_for_timeout(5000)

                    # Check for 2FA or verification
                    if 'checkpoint' in page.url or 'two_factor' in page.url:
                        self.logger.warning('2FA/Verification required - please complete manually')
                        self.logger.warning('Session will be saved for future use')
                        input('Press Enter after completing verification...')

                    self.logger.info('Login successful')
                else:
                    self.logger.info('Already logged in')
            except PlaywrightTimeout:
                self.logger.info('Already logged in (no login form found)')

        except Exception as e:
            self.logger.error(f'Login error: {e}')
            self.logger.error(f'Full traceback: {traceback.format_exc()}')
            raise

    def check_for_updates(self) -> list:
        """Check Facebook for new notifications and messages"""
        items = []

        try:
            self.logger.info('=' * 60)
            self.logger.info(f'Starting check cycle at {datetime.now().strftime("%H:%M:%S")}')

            # Use existing browser instance
            if not self.browser or not self.page:
                self.logger.warning('Browser not initialized, reinitializing...')
                self._init_browser()

            # Verify browser is still alive
            try:
                self.logger.info('Verifying browser connection...')
                self.page.goto('https://www.facebook.com/', timeout=15000)
                self.page.wait_for_timeout(2000)
                self.logger.info('[OK] Browser connection verified')
            except Exception as e:
                self.logger.warning(f'Browser connection lost: {e}')
                self._cleanup_browser()
                self._init_browser()

            # Check notifications
            self.logger.info('Checking for notifications...')
            try:
                notifications = self._check_notifications(self.page)
                self.logger.info(f'[OK] Found {len(notifications)} new notification(s)')
                items.extend(notifications)
            except Exception as e:
                self.logger.error(f'[ERROR] Error checking notifications: {e}')

            # Check messages
            self.logger.info('Checking for messages...')
            try:
                messages = self._check_messages(self.page)
                self.logger.info(f'[OK] Found {len(messages)} new message(s)')
                items.extend(messages)
            except Exception as e:
                self.logger.error(f'[ERROR] Error checking messages: {e}')

            self.logger.info(f'Check complete: {len(items)} total new items')
            self.logger.info(f'Next check in {self.check_interval} seconds')
            self.logger.info('=' * 60)

            # CRITICAL FIX: Save processed notifications to disk after each check
            if items:
                self._save_processed_notifications()
                self.logger.info(f"Saved {len(self.processed_notifications)} processed notification IDs to disk")

            # Process any approved replies using the same browser session
            self._process_approved_replies()

        except Exception as e:
            self.logger.error(f'Critical error in check_for_updates: {e}')
            self.logger.error(f'Full traceback: {traceback.format_exc()}')
            # Cleanup and will reinitialize on next check
            self._cleanup_browser()

        return items

    def _check_notifications(self, page) -> list:
        """Check for new notifications"""
        notifications = []

        try:
            # Go to notifications page
            self.logger.info('Navigating to notifications page...')
            page.goto('https://www.facebook.com/notifications', timeout=30000)
            page.wait_for_timeout(3000)

            # Take debug screenshot
            screenshot_path = self.debug_screenshots / f'notifications_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Debug screenshot saved: {screenshot_path}')

            # Try multiple selectors for notifications
            selectors = [
                '[role="article"]',
                'div[class*="notification"]',
                'a[href*="/notifications/"]',
                'div[data-visualcompletion="ignore-dynamic"]'
            ]

            notification_items = []
            for selector in selectors:
                items = page.locator(selector).all()
                if items:
                    self.logger.info(f'Selector "{selector}" found {len(items)} items')
                    notification_items = items
                    break
                else:
                    self.logger.debug(f'Selector "{selector}" found 0 items')

            self.logger.info(f'Found {len(notification_items)} notification items on page')

            checked = 0
            already_processed = 0
            unread_count = 0

            for item in notification_items[:5]:  # Check first 5
                try:
                    text = item.inner_text()
                    checked += 1

                    # Create unique ID from text hash
                    notif_id = hash(text)

                    if notif_id not in self.processed_notifications:
                        # Check if unread - look for specific unread indicators
                        # Facebook uses various indicators: blue dot, bold text, specific aria-labels
                        is_unread = False

                        # Check for unread indicators
                        unread_indicators = [
                            '[aria-label*="Unread"]',
                            '[style*="background-color: rgb(0, 149, 246)"]',  # Blue dot color
                            '[style*="background-color: rgb(24, 119, 242)"]',  # Facebook blue
                            'div[style*="background-color"][style*="border-radius: 50%"]'  # Circular badge
                        ]

                        for indicator in unread_indicators:
                            if item.locator(indicator).count() > 0:
                                is_unread = True
                                break

                        # If no specific indicator found, check if text contains "Unread"
                        if not is_unread and 'unread' in text.lower():
                            is_unread = True

                        if is_unread:
                            unread_count += 1
                            self.logger.info(f'New unread notification found: {text[:50]}...')
                            notifications.append({
                                'type': 'notification',
                                'id': notif_id,
                                'text': text,
                                'timestamp': datetime.now().isoformat()
                            })
                            self.processed_notifications.add(notif_id)
                        else:
                            self.logger.debug(f'Notification already read, skipping')
                    else:
                        already_processed += 1

                except Exception as e:
                    self.logger.debug(f'Error processing notification: {e}')
                    continue

            self.logger.info(f'Notifications: checked={checked}, already_processed={already_processed}, unread={unread_count}')

        except Exception as e:
            self.logger.error(f'Error checking notifications: {e}')
            self.logger.error(f'Full traceback: {traceback.format_exc()}')

        return notifications

    def _check_messages(self, page) -> list:
        """Check for new messages"""
        messages = []

        try:
            # Go to messages page
            self.logger.info('Navigating to messages page...')
            page.goto('https://www.facebook.com/messages', timeout=30000)
            page.wait_for_timeout(3000)

            # Take debug screenshot
            screenshot_path = self.debug_screenshots / f'messages_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Debug screenshot saved: {screenshot_path}')

            # Try multiple selectors for unread threads
            selectors = [
                '[aria-label*="Unread"]',
                'div[class*="unread"]',
                'a[href*="/messages/t/"]',
                'div[role="row"]',
                'div[role="listitem"]'
            ]

            unread_threads = []
            for selector in selectors:
                items = page.locator(selector).all()
                if items:
                    self.logger.info(f'Selector "{selector}" found {len(items)} items')
                    unread_threads = items
                    break
                else:
                    self.logger.debug(f'Selector "{selector}" found 0 items')

            self.logger.info(f'Found {len(unread_threads)} unread thread(s)')

            checked = 0
            already_processed = 0

            for thread in unread_threads[:3]:  # Check first 3 unread
                try:
                    checked += 1
                    self.logger.info(f'Opening unread thread {checked}...')

                    # Try to get sender name from the thread element before clicking
                    sender = "Unknown Sender"
                    try:
                        # Strategy 1: Try aria-label first (most reliable)
                        try:
                            aria_label = thread.get_attribute('aria-label', timeout=1000)
                            if aria_label:
                                self.logger.info(f'Thread aria-label: {aria_label}')
                                # aria-label often contains sender name at the beginning
                                # Format is usually like "Sender Name, message preview, timestamp"
                                parts = aria_label.split(',')
                                if parts and len(parts[0].strip()) > 0:
                                    potential_sender = parts[0].strip()
                                    # Filter out common UI text
                                    if potential_sender not in ["Inbox", "Messenger", "Chats", "Active", "New message"]:
                                        sender = potential_sender
                                        self.logger.info(f'Sender from aria-label: {sender}')
                        except Exception as e:
                            self.logger.debug(f'Could not get aria-label: {e}')

                        # Strategy 2: Try to find link or strong elements within thread
                        if sender == "Unknown Sender":
                            try:
                                # Look for link elements that typically contain sender name
                                link_selectors = ['a[role="link"]', 'a', 'strong', 'span[dir="auto"]']
                                for selector in link_selectors:
                                    try:
                                        links = thread.locator(selector).all()
                                        for link in links[:3]:  # Check first 3 elements
                                            link_text = link.inner_text(timeout=500)
                                            if link_text and len(link_text.strip()) > 0 and len(link_text.strip()) < 50:
                                                # Check if it's not a timestamp
                                                if not re.match(r'^(Today|Yesterday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+at\s+\d+:\d+', link_text, re.IGNORECASE):
                                                    if not re.match(r'^\d+:\d+', link_text):
                                                        if link_text.strip() not in ["Inbox", "Messenger", "Chats", "Active", "New message"]:
                                                            sender = link_text.strip()
                                                            self.logger.info(f'Sender from {selector}: {sender}')
                                                            break
                                    except:
                                        continue
                                    if sender != "Unknown Sender":
                                        break
                            except Exception as e:
                                self.logger.debug(f'Could not get sender from links: {e}')
                    except Exception as e:
                        self.logger.debug(f'Could not get sender from thread: {e}')

                    thread.click()
                    page.wait_for_timeout(6000)  # Wait longer for messages to load

                    # Take debug screenshot
                    screenshot_path = self.debug_screenshots / f'thread_{checked}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    page.screenshot(path=str(screenshot_path))
                    self.logger.info(f'Debug screenshot saved: {screenshot_path}')

                    # Extract PSID from URL for Graph API
                    psid = None
                    try:
                        current_url = page.url
                        self.logger.info(f'Current URL: {current_url}')
                        # URL format: https://www.facebook.com/messages/t/123456789
                        match = re.search(r'/messages/t/(\d+)', current_url)
                        if match:
                            psid = match.group(1)
                            self.logger.info(f'Extracted PSID: {psid}')
                    except Exception as e:
                        self.logger.warning(f'Could not extract PSID from URL: {e}')

                    # If we still don't have sender, try from the opened conversation
                    if sender == "Unknown Sender":
                        try:
                            # Try getting from conversation header
                            header_selectors = [
                                'h1[dir="auto"]',
                                'span[dir="auto"] strong',
                                'a[role="link"] span',
                                'div[role="heading"]'
                            ]

                            for selector in header_selectors:
                                try:
                                    header_elem = page.locator(selector).first
                                    header_text = header_elem.inner_text(timeout=2000)
                                    if header_text and len(header_text) > 0 and header_text not in ["Inbox", "Messenger", "Chats"]:
                                        sender = header_text
                                        self.logger.info(f'Sender from {selector}: {sender}')
                                        break
                                except:
                                    continue
                        except Exception as e:
                            self.logger.error(f'Failed to get sender name: {e}')

                    # Get latest message - focus on message bubbles only
                    latest_msg = None

                    # Strategy 1: Look for message bubbles with specific attributes
                    try:
                        # Facebook messages are typically in divs with specific roles or data attributes
                        message_selectors = [
                            'div[role="row"] div[dir="auto"]',
                            'div[data-scope="messages_table"] div[dir="auto"]',
                            'div[aria-label*="message"]',
                            'div[class*="message"]'
                        ]

                        for selector in message_selectors:
                            try:
                                message_elements = page.locator(selector).all()
                                if message_elements:
                                    self.logger.info(f'Found {len(message_elements)} elements with selector: {selector}')
                                    # Get last few messages
                                    message_texts = []
                                    for elem in message_elements[-5:]:  # Last 5 messages
                                        try:
                                            text = elem.inner_text(timeout=500)
                                            # Filter out UI elements and empty text
                                            if text and len(text.strip()) > 0 and len(text.strip()) < 1000:
                                                # Skip common UI text
                                                if text.strip() not in ["Customise chat", "Media and files", "Privacy & support", "Search in conversation"]:
                                                    message_texts.append(text.strip())
                                        except:
                                            continue

                                    if message_texts:
                                        latest_msg = " | ".join(message_texts[-3:])  # Last 3 messages
                                        self.logger.info(f'Extracted messages: {latest_msg[:100]}...')
                                        break
                            except:
                                continue
                    except Exception as e:
                        self.logger.error(f'Message extraction failed: {e}')

                    if latest_msg:
                        msg_id = hash(f"{sender}:{latest_msg}")

                        if msg_id not in self.processed_notifications:
                            self.logger.info(f'New message from {sender}: {latest_msg[:50]}...')
                            messages.append({
                                'type': 'message',
                                'id': msg_id,
                                'sender': sender,
                                'psid': psid,  # Add PSID for Graph API
                                'text': latest_msg,
                                'timestamp': datetime.now().isoformat()
                            })
                            self.processed_notifications.add(msg_id)
                        else:
                            already_processed += 1
                            self.logger.info(f'Message already processed, skipping')
                    else:
                        self.logger.error(f'Could not extract any message text')

                except Exception as e:
                    self.logger.error(f'Error processing message: {e}')
                    self.logger.error(f'Traceback: {traceback.format_exc()}')
                    continue

            self.logger.info(f'Messages: checked={checked}, already_processed={already_processed}, new={len(messages)}')

        except Exception as e:
            self.logger.error(f'Error checking messages: {e}')
            self.logger.error(f'Full traceback: {traceback.format_exc()}')

        return messages

    def _send_reply(self, recipient: str, message: str) -> bool:
        """Send a reply to a Facebook message using existing browser session"""
        try:
            self.logger.info(f'Sending reply to {recipient}...')

            # Go to messages
            self.page.goto('https://www.facebook.com/messages', timeout=30000)
            self.page.wait_for_timeout(3000)

            # Search for recipient
            search_selectors = [
                'input[placeholder*="Search"]',
                'input[aria-label*="Search"]',
                'input[type="search"]'
            ]

            search_box = None
            for selector in search_selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        search_box = self.page.locator(selector).first
                        break
                except:
                    continue

            if search_box:
                self.logger.info('Searching for recipient...')
                search_box.fill(recipient)
                self.page.wait_for_timeout(2000)

                # Click first result
                result_selectors = [
                    f'div[role="row"]:has-text("{recipient}")',
                    f'a[href*="/messages/t/"]:has-text("{recipient}")',
                    'div[role="row"]'
                ]

                for selector in result_selectors:
                    try:
                        if self.page.locator(selector).count() > 0:
                            self.page.locator(selector).first.click()
                            self.logger.info('Opened conversation')
                            break
                    except:
                        continue

                self.page.wait_for_timeout(3000)

            # Find message input box - try multiple selectors
            message_input_selectors = [
                'div[contenteditable="true"][aria-label*="Aa"]',  # Facebook uses "Aa" placeholder
                'div[contenteditable="true"][aria-label*="Message"]',
                'div[contenteditable="true"][data-lexical-editor="true"]',  # Lexical editor
                'div[contenteditable="true"][role="textbox"]',
                'div[aria-label*="Message"][contenteditable="true"]',
                'p[data-editor]',  # Alternative editor
                'div[contenteditable="true"]'  # Fallback
            ]

            message_box = None
            for selector in message_input_selectors:
                try:
                    count = self.page.locator(selector).count()
                    self.logger.info(f'Trying selector "{selector}": found {count} elements')
                    if count > 0:
                        message_box = self.page.locator(selector).first
                        self.logger.info(f'Using selector: {selector}')
                        break
                except Exception as e:
                    self.logger.debug(f'Selector "{selector}" failed: {e}')
                    continue

            if not message_box:
                # Take screenshot for debugging
                screenshot_path = self.debug_screenshots / f'send_failed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                self.page.screenshot(path=str(screenshot_path))
                self.logger.error(f'Could not find message input box. Screenshot: {screenshot_path}')
                return False

            # Type message
            self.logger.info('Typing message...')
            message_box.click()
            message_box.fill(message)
            self.page.wait_for_timeout(1000)

            # Send message - try pressing Enter
            message_box.press('Enter')
            self.logger.info('Message sent via Enter key')
            self.page.wait_for_timeout(2000)

            return True

        except Exception as e:
            self.logger.error(f'Error sending reply: {e}')
            return False

    def _process_approved_replies(self):
        """Process approved reply files and send them"""
        try:
            approved_files = list(self.approved.glob('FACEBOOK_REPLY_*.md'))

            if not approved_files:
                return

            self.logger.info(f'Processing {len(approved_files)} approved reply(ies)...')

            for filepath in approved_files:
                try:
                    self.logger.info(f'Processing: {filepath.name}')

                    content = filepath.read_text(encoding='utf-8')

                    # Extract recipient and reply
                    recipient = None
                    reply = None

                    lines = content.split('\n')
                    for i, line in enumerate(lines):
                        if line.startswith('recipient:'):
                            recipient = line.split(':', 1)[1].strip()
                        elif '### Proposed Reply' in line or '### Reply' in line:
                            # Get content after this line until next ##
                            reply_lines = []
                            for j in range(i+1, len(lines)):
                                if lines[j].startswith('##') or lines[j].startswith('---'):
                                    break
                                reply_lines.append(lines[j])
                            reply = '\n'.join(reply_lines).strip()
                            break

                    if not recipient or not reply:
                        self.logger.error('Missing recipient or reply')
                        continue

                    # Send reply using existing browser session
                    success = self._send_reply(recipient, reply)

                    if success:
                        # Move to Done
                        done_path = self.done / filepath.name
                        filepath.rename(done_path)
                        self.logger.info(f'[OK] Reply sent and moved to Done')
                    else:
                        self.logger.error(f'[ERROR] Failed to send reply')

                except Exception as e:
                    self.logger.error(f'Error processing {filepath.name}: {e}')

        except Exception as e:
            self.logger.error(f'Error in _process_approved_replies: {e}')

    def create_action_file(self, item) -> Path:
        """Create action file for Facebook item"""
        # Use microseconds to avoid filename collisions
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        item_type = item['type'].upper()

        if item['type'] == 'notification':
            content = f"""---
type: facebook_notification
source: facebook
created: {item['timestamp']}
priority: medium
status: pending
---

## Facebook Notification

**Received**: {item['timestamp']}

### Content
{item['text']}

## Suggested Actions
- [ ] Review notification
- [ ] Respond if needed
- [ ] Mark as processed

## Notes
Add any relevant notes here.
"""
            filename = f'FACEBOOK_NOTIF_{timestamp}.md'
            filepath = self.needs_action / filename

        else:  # message - create message file for AI processing
            # Sanitize sender name for filename - remove ALL invalid characters
            safe_sender = item['sender']
            # Remove newlines, tabs, and other whitespace first
            safe_sender = ' '.join(safe_sender.split())
            # Remove Windows invalid filename characters
            for char in ['<', '>', ':', '"', '/', '\\', '|', '?', '*', '\n', '\r', '\t', '\xa0']:
                safe_sender = safe_sender.replace(char, '_')
            # Remove any remaining non-printable characters
            safe_sender = ''.join(c if c.isprintable() and c not in ['<', '>', ':', '"', '/', '\\', '|', '?', '*'] else '_' for c in safe_sender)
            # Limit length and strip whitespace
            safe_sender = safe_sender.strip()[:30]
            # Fallback if empty
            if not safe_sender:
                safe_sender = 'unknown_sender'

            # Create message file in Needs_Action for AI reply generation
            content = f"""---
type: facebook_message
source: facebook
sender: {item['sender']}
psid: {item.get('psid', 'unknown')}
created: {item['timestamp']}
status: needs_action
---

## Facebook Message

**From**: {item['sender']}
**PSID**: {item.get('psid', 'unknown')}
**Received**: {item['timestamp']}

### Message Content
{item['text']}

## Next Steps
- Run `/facebook-reply-generator` to generate AI-powered reply
- Or manually create reply in `/Pending_Approval`

## Notes
Add any context or observations here.
"""
            filename = f'FACEBOOK_MSG_{timestamp}_{safe_sender}.md'
            filepath = self.needs_action / filename

            self.logger.info(f'Created message file for AI processing: Sender={item["sender"]}')

        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f'[OK] Created action file: {filename}')
        self.logger.info(f'  Path: {filepath}')
        return filepath


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    session_path = os.getenv('FACEBOOK_SESSION_PATH', 'facebook_session')
    email = os.getenv('FACEBOOK_EMAIL')
    password = os.getenv('FACEBOOK_PASSWORD')

    if not email or not password:
        print('ERROR: FACEBOOK_EMAIL and FACEBOOK_PASSWORD must be set')
        return

    watcher = FacebookWatcher(vault_path, session_path, email, password)

    print('=' * 60)
    print('Facebook Watcher starting...')
    print(f'Vault: {vault_path}')
    print(f'Session: {session_path}')
    print(f'Check interval: {watcher.check_interval} seconds')
    print('=' * 60)
    print('\nInitializing browser...')

    try:
        # Initialize browser once at startup
        watcher._init_browser()

        print('\n[OK] Browser initialized successfully')
        print('[OK] Logged into Facebook')
        print('\nStarting monitoring loop...')
        print('Press Ctrl+C to stop\n')
        print('=' * 60)

        # Start monitoring loop
        watcher.run()
    except KeyboardInterrupt:
        print('\n\nStopping Facebook Watcher...')
    except Exception as e:
        print(f'\n\nERROR: {e}')
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup browser on exit
        print('\nCleaning up...')
        watcher._cleanup_browser()
        print('[OK] Watcher stopped')


if __name__ == '__main__':
    main()





