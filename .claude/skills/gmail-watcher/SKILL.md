---
name: gmail-watcher
description: |
  Monitors Gmail inbox for important unread emails and creates actionable tasks in the Obsidian vault.
  Use when you need to automatically detect and process important emails. Requires Gmail API OAuth setup.
  Creates structured markdown files with email metadata for each detected message.
---

# Gmail Watcher

Automatically monitors Gmail inbox for important unread emails and creates action files in Needs_Action.

## Prerequisites

- Gmail API OAuth credentials (see GMAIL_SETUP.md)
- Python packages: google-auth, google-auth-oauthlib, google-api-python-client

## Quick Start

```bash
# First-time setup (authenticate)
python gmail_watcher.py

# Or via orchestrator
python orchestrator.py
```

## Configuration

Set in `.env`:
```env
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
GMAIL_CREDENTIALS_PATH=client_secret_*.json
GMAIL_TOKEN_PATH=token.json
GMAIL_CHECK_INTERVAL=120  # seconds (2 minutes)
ENABLE_GMAIL_WATCHER=true
```

## How It Works

1. **Authenticates**: Uses OAuth 2.0 (no password storage)
2. **Monitors**: Gmail inbox every 2 minutes
3. **Filters**: Only unread + important emails
4. **Creates**: Action file in `Needs_Action/` with email details:
   - From, Subject, Date
   - Email snippet (preview)
   - Suggested actions

## Action File Format

```markdown
---
type: email
from: client@example.com
subject: Urgent: Invoice needed
received: 2026-03-10T10:30:00
priority: high
status: pending
---

## Email Content
[Email preview/snippet]

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
```

## OAuth Setup

Follow [GMAIL_SETUP.md](../../../GMAIL_SETUP.md) for complete setup:

1. Create Google Cloud project
2. Enable Gmail API
3. Create OAuth 2.0 credentials
4. Download credentials JSON
5. Run watcher to authenticate (opens browser)
6. Token saved for future runs

## Usage Example

1. Important email arrives in Gmail
2. Watcher detects it within 2 minutes
3. Action file created: `EMAIL_<message_id>.md`
4. Claude Code can draft reply
5. Reply sent via Email MCP server

## Verification

```bash
# Test Gmail connection
python gmail_watcher.py --test

# Check if watcher is running
ps aux | grep gmail_watcher  # Linux/Mac
tasklist | findstr python    # Windows
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication fails | Delete token.json and re-authenticate |
| No emails detected | Check Gmail filters (unread + important) |
| Rate limit errors | Increase GMAIL_CHECK_INTERVAL |
| Token expired | Watcher auto-refreshes, or delete token.json |
| Permission errors | Ensure OAuth scope includes gmail.readonly |

## Integration with Claude Code

Claude Code can:
- Read email action files
- Consult Company_Handbook for reply rules
- Draft replies in Pending_Approval
- Send via Email MCP server after approval

## Features

- ✓ OAuth 2.0 authentication (secure)
- ✓ Automatic token refresh
- ✓ Smart filtering (unread + important)
- ✓ Full email metadata extraction
- ✓ Duplicate prevention (tracks processed IDs)
- ✓ Rate limiting and error handling
- ✓ Configurable check intervals

## Security

- No password storage (OAuth only)
- Token encrypted by Google libraries
- Credentials in .env (gitignored)
- Read-only Gmail access
- Audit logging for all detections

## API Quotas

Gmail API free tier limits:
- 1 billion quota units/day
- 250 quota units per user per second
- Each list request = 5 units

At 2-minute intervals: ~720 requests/day = 3,600 units (well within limits)
