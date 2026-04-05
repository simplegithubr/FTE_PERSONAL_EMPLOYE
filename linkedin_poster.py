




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