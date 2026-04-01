"""
Facebook Reply Processor
Reads Facebook messages from /Needs_Action and generates AI replies in /Pending_Approval
"""

import os
import re
from pathlib import Path
from datetime import datetime
import logging

class FacebookReplyProcessor:
    def __init__(self, vault_path):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / "Needs_Action"
        self.pending_approval = self.vault_path / "Pending_Approval"
        self.processing = self.vault_path / "Processing"

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('FacebookReplyProcessor')

        # Ensure directories exist
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.processing.mkdir(parents=True, exist_ok=True)

    def extract_metadata(self, content):
        """Extract YAML frontmatter metadata"""
        metadata = {}
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1].strip()
                for line in frontmatter.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
        return metadata

    def extract_message_content(self, content):
        """Extract the actual message content from markdown"""
        # Remove frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                content = parts[2].strip()

        # Extract message text (look for "Message:" section)
        message_match = re.search(r'\*\*Message:\*\*\s*(.+?)(?:\n\n|\Z)', content, re.DOTALL)
        if message_match:
            return message_match.group(1).strip()

        # Fallback: return everything after headers
        lines = content.split('\n')
        message_lines = []
        capture = False
        for line in lines:
            if line.startswith('**Message:**') or line.startswith('Message:'):
                capture = True
                continue
            if capture and line.strip():
                message_lines.append(line)

        return '\n'.join(message_lines).strip() if message_lines else content

    def generate_reply(self, sender, message_content):
        """Generate AI reply for the message"""
        # Improved rule-based reply generation for hackathon
        # In production, this would call Claude API

        message_lower = message_content.lower()

        # Business inquiries - Logo/Design/Artwork
        if any(word in message_lower for word in ['logo', 'design', 'artwork', 'graphic', 'branding']):
            return f"Hi! Thanks for your interest in logo design! 🎨\n\nI'd love to help you with your project. Could you please share:\n- What type of business/brand is this for?\n- Any specific style or colors you prefer?\n- Your timeline and budget?\n\nLooking forward to creating something amazing for you!"

        # Order/Purchase inquiries
        if any(word in message_lower for word in ['order', 'buy', 'purchase', 'price', 'cost', 'rate', 'quote']):
            return f"Hi! Thanks for reaching out! 😊\n\nI'd be happy to help you with your order. Could you please provide more details about what you're looking for?\n\nFeel free to share any specific requirements, and I'll get back to you with pricing and timeline."

        # Service inquiries
        if any(word in message_lower for word in ['service', 'work', 'project', 'need', 'want', 'require']):
            return f"Hello! Thanks for your message! 👋\n\nI'd love to discuss your project. Could you share more details about what you need?\n\nI'm here to help and will respond with more information shortly."

        # Greeting responses
        if any(word in message_lower for word in ['hello', 'hi', 'hey', 'salam', 'assalam']) and len(message_content) < 20:
            return f"Hello! Thanks for reaching out. How can I help you today? 😊"

        # Question responses
        if '?' in message_content:
            return f"Thanks for your question! Let me get back to you with a detailed answer shortly. 🙏"

        # Thank you responses
        if any(word in message_lower for word in ['thank', 'thanks', 'شکریہ']):
            return f"You're welcome! Feel free to reach out anytime. 😊"

        # Default response
        return f"Thanks for your message! I've received it and will respond soon. 🙏"

    def create_reply_file(self, original_file, sender, message_content, reply_text):
        """Create a reply file in /Pending_Approval"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Clean sender name for filename
        safe_sender = re.sub(r'[^\w\s-]', '', sender).strip().replace(' ', '_')
        reply_filename = f"FACEBOOK_REPLY_{timestamp}_{safe_sender}.md"
        reply_path = self.pending_approval / reply_filename

        # Create reply file content
        reply_content = f"""---
type: facebook_reply
status: pending_approval
created: {datetime.now().isoformat()}
sender: {sender}
original_file: {original_file.name}
auto_approve_after: 300
---

# Facebook Reply to {sender}

**Original Message:**
{message_content}

---

### Proposed Reply
{reply_text}

---

**Action Required:**
- Move to `/Approved` to send this reply
- Move to `/Rejected` to discard
- Edit the reply text above before approving if needed
"""

        reply_path.write_text(reply_content, encoding='utf-8')
        self.logger.info(f"Created reply file: {reply_filename}")
        return reply_path

    def process_message(self, message_file):
        """Process a single Facebook message file"""
        try:
            self.logger.info(f"Processing: {message_file.name}")

            # Read message file
            content = message_file.read_text(encoding='utf-8')

            # Extract metadata
            metadata = self.extract_metadata(content)
            sender = metadata.get('sender', 'Unknown')

            # Extract message content
            message_content = self.extract_message_content(content)

            if not message_content:
                self.logger.warning(f"No message content found in {message_file.name}")
                return False

            # Generate reply
            reply_text = self.generate_reply(sender, message_content)

            # Create reply file in /Pending_Approval
            self.create_reply_file(message_file, sender, message_content, reply_text)

            # Move original message to /Processing
            processing_path = self.processing / message_file.name
            message_file.rename(processing_path)
            self.logger.info(f"Moved to /Processing: {message_file.name}")

            return True

        except Exception as e:
            self.logger.error(f"Error processing {message_file.name}: {e}")
            return False

    def process_messages(self):
        """Process all Facebook messages in /Needs_Action"""
        message_files = list(self.needs_action.glob("FACEBOOK_MSG_*.md"))

        if not message_files:
            self.logger.info("No Facebook messages to process")
            return

        self.logger.info(f"Found {len(message_files)} message(s) to process")

        processed = 0
        for message_file in message_files:
            if self.process_message(message_file):
                processed += 1

        self.logger.info(f"Processed {processed}/{len(message_files)} messages")


if __name__ == "__main__":
    import sys

    vault_path = sys.argv[1] if len(sys.argv) > 1 else "AI_Employee_Vault"

    processor = FacebookReplyProcessor(vault_path)
    processor.process_messages()




# def _process_facebook_replies(self, replies):
#         """Process approved Facebook message replies using FacebookMessageSender
#         FIXED VERSION - March 2026"""
        
#         if not replies:
#             return

#         try:
#             # Import Facebook Message Sender
#             from facebook_message_sender import FacebookMessageSender

#             self.logger.info(f"📤 Found {len(replies)} approved Facebook reply(ies). Starting to send...")

#             # Initialize the sender once
#             facebook_sender = FacebookMessageSender(
#                 vault_path=str(self.vault_path),
#                 session_path=self.config.get('facebook_session_path', 'facebook_session'),
#                 email=self.config.get('facebook_email'),
#                 password=self.config.get('facebook_password')
#             )

#             success_count = 0
#             failed_count = 0

#             # Process maximum 2 replies at a time (for stability & to avoid detection)
#             for reply_file in replies[:2]:
#                 try:
#                     self.logger.info(f"🔄 Processing reply file: {reply_file.name}")

#                     # This will actually send the message using Playwright
#                     facebook_sender.process_approved_replies()

#                     # If file still exists in Approved folder, move it to Done
#                     if reply_file.exists():
#                         done_path = self.done / reply_file.name
#                         reply_file.rename(done_path)
#                         success_count += 1
#                         self.logger.info(f"✅ Successfully sent reply and moved to Done: {reply_file.name}")

#                 except Exception as e:
#                     failed_count += 1
#                     self.logger.error(f"❌ Failed to send reply {reply_file.name}: {str(e)}")
                    
#                     # Move failed reply back to Pending_Approval for manual check
#                     try:
#                         if reply_file.exists():
#                             pending_path = self.pending_approval / reply_file.name
#                             reply_file.rename(pending_path)
#                             self.logger.info(f"↩️ Moved failed reply back to Pending_Approval")
#                     except:
#                         pass

#             # Summary log
#             if success_count > 0:
#                 self.logger.info(f"🎉 Successfully sent {success_count} Facebook reply(ies)")
#             if failed_count > 0:
#                 self.logger.warning(f"⚠️ Failed to send {failed_count} reply(ies)")

#         except ImportError:
#             self.logger.error("❌ ERROR: facebook_message_sender.py file not found!")
#             self.logger.error("   Make sure facebook_message_sender.py is in the same folder as orchestrator.")
            
#         except Exception as e:
#             self.logger.error(f"❌ Critical error while processing Facebook replies: {e}")
#             import traceback
#             self.logger.error(traceback.format_exc())

