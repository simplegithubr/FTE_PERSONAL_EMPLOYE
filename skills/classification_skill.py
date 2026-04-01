"""
Classification Skill
Classifies tasks and messages by priority, type, and urgency
"""
from datetime import datetime
from typing import Dict, Any, List
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class ClassificationSkill(BaseSkill):
    """Skill for classifying tasks and messages"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="Classification",
            description="Classify tasks by priority, type, and urgency",
            version="1.0.0"
        )

        # Classification rules
        self.priority_keywords = {
            'high': ['urgent', 'asap', 'emergency', 'critical', 'important', 'invoice', 'payment'],
            'medium': ['soon', 'follow up', 'reminder', 'question', 'request'],
            'low': ['fyi', 'info', 'update', 'notification', 'newsletter']
        }

        self.task_types = {
            'invoice': ['invoice', 'bill', 'payment', 'charge', 'amount due'],
            'reply': ['reply', 'respond', 'answer', 'get back'],
            'social_post': ['post', 'share', 'publish', 'social media'],
            'email': ['email', 'message', 'mail'],
            'meeting': ['meeting', 'call', 'appointment', 'schedule'],
            'document': ['document', 'file', 'attachment', 'pdf']
        }

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify a task or message

        Args:
            task_data: {
                'content': str,              # Content to classify
                'subject': str (optional),   # Subject line
                'sender': str (optional),    # Sender information
                'metadata': dict (optional)  # Additional metadata
            }

        Returns:
            Result dictionary with classification
        """
        # Validate required fields
        is_valid, error_msg = self.validate_task_data(task_data, ['content'])
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required field: content'
            }

        content = task_data['content'].lower()
        subject = task_data.get('subject', '').lower()
        sender = task_data.get('sender', '')

        try:
            self.logger.info('Classifying task')

            # Classify priority
            priority = self._classify_priority(content, subject)

            # Classify task type
            task_type = self._classify_task_type(content, subject)

            # Determine urgency
            urgency = self._determine_urgency(content, subject, priority)

            # Suggest action
            suggested_action = self._suggest_action(task_type, priority, urgency)

            classification = {
                'priority': priority,
                'task_type': task_type,
                'urgency': urgency,
                'suggested_action': suggested_action,
                'requires_approval': priority == 'high' or task_type in ['invoice', 'social_post'],
                'auto_reply_eligible': priority == 'low' and task_type == 'email'
            }

            # Log the action
            self.log_action('task_classified', {
                'classification': classification,
                'content_preview': task_data['content'][:100]
            })

            return {
                'success': True,
                'message': f'Task classified as {priority} priority {task_type}',
                'data': classification
            }

        except Exception as e:
            self.logger.error(f'Classification error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to classify task: {str(e)}'
            }

    def _classify_priority(self, content: str, subject: str) -> str:
        """Classify priority based on keywords"""
        text = f"{content} {subject}"

        # Check for high priority keywords
        for keyword in self.priority_keywords['high']:
            if keyword in text:
                return 'high'

        # Check for medium priority keywords
        for keyword in self.priority_keywords['medium']:
            if keyword in text:
                return 'medium'

        # Check for low priority keywords
        for keyword in self.priority_keywords['low']:
            if keyword in text:
                return 'low'

        # Default to medium
        return 'medium'

    def _classify_task_type(self, content: str, subject: str) -> str:
        """Classify task type based on keywords"""
        text = f"{content} {subject}"

        # Score each task type
        scores = {}
        for task_type, keywords in self.task_types.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scores[task_type] = score

        # Return highest scoring type
        if scores:
            return max(scores.items(), key=lambda x: x[1])[0]

        return 'general'

    def _determine_urgency(self, content: str, subject: str, priority: str) -> str:
        """Determine urgency level"""
        text = f"{content} {subject}"

        urgent_keywords = ['urgent', 'asap', 'immediately', 'now', 'today']

        if any(keyword in text for keyword in urgent_keywords):
            return 'urgent'
        elif priority == 'high':
            return 'high'
        elif priority == 'medium':
            return 'normal'
        else:
            return 'low'

    def _suggest_action(self, task_type: str, priority: str, urgency: str) -> str:
        """Suggest appropriate action"""
        if urgency == 'urgent':
            return 'immediate_attention'
        elif task_type == 'invoice' and priority == 'high':
            return 'create_invoice_approval'
        elif task_type == 'reply' and priority == 'low':
            return 'auto_reply'
        elif task_type == 'social_post':
            return 'create_post_approval'
        elif priority == 'high':
            return 'create_approval_request'
        else:
            return 'queue_for_review'

    def classify_batch(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Classify multiple tasks at once

        Args:
            tasks: List of task data dictionaries

        Returns:
            Result dictionary with all classifications
        """
        results = []

        for task in tasks:
            result = self.execute(task)
            if result['success']:
                results.append({
                    'task': task,
                    'classification': result['data']
                })

        return {
            'success': True,
            'message': f'Classified {len(results)} tasks',
            'data': {
                'classifications': results,
                'count': len(results)
            }
        }


if __name__ == "__main__":
    # Test the classification skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Classification Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = ClassificationSkill(vault_path=vault_path)

    # Test cases
    test_tasks = [
            {
                'content': 'URGENT: Invoice payment due today for $5000',
                'subject': 'Payment Required ASAP',
                'sender': 'billing@company.com'
            },
            {
                'content': 'Please reply to this email when you get a chance',
                'subject': 'Quick question',
                'sender': 'colleague@work.com'
            },
            {
                'content': 'FYI - Newsletter for this week',
                'subject': 'Weekly Update',
                'sender': 'newsletter@company.com'
            },
            {
                'content': 'Can you post this on our social media channels?',
                'subject': 'Social Media Request',
                'sender': 'marketing@company.com'
            }
    ]

    for i, task in enumerate(test_tasks, 1):
        print(f"\nTest {i}:")
        print(f"Subject: {task['subject']}")
        print(f"Content: {task['content'][:50]}...")

        result = skill.execute(task)

        if result['success']:
            classification = result['data']
            print(f"Priority: {classification['priority']}")
            print(f"Type: {classification['task_type']}")
            print(f"Urgency: {classification['urgency']}")
            print(f"Suggested Action: {classification['suggested_action']}")
            print(f"Requires Approval: {classification['requires_approval']}")
        else:
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)
    print("Testing batch classification...")

    batch_result = skill.classify_batch(test_tasks)
    if batch_result['success']:
        print(f"Successfully classified {batch_result['data']['count']} tasks")

    print("\nAll tests completed!")
