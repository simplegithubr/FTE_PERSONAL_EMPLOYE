"""
CEO Briefing Generator - Weekly business audit and reporting
Part of Personal AI Employee Hackathon 0 - Gold Tier
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

# Import Odoo MCP Server for real accounting data
try:
    from odoo_mcp_server import OdooMCPServer
    ODOO_AVAILABLE = True
except ImportError:
    ODOO_AVAILABLE = False

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class CEOBriefingGenerator:
    """Generates weekly CEO briefings with business metrics and insights"""

    def __init__(self, vault_path: str, odoo_server: 'OdooMCPServer' = None):
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger('CEOBriefingGenerator')
        self.odoo = odoo_server

        # Folders
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.briefings = self.vault_path / 'Briefings'
        self.accounting = self.vault_path / 'Accounting'

        # Ensure briefings folder exists
        self.briefings.mkdir(exist_ok=True)

        # Initialize Odoo if not provided
        if not self.odoo and ODOO_AVAILABLE:
            try:
                odoo_url = os.getenv('ODOO_URL', 'http://localhost:8069')
                odoo_db = os.getenv('ODOO_DB', 'ai_employee')
                odoo_user = os.getenv('ODOO_USERNAME', 'admin')
                odoo_pass = os.getenv('ODOO_PASSWORD', 'admin')

                self.odoo = OdooMCPServer(odoo_url, odoo_db, odoo_user, odoo_pass)
                if self.odoo.authenticate():
                    self.logger.info(f"Connected to Odoo for financial data")
                else:
                    self.logger.warning(f"Odoo authentication failed - using log-based data only")
                    self.odoo = None
            except Exception as e:
                self.logger.warning(f"Could not connect to Odoo: {e}")
                self.odoo = None

    def generate_briefing(self, start_date: datetime = None, end_date: datetime = None) -> Path:
        """Generate CEO briefing for specified period"""

        # Default to last 7 days
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=7)

        self.logger.info(f'Generating briefing for {start_date.date()} to {end_date.date()}')

        # Collect data
        completed_tasks = self._analyze_completed_tasks(start_date, end_date)
        financial_data = self._analyze_financial_data(start_date, end_date)
        bottlenecks = self._identify_bottlenecks(start_date, end_date)
        suggestions = self._generate_suggestions(completed_tasks, financial_data)

        # Generate briefing content
        briefing_content = self._format_briefing(
            start_date, end_date,
            completed_tasks, financial_data,
            bottlenecks, suggestions
        )

        # Save briefing
        filename = f'CEO_BRIEFING_{start_date.strftime("%Y%m%d")}_{end_date.strftime("%Y%m%d")}.md'
        filepath = self.briefings / filename
        filepath.write_text(briefing_content, encoding='utf-8')

        self.logger.info(f'Briefing generated: {filename}')
        return filepath

    def _analyze_completed_tasks(self, start_date: datetime, end_date: datetime) -> dict:
        """Analyze completed tasks in the period"""
        tasks = {
            'total': 0,
            'by_type': defaultdict(int),
            'by_priority': defaultdict(int),
            'details': []
        }

        # Read completed task files
        for task_file in self.done.glob('*.md'):
            try:
                content = task_file.read_text(encoding='utf-8')

                # Parse frontmatter
                if content.startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 3:
                        frontmatter = parts[1]

                        # Extract metadata
                        metadata = {}
                        for line in frontmatter.split('\n'):
                            if ':' in line:
                                key, value = line.split(':', 1)
                                metadata[key.strip()] = value.strip()

                        # Check if in date range
                        created = metadata.get('created', '')
                        if created:
                            try:
                                task_date = datetime.fromisoformat(created.replace('Z', '+00:00'))
                                if start_date <= task_date <= end_date:
                                    tasks['total'] += 1

                                    task_type = metadata.get('type', 'unknown')
                                    tasks['by_type'][task_type] += 1

                                    priority = metadata.get('priority', 'medium')
                                    tasks['by_priority'][priority] += 1

                                    tasks['details'].append({
                                        'file': task_file.name,
                                        'type': task_type,
                                        'priority': priority,
                                        'date': created
                                    })
                            except:
                                pass

            except Exception as e:
                self.logger.debug(f'Error reading {task_file.name}: {e}')

        return tasks

    def _analyze_financial_data(self, start_date: datetime, end_date: datetime) -> dict:
        """Analyze financial data from Odoo and logs"""
        financial = {
            'revenue': 0.0,
            'expenses': 0.0,
            'invoices_created': 0,
            'payments_received': 0,
            'transactions': [],
            'bank_balance': 0.0,
            'outstanding_receivables': 0.0
        }

        # Get real data from Odoo if available
        if self.odoo:
            try:
                start_str = start_date.strftime('%Y-%m-%d')
                end_str = end_date.strftime('%Y-%m-%d')

                # Get revenue from Odoo
                revenue_data = self.odoo.get_revenue_summary(start_str, end_str)
                if 'error' not in revenue_data:
                    financial['revenue'] = revenue_data.get('total_revenue', 0.0)
                    financial['invoices_created'] = revenue_data.get('invoice_count', 0)
                    self.logger.info(f"Retrieved revenue from Odoo: ${financial['revenue']:.2f}")

                # Get expenses from Odoo
                expenses_data = self.odoo.get_expenses_summary(start_str, end_str)
                if 'error' not in expenses_data:
                    financial['expenses'] = expenses_data.get('total_expenses', 0.0)
                    self.logger.info(f"Retrieved expenses from Odoo: ${financial['expenses']:.2f}")

                # Get bank balance
                bank_data = self.odoo.get_bank_balance()
                if 'error' not in bank_data:
                    financial['bank_balance'] = bank_data.get('total_balance', 0.0)

                # Get outstanding invoices
                outstanding_data = self.odoo.get_outstanding_invoices()
                if 'error' not in outstanding_data:
                    financial['outstanding_receivables'] = outstanding_data.get('total_outstanding', 0.0)
                    financial['payments_received'] = outstanding_data.get('invoice_count', 0)

            except Exception as e:
                self.logger.warning(f"Error fetching Odoo data: {e}")

        # Supplement with log file data (for non-Odoo actions)
        for log_file in self.logs.glob('*.json'):
            try:
                logs = json.loads(log_file.read_text())

                for entry in logs:
                    timestamp = entry.get('timestamp', '')
                    if timestamp:
                        try:
                            log_date = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                            if start_date <= log_date <= end_date:
                                action = entry.get('action', '')

                                if action in ['invoice_created', 'invoice_created_and_sent']:
                                    result = entry.get('result', {})
                                    if isinstance(result, dict):
                                        amount = result.get('amount', 0)
                                        if amount and not self.odoo:  # Only count if Odoo not available
                                            financial['revenue'] += amount
                                            financial['invoices_created'] += 1

                                elif action == 'record_payment':
                                    financial['payments_received'] += 1
                                    result = entry.get('result', {})
                                    if isinstance(result, dict):
                                        amount = result.get('amount', 0)
                                        financial['transactions'].append({
                                            'type': 'payment',
                                            'amount': amount,
                                            'date': timestamp
                                        })
                        except:
                            pass

            except Exception as e:
                self.logger.debug(f'Error reading {log_file.name}: {e}')

        return financial

    def _identify_bottlenecks(self, start_date: datetime, end_date: datetime) -> list:
        """Identify bottlenecks and issues"""
        bottlenecks = []

        # Check for tasks that took too long
        # (Tasks that were created before period but completed during period)
        for task_file in self.done.glob('*.md'):
            try:
                content = task_file.read_text(encoding='utf-8')

                if content.startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 3:
                        frontmatter = parts[1]
                        metadata = {}
                        for line in frontmatter.split('\n'):
                            if ':' in line:
                                key, value = line.split(':', 1)
                                metadata[key.strip()] = value.strip()

                        created = metadata.get('created', '')
                        # Estimate completion from file modification time
                        completed = datetime.fromtimestamp(task_file.stat().st_mtime)

                        if created and start_date <= completed <= end_date:
                            try:
                                created_date = datetime.fromisoformat(created.replace('Z', '+00:00'))
                                duration = (completed - created_date).days

                                # Flag tasks that took more than 3 days
                                if duration > 3:
                                    bottlenecks.append({
                                        'task': task_file.name,
                                        'duration_days': duration,
                                        'type': metadata.get('type', 'unknown')
                                    })
                            except:
                                pass

            except Exception as e:
                self.logger.debug(f'Error analyzing {task_file.name}: {e}')

        return sorted(bottlenecks, key=lambda x: x['duration_days'], reverse=True)[:5]

    def _generate_suggestions(self, tasks: dict, financial: dict) -> list:
        """Generate proactive suggestions"""
        suggestions = []

        # Task-based suggestions
        if tasks['total'] == 0:
            suggestions.append({
                'category': 'Productivity',
                'suggestion': 'No tasks completed this week. Review task pipeline and priorities.',
                'priority': 'high'
            })
        elif tasks['total'] > 50:
            suggestions.append({
                'category': 'Productivity',
                'suggestion': f'High task volume ({tasks["total"]} tasks). Consider delegation or automation.',
                'priority': 'medium'
            })

        # Financial suggestions
        if financial['invoices_created'] > 0 and financial['payments_received'] == 0:
            suggestions.append({
                'category': 'Finance',
                'suggestion': 'Invoices created but no payments received. Follow up on outstanding invoices.',
                'priority': 'high'
            })

        if financial['revenue'] > 0:
            suggestions.append({
                'category': 'Finance',
                'suggestion': f'Revenue generated: ${financial["revenue"]:.2f}. Review profit margins and pricing.',
                'priority': 'low'
            })

        # General suggestions
        suggestions.append({
            'category': 'Operations',
            'suggestion': 'Review automation rules in Company_Handbook.md for optimization opportunities.',
            'priority': 'low'
        })

        return suggestions

    def _format_briefing(self, start_date, end_date, tasks, financial, bottlenecks, suggestions) -> str:
        """Format briefing as markdown"""

        content = f"""---
type: ceo_briefing
period_start: {start_date.date()}
period_end: {end_date.date()}
generated: {datetime.now().isoformat()}
---

# CEO Briefing
## Week of {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}

---

## Executive Summary

This briefing covers business operations and metrics for the week of {start_date.strftime('%B %d')} to {end_date.strftime('%B %d, %Y')}.

**Key Highlights:**
- **Tasks Completed**: {tasks['total']}
- **Revenue Generated**: ${financial['revenue']:.2f}
- **Invoices Created**: {financial['invoices_created']}
- **Payments Received**: {financial['payments_received']}

---

## 📊 Task Completion Analysis

### Overall Performance
- **Total Tasks Completed**: {tasks['total']}
- **Average per Day**: {tasks['total'] / 7:.1f}

### By Task Type
"""

        for task_type, count in sorted(tasks['by_type'].items(), key=lambda x: x[1], reverse=True):
            content += f"- **{task_type.title()}**: {count}\n"

        content += "\n### By Priority\n"
        for priority, count in sorted(tasks['by_priority'].items(), key=lambda x: x[1], reverse=True):
            content += f"- **{priority.title()}**: {count}\n"

        content += f"""

---

## 💰 Financial Summary

### Revenue
- **Total Revenue**: ${financial['revenue']:.2f}
- **Invoices Created**: {financial['invoices_created']}
- **Payments Received**: {financial['payments_received']}

### Expenses
- **Total Expenses**: ${financial['expenses']:.2f}

### Net Position
- **Net Profit/Loss**: ${financial['revenue'] - financial['expenses']:.2f}

### Cash Position
- **Bank Balance**: ${financial['bank_balance']:.2f}
- **Outstanding Receivables**: ${financial['outstanding_receivables']:.2f}
- **Total Available**: ${financial['bank_balance'] + financial['outstanding_receivables']:.2f}

"""

        if financial['transactions']:
            content += "### Recent Transactions\n"
            for txn in financial['transactions'][:5]:
                content += f"- {txn['type'].title()}: ${txn['amount']:.2f} on {txn['date'][:10]}\n"

        content += "\n---\n\n## 🚧 Bottlenecks & Issues\n\n"

        if bottlenecks:
            for bottleneck in bottlenecks:
                content += f"### {bottleneck['task']}\n"
                content += f"- **Duration**: {bottleneck['duration_days']} days\n"
                content += f"- **Type**: {bottleneck['type']}\n"
                content += f"- **Action**: Review process and identify delays\n\n"
        else:
            content += "*No significant bottlenecks identified.*\n\n"

        content += "---\n\n## 💡 Proactive Suggestions\n\n"

        for suggestion in suggestions:
            priority_emoji = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}
            emoji = priority_emoji.get(suggestion['priority'], '⚪')
            content += f"### {emoji} {suggestion['category']}\n"
            content += f"{suggestion['suggestion']}\n\n"

        content += f"""---

## 📈 Trends & Insights

### Week-over-Week Comparison
*Requires historical data - will be available after multiple weeks*

### Recommendations
1. Continue monitoring task completion rates
2. Follow up on outstanding invoices
3. Review and optimize automation rules
4. Schedule time for strategic planning

---

## Next Steps

- [ ] Review bottlenecks and address delays
- [ ] Follow up on high-priority suggestions
- [ ] Update business goals if needed
- [ ] Schedule next week's priorities

---

*Generated by AI Employee on {datetime.now().strftime('%Y-%m-%d at %H:%M')}*
*This briefing is automatically generated every Sunday at 8 PM*
"""

        return content


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    generator = CEOBriefingGenerator(vault_path)

    # Generate briefing for last 7 days
    briefing_path = generator.generate_briefing()

    print(f'CEO Briefing generated: {briefing_path}')
    print(f'Location: {briefing_path.absolute()}')


if __name__ == '__main__':
    main()
