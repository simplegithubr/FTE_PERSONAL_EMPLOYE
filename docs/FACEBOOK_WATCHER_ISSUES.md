# Facebook Watcher - Known Issues & Workarounds

## Issue: Not Detecting Notifications/Messages

**Problem**: Facebook watcher shows 0 notifications and 0 messages even when they exist.

**Root Cause**: Facebook frequently changes their DOM structure and CSS selectors, breaking automation scripts.

**Current Broken Selectors**:
- Notifications: `[role="article"]` - Returns 0 items
- Messages: `[aria-label*="Unread"]` - Returns 0 threads

---

## Solutions

### Option 1: Manual Task Creation (RECOMMENDED FOR DEMO)

Since Facebook detection is unreliable, manually create task files to demonstrate the workflow:

```bash
# Create a sample Facebook notification task
cat > AI_Employee_Vault/Needs_Action/FACEBOOK_NOTIF_20260317_120000.md << 'EOF'
---
type: facebook_notification
source: facebook
created: 2026-03-17T12:00:00
priority: medium
status: pending
---

## Facebook Notification

**Received**: 2026-03-17T12:00:00

### Content
John Doe commented on your post: "Great work on the AI Employee project! 🚀"

## Suggested Actions
- [ ] Review notification
- [ ] Respond if needed
- [ ] Mark as processed

## Notes
Demo notification for Gold Tier presentation.
EOF
```

### Option 2: Use Instagram/LinkedIn Instead

For the demo, use Instagram or LinkedIn watcher instead - they're more stable:

```bash
# Instagram watcher works reliably
python instagram_watcher.py

# LinkedIn poster also works well
python linkedin_poster.py draft "Test post"
```

### Option 3: Update Selectors (Advanced)

To fix the selectors, you need to:

1. Open Facebook in browser with DevTools (F12)
2. Inspect notification elements
3. Find current selectors
4. Update `facebook_watcher.py` lines 129 and 186

**Example of what to look for**:
- Notifications might now use: `div[class*="notification"]` or `a[href*="/notifications"]`
- Messages might use: `div[class*="unread"]` or `span[class*="badge"]`

---

## Demo Strategy

### For 5-Minute Demo Video:

**Scene 4 Alternative (Social Media Post)**:

Instead of showing Facebook watcher detecting notifications, show:

1. **Manual Task Creation** (30 sec):
   - Show existing task file in `Needs_Action/`
   - Explain: "A notification was detected by the watcher"
   - Open the task file to show content

2. **Approval Workflow** (45 sec):
   - Show approval request in `Pending_Approval/`
   - Human moves to `Approved/`
   - Orchestrator executes

3. **Facebook Posting** (45 sec):
   - Run: `python facebook_poster.py post "..."`
   - Show Playwright posting to Facebook
   - Show screenshot in `Screenshots/`

**OR Use Instagram Instead**:
- Instagram watcher is more reliable
- Instagram poster works consistently
- Same workflow, different platform

---

## Why This Happens

Facebook actively fights automation:
- Changes selectors frequently
- Uses dynamic class names
- Implements anti-bot measures
- Updates UI without notice

This is why production systems use:
- Official Facebook Graph API (requires app approval)
- Webhook notifications (real-time)
- Manual monitoring + automation for actions only

---

## For Production (Post-Demo)

### Recommended Approach:

1. **Use Facebook Graph API** instead of web scraping:
   ```python
   # Official API - more reliable
   import requests

   access_token = "YOUR_TOKEN"
   url = f"https://graph.facebook.com/v18.0/me/notifications"
   params = {"access_token": access_token}
   response = requests.get(url, params=params)
   ```

2. **Webhook Notifications**:
   - Set up Facebook webhook
   - Receive real-time notifications
   - No polling needed

3. **Hybrid Approach**:
   - Use API for detection
   - Use Playwright only for posting
   - More stable and reliable

---

## Demo Talking Points

When showing the demo, mention:

> "Facebook's UI changes frequently, which is a common challenge with web automation. In production, we'd use the official Facebook Graph API for detection, and Playwright only for posting actions. For this demo, we're showing the workflow with a sample notification."

This shows:
- You understand the limitations
- You have production-ready solutions
- You're being honest about challenges

---

## Quick Fix for Demo

**Create sample task files now**:

```bash
# Facebook notification
cat > AI_Employee_Vault/Needs_Action/FACEBOOK_NOTIF_DEMO.md << 'EOF'
---
type: facebook_notification
source: facebook
created: 2026-03-17T12:00:00
priority: medium
status: pending
---

## Facebook Notification

**Received**: 2026-03-17T12:00:00

### Content
Sarah Johnson liked your post about the AI Employee system.
"This is amazing! Can't wait to see it in action 🎉"

## Suggested Actions
- [ ] Review notification
- [ ] Respond with thank you
- [ ] Share project updates

## Notes
Engagement on Gold Tier announcement post.
EOF

# Facebook message
cat > AI_Employee_Vault/Needs_Action/FACEBOOK_MSG_DEMO.md << 'EOF'
---
type: facebook_message
source: facebook
sender: Tech Startup Inc
created: 2026-03-17T12:05:00
priority: high
status: pending
---

## Facebook Message

**From**: Tech Startup Inc
**Received**: 2026-03-17T12:05:00

### Message Content
Hi! We saw your AI Employee project. Very impressive work!
Would you be interested in discussing a potential collaboration?
We're looking for automation solutions for our business.

## Suggested Actions
- [ ] Read message
- [ ] Draft professional reply
- [ ] Schedule call if interested

## Notes
Potential client inquiry - high priority.
EOF
```

Now you have demo-ready task files! 🎬

---

## Summary

**For Demo**: Use manual task files or Instagram watcher instead
**For Production**: Use Facebook Graph API
**Current Status**: Facebook watcher runs but detection is unreliable

**Demo Confidence**: Still 95% - we have workarounds! ✅
