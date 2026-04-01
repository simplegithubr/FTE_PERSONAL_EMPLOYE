"""
Approval Manager - Auto-approves low priority items after timeout
Part of Personal AI Employee Hackathon 0 - Gold Tier
"""

import os
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class ApprovalManager:
    """Manages approval workflow with auto-approval for low priority items"""

    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.check_interval = check_interval
        self.logger = logging.getLogger('ApprovalManager')

        # Auto-approval timeout (5 minutes)
        self.auto_approve_timeout = timedelta(minutes=5)

        # Ensure folders exist
        self.pending_approval.mkdir(exist_ok=True)
        self.approved.mkdir(exist_ok=True)
        self.rejected.mkdir(exist_ok=True)

    def parse_frontmatter(self, content: str) -> dict:
        """Extract frontmatter from markdown file"""
        if not content.startswith('---'):
            return {}

        try:
            # Find end of frontmatter
            end_idx = content.find('---', 3)
            if end_idx == -1:
                return {}

            frontmatter = content[3:end_idx].strip()
            metadata = {}

            for line in frontmatter.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()

            return metadata
        except Exception as e:
            self.logger.error(f'Error parsing frontmatter: {e}')
            return {}

    def check_pending_approvals(self):
        """Check pending approval files and auto-approve if conditions met"""
        pending_files = list(self.pending_approval.glob('*.md'))

        if not pending_files:
            self.logger.debug('No pending approvals')
            return

        self.logger.info(f'Checking {len(pending_files)} pending approval(s)...')

        for filepath in pending_files:
            try:
                # Read file
                content = filepath.read_text(encoding='utf-8')
                metadata = self.parse_frontmatter(content)

                # Check if auto-approve is enabled
                auto_approve = metadata.get('auto_approve', 'false').lower() == 'true'
                priority = metadata.get('priority', 'high').lower()
                created_str = metadata.get('created', '')

                if not auto_approve:
                    self.logger.debug(f'{filepath.name}: Manual approval required')
                    continue

                # Parse creation time
                try:
                    created_time = datetime.fromisoformat(created_str)
                except:
                    self.logger.warning(f'{filepath.name}: Invalid created timestamp')
                    continue

                # Check file modification time
                file_mtime = datetime.fromtimestamp(filepath.stat().st_mtime)

                # If file was modified after creation, user edited it - reset timer
                if file_mtime > created_time + timedelta(seconds=10):
                    self.logger.info(f'{filepath.name}: File modified by user, resetting timer')
                    continue

                # Check if timeout has passed
                age = datetime.now() - created_time
                remaining = self.auto_approve_timeout - age

                if age >= self.auto_approve_timeout:
                    self.logger.info(f'[AUTO-APPROVE] {filepath.name} (Priority: {priority}, Age: {int(age.total_seconds()/60)}m)')

                    # Move to Approved folder
                    approved_path = self.approved / filepath.name
                    filepath.rename(approved_path)

                    self.logger.info(f'  Moved to /Approved: {filepath.name}')

                    # Trigger appropriate poster based on type
                    file_type = metadata.get('type', '')
                    if 'facebook_reply' in file_type:
                        self.logger.info('  Facebook reply approved - manual sending required')
                        # Note: facebook_reply_poster removed for hackathon simplicity
                    elif 'linkedin' in file_type:
                        self.logger.info('  Triggering LinkedIn poster...')
                        # Add LinkedIn poster trigger here

                else:
                    remaining_mins = int(remaining.total_seconds() / 60)
                    remaining_secs = int(remaining.total_seconds() % 60)
                    self.logger.debug(f'{filepath.name}: Auto-approve in {remaining_mins}m {remaining_secs}s')

            except Exception as e:
                self.logger.error(f'Error processing {filepath.name}: {e}')

    def run(self):
        """Main monitoring loop"""
        self.logger.info('Approval Manager starting...')
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Auto-approve timeout: {int(self.auto_approve_timeout.total_seconds()/60)} minutes')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        self.logger.info('=' * 60)

        while True:
            try:
                self.check_pending_approvals()

                # Sleep in small increments for responsive shutdown
                for _ in range(self.check_interval):
                    time.sleep(1)

            except KeyboardInterrupt:
                self.logger.info('Shutting down...')
                break
            except Exception as e:
                self.logger.error(f'Error in main loop: {e}')
                time.sleep(self.check_interval)

        self.logger.info('Approval Manager stopped')


def main():
    """Main entry point"""
    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    check_interval = int(os.getenv('APPROVAL_CHECK_INTERVAL', '60'))

    manager = ApprovalManager(vault_path, check_interval)

    print('=' * 60)
    print('Approval Manager')
    print('=' * 60)
    print(f'Vault: {vault_path}')
    print(f'Auto-approve timeout: 5 minutes')
    print(f'Check interval: {check_interval} seconds')
    print('Press Ctrl+C to stop')
    print('=' * 60)
    print()

    manager.run()


if __name__ == '__main__':
    main()
