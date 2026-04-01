---
name: post-social-media
description: Create social media post drafts for approval across Facebook, Instagram, and Twitter
---

# Social Media Poster

Creates social media post drafts that go through human-in-the-loop approval workflow before posting.

## Usage

Post to single platform:
```
/post-social-media --platform facebook --content "Your post content here"
```

Post to multiple platforms:
```
/post-social-media --platforms facebook,instagram,twitter --content "Your post content here"
```

## What This Skill Does

1. Creates draft post file in `/Pending_Approval/` folder
2. Includes post content, platform, and metadata
3. Waits for human to move file to `/Approved/` or `/Rejected/`
4. Orchestrator processes approved posts automatically
5. Logs all actions to audit trail

## Implementation

```python
import os
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from audit_logger import AuditLogger

def create_post_draft(vault_path: str, platform: str, content: str):
    """Create post draft for approval"""
    vault = Path(vault_path)
    pending = vault / 'Pending_Approval'
    pending.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'{platform.upper()}_POST_{timestamp}.md'

    draft_content = f"""---
type: {platform.lower()}_post
created: {datetime.now().isoformat()}
status: pending_approval
platform: {platform}
---

## {platform} Post Draft

**Created**: {datetime.now().isoformat()}
**Platform**: {platform}
**Status**: Pending Approval

### Content
{content}

## Instructions

To approve this post:
1. Review the content above
2. Move this file to the `/Approved/` folder

To reject this post:
1. Move this file to the `/Rejected/` folder
2. Add rejection reason in notes below

## Notes
Add any feedback or changes here.
"""

    filepath = pending / filename
    filepath.write_text(draft_content, encoding='utf-8')

    return filepath

def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--platform', help='Single platform (facebook, instagram, twitter)')
    parser.add_argument('--platforms', help='Multiple platforms (comma-separated)')
    parser.add_argument('--content', required=True, help='Post content')
    args = parser.parse_args()

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    logger = AuditLogger(vault_path)

    # Determine platforms
    if args.platforms:
        platforms = [p.strip() for p in args.platforms.split(',')]
    elif args.platform:
        platforms = [args.platform]
    else:
        print("Error: Must specify --platform or --platforms")
        return

    # Create drafts
    created_files = []
    for platform in platforms:
        filepath = create_post_draft(vault_path, platform, args.content)
        created_files.append(filepath.name)

        logger.log_action(
            action=f'create_post_draft_{platform}',
            actor='SocialMediaPoster',
            target=f'{platform} Account',
            parameters={'content': args.content[:100]},
            approval_status='pending',
            result=f'Draft created: {filepath.name}',
            success=True
        )

        print(f"✓ Created draft: {filepath.name}")

    print(f"\nCreated {len(created_files)} post draft(s)")
    print("Move to /Approved/ folder to post")

if __name__ == '__main__':
    main()
```

## Supported Platforms

- Facebook
- Instagram
- Twitter

## Notes

- All posts require human approval before posting
- Orchestrator automatically processes approved posts
- Posts are logged to audit trail
- Failed posts remain in /Approved/ for retry
