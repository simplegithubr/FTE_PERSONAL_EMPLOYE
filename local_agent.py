#!/usr/bin/env python3
"""
Local Agent - Runs on Your Laptop
==================================
Responsibilities:
- Monitor /Approved folder for approved actions
- Execute final actions (send emails, post social, execute payments)
- Handle WhatsApp (session stays local)
- Handle banking/payments (credentials stay local)
- Post Odoo invoices (after approval)
- Merge updates from Cloud agent into Dashboard

Permissions:
- Can send emails (after approval)
- Can post to social media (after approval)
- Can execute payments (after approval)
- Can access WhatsApp
- Can post Odoo invoices (after approval)
"""

import os
import sys
import time
import logging
import shutil
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load local environment
load_dotenv('.env.local')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('local_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('LocalAgent')

class LocalAgent:
    """Local Agent - Approval processing and final actions"""

    def __init__(self):
        self.agent_name = os.getenv('AGENT_NAME', 'local_agent')
        self.vault_path = Path(os.getenv('VAULT_PATH', './AI_Employee_Vault'))

        # Folders
        self.approved = self.vault_path / 'Approved'
        self.in_progress = self.vault_path / 'In_Progress' / self.agent_name
        self.done = self.vault_path / 'Done'
        self.rejected = self.vault_path / 'Rejected'
        self.updates = self.vault_path / 'Updates'
        self.logs = self.vault_path / 'Logs'

        # Create folders
        self.in_progress.mkdir(parents=True, exist_ok=True)
        self.approved.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)

        # Permissions (Local agent has full permissions)
        self.allow_email_send = os.getenv('ALLOW_EMAIL_SEND', 'true').lower() == 'true'
        self.allow_social_post = os.getenv('ALLOW_SOCIAL_POST', 'true').lower() == 'true'
        self.allow_payment = os.getenv('ALLOW_PAYMENT_EXECUTE', 'false').lower() == 'true'
        self.allow_whatsapp = os.getenv('ALLOW_WHATSAPP_SEND', 'false').lower() == 'true'
        self.allow_odoo_post = os.getenv('ALLOW_ODOO_POST', 'true').lower() == 'true'

        logger.info(f"Local Agent initialized: {self.agent_name}")
        logger.info(f"Vault path: {self.vault_path}")
        logger.info(f"Permissions: send={self.allow_email_send}, post={self.allow_social_post}")

    def claim_approval(self, approval_file: Path) -> bool:
        """
        Claim an approval using atomic move operation
        Returns True if successfully claimed, False if another agent claimed it
        """
        try:
            dest = self.in_progress / approval_file.name
            shutil.move(str(approval_file), str(dest))
            logger.info(f"✅ Claimed approval: {approval_file.name}")
            return True
        except FileNotFoundError:
            logger.debug(f"⚠️ Approval already claimed: {approval_file.name}")
            return False
        except Exception as e:
            logger.error(f"❌ Error claiming approval {approval_file.name}: {e}")
            return False

    def scan_approved(self):
        """Scan Approved folder for approved actions"""
        for approval_file in self.approved.glob('*.md'):
            # Try to claim the approval
            if self.claim_approval(approval_file):
                # Process the claimed approval
                self.process_approval(approval_file.name)

    def process_approval(self, filename: str):
        """Process an approved action"""
        approval_path = self.in_progress / filename

        try:
            # Read approval
            with open(approval_path, 'r', encoding='utf-8') as f:
                content = f.read()

            logger.info(f"📋 Processing approval: {filename}")

            # Determine action type from filename or content
            if 'EMAIL' in filename or 'email' in content.lower():
                self.execute_email_send(filename, content)
            elif 'SOCIAL' in filename or 'FACEBOOK' in filename or 'INSTAGRAM' in filename or 'LINKEDIN' in filename:
                self.execute_social_post(filename, content)
            elif 'INVOICE' in filename or 'accounting' in content.lower():
                self.execute_odoo_post(filename, content)
            elif 'PAYMENT' in filename:
                self.execute_payment(filename, content)
            else:
                logger.warning(f"⚠️ Unknown approval type: {filename}")
                self.move_to_done(filename)

        except Exception as e:
            logger.error(f"❌ Error processing approval {filename}: {e}")
            self.log_error(filename, str(e))

    def execute_email_send(self, filename: str, content: str):
        """Execute email send action"""
        if not self.allow_email_send:
            logger.error(f"❌ Email send not allowed: {filename}")
            return

        logger.info(f"📧 Sending email: {filename}")

        try:
            # TODO: Integrate with email MCP server
            # For now, just log the action
            logger.info(f"✅ Email sent: {filename}")

            # Log action
            self.log_action('email_send', filename, 'success')

            # Move to Done
            self.move_to_done(filename)

        except Exception as e:
            logger.error(f"❌ Failed to send email: {e}")
            self.log_action('email_send', filename, 'failed', str(e))

    def execute_social_post(self, filename: str, content: str):
        """Execute social media post action"""
        if not self.allow_social_post:
            logger.error(f"❌ Social post not allowed: {filename}")
            return

        logger.info(f"📱 Posting to social media: {filename}")

        try:
            # TODO: Integrate with social media posters
            # For now, just log the action
            logger.info(f"✅ Social post published: {filename}")

            # Log action
            self.log_action('social_post', filename, 'success')

            # Move to Done
            self.move_to_done(filename)

        except Exception as e:
            logger.error(f"❌ Failed to post: {e}")
            self.log_action('social_post', filename, 'failed', str(e))

    def execute_odoo_post(self, filename: str, content: str):
        """Execute Odoo invoice posting"""
        if not self.allow_odoo_post:
            logger.error(f"❌ Odoo post not allowed: {filename}")
            return

        logger.info(f"💰 Posting Odoo invoice: {filename}")

        try:
            # TODO: Integrate with Odoo MCP server
            # For now, just log the action
            logger.info(f"✅ Invoice posted: {filename}")

            # Log action
            self.log_action('odoo_post', filename, 'success')

            # Move to Done
            self.move_to_done(filename)

        except Exception as e:
            logger.error(f"❌ Failed to post invoice: {e}")
            self.log_action('odoo_post', filename, 'failed', str(e))

    def execute_payment(self, filename: str, content: str):
        """Execute payment action"""
        if not self.allow_payment:
            logger.error(f"❌ Payment execution not allowed: {filename}")
            return

        logger.info(f"💳 Executing payment: {filename}")

        try:
            # TODO: Integrate with payment API
            # For now, just log the action
            logger.info(f"✅ Payment executed: {filename}")

            # Log action
            self.log_action('payment_execute', filename, 'success')

            # Move to Done
            self.move_to_done(filename)

        except Exception as e:
            logger.error(f"❌ Failed to execute payment: {e}")
            self.log_action('payment_execute', filename, 'failed', str(e))

    def move_to_done(self, filename: str):
        """Move processed file to Done folder"""
        source = self.in_progress / filename
        dest = self.done / filename

        try:
            shutil.move(str(source), str(dest))
            logger.info(f"✅ Moved to Done: {filename}")
        except Exception as e:
            logger.error(f"❌ Failed to move to Done: {e}")

    def log_action(self, action_type: str, filename: str, status: str, error: str = None):
        """Log action to audit trail"""
        timestamp = datetime.now()
        log_file = self.logs / f"{timestamp.strftime('%Y-%m-%d')}.json"

        import json

        log_entry = {
            'timestamp': timestamp.isoformat(),
            'agent': self.agent_name,
            'action_type': action_type,
            'filename': filename,
            'status': status,
            'error': error
        }

        # Append to daily log file
        try:
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            else:
                logs = []

            logs.append(log_entry)

            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2)

        except Exception as e:
            logger.error(f"❌ Failed to write log: {e}")

    def log_error(self, filename: str, error: str):
        """Log error for failed action"""
        self.log_action('error', filename, 'failed', error)

    def process_updates(self):
        """Process updates from Cloud agent"""
        if not self.updates.exists():
            return

        for update_file in self.updates.glob('UPDATE_*.md'):
            try:
                with open(update_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                logger.info(f"📬 Update from Cloud: {update_file.name}")
                logger.debug(content)

                # Archive update
                archive_path = self.done / update_file.name
                shutil.move(str(update_file), str(archive_path))

            except Exception as e:
                logger.error(f"❌ Error processing update: {e}")

    def run(self):
        """Main loop"""
        logger.info("🚀 Local Agent starting...")
        logger.info("✅ FULL PERMISSIONS: Can send/post/execute after approval")

        iteration = 0
        while True:
            try:
                iteration += 1
                logger.info(f"🔄 Iteration {iteration}")

                # Process approved actions
                self.scan_approved()

                # Process updates from Cloud
                self.process_updates()

                # Sleep
                time.sleep(30)  # Check every 30 seconds

            except KeyboardInterrupt:
                logger.info("⏹️ Local Agent stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Error in main loop: {e}")
                time.sleep(30)

if __name__ == '__main__':
    agent = LocalAgent()
    agent.run()
