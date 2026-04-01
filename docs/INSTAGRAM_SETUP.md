# Instagram Integration Setup Guide

This guide walks you through setting up Instagram integration for the Gold Tier Personal AI Employee system.

## Overview

The Instagram integration consists of two components:
1. **Instagram Watcher**: Monitors notifications and messages
2. **Instagram Poster**: Posts content with approval workflow

## Prerequisites

- Instagram account (can use same as Facebook if linked)
- Python 3.13+
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install chromium`)

## Important Notes

⚠️ **Instagram Web Limitations**:
- Instagram web interface requires image/video uploads for posts
- Text-only posts are NOT supported via web automation
- For full posting capabilities, use Instagram Graph API (Business accounts)
- Watcher works fully for monitoring notifications and messages

⚠️ **Security Warning**: Instagram automation may violate Instagram's Terms of Service. Use at your own risk and only for personal accounts.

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
# Instagram Configuration
INSTAGRAM_EMAIL=your_email@example.com
INSTAGRAM_PASSWORD=your_secure_password
INSTAGRAM_SESSION_PATH=instagram_session
INSTAGRAM_CHECK_INTERVAL=180

# Or use Facebook credentials if same account
# INSTAGRAM_EMAIL will fallback to FACEBOOK_EMAIL
# INSTAGRAM_PASSWORD will fallback to FACEBOOK_PASSWORD
```

### 3. Initial Login (One-Time Setup)

The first time you run the watcher, you'll need to complete login manually:

```bash
python instagram_watcher.py
```

**What to expect:**
1. Browser window opens (headless on first run)
2. Login form appears
3. Enter credentials
4. Dismiss "Save Login Info" and "Turn on Notifications" prompts
5. Session is saved for future use

### 4. Test Instagram Watcher

```bash
# Run watcher once to test
python instagram_watcher.py
```

The watcher will:
- Check for new notifications
- Check for unread messages
- Create action files in `/Needs_Action`

### 5. Test Instagram Poster (Draft Only)

```bash
# Create a draft post
python instagram_poster.py draft "Hello from my AI Employee!"

# Check Pending_Approval folder
# Note: Actual posting requires images via Graph API
```

## Usage

### Instagram Watcher

The watcher runs continuously and checks Instagram every 3 minutes (configurable):

```bash
python instagram_watcher.py
```

**What it monitors:**
- Notifications (likes, comments, follows, mentions)
- Direct messages
- Creates action files for each item

**Action files created:**
- `INSTAGRAM_NOTIF_YYYYMMDD_HHMMSS.md` - For notifications
- `INSTAGRAM_MSG_YYYYMMDD_HHMMSS.md` - For messages

### Instagram Poster

#### Create Draft Post

```bash
python instagram_poster.py draft "Your post content here"
```

This creates a draft in `/Pending_Approval` for human review.

**Note**: Instagram web requires images. For actual posting:
1. Use Instagram mobile app
2. Use Instagram Graph API (recommended for business)
3. Use third-party posting services

#### Process Approved Posts

```bash
python instagram_poster.py process
```

This will attempt to process approved posts, but will note that images are required.

## Instagram Graph API (Recommended)

For business accounts with full posting capabilities:

### Prerequisites
- Instagram Business or Creator account
- Facebook Page connected to Instagram
- Facebook Developer account

### Setup Steps

1. **Create Facebook App**
   - Go to developers.facebook.com
   - Create new app
   - Add Instagram Graph API product

2. **Get Access Token**
   - Generate long-lived access token
   - Grant permissions: `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`

3. **Configure Environment**
   ```env
   INSTAGRAM_GRAPH_API_TOKEN=your_access_token
   INSTAGRAM_BUSINESS_ACCOUNT_ID=your_account_id
   ```

4. **Create MCP Server** (Optional)
   ```bash
   cd mcp_servers
   mkdir instagram_mcp
   cd instagram_mcp
   npm init -y
   npm install axios dotenv
   ```

### Graph API Example

```javascript
// Post image with caption
const axios = require('axios');

async function postToInstagram(imageUrl, caption, accessToken, accountId) {
  // Step 1: Create media container
  const containerResponse = await axios.post(
    `https://graph.facebook.com/v18.0/${accountId}/media`,
    {
      image_url: imageUrl,
      caption: caption,
      access_token: accessToken
    }
  );

  const creationId = containerResponse.data.id;

  // Step 2: Publish media
  const publishResponse = await axios.post(
    `https://graph.facebook.com/v18.0/${accountId}/media_publish`,
    {
      creation_id: creationId,
      access_token: accessToken
    }
  );

  return publishResponse.data;
}
```

## Integration with Orchestrator

Add Instagram watcher to your orchestrator:

```python
# In orchestrator.py
from instagram_watcher import InstagramWatcher

# Add to watchers list
if os.getenv('ENABLE_INSTAGRAM_WATCHER', 'false').lower() == 'true':
    ig_watcher = InstagramWatcher(
        vault_path=vault_path,
        session_path=os.getenv('INSTAGRAM_SESSION_PATH', 'instagram_session'),
        email=os.getenv('INSTAGRAM_EMAIL') or os.getenv('FACEBOOK_EMAIL'),
        password=os.getenv('INSTAGRAM_PASSWORD') or os.getenv('FACEBOOK_PASSWORD')
    )
    watchers.append(('Instagram', ig_watcher))
```

Update `.env`:

```env
ENABLE_INSTAGRAM_WATCHER=true
```

## Workflow Examples

### Responding to Instagram Comment

1. **Detection**: Watcher detects new notification
2. **Action File**: Creates `INSTAGRAM_NOTIF_*.md` in `/Needs_Action`
3. **Claude Reads**: Claude Code reads notification
4. **Draft Reply**: Claude creates draft response
5. **Human Review**: You review and approve
6. **Manual Action**: Respond via Instagram app or Graph API

### Monitoring Brand Mentions

1. **Watcher**: Continuously monitors notifications
2. **Detection**: New mention detected
3. **Alert**: Action file created
4. **Analysis**: Claude analyzes sentiment and context
5. **Response**: Draft appropriate response
6. **Engagement**: Post via Graph API or mobile app

## Troubleshooting

### Login Fails

**Problem**: Can't login to Instagram

**Solutions:**
- Check credentials in `.env`
- Instagram may require phone verification
- Try logging in manually first via browser
- Check for CAPTCHA requirements

### Session Expires

**Problem**: Watcher asks for login again

**Solutions:**
- Delete `instagram_session` folder
- Run watcher again to re-authenticate
- Instagram sessions expire more frequently than Facebook

### Notifications Not Detected

**Problem**: Watcher doesn't find notifications

**Solutions:**
- Instagram UI changes frequently
- Run in non-headless mode to debug
- Check browser console for errors
- Update selectors in code if Instagram changed UI

### Rate Limiting

**Problem**: Instagram blocks requests

**Solutions:**
- Increase check interval (default: 3 minutes)
- Reduce frequency of checks
- Add random delays between actions
- Use official Graph API instead

## Best Practices

### Security

- Never commit `.env` file with credentials
- Use strong, unique password
- Enable two-factor authentication
- Regularly rotate passwords
- Monitor login activity on Instagram

### Usage Limits

- Don't check more than once per minute
- Space out actions by at least 30 seconds
- Don't spam or post duplicate content
- Follow Instagram Community Guidelines

### Content Guidelines

- Review all posts before approval
- Use high-quality images (Graph API)
- Include relevant hashtags
- Respect copyright and intellectual property
- Be authentic and transparent

## Advanced Configuration

### Custom Check Interval

Edit `instagram_watcher.py` or set in `.env`:

```env
INSTAGRAM_CHECK_INTERVAL=300  # 5 minutes
```

### Headless Mode

For production, use headless mode (default):

```python
browser = p.chromium.launch_persistent_context(
    str(self.session_path),
    headless=True  # No visible browser
)
```

### Notification Filtering

Add keyword filtering in `_check_notifications`:

```python
keywords = ['important', 'urgent', 'client', 'order']
if any(kw in text.lower() for kw in keywords):
    # Process this notification
```

## Limitations

- **Web Posting**: Requires images/videos, text-only not supported
- **Browser Automation**: Fragile, UI changes break it
- **Session Expiry**: May require re-login frequently
- **Rate Limiting**: Instagram is aggressive with rate limits
- **No Stories**: Story posting not supported via web
- **No Reels**: Reels posting not supported via web

## Recommended Approach

For production use:

1. **Monitoring**: Use web automation (this implementation)
2. **Posting**: Use Instagram Graph API (business accounts)
3. **Hybrid**: Watcher for monitoring, Graph API for posting

## Next Steps

1. Test watcher manually
2. Add to orchestrator for automation
3. Set up Graph API for business posting
4. Create MCP server for Graph API integration
5. Monitor logs for errors
6. Consider upgrading to Business account

## Resources

- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api/)
- [Instagram Basic Display API](https://developers.facebook.com/docs/instagram-basic-display-api/)
- [Playwright Documentation](https://playwright.dev/python/)
- [Instagram Community Guidelines](https://help.instagram.com/477434105621119)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
