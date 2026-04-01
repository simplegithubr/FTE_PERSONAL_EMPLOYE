"""
CEO Briefing Skill
Generates weekly business briefings with metrics and insights
"""
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any
import json
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class CEOBriefingSkill(BaseSkill):
    """Skill for generating CEO briefings and business reports"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="CEOBriefing",
            description="Generate weekly CEO briefings with business metrics",
            version="1.0.0"
        )

        self.briefings_dir = self.vault_path / 'Briefings'
        self.briefings_dir.mkdir(parents=True, exist_ok=True)

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a CEO briefing

        Args:
            task_data: {
                'period': str (optional),  # 'weekly', 'monthly', 'custom'
                'start_date': str (optional),
                'end_date': str (optional)
            }

        Returns:
            Result dictionary with briefing path
        """
        period = task_data.get('period', 'weekly')

        try:
            self.logger.info(f'Generating {period} CEO briefing')

            # Determine date range
            if period == 'weekly':
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
            elif period == 'monthly':
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)
            else:
                start_date = datetime.fromisoformat(task_data.get('start_date', datetime.now().isoformat()))
                end_date = datetime.fromisoformat(task_data.get('end_date', datetime.now().isoformat()))

            # Gather data
            briefing_data = self._gather_briefing_data(start_date, end_date)

            # Generate briefing
            briefing_content = self._generate_briefing_content(
                briefing_data,
                start_date,
                end_date,
                period
            )

            # Save briefing
            filename = f'CEO_Briefing_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
            filepath = self.briefings_dir / filename

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(briefing_content)

            # Log the action
            self.log_action('ceo_briefing_generated', {
                'period': period,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'filename': filename
            })

            return {
                'success': True,
                'message': f'CEO briefing generated: {filename}',
                'data': {
                    'filepath': str(filepath),
                    'filename': filename,
                    'period': period,
                    'metrics': briefing_data
                }
            }

        except Exception as e:
            self.logger.error(f'CEO briefing generation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to generate CEO briefing: {str(e)}'
            }

    def _gather_briefing_data(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Gather data for the briefing"""
        data = {
            'tasks_completed': 0,
            'tasks_pending': 0,
            'approvals_processed': 0,
            'revenue': 0.0,
            'invoices_created': 0,
            'social_posts': 0,
            'emails_processed': 0,
            'top_actions': []
        }

        # Read logs from date range
        log_files = sorted(self.logs_dir.glob('*.json'))

        for log_file in log_files:
            try:
                # Check if log file is in date range
                file_date_str = log_file.stem  # YYYY-MM-DD
                file_date = datetime.strptime(file_date_str, '%Y-%m-%d')

                if start_date <= file_date <= end_date:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            logs = json.loads(content)
                            if not isinstance(logs, list):
                                logs = [logs]

                            # Analyze logs
                            for log in logs:
                                action = log.get('action', '')

                                if 'invoice' in action.lower():
                                    data['invoices_created'] += 1
                                    details = log.get('details', {})
                                    amount = details.get('amount', 0)
                                    if amount:
                                        data['revenue'] += float(amount)

                                if 'post' in action.lower():
                                    data['social_posts'] += 1

                                if 'email' in action.lower():
                                    data['emails_processed'] += 1

                                if 'approval' in action.lower():
                                    data['approvals_processed'] += 1

            except Exception as e:
                self.logger.warning(f'Could not process log file {log_file.name}: {e}')

        # Count pending tasks
        data['tasks_pending'] = len(list(self.needs_action.glob('*.md')))
        data['tasks_pending'] += len(list(self.pending_approval.glob('*.md')))

        # Count completed tasks
        data['tasks_completed'] = len(list(self.done.glob('*.md')))

        return data

    def _generate_briefing_content(
        self,
        data: Dict[str, Any],
        start_date: datetime,
        end_date: datetime,
        period: str
    ) -> str:
        """Generate briefing markdown content"""

        content = f"""---
type: ceo_briefing
period: {period}
start_date: {start_date.strftime('%Y-%m-%d')}
end_date: {end_date.strftime('%Y-%m-%d')}
generated: {datetime.now().isoformat()}
---

# CEO Briefing - {period.title()}
**Period**: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

This briefing covers the {period} period from {start_date.strftime('%B %d')} to {end_date.strftime('%B %d, %Y')}.

## Key Metrics

### Financial
- **Revenue**: ${data['revenue']:.2f}
- **Invoices Created**: {data['invoices_created']}

### Operations
- **Tasks Completed**: {data['tasks_completed']}
- **Tasks Pending**: {data['tasks_pending']}
- **Approvals Processed**: {data['approvals_processed']}

### Communications
- **Social Media Posts**: {data['social_posts']}
- **Emails Processed**: {data['emails_processed']}

## Performance Analysis

### Highlights
"""

        # Add highlights based on data
        if data['revenue'] > 0:
            content += f"- Generated ${data['revenue']:.2f} in revenue from {data['invoices_created']} invoices\n"

        if data['social_posts'] > 0:
            content += f"- Published {data['social_posts']} social media posts\n"

        if data['tasks_completed'] > 0:
            content += f"- Completed {data['tasks_completed']} tasks\n"

        content += f"""
### Areas for Attention
"""

        if data['tasks_pending'] > 10:
            content += f"- High number of pending tasks ({data['tasks_pending']}) - consider prioritization\n"

        if data['approvals_processed'] == 0:
            content += "- No approvals processed this period - check approval workflow\n"

        content += f"""
## Recommendations

1. **Task Management**: {"Continue current pace" if data['tasks_completed'] > 5 else "Increase task completion rate"}
2. **Revenue**: {"Strong performance" if data['revenue'] > 1000 else "Focus on revenue generation"}
3. **Communications**: {"Active engagement" if data['social_posts'] > 3 else "Increase social media presence"}

## Next Period Goals

- Complete pending tasks: {data['tasks_pending']}
- Maintain revenue momentum
- Increase automation efficiency

---
*Generated by AI Employee - CEO Briefing Skill v1.0.0*
"""

        return content


if __name__ == "__main__":
    # Test the CEO briefing skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing CEO Briefing Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Briefings"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Needs_Action"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Pending_Approval"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Done"), exist_ok=True)

    # Create sample log data
    today = datetime.now()
    log_file = os.path.join(vault_path, "Logs", f"{today.strftime('%Y-%m-%d')}.json")

    sample_logs = [
        {
            "timestamp": today.isoformat(),
            "skill": "Invoice",
            "action": "invoice_approval_created",
            "details": {"customer_email": "client1@example.com", "amount": 5000}
        },
        {
            "timestamp": today.isoformat(),
            "skill": "Invoice",
            "action": "invoice_approval_created",
            "details": {"customer_email": "client2@example.com", "amount": 2500}
        },
        {
            "timestamp": today.isoformat(),
            "skill": "SocialPost",
            "action": "social_post_approval_created",
            "details": {"platform": "facebook"}
        },
        {
            "timestamp": today.isoformat(),
            "skill": "Reply",
            "action": "email_sent",
            "details": {"recipient": "user@example.com"}
        }
    ]

    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(sample_logs, f, indent=2)

    # Create some sample task files
    with open(os.path.join(vault_path, "Done", "task1.md"), 'w') as f:
        f.write("# Completed Task 1")
    with open(os.path.join(vault_path, "Done", "task2.md"), 'w') as f:
        f.write("# Completed Task 2")
    with open(os.path.join(vault_path, "Needs_Action", "pending1.md"), 'w') as f:
        f.write("# Pending Task 1")

    skill = CEOBriefingSkill(vault_path=vault_path)

    # Test cases
    test_cases = [
        {'period': 'weekly'},
        {'period': 'monthly'}
    ]

    for i, task_data in enumerate(test_cases, 1):
        print(f"\nTest {i}:")
        print(f"Period: {task_data['period']}")

        result = skill.execute(task_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Filename: {data['filename']}")
            print(f"\nMetrics:")
            metrics = data['metrics']
            print(f"  - Revenue: ${metrics['revenue']:.2f}")
            print(f"  - Invoices: {metrics['invoices_created']}")
            print(f"  - Tasks Completed: {metrics['tasks_completed']}")
            print(f"  - Tasks Pending: {metrics['tasks_pending']}")
            print(f"  - Social Posts: {metrics['social_posts']}")
            print(f"  - Emails: {metrics['emails_processed']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)

    # Check created files
    briefings_dir = os.path.join(vault_path, "Briefings")
    briefing_files = [f for f in os.listdir(briefings_dir) if f.startswith('CEO_Briefing')]
    print(f"\nCreated {len(briefing_files)} briefing(s) in /Briefings")

    if briefing_files:
        print("\nBriefing files (last 3):")
        for file in sorted(briefing_files)[-3:]:
            print(f"  - {file}")

    print("\nAll tests completed!")
