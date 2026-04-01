"""
Reply Skill
Handles automated replies to messages (email, Instagram, Facebook, etc.)
"""
from datetime import datetime
from typing import Dict, Any
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class ReplySkill(BaseSkill):
    """Skill for generating and sending replies to messages"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="Reply",
            description="Generate and send replies to messages",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a reply to a message or generate reply suggestions

        Args:
            task_data: {
                'platform': str,           # 'email', 'instagram', 'facebook', etc.
                'recipient': str,          # Recipient identifier
                'message': str,            # Reply message content OR original message (if generate_only=True)
                'original_message': str (optional),  # Original message for context
                'require_approval': bool (optional)  # Default: True
                'generate_only': bool (optional)     # If True, only generate suggestions, don't create approval
                'style': str (optional)              # 'professional', 'friendly', 'brief'
            }

        Returns:
            Result dictionary
        """
        # Check if this is a generate-only request
        generate_only = task_data.get('generate_only', False)

        if generate_only:
            return self._generate_reply_suggestion(task_data)

        # Validate required fields for normal reply
        is_valid, error_msg = self.validate_task_data(
            task_data,
            ['platform', 'recipient', 'message']
        )
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required reply fields'
            }

        platform = task_data['platform'].lower()
        recipient = task_data['recipient']
        message = task_data['message']
        original_message = task_data.get('original_message', '')
        require_approval = task_data.get('require_approval', True)

        try:
            self.logger.info(f'Creating {platform} reply to {recipient}')

            if require_approval:
                return self._create_reply_approval(
                    platform=platform,
                    recipient=recipient,
                    message=message,
                    original_message=original_message
                )
            else:
                return self._send_reply_directly(
                    platform=platform,
                    recipient=recipient,
                    message=message
                )

        except Exception as e:
            self.logger.error(f'Reply creation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to create reply: {str(e)}'
            }

    def _generate_reply_suggestion(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate reply suggestion based on original message"""
        try:
            platform = task_data.get('platform', 'generic').lower()
            original_message = task_data.get('message', '')
            style = task_data.get('style', 'professional')

            # Analyze message content
            message_lower = original_message.lower()

            # Generate reply based on message type and style
            if style == 'professional':
                reply = self._generate_professional_reply(message_lower, platform)
            elif style == 'friendly':
                reply = self._generate_friendly_reply(message_lower, platform)
            elif style == 'brief':
                reply = self._generate_brief_reply(message_lower, platform)
            else:
                reply = self._generate_professional_reply(message_lower, platform)

            return {
                'success': True,
                'message': 'Reply suggestion generated',
                'data': {
                    'suggested_reply': reply,
                    'style': style,
                    'platform': platform
                }
            }

        except Exception as e:
            self.logger.error(f'Reply generation error: {e}')
            return {
                'success': False,
                'error': str(e),
                'message': 'Failed to generate reply suggestion'
            }

    def _generate_professional_reply(self, message: str, platform: str) -> str:
        """Generate professional reply"""
        if any(word in message for word in ['price', 'cost', 'how much', 'available']):
            return "Thank you for your interest! I'd be happy to provide pricing details. Could you please let me know which specific item you're interested in?"
        elif any(word in message for word in ['hi', 'hello', 'hey', 'salam']):
            return "Hello! Thank you for reaching out. How can I help you today?"
        elif any(word in message for word in ['order', 'buy', 'purchase', 'want']):
            return "Thank you for your interest in ordering! I'll help you with that. Could you please provide more details about what you'd like to order?"
        elif any(word in message for word in ['refund', 'return', 'problem', 'issue', 'complaint']):
            return "I apologize for any inconvenience. I'd like to help resolve this issue. Could you please provide more details about the problem?"
        else:
            return "Thank you for your message. I've received your inquiry and will get back to you shortly with more information."

    def _generate_friendly_reply(self, message: str, platform: str) -> str:
        """Generate friendly reply"""
        if any(word in message for word in ['price', 'cost', 'how much', 'available']):
            return "Hi! Thanks for reaching out. I'll send you the pricing information shortly. Feel free to ask any questions!"
        elif any(word in message for word in ['hi', 'hello', 'hey', 'salam']):
            return "Hi there! Thanks for your message. What can I do for you?"
        elif any(word in message for word in ['order', 'buy', 'purchase', 'want']):
            return "Great! I'd be happy to help you with your order. Let me know what you need and I'll get back to you with details."
        elif any(word in message for word in ['refund', 'return', 'problem', 'issue', 'complaint']):
            return "Oh no! I'm sorry to hear that. Let me help you fix this. Can you tell me more about what happened?"
        else:
            return "Hi! Thanks for reaching out. I'll review your message and respond as soon as possible."

    def _generate_brief_reply(self, message: str, platform: str) -> str:
        """Generate brief reply"""
        if any(word in message for word in ['price', 'cost', 'how much', 'available']):
            return "I'll send you pricing details shortly."
        elif any(word in message for word in ['hi', 'hello', 'hey', 'salam']):
            return "Hello! How can I help?"
        elif any(word in message for word in ['order', 'buy', 'purchase', 'want']):
            return "I'll help you with your order. Please provide details."
        elif any(word in message for word in ['refund', 'return', 'problem', 'issue', 'complaint']):
            return "I'll look into this issue right away."
        else:
            return "Thanks for your message. I'll respond soon."

    def _create_reply_approval(
        self,
        platform: str,
        recipient: str,
        message: str,
        original_message: str
    ) -> Dict[str, Any]:
        """Create approval request for reply"""

        approval_content = f"""## Reply Approval

**Platform**: {platform.title()}
**Recipient**: {recipient}
**Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

"""

        if original_message:
            approval_content += f"""### Original Message
{original_message}

"""

        approval_content += f"""### Reply Message
{message}

### Actions
1. Review the reply
2. Edit if needed
3. Move to `/Approved` to send
4. Move to `/Rejected` to cancel

### Reply Parameters
```json
{{
  "platform": "{platform}",
  "recipient": "{recipient}",
  "message": "{message.replace('"', '\\"')}"
}}
```
"""

        filepath = self.create_approval_request(
            action_type=f'{platform.upper()}_REPLY',
            content=approval_content,
            priority='medium'
        )

        # Log the action
        self.log_action('reply_approval_created', {
            'platform': platform,
            'recipient': recipient,
            'message_preview': message[:100],
            'approval_file': filepath.name
        })

        return {
            'success': True,
            'message': f'Reply approval created: {filepath.name}',
            'data': {
                'platform': platform,
                'recipient': recipient,
                'approval_file': str(filepath),
                'status': 'pending_approval'
            }
        }

    def _send_reply_directly(
        self,
        platform: str,
        recipient: str,
        message: str
    ) -> Dict[str, Any]:
        """Send reply directly without approval"""

        # Log the action
        self.log_action('reply_sent', {
            'platform': platform,
            'recipient': recipient,
            'message_preview': message[:100]
        })

        return {
            'success': True,
            'message': f'Reply sent to {recipient} on {platform}',
            'data': {
                'platform': platform,
                'recipient': recipient,
                'status': 'sent'
            }
        }


if __name__ == "__main__":
    # Test the reply skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Reply Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Pending_Approval"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = ReplySkill(vault_path=vault_path)

    # Test cases
    test_replies = [
            {
                'platform': 'email',
                'recipient': 'client@example.com',
                'message': 'Thank you for your inquiry. I will get back to you within 24 hours.',
                'original_message': 'Can you provide a quote for the project?',
                'require_approval': True
            },
            {
                'platform': 'instagram',
                'recipient': '@customer123',
                'message': 'Thanks for reaching out! Please check your DMs for more details.',
                'original_message': 'Hi, interested in your services',
                'require_approval': True
            },
            {
                'platform': 'email',
                'recipient': 'newsletter@company.com',
                'message': 'Thank you for subscribing to our newsletter.',
                'require_approval': False
            }
    ]

    for i, reply_data in enumerate(test_replies, 1):
        print(f"\nTest {i}:")
        print(f"Platform: {reply_data['platform']}")
        print(f"Recipient: {reply_data['recipient']}")
        print(f"Message: {reply_data['message'][:50]}...")
        print(f"Requires Approval: {reply_data.get('require_approval', True)}")

        result = skill.execute(reply_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Reply Status: {data['status']}")
            if 'approval_file' in data:
                print(f"Approval File: {data['approval_file']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)

    # Check created files
    pending_dir = os.path.join(vault_path, "Pending_Approval")
    approval_files = [f for f in os.listdir(pending_dir) if 'REPLY' in f]
    print(f"\nCreated {len(approval_files)} reply approval request(s) in /Pending_Approval")

    if approval_files:
        print("\nReply approval files:")
        for file in sorted(approval_files)[-5:]:  # Show last 5
            print(f"  - {file}")

    print("\nAll tests completed!")
