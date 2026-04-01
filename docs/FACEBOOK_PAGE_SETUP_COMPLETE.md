# Facebook Page Integration - Setup Complete ✓

## What Was Created

### 1. Graph API-Based System (NEW)
Replaced browser automation with official Facebook Graph API for reliability and compliance.

**Files Created:**
- `facebook_page_poster.py` - Posts to Page using Graph API
- `facebook_page_watcher.py` - Monitors messages/comments using Graph API
- `.claude/skills/facebook-page-poster.md` - Agent Skill for posting
- `.claude/skills/facebook-page-watcher.md` - Agent Skill for monitoring
- `refresh_facebook_token.py` - Token refresh automation
- `check_fb_permissions.py` - Permission verification tool
- `docs/FACEBOOK_TOKEN_REFRESH_GUIDE.md` - Complete token guide

### 2. Key Improvements Over Old System

| Feature | Old (Playwright) | New (Graph API) |
|---------|-----------------|-----------------|
| **Reliability** | Breaks when UI changes | Stable API |
| **Speed** | Slow (browser) | Fast (API calls) |
| **Page Support** | Limited | Full support |
| **ToS Compliant** | ❌ No | ✅ Yes |
| **Token Reuse** | N/A | Same as Instagram |
| **Webhooks** | ❌ No | ✅ Coming soon |

## Current Status: ⚠️ TOKEN EXPIRED

Your access token expired on **March 23, 2026**. You need to refresh it before the system can work.

## Next Steps (CRITICAL)

### Step 1: Get New Token (5 minutes)

1. **Open Graph API Explorer:**
   ```
   https://developers.facebook.com/tools/explorer/
   ```

2. **Select Your App** (top-right dropdown)
   - If no app exists, create one at: https://developers.facebook.com/apps/

3. **Generate Token with These Permissions:**
   Click "Generate Access Token" and select:
   - ✅ `pages_show_list` - View your pages
   - ✅ `pages_read_engagement` - Read page content
   - ✅ `pages_manage_posts` - Post to your page
   - ✅ `pages_manage_engagement` - Reply to comments/messages
   - ✅ `pages_messaging` - Send/receive messages
   - ✅ `instagram_basic` - Instagram basic access
   - ✅ `instagram_content_publish` - Post to Instagram
   - ✅ `instagram_manage_messages` - Instagram messages
   - ✅ `instagram_manage_comments` - Instagram comments

4. **Copy the Token** (it's short-lived, expires in 1 hour)

### Step 2: Refresh Token (2 minutes)

Run this command with your short-lived token:

```bash
python refresh_facebook_token.py YOUR_SHORT_LIVED_TOKEN_HERE
```

The script will:
- Ask for your App ID and App Secret
- Exchange for 60-day token
- Get Page Access Token (never expires)
- Update `.env` file automatically

### Step 3: Verify Setup (1 minute)

```bash
python check_fb_permissions.py
```

Should show:
```
✓ Token belongs to: Your Name
✓ Page Name: Kinzaa's Bazar
✓ Can post to page: Yes ✓
✓ Can access conversations: Yes ✓
```

### Step 4: Test the System

**Test Watcher:**
```bash
/facebook-page-watcher status
```

**Test Poster:**
```bash
/facebook-page-poster draft "Test post from new system!"
```

Then move the draft from `/Pending_Approval` to `/Approved` and run:
```bash
/facebook-page-poster process
```

## How to Use After Setup

### Monitor Page Messages/Comments
```bash
/facebook-page-watcher start
```
Runs continuously, checks every 3 minutes for:
- New messages in Page inbox
- New comments on posts

### Post to Page
```bash
/facebook-page-poster draft "Your content here"
```
Creates draft → You approve → Auto-posts

### Process Approved Content
```bash
/facebook-page-poster process
```
Posts all approved drafts and replies

## Integration with Your Existing System

### What Stays the Same
- ✅ Instagram posting (unchanged)
- ✅ Obsidian vault structure
- ✅ Approval workflow
- ✅ Audit logging
- ✅ AI reply generation

### What Changes
- ❌ Old `facebook_watcher.py` (Playwright) → Use `facebook_page_watcher.py` (Graph API)
- ❌ Old `facebook_poster.py` (Playwright) → Use `facebook_page_poster.py` (Graph API)

### Migration Path
1. Stop old Facebook watcher if running
2. Refresh token (Steps 1-3 above)
3. Start new Facebook Page watcher
4. Old files remain for reference (don't delete yet)

## Environment Variables

Add to `mcp_servers/instagram_mcp/.env`:

```bash
# Facebook Page Configuration
FACEBOOK_PAGE_ID=1034464899752623
FACEBOOK_PAGE_ACCESS_TOKEN=<will be set by refresh script>

# Instagram (existing - unchanged)
INSTAGRAM_ACCESS_TOKEN=<will be updated by refresh script>
```

## Automation Setup (After Testing)

### Run Watcher 24/7 with PM2

```bash
pm2 start facebook_page_watcher.py --name fb-page-watcher --interpreter python3
pm2 save
```

### Auto-Process Approved Posts (Cron)

Add to crontab (runs every 5 minutes):
```bash
*/5 * * * * cd /path/to/project && python facebook_page_poster.py process
```

## Troubleshooting

### Token Expired Error
```bash
python refresh_facebook_token.py <new_short_lived_token>
```

### Permission Denied
- Verify you're admin of "Kinzaa's Bazar" page
- Regenerate token with all required permissions

### No Messages Detected
- Send test message to your Page
- Check token has `pages_messaging` permission
- Verify Page ID is correct

### Posts Not Publishing
- Check token has `pages_manage_posts` permission
- Verify content doesn't violate Facebook policies

## Future Enhancements (Optional)

1. **Webhooks** - Real-time notifications instead of polling
2. **Image Posts** - Upload photos with posts
3. **Order Detection** - Auto-create Odoo invoices from messages
4. **Auto-Reply** - AI replies without approval for simple queries
5. **Analytics** - Track engagement metrics

## Support

- Token Guide: `docs/FACEBOOK_TOKEN_REFRESH_GUIDE.md`
- Check Permissions: `python check_fb_permissions.py`
- Test Connection: `python facebook_page_watcher.py` (one-time check)

---

**Status**: ⚠️ Waiting for token refresh
**Next Action**: Follow Steps 1-3 above to refresh token
**ETA**: 10 minutes to full operation
