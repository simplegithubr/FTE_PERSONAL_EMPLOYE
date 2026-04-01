# LinkedIn Setup Guide

Complete guide to setting up LinkedIn automation with Playwright.

## Prerequisites

- LinkedIn account
- Python 3.13+ installed
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install`)

## Step 1: Install Playwright

```bash
# Install Python package
pip install playwright

# Install browser binaries
playwright install chromium
```

This will download Chromium browser (~300MB).

## Step 2: Configure Environment

1. Edit `.env` file:
```env
ENABLE_LINKEDIN_POSTER=true
LINKEDIN_SESSION_PATH=linkedin_session
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

**Security Note**: Storing passwords in `.env` is for development only. For production, use a secrets manager.

## Step 3: First Login (Create Session)

The first time you run the LinkedIn poster, it will:
1. Open a browser window
2. Navigate to LinkedIn
3. Prompt you to log in
4. Save the session for future use

Run a test:
```bash
python linkedin_poster.py draft
```

Enter test content when prompted. This will create a draft post in `Pending_Approval/`.

## Step 4: Test Posting

1. Create a draft post:
```bash
python linkedin_poster.py draft
```

2. Enter your post content:
```
Excited to share that I'm building an AI Employee system! 🤖
Using Claude Code, Obsidian, and Python to automate business tasks.
#AI #Automation #Productivity
```

3. The draft will be created in `AI_Employee_Vault/Pending_Approval/`

4. Review and approve:
   - Open the draft file
   - Review the content
   - Move to `AI_Employee_Vault/Approved/`

5. Post to LinkedIn:
```bash
python linkedin_poster.py post
```

The browser will open, log in (using saved session), and post your content.

## Step 5: Automated Posting via Orchestrator

Once configured, the orchestrator will automatically:
1. Monitor `Approved/` folder for LinkedIn posts
2. Post them to LinkedIn when approved
3. Move completed posts to `Done/`

Run orchestrator:
```bash
python orchestrator.py
```

## LinkedIn Posting Workflow

### Manual Draft Creation
```bash
python linkedin_poster.py draft
```

### Programmatic Draft Creation (via Claude Code)
Claude Code can create drafts by writing files to `Pending_Approval/`:

```markdown
---
type: linkedin_post
action: post_to_linkedin
created: 2026-03-07T12:00:00
status: pending_approval
---

## LinkedIn Post Approval Required

### Post Content
```
Your post content here
```

### To Approve
Move this file to /Approved folder.
```

### Approval Process
1. Review draft in `Pending_Approval/`
2. Edit content if needed
3. Move to `Approved/` to post
4. Move to `Rejected/` to cancel

### Automatic Posting
Orchestrator checks `Approved/` every 30 seconds and posts automatically.

## Customization

### Headless Mode (Production)
Edit `linkedin_poster.py`:
```python
browser = p.chromium.launch_persistent_context(
    str(self.session_path),
    headless=True,  # Change to True
    args=['--disable-blink-features=AutomationControlled']
)
```

### Post Scheduling
Use Claude Code to create drafts with scheduled times, then manually approve when ready.

## Troubleshooting

### "LinkedIn login required but credentials not provided"
- Set `LINKEDIN_EMAIL` and `LINKEDIN_PASSWORD` in `.env`
- Or enter manually when prompted

### "LinkedIn requires verification"
- Complete the verification manually in the browser
- Press Enter to continue
- Session will be saved for future use

### "Timeout: Element not found"
- LinkedIn's UI may have changed
- Check if you're logged in
- Try deleting `linkedin_session/` and re-authenticating

### Browser doesn't close
- Press Ctrl+C to stop
- Check for error messages
- Ensure post was successful before closing

### Session expired
- Delete `linkedin_session/` folder
- Run `python linkedin_poster.py post` to re-authenticate

## Security Best Practices

1. **Never commit credentials**
   - `.env` is in `.gitignore`
   - Use environment variables

2. **Use strong passwords**
   - Enable 2FA on LinkedIn
   - Use app-specific passwords if available

3. **Review before posting**
   - Always use approval workflow
   - Never auto-post without review

4. **Rate limiting**
   - Don't post too frequently
   - LinkedIn may flag automated behavior
   - Recommended: Max 3-5 posts per day

## LinkedIn API Alternative

For production systems, consider using LinkedIn's official API:
- More reliable
- Better rate limits
- Official support
- Requires LinkedIn Developer account

This Playwright approach is for:
- Personal use
- Development/testing
- Small-scale automation

## What Gets Posted

The system can post:
- ✓ Text updates
- ✓ Hashtags
- ✓ Mentions (@username)
- ✗ Images (not implemented in Silver tier)
- ✗ Videos (not implemented)
- ✗ Articles (not implemented)

## Example Use Cases

### Business Updates
```
Excited to announce our Q1 results! 📊
Revenue up 25% thanks to our amazing team.
#Business #Growth
```

### Thought Leadership
```
5 lessons I learned building an AI automation system:
1. Start small
2. Test thoroughly
3. Human oversight is critical
4. Document everything
5. Iterate based on feedback
#AI #Leadership
```

### Engagement
```
What's your biggest productivity challenge?
Drop a comment below! 👇
#Productivity #Discussion
```

## Next Steps

Once LinkedIn posting is working:
1. Create a content calendar
2. Draft posts in advance
3. Use Claude Code to generate post ideas
4. Schedule approvals
5. Monitor engagement

---

**Status**: LinkedIn Setup Complete ✓
