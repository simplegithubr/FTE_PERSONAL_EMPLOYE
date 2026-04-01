# instagram-poster

Posts content to Instagram with human-in-the-loop approval workflow.

## Description

This skill creates Instagram post drafts and processes approved posts. Due to Instagram web limitations, actual posting requires images/videos. For text-only posts, use Instagram Graph API or mobile app.

## When to Use

Use this skill when you need to:
- Create Instagram post drafts for approval
- Process approved Instagram posts
- Manage Instagram content workflow
- Log Instagram posting actions

## Prerequisites

- Instagram account credentials configured in `.env`
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install chromium`)
- For actual posting: Instagram Graph API or mobile app

## Configuration

Required environment variables in `.env`:
```env
INSTAGRAM_EMAIL=your_email@example.com
INSTAGRAM_PASSWORD=your_secure_password
INSTAGRAM_SESSION_PATH=instagram_session
```

Can fallback to Facebook credentials if same account:
```env
FACEBOOK_EMAIL=your_email@example.com
FACEBOOK_PASSWORD=your_secure_password
```

## Usage

### Create Draft Post
```bash
python instagram_poster.py draft "Your post content here"
```

### Process Approved Posts
```bash
python instagram_poster.py process
```

### Via Skill Command
```
/instagram-poster draft "Your content"
```

## Workflow

### 1. Draft Creation
```bash
python instagram_poster.py draft "Exciting news about our product launch!"
```

Creates file in `/Pending_Approval/INSTAGRAM_POST_YYYYMMDD_HHMMSS.md`

### 2. Human Review
- Open the draft file in Obsidian
- Review content
- Make any edits
- Move to `/Approved` folder to post
- Or move to `/Rejected` folder to cancel

### 3. Automated Processing
Orchestrator detects approved posts and processes them:
```bash
python orchestrator.py
```

Or manually:
```bash
python instagram_poster.py process
```

### 4. Completion
- Post is processed (note: web requires images)
- File moved to `/Done`
- Action logged to `/Logs/YYYY-MM-DD.json`

## Draft File Format

```markdown
---
type: instagram_post
post_type: post
created: 2026-03-15T10:30:00
status: pending_approval
---

## Instagram Post Draft

**Type**: post
**Created**: 2026-03-15T10:30:00

### Content
[Your post content]

## Approval Instructions
- Review the content above
- Move this file to `/Approved` folder to post
- Move to `/Rejected` folder to cancel

## Notes
Add any modifications or notes here before approving.
Note: Instagram web posting requires images. Use Graph API or mobile app.
```

## Important Limitations

### Instagram Web Posting
- **Requires images/videos**: Text-only posts NOT supported via web
- **Recommended approach**: Use Instagram Graph API for business accounts
- **Alternative**: Use mobile app for manual posting

### Recommended Solution: Instagram Graph API

For business accounts with full posting capabilities:

1. **Setup**:
   - Instagram Business or Creator account
   - Facebook Page connected to Instagram
   - Facebook Developer account

2. **Configuration**:
   ```env
   INSTAGRAM_GRAPH_API_TOKEN=your_access_token
   INSTAGRAM_BUSINESS_ACCOUNT_ID=your_account_id
   ```

3. **Benefits**:
   - Official, supported by Instagram
   - No risk of account suspension
   - Better rate limits
   - Image/video posting
   - Analytics access

## Integration with Orchestrator

The orchestrator automatically processes approved Instagram posts:

```python
# In orchestrator.py
if instagram_posts:
    poster = InstagramPoster(...)
    poster.process_approved_posts()
```

## Audit Logging

All actions are logged to `/Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-03-15T10:30:00",
  "action": "instagram_post",
  "file": "INSTAGRAM_POST_20260315_103000.md",
  "content_preview": "Exciting news about...",
  "result": {
    "success": false,
    "message": "Instagram web requires images",
    "timestamp": "2026-03-15T10:30:00"
  }
}
```

## Best Practices

### Content Guidelines
- Review all posts before approval
- Use high-quality images (via Graph API)
- Include relevant hashtags
- Respect copyright and intellectual property
- Follow Instagram Community Guidelines

### Security
- Never commit credentials
- Use strong, unique passwords
- Enable two-factor authentication
- Regularly rotate passwords

### Usage Limits
- Don't post more than 10 times per day
- Space out posts by at least 30 minutes
- Don't spam or post duplicate content

## Troubleshooting

**Login fails**: Check credentials in `.env`
**Session expires**: Delete `instagram_session` folder and re-authenticate
**Post not publishing**: Instagram web requires images, use Graph API
**Rate limited**: Reduce posting frequency

## Related Skills

- `instagram-watcher` - Monitor Instagram notifications
- `facebook-poster` - Post to Facebook (similar pattern)
- `orchestrator` - Manage approval workflows

## Resources

- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api/)
- [Instagram Basic Display API](https://developers.facebook.com/docs/instagram-basic-display-api/)
- [INSTAGRAM_SETUP.md](../../INSTAGRAM_SETUP.md)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
