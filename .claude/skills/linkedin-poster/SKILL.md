---
name: linkedin-poster
description: |
  Automates LinkedIn posting with human-in-the-loop approval workflow using Playwright browser automation.
  Use when you need to post content to LinkedIn with approval. Supports draft creation, approval workflow,
  and automated posting. Requires LinkedIn credentials and Playwright setup.
---

# LinkedIn Poster

Automates LinkedIn posting with browser automation and approval workflow.

## Prerequisites

- Playwright installed: `playwright install chromium`
- LinkedIn account credentials
- Python packages: playwright

## Quick Start

```bash
# Create a draft post
python linkedin_poster.py draft "Your post content here"

# Or via orchestrator (monitors Approved folder)
python orchestrator.py
```

## Configuration

Set in `.env`:
```env
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
LINKEDIN_SESSION_PATH=linkedin_session
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
ENABLE_LINKEDIN_POSTER=true
```

## How It Works

### Draft Mode
1. **Create**: Draft post file in `Pending_Approval/`
2. **Review**: Human reviews content
3. **Approve**: Move to `Approved/` folder
4. **Post**: Orchestrator detects and posts automatically

### Direct Mode (use with caution)
```bash
python linkedin_poster.py post "Content" --skip-approval
```

## Draft File Format

```markdown
---
type: linkedin_post
content: |
  Your LinkedIn post content here.
  Can be multiple lines.
created: 2026-03-10T10:30:00
status: pending_approval
---

## Post Preview
Your LinkedIn post content here.
Can be multiple lines.

## Instructions
Move this file to /Approved to post, or /Rejected to cancel.
```

## Usage Examples

### Example 1: Create Draft
```bash
python linkedin_poster.py draft "Excited to share our new product launch! 🚀"
```

### Example 2: Approval Workflow
1. Draft created in `Pending_Approval/LINKEDIN_POST_*.md`
2. Review content
3. Move to `Approved/` folder
4. Orchestrator posts within 30 seconds
5. File moved to `Done/` with timestamp

### Example 3: Automated Business Posting
Claude Code can:
1. Read `Business_Goals.md` for content ideas
2. Generate post draft
3. Create approval file
4. Wait for human approval
5. Post via orchestrator

## Session Management

First run requires manual login:
1. Browser opens (non-headless)
2. Log in to LinkedIn
3. Complete 2FA if required
4. Session saved to `linkedin_session/`
5. Future runs use saved session (headless)

## Verification

```bash
# Test LinkedIn connection
python linkedin_poster.py test

# Check session validity
ls linkedin_session/Default/Cookies  # Should exist
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login fails | Delete linkedin_session folder, re-authenticate |
| Post not appearing | Check LinkedIn for errors, verify session |
| Browser crashes | Restart orchestrator, check Playwright install |
| 2FA required | Run in non-headless mode first time |
| Session expired | Delete session folder, re-login |

## Integration with Claude Code

Claude Code can:
- Generate post content based on Business_Goals.md
- Create draft files in Pending_Approval
- Monitor for approval
- Log posting activity

## Features

- ✓ Browser automation with Playwright
- ✓ Session persistence (no re-login)
- ✓ Human-in-the-loop approval
- ✓ Draft preview before posting
- ✓ Error handling and recovery
- ✓ Headless mode support
- ✓ Audit logging
- ✓ Content validation

## Security

- Credentials in .env (gitignored)
- Session data local only
- No cloud storage of credentials
- Approval required by default
- All posts logged for audit

## Limitations

- Text-only posts (no images yet)
- Single account only
- No scheduling (posts immediately on approval)
- LinkedIn UI changes may break automation
- Rate limiting: ~10 posts/day recommended

## Best Practices

1. **Always use approval workflow** for business posts
2. **Review content carefully** before approving
3. **Keep session secure** (don't share linkedin_session folder)
4. **Monitor LinkedIn** for posting errors
5. **Backup session** before major updates

## LinkedIn Terms of Service

⚠️ **Important**: Automated posting may violate LinkedIn's Terms of Service. Use responsibly:
- Don't spam
- Don't post duplicate content
- Don't use for mass marketing
- Use for legitimate business updates only
- Consider LinkedIn's official API for production use
