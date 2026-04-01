"""
LinkedIn Poster - Debug Version
Automated LinkedIn posting using Playwright with enhanced debugging
"""
import os
import time
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Playwright not installed. Run: pip install playwright && playwright install")
    exit(1)

class LinkedInPoster:
    """Automates LinkedIn posting using Playwright"""

    def __init__(self, vault_path: str, session_path: str = 'linkedin_session'):
        """
        Initialize LinkedIn poster

        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to store browser session
        """
        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'

        # Ensure directories exist
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.approved.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)

    def create_post_draft(self, content: str, reason: str = "Business update") -> Path:
        """
        Create a LinkedIn post draft for approval

        Args:
            content: Post content
            reason: Reason for posting

        Returns:
            Path to approval request file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_POST_{timestamp}.md'

        approval_content = f"""---
type: linkedin_post
action: post_to_linkedin
created: {datetime.now().isoformat()}
status: pending_approval
priority: medium
expires: {datetime.now().replace(hour=23, minute=59).isoformat()}
---

## LinkedIn Post Approval Required

### Post Content
```
{content}
```

### Details
- **Reason**: {reason}
- **Character Count**: {len(content)}
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### To Approve
Move this file to `/Approved` folder.

### To Reject
Move this file to `/Rejected` folder.

### Notes
Add any modifications or comments here before approving.
"""

        filepath = self.pending_approval / filename
        filepath.write_text(approval_content, encoding='utf-8')

        return filepath

    def post_to_linkedin(self, content: str, email: str = None, password: str = None) -> bool:
        """
        Post content to LinkedIn using Playwright

        Args:
            content: Post content
            email: LinkedIn email (optional if session exists)
            password: LinkedIn password (optional if session exists)

        Returns:
            True if successful, False otherwise
        """
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context (saves session)
                if self.session_path.exists():
                    browser = p.chromium.launch_persistent_context(
                        str(self.session_path),
                        headless=False,  # Keep visible for debugging
                        args=['--disable-blink-features=AutomationControlled']
                    )
                    page = browser.pages[0] if browser.pages else browser.new_page()
                else:
                    browser = p.chromium.launch_persistent_context(
                        str(self.session_path),
                        headless=False
                    )
                    page = browser.new_page()

                # Navigate to LinkedIn
                print("[INFO] Navigating to LinkedIn...")
                page.goto('https://www.linkedin.com/feed/')
                page.wait_for_timeout(3000)

                # Check if login is needed
                if 'login' in page.url or 'authwall' in page.url:
                    if not email or not password:
                        print("[ERROR] LinkedIn login required but credentials not provided")
                        browser.close()
                        return False

                    print("[INFO] Logging into LinkedIn...")

                    # Login
                    page.fill('input[name="session_key"]', email)
                    page.fill('input[name="session_password"]', password)
                    page.click('button[type="submit"]')
                    page.wait_for_timeout(5000)

                    # Check for 2FA or verification
                    if 'checkpoint' in page.url or 'challenge' in page.url:
                        print("[WARNING] LinkedIn requires verification. Please complete manually.")
                        print("Press Enter after completing verification...")
                        input()

                # Wait for feed to load
                print("[INFO] Waiting for feed to load...")
                page.wait_for_selector('body', timeout=30000)
                page.wait_for_timeout(2000)
                print("[INFO] LinkedIn feed loaded")

                # Debug: Take screenshot
                screenshot_path = Path('linkedin_debug.png')
                page.screenshot(path=str(screenshot_path))
                print(f"[DEBUG] Screenshot saved to: {screenshot_path}")

                # Debug: Print page title
                print(f"[DEBUG] Page title: {page.title()}")
                print(f"[DEBUG] Page URL: {page.url}")

                # Try multiple selectors for the "Start a post" button
                selectors = [
                    'button:has-text("Start a post")',
                    'button[aria-label*="Start a post"]',
                    '.share-box-feed-entry__trigger',
                    '[data-control-name="share_box_trigger"]',
                    'button.share-box-feed-entry__trigger',
                    '.artdeco-button--secondary:has-text("Start a post")',
                ]

                post_button = None
                for selector in selectors:
                    try:
                        print(f"[DEBUG] Trying selector: {selector}")
                        if page.locator(selector).count() > 0:
                            print(f"[DEBUG] Found element with selector: {selector}")
                            post_button = selector
                            break
                    except Exception as e:
                        print(f"[DEBUG] Selector failed: {selector} - {e}")

                if not post_button:
                    print("[ERROR] Could not find 'Start a post' button with any selector")
                    print("[INFO] Please check the screenshot: linkedin_debug.png")
                    print("[INFO] You may need to update the selectors in linkedin_poster.py")
                    browser.close()
                    return False

                # Click the post button
                print(f"[INFO] Clicking post button with selector: {post_button}")
                page.click(post_button, timeout=10000)
                page.wait_for_timeout(2000)

                # Wait for editor to appear
                print("[INFO] Waiting for post editor...")
                editor_selectors = [
                    '.ql-editor',
                    '[contenteditable="true"]',
                    'div[role="textbox"]',
                ]

                editor = None
                for selector in editor_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            editor = page.locator(selector).first
                            print(f"[DEBUG] Found editor with selector: {selector}")
                            break
                    except:
                        pass

                if not editor:
                    print("[ERROR] Could not find post editor")
                    browser.close()
                    return False

                # Type content
                print("[INFO] Typing post content...")
                editor.click()
                page.wait_for_timeout(500)
                editor.fill(content)
                page.wait_for_timeout(1000)

                # Find and click Post button
                print("[INFO] Looking for Post button...")
                post_submit_selectors = [
                    'button:has-text("Post")',
                    'button[aria-label*="Post"]',
                    '.share-actions__primary-action',
                ]

                for selector in post_submit_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            print(f"[INFO] Clicking Post button with selector: {selector}")
                            page.click(selector, timeout=5000)
                            page.wait_for_timeout(3000)
                            print("[OK] Post published successfully")
                            browser.close()
                            return True
                    except:
                        pass

                print("[ERROR] Could not find Post submit button")
                browser.close()
                return False

        except PlaywrightTimeout as e:
            print(f"[ERROR] Timeout: {e}")
            return False
        except Exception as e:
            print(f"[ERROR] Failed to post: {e}")
            import traceback
            traceback.print_exc()
            return False

    def process_approved_posts(self, email: str = None, password: str = None):
        """
        Process all approved LinkedIn posts

        Args:
            email: LinkedIn email
            password: LinkedIn password
        """
        approved_files = list(self.approved.glob('LINKEDIN_POST_*.md'))

        if not approved_files:
            print("[INFO] No approved LinkedIn posts to process")
            return

        print(f"[INFO] Found {len(approved_files)} approved post(s)")

        for filepath in approved_files:
            print(f"\n[INFO] Processing: {filepath.name}")

            try:
                # Read file
                content_text = filepath.read_text(encoding='utf-8')

                # Extract post content (between ``` markers)
                if '```' in content_text:
                    parts = content_text.split('```')
                    if len(parts) >= 3:
                        post_content = parts[1].strip()
                    else:
                        print(f"[ERROR] Could not extract post content from {filepath.name}")
                        continue
                else:
                    print(f"[ERROR] Invalid format in {filepath.name}")
                    continue

                # Post to LinkedIn
                success = self.post_to_linkedin(post_content, email, password)

                if success:
                    # Move to Done
                    done_path = self.done / filepath.name
                    filepath.rename(done_path)

                    # Log success
                    self._log_action('linkedin_post', 'success', filepath.name, post_content)
                    print(f"[OK] Post completed and moved to Done")
                else:
                    print(f"[FAIL] Post failed, keeping in Approved for retry")

            except Exception as e:
                print(f"[ERROR] Failed to process {filepath.name}: {e}")

    def _log_action(self, action_type: str, result: str, filename: str, content: str):
        """Log action to daily log file"""
        log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

        import json

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "actor": "linkedin_poster",
            "target": filename,
            "parameters": {
                "content_length": len(content),
                "content_preview": content[:100]
            },
            "approval_status": "approved",
            "result": result
        }

        # Append to log file
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text())
            except:
                logs = []

        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))


if __name__ == '__main__':
    import sys
    from dotenv import load_dotenv

    load_dotenv()

    VAULT_PATH = os.getenv('VAULT_PATH', r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault')
    SESSION_PATH = os.getenv('LINKEDIN_SESSION_PATH', 'linkedin_session')
    EMAIL = os.getenv('LINKEDIN_EMAIL')
    PASSWORD = os.getenv('LINKEDIN_PASSWORD')

    print("=" * 60)
    print("LinkedIn Poster - Silver Tier (Debug Mode)")
    print("=" * 60)
    print(f"Vault: {VAULT_PATH}")
    print(f"Session: {SESSION_PATH}")
    print("=" * 60)

    poster = LinkedInPoster(vault_path=VAULT_PATH, session_path=SESSION_PATH)

    # Example: Create a draft post
    if len(sys.argv) > 1 and sys.argv[1] == 'draft':
        content = input("Enter post content: ")
        reason = input("Enter reason (optional): ") or "Business update"
        filepath = poster.create_post_draft(content, reason)
        print(f"\n[OK] Draft created: {filepath}")
        print("Move to /Approved folder to post")

    # Process approved posts
    elif len(sys.argv) > 1 and sys.argv[1] == 'post':
        if not EMAIL or not PASSWORD:
            print("[WARNING] LinkedIn credentials not set in .env")
            EMAIL = input("LinkedIn email: ")
            PASSWORD = input("LinkedIn password: ")

        poster.process_approved_posts(EMAIL, PASSWORD)

    else:
        print("\nUsage:")
        print("  python linkedin_poster.py draft   - Create a draft post")
        print("  python linkedin_poster.py post    - Process approved posts")
