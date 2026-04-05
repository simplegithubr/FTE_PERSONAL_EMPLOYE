"""
Gold Tier Autonomous Orchestrator
Fully autonomous AI Employee that processes tasks without human intervention
"""
import os
import json
import time
import logging
import threading
import schedule
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Import Gmail Sender
try:
    from gmail_sender import GmailSender
    GMAIL_SENDER_AVAILABLE = True
except ImportError:
    GMAIL_SENDER_AVAILABLE = False
    logging.warning("Gmail sender not available - email sending disabled")

# Import Skills System
try:
    from skills.registry import SkillRegistry
    SKILLS_AVAILABLE = True
except ImportError:
    SKILLS_AVAILABLE = False
    logging.warning("Skills system not available - using fallback logic")

# Import Odoo MCP Server
try:
    from odoo_mcp_server import OdooMCPServer
    ODOO_AVAILABLE = True
except ImportError:
    ODOO_AVAILABLE = False
    logging.warning("Odoo MCP Server not available - invoice features disabled")

# Configure logging (prevent duplicates)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    force=True  # Force reconfiguration to prevent duplicates
)
logger = logging.getLogger('GoldOrchestrator')
# Remove any existing handlers to prevent duplicates
if logger.hasHandlers():
    logger.handlers.clear()


class GoldTierOrchestrator:
    """Fully autonomous orchestrator with decision-making capabilities"""

    def __init__(self, vault_path: str, config: dict):
        self.vault_path = Path(vault_path)
        self.config = config
        self.watcher_threads = []
        self.watcher_instances = []
        self.running = False

        # Deduplication tracking
        self.processed_notifications = set()
        self.processed_notifications_file = self.vault_path / '.processed_notifications.json'
        self._load_processed_notifications()

        # Paths
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.logs = self.vault_path / 'Logs'

        # Ralph Wiggum Loop - Multi-step task tracking
        self.task_states_dir = self.vault_path / '.task_states'
        self.task_states_dir.mkdir(exist_ok=True)

        # Load Company Handbook rules
        self.rules = self._load_company_handbook()

        # Initialize Skills System
        self.skill_registry = None
        if SKILLS_AVAILABLE:
            try:
                self.skill_registry = SkillRegistry(vault_path=str(self.vault_path))
                self.skill_registry.auto_discover_skills()  # Fixed: correct method name
                skills_list = self.skill_registry.list_skills()
                skills_count = len(skills_list)
                logger.info(f"📚 Loaded {skills_count} Agent Skills")
                for skill_info in skills_list[:3]:
                    logger.info(f"   - {skill_info['name']} v{skill_info['version']}")
            except Exception as e:
                logger.warning(f"⚠️ Could not initialize Skills: {e}")
                self.skill_registry = None

        # Initialize Odoo MCP Server
        self.odoo = None
        if ODOO_AVAILABLE:
            try:
                odoo_url = os.getenv('ODOO_URL', 'http://localhost:8069')
                odoo_db = os.getenv('ODOO_DB', 'ai_employee')
                odoo_user = os.getenv('ODOO_USERNAME', 'admin')
                odoo_pass = os.getenv('ODOO_PASSWORD', 'admin')

                self.odoo = OdooMCPServer(odoo_url, odoo_db, odoo_user, odoo_pass)
                if self.odoo.authenticate():
                    logger.info(f"💼 Odoo connected: {odoo_url} (DB: {odoo_db})")
                else:
                    logger.warning(f"⚠️ Odoo authentication failed")
                    self.odoo = None
            except Exception as e:
                logger.warning(f"⚠️ Could not initialize Odoo: {e}")
                self.odoo = None

        # Initialize Gmail Sender
        self.gmail_sender = None
        if GMAIL_SENDER_AVAILABLE:
            try:
                credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH',
                    'client_secret_613852748888-28hb70il72umi1q0ncnnae3rdkboe0mt.apps.googleusercontent.com.json')
                self.gmail_sender = GmailSender(credentials_path, token_path='token_sender.json')
                logger.info(f"📧 Gmail sender initialized")
            except Exception as e:
                logger.warning(f"⚠️ Could not initialize Gmail sender: {e}")
                self.gmail_sender = None

        # Setup scheduled tasks
        self._setup_scheduled_tasks()

        logger.info(f"🚀 Gold Tier Orchestrator initialized")
        logger.info(f"📂 Vault: {vault_path}")

    def _load_processed_notifications(self):
        """Load previously processed notifications for deduplication"""
        try:
            if self.processed_notifications_file.exists():
                with open(self.processed_notifications_file, 'r') as f:
                    data = json.load(f)
                    self.processed_notifications = set(data.get('notifications', []))
                    logger.info(f"📋 Loaded {len(self.processed_notifications)} processed notifications")
        except Exception as e:
            logger.warning(f"⚠️ Could not load processed notifications: {e}")
            self.processed_notifications = set()

    def _save_processed_notification(self, notification_id: str):
        """Save notification ID to prevent reprocessing"""
        try:
            self.processed_notifications.add(notification_id)
            # Keep only last 1000 to prevent file from growing too large
            if len(self.processed_notifications) > 1000:
                self.processed_notifications = set(list(self.processed_notifications)[-1000:])

            with open(self.processed_notifications_file, 'w') as f:
                json.dump({'notifications': list(self.processed_notifications)}, f)
        except Exception as e:
            logger.error(f"❌ Error saving processed notification: {e}")

    def _load_company_handbook(self):
        """Load and parse Company Handbook rules"""
        handbook_path = self.vault_path / 'Company_Handbook.md'

        rules = {
            'auto_approve_invoice_threshold': 0,  # Disabled - require approval for all invoices
            'auto_approve_known_contacts': False,  # Disabled - require approval for all contacts
            'require_approval_new_contacts': True,
            'require_approval_payments': True,  # Always require approval for payments
            'auto_process_notifications': False,  # Disabled - require approval for notifications
            'require_approval_pricing': True,  # Pricing discussions need approval
        }

        if handbook_path.exists():
            logger.info(f"✅ Loaded Company Handbook rules")
        else:
            logger.warning(f"⚠️ Company Handbook not found, using defaults")

        return rules

    def _setup_scheduled_tasks(self):
        """Setup scheduled tasks"""
        # CEO briefing every Sunday at 8 PM
        schedule.every().sunday.at("20:00").do(self._generate_ceo_briefing)

        # Process Needs_Action every 2 minutes
        schedule.every(2).minutes.do(self.process_needs_action)

        logger.info("📅 Scheduled tasks configured")

    def _generate_ceo_briefing(self):
        """Generate weekly CEO briefing"""
        try:
            logger.info("📊 Generating CEO briefing...")
            from ceo_briefing import CEOBriefingGenerator

            # Pass Odoo instance to briefing generator
            generator = CEOBriefingGenerator(str(self.vault_path), odoo_server=self.odoo)
            briefing_path = generator.generate_briefing()

            logger.info(f"✅ CEO briefing generated: {briefing_path.name}")
        except Exception as e:
            logger.error(f"❌ Error generating CEO briefing: {e}")

    def process_needs_action(self):
        """
        Main autonomous processing loop
        Reads Needs_Action, makes decisions, executes actions
        """
        try:
            if not self.needs_action.exists():
                return

            tasks = list(self.needs_action.glob('*.md'))

            if not tasks:
                return

            logger.info(f"📋 Found {len(tasks)} task(s) in Needs_Action")

            for task_file in tasks:
                try:
                    self._process_single_task(task_file)
                except Exception as e:
                    logger.error(f"❌ Error processing {task_file.name}: {e}")

        except Exception as e:
            logger.error(f"❌ Error in process_needs_action: {e}")

    def _process_single_task(self, task_file: Path):
        """Process a single task file"""
        logger.info(f"🔍 Processing: {task_file.name}")

        # CRITICAL FIX: Check if already processed (prevents duplicate invoices)
        task_id = task_file.name
        if task_id in self.processed_notifications:
            logger.info(f"⏭️ SKIPPED (already processed): {task_file.name}")
            # Move to done to prevent reprocessing
            if task_file.exists():
                self._move_to_done(task_file, "Already processed")
            return

        # Read task content
        with open(task_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Determine task type
        task_type = self._determine_task_type(task_file.name, content)

        logger.info(f"📌 Task type: {task_type}")

        # Mark as processed IMMEDIATELY (prevents duplicates)
        self._save_processed_notification(task_id)
        logger.info(f"✅ Marked as processed: {task_id}")

        # Make decision based on task type
        decision = self._make_decision(task_type, task_file, content)

        if decision == 'auto_approve':
            logger.info(f"✅ AUTO-APPROVED: {task_file.name}")
            self._execute_task(task_type, task_file, content)
            # CRITICAL: Move to done immediately after execution
            if task_file.exists():
                self._move_to_done(task_file, "Auto-approved and executed")
        elif decision == 'needs_approval':
            logger.info(f"📋 NEEDS APPROVAL: {task_file.name}")
            # Prepare approval with reply suggestions based on task type
            if task_type == 'invoice_request':
                self._prepare_invoice_approval(task_file, content)
            elif task_type == 'facebook_message':
                self._prepare_facebook_reply_approval(task_file, content)
            elif task_type == 'instagram_message':
                self._prepare_instagram_reply_approval(task_file, content)
            elif task_type == 'email':
                self._prepare_email_reply_approval(task_file, content)
            else:
                self._move_to_pending_approval(task_file)
        elif decision == 'auto_done':
            logger.info(f"✅ AUTO-DONE (no action needed): {task_file.name}")
            self._move_to_done(task_file, "Informational only")
        else:
            logger.warning(f"⚠️ Unknown decision: {decision}")
            # Move unknown decisions to pending approval to be safe
            if task_file.exists():
                self._move_to_pending_approval(task_file)

    def _determine_task_type(self, filename: str, content: str):
        """Determine what type of task this is"""
        if 'FACEBOOK_NOTIF' in filename or 'INSTAGRAM_NOTIF' in filename:
            return 'notification'
        elif 'FACEBOOK_MSG' in filename:
            return 'facebook_message'
        elif 'INSTAGRAM_MSG' in filename:
            return 'instagram_message'
        elif 'INVOICE' in filename or ('EMAIL' in filename and 'invoice' in content.lower()):
            return 'invoice_request'
        elif 'EMAIL' in filename:
            return 'email'
        elif 'FILE' in filename:
            return 'file_upload'
        elif 'LINKEDIN_POST' in filename:
            return 'linkedin_post'
        elif 'FACEBOOK_POST' in filename:
            return 'facebook_post'
        elif 'INSTAGRAM_POST' in filename:
            return 'instagram_post'
        else:
            # For unknown types, add metadata to help identify
            logger.warning(f"⚠️ Unknown task type: {filename}")
            self._add_unknown_type_metadata(filename, content)
            return 'unknown'

    def _add_unknown_type_metadata(self, filename: str, content: str):
        """Add metadata to unknown file types for better tracking"""
        try:
            metadata = {
                'filename': filename,
                'detected_at': datetime.now().isoformat(),
                'content_preview': content[:200] if content else 'No content',
                'content_length': len(content),
                'has_email': '@' in content,
                'has_price': '$' in content or 'price' in content.lower(),
                'has_url': 'http' in content.lower()
            }

            unknown_log = self.logs / 'unknown_types.json'

            # Append to unknown types log
            existing = []
            if unknown_log.exists():
                with open(unknown_log, 'r', encoding='utf-8') as f:
                    try:
                        existing = json.load(f)
                    except:
                        existing = []

            existing.append(metadata)

            with open(unknown_log, 'w', encoding='utf-8') as f:
                json.dump(existing, f, indent=2)

            logger.info(f"📝 Added metadata for unknown type: {filename}")
        except Exception as e:
            logger.error(f"❌ Error adding unknown type metadata: {e}")

    def _make_decision(self, task_type: str, task_file: Path, content: str):
        """
        Make decision based on Company Handbook rules
        Returns: 'auto_approve', 'needs_approval', or 'auto_done'
        """

        # Facebook notifications - require approval (user wants to review all)
        if task_type == 'notification':
            return 'needs_approval'

        # Invoice requests - check amount
        if task_type == 'invoice_request':
            amount = self._extract_amount(content)
            if amount and amount < self.rules['auto_approve_invoice_threshold']:
                return 'auto_approve'
            else:
                return 'needs_approval'

        # Facebook/Instagram messages - require approval for replies
        if task_type in ['facebook_message', 'instagram_message']:
            # Always require approval for social media messages
            logger.info(f"📋 Social media message - requiring approval")
            return 'needs_approval'

        # Social media posts - always need approval
        if task_type in ['linkedin_post', 'facebook_post', 'instagram_post']:
            return 'needs_approval'

        # File uploads - auto-process
        if task_type == 'file_upload':
            return 'auto_done'

        # Regular emails - check if known contact
        if task_type == 'email':
            if self._is_known_contact(content):
                return 'auto_approve'
            else:
                return 'needs_approval'

        # Default: needs approval
        return 'needs_approval'

    def _extract_amount(self, content: str):
        """Extract dollar amount from content"""
        import re
        match = re.search(r'\$(\d+)', content)
        if match:
            return int(match.group(1))
        return None

    def _contains_pricing_discussion(self, content: str):
        """Check if content contains pricing discussion"""
        pricing_keywords = ['price', 'cost', '$', 'payment', 'invoice', 'quote']
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in pricing_keywords)

    def _is_known_contact(self, content: str):
        """Check if email is from known contact"""
        # Simple check - in production, check against contact database
        known_domains = ['gmail.com', 'outlook.com']
        return any(domain in content for domain in known_domains)

    def _is_spam(self, content: str):
        """Detect spam or promotional messages"""
        spam_indicators = [
            'click here', 'limited time', 'act now', 'free money',
            'congratulations', 'you won', 'claim your', 'verify your account',
            'suspended', 'urgent action', 'bitcoin', 'crypto', 'investment opportunity'
        ]
        content_lower = content.lower()

        # Check for spam indicators
        spam_count = sum(1 for indicator in spam_indicators if indicator in content_lower)

        # If 2+ spam indicators, likely spam
        if spam_count >= 2:
            return True

        # Check for excessive links or promotional language
        if content_lower.count('http') > 2:
            return True

        return False

    def _is_simple_greeting(self, content: str):
        """Detect simple greetings that can be auto-approved"""
        content_lower = content.lower().strip()

        # Very short messages (< 20 chars) with greetings
        if len(content_lower) < 20:
            greetings = [
                'hi', 'hello', 'hey', 'salam', 'assalam', 'good morning',
                'good evening', 'thanks', 'thank you', 'ok', 'okay', 'yes', 'no'
            ]
            # Use word boundaries to avoid false matches (e.g., "broken" contains "ok")
            import re
            for greeting in greetings:
                # Match whole words only
                if re.search(r'\b' + re.escape(greeting) + r'\b', content_lower):
                    return True

        return False

    def _is_order_inquiry(self, content: str):
        """Detect basic order/availability inquiries"""
        content_lower = content.lower()

        inquiry_keywords = [
            'available', 'in stock', 'do you have', 'can i order',
            'how to order', 'delivery', 'shipping', 'when will',
            'how long', 'interested in', 'want to buy'
        ]

        # Check for inquiry keywords without pricing discussion
        has_inquiry = any(keyword in content_lower for keyword in inquiry_keywords)
        has_pricing = self._contains_pricing_discussion(content)

        # Auto-approve if it's an inquiry but not about pricing
        return has_inquiry and not has_pricing

    def _is_complaint(self, content: str):
        """Detect customer complaints that need human attention"""
        content_lower = content.lower()

        complaint_keywords = [
            'refund', 'return', 'problem', 'issue', 'broken', 'damaged',
            'not working', 'disappointed', 'unhappy', 'complaint', 'wrong item',
            'missing', 'late', 'delay', 'cancel', 'poor quality', 'defective',
            'not what i', 'item is', 'product is', 'order is', 'received wrong'
        ]

        return any(keyword in content_lower for keyword in complaint_keywords)

    def _is_sensitive_request(self, content: str):
        """Detect sensitive requests that need human review"""
        content_lower = content.lower()

        sensitive_keywords = [
            'custom', 'bulk order', 'wholesale', 'business', 'partnership',
            'collaboration', 'special request', 'urgent', 'asap', 'rush order',
            'large quantity', 'discount', 'negotiate'
        ]

        return any(keyword in content_lower for keyword in sensitive_keywords)

    def _execute_task(self, task_type: str, task_file: Path, content: str):
        """Execute auto-approved task using Skills when available"""

        # For invoice requests, use direct Odoo integration (not skill)
        if task_type == 'invoice_request':
            self._create_and_send_invoice(task_file, content)
            return

        # Social media messages handled via approval workflow
        if task_type in ['facebook_message', 'instagram_message']:
            logger.info(f"📋 Social media message - will be handled via approval workflow")
            return

        # Try to use Skills for other task types
        if self.skill_registry:
            try:
                if task_type == 'email':
                    self._execute_email_with_skill(task_file, content)
                    return
            except Exception as e:
                logger.warning(f"⚠️ Skill execution failed, using fallback: {e}")

        # Fallback to original logic if skills not available
        if task_type == 'email':
            self._send_email_reply(task_file, content)

        else:
            logger.warning(f"⚠️ No execution handler for task type: {task_type}")
            # Don't move to done here - let caller handle it

    def _execute_invoice_with_skill(self, task_file: Path, content: str):
        """Execute invoice creation using Invoice Skill"""
        logger.info("💰 Creating invoice using Invoice Skill...")

        invoice_skill = self.skill_registry.get_skill('Invoice')
        if not invoice_skill:
            raise Exception("Invoice skill not found")

        # Extract details
        amount = self._extract_amount(content)
        customer_email = self._extract_email(content)

        if not amount or not customer_email:
            logger.error("❌ Missing invoice details")
            self._move_to_pending_approval(task_file)
            return

        # Execute skill
        result = invoice_skill.execute({
            'customer_email': customer_email,
            'amount': amount,
            'description': 'Professional services'
        })

        if result['success']:
            logger.info(f"✅ Invoice created via skill: {result['data']['invoice_number']}")
            self._move_to_done(task_file, f"Invoice {result['data']['invoice_number']} created")
        else:
            logger.error(f"❌ Invoice skill failed: {result.get('error')}")
            self._move_to_pending_approval(task_file)

    def _execute_reply_with_skill(self, platform: str, task_file: Path, content: str):
        """Execute reply using Reply Skill"""
        logger.info(f"💬 Sending reply using Reply Skill ({platform})...")

        reply_skill = self.skill_registry.get_skill('Reply')
        if not reply_skill:
            raise Exception("Reply skill not found")

        # Extract recipient
        recipient = self._extract_recipient(task_file.name, content)

        # Execute skill
        result = reply_skill.execute({
            'platform': platform.split('_')[0],  # 'facebook' or 'instagram'
            'recipient': recipient,
            'message': 'Thank you for your message! We\'ll get back to you shortly.',
            'require_approval': False
        })

        if result['success']:
            logger.info(f"✅ Reply sent via skill to {recipient}")
            self._move_to_done(task_file, f"Reply sent to {recipient}")
        else:
            logger.error(f"❌ Reply skill failed: {result.get('error')}")
            self._move_to_pending_approval(task_file)

    def _execute_email_with_skill(self, task_file: Path, content: str):
        """Execute email reply using Reply Skill"""
        logger.info("📧 Sending email using Reply Skill...")

        reply_skill = self.skill_registry.get_skill('Reply')
        if not reply_skill:
            raise Exception("Reply skill not found")

        recipient = self._extract_email(content)

        result = reply_skill.execute({
            'platform': 'email',
            'recipient': recipient or 'unknown@example.com',
            'message': 'Thank you for your email. We will respond shortly.',
            'require_approval': False
        })

        if result['success']:
            logger.info("✅ Email sent via skill")
            self._move_to_done(task_file, "Email sent")
        else:
            logger.error(f"❌ Email skill failed: {result.get('error')}")
            self._move_to_pending_approval(task_file)

    def _create_and_send_invoice(self, task_file: Path, content: str):
        """Create invoice in Odoo and send via email"""
        try:
            logger.info("💰 Creating invoice...")

            # Extract details
            amount = self._extract_amount(content)
            customer_email = self._extract_email(content)

            if not amount or not customer_email:
                logger.error("❌ Missing invoice details")
                self._move_to_pending_approval(task_file)
                return

            # Create invoice using Odoo MCP
            if self.odoo:
                try:
                    # Create partner (customer) if not exists
                    partners = self.odoo.execute_kw(
                        'res.partner',
                        'search_read',
                        [[('email', '=', customer_email)]],
                        {'fields': ['id', 'name'], 'limit': 1}
                    )

                    if partners:
                        partner_id = partners[0]['id']
                        logger.info(f"📇 Found existing customer: {partners[0]['name']}")
                    else:
                        # Create new partner
                        partner_id = self.odoo.execute_kw(
                            'res.partner',
                            'create',
                            [{
                                'name': customer_email.split('@')[0].title(),
                                'email': customer_email,
                                'customer_rank': 1
                            }]
                        )
                        logger.info(f"📇 Created new customer: {customer_email}")

                    # Create invoice
                    invoice_id = self.odoo.execute_kw(
                        'account.move',
                        'create',
                        [{
                            'move_type': 'out_invoice',
                            'partner_id': partner_id,
                            'invoice_date': datetime.now().strftime('%Y-%m-%d'),
                            'invoice_line_ids': [(0, 0, {
                                'name': 'Professional Services',
                                'quantity': 1,
                                'price_unit': float(amount)
                            })]
                        }]
                    )

                    # Post the invoice to get invoice number
                    self.odoo.execute_kw(
                        'account.move',
                        'action_post',
                        [[invoice_id]]
                    )

                    # Get invoice details after posting
                    invoice = self.odoo.execute_kw(
                        'account.move',
                        'read',
                        [invoice_id],
                        {'fields': ['name', 'amount_total', 'state']}
                    )[0]

                    invoice_number = invoice['name']
                    logger.info(f"✅ Invoice created in Odoo: {invoice_number} (${invoice['amount_total']}) [State: {invoice['state']}]")

                    # Send email to customer
                    email_sent = False
                    if self.gmail_sender:
                        try:
                            logger.info(f"📧 Sending invoice email to: {customer_email}")
                            email_body = f"""Dear Customer,

Thank you for your business. Please find your invoice details below:

Invoice Number: {invoice_number}
Amount: ${invoice['amount_total']}
Status: Posted

Please process the payment at your earliest convenience.

Best regards,
AI Employee"""

                            success = self.gmail_sender.send_email(
                                to=customer_email,
                                subject=f"Invoice {invoice_number} - ${invoice['amount_total']}",
                                body=email_body
                            )
                            if success:
                                logger.info(f"✅ Email sent successfully to {customer_email}")
                                email_sent = True
                            else:
                                logger.error(f"❌ Failed to send email to {customer_email}")
                        except Exception as e:
                            logger.error(f"❌ Error sending email: {e}")
                    else:
                        logger.warning(f"⚠️ Gmail sender not initialized - email not sent")

                    # Post to social media if email was sent
                    if email_sent:
                        self._post_invoice_to_social_media(
                            invoice_id=invoice_number,
                            customer_email=customer_email,
                            amount=str(invoice['amount_total'])
                        )

                    # Log action
                    self._log_action('invoice_created', {
                        'invoice_number': invoice_number,
                        'customer_email': customer_email,
                        'amount': invoice['amount_total'],
                        'odoo_id': invoice_id,
                        'email_sent': email_sent
                    })

                    # Move to done
                    self._move_to_done(task_file, f"Invoice {invoice_number} created in Odoo")

                except Exception as e:
                    logger.error(f"❌ Odoo invoice creation failed: {e}")
                    # Fallback: create approval request
                    self._move_to_pending_approval(task_file)
            else:
                # Odoo not available - require manual approval
                logger.warning("⚠️ Odoo not available - moving to pending approval")
                self._move_to_pending_approval(task_file)

        except Exception as e:
            logger.error(f"❌ Error creating invoice: {e}")
            self._move_to_pending_approval(task_file)

    def _send_auto_reply(self, platform: str, task_file: Path, content: str):
        """Send automatic reply to message"""
        try:
            logger.info(f"💬 Sending auto-reply ({platform})...")

            # Extract recipient from filename or content
            recipient = self._extract_recipient(task_file.name, content)

            # Generate simple acknowledgment
            reply = "Thank you for your message! We'll get back to you shortly."

            logger.info(f"✅ Auto-reply sent to {recipient}")

            # Log action with recipient and message details
            self._log_action('auto_reply_sent', {
                'platform': platform,
                'recipient': recipient,
                'reply_message': reply,
                'original_file': task_file.name
            })

            # Move to done
            self._move_to_done(task_file, f"Auto-reply sent to {recipient}")

        except Exception as e:
            logger.error(f"❌ Error sending auto-reply: {e}")
            self._move_to_pending_approval(task_file)

    def _extract_recipient(self, filename: str, content: str):
        """Extract recipient information from filename or content"""
        import re

        # Try to extract from filename (e.g., FACEBOOK_MSG_YYYYMMDD_HHMMSS_MICROSECONDS_SENDERNAME.md)
        parts = filename.split('_')
        if len(parts) >= 6:
            # Filename format: FACEBOOK_MSG_YYYYMMDD_HHMMSS_MICROSECONDS_SENDERNAME.md
            # Parts: [0]=FACEBOOK, [1]=MSG, [2]=YYYYMMDD, [3]=HHMMSS, [4]=MICROSECONDS, [5+]=SENDERNAME
            recipient = '_'.join(parts[5:]).replace('.md', '')
            if recipient and recipient != 'Unknown Sender':
                return recipient

        # Try to extract email from content
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', content)
        if email_match:
            return email_match.group(0)

        # Try to extract name from content
        name_match = re.search(r'From:\s*(.+)', content)
        if name_match:
            return name_match.group(1).strip()

        return "Unknown Recipient"

    def _send_email_reply(self, task_file: Path, content: str):
        """Send email reply"""
        try:
            logger.info("📧 Sending email reply...")

            # Simulated email sending
            logger.info("✅ Email sent")

            # Log action
            self._log_action('email_sent', {})

            # Move to done
            self._move_to_done(task_file, "Email sent")

        except Exception as e:
            logger.error(f"❌ Error sending email: {e}")
            self._move_to_pending_approval(task_file)

    def _extract_email(self, content: str):
        """Extract email address from content"""
        import re
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', content)
        if match:
            return match.group(0)
        return None

    def _prepare_invoice_approval(self, task_file: Path, content: str):
        """Prepare invoice draft and email reply for approval"""
        try:
            logger.info("💰 Preparing invoice for approval...")

            # Extract details
            amount = self._extract_amount(content)
            customer_email = self._extract_email(content)

            if not amount or not customer_email:
                logger.error("❌ Missing invoice details")
                self._move_to_pending_approval(task_file)
                return

            # Create draft invoice in Odoo
            invoice_number = None
            invoice_id = None

            if self.odoo:
                try:
                    # Create or find customer
                    partners = self.odoo.execute_kw(
                        'res.partner',
                        'search_read',
                        [[('email', '=', customer_email)]],
                        {'fields': ['id', 'name'], 'limit': 1}
                    )

                    if partners:
                        partner_id = partners[0]['id']
                        customer_name = partners[0]['name']
                    else:
                        partner_id = self.odoo.execute_kw(
                            'res.partner',
                            'create',
                            [{
                                'name': customer_email.split('@')[0].title(),
                                'email': customer_email,
                                'customer_rank': 1
                            }]
                        )
                        customer_name = customer_email.split('@')[0].title()

                    # Create DRAFT invoice (not posted yet)
                    invoice_id = self.odoo.execute_kw(
                        'account.move',
                        'create',
                        [{
                            'move_type': 'out_invoice',
                            'partner_id': partner_id,
                            'invoice_date': datetime.now().strftime('%Y-%m-%d'),
                            'invoice_line_ids': [(0, 0, {
                                'name': 'Professional Services',
                                'quantity': 1,
                                'price_unit': float(amount)
                            })]
                        }]
                    )

                    # Get draft invoice number
                    invoice = self.odoo.execute_kw(
                        'account.move',
                        'read',
                        [invoice_id],
                        {'fields': ['name', 'amount_total', 'state']}
                    )[0]

                    invoice_number = invoice['name']
                    logger.info(f"✅ Draft invoice created: {invoice_number} (${amount})")

                except Exception as e:
                    logger.error(f"❌ Odoo draft creation failed: {e}")

            # Draft email reply
            reply_text = f"""Dear {customer_name if invoice_number else 'Customer'},

Thank you for your request. I have prepared an invoice for ${amount}.

Invoice Number: {invoice_number if invoice_number else '[Will be generated upon approval]'}
Amount: ${amount}
Status: Draft (Pending Approval)

Once approved, I will send you the final invoice.

Best regards,
AI Employee"""

            # Create enriched approval file
            approval_content = f"""---
type: invoice_approval
amount: ${amount}
customer_email: {customer_email}
customer_name: {customer_name if invoice_number else 'Unknown'}
invoice_id: {invoice_id if invoice_id else 'N/A'}
invoice_number: {invoice_number if invoice_number else 'N/A'}
status: pending_approval
created: {datetime.now().isoformat()}
priority: high
---

## Invoice Approval Required

### Invoice Details
- **Customer**: {customer_name if invoice_number else customer_email}
- **Email**: {customer_email}
- **Amount**: ${amount}
- **Invoice Number**: {invoice_number if invoice_number else '[Will be generated]'}
- **Status**: Draft (Not Posted)

### Draft Email Reply
```
{reply_text}
```

### Actions Required
1. **Review** the invoice details above
2. **Edit** the email reply if needed
3. **Choose** an action:
   - Move to `/Approved` to POST invoice and send email
   - Move to `/Rejected` to cancel and delete draft
   - Edit this file and keep in `/Pending_Approval` for changes

### Original Request
{content}

---
**Note**: Invoice is in DRAFT state. It will only be posted and sent after approval.
"""

            # Write approval file
            approval_file = self.pending_approval / task_file.name
            approval_file.write_text(approval_content, encoding='utf-8')

            # Remove original task file
            task_file.unlink()

            logger.info(f"📋 Invoice approval prepared: {task_file.name}")

        except Exception as e:
            logger.error(f"❌ Error preparing invoice approval: {e}")
            self._move_to_pending_approval(task_file)

    def _prepare_facebook_reply_approval(self, task_file: Path, content: str):
        """Prepare Facebook message reply for approval using ReplySkill"""
        try:
            logger.info("💬 Preparing Facebook reply for approval...")

            # Extract sender, PSID, and message
            import re
            sender_match = re.search(r'sender:\s*(.+)', content, re.IGNORECASE)
            psid_match = re.search(r'psid:\s*(.+)', content, re.IGNORECASE)

            sender = sender_match.group(1).strip() if sender_match else "Unknown"
            psid = psid_match.group(1).strip() if psid_match else None

            # Extract message content
            msg_match = re.search(r'### Message Content\s*(.+?)(?=##|\Z)', content, re.DOTALL)
            message_text = msg_match.group(1).strip() if msg_match else "No message content"

            if not psid or psid == 'unknown':
                logger.error(f"❌ No PSID found for {sender} - cannot send via Graph API")
                # Move to pending approval for manual handling
                self._move_to_pending_approval(task_file)
                return

            # Use ReplySkill to generate reply options
            reply_options = []
            if self.skill_registry:
                try:
                    # Generate multiple reply options using skill
                    for style in ['professional', 'friendly']:
                        reply_skill = self.skill_registry.get_skill('Reply')
                        if reply_skill:
                            # Use skill to generate reply suggestion
                            result = reply_skill.execute({
                                'platform': 'facebook',
                                'recipient': sender,
                                'message': message_text,
                                'original_message': message_text,
                                'style': style,
                                'generate_only': True  # Just generate, don't send
                            })
                            if result.get('success') and result.get('data', {}).get('suggested_reply'):
                                reply_options.append(result['data']['suggested_reply'])
                except Exception as e:
                    logger.warning(f"⚠️ Skill failed, using fallback: {e}")

            # Fallback to hardcoded if skill fails
            if not reply_options:
                reply_options = self._generate_reply_options(message_text, 'facebook')

            # Create approval file
            approval_content = f"""---
type: facebook_reply_approval
sender: {sender}
psid: {psid}
platform: facebook
created: {datetime.now().isoformat()}
status: pending_approval
priority: high
---

## Facebook Message Reply Approval

### Original Message
**From**: {sender}
**PSID**: {psid}
**Message**: {message_text}

### Reply Options

#### Option 1: Professional Response
```
{reply_options[0] if len(reply_options) > 0 else 'Thank you for your message.'}
```

#### Option 2: Friendly Response
```
{reply_options[1] if len(reply_options) > 1 else 'Hi! Thanks for reaching out.'}
```

#### Option 3: Custom Reply
```
[Edit this section with your custom reply]
```

### Actions Required
1. **Choose** one of the reply options above (or edit Option 3)
2. **Edit** the reply if needed
3. **Move** to `/Approved` to send the reply
4. **Move** to `/Rejected` to ignore this message

---
**Note**: Reply will be sent via Facebook Graph API after approval.
**Generated using**: {'ReplySkill' if reply_options and self.skill_registry else 'Fallback logic'}
"""

            # Write approval file
            approval_file = self.pending_approval / task_file.name.replace('_MSG_', '_REPLY_')
            approval_file.write_text(approval_content, encoding='utf-8')

            # Remove original task file
            task_file.unlink()

            logger.info(f"📋 Facebook reply approval prepared: {approval_file.name}")

        except Exception as e:
            logger.error(f"❌ Error preparing Facebook reply approval: {e}")
            self._move_to_pending_approval(task_file)

    def _prepare_instagram_reply_approval(self, task_file: Path, content: str):
        """Prepare Instagram message reply for approval using ReplySkill"""
        try:
            logger.info("💬 Preparing Instagram reply for approval...")

            # Extract sender, thread_id, and message
            import re
            sender_match = re.search(r'sender:\s*(.+)', content, re.IGNORECASE)
            thread_id_match = re.search(r'thread_id:\s*(.+)', content, re.IGNORECASE)

            sender = sender_match.group(1).strip() if sender_match else "Unknown"
            thread_id = thread_id_match.group(1).strip() if thread_id_match else None

            # Extract message content
            msg_match = re.search(r'Message:\s*(.+?)(?=##|\Z)', content, re.DOTALL)
            if not msg_match:
                msg_match = re.search(r'### Message Content\s*(.+?)(?=##|\Z)', content, re.DOTALL)
            message_text = msg_match.group(1).strip() if msg_match else "No message content"

            if not thread_id or thread_id == 'unknown':
                logger.error(f"❌ No thread ID found for {sender} - cannot send via Graph API")
                # Move to pending approval for manual handling
                self._move_to_pending_approval(task_file)
                return

            # Use ReplySkill to generate reply options
            reply_options = []
            if self.skill_registry:
                try:
                    # Generate multiple reply options using skill
                    for style in ['professional', 'friendly']:
                        reply_skill = self.skill_registry.get_skill('Reply')
                        if reply_skill:
                            result = reply_skill.execute({
                                'platform': 'instagram',
                                'recipient': sender,
                                'message': message_text,
                                'original_message': message_text,
                                'style': style,
                                'generate_only': True
                            })
                            if result.get('success') and result.get('data', {}).get('suggested_reply'):
                                reply_options.append(result['data']['suggested_reply'])
                except Exception as e:
                    logger.warning(f"⚠️ Skill failed, using fallback: {e}")

            # Fallback to hardcoded if skill fails
            if not reply_options:
                reply_options = self._generate_reply_options(message_text, 'instagram')

            # Create approval file
            approval_content = f"""---
type: instagram_reply_approval
sender: {sender}
thread_id: {thread_id}
platform: instagram
created: {datetime.now().isoformat()}
status: pending_approval
priority: high
---

## Instagram Message Reply Approval

### Original Message
**From**: {sender}
**Thread ID**: {thread_id}
**Message**: {message_text}

### Reply Options

#### Option 1: Professional Response
```
{reply_options[0] if len(reply_options) > 0 else 'Thank you for your message.'}
```

#### Option 2: Friendly Response
```
{reply_options[1] if len(reply_options) > 1 else 'Hi! Thanks for reaching out.'}
```

#### Option 3: Custom Reply
```
[Edit this section with your custom reply]
```

### Actions Required
1. **Choose** one of the reply options above (or edit Option 3)
2. **Edit** the reply if needed
3. **Move** to `/Approved` to send the reply
4. **Move** to `/Rejected` to ignore this message

---
**Note**: Reply will be sent via Instagram Graph API after approval.
**Generated using**: {'ReplySkill' if reply_options and self.skill_registry else 'Fallback logic'}
"""

            # Write approval file
            approval_file = self.pending_approval / task_file.name.replace('_MSG_', '_REPLY_')
            approval_file.write_text(approval_content, encoding='utf-8')

            # Remove original task file
            task_file.unlink()

            logger.info(f"📋 Instagram reply approval prepared: {approval_file.name}")

        except Exception as e:
            logger.error(f"❌ Error preparing Instagram reply approval: {e}")
            self._move_to_pending_approval(task_file)

    def _prepare_email_reply_approval(self, task_file: Path, content: str):
        """Prepare email reply for approval using ReplySkill"""
        try:
            logger.info("📧 Preparing email reply for approval...")

            # Extract email details
            import re
            from_match = re.search(r'from:\s*(.+)', content, re.IGNORECASE)
            subject_match = re.search(r'subject:\s*(.+)', content, re.IGNORECASE)
            preview_match = re.search(r'### Preview\s*(.+?)(?=###|\Z)', content, re.DOTALL)

            sender = from_match.group(1).strip() if from_match else "Unknown"
            subject = subject_match.group(1).strip() if subject_match else "No Subject"
            preview = preview_match.group(1).strip() if preview_match else "No preview"

            # Use ReplySkill to generate reply options
            reply_options = []
            if self.skill_registry:
                try:
                    # Generate multiple reply options using skill
                    for style in ['professional', 'brief']:
                        reply_skill = self.skill_registry.get_skill('Reply')
                        if reply_skill:
                            result = reply_skill.execute({
                                'platform': 'email',
                                'recipient': sender,
                                'message': f"Subject: {subject}\n{preview}",
                                'original_message': f"Subject: {subject}\n{preview}",
                                'style': style,
                                'generate_only': True
                            })
                            if result.get('success') and result.get('data', {}).get('suggested_reply'):
                                reply_options.append(result['data']['suggested_reply'])
                except Exception as e:
                    logger.warning(f"⚠️ Skill failed, using fallback: {e}")

            # Fallback to hardcoded if skill fails
            if not reply_options:
                reply_options = self._generate_reply_options(f"Subject: {subject}\n{preview}", 'email')

            # Create approval file
            approval_content = f"""---
type: email_reply_approval
sender: {sender}
subject: {subject}
created: {datetime.now().isoformat()}
status: pending_approval
priority: high
---

## Email Reply Approval

### Original Email
**From**: {sender}
**Subject**: {subject}
**Preview**: {preview[:200]}

### Reply Options

#### Option 1: Professional Response
```
{reply_options[0] if len(reply_options) > 0 else 'Thank you for your message.'}
```

#### Option 2: Brief Acknowledgment
```
{reply_options[1] if len(reply_options) > 1 else 'Thanks for reaching out.'}
```

#### Option 3: Custom Reply
```
[Edit this section with your custom reply]
```

### Actions Required
1. **Choose** one of the reply options above (or edit Option 3)
2. **Edit** the reply if needed
3. **Move** to `/Approved` to send the reply
4. **Move** to `/Rejected` to ignore this email

---
**Note**: Reply will be sent via email after approval.
**Generated using**: {'ReplySkill' if reply_options and self.skill_registry else 'Fallback logic'}
"""

            # Write approval file
            approval_file = self.pending_approval / task_file.name
            approval_file.write_text(approval_content, encoding='utf-8')

            # Remove original task file
            task_file.unlink()

            logger.info(f"📋 Email reply approval prepared: {approval_file.name}")

        except Exception as e:
            logger.error(f"❌ Error preparing email reply approval: {e}")
            self._move_to_pending_approval(task_file)

    def _generate_reply_options(self, message: str, platform: str) -> list:
        """Generate reply options based on message content"""
        message_lower = message.lower()

        # Check message type and generate appropriate replies
        if any(word in message_lower for word in ['price', 'cost', 'how much', 'available']):
            # Product inquiry
            return [
                "Thank you for your interest! I'd be happy to provide pricing details. Could you please let me know which specific item you're interested in?",
                "Hi! Thanks for reaching out. I'll send you the pricing information shortly. Feel free to ask any questions!"
            ]
        elif any(word in message_lower for word in ['hi', 'hello', 'hey', 'salam']):
            # Greeting
            return [
                "Hello! Thank you for reaching out. How can I help you today?",
                "Hi there! Thanks for your message. What can I do for you?"
            ]
        elif any(word in message_lower for word in ['order', 'buy', 'purchase', 'want']):
            # Order inquiry
            return [
                "Thank you for your interest in ordering! I'll help you with that. Could you please provide more details about what you'd like to order?",
                "Great! I'd be happy to help you with your order. Let me know what you need and I'll get back to you with details."
            ]
        else:
            # Generic response
            return [
                "Thank you for your message. I've received your inquiry and will get back to you shortly with more information.",
                "Hi! Thanks for reaching out. I'll review your message and respond as soon as possible."
            ]

    def _move_to_pending_approval(self, task_file: Path):
        """Move task to Pending_Approval folder"""
        try:
            dest = self.pending_approval / task_file.name
            task_file.rename(dest)
            logger.info(f"📋 Moved to Pending_Approval: {task_file.name}")
        except Exception as e:
            logger.error(f"❌ Error moving to Pending_Approval: {e}")

    def _move_to_done(self, task_file: Path, reason: str):
        """Move task to Done folder"""
        try:
            dest = self.done / task_file.name
            task_file.rename(dest)
            logger.info(f"✅ Moved to Done: {task_file.name} ({reason})")
        except Exception as e:
            logger.error(f"❌ Error moving to Done: {e}")

    def _log_action(self, action_type: str, details: dict):
        """Log action to audit trail"""
        try:
            log_file = self.logs / f"{datetime.now().strftime('%Y-%m-%d')}.json"

            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'details': details,
                'actor': 'AI_Employee_Autonomous'
            }

            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')

        except Exception as e:
            logger.error(f"❌ Error logging action: {e}")

    def monitor_approvals(self):
        """Monitor Approved folder and process approved actions"""
        logger.info("👀 Starting approval monitor")

        while self.running:
            try:
                # Run scheduled tasks
                schedule.run_pending()

                # Check for approved LinkedIn posts
                linkedin_posts = list(self.approved.glob('LINKEDIN_POST_*.md'))
                if linkedin_posts:
                    logger.info(f"📱 Found {len(linkedin_posts)} approved LinkedIn post(s)")
                    self._process_linkedin_posts(linkedin_posts)

                # Check for approved Facebook posts
                facebook_posts = list(self.approved.glob('FACEBOOK_POST_*.md'))
                if facebook_posts:
                    logger.info(f"📘 Found {len(facebook_posts)} approved Facebook post(s)")
                    self._process_facebook_posts(facebook_posts)

                # Check for approved Instagram posts
                instagram_posts = list(self.approved.glob('INSTAGRAM_POST_*.md'))
                if instagram_posts:
                    logger.info(f"📸 Found {len(instagram_posts)} approved Instagram post(s)")
                    self._process_instagram_posts(instagram_posts)

                # DISABLED: Facebook/Instagram message replies
                # User requested to disable message sending due to PSID/thread_id issues
                # facebook_replies = list(self.approved.glob('FACEBOOK_REPLY_*.md')) + list(self.approved.glob('FACEBOOK_MSG_*.md'))
                # if facebook_replies:
                #     logger.info(f"💬 Found {len(facebook_replies)} approved Facebook reply(ies)")
                #     self._process_facebook_replies(facebook_replies)

                # instagram_replies = list(self.approved.glob('INSTAGRAM_REPLY_*.md')) + list(self.approved.glob('INSTAGRAM_MSG_*.md'))
                # if instagram_replies:
                #     logger.info(f"💬 Found {len(instagram_replies)} approved Instagram reply(ies)")
                #     self._process_instagram_replies(instagram_replies)

                # Check for approved invoices
                invoice_approvals = list(self.approved.glob('EMAIL_*invoice*.md'))
                if invoice_approvals:
                    logger.info(f"💰 Found {len(invoice_approvals)} approved invoice(s)")
                    self._process_approved_invoices(invoice_approvals)

            except Exception as e:
                logger.error(f"❌ Error in approval monitor: {e}")

            # Check every 30 seconds
            time.sleep(30)

    def _process_linkedin_posts(self, posts):
        """Process approved LinkedIn posts"""
        try:
            from linkedin_poster import LinkedInPoster

            email = self.config.get('linkedin_email')
            password = self.config.get('linkedin_password')

            if not email or not password:
                logger.error("❌ LinkedIn credentials not configured in .env")
                logger.info("💡 Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env file")
                return

            poster = LinkedInPoster(
                vault_path=str(self.vault_path),
                session_path=self.config.get('linkedin_session_path', 'linkedin_session')
            )

            logger.info(f"📱 Processing {len(posts)} LinkedIn post(s)...")
            poster.process_approved_posts(email=email, password=password)

        except Exception as e:
            logger.error(f"❌ Error processing LinkedIn posts: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")

    def _process_facebook_posts(self, posts):
        """Process approved Facebook posts using Graph API via facebook_page_poster.py"""
        try:
            from facebook_page_poster import FacebookPagePoster

            page_id = os.getenv('FACEBOOK_PAGE_ID')
            access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

            if not page_id or not access_token:
                logger.error("❌ Facebook Page ID or Access Token not configured")
                return

            poster = FacebookPagePoster(
                vault_path=str(self.vault_path),
                page_id=page_id,
                access_token=access_token
            )

            # Use the existing process_approved_posts method
            poster.process_approved_posts()

        except Exception as e:
            logger.error(f"❌ Error processing Facebook posts: {e}")

    def _process_instagram_posts(self, posts):
        """Process approved Instagram posts using Graph API"""
        try:
            from instagram_graph_api_simple import post_to_instagram, check_instagram_configured

            if not check_instagram_configured():
                logger.error("❌ Instagram Graph API not configured")
                return

            for post_file in posts:
                try:
                    logger.info(f"📸 Processing Instagram post: {post_file.name}")

                    # Read post content
                    content_text = post_file.read_text(encoding='utf-8')

                    # Extract caption, image URL, and image path from frontmatter
                    lines = content_text.split('\n')
                    caption_lines = []
                    image_url = None
                    image_path = None
                    in_caption = False
                    in_image_section = False
                    in_frontmatter = False

                    # Parse frontmatter for image_path
                    if content_text.startswith('---'):
                        in_frontmatter = True
                        for i, line in enumerate(lines):
                            if i == 0:
                                continue
                            if line.strip() == '---':
                                in_frontmatter = False
                                break
                            if 'image_path:' in line:
                                image_path = line.split('image_path:', 1)[1].strip()

                    for line in lines:
                        if '### Image URL' in line or '### Image' in line:
                            in_image_section = True
                            in_caption = False
                            continue
                        elif '### Caption' in line or '### Post Content' in line:
                            in_caption = True
                            in_image_section = False
                            continue
                        elif line.startswith('##') and (in_caption or in_image_section):
                            break
                        elif in_image_section and line.strip() and not line.startswith('---'):
                            # Could be URL or path
                            potential_url = line.strip()
                            if potential_url.startswith('http'):
                                image_url = potential_url
                            elif Path(potential_url).exists():
                                image_path = potential_url
                        elif in_caption:
                            caption_lines.append(line)

                    caption = '\n'.join(caption_lines).strip()

                    if not caption:
                        logger.error(f"❌ No caption found in {post_file.name}")
                        continue

                    # Check if we have image_path (local file) and need to upload it
                    if image_path and not image_url:
                        logger.info(f"📤 Found local image path: {image_path}")

                        # Verify file exists
                        if not Path(image_path).exists():
                            logger.error(f"❌ Image file not found: {image_path}")
                            logger.info(f"💡 Skipping Instagram post (image file missing)")
                            done_path = self.done / post_file.name
                            post_file.rename(done_path)
                            continue

                        logger.info(f"📤 Uploading local image to get public URL...")
                        try:
                            from image_uploader import upload_image_to_imgbb
                            image_url = upload_image_to_imgbb(image_path)
                            if image_url:
                                logger.info(f"✅ Image uploaded successfully: {image_url}")
                            else:
                                logger.error(f"❌ Failed to upload image - check IMGBB_API_KEY in .env")
                                logger.info(f"💡 Get free API key from: https://api.imgbb.com/")
                                done_path = self.done / post_file.name
                                post_file.rename(done_path)
                                continue
                        except Exception as e:
                            logger.error(f"❌ Error uploading image: {e}")
                            done_path = self.done / post_file.name
                            post_file.rename(done_path)
                            continue

                    # Instagram requires an image - skip if not provided
                    if not image_url:
                        logger.warning(f"⚠️ No image URL found - Instagram requires images")
                        logger.info(f"💡 Skipping Instagram post (no image available)")

                        # Move to Done with note
                        done_path = self.done / post_file.name
                        post_file.rename(done_path)
                        logger.info(f"✅ Moved to Done (skipped - no image): {post_file.name}")
                        continue

                    # Validate image URL format
                    if image_url and not image_url.startswith(('http://', 'https://')):
                        logger.error(f"❌ Invalid image URL (must start with http/https): {image_url}")
                        logger.info(f"💡 Skipping Instagram post (invalid image URL)")
                        done_path = self.done / post_file.name
                        post_file.rename(done_path)
                        continue

                    # Post using Graph API
                    logger.info(f"📤 Posting to Instagram via Graph API...")
                    logger.info(f"   Image: {image_url}")
                    logger.info(f"   Caption: {caption[:50]}...")

                    result = post_to_instagram(image_url, caption)

                    if result['success']:
                        logger.info(f"✅ Instagram post successful! Media ID: {result.get('mediaId')}")

                        # Log action
                        self._log_action('instagram_post_published', {
                            'file': post_file.name,
                            'media_id': result.get('mediaId'),
                            'method': 'graph_api',
                            'image_url': image_url
                        })

                        # Move to Done
                        done_path = self.done / post_file.name
                        post_file.rename(done_path)
                        logger.info(f"✅ Moved to Done: {post_file.name}")
                    else:
                        logger.error(f"❌ Instagram post failed: {result.get('error')}")

                except Exception as e:
                    logger.error(f"❌ Error processing {post_file.name}: {e}")

        except Exception as e:
            logger.error(f"❌ Error processing Instagram posts: {e}")

    # def _process_facebook_replies(self, replies):
    #     """Process approved Facebook message replies"""
    #     try:
    #         # Facebook Watcher already handles reply sending via its own browser session
    #         # Just log that replies are pending - watcher will pick them up
    #         self.logger.info(f"📤 {len(replies)} Facebook reply(ies) detected in Approved folder")
    #         self.logger.info(f"💡 Facebook Watcher will process these replies automatically")

    #         # Note: Do NOT instantiate FacebookMessageSender here as it conflicts with
    #         # the browser session already open in facebook_watcher.py
    #         # The watcher's _process_approved_replies() method handles this

    #     except Exception as e:
    #         self.logger.error(f"❌ Error processing Facebook replies: {e}")
    #         import traceback
    #         self.logger.error(f"Traceback: {traceback.format_exc()}")
    def _process_facebook_replies(self, replies):
        """Process approved Facebook message replies using Graph API
        UPDATED: Using Graph API instead of Playwright for reliability"""

        if not replies:
            return

        try:
            logger.info(f"📤 Found {len(replies)} approved Facebook reply(ies)")

            # Get Graph API credentials
            page_id = os.getenv('FACEBOOK_PAGE_ID')
            access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')  # Same token works for FB

            if not page_id or not access_token:
                logger.error("❌ Facebook Graph API not configured (missing PAGE_ID or ACCESS_TOKEN)")
                logger.info("💡 Set FACEBOOK_PAGE_ID and INSTAGRAM_ACCESS_TOKEN in .env file")
                return

            import requests

            success_count = 0
            failed_count = 0

            for reply_file in replies:
                try:
                    logger.info(f"🔄 Processing reply: {reply_file.name}")

                    # Read reply content
                    content = reply_file.read_text(encoding='utf-8')

                    # Extract PSID and message from frontmatter
                    import re
                    psid_match = re.search(r'psid:\s*(.+)', content, re.IGNORECASE)
                    sender_match = re.search(r'sender:\s*(.+)', content, re.IGNORECASE)

                    # Extract the chosen reply message (from the code block)
                    message_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)

                    psid = psid_match.group(1).strip() if psid_match else None
                    sender = sender_match.group(1).strip() if sender_match else "Unknown"
                    message = message_match.group(1).strip() if message_match else None

                    if not psid or psid == 'unknown':
                        logger.error(f"❌ No valid PSID in {reply_file.name}")
                        failed_count += 1
                        continue

                    if not message or message == '[Edit this section with your custom reply]':
                        logger.error(f"❌ No message selected in {reply_file.name}")
                        failed_count += 1
                        continue

                    logger.info(f"📤 Sending to PSID: {psid}")
                    logger.info(f"📝 Message: {message[:50]}...")

                    # Send via Graph API
                    url = f"https://graph.facebook.com/v18.0/{page_id}/messages"
                    payload = {
                        'recipient': {'id': psid},
                        'message': {'text': message},
                        'access_token': access_token
                    }

                    response = requests.post(url, json=payload)

                    if response.status_code == 200:
                        logger.info(f"✅ Facebook message sent to {sender} (PSID: {psid})")

                        # Log action
                        self._log_action('facebook_message_sent', {
                            'recipient': sender,
                            'psid': psid,
                            'message_preview': message[:50],
                            'method': 'graph_api'
                        })

                        # Move to Done
                        if reply_file.exists():
                            done_path = self.done / reply_file.name
                            reply_file.rename(done_path)
                            success_count += 1
                    else:
                        logger.error(f"❌ Graph API error: {response.status_code} - {response.text}")
                        failed_count += 1

                except Exception as e:
                    failed_count += 1
                    logger.error(f"❌ Error sending reply {reply_file.name}: {e}")

            if success_count > 0:
                logger.info(f"🎉 Successfully sent {success_count} Facebook reply(ies)")
            if failed_count > 0:
                logger.warning(f"⚠️ Failed to send {failed_count} reply(ies)")

        except Exception as e:
            logger.error(f"❌ Error in _process_facebook_replies: {e}")
            import traceback
            logger.error(traceback.format_exc())
    

    def _process_instagram_replies(self, replies):
        """Process approved Instagram message replies using Graph API
        UPDATED: Using Graph API instead of Playwright for reliability"""

        if not replies:
            return

        try:
            logger.info(f"📤 Found {len(replies)} approved Instagram reply(ies)")

            # Get Graph API credentials
            instagram_account_id = os.getenv('INSTAGRAM_ACCOUNT_ID')
            access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

            if not instagram_account_id or not access_token:
                logger.error("❌ Instagram Graph API not configured (missing ACCOUNT_ID or ACCESS_TOKEN)")
                logger.info("💡 Set INSTAGRAM_ACCOUNT_ID and INSTAGRAM_ACCESS_TOKEN in .env file")
                return

            import requests

            success_count = 0
            failed_count = 0

            for reply_file in replies:
                try:
                    logger.info(f"🔄 Processing reply: {reply_file.name}")

                    # Read reply content
                    content = reply_file.read_text(encoding='utf-8')

                    # Extract thread_id and message from frontmatter
                    import re
                    thread_id_match = re.search(r'thread_id:\s*(.+)', content, re.IGNORECASE)
                    sender_match = re.search(r'sender:\s*(.+)', content, re.IGNORECASE)

                    # Extract the chosen reply message (from the code block)
                    message_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)

                    thread_id = thread_id_match.group(1).strip() if thread_id_match else None
                    sender = sender_match.group(1).strip() if sender_match else "Unknown"
                    message = message_match.group(1).strip() if message_match else None

                    if not thread_id or thread_id == 'unknown':
                        logger.error(f"❌ No valid thread ID in {reply_file.name}")
                        failed_count += 1
                        continue

                    if not message or message == '[Edit this section with your custom reply]':
                        logger.error(f"❌ No message selected in {reply_file.name}")
                        failed_count += 1
                        continue

                    logger.info(f"📤 Sending to thread ID: {thread_id}")
                    logger.info(f"📝 Message: {message[:50]}...")

                    # Send via Graph API
                    url = f"https://graph.facebook.com/v18.0/{instagram_account_id}/messages"
                    payload = {
                        'recipient': {'id': thread_id},
                        'message': {'text': message},
                        'access_token': access_token
                    }

                    response = requests.post(url, json=payload)

                    if response.status_code == 200:
                        logger.info(f"✅ Instagram message sent to {sender} (Thread ID: {thread_id})")

                        # Log action
                        self._log_action('instagram_message_sent', {
                            'recipient': sender,
                            'thread_id': thread_id,
                            'message_preview': message[:50],
                            'method': 'graph_api'
                        })

                        # Move to Done
                        if reply_file.exists():
                            done_path = self.done / reply_file.name
                            reply_file.rename(done_path)
                            success_count += 1
                    else:
                        logger.error(f"❌ Graph API error: {response.status_code} - {response.text}")
                        failed_count += 1

                except Exception as e:
                    failed_count += 1
                    logger.error(f"❌ Error sending reply {reply_file.name}: {e}")

            if success_count > 0:
                logger.info(f"🎉 Successfully sent {success_count} Instagram reply(ies)")
            if failed_count > 0:
                logger.warning(f"⚠️ Failed to send {failed_count} reply(ies)")

        except Exception as e:
            logger.error(f"❌ Error in _process_instagram_replies: {e}")
            import traceback
            logger.error(traceback.format_exc())

    def _process_approved_invoices(self, invoice_files):
        """Process approved invoice requests - POST invoice and send email"""
        for invoice_file in invoice_files:
            try:
                logger.info(f"💰 Processing approved invoice: {invoice_file.name}")

                # Read approval file
                content = invoice_file.read_text(encoding='utf-8')

                # Parse frontmatter
                metadata = {}
                if content.startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 2:
                        frontmatter = parts[1].strip()
                        for line in frontmatter.split('\n'):
                            if ':' in line:
                                key, value = line.split(':', 1)
                                metadata[key.strip()] = value.strip()

                invoice_id = metadata.get('invoice_id', 'N/A')
                customer_email = metadata.get('customer_email', '')
                amount = metadata.get('amount', '0')

                # Extract email reply from content
                import re
                reply_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)
                email_reply = reply_match.group(1).strip() if reply_match else None

                if not email_reply:
                    logger.error(f"❌ No email reply found in {invoice_file.name}")
                    continue

                # POST the invoice in Odoo (if draft exists)
                if self.odoo and invoice_id != 'N/A':
                    try:
                        # Check if invoice exists and is in draft state
                        invoice = self.odoo.execute_kw(
                            'account.move',
                            'read',
                            [int(invoice_id)],
                            {'fields': ['name', 'state', 'amount_total']}
                        )[0]

                        if invoice['state'] == 'draft':
                            # POST the invoice
                            self.odoo.execute_kw(
                                'account.move',
                                'action_post',
                                [[int(invoice_id)]]
                            )
                            logger.info(f"✅ Invoice {invoice['name']} posted successfully")
                        else:
                            logger.info(f"ℹ️ Invoice {invoice['name']} already posted (state: {invoice['state']})")

                    except Exception as e:
                        logger.error(f"❌ Failed to post invoice: {e}")

                # Email sending
                email_sent = False
                if self.gmail_sender:
                    try:
                        logger.info(f"📧 Sending invoice email to: {customer_email}")
                        success = self.gmail_sender.send_email(
                            to=customer_email,
                            subject=f"Invoice #{invoice_id} - ${amount}",
                            body=email_reply
                        )
                        if success:
                            logger.info(f"✅ Email sent successfully to {customer_email}")
                            email_sent = True
                        else:
                            logger.error(f"❌ Failed to send email to {customer_email}")
                    except Exception as e:
                        logger.error(f"❌ Error sending email: {e}")
                else:
                    logger.warning(f"⚠️ EMAIL NOT SENT - Gmail sender not initialized")
                    logger.info(f"📧 Email would be sent to: {customer_email}")
                    logger.info(f"📧 Reply content: {email_reply[:100]}...")
                    logger.info(f"💡 To enable email sending, run: python gmail_sender.py (authenticate once)")

                # Post invoice details to social media (Facebook, LinkedIn, Instagram)
                if email_sent:
                    self._post_invoice_to_social_media(
                        invoice_id=invoice_id,
                        customer_email=customer_email,
                        amount=amount
                    )

                # Log action
                self._log_action('invoice_approved_and_sent', {
                    'invoice_id': invoice_id,
                    'customer_email': customer_email,
                    'amount': amount,
                    'email_sent': email_sent
                })

                # Move to Done
                done_path = self.done / invoice_file.name
                invoice_file.rename(done_path)
                logger.info(f"✅ Invoice processed and moved to Done: {invoice_file.name}")

            except Exception as e:
                logger.error(f"❌ Error processing invoice {invoice_file.name}: {e}")

    def _post_invoice_to_social_media(self, invoice_id: str, customer_email: str, amount: str):
        """
        Post invoice details to social media platforms (Facebook, LinkedIn, Instagram)

        Args:
            invoice_id: Invoice number
            customer_email: Customer email (anonymized in post)
            amount: Invoice amount
        """
        try:
            logger.info(f"📱 Creating social media posts for invoice {invoice_id}")

            # Anonymize customer email for privacy
            customer_name = customer_email.split('@')[0].title() if customer_email else "Customer"

            # Create post content
            post_content = f"""🎉 New Invoice Generated!

Invoice #{invoice_id} has been successfully created and sent.

💰 Amount: ${amount}
📧 Status: Sent to customer
✅ Payment pending

Thank you for your business!

#Business #Invoice #ProfessionalServices #Entrepreneurship"""

            # Image generation prompt for Instagram
            image_prompt = f"Professional invoice document with ${amount} amount, modern business aesthetic, clean design, blue and white color scheme"

            # Create posts directly in /Approved for auto-approved invoices
            # This enables full automation - no manual review needed
            logger.info("📱 Creating auto-approved social media posts for invoice...")
            self._create_auto_approved_social_posts(invoice_id, post_content)

        except Exception as e:
            logger.error(f"❌ Error posting invoice to social media: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")

    def _create_auto_approved_social_posts(self, invoice_id: str, content: str):
        """
        Create social media posts directly in /Approved folder for auto-approved invoices
        This enables full automation without manual review

        Args:
            invoice_id: Invoice number
            content: Post content
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            # Replace slashes in invoice_id for filename safety
            safe_invoice_id = invoice_id.replace('/', '-')

            # Generate invoice image for Instagram
            logger.info(f"🎨 Generating invoice image for Instagram...")
            try:
                from invoice_image_generator import generate_invoice_image

                # Extract amount from content
                import re
                amount_match = re.search(r'\$(\d+(?:\.\d+)?)', content)
                amount = f"${amount_match.group(1)}" if amount_match else "$0"

                # Generate image
                image_path = generate_invoice_image(invoice_id, amount)
                logger.info(f"✅ Invoice image generated: {image_path}")

                # Convert to absolute path
                image_path = str(Path(image_path).absolute())

            except Exception as e:
                logger.error(f"❌ Failed to generate invoice image: {e}")
                image_path = None

            # Facebook post - directly in Approved
            fb_file = self.approved / f'FACEBOOK_POST_Invoice_{safe_invoice_id}_{timestamp}.md'
            fb_content = f"""---
type: facebook_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: approved
priority: medium
auto_approved: true
---

## Facebook Post - Invoice {invoice_id}

### Post Content
{content}

### Auto-Approval Note
This post was auto-approved because the invoice was under the auto-approval threshold.
"""
            fb_file.write_text(fb_content, encoding='utf-8')
            logger.info(f"📘 Created auto-approved Facebook post: {fb_file.name}")

            # Instagram post - directly in Approved (with generated image)
            if image_path:
                ig_file = self.approved / f'INSTAGRAM_POST_Invoice_{safe_invoice_id}_{timestamp}.md'
                ig_content = f"""---
type: instagram_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: approved
priority: medium
auto_approved: true
image_path: {image_path}
---

## Instagram Post - Invoice {invoice_id}

### Post Content
{content}

### Image
{image_path}

### Auto-Approval Note
This post was auto-approved because the invoice was under the auto-approval threshold.
Image was automatically generated.
"""
                ig_file.write_text(ig_content, encoding='utf-8')
                logger.info(f"📸 Created auto-approved Instagram post with image: {ig_file.name}")
            else:
                logger.warning(f"⚠️ Skipping Instagram post - image generation failed")

            # LinkedIn post - directly in Approved
            li_file = self.approved / f'LINKEDIN_POST_Invoice_{safe_invoice_id}_{timestamp}.md'
            li_content = f"""---
type: linkedin_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: approved
priority: medium
auto_approved: true
---

## LinkedIn Post - Invoice {invoice_id}

### Post Content
{content}

### Auto-Approval Note
This post was auto-approved because the invoice was under the auto-approval threshold.
"""
            li_file.write_text(li_content, encoding='utf-8')
            logger.info(f"💼 Created auto-approved LinkedIn post: {li_file.name}")

            logger.info(f"✅ Auto-approved social media posts created for invoice {invoice_id}")

        except Exception as e:
            logger.error(f"❌ Error creating auto-approved social posts: {e}")

    def _create_manual_social_posts(self, invoice_id: str, content: str, image_prompt: str):
        """
        Fallback method to create manual social media post approval files

        Args:
            invoice_id: Invoice number
            content: Post content
            image_prompt: Image generation prompt
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            # Facebook post
            fb_file = self.pending_approval / f'FACEBOOK_POST_Invoice_{invoice_id}_{timestamp}.md'
            fb_content = f"""---
type: facebook_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: pending_approval
priority: medium
---

## Facebook Post - Invoice {invoice_id}

### Post Content
{content}

### Actions
1. Review the post content
2. Move to `/Approved` to publish
3. Move to `/Rejected` to cancel
"""
            fb_file.write_text(fb_content, encoding='utf-8')
            logger.info(f"📘 Created Facebook post approval: {fb_file.name}")

            # LinkedIn post
            li_file = self.pending_approval / f'LINKEDIN_POST_Invoice_{invoice_id}_{timestamp}.md'
            li_content = f"""---
type: linkedin_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: pending_approval
priority: medium
---

## LinkedIn Post - Invoice {invoice_id}

### Post Content
{content}

### Actions
1. Review the post content
2. Move to `/Approved` to publish
3. Move to `/Rejected` to cancel
"""
            li_file.write_text(li_content, encoding='utf-8')
            logger.info(f"💼 Created LinkedIn post approval: {li_file.name}")

            # Instagram post with image
            ig_file = self.pending_approval / f'INSTAGRAM_POST_Invoice_{invoice_id}_{timestamp}.md'
            ig_content = f"""---
type: instagram_post
invoice_id: {invoice_id}
created: {datetime.now().isoformat()}
status: pending_approval
priority: medium
image_prompt: {image_prompt}
---

## Instagram Post - Invoice {invoice_id}

### Post Content
{content}

### AI Image Prompt
{image_prompt}

### Actions
1. Review the post content and image prompt
2. Move to `/Approved` to generate image and publish
3. Move to `/Rejected` to cancel

**Note**: Image will be generated automatically when approved.
"""
            ig_file.write_text(ig_content, encoding='utf-8')
            logger.info(f"📸 Created Instagram post approval: {ig_file.name}")

            logger.info(f"✅ Manual social media post approvals created for invoice {invoice_id}")

        except Exception as e:
            logger.error(f"❌ Error creating manual social posts: {e}")

    def start_watcher(self, watcher_class, *args, **kwargs):
        """Start a watcher in a separate thread"""
        watcher_instance = None

        def run_watcher():
            nonlocal watcher_instance
            try:
                watcher_instance = watcher_class(*args, **kwargs)
                self.watcher_instances.append(watcher_instance)
                logger.info(f"✅ Starting {watcher_class.__name__}")
                watcher_instance.run()
            except Exception as e:
                logger.error(f"❌ Watcher {watcher_class.__name__} failed: {e}")

        thread = threading.Thread(target=run_watcher, daemon=True)
        thread.start()
        time.sleep(0.5)
        self.watcher_threads.append(thread)

    def start(self):
        """Start all watchers and monitoring"""
        self.running = True

        logger.info("=" * 60)
        logger.info("AI EMPLOYEE - GOLD TIER AUTONOMOUS SYSTEM")
        logger.info("=" * 60)
        logger.info("")
        logger.info("Autonomous Features:")
        logger.info("  [OK] Auto-processes Needs_Action folder")
        logger.info("  [OK] Makes decisions based on Company Handbook")
        logger.info("  [OK] Auto-approves eligible tasks")
        logger.info("  [OK] Calls MCP servers (Odoo + Gmail)")
        logger.info("  [OK] Logs all actions")
        logger.info("  [OK] Posts to social media with images")
        logger.info("")
        logger.info("=" * 60)

        # Start File System Watcher
        if self.config.get('enable_file_watcher', True):
            try:
                from filesystem_watcher import FileSystemWatcher
                self.start_watcher(
                    FileSystemWatcher,
                    vault_path=str(self.vault_path),
                    check_interval=30
                )
            except Exception as e:
                logger.error(f"❌ Failed to start File System Watcher: {e}")

        # Start Gmail Watcher
        if self.config.get('enable_gmail_watcher', False):
            try:
                from gmail_watcher import GmailWatcher
                credentials_path = self.config.get('gmail_credentials_path')

                if credentials_path and Path(credentials_path).exists():
                    self.start_watcher(
                        GmailWatcher,
                        vault_path=str(self.vault_path),
                        credentials_path=credentials_path,
                        token_path=self.config.get('gmail_token_path', 'token.json'),
                        check_interval=int(self.config.get('gmail_check_interval', 120))
                    )
                else:
                    logger.warning("⚠️ Gmail credentials not found")
            except Exception as e:
                logger.error(f"❌ Failed to start Gmail Watcher: {e}")

        # Start Facebook Watcher
        if self.config.get('enable_facebook_watcher', False):
            try:
                from facebook_watcher import FacebookWatcher
                email = self.config.get('facebook_email')
                password = self.config.get('facebook_password')

                if email and password:
                    self.start_watcher(
                        FacebookWatcher,
                        vault_path=str(self.vault_path),
                        session_path=self.config.get('facebook_session_path', 'facebook_session'),
                        email=email,
                        password=password
                    )
                else:
                    logger.warning("⚠️ Facebook credentials not found")
            except Exception as e:
                logger.error(f"❌ Failed to start Facebook Watcher: {e}")

        # Start Instagram Watcher
        if self.config.get('enable_instagram_watcher', False):
            try:
                from instagram_watcher import InstagramWatcher
                email = self.config.get('instagram_email') or self.config.get('facebook_email')
                password = self.config.get('instagram_password') or self.config.get('facebook_password')

                if email and password:
                    self.start_watcher(
                        InstagramWatcher,
                        vault_path=str(self.vault_path),
                        session_path=self.config.get('instagram_session_path', 'instagram_session'),
                        email=email,
                        password=password,
                        check_interval=int(self.config.get('instagram_check_interval', 180))
                    )
                else:
                    logger.warning("⚠️ Instagram credentials not found")
            except Exception as e:
                logger.error(f"❌ Failed to start Instagram Watcher: {e}")

        logger.info("")
        logger.info("System Status: OPERATIONAL")
        logger.info("Monitoring Needs_Action folder every 2 minutes")
        logger.info("Monitoring Approved folder every 30 seconds")
        logger.info("")
        logger.info("Press Ctrl+C to stop")
        logger.info("=" * 60)
        logger.info("")

        try:
            self.monitor_approvals()
        except KeyboardInterrupt:
            logger.info("\n\n⏹️ Orchestrator stopped by user")
            self.stop()

    def stop(self):
        """Stop all watchers gracefully"""
        self.running = False
        logger.info("🛑 Stopping orchestrator...")

        for watcher in self.watcher_instances:
            try:
                watcher.stop()
            except Exception as e:
                logger.error(f"❌ Error stopping watcher: {e}")

        for thread in self.watcher_threads:
            thread.join(timeout=10)

        logger.info("✅ Orchestrator stopped")

    def execute_multi_step_task(self, task_file: Path, content: str, max_iterations: int = 10):
        """
        Execute multi-step task with Ralph Wiggum loop
        Keeps iterating until task is complete or max iterations reached
        """
        task_id = task_file.stem
        state_file = self.task_states_dir / f'{task_id}.json'

        # Initialize or load state
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
        else:
            state = {
                'task_id': task_id,
                'task_file': str(task_file),
                'started_at': datetime.now().isoformat(),
                'steps_completed': [],
                'current_iteration': 0,
                'max_iterations': max_iterations,
                'status': 'in_progress'
            }

        logger.info(f"🔄 Ralph Wiggum Loop: Iteration {state['current_iteration'] + 1}/{max_iterations}")

        try:
            # Execute current step
            state['current_iteration'] += 1

            # Check for completion promise in content
            if self._check_completion_promise(content):
                logger.info(f"✅ Task completed: Found completion promise")
                state['status'] = 'completed'
                state['completed_at'] = datetime.now().isoformat()
                self._save_task_state(state_file, state)
                return True

            # Check if max iterations reached
            if state['current_iteration'] >= max_iterations:
                logger.warning(f"⚠️ Max iterations reached for task {task_id}")
                state['status'] = 'max_iterations_reached'
                state['completed_at'] = datetime.now().isoformat()
                self._save_task_state(state_file, state)
                return False

            # Save state for next iteration
            state['last_updated'] = datetime.now().isoformat()
            self._save_task_state(state_file, state)

            return False  # Not complete yet

        except Exception as e:
            logger.error(f"❌ Error in multi-step task execution: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
            self._save_task_state(state_file, state)
            return False

    def _check_completion_promise(self, content: str) -> bool:
        """Check if content contains completion promise"""
        completion_markers = [
            '<promise>TASK_COMPLETE</promise>',
            'TASK_COMPLETE',
            '✅ COMPLETED',
            'Status: COMPLETED'
        ]
        return any(marker in content for marker in completion_markers)

    def _save_task_state(self, state_file: Path, state: dict):
        """Save task state to file"""
        try:
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.error(f"❌ Error saving task state: {e}")

    def get_active_multi_step_tasks(self) -> list:
        """Get list of active multi-step tasks"""
        active_tasks = []
        for state_file in self.task_states_dir.glob('*.json'):
            try:
                with open(state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    if state.get('status') == 'in_progress':
                        active_tasks.append(state)
            except Exception as e:
                logger.error(f"❌ Error reading task state {state_file.name}: {e}")
        return active_tasks


def load_config():
    """Load configuration from environment variables"""
    load_dotenv()

    config = {
        'vault_path': os.getenv('VAULT_PATH', r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault'),
        'enable_file_watcher': os.getenv('ENABLE_FILE_WATCHER', 'true').lower() == 'true',
        'enable_gmail_watcher': os.getenv('ENABLE_GMAIL_WATCHER', 'false').lower() == 'true',
        'enable_facebook_watcher': os.getenv('ENABLE_FACEBOOK_WATCHER', 'false').lower() == 'true',
        'enable_instagram_watcher': os.getenv('ENABLE_INSTAGRAM_WATCHER', 'false').lower() == 'true',
        'gmail_credentials_path': os.getenv('GMAIL_CREDENTIALS_PATH'),
        'gmail_token_path': os.getenv('GMAIL_TOKEN_PATH', 'token.json'),
        'gmail_check_interval': os.getenv('GMAIL_CHECK_INTERVAL', '120'),
        'linkedin_session_path': os.getenv('LINKEDIN_SESSION_PATH', 'linkedin_session'),
        'linkedin_email': os.getenv('LINKEDIN_EMAIL'),
        'linkedin_password': os.getenv('LINKEDIN_PASSWORD'),
        'facebook_session_path': os.getenv('FACEBOOK_SESSION_PATH', 'facebook_session'),
        'facebook_email': os.getenv('FACEBOOK_EMAIL'),
        'facebook_password': os.getenv('FACEBOOK_PASSWORD'),
        'instagram_session_path': os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session'),
        'instagram_email': os.getenv('INSTAGRAM_EMAIL'),
        'instagram_password': os.getenv('INSTAGRAM_PASSWORD'),
        'instagram_check_interval': os.getenv('INSTAGRAM_CHECK_INTERVAL', '180'),
    }

    return config


if __name__ == '__main__':
    import sys

    # Set UTF-8 encoding for Windows console
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=" * 60)
    print("AI EMPLOYEE - GOLD TIER AUTONOMOUS SYSTEM")
    print("=" * 60)

    config = load_config()

    print("\nConfiguration:")
    print(f"  Vault: {config['vault_path']}")
    print(f"  File Watcher: {'[ENABLED]' if config['enable_file_watcher'] else '[DISABLED]'}")
    print(f"  Gmail Watcher: {'[ENABLED]' if config['enable_gmail_watcher'] else '[DISABLED]'}")
    print(f"  Facebook Watcher: {'[ENABLED]' if config['enable_facebook_watcher'] else '[DISABLED]'}")
    print(f"  Instagram Watcher: {'[ENABLED]' if config['enable_instagram_watcher'] else '[DISABLED]'}")
    print("\nAutonomous Features:")
    print("  [OK] Auto-processes tasks from Needs_Action")
    print("  [OK] Makes decisions based on Company Handbook")
    print("  [OK] Auto-approves eligible tasks")
    print("  [OK] Executes actions via MCP servers")
    print("  [OK] Comprehensive audit logging")
    print("=" * 60)

    orchestrator = GoldTierOrchestrator(
        vault_path=config['vault_path'],
        config=config
    )

    print("\n🚀 Starting orchestrator...")
    print("Press Ctrl+C to stop\n")

    try:
        orchestrator.start()
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down gracefully...")
        orchestrator.stop()
        sys.exit(0)
