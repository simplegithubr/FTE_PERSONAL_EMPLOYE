# instagram-watcher

Monitors Instagram for notifications and messages, creating actionable tasks in the Obsidian vault.

## Description

This skill runs the Instagram Watcher that continuously monitors your Instagram account for:
- New notifications (likes, comments, follows, mentions)
- Direct messages
- Creates structured markdown files in `/Needs_Action` for each detected item

## When to Use

Use this skill when you need to:
- Start monitoring Instagram for new activity
- Set up automated Instagram notification tracking
- Create action items from Instagram interactions
- Monitor Instagram engagement for business purposes

## Prerequisites

- Instagram account credentials configured in `.env`
- Playwright installed (`pip install playwright`)
- Playwright browsers installed (`playwright install chromium`)
- `ENABLE_INSTAGRAM_WATCHER=true` in `.env` (optional, for orchestrator)

## Configuration

Required environment variables in `.env`:
```env
INSTAGRAM_EMAIL=your_email@example.com
INSTAGRAM_PASSWORD=your_secure_password
INSTAGRAM_SESSION_PATH=instagram_session
INSTAGRAM_CHECK_INTERVAL=180
```

Can fallback to Facebook credentials if same account:
```env
FACEBOOK_EMAIL=your_email@example.com
FACEBOOK_PASSWORD=your_secure_password
```

## Usage

### Via Skill Command
```
/instagram-watcher
```

### Direct Python Execution
```bash
python instagram_watcher.py
```

### Via Orchestrator
Set in `.env`:
```env
ENABLE_INSTAGRAM_WATCHER=true
```

Then run:
```bash
python orchestrator.py
```

## What It Does

1. **Login**: Authenticates to Instagram using stored session or credentials
2. **Monitor Notifications**: Checks for new notifications every 3 minutes (configurable)
3. **Monitor Messages**: Checks for new direct messages
4. **Create Action Files**: Creates markdown files in `/Needs_Action` for each item:
   - `INSTAGRAM_NOTIF_YYYYMMDD_HHMMSS.md` - For notifications
   - `INSTAGRAM_MSG_YYYYMMDD_HHMMSS.md` - For messages
5. **Continuous Loop**: Runs indefinitely until stopped

## Action File Format

```markdown
---
type: instagram_notification
created: 2026-03-15T10:30:00
status: needs_action
---

## Instagram Notification

**Detected**: 2026-03-15T10:30:00
**Type**: notification

### Content
[Notification text]

## Suggested Actions
- Review the notification
- Respond if necessary
- Mark as read

## Notes
Add any context or decisions here.
```

## Integration with Claude Code

Once action files are created, Claude Code can:
1. Read the notification/message content
2. Analyze context and sentiment
3. Draft appropriate responses
4. Create approval requests for replies
5. Log all actions to audit trail

## Limitations

- Instagram web automation may violate Instagram ToS
- Session may expire requiring re-login
- Rate limiting by Instagram
- UI changes may break selectors
- Headless mode may be detected

## Best Practices

- Use reasonable check intervals (3+ minutes)
- Monitor for session expiry
- Review logs regularly
- Consider Instagram Graph API for production
- Don't spam or violate community guidelines

## Troubleshooting

**Login fails**: Check credentials, try manual login first
**Session expires**: Delete session folder and re-authenticate
**No notifications detected**: Instagram UI may have changed, update selectors
**Rate limited**: Increase check interval

## Related Skills

- `instagram-poster` - Post content to Instagram
- `facebook-watcher` - Monitor Facebook (similar pattern)
- `orchestrator` - Manage all watchers

## Resources

- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api/)
- [Playwright Documentation](https://playwright.dev/python/)
- [INSTAGRAM_SETUP.md](../../INSTAGRAM_SETUP.md)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
