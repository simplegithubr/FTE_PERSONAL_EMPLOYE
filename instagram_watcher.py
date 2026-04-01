"""
Instagram Watcher - Monitors Instagram for notifications and messages
Part of Personal AI Employee Hackathon 0 - Gold Tier
"""

import os
import re
import time
import json
import logging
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

class InstagramWatcher(BaseWatcher):
    """Monitors Instagram for new notifications and messages"""

    def __init__(self, vault_path: str, session_path: str, email: str, password: str, check_interval: int = 180):
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.email = email
        self.password = password
        self.logger = logging.getLogger('InstagramWatcher')

        # CRITICAL FIX: Persist processed notifications to disk
        self.processed_notifications_file = Path(vault_path) / '.processed_instagram_notifications.json'
        processed_data = self._load_processed_notifications()
        self.seen_notifications = processed_data.get('seen_notifications', set())
        self.seen_messages = processed_data.get('seen_messages', set())
        self.replied_messages = processed_data.get('replied_messages', set())

        self.debug_screenshots = Path('debug_screenshots')
        self.debug_screenshots.mkdir(exist_ok=True)

        # Auto-reply settings
        self.auto_reply_enabled = os.getenv('INSTAGRAM_AUTO_REPLY', 'true').lower() == 'true'
        self.daily_reply_limit = int(os.getenv('INSTAGRAM_DAILY_REPLY_LIMIT', '10'))
        self.replies_today = 0
        self.last_reply_date = datetime.now().date()

        # Browser state - will be initialized on first run
        self.playwright = None
        self.browser = None
        self.page = None

    def _load_processed_notifications(self) -> dict:
        """Load processed notification IDs from disk"""
        if self.processed_notifications_file.exists():
            try:
                with open(self.processed_notifications_file, 'r') as f:
                    data = json.load(f)
                    result = {
                        'seen_notifications': set(data.get('seen_notifications', [])),
                        'seen_messages': set(data.get('seen_messages', [])),
                        'replied_messages': set(data.get('replied_messages', []))
                    }
                    total = len(result['seen_notifications']) + len(result['seen_messages'])
                    self.logger.info(f"Loaded {total} processed Instagram items from disk")
                    return result
            except Exception as e:
                self.logger.warning(f"Failed to load processed notifications: {e}")
                return {'seen_notifications': set(), 'seen_messages': set(), 'replied_messages': set()}
        return {'seen_notifications': set(), 'seen_messages': set(), 'replied_messages': set()}

    def _save_processed_notifications(self):
        """Save processed notification IDs to disk"""
        try:
            with open(self.processed_notifications_file, 'w') as f:
                json.dump({
                    'seen_notifications': list(self.seen_notifications),
                    'seen_messages': list(self.seen_messages),
                    'replied_messages': list(self.replied_messages),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
            total = len(self.seen_notifications) + len(self.seen_messages)
            self.logger.debug(f"Saved {total} processed Instagram items to disk")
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
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-gpu',
                        '--disable-software-rasterizer',
                        '--disable-extensions',
                        '--disable-setuid-sandbox',
                        '--start-maximized'  # Start maximized for visibility
                    ],
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080},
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

    def _classify_message_priority(self, sender: str, message: str) -> tuple[str, str]:
        """
        Classify message priority and determine action
        Returns: (priority, reason)
        - 'ignore': Spam/promotional
        - 'low': Auto-reply
        - 'high': Needs approval
        """
        message_lower = message.lower()

        # Ignore spam/promotional
        spam_keywords = ['follow back', 'check out my', 'visit my profile', 'dm for collab',
                        'promotion', 'advertisement', 'buy now', 'limited offer', 'click here',
                        'free followers', 'instagram growth', 'sponsored']
        if any(keyword in message_lower for keyword in spam_keywords):
            return ('ignore', 'Spam/promotional content')

        # Ignore UI elements - exact matches
        ui_exact_matches = ['learn more', 'send message', 'see translation', 'view profile',
                           'reload page', 'start your first note', 'start your first']
        if any(message_lower.strip().startswith(keyword) for keyword in ui_exact_matches):
            return ('ignore', 'UI element, not real message')

        # Ignore if message contains only dots/periods
        if message.replace('.', '').replace('…', '').strip() == '':
            return ('ignore', 'Empty/dots only')

        # Ignore Instagram system messages
        if 'instagram from meta' in message_lower or '© 20' in message:
            return ('ignore', 'System message')

        # High priority - business inquiries
        business_keywords = ['price', 'cost', 'buy', 'purchase', 'order', 'payment', 'interested in',
                            'how much', 'available', 'stock', 'delivery', 'shipping', 'commission',
                            'collaboration', 'work together', 'project', 'hire', 'job', 'booking']
        if any(keyword in message_lower for keyword in business_keywords):
            return ('high', 'Business inquiry detected')

        # High priority - contact info shared
        contact_keywords = ['email', 'phone', 'whatsapp', 'call me', 'contact me', '@gmail', '@yahoo']
        if any(keyword in message_lower for keyword in contact_keywords):
            return ('high', 'Contact information shared')

        # High priority - specific questions
        question_keywords = ['?', 'how', 'what', 'when', 'where', 'which', 'can you', 'could you', 'would you']
        if any(keyword in message_lower for keyword in question_keywords) and len(message) > 20:
            return ('high', 'Specific question asked')

        # Low priority - simple greetings (auto-reply)
        greeting_keywords = ['hi', 'hello', 'hey', 'salam', 'assalam', 'good morning', 'good evening']
        if any(message_lower.startswith(keyword) for keyword in greeting_keywords) and len(message) < 30:
            return ('low', 'Simple greeting')

        # Low priority - short messages (but not too short to be UI elements)
        if 5 <= len(message) < 25:
            return ('low', 'Short message')

        # Default: high priority (better safe than sorry)
        return ('high', 'Default - needs review')

    def _get_auto_reply_message(self, sender: str, message: str) -> str:
        """Generate appropriate auto-reply based on message content"""
        message_lower = message.lower()

        # Greeting responses
        if any(word in message_lower for word in ['hi', 'hello', 'hey', 'salam']):
            return "Hi! Thanks for reaching out. I'll get back to you soon! 😊"

        # Default response
        return "Thanks for your message! I'll respond shortly. 🙏"

    def _send_reply(self, page, message: str) -> bool:
        """Send a reply in the current conversation"""
        try:
            # Reset daily counter if new day
            today = datetime.now().date()
            if today != self.last_reply_date:
                self.replies_today = 0
                self.last_reply_date = today

            # Check daily limit
            if self.replies_today >= self.daily_reply_limit:
                self.logger.warning(f'Daily reply limit reached ({self.daily_reply_limit})')
                return False

            # Take screenshot before sending
            screenshot_path = self.debug_screenshots / f'before_reply_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.debug(f'Screenshot before reply: {screenshot_path}')

            # Find message input field - try multiple selectors
            input_selectors = [
                'div[contenteditable="true"][role="textbox"]',
                'div[contenteditable="true"]',
                'textarea[placeholder*="Message"]',
                'textarea[placeholder*="message"]',
                'textarea[aria-label*="Message"]',
                'div[aria-label*="Message"]',
                'p[data-text="true"]',
            ]

            input_field = None
            for selector in input_selectors:
                try:
                    locator = page.locator(selector)
                    count = locator.count()
                    self.logger.debug(f'Trying input selector "{selector}": found {count} elements')
                    if count > 0:
                        # Try to find the visible one
                        for i in range(count):
                            elem = locator.nth(i)
                            if elem.is_visible(timeout=1000):
                                input_field = elem
                                self.logger.info(f'✓ Found input field with selector: {selector} (element {i})')
                                break
                        if input_field:
                            break
                except Exception as e:
                    self.logger.debug(f'Selector "{selector}" failed: {e}')
                    continue

            if not input_field:
                self.logger.error('Could not find message input field')
                # Log all contenteditable divs for debugging
                try:
                    all_editable = page.locator('[contenteditable="true"]').all()
                    self.logger.debug(f'Found {len(all_editable)} contenteditable elements total')
                except:
                    pass
                return False

            # Click and type message
            input_field.click(timeout=3000)
            page.wait_for_timeout(500)

            # Type character by character for better reliability
            input_field.type(message, delay=50)
            page.wait_for_timeout(1000)

            # Find and click send button
            send_button_selectors = [
                'button[type="submit"]',
                'button:has-text("Send")',
                'div[role="button"]:has-text("Send")',
            ]

            send_button = None
            for selector in send_button_selectors:
                try:
                    locator = page.locator(selector)
                    if locator.count() > 0 and locator.first.is_visible(timeout=1000):
                        send_button = locator.first
                        self.logger.info(f'Found send button with selector: {selector}')
                        break
                except:
                    continue

            if send_button:
                send_button.click(timeout=3000)
                page.wait_for_timeout(2000)
            else:
                # Fallback: press Enter
                self.logger.info('Send button not found, pressing Enter')
                page.keyboard.press('Enter')
                page.wait_for_timeout(2000)

            # Take screenshot after sending
            screenshot_path = self.debug_screenshots / f'after_reply_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.debug(f'Screenshot after reply: {screenshot_path}')

            self.replies_today += 1
            self.logger.info(f'✓ Reply sent successfully ({self.replies_today}/{self.daily_reply_limit} today)')
            return True

        except Exception as e:
            self.logger.error(f'Error sending reply: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')
            return False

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

    def stop(self):
        """Override stop to signal shutdown (browser cleanup happens in watcher thread)"""
        self.logger.info('Instagram watcher stop requested')
        super().stop()  # Set running = False

    def run(self):
        """Override run to add browser initialization and cleanup"""
        try:
            # Initialize browser once at startup
            self._init_browser()

            # Run the base watcher loop
            super().run()
        finally:
            # Cleanup browser on exit
            self._cleanup_browser()

    def _ensure_logged_in(self, page):
        """Ensure user is logged into Instagram - with manual login support"""
        try:
            page.goto('https://www.instagram.com/', timeout=60000)
            page.wait_for_load_state('domcontentloaded')
            page.wait_for_timeout(5000)

            # Take screenshot to see current state
            screenshot_path = self.debug_screenshots / f'login_check_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Login check screenshot: {screenshot_path}')

            # Check if already logged in - try multiple indicators
            logged_in_indicators = [
                'svg[aria-label="Home"]',
                'svg[aria-label="ہوم"]',  # Urdu
                'a[href="/"]',
                '[role="navigation"]',
                'input[placeholder*="Search"]',
                'input[placeholder*="تلاش"]',  # Urdu search
            ]

            is_logged_in = False
            for indicator in logged_in_indicators:
                count = page.locator(indicator).count()
                if count > 0:
                    self.logger.info(f'Logged in detected via: {indicator} ({count} elements)')
                    is_logged_in = True
                    break

            if is_logged_in:
                self.logger.info('✓ Already logged in to Instagram')
                return

            # Check if on login page
            if page.locator('input[name="username"]').count() > 0:
                self.logger.warning('=' * 60)
                self.logger.warning('NOT LOGGED IN - Manual login required!')
                self.logger.warning('=' * 60)
                self.logger.warning('Please login manually in the browser window.')
                self.logger.warning('After login, the script will continue automatically.')
                self.logger.warning('Waiting for login... (checking every 10 seconds)')
                self.logger.warning('=' * 60)

                # Wait for manual login (check every 10 seconds for up to 5 minutes)
                for attempt in range(30):  # 30 * 10 = 300 seconds = 5 minutes
                    time.sleep(10)

                    # Check if logged in now
                    for indicator in logged_in_indicators:
                        if page.locator(indicator).count() > 0:
                            self.logger.info('✓ Login detected! Continuing...')
                            page.wait_for_timeout(3000)

                            # Dismiss any prompts
                            self._dismiss_prompts(page)
                            return

                    self.logger.info(f'Still waiting for login... ({attempt + 1}/30)')

                raise Exception('Login timeout - user did not login within 5 minutes')

            # If we're here, might be on verification or other page
            self.logger.warning('Unknown page state - please check browser window')
            self.logger.warning(f'Current URL: {page.url}')
            self.logger.warning('Waiting 30 seconds for manual intervention...')
            time.sleep(30)

        except Exception as e:
            self.logger.error(f'Instagram login error: {e}')
            raise

    def _dismiss_prompts(self, page):
        """Dismiss Instagram prompts (notifications, save login, etc)"""
        prompt_texts = [
            'Not now', 'Not Now', 'نہیں', 'Later', 'بعد میں',
            'Turn On', 'Turn on', 'آن کریں'
        ]

        for text in prompt_texts:
            try:
                buttons = page.locator(f'button:has-text("{text}")').all()
                for btn in buttons:
                    try:
                        if btn.is_visible(timeout=2000):
                            btn.click(timeout=2000)
                            self.logger.info(f'Dismissed prompt: {text}')
                            page.wait_for_timeout(1000)
                    except:
                        pass
            except:
                pass

    def _check_notifications(self, page) -> list:
        """Check for new notifications"""
        notifications = []

        try:
            # Take screenshot before attempting
            screenshot_path = self.debug_screenshots / f'before_notif_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Pre-notification screenshot: {screenshot_path}')

            # Try to find notification icon - multiple strategies
            notif_selectors = [
                'svg[aria-label="Notifications"]',
                'svg[aria-label="اطلاعات"]',  # Urdu
                '[aria-label="Notifications"]',
                '[aria-label="اطلاعات"]',
                'a[href*="/notifications"]',
                'a[href="#"]',  # Sometimes notifications is just a link
            ]

            # Also try finding by position in nav (usually 4th or 5th item)
            nav_links = page.locator('nav a').all()
            self.logger.info(f'Found {len(nav_links)} navigation links')

            clicked = False

            # Strategy 1: Try specific selectors
            for selector in notif_selectors:
                try:
                    locator = page.locator(selector)
                    count = locator.count()
                    self.logger.info(f'Trying selector "{selector}": found {count} elements')
                    if count > 0:
                        if 'svg' in selector:
                            parent = locator.first.locator('xpath=..')
                            parent.click(timeout=5000)
                        else:
                            locator.first.click(timeout=5000)
                        clicked = True
                        self.logger.info(f'✓ Clicked notifications via: {selector}')
                        break
                except Exception as e:
                    self.logger.debug(f'Selector "{selector}" failed: {e}')
                    continue

            # Strategy 2: Try clicking nav links by position (4th link is often notifications)
            if not clicked and len(nav_links) >= 4:
                try:
                    self.logger.info('Trying to click 4th nav link (likely notifications)...')
                    nav_links[3].click(timeout=5000)
                    clicked = True
                    self.logger.info('✓ Clicked 4th nav link')
                except Exception as e:
                    self.logger.debug(f'4th nav link click failed: {e}')

            if not clicked:
                self.logger.warning('❌ Could not find or click notifications icon')
                # Log all nav links for debugging
                for idx, link in enumerate(nav_links[:8]):
                    try:
                        href = link.get_attribute('href')
                        self.logger.debug(f'Nav link {idx}: {href}')
                    except:
                        pass
                return notifications

            page.wait_for_timeout(4000)

            # Take screenshot after clicking
            screenshot_path = self.debug_screenshots / f'after_notif_click_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Post-click screenshot: {screenshot_path}')

            # Look for notification items - try multiple selectors
            notif_items = page.locator('[role="menuitem"]').all()
            self.logger.info(f'Found {len(notif_items)} notification items with [role="menuitem"]')

            if len(notif_items) == 0:
                # Try alternative selectors
                notif_items = page.locator('div[role="button"]').all()
                self.logger.info(f'Trying alternative: found {len(notif_items)} items with div[role="button"]')

            if len(notif_items) == 0:
                # Try even more alternatives
                notif_items = page.locator('div[class*="notification"]').all()
                self.logger.info(f'Trying class-based: found {len(notif_items)} items')

            if len(notif_items) == 0:
                # Last resort: get all clickable divs in the notification area
                notif_items = page.locator('div[tabindex="0"]').all()
                self.logger.info(f'Trying tabindex: found {len(notif_items)} items')

            # Filter out UI elements
            ui_keywords = ['all', 'comments', 'follow', 'likes', 'mentions', 'from meta', 'send message', 'start your first', 'more', 'see all', 'view all', 'see translation', 'translate', 'show original']

            for idx, item in enumerate(notif_items[:10]):  # Check first 10 notifications
                try:
                    text = item.inner_text().strip()

                    # Skip empty or very short text
                    if not text or len(text) < 3:
                        continue

                    # Skip UI elements
                    text_lower = text.lower()
                    if any(keyword in text_lower for keyword in ui_keywords):
                        self.logger.debug(f'Skipping UI element: {text[:50]}')
                        continue

                    # Skip if it's just dots or ellipsis
                    if text.strip() in ['...', '…', '.']:
                        continue

                    # Skip if text ends with "..." (likely a UI button)
                    if text.endswith('...'):
                        self.logger.debug(f'Skipping button/link: {text[:50]}')
                        continue

                    self.logger.debug(f'Notification {idx+1}: {text[:50]}...')
                    notif_id = hash(text)

                    if notif_id not in self.seen_notifications:
                        self.logger.info(f'NEW notification detected: {text[:80]}...')
                        notifications.append({
                            'text': text,
                            'id': notif_id
                        })
                        self.seen_notifications.add(notif_id)
                    else:
                        self.logger.debug(f'Notification already seen, skipping')
                except Exception as e:
                    self.logger.debug(f'Error processing notification item {idx+1}: {e}')
                    continue

            # Close notifications panel
            page.keyboard.press('Escape')
            page.wait_for_timeout(1000)

        except Exception as e:
            self.logger.error(f'Error checking notifications: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')

        return notifications

    def _check_messages(self, page) -> list:
        """Check for new messages"""
        messages = []

        try:
            # Take screenshot before attempting
            screenshot_path = self.debug_screenshots / f'before_msg_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Pre-messages screenshot: {screenshot_path}')

            # Try to find messages icon - multiple strategies
            msg_selectors = [
                'svg[aria-label="Direct"]',
                'svg[aria-label="براہ راست"]',  # Urdu
                '[aria-label="Direct"]',
                '[aria-label="براہ راست"]',
                'svg[aria-label="Messenger"]',
                'svg[aria-label="میسنجر"]',  # Urdu
                '[aria-label="Messenger"]',
                'svg[aria-label="Messages"]',
                '[aria-label="Messages"]',
                'a[href*="/direct"]',
            ]

            # Also try finding by position in nav
            nav_links = page.locator('nav a').all()
            self.logger.info(f'Found {len(nav_links)} navigation links')

            clicked = False

            # Strategy 1: Try specific selectors
            for selector in msg_selectors:
                try:
                    locator = page.locator(selector)
                    count = locator.count()
                    self.logger.info(f'Trying selector "{selector}": found {count} elements')
                    if count > 0:
                        if 'svg' in selector:
                            parent = locator.first.locator('xpath=..')
                            parent.click(timeout=5000)
                        else:
                            locator.first.click(timeout=5000)
                        clicked = True
                        self.logger.info(f'✓ Clicked messages via: {selector}')
                        break
                except Exception as e:
                    self.logger.debug(f'Selector "{selector}" failed: {e}')
                    continue

            # Strategy 2: Try clicking nav links by position (5th link is often messages)
            if not clicked and len(nav_links) >= 5:
                try:
                    self.logger.info('Trying to click 5th nav link (likely messages)...')
                    nav_links[4].click(timeout=5000)
                    clicked = True
                    self.logger.info('✓ Clicked 5th nav link')
                except Exception as e:
                    self.logger.debug(f'5th nav link click failed: {e}')

            # Strategy 3: Try direct navigation to /direct/inbox
            if not clicked:
                try:
                    self.logger.info('Trying direct navigation to /direct/inbox...')
                    page.goto('https://www.instagram.com/direct/inbox/', timeout=15000)
                    page.wait_for_timeout(3000)
                    clicked = True
                    self.logger.info('✓ Navigated to messages via URL')
                except Exception as e:
                    self.logger.debug(f'Direct navigation failed: {e}')

            if not clicked:
                self.logger.warning('❌ Could not find or click messages icon')
                return messages

            page.wait_for_timeout(5000)

            # Take screenshot after clicking
            screenshot_path = self.debug_screenshots / f'after_msg_click_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Post-click screenshot: {screenshot_path}')

            # Look for conversation threads
            # Try to find actual conversation items, not UI buttons
            conversation_selectors = [
                'div[role="listitem"]',
                'a[role="link"]',  # Conversations are often links
            ]

            conversation_items = []
            for selector in conversation_selectors:
                items = page.locator(selector).all()
                if len(items) > 0:
                    self.logger.info(f'Found {len(items)} conversations with selector: {selector}')
                    conversation_items = items
                    break

            if len(conversation_items) == 0:
                self.logger.warning('No conversation items found')
                return messages

            # Check first 4 conversations for new messages
            checked_count = 0
            for idx, conversation in enumerate(conversation_items[:10]):  # Check more conversations
                # Check if we should stop
                if not self.running:
                    self.logger.info('Stop signal received, aborting message check')
                    break

                try:
                    # Get preview text and extract sender
                    preview_text = ""
                    sender = "Unknown"

                    try:
                        # Try to find sender name in child elements first
                        sender_found = False

                        # Try multiple selectors for sender name
                        sender_selectors = [
                            'span[dir="auto"]',
                            'div[dir="auto"]',
                            'span',
                            'div'
                        ]

                        for selector in sender_selectors:
                            try:
                                elements = conversation.locator(selector).all()
                                for elem in elements[:5]:  # Check first 5 elements
                                    text = elem.inner_text().strip()
                                    # Skip empty, dots, or very short text
                                    if text and text not in ['...', '…', '.'] and len(text) >= 2:
                                        # Check if it looks like a username
                                        if 2 <= len(text) <= 30 and any(c.isalpha() for c in text):
                                            # Skip UI elements
                                            ui_elements = ['reels', 'messages', 'search', 'explore', 'home',
                                                          'notifications', 'create', 'profile', 'more']
                                            if text.lower() not in ui_elements:
                                                sender = text
                                                sender_found = True
                                                self.logger.info(f'✓ Found sender: {sender}')
                                                break
                            except:
                                continue

                            if sender_found:
                                break

                        # If still no sender found, skip this conversation
                        if not sender_found or sender == "Unknown":
                            self.logger.debug(f'Could not find valid sender for conversation {idx+1}')
                            continue

                    except Exception as e:
                        self.logger.debug(f'Could not extract sender: {e}')
                        continue

                    # Skip if sender is still Unknown
                    if sender == "Unknown":
                        self.logger.debug(f'Skipping conversation {idx+1}: Unknown sender')
                        continue

                    self.logger.info(f'Opening conversation {idx+1} with {sender}...')

                    # Click on conversation to open it
                    conversation.click(timeout=5000)
                    page.wait_for_timeout(4000)

                    checked_count += 1

                    # Extract thread ID from URL for Graph API
                    thread_id = None
                    try:
                        current_url = page.url
                        self.logger.info(f'Current URL: {current_url}')
                        # URL format: https://www.instagram.com/direct/t/123456789
                        match = re.search(r'/direct/t/(\d+)', current_url)
                        if match:
                            thread_id = match.group(1)
                            self.logger.info(f'Extracted thread ID: {thread_id}')
                    except Exception as e:
                        self.logger.warning(f'Could not extract thread ID from URL: {e}')

                    # Take debug screenshot
                    screenshot_path = self.debug_screenshots / f'conv_{sender}_{datetime.now().strftime("%H%M%S")}.png'
                    page.screenshot(path=str(screenshot_path))
                    self.logger.debug(f'Screenshot: {screenshot_path}')

                    # Extract the latest message from the conversation
                    # Messages are usually in divs with specific attributes
                    message_text = self._extract_latest_message(page)

                    if message_text:
                        # Classify message priority
                        priority, reason = self._classify_message_priority(sender, message_text)
                        self.logger.info(f'Message priority: {priority} - {reason}')

                        # Create unique ID from sender + message
                        msg_id = hash(f"{sender}:{message_text}")

                        if msg_id not in self.seen_messages:
                            self.logger.info(f'NEW message from {sender}: {message_text[:60]}...')

                            # Handle based on priority
                            if priority == 'ignore':
                                self.logger.info(f'Ignoring message: {reason}')
                                self.seen_messages.add(msg_id)
                                # Don't add to messages list, just skip

                            elif priority == 'low' and self.auto_reply_enabled:
                                # Auto-reply for low priority
                                if msg_id not in self.replied_messages:
                                    reply_text = self._get_auto_reply_message(sender, message_text)
                                    self.logger.info(f'Attempting auto-reply: "{reply_text}"')

                                    if self._send_reply(page, reply_text):
                                        self.replied_messages.add(msg_id)
                                        self.logger.info(f'✓ Auto-replied to {sender}')

                                        # Log the interaction
                                        messages.append({
                                            'text': f"From: {sender}\n\nMessage: {message_text}\n\n[AUTO-REPLIED]: {reply_text}",
                                            'sender': sender,
                                            'message': message_text,
                                            'thread_id': thread_id,
                                            'id': msg_id,
                                            'priority': priority,
                                            'auto_replied': True,
                                            'reply_text': reply_text
                                        })
                                    else:
                                        self.logger.warning(f'Failed to auto-reply, creating approval file instead')
                                        # If auto-reply fails, treat as high priority
                                        messages.append({
                                            'text': f"From: {sender}\n\nMessage: {message_text}",
                                            'sender': sender,
                                            'message': message_text,
                                            'thread_id': thread_id,
                                            'id': msg_id,
                                            'priority': 'high',
                                            'auto_replied': False
                                        })
                                else:
                                    self.logger.info(f'Already replied to this message')

                                self.seen_messages.add(msg_id)

                            elif priority == 'high':
                                # High priority - needs approval
                                self.logger.info(f'High priority message - creating approval file')
                                messages.append({
                                    'text': f"From: {sender}\n\nMessage: {message_text}",
                                    'sender': sender,
                                    'message': message_text,
                                    'thread_id': thread_id,
                                    'id': msg_id,
                                    'priority': priority,
                                    'auto_replied': False
                                })
                                self.seen_messages.add(msg_id)

                        else:
                            self.logger.debug(f'Message from {sender} already seen')
                    else:
                        self.logger.warning(f'Could not extract message text from conversation with {sender}')

                    # Go back to message list
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(2000)

                    # Stop after checking 4 conversations
                    if checked_count >= 4:
                        break

                except Exception as e:
                    error_msg = str(e)
                    # Check if browser was closed (shutdown in progress)
                    if 'closed' in error_msg.lower() or 'target' in error_msg.lower():
                        self.logger.info(f'Browser closed during conversation processing, stopping gracefully')
                        return messages  # Return what we have so far

                    self.logger.error(f'Error processing conversation {idx+1}: {e}')
                    # Try to go back to message list
                    try:
                        page.keyboard.press('Escape')
                        page.wait_for_timeout(1000)
                    except:
                        pass
                    continue

            self.logger.info(f'Checked {checked_count} conversations, found {len(messages)} new messages')

            # Go back to home
            page.goto('https://www.instagram.com/', timeout=30000)
            page.wait_for_timeout(2000)

        except Exception as e:
            self.logger.error(f'Error checking messages: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')

        return messages

    def _extract_sender_from_header(self, page) -> str:
        """Extract sender name from conversation header"""
        try:
            # Wait a bit for header to load
            page.wait_for_timeout(2000)

            # Strategy 1: Get from URL if it contains username
            try:
                url = page.url
                self.logger.debug(f'Current URL: {url}')
                # Instagram DM URLs can be: /direct/t/THREAD_ID or /direct/inbox/
                # Username might be in the page, not URL
            except:
                pass

            # Strategy 2: Try to get from page title
            try:
                title = page.title()
                self.logger.debug(f'Page title: {title}')
                if title and ' • ' in title:
                    sender = title.split(' • ')[0].strip()
                    # Remove notification badge count like "(1) " or "(12) "
                    import re
                    sender = re.sub(r'^\(\d+\)\s*', '', sender)
                    # Skip if it's generic text
                    if sender and len(sender) > 2 and sender.lower() not in ['instagram', 'direct', 'messages', 'chat']:
                        self.logger.info(f'Found sender in title: {sender}')
                        return sender
            except Exception as e:
                self.logger.debug(f'Title extraction failed: {e}')

            # Strategy 3: Get all text from header and log it
            try:
                header = page.locator('header').first
                if header:
                    header_html = header.inner_html()
                    header_text = header.inner_text()
                    self.logger.debug(f'Header text (first 300 chars): {header_text[:300]}')

                    # Try to find username pattern in header text
                    # Instagram usernames: 1-30 chars, letters, numbers, periods, underscores
                    import re
                    # Look for @username pattern or standalone username
                    username_patterns = [
                        r'@([a-zA-Z0-9._]{1,30})',  # @username
                        r'^([a-zA-Z0-9._]{3,30})$',  # standalone username
                    ]

                    lines = [l.strip() for l in header_text.split('\n') if l.strip()]
                    self.logger.debug(f'Header lines: {lines[:10]}')

                    for line in lines[:5]:  # Check first 5 lines
                        for pattern in username_patterns:
                            match = re.search(pattern, line)
                            if match:
                                username = match.group(1) if '@' in pattern else match.group(0)
                                if username.lower() not in ['home', 'search', 'explore', 'reels', 'messages', 'notifications', 'create', 'profile', 'more']:
                                    self.logger.info(f'Found username via regex: {username}')
                                    return username
            except Exception as e:
                self.logger.debug(f'Header text extraction failed: {e}')

            # Strategy 4: Try specific selectors
            header_selectors = [
                'header h1',
                'header a[href^="/"] span',
                'header div[dir="auto"]',
                'header span[dir="auto"]',
            ]

            skip_texts = ['home', 'search', 'explore', 'reels', 'messages', 'notifications', 'create', 'profile', 'more', 'inbox', 'details', 'info', 'active', 'message', 'view profile', 'audio call', 'video call', 'mute', 'unmute', 'block', 'report']

            for selector in header_selectors:
                try:
                    elements = page.locator(selector).all()
                    self.logger.debug(f'Selector "{selector}" found {len(elements)} elements')
                    for idx, elem in enumerate(elements[:15]):
                        try:
                            text = elem.inner_text().strip()
                            if text and len(text) > 0:
                                self.logger.debug(f'  Element {idx}: "{text[:50]}"')
                                # Valid username: 1-30 chars
                                if 1 <= len(text) <= 30:
                                    # Skip common UI text
                                    if text.lower() not in skip_texts and not any(skip in text.lower() for skip in skip_texts):
                                        # Additional validation: not just numbers or special chars
                                        if any(c.isalpha() for c in text):
                                            self.logger.info(f'Found sender in header ({selector}): {text}')
                                            return text
                        except:
                            continue
                except Exception as e:
                    self.logger.debug(f'Selector "{selector}" failed: {e}')
                    continue

            self.logger.warning('Could not extract sender from header')
            return "Unknown"

        except Exception as e:
            self.logger.error(f'Error extracting sender: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')
            return "Unknown"

    def _extract_latest_message(self, page) -> str:
        """Extract the latest message from an open conversation"""
        try:
            # UI elements to skip
            ui_keywords = ['follow', 'send message', 'seen', 'delivered', 'sent', 'message', 'info', 'view profile', 'audio call', 'video call', 'mute', 'unmute', 'block', 'report', 'details', 'active', 'typing', 'learn more', 'reload page', 'see translation', 'show original']

            # Try multiple strategies to get message content

            # Strategy 1: Look for message text in divs
            message_divs = page.locator('div[dir="auto"]').all()

            # Get last few divs (latest messages)
            candidates = []
            for div in reversed(message_divs[-15:]):
                try:
                    text = div.inner_text().strip()

                    # Skip empty or very short
                    if not text or len(text) < 3:
                        continue

                    # Skip UI elements
                    text_lower = text.lower()
                    if any(keyword in text_lower for keyword in ui_keywords):
                        continue

                    # Skip if it's ONLY "..." (but "text..." is ok)
                    if text in ['...', '…', '.']:
                        continue

                    # Valid message should have some substance
                    if 3 <= len(text) < 1000:
                        candidates.append(text)
                except:
                    continue

            # Return the longest candidate (likely the actual message, not a button)
            if candidates:
                # Sort by length and return longest
                candidates.sort(key=len, reverse=True)
                best_candidate = candidates[0]

                # Final validation: should have at least one letter
                if any(c.isalpha() for c in best_candidate):
                    return best_candidate

            # Strategy 2: Get all visible text from main content area
            try:
                main_content = page.locator('[role="main"]').first
                if main_content:
                    all_text = main_content.inner_text()
                    lines = [l.strip() for l in all_text.split('\n') if l.strip()]

                    # Filter and find best candidate
                    valid_lines = []
                    for line in reversed(lines[-15:]):
                        if len(line) < 3:
                            continue

                        line_lower = line.lower()
                        if any(keyword in line_lower for keyword in ui_keywords):
                            continue

                        if line in ['...', '…', '.']:
                            continue

                        if 3 <= len(line) < 1000 and any(c.isalpha() for c in line):
                            valid_lines.append(line)

                    if valid_lines:
                        # Return longest
                        valid_lines.sort(key=len, reverse=True)
                        return valid_lines[0]
            except:
                pass

            return None

        except Exception as e:
            self.logger.error(f'Error extracting message: {e}')
            return None

    def check_for_updates(self) -> list:
        """Check Instagram for new notifications and messages"""
        updates = []

        try:
            # Use existing browser instance
            if not self.browser or not self.page:
                self.logger.warning('Browser not initialized, reinitializing...')
                self._init_browser()

            # Verify browser is still alive
            try:
                self.page.goto('https://www.instagram.com/', timeout=15000)
                self.page.wait_for_timeout(2000)
            except Exception as e:
                self.logger.warning(f'Browser connection lost: {e}')
                self._cleanup_browser()
                self._init_browser()

            # Check notifications
            self.logger.info('Checking notifications...')
            try:
                notifications = self._check_notifications(self.page)
                self.logger.info(f'Found {len(notifications)} new notification(s)')
                for notif in notifications:
                    updates.append({
                        'type': 'notification',
                        'content': notif['text'],
                        'id': notif['id']
                    })
            except Exception as e:
                self.logger.error(f'Error checking notifications: {e}')

            # Check messages
            self.logger.info('Checking messages...')
            try:
                messages = self._check_messages(self.page)
                self.logger.info(f'Found {len(messages)} new message(s)')
                for msg in messages:
                    updates.append({
                        'type': 'message',
                        'content': msg['text'],
                        'id': msg['id']
                    })
            except Exception as e:
                self.logger.error(f'Error checking messages: {e}')

            self.logger.info(f'Check complete: {len(updates)} total new items')

            # CRITICAL FIX: Save processed notifications to disk after each check
            if updates:
                self._save_processed_notifications()
                total = len(self.seen_notifications) + len(self.seen_messages)
                self.logger.info(f"Saved {total} processed Instagram items to disk")

        except Exception as e:
            self.logger.error(f'Critical error in check_for_updates: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')
            # Cleanup and will reinitialize on next check
            self._cleanup_browser()

        return updates

    def create_action_file(self, update: dict) -> Path:
        """Create action file for Instagram update"""
        # Use microseconds to avoid filename collisions
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')

        if update['type'] == 'notification':
            filename = f'INSTAGRAM_NOTIF_{timestamp}.md'
            title = 'Instagram Notification'
            folder = self.needs_action

            content = f"""---
type: instagram_{update['type']}
created: {datetime.now().isoformat()}
status: needs_action
priority: medium
---

## {title}

**Detected**: {datetime.now().isoformat()}
**Type**: {update['type']}

### Content
{update['content']}

## Suggested Actions
- Review the {update['type']}
- Respond if necessary
- Mark as read

## Notes
Add any context or decisions here.
"""

        else:  # message
            priority = update.get('priority', 'high')
            auto_replied = update.get('auto_replied', False)
            sender = update.get('sender', 'Unknown')
            thread_id = update.get('thread_id', 'unknown')
            message_content = update.get('message', update.get('content', 'N/A'))

            if auto_replied:
                # Auto-replied messages go to Done folder with log
                filename = f'INSTAGRAM_AUTO_REPLY_{timestamp}.md'
                title = 'Instagram Auto-Reply (Completed)'
                folder = self.vault_path / 'Done'
                folder.mkdir(exist_ok=True)

                content = f"""---
type: instagram_message
created: {datetime.now().isoformat()}
status: completed
priority: low
auto_replied: true
sender: {sender}
thread_id: {thread_id}
---

## {title}

**Detected**: {datetime.now().isoformat()}
**Sender**: {sender}
**Thread ID**: {thread_id}
**Priority**: Low (Auto-handled)

### Original Message
{message_content}

### Auto-Reply Sent
{update.get('reply_text', 'N/A')}

## Notes
This message was automatically handled by the Instagram Watcher.
No further action required.
"""

            elif priority == 'high':
                # High priority goes to Pending_Approval
                filename = f'INSTAGRAM_MSG_{timestamp}.md'
                title = 'Instagram Message (Needs Approval)'
                folder = self.vault_path / 'Pending_Approval'
                folder.mkdir(exist_ok=True)

                content = f"""---
type: instagram_message
created: {datetime.now().isoformat()}
status: pending_approval
priority: high
sender: {sender}
thread_id: {thread_id}
---

## {title}

**Detected**: {datetime.now().isoformat()}
**Sender**: {sender}
**Thread ID**: {thread_id}
**Priority**: High - Requires Review

### Message Content
{message_content}

## Suggested Reply Options

### Option 1: Professional Response
"Thank you for reaching out! I appreciate your interest. Let me get back to you with more details shortly."

### Option 2: Quick Acknowledgment
"Hi! Thanks for your message. I'll respond to this soon!"

### Option 3: Custom Reply
[Write your custom reply here]

## Instructions
1. Review the message above
2. Choose a reply option or write custom reply
3. Move this file to `/Approved` folder to send
4. Or move to `/Rejected` to ignore

## Notes
Add any context or decisions here.
"""

            else:
                # Medium priority goes to Needs_Action
                filename = f'INSTAGRAM_MSG_{timestamp}.md'
                title = 'Instagram Message'
                folder = self.needs_action

                content = f"""---
type: instagram_message
created: {datetime.now().isoformat()}
status: needs_action
priority: medium
sender: {sender}
thread_id: {thread_id}
---

## {title}

**Detected**: {datetime.now().isoformat()}
**Sender**: {sender}
**Thread ID**: {thread_id}

### Message Content
{message_content}

## Suggested Actions
- Review the message
- Respond if necessary
- Mark as handled

## Notes
Add any context or decisions here.
"""

        filepath = folder / filename
        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f'Created action file: {filename} in {folder.name}/')
        return filepath


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    session_path = os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session')
    email = os.getenv('INSTAGRAM_EMAIL') or os.getenv('FACEBOOK_EMAIL')
    password = os.getenv('INSTAGRAM_PASSWORD') or os.getenv('FACEBOOK_PASSWORD')
    check_interval = int(os.getenv('INSTAGRAM_CHECK_INTERVAL', '180'))

    if not email or not password:
        print('ERROR: INSTAGRAM_EMAIL and INSTAGRAM_PASSWORD must be set')
        print('Or use FACEBOOK_EMAIL/FACEBOOK_PASSWORD if same account')
        return

    watcher = InstagramWatcher(
        vault_path=vault_path,
        session_path=session_path,
        email=email,
        password=password,
        check_interval=check_interval
    )

    print('=' * 60)
    print('Instagram Watcher - Gold Tier')
    print('=' * 60)
    print(f'Vault: {vault_path}')
    print(f'Session: {session_path}')
    print(f'Check Interval: {check_interval} seconds')
    print('=' * 60)
    print('Starting watcher... Press Ctrl+C to stop')
    print()

    try:
        # Start monitoring loop (browser init/cleanup handled in run())
        watcher.run()
    except KeyboardInterrupt:
        print('\nStopping Instagram Watcher...')
        watcher.stop()


if __name__ == '__main__':
    main()




