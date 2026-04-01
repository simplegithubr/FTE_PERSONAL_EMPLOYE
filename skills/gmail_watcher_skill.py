"""
Gmail Watcher Skill
Monitors Gmail inbox and processes important emails
"""
from datetime import datetime
from typing import Dict, Any, List
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class GmailWatcherSkill(BaseSkill):
    """Skill for monitoring Gmail inbox"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="GmailWatcher",
            description="Monitor Gmail inbox for important emails",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process Gmail monitoring task

        Args:
            task_data: {
                'operation': str,  # 'check', 'mark_read', 'archive'
                'email_id': str (optional),
                'filters': dict (optional)
            }

        Returns:
            Result dictionary
        """
        operation = task_data.get('operation', 'check')

        try:
            if operation == 'check':
                return self._check_inbox(task_data)
            elif operation == 'mark_read':
                return self._mark_as_read(task_data)
            elif operation == 'archive':
                return self._archive_email(task_data)
            else:
                return {
                    'success': False,
                    'error': f'Unknown operation: {operation}',
                    'message': 'Valid operations: check, mark_read, archive'
                }

        except Exception as e:
            self.logger.error(f'Gmail watcher error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Gmail operation failed: {str(e)}'
            }

    def _check_inbox(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check inbox for new emails"""
        # This would integrate with gmail_watcher.py
        self.logger.info('Checking Gmail inbox')

        # Log the action
        self.log_action('gmail_check', {
            'timestamp': datetime.now().isoformat()
        })

        return {
            'success': True,
            'message': 'Gmail inbox checked',
            'data': {
                'operation': 'check',
                'timestamp': datetime.now().isoformat()
            }
        }

    def _mark_as_read(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Mark email as read"""
        email_id = task_data.get('email_id')

        if not email_id:
            return {
                'success': False,
                'error': 'Missing email_id',
                'message': 'email_id is required for mark_read operation'
            }

        self.logger.info(f'Marking email as read: {email_id}')

        # Log the action
        self.log_action('gmail_mark_read', {
            'email_id': email_id
        })

        return {
            'success': True,
            'message': f'Email marked as read: {email_id}',
            'data': {
                'operation': 'mark_read',
                'email_id': email_id
            }
        }

    def _archive_email(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Archive email"""
        email_id = task_data.get('email_id')

        if not email_id:
            return {
                'success': False,
                'error': 'Missing email_id',
                'message': 'email_id is required for archive operation'
            }

        self.logger.info(f'Archiving email: {email_id}')

        # Log the action
        self.log_action('gmail_archive', {
            'email_id': email_id
        })

        return {
            'success': True,
            'message': f'Email archived: {email_id}',
            'data': {
                'operation': 'archive',
                'email_id': email_id
            }
        }


if __name__ == "__main__":
    # Test the Gmail watcher skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Gmail Watcher Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = GmailWatcherSkill(vault_path=vault_path)

    # Test cases
    test_cases = [
        {
            'operation': 'check',
            'description': 'Check inbox for new emails'
        },
        {
            'operation': 'mark_read',
            'email_id': 'email_12345',
            'description': 'Mark email as read'
        },
        {
            'operation': 'archive',
            'email_id': 'email_67890',
            'description': 'Archive email'
        },
        {
            'operation': 'mark_read',
            'description': 'Mark email as read (missing email_id - should fail)'
        }
    ]

    for i, task_data in enumerate(test_cases, 1):
        print(f"\nTest {i}: {task_data['description']}")
        print(f"Operation: {task_data['operation']}")
        if 'email_id' in task_data:
            print(f"Email ID: {task_data['email_id']}")

        # Remove description before executing
        test_data = {k: v for k, v in task_data.items() if k != 'description'}
        result = skill.execute(test_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Operation: {data['operation']}")
            if 'email_id' in data:
                print(f"Email ID: {data['email_id']}")
        else:
            print(f"Status: FAILED (Expected)")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)
    print("\nNote: This is a skill wrapper for gmail_watcher.py")
    print("Integrate with actual Gmail API for production use.")
    print("\nAll tests completed!")
