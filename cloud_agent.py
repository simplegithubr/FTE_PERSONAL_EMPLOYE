#!/usr/bin/env python3
"""
Cloud Agent - Runs 24/7 on Oracle Cloud
========================================
Responsibilities:
- Monitor Gmail for new emails
- Draft email replies (NO SENDING)
- Draft social media posts (NO POSTING)
- Draft Odoo invoices (NO POSTING)
- Write to /Pending_Approval/<domain>/
- Claim tasks using claim-by-move pattern

Restrictions:
- Cannot send emails
- Cannot post to social media
- Cannot execute payments
- Cannot access WhatsApp
- Cannot post Odoo invoices
"""

import os
import sys
import time
import logging
import shutil
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load cloud environment
load_dotenv('.env.cloud')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cloud_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('CloudAgent')

class CloudAgent:
    """Cloud Agent - Draft-only operations"""

    def __init__(self):
        self.agent_name = os.getenv('AGENT_NAME', 'cloud_agent')
        self.vault_path = Path(os.getenv('VAULT_PATH', './AI_Employee_Vault'))

        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress' / self.agent_name
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.plans = self.vault_path / 'Plans'
        self.updates = self.vault_path / 'Updates'

        # Create folders
        self.in_progress.mkdir(parents=True, exist_ok=True)
        self.updates.mkdir(parents=True, exist_ok=True)

        # Permissions (Cloud agent restrictions)
        self.allow_email_send = os.getenv('ALLOW_EMAIL_SEND', 'false').lower() == 'true'
        self.allow_social_post = os.getenv('ALLOW_SOCIAL_POST', 'false').lower() == 'true'
        self.allow_payment = os.getenv('ALLOW_PAYMENT_EXECUTE', 'false').lower() == 'true'
        self.allow_whatsapp = os.getenv('ALLOW_WHATSAPP_SEND', 'false').lower() == 'true'
        self.allow_odoo_post = os.getenv('ALLOW_ODOO_POST', 'false').lower() == 'true'

        logger.info(f"Cloud Agent initialized: {self.agent_name}")
        logger.info(f"Vault path: {self.vault_path}")
        logger.info(f"Permissions: send={self.allow_email_send}, post={self.allow_social_post}")

    def claim_task(self, task_file: Path, domain: str) -> bool:
        """
        Claim a task using atomic move operation
        Returns True if successfully claimed, False if another agent claimed it
        """
        try:
            dest = self.in_progress / task_file.name
            shutil.move(str(task_file), str(dest))
            logger.info(f"✅ Claimed task: {task_file.name}")
            return True
        except FileNotFoundError:
            logger.debug(f"⚠️ Task already claimed by another agent: {task_file.name}")
            return False
        except Exception as e:
            logger.error(f"❌ Error claiming task {task_file.name}: {e}")
            return False

    def scan_needs_action(self):
        """Scan Needs_Action folders for new tasks"""
        domains = ['email', 'social', 'accounting', 'general']

        for domain in domains:
            domain_folder = self.needs_action / domain
            if not domain_folder.exists():
                continue

            for task_file in domain_folder.glob('*.md'):
                # Try to claim the task
                if self.claim_task(task_file, domain):
                    # Process the claimed task
                    self.process_task(task_file.name, domain)

    def process_task(self, task_filename: str, domain: str):
        """Process a claimed task"""
        task_path = self.in_progress / task_filename

        try:
            # Read task
            with open(task_path, 'r', encoding='utf-8') as f:
                content = f.read()

            logger.info(f"📋 Processing task: {task_filename} (domain: {domain})")

            # Route to appropriate handler
            if domain == 'email':
                self.handle_email_task(task_filename, content)
            elif domain == 'social':
                self.handle_social_task(task_filename, content)
            elif domain == 'accounting':
                self.handle_accounting_task(task_filename, content)
            else:
                self.handle_general_task(task_filename, content)

        except Exception as e:
            logger.error(f"❌ Error processing task {task_filename}: {e}")

    def handle_email_task(self, filename: str, content: str):
        """Handle email tasks - DRAFT ONLY"""
        logger.info(f"📧 Email task: {filename}")

        # Cloud agent can only draft, not send
        if self.allow_email_send:
            logger.error("❌ SECURITY VIOLATION: Cloud agent attempted to send email!")
            return

        # Create draft reply
        draft = self.create_email_draft(content)

        # Write to Pending_Approval/email/
        approval_file = self.pending_approval / 'email' / f"DRAFT_{filename}"
        approval_file.parent.mkdir(parents=True, exist_ok=True)

        with open(approval_file, 'w', encoding='utf-8') as f:
            f.write(draft)

        logger.info(f"✅ Email draft created: {approval_file.name}")

        # Move task to Done
        done_path = self.vault_path / 'Done' / filename
        shutil.move(str(self.in_progress / filename), str(done_path))

        # Write update signal
        self.write_update(f"Email draft created: {filename}")

    def handle_social_task(self, filename: str, content: str):
        """Handle social media tasks - DRAFT ONLY"""
        logger.info(f"📱 Social task: {filename}")

        if self.allow_social_post:
            logger.error("❌ SECURITY VIOLATION: Cloud agent attempted to post!")
            return

        # Create draft post
        draft = self.create_social_draft(content)

        # Write to Pending_Approval/social/
        approval_file = self.pending_approval / 'social' / f"DRAFT_{filename}"
        approval_file.parent.mkdir(parents=True, exist_ok=True)

        with open(approval_file, 'w', encoding='utf-8') as f:
            f.write(draft)

        logger.info(f"✅ Social draft created: {approval_file.name}")

        # Move task to Done
        done_path = self.vault_path / 'Done' / filename
        shutil.move(str(self.in_progress / filename), str(done_path))

        self.write_update(f"Social draft created: {filename}")

    def handle_accounting_task(self, filename: str, content: str):
        """Handle accounting tasks - DRAFT ONLY"""
        logger.info(f"💰 Accounting task: {filename}")

        if self.allow_odoo_post:
            logger.error("❌ SECURITY VIOLATION: Cloud agent attempted to post invoice!")
            return

        # Create draft invoice
        draft = self.create_invoice_draft(content)

        # Write to Pending_Approval/accounting/
        approval_file = self.pending_approval / 'accounting' / f"DRAFT_{filename}"
        approval_file.parent.mkdir(parents=True, exist_ok=True)

        with open(approval_file, 'w', encoding='utf-8') as f:
            f.write(draft)

        logger.info(f"✅ Invoice draft created: {approval_file.name}")

        # Move task to Done
        done_path = self.vault_path / 'Done' / filename
        shutil.move(str(self.in_progress / filename), str(done_path))

        self.write_update(f"Invoice draft created: {filename}")

    def handle_general_task(self, filename: str, content: str):
        """Handle general tasks"""
        logger.info(f"📝 General task: {filename}")

        # Create plan
        plan = self.create_plan(content)

        # Write to Plans/general/
        plan_file = self.plans / 'general' / f"PLAN_{filename}"
        plan_file.parent.mkdir(parents=True, exist_ok=True)

        with open(plan_file, 'w', encoding='utf-8') as f:
            f.write(plan)

        logger.info(f"✅ Plan created: {plan_file.name}")

        # Move task to Done
        done_path = self.vault_path / 'Done' / filename
        shutil.move(str(self.in_progress / filename), str(done_path))

        self.write_update(f"Plan created: {filename}")

    def create_email_draft(self, content: str) -> str:
        """Create email draft from task content"""
        timestamp = datetime.now().isoformat()

        draft = f"""---
type: email_draft
created_by: {self.agent_name}
created_at: {timestamp}
status: pending_approval
requires_local_approval: true
---

# Email Draft

## Original Task
{content}

## Draft Reply
[AI-generated reply would go here]

To: [recipient]
Subject: Re: [subject]

Dear [name],

[Draft email content]

Best regards,
[Your name]

---
**Action Required**: Move to /Approved to send via Local Agent
"""
        return draft

    def create_social_draft(self, content: str) -> str:
        """Create social media draft from task content"""
        timestamp = datetime.now().isoformat()

        draft = f"""---
type: social_draft
created_by: {self.agent_name}
created_at: {timestamp}
status: pending_approval
requires_local_approval: true
---

# Social Media Draft

## Original Task
{content}

## Draft Post
[AI-generated post would go here]

Platform: [LinkedIn/Facebook/Instagram]
Content: [Post content]
Image: [Optional image path]

---
**Action Required**: Move to /Approved to post via Local Agent
"""
        return draft

    def create_invoice_draft(self, content: str) -> str:
        """Create invoice draft from task content"""
        timestamp = datetime.now().isoformat()

        draft = f"""---
type: invoice_draft
created_by: {self.agent_name}
created_at: {timestamp}
status: pending_approval
requires_local_approval: true
---

# Invoice Draft

## Original Task
{content}

## Draft Invoice
Customer: [name]
Amount: $[amount]
Description: [description]
Due Date: [date]

---
**Action Required**: Move to /Approved to post via Local Agent
"""
        return draft

    def create_plan(self, content: str) -> str:
        """Create execution plan from task content"""
        timestamp = datetime.now().isoformat()

        plan = f"""---
type: plan
created_by: {self.agent_name}
created_at: {timestamp}
status: draft
---

# Execution Plan

## Task
{content}

## Steps
1. [ ] Step 1
2. [ ] Step 2
3. [ ] Step 3

## Notes
[Additional notes]
"""
        return plan

    def write_update(self, message: str):
        """Write update signal for Local agent"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        update_file = self.updates / f"UPDATE_{timestamp}.md"

        content = f"""---
from: {self.agent_name}
timestamp: {datetime.now().isoformat()}
---

{message}
"""

        with open(update_file, 'w', encoding='utf-8') as f:
            f.write(content)

    def run(self):
        """Main loop"""
        logger.info("🚀 Cloud Agent starting...")
        logger.info("⚠️ DRAFT-ONLY MODE: No send/post/execute permissions")

        iteration = 0
        while True:
            try:
                iteration += 1
                logger.info(f"🔄 Iteration {iteration}")

                # Scan for new tasks
                self.scan_needs_action()

                # Sleep
                time.sleep(60)  # Check every minute

            except KeyboardInterrupt:
                logger.info("⏹️ Cloud Agent stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Error in main loop: {e}")
                time.sleep(60)

if __name__ == '__main__':
    agent = CloudAgent()
    agent.run()
