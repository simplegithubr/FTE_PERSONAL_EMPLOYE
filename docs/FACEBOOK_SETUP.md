# Facebook Integration Setup Guide

This guide walks you through setting up Facebook integration for the Gold Tier Personal AI Employee system.

## Overview

The Facebook integration consists of two components:
1. **Facebook Watcher**: Monitors notifications and messages
2. **Facebook Poster**: Posts content with approval workflow

## Prerequisites

- Facebook account
- Python 3.13+
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install chromium`)

## Security Warning

⚠️ **Important**: Facebook automation may violate Facebook's Terms of Service. Use at your own risk and only for personal accounts. Consider using Facebook's official Graph API for business accounts.

## Setup Steps

### 1. Install Dependencies

```bash
# Install Playwright if not already installed
pip install playwright

# Install browser
playwright install chromium
```

### 2. Configure Environment Variables

Add to your `.env` file:

```env
# Facebook Configuration
FACEBOOK_EMAIL=your_email@example.com
FACEBOOK_PASSWORD=your_secure_password
FACEBOOK_SESSION_PATH=facebook_session
```

### 3. Initial Login (One-Time Setup)

The first time you run the watcher or poster, you'll need to complete login manually:

```bash
python facebook_watcher.py
```

**What to expect:**
1. Browser window opens
2. Login form appears
3. Enter credentials
4. If 2FA is enabled, complete verification
5. Press Enter in terminal after verification
6. Session is saved for future use

### 4. Test Facebook Watcher

```bash
# Run watcher once to test
python facebook_watcher.py
```

The watcher will:
- Check for new notifications
- Check for unread messages
- Create action files in `/Needs_Action`

### 5. Test Facebook Poster

```bash
# Create a draft post
python facebook_poster.py draft "Hello from my AI Employee!"

# Check Pending_Approval folder
# Review the draft
# Move to Approved folder

# Process approved posts
python facebook_poster.py process
```

## Usage

### Facebook Watcher

The watcher runs continuously and checks Facebook every 3 minutes:

```bash
python facebook_watcher.py
```

**What it monitors:**
- Unread notifications
- Unread messages
- Creates action files for each item

**Action files created:**
- `FACEBOOK_NOTIF_YYYYMMDD_HHMMSS.md` - For notifications
- `FACEBOOK_MSG_YYYYMMDD_HHMMSS_Sender.md` - For messages

### Facebook Poster

#### Create Draft Post

```bash
python facebook_poster.py draft "Your post content here"
```

This creates a draft in `/Pending_Approval` for human review.

#### Direct Post (Skip Approval)

```bash
python facebook_poster.py post "Your post content here"
```

⚠️ Use with caution - posts immediately without approval.

#### Process Approved Posts

```bash
python facebook_poster.py process
```

This processes all approved posts in the `/Approved` folder.

## Integration with Orchestrator

Add Facebook watcher to your orchestrator:

```python
# In orchestrator.py
from facebook_watcher import FacebookWatcher

# Add to watchers list
if os.getenv('ENABLE_FACEBOOK_WATCHER', 'false').lower() == 'true':
    fb_watcher = FacebookWatcher(
        vault_path=vault_path,
        session_path=os.getenv('FACEBOOK_SESSION_PATH', 'facebook_session'),
        email=os.getenv('FACEBOOK_EMAIL'),
        password=os.getenv('FACEBOOK_PASSWORD')
    )
    watchers.append(('Facebook', fb_watcher))
```

Update `.env`:

```env
ENABLE_FACEBOOK_WATCHER=true
```

## Workflow Examples

### Responding to Facebook Message

1. **Detection**: Watcher detects new message
2. **Action File**: Creates `FACEBOOK_MSG_*.md` in `/Needs_Action`
3. **Claude Reads**: Claude Code reads message and context
4. **Draft Reply**: Claude creates draft response
5. **Human Review**: You review and approve
6. **Send**: Poster sends response

### Posting Business Update

1. **Draft Creation**: Create draft post
2. **Approval**: Review content in `/Pending_Approval`
3. **Approve**: Move to `/Approved` folder
4. **Orchestrator**: Detects approved post
5. **Post**: Poster publishes to Facebook
6. **Log**: Action logged to audit trail

## Troubleshooting

### Login Fails

**Problem**: Can't login to Facebook

**Solutions:**
- Check credentials in `.env`
- Disable 2FA temporarily for setup
- Use app-specific password if available
- Check for CAPTCHA requirements

### Session Expires

**Problem**: Watcher/poster asks for login again

**Solutions:**
- Delete `facebook_session` folder
- Run watcher again to re-authenticate
- Check if Facebook logged you out due to suspicious activity

### Post Not Publishing

**Problem**: Post button not found or click fails

**Solutions:**
- Facebook UI changes frequently
- Run in non-headless mode to debug: Edit `facebook_poster.py` and set `headless=False`
- Check browser console for errors
- Update selectors in code if Facebook changed UI

### Rate Limiting

**Problem**: Facebook blocks requests

**Solutions:**
- Increase check interval (default: 3 minutes)
- Reduce number of posts per day
- Add random delays between actions
- Use official Graph API instead

## Best Practices

### Security

- Never commit `.env` file with credentials
- Use strong, unique password
- Enable 2FA on Facebook account
- Regularly rotate passwords
- Monitor login activity on Facebook

### Usage Limits

- Don't post more than 10 times per day
- Space out posts by at least 30 minutes
- Don't spam or post duplicate content
- Follow Facebook Community Standards

### Content Guidelines

- Review all posts before approval
- Avoid controversial or sensitive topics
- Include proper attribution for shared content
- Respect copyright and intellectual property
- Be authentic and transparent

## Advanced Configuration

### Custom Check Interval

Edit `facebook_watcher.py`:

```python
super().__init__(vault_path, check_interval=300)  # 5 minutes
```

### Headless Mode

For production, use headless mode:

```python
browser = p.chromium.launch_persistent_context(
    str(self.session_path),
    headless=True  # No visible browser
)
```

### Notification Filtering

Add keyword filtering in `_check_notifications`:

```python
keywords = ['important', 'urgent', 'client']
if any(kw in text.lower() for kw in keywords):
    # Process this notification
```

## Facebook Graph API Alternative

For business accounts, consider using the official Graph API:

### Advantages
- Official, supported by Facebook
- No risk of account suspension
- Better rate limits
- More reliable
- Access to analytics

### Setup
1. Create Facebook App at developers.facebook.com
2. Get access token
3. Use Graph API endpoints
4. Build MCP server for Graph API

### Example MCP Server

```javascript
// facebook_mcp/server.js
const axios = require('axios');

async function postToPage(pageId, accessToken, message) {
  const response = await axios.post(
    `https://graph.facebook.com/${pageId}/feed`,
    {
      message: message,
      access_token: accessToken
    }
  );
  return response.data;
}
```

## Limitations

- Browser automation is fragile (UI changes break it)
- Session may expire requiring re-login
- Rate limiting by Facebook
- No support for images/videos (text only)
- May violate Facebook ToS

## Next Steps

1. Test watcher and poster manually
2. Add to orchestrator for automation
3. Create Claude Code workflows for responses
4. Monitor logs for errors
5. Consider Graph API for production use

## Resources

- [Facebook Graph API](https://developers.facebook.com/docs/graph-api/)
- [Playwright Documentation](https://playwright.dev/python/)
- [Facebook Community Standards](https://transparency.fb.com/policies/community-standards/)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
