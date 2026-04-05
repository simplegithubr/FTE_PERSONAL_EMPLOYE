"""
Weekly Business and Accounting Audit with CEO Briefing
Part of Personal AI Employee Hackathon 0 - Gold Tier

Collects data from:
- Odoo (invoices, payments, expenses)
- Social media (LinkedIn, Facebook, Instagram)
- Gmail (important emails)
- Obsidian vault (tasks completed)

Generates comprehensive CEO briefing
"""

import os
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class WeeklyCEOBriefing:
    """Generate weekly CEO briefing from all business data sources"""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger('CEOBriefing')

        # Odoo credentials
        self.odoo_url = os.getenv('ODOO_URL', 'http://localhost:8069')
        self.odoo_db = os.getenv('ODOO_DB', 'odoo')
        self.odoo_username = os.getenv('ODOO_USERNAME')
        self.odoo_password = os.getenv('ODOO_PASSWORD')

    def collect_odoo_data(self, start_date: datetime, end_date: datetime) -> dict:
        """Collect financial data from Odoo"""
        self.logger.info("Collecting Odoo financial data...")

        try:
            # Authenticate with Odoo
            auth_url = f"{self.odoo_url}/web/session/authenticate"
            auth_data = {
                "jsonrpc": "2.0",
                "params": {
                    "db": self.odoo_db,
                    "login": self.odoo_username,
                    "password": self.odoo_password
                }
            }

            session = requests.Session()
            auth_response = session.post(auth_url, json=auth_data)

            if not auth_response.ok:
                self.logger.error("Odoo authentication failed")
                return {}

            # Get invoices for the week
            search_url = f"{self.odoo_url}/web/dataset/call_kw"

            # Search invoices
            invoice_data = {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {
                    "model": "account.move",
                    "method": "search_read",
                    "args": [[
                        ["invoice_date", ">=", start_date.strftime("%Y-%m-%d")],
                        ["invoice_date", "<=", end_date.strftime("%Y-%m-%d")],
                        ["move_type", "in", ["out_invoice", "out_refund"]]
                    ]],
                    "kwargs": {
                        "fields": ["name", "partner_id", "amount_total", "state", "invoice_date"]
                    }
                }
            }

            invoice_response = session.post(search_url, json=invoice_data)
            invoices = invoice_response.json().get("result", [])

            # Calculate metrics
            total_invoices = len(invoices)
            paid_invoices = len([inv for inv in invoices if inv.get("state") == "posted"])
            total_revenue = sum(inv.get("amount_total", 0) for inv in invoices)

            return {
                "total_invoices": total_invoices,
                "paid_invoices": paid_invoices,
                "pending_invoices": total_invoices - paid_invoices,
                "total_revenue": total_revenue,
                "invoices": invoices
            }

        except Exception as e:
            self.logger.error(f"Error collecting Odoo data: {e}")
            return {}

    def collect_social_media_data(self, start_date: datetime, end_date: datetime) -> dict:
        """Collect social media metrics from vault"""
        self.logger.info("Collecting social media data...")

        social_data = {
            "linkedin": {"posts": 0, "engagements": 0},
            "facebook": {"posts": 0, "engagements": 0},
            "instagram": {"posts": 0, "engagements": 0}
        }

        try:
            # Check Social_Media folder in vault
            social_folder = self.vault_path / "Social_Media"
            if not social_folder.exists():
                return social_data

            # Count posts from this week
            for post_file in social_folder.glob("*.md"):
                try:
                    content = post_file.read_text(encoding='utf-8')

                    # Parse frontmatter to get date and platform
                    if "---" in content:
                        frontmatter = content.split("---")[1]

                        # Check if post is from this week
                        if "date:" in frontmatter:
                            post_date_str = [line for line in frontmatter.split("\n") if "date:" in line][0]
                            post_date_str = post_date_str.split("date:")[1].strip()

                            # Simple date check (can be improved)
                            if start_date.strftime("%Y-%m-%d") <= post_date_str <= end_date.strftime("%Y-%m-%d"):
                                # Determine platform
                                if "linkedin" in content.lower():
                                    social_data["linkedin"]["posts"] += 1
                                elif "facebook" in content.lower():
                                    social_data["facebook"]["posts"] += 1
                                elif "instagram" in content.lower():
                                    social_data["instagram"]["posts"] += 1
                except Exception as e:
                    self.logger.warning(f"Error reading post file {post_file}: {e}")
                    continue

            return social_data

        except Exception as e:
            self.logger.error(f"Error collecting social media data: {e}")
            return social_data

    def collect_email_data(self, start_date: datetime, end_date: datetime) -> dict:
        """Collect email metrics from vault"""
        self.logger.info("Collecting email data...")

        email_data = {
            "total_emails": 0,
            "important_emails": 0,
            "emails_sent": 0
        }

        try:
            # Check Email folder in vault
            email_folder = self.vault_path / "Email"
            if not email_folder.exists():
                return email_data

            # Count emails from this week
            for email_file in email_folder.glob("*.md"):
                try:
                    stat = email_file.stat()
                    file_time = datetime.fromtimestamp(stat.st_mtime)

                    if start_date <= file_time <= end_date:
                        email_data["total_emails"] += 1

                        content = email_file.read_text(encoding='utf-8')
                        if "important" in content.lower() or "urgent" in content.lower():
                            email_data["important_emails"] += 1

                except Exception as e:
                    self.logger.warning(f"Error reading email file {email_file}: {e}")
                    continue

            return email_data

        except Exception as e:
            self.logger.error(f"Error collecting email data: {e}")
            return email_data

    def collect_task_data(self, start_date: datetime, end_date: datetime) -> dict:
        """Collect completed tasks from vault"""
        self.logger.info("Collecting task completion data...")

        task_data = {
            "completed_tasks": 0,
            "pending_tasks": 0
        }

        try:
            # Check Done folder
            done_folder = self.vault_path / "Done"
            if done_folder.exists():
                for task_file in done_folder.glob("*.md"):
                    stat = task_file.stat()
                    file_time = datetime.fromtimestamp(stat.st_mtime)

                    if start_date <= file_time <= end_date:
                        task_data["completed_tasks"] += 1

            # Check Needs_Action folder
            needs_action_folder = self.vault_path / "Needs_Action"
            if needs_action_folder.exists():
                task_data["pending_tasks"] = len(list(needs_action_folder.glob("*.md")))

            return task_data

        except Exception as e:
            self.logger.error(f"Error collecting task data: {e}")
            return task_data

    def generate_briefing(self, week_start: datetime = None) -> str:
        """Generate comprehensive CEO briefing"""

        if week_start is None:
            # Default to last Monday
            today = datetime.now()
            week_start = today - timedelta(days=today.weekday() + 7)

        week_end = week_start + timedelta(days=6)

        self.logger.info(f"Generating CEO briefing for week: {week_start.date()} to {week_end.date()}")

        # Collect all data
        odoo_data = self.collect_odoo_data(week_start, week_end)
        social_data = self.collect_social_media_data(week_start, week_end)
        email_data = self.collect_email_data(week_start, week_end)
        task_data = self.collect_task_data(week_start, week_end)

        # Generate briefing markdown
        briefing = f"""---
title: CEO Briefing - Week of {week_start.strftime('%B %d, %Y')}
date: {datetime.now().strftime('%Y-%m-%d')}
type: ceo-briefing
week_start: {week_start.strftime('%Y-%m-%d')}
week_end: {week_end.strftime('%Y-%m-%d')}
---

# CEO Briefing
## Week of {week_start.strftime('%B %d')} - {week_end.strftime('%B %d, %Y')}

---

## 📊 Financial Summary

### Revenue & Invoicing
- **Total Invoices**: {odoo_data.get('total_invoices', 0)}
- **Paid Invoices**: {odoo_data.get('paid_invoices', 0)}
- **Pending Invoices**: {odoo_data.get('pending_invoices', 0)}
- **Total Revenue**: ${odoo_data.get('total_revenue', 0):,.2f}

### Key Metrics
- **Average Invoice Value**: ${(odoo_data.get('total_revenue', 0) / max(odoo_data.get('total_invoices', 1), 1)):,.2f}
- **Collection Rate**: {(odoo_data.get('paid_invoices', 0) / max(odoo_data.get('total_invoices', 1), 1) * 100):.1f}%

---

## 📱 Social Media Performance

### LinkedIn
- **Posts Published**: {social_data['linkedin']['posts']}
- **Engagement**: {social_data['linkedin']['engagements']} interactions

### Facebook
- **Posts Published**: {social_data['facebook']['posts']}
- **Engagement**: {social_data['facebook']['engagements']} interactions

### Instagram
- **Posts Published**: {social_data['instagram']['posts']}
- **Engagement**: {social_data['instagram']['engagements']} interactions

**Total Social Media Activity**: {sum(p['posts'] for p in social_data.values())} posts

---

## 📧 Email Activity

- **Total Emails Processed**: {email_data.get('total_emails', 0)}
- **Important/Urgent Emails**: {email_data.get('important_emails', 0)}
- **Emails Sent**: {email_data.get('emails_sent', 0)}

---

## ✅ Task Management

- **Tasks Completed**: {task_data.get('completed_tasks', 0)}
- **Pending Tasks**: {task_data.get('pending_tasks', 0)}

---

## 🎯 Action Items for Next Week

"""

        # Add action items based on data
        action_items = []

        if odoo_data.get('pending_invoices', 0) > 0:
            action_items.append(f"- Follow up on {odoo_data['pending_invoices']} pending invoices")

        if task_data.get('pending_tasks', 0) > 5:
            action_items.append(f"- Review and prioritize {task_data['pending_tasks']} pending tasks")

        if email_data.get('important_emails', 0) > 0:
            action_items.append(f"- Address {email_data['important_emails']} important emails")

        if sum(p['posts'] for p in social_data.values()) < 5:
            action_items.append("- Increase social media posting frequency")

        if not action_items:
            action_items.append("- Continue current operations")

        briefing += "\n".join(action_items)

        briefing += f"""

---

## 📈 Week-over-Week Comparison

*Previous week data will be available after multiple weeks of briefings*

---

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Generated by**: Personal AI Employee System

"""

        # Save briefing to vault
        briefing_folder = self.vault_path / "CEO_Briefings"
        briefing_folder.mkdir(exist_ok=True)

        briefing_file = briefing_folder / f"CEO_Briefing_{week_start.strftime('%Y-%m-%d')}.md"
        briefing_file.write_text(briefing, encoding='utf-8')

        self.logger.info(f"CEO briefing saved to: {briefing_file}")

        return briefing


def main():
    """Generate weekly CEO briefing"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    briefing_gen = WeeklyCEOBriefing(vault_path)
    briefing = briefing_gen.generate_briefing()

    print("CEO Briefing Generated!")
    print(f"\nPreview:\n{briefing[:500]}...")


if __name__ == '__main__':
    main()
