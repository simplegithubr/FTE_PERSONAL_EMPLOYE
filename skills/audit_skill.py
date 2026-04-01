"""
Audit Skill
Manages audit logging and compliance tracking
"""
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
import json
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class AuditSkill(BaseSkill):
    """Skill for audit logging and compliance tracking"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="Audit",
            description="Audit logging and compliance tracking",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform audit operations

        Args:
            task_data: {
                'operation': str,  # 'log', 'query', 'report'
                'action': str (optional),
                'details': dict (optional),
                'date_range': dict (optional)  # {'start': 'YYYY-MM-DD', 'end': 'YYYY-MM-DD'}
            }

        Returns:
            Result dictionary
        """
        operation = task_data.get('operation', 'log')

        try:
            if operation == 'log':
                return self._log_audit_entry(task_data)
            elif operation == 'query':
                return self._query_audit_logs(task_data)
            elif operation == 'report':
                return self._generate_audit_report(task_data)
            else:
                return {
                    'success': False,
                    'error': f'Unknown operation: {operation}',
                    'message': 'Valid operations: log, query, report'
                }

        except Exception as e:
            self.logger.error(f'Audit operation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Audit operation failed: {str(e)}'
            }

    def _log_audit_entry(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Log an audit entry"""
        action = task_data.get('action', 'unknown')
        details = task_data.get('details', {})

        self.log_action(action, details)

        return {
            'success': True,
            'message': f'Audit entry logged: {action}',
            'data': {
                'action': action,
                'timestamp': datetime.now().isoformat()
            }
        }

    def _query_audit_logs(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Query audit logs"""
        date_range = task_data.get('date_range', {})
        action_filter = task_data.get('action')

        logs = []
        log_files = sorted(self.logs_dir.glob('*.json'))

        for log_file in log_files:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        file_logs = json.loads(content)
                        if isinstance(file_logs, list):
                            logs.extend(file_logs)
                        else:
                            logs.append(file_logs)
            except Exception as e:
                self.logger.warning(f'Could not read log file {log_file.name}: {e}')

        # Filter by action if specified
        if action_filter:
            logs = [log for log in logs if log.get('action') == action_filter]

        return {
            'success': True,
            'message': f'Found {len(logs)} audit entries',
            'data': {
                'logs': logs,
                'count': len(logs)
            }
        }

    def _generate_audit_report(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate audit report"""
        query_result = self._query_audit_logs(task_data)

        if not query_result['success']:
            return query_result

        logs = query_result['data']['logs']

        # Generate statistics
        action_counts = {}
        skill_counts = {}

        for log in logs:
            action = log.get('action', 'unknown')
            skill = log.get('skill', 'unknown')

            action_counts[action] = action_counts.get(action, 0) + 1
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

        report = f"""# Audit Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- Total Entries: {len(logs)}
- Date Range: {task_data.get('date_range', 'All time')}

## Actions
"""
        for action, count in sorted(action_counts.items(), key=lambda x: x[1], reverse=True):
            report += f"- {action}: {count}\n"

        report += "\n## Skills\n"
        for skill, count in sorted(skill_counts.items(), key=lambda x: x[1], reverse=True):
            report += f"- {skill}: {count}\n"

        return {
            'success': True,
            'message': 'Audit report generated',
            'data': {
                'report': report,
                'total_entries': len(logs),
                'action_counts': action_counts,
                'skill_counts': skill_counts
            }
        }


if __name__ == "__main__":
    # Test the audit skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Audit Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = AuditSkill(vault_path=vault_path)

    # Test 1: Log audit entries
    print("\nTest 1: Logging audit entries")
    test_logs = [
        {
            'operation': 'log',
            'action': 'invoice_created',
            'details': {'customer': 'client@example.com', 'amount': 5000}
        },
        {
            'operation': 'log',
            'action': 'email_sent',
            'details': {'recipient': 'user@example.com', 'subject': 'Test'}
        },
        {
            'operation': 'log',
            'action': 'invoice_created',
            'details': {'customer': 'another@example.com', 'amount': 2500}
        }
    ]

    for log_data in test_logs:
        result = skill.execute(log_data)
        if result['success']:
            print(f"  Logged: {log_data['action']}")
        else:
            print(f"  Failed: {result['error']}")

    # Test 2: Query audit logs
    print("\nTest 2: Querying all audit logs")
    query_result = skill.execute({'operation': 'query'})
    if query_result['success']:
        print(f"  Found {query_result['data']['count']} entries")
    else:
        print(f"  Query failed: {query_result['error']}")

    # Test 3: Query with filter
    print("\nTest 3: Querying filtered logs (invoice_created)")
    filter_result = skill.execute({
        'operation': 'query',
        'action': 'invoice_created'
    })
    if filter_result['success']:
        print(f"  Found {filter_result['data']['count']} invoice entries")
    else:
        print(f"  Query failed: {filter_result['error']}")

    # Test 4: Generate audit report
    print("\nTest 4: Generating audit report")
    report_result = skill.execute({'operation': 'report'})
    if report_result['success']:
        print(f"  Report generated with {report_result['data']['total_entries']} entries")
        print("\n" + report_result['data']['report'])
    else:
        print(f"  Report failed: {report_result['error']}")

    print("\n" + "-" * 50)
    print("All tests completed!")
