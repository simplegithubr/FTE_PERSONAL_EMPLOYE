"""
Centralized Audit Logger - Gold Tier Requirement
Logs all actions with timestamp, actor, target, parameters, approval status, and result
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

class AuditLogger:
    """Centralized audit logging system for all AI Employee actions"""

    def __init__(self, vault_path: str):
        """
        Initialize audit logger

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_dir = self.vault_path / 'Logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger('AuditLogger')

    def log_action(
        self,
        action: str,
        actor: str,
        target: str,
        parameters: Optional[Dict[str, Any]] = None,
        approval_status: Optional[str] = None,
        result: Optional[str] = None,
        success: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log an action to the audit trail

        Args:
            action: Action type (e.g., 'post_facebook', 'send_email', 'create_invoice')
            actor: Who performed the action (e.g., 'FacebookPoster', 'GmailWatcher', 'Human')
            target: Target of the action (e.g., 'Facebook Page', 'john@example.com', 'Invoice #123')
            parameters: Action parameters (e.g., {'content': 'Hello world', 'visibility': 'public'})
            approval_status: Approval status ('approved', 'rejected', 'auto_approved', 'pending', None)
            result: Result description (e.g., 'Posted successfully', 'Failed: Network error')
            success: Whether action succeeded
            metadata: Additional metadata
        """
        try:
            # Create log entry
            entry = {
                'timestamp': datetime.now().isoformat(),
                'action': action,
                'actor': actor,
                'target': target,
                'parameters': parameters or {},
                'approval_status': approval_status,
                'result': result,
                'success': success,
                'metadata': metadata or {}
            }

            # Get today's log file
            log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'

            # Load existing logs
            logs = []
            if log_file.exists():
                try:
                    logs = json.loads(log_file.read_text(encoding='utf-8'))
                except json.JSONDecodeError:
                    self.logger.error(f'Failed to parse existing log file: {log_file}')
                    logs = []

            # Append new entry
            logs.append(entry)

            # Write back to file
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')

            self.logger.debug(f'Logged action: {action} by {actor}')

        except Exception as e:
            self.logger.error(f'Failed to log action: {e}')

    def log_watcher_check(self, watcher_name: str, items_found: int, success: bool = True):
        """Log a watcher check"""
        self.log_action(
            action='watcher_check',
            actor=watcher_name,
            target='External Source',
            parameters={'items_found': items_found},
            result=f'Found {items_found} new items' if success else 'Check failed',
            success=success
        )

    def log_post(self, platform: str, content: str, approval_status: str, success: bool, result: str):
        """Log a social media post"""
        self.log_action(
            action=f'post_{platform.lower()}',
            actor=f'{platform}Poster',
            target=f'{platform} Account',
            parameters={'content': content[:100]},
            approval_status=approval_status,
            result=result,
            success=success
        )

    def log_message_send(self, platform: str, recipient: str, message: str, success: bool, result: str):
        """Log a message send"""
        self.log_action(
            action=f'send_message_{platform.lower()}',
            actor=f'{platform}MessageSender',
            target=recipient,
            parameters={'message': message[:100]},
            result=result,
            success=success
        )

    def log_email(self, recipient: str, subject: str, approval_status: str, success: bool, result: str):
        """Log an email send"""
        self.log_action(
            action='send_email',
            actor='EmailSender',
            target=recipient,
            parameters={'subject': subject},
            approval_status=approval_status,
            result=result,
            success=success
        )

    def log_accounting_query(self, query_type: str, parameters: Dict, result: Any, success: bool):
        """Log an accounting/Odoo query"""
        self.log_action(
            action=f'accounting_query_{query_type}',
            actor='OdooMCPServer',
            target='Odoo Database',
            parameters=parameters,
            result=str(result)[:200] if result else None,
            success=success
        )

    def log_ceo_briefing(self, success: bool, result: str):
        """Log CEO briefing generation"""
        self.log_action(
            action='generate_ceo_briefing',
            actor='CEOBriefingGenerator',
            target='Briefings Folder',
            result=result,
            success=success
        )

    def log_approval_decision(self, action_file: str, decision: str, approver: str = 'Human'):
        """Log an approval decision"""
        self.log_action(
            action='approval_decision',
            actor=approver,
            target=action_file,
            parameters={'decision': decision},
            approval_status=decision,
            result=f'Action {decision}',
            success=True
        )

    def get_logs_for_date(self, date: str) -> list:
        """
        Get all logs for a specific date

        Args:
            date: Date in YYYY-MM-DD format

        Returns:
            List of log entries
        """
        log_file = self.logs_dir / f'{date}.json'

        if not log_file.exists():
            return []

        try:
            return json.loads(log_file.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            self.logger.error(f'Failed to parse log file: {log_file}')
            return []

    def get_logs_for_date_range(self, start_date: str, end_date: str) -> list:
        """
        Get all logs for a date range

        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            List of log entries
        """
        from datetime import datetime, timedelta

        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')

        all_logs = []
        current = start

        while current <= end:
            date_str = current.strftime('%Y-%m-%d')
            logs = self.get_logs_for_date(date_str)
            all_logs.extend(logs)
            current += timedelta(days=1)

        return all_logs

    def get_action_summary(self, start_date: str, end_date: str) -> Dict:
        """
        Get summary of actions for date range

        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Summary dict with counts by action type, success rate, etc.
        """
        logs = self.get_logs_for_date_range(start_date, end_date)

        summary = {
            'total_actions': len(logs),
            'successful_actions': sum(1 for log in logs if log.get('success')),
            'failed_actions': sum(1 for log in logs if not log.get('success')),
            'actions_by_type': {},
            'actions_by_actor': {},
            'approval_stats': {
                'approved': 0,
                'rejected': 0,
                'auto_approved': 0,
                'pending': 0
            }
        }

        for log in logs:
            # Count by action type
            action = log.get('action', 'unknown')
            summary['actions_by_type'][action] = summary['actions_by_type'].get(action, 0) + 1

            # Count by actor
            actor = log.get('actor', 'unknown')
            summary['actions_by_actor'][actor] = summary['actions_by_actor'].get(actor, 0) + 1

            # Count approval stats
            approval = log.get('approval_status')
            if approval in summary['approval_stats']:
                summary['approval_stats'][approval] += 1

        return summary


def main():
    """Test audit logger"""
    import os
    from dotenv import load_dotenv

    load_dotenv()
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    logger = AuditLogger(vault_path)

    print('=' * 60)
    print('Audit Logger - Gold Tier')
    print('=' * 60)
    print(f'Vault: {vault_path}')
    print(f'Logs Directory: {logger.logs_dir}')
    print('=' * 60)

    # Test logging
    print('\nLogging test actions...')

    logger.log_post(
        platform='Facebook',
        content='Test post content',
        approval_status='approved',
        success=True,
        result='Posted successfully'
    )

    logger.log_watcher_check(
        watcher_name='FacebookWatcher',
        items_found=3,
        success=True
    )

    logger.log_accounting_query(
        query_type='revenue_summary',
        parameters={'start_date': '2024-01-01', 'end_date': '2024-01-31'},
        result={'total_revenue': 50000},
        success=True
    )

    print('✓ Test actions logged')

    # Get summary
    print('\nGenerating summary...')
    today = datetime.now().strftime('%Y-%m-%d')
    summary = logger.get_action_summary(today, today)

    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
