"""
Instagram Poster - Posts content to Instagram with approval workflow
Part of Personal AI Employee Hackathon 0 - Gold Tier

Updated to use Instagram Graph API for image posting
"""

import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from audit_logger import AuditLogger

# Import Graph API functions
try:
    from instagram_graph_api import post_with_graph_api, check_graph_api_configured
except ImportError:
    post_with_graph_api = None
    check_graph_api_configured = None

# Load environment variables
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class InstagramPoster:
    """Posts content to Instagram with approval workflow"""

    def __init__(self, vault_path: str, session_path: str, email: str, password: str):
        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path)
        self.email = email
        self.password = password
        self.logger = logging.getLogger('InstagramPoster')

        # Folders
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.screenshots = self.vault_path / 'Screenshots'
        self.screenshots.mkdir(exist_ok=True)

    def _take_screenshot(self, page, name: str):
        """Take a screenshot for debugging"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            screenshot_path = self.screenshots / f'{name}_{timestamp}.png'
            page.screenshot(path=str(screenshot_path))
            self.logger.info(f'Screenshot saved: {screenshot_path.name}')
            return screenshot_path
        except Exception as e:
            self.logger.error(f'Failed to take screenshot: {e}')
            return None

    def _ensure_logged_in(self, page):
        """Ensure user is logged into Instagram"""
        try:
            page.goto('https://www.instagram.com/', timeout=60000)
            page.wait_for_load_state('domcontentloaded')
            page.wait_for_timeout(3000)
            self._take_screenshot(page, 'instagram_page_loaded')

            # Check if already logged in
            if page.locator('svg[aria-label="Home"]').count() > 0 or \
               page.locator('[aria-label="New post"]').count() > 0:
                self.logger.info('Already logged in to Instagram')
                self._take_screenshot(page, 'instagram_already_logged_in')
                return

            # Need to log in
            if page.locator('input[name="username"]').is_visible(timeout=5000):
                self.logger.info('Logging in to Instagram...')

                # Fill credentials
                page.locator('input[name="username"]').fill(self.email)
                page.locator('input[name="password"]').fill(self.password)
                page.wait_for_timeout(1000)
                self._take_screenshot(page, 'instagram_credentials_filled')

                # Click login button
                login_selectors = [
                    'button[type="submit"]',
                    'button:has-text("Log in")',
                    'button:has-text("Log In")',
                ]

                clicked = False
                for selector in login_selectors:
                    try:
                        locator = page.locator(selector)
                        if locator.count() > 0:
                            locator.first.click(timeout=10000)
                            clicked = True
                            self.logger.info(f'Clicked login button: {selector}')
                            break
                    except Exception as e:
                        self.logger.debug(f'Selector {selector} failed: {e}')
                        continue

                if not clicked:
                    self._take_screenshot(page, 'instagram_login_button_not_found')
                    raise Exception('Could not find or click login button')

                # Wait for navigation
                page.wait_for_load_state('domcontentloaded')
                page.wait_for_timeout(5000)
                self._take_screenshot(page, 'instagram_after_login')

                # Handle "Save Your Login Info?" prompt
                try:
                    not_now_button = page.locator('button:has-text("Not now")')
                    if not_now_button.is_visible(timeout=3000):
                        not_now_button.click()
                        self.logger.info('Dismissed save login info prompt')
                        page.wait_for_timeout(2000)
                except:
                    pass

                # Handle "Turn on Notifications?" prompt
                try:
                    not_now_button = page.locator('button:has-text("Not Now")')
                    if not_now_button.is_visible(timeout=3000):
                        not_now_button.click()
                        self.logger.info('Dismissed notifications prompt')
                        page.wait_for_timeout(2000)
                except:
                    pass

                self.logger.info('Login successful')
                self._take_screenshot(page, 'instagram_login_successful')

        except Exception as e:
            self.logger.error(f'Instagram login error: {e}')
            raise

    def create_draft(self, content: str, image_url: str = None, post_type: str = 'post') -> Path:
        """Create a draft post for approval"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        image_section = ""
        if image_url:
            image_section = f"""
### Image URL
{image_url}
"""

        draft_content = f"""---
type: instagram_post
post_type: {post_type}
created: {datetime.now().isoformat()}
status: pending_approval
has_image: {bool(image_url)}
---

## Instagram Post Draft

**Type**: {post_type}
**Created**: {datetime.now().isoformat()}
**Method**: {'Graph API (with image)' if image_url else 'Text only (limited)'}
{image_section}
### Caption
{content}

## Approval Instructions
- Review the content above
- Move this file to `/Approved` folder to post
- Move to `/Rejected` folder to cancel

## Notes
Add any modifications or notes here before approving.
{'✅ This post will use Instagram Graph API (official method)' if image_url else '⚠️  Text-only posts have limited support on Instagram'}
"""

        filepath = self.pending_approval / f'INSTAGRAM_POST_{timestamp}.md'
        filepath.write_text(draft_content, encoding='utf-8')

        self.logger.info(f'Instagram draft created: {filepath.name}')
        return filepath

    def post_to_instagram(self, content: str, image_url: str = None, post_type: str = 'post') -> dict:
        """Post content to Instagram using Graph API (preferred) or web automation"""
        result = {
            'success': False,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }

        # Try Graph API first if image URL provided and API is configured
        if image_url and post_with_graph_api and check_graph_api_configured():
            self.logger.info('Using Instagram Graph API for posting')
            try:
                api_result = post_with_graph_api(image_url, content)

                if api_result.get('success'):
                    result['success'] = True
                    result['message'] = f"Posted successfully via Graph API. Media ID: {api_result.get('mediaId')}"
                    result['media_id'] = api_result.get('mediaId')
                    result['method'] = 'graph_api'
                    self.logger.info(result['message'])
                    return result
                else:
                    self.logger.error(f"Graph API failed: {api_result.get('error')}")
                    result['message'] = f"Graph API failed: {api_result.get('error')}"
                    return result

            except Exception as e:
                self.logger.error(f'Graph API error: {e}')
                result['message'] = f'Graph API error: {str(e)}'
                return result

        # Fallback to web automation (limited functionality)
        if not image_url:
            result['message'] = 'Instagram requires images for posts. Please provide an image URL to use Graph API.'
            self.logger.warning(result['message'])
            return result

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                    ],
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080},
                    locale='en-US',
                    timezone_id='America/New_York'
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Ensure logged in
                self._ensure_logged_in(page)

                # Navigate to home
                page.goto('https://www.instagram.com/', timeout=60000)
                page.wait_for_load_state('domcontentloaded')
                page.wait_for_timeout(3000)
                self._take_screenshot(page, 'instagram_home_loaded')

                # Click "New post" button (+ icon)
                try:
                    new_post_selectors = [
                        'svg[aria-label="New post"]',
                        '[aria-label="New post"]',
                        'a[href="#"]:has(svg[aria-label="New post"])',
                        'svg[aria-label="Create"]',
                        '[aria-label="Create"]'
                    ]

                    clicked = False
                    for selector in new_post_selectors:
                        try:
                            locator = page.locator(selector)
                            if locator.count() > 0:
                                # Click the parent link/button if it's an SVG
                                if 'svg' in selector:
                                    parent = locator.first.locator('xpath=..')
                                    parent.click(timeout=10000)
                                else:
                                    locator.first.click(timeout=10000)
                                clicked = True
                                self.logger.info(f'Clicked new post button: {selector}')
                                break
                        except Exception as e:
                            self.logger.debug(f'Selector {selector} failed: {e}')
                            continue

                    if not clicked:
                        self._take_screenshot(page, 'instagram_new_post_not_found')
                        result['message'] = 'Instagram web interface requires image/video upload. Text-only posts not supported via web. Use mobile app or Graph API.'
                        self.logger.warning(result['message'])
                        browser.close()
                        return result

                    page.wait_for_timeout(3000)
                    self._take_screenshot(page, 'instagram_create_modal_opened')

                    # Note: Instagram web requires file upload for posts
                    # Text-only posts are not supported via web interface
                    result['success'] = False
                    result['message'] = 'Instagram web posting requires image/video upload. For text-only posts, use Instagram Graph API or mobile app.'
                    self.logger.warning(result['message'])

                except Exception as e:
                    self._take_screenshot(page, 'instagram_posting_error')
                    result['message'] = f'Instagram posting failed: {str(e)}'
                    self.logger.error(result['message'])

                browser.close()

        except Exception as e:
            result['message'] = f'Browser error: {str(e)}'
            self.logger.error(result['message'])

        return result

    def process_approved_posts(self):
        """Process posts in Approved folder"""
        approved_files = list(self.approved.glob('INSTAGRAM_POST_*.md'))

        for filepath in approved_files:
            self.logger.info(f'Processing approved Instagram post: {filepath.name}')

            try:
                # Read post content
                content_text = filepath.read_text(encoding='utf-8')

                # Extract image URL and caption
                lines = content_text.split('\n')
                image_url = None
                caption_lines = []
                in_caption = False
                in_image_section = False

                for line in lines:
                    if '### Image URL' in line:
                        in_image_section = True
                        in_caption = False
                        continue
                    elif '### Caption' in line or '### Post Content' in line:
                        in_caption = True
                        in_image_section = False
                        continue
                    elif line.startswith('##') and (in_caption or in_image_section):
                        break
                    elif in_image_section and line.strip():
                        image_url = line.strip()
                    elif in_caption:
                        caption_lines.append(line)

                caption = '\n'.join(caption_lines).strip()

                if not caption:
                    self.logger.error('No caption found in post')
                    continue

                # Post to Instagram
                result = self.post_to_instagram(caption, image_url)

                # Log result
                self._log_action(filepath.name, caption, result, image_url)

                # Move to Done
                done_path = self.done / filepath.name
                filepath.rename(done_path)

                self.logger.info(f'Instagram post processed and moved to Done')

            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')

    def _log_action(self, filename: str, content: str, result: dict, image_url: str = None):
        """Log action to audit trail"""
        log_date = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs / f'{log_date}.json'

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'instagram_post',
            'file': filename,
            'content_preview': content[:100] + '...' if len(content) > 100 else content,
            'image_url': image_url,
            'method': result.get('method', 'unknown'),
            'result': result
        }

        # Read existing logs
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text())
            except:
                logs = []

        logs.append(log_entry)

        # Write updated logs
        log_file.write_text(json.dumps(logs, indent=2))


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print('Usage:')
        print('  python instagram_poster.py draft "Your caption" [image_url]')
        print('  python instagram_poster.py process')
        print('')
        print('Examples:')
        print('  python instagram_poster.py draft "Beautiful handmade art!" "https://i.imgur.com/example.jpg"')
        print('  python instagram_poster.py process')
        print('')
        print('Note: Image URL must be publicly accessible via HTTPS')
        print('      Graph API supports JPG/PNG with 1:1, 4:5, or 1.91:1 aspect ratios')
        return

    command = sys.argv[1]

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    session_path = os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session')
    email = os.getenv('INSTAGRAM_EMAIL') or os.getenv('FACEBOOK_EMAIL')
    password = os.getenv('INSTAGRAM_PASSWORD') or os.getenv('FACEBOOK_PASSWORD')

    if not email or not password:
        print('ERROR: INSTAGRAM_EMAIL and INSTAGRAM_PASSWORD must be set')
        print('Or use FACEBOOK_EMAIL/FACEBOOK_PASSWORD if same account')
        return

    poster = InstagramPoster(vault_path, session_path, email, password)

    if command == 'draft':
        if len(sys.argv) < 3:
            print('ERROR: Caption required for draft')
            return

        caption = sys.argv[2]
        image_url = sys.argv[3] if len(sys.argv) > 3 else None

        draft_path = poster.create_draft(caption, image_url)
        print(f'Draft created: {draft_path}')
        print('Review and move to /Approved to post')

        if image_url:
            print(f'[OK] Will use Graph API with image: {image_url}')
        else:
            print('[WARNING] No image URL provided. Instagram requires images for posts.')
            print('          Add image URL as third argument to use Graph API.')

    elif command == 'process':
        print('Processing approved Instagram posts...')

        # Check if Graph API is configured
        if check_graph_api_configured and check_graph_api_configured():
            print('[OK] Instagram Graph API configured')
        else:
            print('[WARNING] Instagram Graph API not configured')
            print('          Set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_BUSINESS_ACCOUNT_ID in .env')

        poster.process_approved_posts()
        print('Done')

    else:
        print(f'Unknown command: {command}')


if __name__ == '__main__':
    main()
