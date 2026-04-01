# facebook-poster

Posts content to Facebook with human-in-the-loop approval workflow.

## Description

The Facebook Poster skill provides automated posting to Facebook using Playwright browser automation. It supports draft creation, approval workflow, and automatic posting of approved content.

## When to Use

- User wants to post content to Facebook
- User needs approval workflow for Facebook posts
- User asks to "post to Facebook" or "share on Facebook"
- User wants to schedule Facebook content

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
```

3. First-time login (manual verification):
```bash
python facebook_poster.py draft "Test post"
# Complete 2FA if prompted
```

## Usage

### Create Draft Post
```bash
python facebook_poster.py draft "Your post content here"
```

This creates a draft in `/Pending_Approval` for human review.

### Direct Post (Skip Approval)
```bash
python facebook_poster.py post "Your post content here"
```

⚠️ Use with caution - posts immediately without approval.

### Process Approved Posts
```bash
python facebook_poster.py process
```

This processes all approved posts in the `/Approved` folder.

### Orchestrator Mode
The poster runs automatically when orchestrator detects approved posts.

## Approval Workflow

1. **Create Draft**: `python facebook_poster.py draft "Content"`
2. **Review**: Check draft in `/Pending_Approval`
3. **Approve**: Move file to `/Approved` folder
4. **Post**: Orchestrator or manual process posts to Facebook
5. **Log**: Action logged to audit trail
6. **Complete**: File moved to `/Done`

## Configuration

### Headless Mode
For production:
```python
browser = p.chromium.launch_persistent_context(
    str(self.session_path),
    headless=True
)
```

For debugging:
```python
headless=False  # Visible browser
```

## Security Notes

⚠️ **Important**: Facebook automation may violate Facebook's Terms of Service.

- Never commit credentials
- Use strong passwords
- Enable 2FA
- Review all posts before approval
- Follow Facebook Community Standards

## Best Practices

### Content Guidelines
- Review all posts before approval
- Avoid controversial topics
- Include proper attribution
- Respect copyright
- Be authentic and transparent

### Usage Limits
- Don't post more than 10 times per day
- Space out posts by at least 30 minutes
- Don't spam or duplicate content
- Follow Facebook Community Standards

## Troubleshooting

### Post Not Publishing
- Run in non-headless mode to debug
- Check browser console for errors
- Facebook UI may have changed (update selectors)

### Login Fails
- Check credentials
- Complete 2FA manually
- Delete session and re-authenticate

### Rate Limiting
- Reduce posting frequency
- Add delays between posts
- Use official Graph API

## Example Workflow

1. **Draft Creation**: User or Claude creates post draft
2. **Approval Request**: Draft placed in `/Pending_Approval`
3. **Human Review**: User reviews content
4. **Approval**: User moves to `/Approved` folder
5. **Detection**: Orchestrator detects approved post
6. **Execution**: Playwright posts to Facebook
7. **Completion**: Post moved to `/Done`
8. **Logging**: Action logged with content preview

## Files

- `facebook_poster.py` - Main poster implementation
- `FACEBOOK_SETUP.md` - Detailed setup guide

## Related Skills

- `facebook-watcher` - Monitors Facebook activity
- `linkedin-poster` - Similar pattern for LinkedIn
- `orchestrator` - Manages approval workflows

## Limitations

- Browser automation is fragile
- Text-only posts (no images/videos)
- May violate Facebook ToS
- Session may expire
- UI changes break automation

## Graph API Alternative

For business accounts, consider using Facebook Graph API:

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

## Resources

- [Facebook Graph API](https://developers.facebook.com/docs/graph-api/)
- [Playwright Documentation](https://playwright.dev/python/)
- [Facebook Community Standards](https://transparency.fb.com/policies/community-standards/)
- [FACEBOOK_SETUP.md](../../FACEBOOK_SETUP.md)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
