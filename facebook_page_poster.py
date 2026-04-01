"""
Facebook Page Poster - Posts content to Facebook Page using Graph API
Part of Personal AI Employee Hackathon 0 - Gold Tier
"""

import os
import sys
import json
import logging
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from audit_logger import AuditLogger

# Load environment variables
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class FacebookPagePoster:
    """Posts content to Facebook Page using Graph API"""

    def __init__(self, vault_path: str, page_id: str, access_token: str):
        self.vault_path = Path(vault_path)
        self.page_id = page_id
        self.access_token = access_token
        self.logger = logging.getLogger('FacebookPagePoster')
        self.audit_logger = AuditLogger(str(vault_path))
        self.api_base = 'https://graph.facebook.com/v21.0'

        # Folders
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'

    def _make_api_request(self, endpoint: str, method: str = 'GET', data: dict = None) -> dict:
        """Make Graph API request"""
        url = f'{self.api_base}/{endpoint}'
        params = {'access_token': self.access_token}

        try:
            if method == 'GET':
                response = requests.get(url, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, params=params, data=data, timeout=30)
            else:
                raise ValueError(f'Unsupported method: {method}')

            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f'API request failed: {e}')
            if hasattr(e, 'response') and e.response is not None:
                self.logger.error(f'Response: {e.response.text}')
            return {}

    def create_draft(self, content: str, post_type: str = 'status') -> Path:
        """Create a draft post for approval"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        draft_content = f"""---
type: facebook_page_post
post_type: {post_type}
created: {datetime.now().isoformat()}
status: pending_approval
---

## Facebook Page Post Draft

**Type**: {post_type}
**Created**: {datetime.now().isoformat()}

### Content
{content}

## Approval Instructions
- Review the content above
- Move this file to `/Approved` folder to post
- Move to `/Rejected` folder to cancel

## Notes
Add any modifications or notes here before approving.
"""

        filepath = self.pending_approval / f'FBPAGE_POST_{timestamp}.md'
        filepath.write_text(draft_content, encoding='utf-8')

        self.logger.info(f'Draft created: {filepath.name}')
        return filepath

    def post_to_page(self, content: str) -> dict:
        """Post content to Facebook Page using Graph API"""
        result = {
            'success': False,
            'message': '',
            'post_id': None,
            'timestamp': datetime.now().isoformat()
        }

        try:
            self.logger.info('Posting to Facebook Page...')

            # Post to page feed
            response = self._make_api_request(
                f'{self.page_id}/feed',
                method='POST',
                data={'message': content}
            )

            if 'id' in response:
                result['success'] = True
                result['post_id'] = response['id']
                result['message'] = f'Post published successfully (ID: {response["id"]})'
                self.logger.info(result['message'])
            else:
                result['message'] = f'Post failed: {response}'
                self.logger.error(result['message'])

        except Exception as e:
            result['message'] = f'Error: {str(e)}'
            self.logger.error(result['message'])

        return result

    def send_message(self, recipient_id: str, message: str) -> dict:
        """Send a message to a user via Page inbox"""
        result = {
            'success': False,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }

        try:
            self.logger.info(f'Sending message to {recipient_id}...')

            # Send message
            response = self._make_api_request(
                f'{self.page_id}/messages',
                method='POST',
                data={
                    'recipient': json.dumps({'id': recipient_id}),
                    'message': json.dumps({'text': message})
                }
            )

            if 'message_id' in response:
                result['success'] = True
                result['message'] = f'Message sent successfully'
                self.logger.info(result['message'])
            else:
                result['message'] = f'Message failed: {response}'
                self.logger.error(result['message'])

        except Exception as e:
            result['message'] = f'Error: {str(e)}'
            self.logger.error(result['message'])

        return result

    def reply_to_comment(self, comment_id: str, message: str) -> dict:
        """Reply to a comment on a post"""
        result = {
            'success': False,
            'message': '',
            'timestamp': datetime.now().isoformat()
        }

        try:
            self.logger.info(f'Replying to comment {comment_id}...')

            # Reply to comment
            response = self._make_api_request(
                f'{comment_id}/comments',
                method='POST',
                data={'message': message}
            )

            if 'id' in response:
                result['success'] = True
                result['message'] = f'Reply posted successfully'
                self.logger.info(result['message'])
            else:
                result['message'] = f'Reply failed: {response}'
                self.logger.error(result['message'])

        except Exception as e:
            result['message'] = f'Error: {str(e)}'
            self.logger.error(result['message'])

        return result

    def process_approved_posts(self):
        """Process posts in Approved folder"""
        # Support both FBPAGE_POST and FACEBOOK_POST patterns
        approved_files = list(self.approved.glob('FBPAGE_POST_*.md')) + list(self.approved.glob('FACEBOOK_POST_*.md'))

        for filepath in approved_files:
            self.logger.info(f'Processing approved post: {filepath.name}')

            try:
                # Read post content
                content_text = filepath.read_text(encoding='utf-8')

                # Extract content between ### Content and ## Approval
                lines = content_text.split('\n')
                content_lines = []
                in_content = False

                for line in lines:
                    if '### Content' in line or '### Post Content' in line:
                        in_content = True
                        continue
                    elif line.startswith('##') and in_content:
                        break
                    elif in_content:
                        content_lines.append(line)

                content = '\n'.join(content_lines).strip()

                if not content:
                    self.logger.error('No content found in post')
                    continue

                # Post to Facebook Page
                result = self.post_to_page(content)

                # Log to centralized audit trail
                self.audit_logger.log_post(
                    platform='Facebook Page',
                    content=content,
                    approval_status='approved',
                    success=result.get('success', False),
                    result=result.get('message', 'Unknown result')
                )

                # Move to Done
                done_path = self.done / filepath.name
                filepath.rename(done_path)

                self.logger.info(f'Post processed and moved to Done')

            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')

                # Log failure
                self.audit_logger.log_post(
                    platform='Facebook Page',
                    content=content if 'content' in locals() else 'Unknown',
                    approval_status='approved',
                    success=False,
                    result=f'Error: {str(e)}'
                )

    def process_approved_replies(self):
        """Process replies in Approved folder"""
        reply_files = list(self.approved.glob('FBPAGE_REPLY_*.md'))

        for filepath in reply_files:
            self.logger.info(f'Processing approved reply: {filepath.name}')

            try:
                content = filepath.read_text(encoding='utf-8')

                # Extract metadata and reply
                recipient_id = None
                comment_id = None
                reply_text = None
                reply_type = None

                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if line.startswith('sender_id:'):
                        recipient_id = line.split(':', 1)[1].strip()
                    elif line.startswith('comment_id:'):
                        comment_id = line.split(':', 1)[1].strip()
                    elif line.startswith('type:'):
                        reply_type = line.split(':', 1)[1].strip()
                    elif '### Proposed Reply' in line or '### Reply' in line:
                        reply_lines = []
                        for j in range(i+1, len(lines)):
                            if lines[j].startswith('##') or lines[j].startswith('---'):
                                break
                            reply_lines.append(lines[j])
                        reply_text = '\n'.join(reply_lines).strip()
                        break

                if not reply_text:
                    self.logger.error('Missing reply text')
                    continue

                # Send reply based on type
                if 'comment' in reply_type and comment_id:
                    result = self.reply_to_comment(comment_id, reply_text)
                elif recipient_id:
                    result = self.send_message(recipient_id, reply_text)
                else:
                    self.logger.error('Missing recipient_id or comment_id')
                    continue

                if result['success']:
                    # Move to Done
                    done_path = self.done / filepath.name
                    filepath.rename(done_path)
                    self.logger.info(f'[OK] Reply sent and moved to Done')
                else:
                    self.logger.error(f'[ERROR] Failed to send reply')

            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print('Usage:')
        print('  python facebook_page_poster.py draft "Your post content"')
        print('  python facebook_page_poster.py post "Your post content"')
        print('  python facebook_page_poster.py process')
        return

    command = sys.argv[1]

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    page_id = os.getenv('FACEBOOK_PAGE_ID')
    access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN') or os.getenv('INSTAGRAM_ACCESS_TOKEN')

    if not page_id or not access_token:
        print('ERROR: FACEBOOK_PAGE_ID and access token must be set')
        return

    poster = FacebookPagePoster(vault_path, page_id, access_token)

    if command == 'draft':
        if len(sys.argv) < 3:
            print('ERROR: Content required for draft')
            return
        content = sys.argv[2]
        draft_path = poster.create_draft(content)
        print(f'Draft created: {draft_path}')
        print('Review and move to /Approved to post')

    elif command == 'post':
        if len(sys.argv) < 3:
            print('ERROR: Content required for post')
            return
        content = sys.argv[2]
        result = poster.post_to_page(content)
        print(f'Result: {result["message"]}')

    elif command == 'process':
        print('Processing approved posts and replies...')
        poster.process_approved_posts()
        poster.process_approved_replies()
        print('Done')

    else:
        print(f'Unknown command: {command}')


if __name__ == '__main__':
    main()
