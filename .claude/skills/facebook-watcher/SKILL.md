# facebook-watcher

Monitors Facebook for notifications and messages, creating actionable tasks in the vault.

## Description

The Facebook Watcher skill provides automated monitoring of Facebook notifications and messages using Playwright browser automation. It detects new activity and creates structured markdown files in the `/Needs_Action` folder for Claude to process.

## When to Use

- User wants to monitor Facebook for important notifications
- User needs to track Facebook messages automatically
- User wants Facebook activity integrated into their AI Employee workflow
- User asks to "watch Facebook" or "monitor Facebook notifications"

## Prerequisites

- Facebook account credentials
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install chromium`)
- Session persistence folder configured

## Setup

1. Install dependencies:
```bash
pip install playwright
playwright install chromium
```

2. Configure environment variables in `.env`:
```env
FACEBOOK_EMAIL=your_email@example.com
FACEBOOK_PASSWORD=your_secure_password
FACEBOOK_SESSION_PATH=facebook_session
ENABLE_FACEBOOK_WATCHER=true
```

3. First-time login (manual verification):
```bash
python facebook_watcher.py
# Complete 2FA if prompted
# Session will be saved for future use
```

## Usage

### Standalone Mode
```bash
python facebook_watcher.py
```

### Orchestrator Mode
The watcher runs automatically when orchestrator is started with `ENABLE_FACEBOOK_WATCHER=true`.

### What It Monitors
- Unread notifications
- Unread messages from contacts
- Creates action files with metadata

### Action Files Created
- `FACEBOOK_NOTIF_YYYYMMDD_HHMMSS.md` - For notifications
- `FACEBOOK_MSG_YYYYMMDD_HHMMSS_Sender.md` - For messages

## Configuration

### Check Interval
Default: 180 seconds (3 minutes)

Edit in `facebook_watcher.py`:
```python
super().__init__(vault_path, check_interval=300)  # 5 minutes
```

### Headless Mode
For production, use headless mode:
```python
browser = p.chromium.launch_persistent_context(
    str(self.session_path),
    headless=True
)
```

## Security Notes

⚠️ **Important**: Facebook automation may violate Facebook's Terms of Service. Use at your own risk and only for personal accounts.

- Never commit credentials to version control
- Use strong, unique passwords
- Enable 2FA on Facebook account
- Session data is stored locally
- Consider using Facebook Graph API for business accounts

## Troubleshooting

### Login Fails
- Check credentials in `.env`
- Complete 2FA verification manually
- Delete `facebook_session` folder and re-authenticate

### Session Expires
- Delete session folder and re-run watcher
- Check if Facebook logged you out due to suspicious activity

### Rate Limiting
- Increase check interval
- Reduce monitoring frequency
- Use official Graph API instead

## Example Workflow

1. **Detection**: Watcher detects new Facebook message
2. **Action File**: Creates `FACEBOOK_MSG_*.md` in `/Needs_Action`
3. **Claude Reads**: Claude Code reads message and context
4. **Draft Reply**: Claude creates draft response
5. **Human Review**: You review and approve
6. **Send**: Poster sends response

## Files

- `facebook_watcher.py` - Main watcher implementation
- `base_watcher.py` - Base class with common functionality
- `FACEBOOK_SETUP.md` - Detailed setup guide

## Related Skills

- `facebook-poster` - Posts content to Facebook
- `gmail-watcher` - Similar pattern for Gmail
- `orchestrator` - Manages all watchers

## Limitations

- Browser automation is fragile (UI changes break it)
- Session may expire requiring re-login
- Rate limiting by Facebook
- Text-only monitoring (no images)
- May violate Facebook ToS

## Resources

- [Facebook Graph API](https://developers.facebook.com/docs/graph-api/) - Official API alternative
- [Playwright Documentation](https://playwright.dev/python/)
- [FACEBOOK_SETUP.md](../../FACEBOOK_SETUP.md) - Complete setup guide

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
