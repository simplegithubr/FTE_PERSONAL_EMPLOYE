---
name: facebook-page-poster
description: Post content to Facebook Page "Kinzaa's Bazar" with approval workflow
version: 1.0.0
---

# Facebook Page Poster Skill

Posts content to your Facebook Page using Graph API (not browser automation).

## Usage

```
/facebook-page-poster [command] [content]
```

## Commands

### 1. Create Draft Post
```
/facebook-page-poster draft "Your post content here"
```
Creates a draft in `/Pending_Approval` for human review.

### 2. Post Directly (Testing Only)
```
/facebook-page-poster post "Your post content here"
```
Posts immediately without approval (use for testing only).

### 3. Process Approved Posts
```
/facebook-page-poster process
```
Processes all approved posts from `/Approved` folder and posts them to Facebook Page.

## How It Works

1. **Draft Creation**: Creates markdown file in `/Pending_Approval`
2. **Human Review**: You review and move to `/Approved` or `/Rejected`
3. **Auto-Post**: Orchestrator detects approved files and posts them
4. **Audit Log**: All posts logged to `/Logs` with timestamp and result

## Requirements

- `FACEBOOK_PAGE_ID` in .env
- `FACEBOOK_PAGE_ACCESS_TOKEN` in .env (or `INSTAGRAM_ACCESS_TOKEN`)
- Valid access token with `pages_manage_posts` permission

## Examples

**Create a product announcement:**
```
/facebook-page-poster draft "🎉 New arrival! Check out our latest collection at Kinzaa's Bazar. Limited stock available!"
```

**Process all approved posts:**
```
/facebook-page-poster process
```

## Notes

- Uses Graph API (reliable, no browser automation)
- Respects Facebook rate limits
- All posts require approval by default
- Supports text posts (images coming soon)

## Troubleshooting

**Error: "Invalid OAuth access token"**
- Token expired, run: `python refresh_facebook_token.py`

**Error: "Permission denied"**
- Missing `pages_manage_posts` permission
- Regenerate token with correct permissions

---

## Implementation

```python
import sys
import os
sys.path.append(os.getcwd())

from facebook_page_poster import FacebookPagePoster

vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
page_id = os.getenv('FACEBOOK_PAGE_ID')
access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN') or os.getenv('INSTAGRAM_ACCESS_TOKEN')

if not page_id or not access_token:
    print('ERROR: FACEBOOK_PAGE_ID and access token must be set in .env')
    sys.exit(1)

poster = FacebookPagePoster(vault_path, page_id, access_token)

# Parse command
if len(sys.argv) < 2:
    print('Usage: /facebook-page-poster [draft|post|process] [content]')
    sys.exit(1)

command = sys.argv[1]

if command == 'draft':
    if len(sys.argv) < 3:
        print('ERROR: Content required for draft')
        sys.exit(1)
    content = ' '.join(sys.argv[2:])
    draft_path = poster.create_draft(content)
    print(f'✓ Draft created: {draft_path.name}')
    print(f'✓ Review and move to /Approved to post')

elif command == 'post':
    if len(sys.argv) < 3:
        print('ERROR: Content required for post')
        sys.exit(1)
    content = ' '.join(sys.argv[2:])
    result = poster.post_to_page(content)
    if result['success']:
        print(f'✓ {result["message"]}')
    else:
        print(f'✗ {result["message"]}')

elif command == 'process':
    print('Processing approved posts...')
    poster.process_approved_posts()
    poster.process_approved_replies()
    print('✓ Done')

else:
    print(f'Unknown command: {command}')
    print('Available commands: draft, post, process')
```
