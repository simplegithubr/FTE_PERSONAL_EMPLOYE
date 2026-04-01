"""
Instagram Reply Processor - Gold Tier
Processes Instagram DMs and generates natural replies
"""

import re
from pathlib import Path
from datetime import datetime
import logging
import time

class InstagramReplyProcessor:
    def __init__(self, vault_path):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / "Needs_Action"
        self.pending_approval = self.vault_path / "Pending_Approval"
        self.approved = self.vault_path / "Approved"
        self.processing = self.vault_path / "Processing"

        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger('InstagramReplyProcessor')

        for folder in [self.pending_approval, self.approved, self.processing]:
            folder.mkdir(parents=True, exist_ok=True)

    def is_high_priority(self, message: str) -> bool:
        msg_lower = message.lower()
        high_words = ['price', 'cost', 'rate', 'quote', 'budget', 'order', 'buy', 'purchase', 'urgent', 'jaldi']
        return any(word in msg_lower for word in high_words) or len(message) > 100

    def generate_natural_reply(self, sender: str, message: str) -> str:
        first_name = sender.split('_')[0].title() if '_' in sender else sender.title()

        msg_lower = message.lower()

        if "interested in your artwork" in msg_lower or "artwork" in msg_lower:
            return f"Hi {first_name}! 🎨\n\nThank you so much for your interest in my artwork! Really means a lot ❤️\n\nCould you please tell me a bit more?\n• Which piece did you like?\n• Are you looking for something specific (size, colors, custom design)?\n\nHappy to help you!"

        if any(w in msg_lower for w in ['hi', 'hello', 'hey', 'assalam']):
            return f"Hi {first_name}! 👋\n\nThanks for reaching out! How can I help you today?"

        if any(w in msg_lower for w in ['price', 'cost', 'how much']):
            return f"Hi {first_name}! 😊\n\nThanks for asking about pricing.\n\nPlease batao kis artwork ke bare mein pooch rahe ho? Size aur design confirm kar lo toh exact quote de sakti hoon."

        # Default reply
        return f"Hi {first_name}! 👋\n\nThank you for your message! I'll get back to you shortly with more details 😊"

    def create_reply_file(self, original_file, sender, message_content, reply_text, high_priority):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        time.sleep(0.1)

        safe_sender = re.sub(r'[^\w\s-]', '', sender).strip().replace(' ', '_')

        filename = f"INSTAGRAM_REPLY_{timestamp}_{safe_sender}.md"

        target_folder = self.pending_approval if high_priority else self.approved

        content = f"""---
type: instagram_reply
status: {"pending_approval" if high_priority else "approved"}
created: {datetime.now().isoformat()}
sender: {sender}
original_file: {original_file.name}
priority: {"high" if high_priority else "normal"}
---

# Instagram Reply to {sender}

**Original Message:**
{message_content}

---

### Proposed Reply
{reply_text}

---

**Note:** {"Move this file to `/Approved` to send" if high_priority else "This will be sent automatically"}
"""

        (target_folder / filename).write_text(content, encoding='utf-8')
        self.logger.info(f"Created {'[HIGH PRIORITY]' if high_priority else '[AUTO]'} reply: {filename}")

    def process_messages(self):
        files = list(self.needs_action.glob("INSTAGRAM_MSG_*.md"))
        if not files:
            self.logger.info("No Instagram messages to process")
            return

        self.logger.info(f"Found {len(files)} Instagram message(s)")

        for file in files:
            try:
                content = file.read_text(encoding='utf-8')

                # Extract sender
                sender_match = re.search(r'sender:\s*(.+)', content)
                sender = sender_match.group(1).strip() if sender_match else "Unknown"

                # Extract message content
                msg_match = re.search(r'### Message Content\s*(.+?)(?:\n\n##|\Z)', content, re.DOTALL)
                message_content = msg_match.group(1).strip() if msg_match else content

                high_priority = self.is_high_priority(message_content)
                reply_text = self.generate_natural_reply(sender, message_content)

                self.create_reply_file(file, sender, message_content, reply_text, high_priority)

                # Move to processing
                (self.processing / file.name).write_text(content, encoding='utf-8')
                file.unlink()

            except Exception as e:
                self.logger.error(f"Error processing {file.name}: {e}")

        self.logger.info("Instagram messages processed!")

if __name__ == "__main__":
    import sys
    vault = sys.argv[1] if len(sys.argv) > 1 else "AI_Employee_Vault"
    InstagramReplyProcessor(vault).process_messages()