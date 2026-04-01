---
name: facebook-page-watcher
description: Monitor Facebook Page "Kinzaa's Bazar" for messages and comments
version: 1.0.0
---

# Facebook Page Watcher Skill

Monitors your Facebook Page for incoming messages and comments using Graph API.

## Usage

```
/facebook-page-watcher [start|stop|status]
```

## Commands

### 1. Start Watcher
```
/facebook-page-watcher start
```
Starts monitoring Facebook Page for messages and comments.

### 2. Stop Watcher
```
/facebook-page-watcher stop
```
Stops the watcher process.

### 3. Check Status
```
/facebook-page-watcher status
```
Shows current watcher status and recent activity.

## How It Works

1. **Polling**: Checks Facebook Page every 3 minutes via Graph API
2. **Message Detection**: Finds unread messages in Page inbox
3. **Comment Detection**: Finds new comments on recent posts
4. **Action Files**: Creates markdown files in `/Needs_Action`
5. **AI Processing**: Claude can generate smart replies using context

## What Gets Detected

- **Page Messages**: Direct messages to your Page inbox
- **Post Comments**: Comments on your Page posts
- **Sender Info**: Name and ID of person who messaged/commented
- **Context**: Full message/comment text for AI analysis

## Action File Format

**For Messages:**
```markdown
---
type: facebook_page_message
sender: Customer Name
sender_id: 123456789
conversation_id: t_123456789
---

## Facebook Page Message

**From**: Customer Name
**Message**: "Hi, do you have this in blue?"

## Next Steps
- Run `/facebook-reply-generator` to generate AI reply
```

**For Comments:**
```markdown
---
type: facebook_page_comment
commenter: Customer Name
comment_id: 123456789_987654321
post_id: 123456789_111111111
---

## Facebook Page Comment

**From**: Customer Name
**Comment**: "How much is this?"

## Next Steps
- Run `/facebook-reply-generator` to generate AI reply
```

## Requirements

- `FACEBOOK_PAGE_ID` in .env
- `FACEBOOK_PAGE_ACCESS_TOKEN` in .env
- Valid token with `pages_messaging` and `pages_manage_engagement` permissions

## Integration with AI Reply System

Once a message/comment is detected:
1. Watcher creates file in `/Needs_Action`
2. Claude reads the file and generates smart reply
3. Reply draft created in `/Pending_Approval`
4. Human approves by moving to `/Approved`
5. Orchestrator sends reply via Graph API

## Notes

- Uses Graph API (no browser automation needed)
- Checks every 3 minutes (configurable)
- Only processes unread messages
- Skips messages from the Page itself
- Tracks processed items to avoid duplicates

## Troubleshooting

**No messages detected:**
- Check token has `pages_messaging` permission
- Verify Page ID is correct
- Test by sending a message to your Page

**Token expired:**
- Run: `python refresh_facebook_token.py`

---

## Implementation

```python
import sys
import os
sys.path.append(os.getcwd())

from facebook_page_watcher import FacebookPageWatcher

vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
page_id = os.getenv('FACEBOOK_PAGE_ID')
access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN') or os.getenv('INSTAGRAM_ACCESS_TOKEN')

if not page_id or not access_token:
    print('ERROR: FACEBOOK_PAGE_ID and access token must be set in .env')
    sys.exit(1)

watcher = FacebookPageWatcher(vault_path, page_id, access_token)

command = sys.argv[1] if len(sys.argv) > 1 else 'start'

if command == 'start':
    print('=' * 60)
    print('Facebook Page Watcher - Kinzaa\'s Bazar')
    print('=' * 60)
    print(f'Page ID: {page_id}')
    print(f'Check interval: {watcher.check_interval} seconds')
    print('Monitoring for messages and comments...')
    print('Press Ctrl+C to stop')
    print('=' * 60)

    try:
        watcher.run()
    except KeyboardInterrupt:
        print('\n✓ Watcher stopped')

elif command == 'status':
    print('Checking Facebook Page status...')
    items = watcher.check_for_updates()
    print(f'✓ Found {len(items)} new items')

else:
    print(f'Unknown command: {command}')
    print('Available commands: start, stop, status')
```
