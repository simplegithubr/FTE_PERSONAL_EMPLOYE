# """
# LinkedIn Poster
# Automated LinkedIn posting using Playwright
# """
# import os
# import time
# from pathlib import Path
# from datetime import datetime

# try:
#     from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
# except ImportError:
#     print("Playwright not installed. Run: pip install playwright && playwright install")
#     exit(1)

# class LinkedInPoster:
#     """Automates LinkedIn posting using Playwright"""

#     def __init__(self, vault_path: str, session_path: str = 'linkedin_session'):
#         """
#         Initialize LinkedIn poster

#         Args:
#             vault_path: Path to Obsidian vault
#             session_path: Path to store browser session
#         """
#         self.vault_path = Path(vault_path)
#         self.session_path = Path(session_path)
#         self.pending_approval = self.vault_path / 'Pending_Approval'
#         self.approved = self.vault_path / 'Approved'
#         self.done = self.vault_path / 'Done'
#         self.logs = self.vault_path / 'Logs'

#         # Ensure directories exist
#         self.pending_approval.mkdir(parents=True, exist_ok=True)
#         self.approved.mkdir(parents=True, exist_ok=True)
#         self.done.mkdir(parents=True, exist_ok=True)
#         self.logs.mkdir(parents=True, exist_ok=True)

#     def create_post_draft(self, content: str, reason: str = "Business update") -> Path:
#         """
#         Create a LinkedIn post draft for approval

#         Args:
#             content: Post content
#             reason: Reason for posting

#         Returns:
#             Path to approval request file
#         """
#         # Debug: Show what content was received
#         print(f"\n[DEBUG] Content received: '{content}'")
#         print(f"[DEBUG] Content length: {len(content)}")
#         print(f"[DEBUG] Content repr: {repr(content)}")

#         timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#         filename = f'LINKEDIN_POST_{timestamp}.md'

#         approval_content = f"""---
# type: linkedin_post
# action: post_to_linkedin
# created: {datetime.now().isoformat()}
# status: pending_approval
# priority: medium
# expires: {datetime.now().replace(hour=23, minute=59).isoformat()}
# ---

# ## LinkedIn Post Approval Required

# ### Post Content
# ```
# {content}
# ```

# ### Details
# - **Reason**: {reason}
# - **Character Count**: {len(content)}
# - **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# ### To Approve
# Move this file to `/Approved` folder.

# ### To Reject
# Move this file to `/Rejected` folder.

# ### Notes
# Add any modifications or comments here before approving.
# """

#         filepath = self.pending_approval / filename

#         # Debug: Show what's being written
#         print(f"[DEBUG] Writing to: {filepath}")
#         print(f"[DEBUG] File content length: {len(approval_content)}")

#         filepath.write_text(approval_content, encoding='utf-8')

#         # Verify file was written
#         if filepath.exists():
#             written_content = filepath.read_text(encoding='utf-8')
#             print(f"[DEBUG] File exists, size: {len(written_content)} bytes")
#             if content in written_content:
#                 print("[DEBUG] [OK] Content verified in file!")
#             else:
#                 print("[DEBUG] [WARNING] Content NOT found in file!")

#         return filepath

#     def post_to_linkedin(self, content: str, email: str = None, password: str = None) -> bool:
#         """
#         Post content to LinkedIn using Playwright

#         Args:
#             content: Post content
#             email: LinkedIn email (optional if session exists)
#             password: LinkedIn password (optional if session exists)

#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             print("[INFO] Launching browser...")
#             with sync_playwright() as p:
#                 # Launch browser with persistent context (saves session)
#                 browser = p.chromium.launch_persistent_context(
#                     str(self.session_path),
#                     headless=False,  # Set to False to see what's happening
#                     args=[
#                         '--disable-blink-features=AutomationControlled',
#                         '--disable-dev-shm-usage',
#                         '--no-sandbox'
#                     ],
#                     user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
#                 )
#                 page = browser.pages[0] if browser.pages else browser.new_page()
#                 print("[INFO] Browser launched")

#                 # Navigate to LinkedIn
#                 print("[INFO] Navigating to LinkedIn...")
#                 page.goto('https://www.linkedin.com/feed/', timeout=60000)
#                 page.wait_for_timeout(3000)
#                 print(f"[INFO] Current URL: {page.url}")

#                 # Check if login is needed
#                 if 'login' in page.url or 'authwall' in page.url:
#                     if not email or not password:
#                         print("[ERROR] LinkedIn login required but credentials not provided")
#                         browser.close()
#                         return False

#                     print("[INFO] Logging into LinkedIn...")

#                     # Login
#                     page.fill('input[name="session_key"]', email)
#                     page.fill('input[name="session_password"]', password)
#                     page.click('button[type="submit"]')
#                     page.wait_for_timeout(3000)

#                     # Check for 2FA or verification
#                     if 'checkpoint' in page.url or 'challenge' in page.url:
#                         print("[WARNING] LinkedIn requires verification. Please complete manually.")
#                         print("Press Enter after completing verification...")
#                         input()

#                 # Wait for feed to load with better timing
#                 print("[INFO] Waiting for feed to load...")
#                 page.wait_for_selector('body', timeout=30000)
#                 page.wait_for_timeout(5000)  # Increased wait time
#                 print("[INFO] LinkedIn feed loaded")

#                 # Take screenshot for debugging
#                 try:
#                     screenshot_path = self.logs / f'linkedin_feed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
#                     page.screenshot(path=str(screenshot_path))
#                     print(f"[DEBUG] Screenshot saved: {screenshot_path}")
#                 except:
#                     pass

#                 # Click "Start a post" button - try multiple selectors with improved list
#                 post_button_clicked = False
#                 selectors = [
#                     # More specific selectors first
#                     'button.share-box-feed-entry__trigger',
#                     '.share-box-feed-entry__trigger',
#                     '[data-test-share-box-trigger]',
#                     # Aria label selectors (language independent)
#                     'button[aria-label*="Start"]',
#                     'button[aria-label*="post"]',
#                     # Class-based selectors
#                     '.artdeco-button.share-box-feed-entry__trigger',
#                     'button.artdeco-button--secondary',
#                     # Text-based (English)
#                     'button:has-text("Start a post")',
#                     'button:has-text("Start")',
#                     # Generic fallbacks
#                     '.share-box button',
#                     '[class*="share-box"] button',
#                     '[class*="share"] button:first-of-type'
#                 ]

#                 for selector in selectors:
#                     try:
#                         print(f"[DEBUG] Trying selector: {selector}")
#                         locator = page.locator(selector)
#                         if locator.count() > 0:
#                             print(f"[DEBUG] Found {locator.count()} elements with selector: {selector}")
#                             locator.first.wait_for(state='visible', timeout=5000)
#                             locator.first.click(timeout=10000)
#                             post_button_clicked = True
#                             print(f"[OK] Clicked post button with selector: {selector}")
#                             break
#                         else:
#                             print(f"[DEBUG] Selector not found: {selector}")
#                     except Exception as e:
#                         print(f"[DEBUG] Selector failed: {selector} - {str(e)}")
#                         continue

#                 if not post_button_clicked:
#                     print("[ERROR] Could not find 'Start a post' button")
#                     print("[INFO] Taking error screenshot...")
#                     try:
#                         error_screenshot = self.logs / f'linkedin_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
#                         page.screenshot(path=str(error_screenshot))
#                         print(f"[DEBUG] Error screenshot: {error_screenshot}")
#                         # Also save page HTML for debugging
#                         html_path = self.logs / f'linkedin_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
#                         html_path.write_text(page.content(), encoding='utf-8')
#                         print(f"[DEBUG] HTML saved: {html_path}")
#                     except:
#                         pass
#                     raise Exception("Could not find 'Start a post' button with any selector")

#                 # IMPORTANT: Wait longer for modal to fully load
#                 print("[INFO] Waiting for post modal to load...")
#                 page.wait_for_timeout(5000)  # Increased from 3000 to 5000ms

#                 # Wait for modal to be visible
#                 try:
#                     page.wait_for_selector('[role="dialog"], .share-box-modal, .artdeco-modal', timeout=10000)
#                     print("[DEBUG] Modal detected")
#                 except:
#                     print("[WARNING] Could not detect modal, continuing anyway...")

#                 # Type content - try multiple editor selectors with improved approach
#                 editor_found = False

#                 # First, take a screenshot to see what's on screen
#                 try:
#                     modal_screenshot = self.logs / f'linkedin_modal_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
#                     page.screenshot(path=str(modal_screenshot))
#                     print(f"[DEBUG] Modal screenshot: {modal_screenshot}")
#                 except:
#                     pass

#                 # Try simple approach: just type directly since editor should have focus
#                 print("[INFO] Attempting to type content directly...")
#                 try:
#                     # Wait a bit more for editor to be ready
#                     page.wait_for_timeout(2000)

#                     # Type the content using keyboard
#                     page.keyboard.type(content, delay=50)
#                     page.wait_for_timeout(1000)

#                     print(f"[OK] Content typed successfully")
#                     editor_found = True

#                 except Exception as e:
#                     print(f"[ERROR] Failed to type content: {str(e)}")
#                     editor_found = False

#                 if not editor_found:
#                     print("[ERROR] Could not find content editor")
#                     try:
#                         error_screenshot = self.logs / f'linkedin_editor_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
#                         page.screenshot(path=str(error_screenshot))
#                         print(f"[DEBUG] Editor error screenshot: {error_screenshot}")
#                     except:
#                         pass
#                     raise Exception("Could not find content editor with any selector")

#                 page.wait_for_timeout(2000)

#                 # Click Post button - improved selector list
#                 post_submit_clicked = False
#                 submit_selectors = [
#                     # Most specific selectors first
#                     'button.share-actions__primary-action',
#                     'button[data-test-share-actions-primary-action]',
#                     '[data-test-share-actions-primary-action]',
#                     # Aria label selectors (language independent)
#                     'button[aria-label*="Post"]',
#                     'button[aria-label*="post"]',
#                     'button[aria-label*="Share"]',
#                     # Text-based selectors (English)
#                     'button:has-text("Post")',
#                     'button:has-text("Share")',
#                     # Class-based selectors
#                     '.share-actions button[type="submit"]',
#                     '.share-box button[type="submit"]',
#                     'button.artdeco-button--primary',
#                     # Generic fallbacks
#                     '.share-actions button:last-of-type',
#                     'button[type="submit"]'
#                 ]

#                 for selector in submit_selectors:
#                     try:
#                         print(f"[DEBUG] Trying submit selector: {selector}")
#                         locator = page.locator(selector)
#                         if locator.count() > 0:
#                             print(f"[DEBUG] Found {locator.count()} submit elements with selector: {selector}")
#                             submit_button = locator.first
#                             submit_button.wait_for(state='visible', timeout=5000)
#                             # Check if button is enabled
#                             if submit_button.is_enabled():
#                                 submit_button.click(timeout=10000)
#                                 post_submit_clicked = True
#                                 print(f"[OK] Clicked Post button with selector: {selector}")
#                                 break
#                             else:
#                                 print(f"[DEBUG] Submit button not enabled: {selector}")
#                         else:
#                             print(f"[DEBUG] Submit selector not found: {selector}")
#                     except Exception as e:
#                         print(f"[DEBUG] Submit selector failed: {selector} - {str(e)}")
#                         continue

#                 if not post_submit_clicked:
#                     print("[ERROR] Could not find 'Post' button")
#                     try:
#                         error_screenshot = self.logs / f'linkedin_submit_error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
#                         page.screenshot(path=str(error_screenshot))
#                         print(f"[DEBUG] Submit error screenshot: {error_screenshot}")
#                     except:
#                         pass
#                     raise Exception("Could not find 'Post' button with any selector")

#                 page.wait_for_timeout(5000)  # Wait for post to complete

#                 print("[OK] Post published successfully")

#                 browser.close()
#                 return True

#         except PlaywrightTimeout as e:
#             print(f"[ERROR] Timeout: {e}")
#             return False
#         except Exception as e:
#             print(f"[ERROR] Failed to post: {e}")
#             return False

#     def process_approved_posts(self, email: str = None, password: str = None):
#         """
#         Process all approved LinkedIn posts

#         Args:
#             email: LinkedIn email
#             password: LinkedIn password
#         """
#         approved_files = list(self.approved.glob('LINKEDIN_POST_*.md'))

#         if not approved_files:
#             print("[INFO] No approved LinkedIn posts to process")
#             return

#         print(f"[INFO] Found {len(approved_files)} approved post(s)")

#         for filepath in approved_files:
#             print(f"\n[INFO] Processing: {filepath.name}")

#             try:
#                 # Read file
#                 content_text = filepath.read_text(encoding='utf-8')

#                 # Extract post content (between ``` markers)
#                 if '```' in content_text:
#                     parts = content_text.split('```')
#                     if len(parts) >= 3:
#                         post_content = parts[1].strip()
#                     else:
#                         print(f"[ERROR] Could not extract post content from {filepath.name}")
#                         continue
#                 else:
#                     print(f"[ERROR] Invalid format in {filepath.name}")
#                     continue

#                 # Post to LinkedIn
#                 print(f"[INFO] Attempting to post to LinkedIn...")
#                 try:
#                     # Safe print for content with emojis
#                     preview = post_content[:100].encode('ascii', errors='ignore').decode('ascii')
#                     print(f"[INFO] Content preview: {preview}...")
#                 except:
#                     print(f"[INFO] Content preview: [contains special characters]...")

#                 success = self.post_to_linkedin(post_content, email, password)

#                 if success:
#                     # Move to Done
#                     done_path = self.done / filepath.name
#                     filepath.rename(done_path)

#                     # Log success
#                     self._log_action('linkedin_post', 'success', filepath.name, post_content)
#                     print(f"[OK] Post completed and moved to Done")
#                 else:
#                     print(f"[FAIL] Post failed, keeping in Approved for retry")
#                     self._log_action('linkedin_post', 'failed', filepath.name, post_content)

#             except Exception as e:
#                 print(f"[ERROR] Failed to process {filepath.name}: {e}")

#     def _log_action(self, action_type: str, result: str, filename: str, content: str):
#         """Log action to daily log file"""
#         log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

#         import json

#         log_entry = {
#             "timestamp": datetime.now().isoformat(),
#             "action_type": action_type,
#             "actor": "linkedin_poster",
#             "target": filename,
#             "parameters": {
#                 "content_length": len(content),
#                 "content_preview": content[:100]
#             },
#             "approval_status": "approved",
#             "result": result
#         }

#         # Append to log file
#         logs = []
#         if log_file.exists():
#             try:
#                 logs = json.loads(log_file.read_text())
#             except:
#                 logs = []

#         logs.append(log_entry)
#         log_file.write_text(json.dumps(logs, indent=2))


# if __name__ == '__main__':
#     import sys
#     from dotenv import load_dotenv

#     load_dotenv()

#     VAULT_PATH = os.getenv('VAULT_PATH', r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault')
#     SESSION_PATH = os.getenv('LINKEDIN_SESSION_PATH', 'linkedin_session')
#     EMAIL = os.getenv('LINKEDIN_EMAIL')
#     PASSWORD = os.getenv('LINKEDIN_PASSWORD')

#     print("=" * 60)
#     print("LinkedIn Poster - Silver Tier")
#     print("=" * 60)
#     print(f"Vault: {VAULT_PATH}")
#     print(f"Session: {SESSION_PATH}")
#     print("=" * 60)

#     poster = LinkedInPoster(vault_path=VAULT_PATH, session_path=SESSION_PATH)

#     # Example: Create a draft post
#     if len(sys.argv) > 1 and sys.argv[1] == 'draft':
#         print("\nEnter your post content (press Enter twice when done):")
#         lines = []
#         empty_count = 0
#         while True:
#             try:
#                 line = input()
#                 if line == "":
#                     empty_count += 1
#                     if empty_count >= 2 and len(lines) > 0:
#                         # Remove the last empty line that was added
#                         if lines and lines[-1] == "":
#                             lines.pop()
#                         break
#                     lines.append(line)
#                 else:
#                     empty_count = 0
#                     lines.append(line)
#             except EOFError:
#                 break
#         content = "\n".join(lines)

#         try:
#             reason = input("Enter reason (optional): ") or "Business update"
#         except EOFError:
#             reason = "Business update"
#         filepath = poster.create_post_draft(content, reason)
#         print(f"\n[OK] Draft created: {filepath}")
#         print("Move to /Approved folder to post")

#     # Process approved posts
#     elif len(sys.argv) > 1 and sys.argv[1] == 'post':
#         if not EMAIL or not PASSWORD:
#             print("[WARNING] LinkedIn credentials not set in .env")
#             EMAIL = input("LinkedIn email: ")
#             PASSWORD = input("LinkedIn password: ")

#         poster.process_approved_posts(EMAIL, PASSWORD)

#     else:
#         print("\nUsage:")
#         print("  python linkedin_poster.py draft   - Create a draft post")
#         print("  python linkedin_poster.py post    - Process approved posts")





"""
LinkedIn Poster - Draft + Post Fully Fixed
"""

import os
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Please install Playwright: pip install playwright && playwright install")
    exit(1)


class LinkedInPoster:
    def __init__(self, vault_path: str, session_path: str = "linkedin_session"):
        self.vault_path = Path(vault_path)
        self.session_path = Path(session_path)
        
        self.pending = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'

        for f in [self.pending, self.approved, self.done, self.logs]:
            f.mkdir(parents=True, exist_ok=True)

    def create_post_draft(self, content: str, reason: str = "Business update"):
        """Create clean LinkedIn post draft"""
        if not content or content.strip() == "":
            content = "No content provided"

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'LINKEDIN_POST_{timestamp}.md'
        filepath = self.pending / filename

        draft_content = f"""---
type: linkedin_post
status: pending_approval
created: {datetime.now().isoformat()}
priority: medium
---

## LinkedIn Post Draft

### Post Content

### Details
- **Reason**: {reason}
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Character Count**: {len(content)}

### Instructions
Move this file to the **/Approved** folder to publish it on LinkedIn.
"""

        filepath.write_text(draft_content, encoding='utf-8')
        
        print(f"✅ Draft created successfully!")
        print(f"   File     : {filename}")
        print(f"   Location : Pending_Approval folder")
        print(f"   Content  : {content[:80]}{'...' if len(content) > 80 else ''}")
        print(f"\n   → Ab is file ko 'Approved' folder mein move kar do jab post karna ho.")

    def clean_content(self, raw_text: str) -> str:
        """Extract only the actual post content"""
        if not raw_text:
            return ""

        # Case 1: Content inside ``` block
        if "```" in raw_text:
            parts = raw_text.split("```")
            for i in range(1, len(parts), 2):
                cleaned = parts[i].strip()
                if cleaned and len(cleaned) > 5:
                    return cleaned

        # Case 2: Content after "### Post Content"
        if "### Post Content" in raw_text:
            try:
                after_section = raw_text.split("### Post Content", 1)[1]
                if "```" in after_section:
                    return after_section.split("```")[1].strip()
                else:
                    return after_section.strip()
            except:
                pass

        # Case 3: Last fallback - remove all metadata
        lines = raw_text.splitlines()
        post_content = []
        inside_post = False

        for line in lines:
            stripped = line.strip()
            if stripped == "### Post Content" or stripped.startswith("### Post Content"):
                inside_post = True
                continue
            if inside_post and stripped and not stripped.startswith("###") and not stripped.startswith("Details") and not stripped.startswith("Instructions"):
                post_content.append(line)
            elif inside_post and (stripped.startswith("###") or stripped.startswith("##")) and len(post_content) > 0:
                break

        result = "\n".join(post_content).strip()
        return result if result else raw_text.strip()

    def post_to_linkedin(self, raw_content: str, email=None, password=None):
        content = self.clean_content(raw_content)
        
        if len(content) < 10:
            print(f"   ⚠️ Content too short after cleaning: {len(content)} chars")
            return False

        print(f"[INFO] Posting content ({len(content)} chars):")
        print(f"       {content[:150]}{'...' if len(content) > 150 else ''}\n")

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,
                    viewport={"width": 1280, "height": 900}
                )
                page = browser.pages[0] if browser.pages else browser.new_page()

                print("[INFO] Opening LinkedIn...")
                page.goto("https://www.linkedin.com/feed/")
                page.wait_for_timeout(5000)

                if "login" in page.url.lower() or "authwall" in page.url.lower():
                    if email and password:
                        page.fill('input[name="session_key"]', email)
                        page.fill('input[name="session_password"]', password)
                        page.click('button[type="submit"]')
                        page.wait_for_timeout(8000)
                    input("Verification complete kar ke Enter dabaao... ")

                print("[INFO] Clicking Start a post...")
                try:
                    page.get_by_role("button", name="Start a post").click(timeout=12000)
                except:
                    page.locator('button[aria-label*="Start a post"]').first.click(timeout=15000)
                page.wait_for_timeout(4500)

                print("[INFO] Typing content...")
                editor = page.locator('div[role="textbox"][aria-multiline="true"], .ql-editor, [contenteditable="true"]').first
                editor.wait_for(state="visible", timeout=20000)
                editor.click()
                page.wait_for_timeout(1500)

                editor.press("Control+A")
                page.wait_for_timeout(500)
                editor.press("Backspace")
                editor.type(content, delay=40)

                page.wait_for_timeout(2500)

                print("[INFO] Clicking Post button...")
                post_clicked = False
                selectors = [
                    'button[aria-label*="Post"]',
                    'button:has-text("Post")',
                    '.share-actions__primary-action',
                    'button.share-actions__primary-action',
                    'button.artdeco-button--primary'
                ]

                for sel in selectors:
                    try:
                        btn = page.locator(sel).first
                        if btn.count() > 0 and btn.is_enabled():
                            btn.click(timeout=15000)
                            print(f"[SUCCESS] Post clicked using → {sel}")
                            post_clicked = True
                            break
                    except:
                        continue

                if not post_clicked:
                    page.locator('button').filter(has_text="Post").first.click(timeout=10000)

                page.wait_for_timeout(7000)
                print("✅ Post published successfully on LinkedIn!")

                browser.close()
                return True

        except Exception as e:
            print(f"❌ Error: {e}")
            return False

    def process_approved_posts(self, email=None, password=None):
        files = list(self.approved.glob("LINKEDIN_POST_*.md"))
        if not files:
            print("No approved LinkedIn posts found.")
            return

        print(f"[INFO] Found {len(files)} approved post(s)\n")

        for file in files:
            try:
                print(f"→ Processing: {file.name}")
                text = file.read_text(encoding="utf-8")
                success = self.post_to_linkedin(text, email, password)

                if success:
                    file.rename(self.done / file.name)
                    print(f"   ✅ Posted & moved to Done folder\n")
                else:
                    print(f"   ❌ Post failed\n")
            except Exception as e:
                print(f"   ❌ Error: {e}\n")


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    VAULT = os.getenv('VAULT_PATH', r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault')
    EMAIL = os.getenv('LINKEDIN_EMAIL')
    PASSWORD = os.getenv('LINKEDIN_PASSWORD')

    print("="*80)
    print("   LinkedIn Poster - Final Fixed Version")
    print("="*80)

    poster = LinkedInPoster(vault_path=VAULT)

    cmd = input("\nWhat do you want to do? (draft / post): ").strip().lower()

    if cmd == "draft":
        content = input("\nEnter your post content:\n\n")
        reason = input("Enter reason (optional): ") or "Business update"
        poster.create_post_draft(content, reason)

    elif cmd == "post":
        if not EMAIL or not PASSWORD:
            EMAIL = input("LinkedIn Email: ")
            PASSWORD = input("LinkedIn Password: ")
        poster.process_approved_posts(email=EMAIL, password=PASSWORD)
    else:
        print("\nPlease type only 'draft' or 'post'.")