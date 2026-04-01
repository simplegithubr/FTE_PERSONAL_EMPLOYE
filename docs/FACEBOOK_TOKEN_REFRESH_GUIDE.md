# Facebook Access Token Refresh Guide

## Problem
Your Facebook/Instagram access token has expired. Tokens typically expire after 60 days.

## Solution: Get New Long-Lived Token

### Step 1: Go to Facebook Graph API Explorer
1. Open: https://developers.facebook.com/tools/explorer/
2. Login with your Facebook account

### Step 2: Select Your App
1. In top-right, select your Facebook App from dropdown
2. If you don't have an app, create one at: https://developers.facebook.com/apps/

### Step 3: Generate User Access Token
1. Click "Generate Access Token" button
2. Select these permissions (IMPORTANT):
   - `pages_show_list` - View your pages
   - `pages_read_engagement` - Read page content
   - `pages_manage_posts` - Post to your page
   - `pages_manage_engagement` - Reply to comments/messages
   - `pages_messaging` - Send/receive messages
   - `instagram_basic` - Instagram basic access
   - `instagram_content_publish` - Post to Instagram
   - `instagram_manage_messages` - Instagram messages
   - `instagram_manage_comments` - Instagram comments

3. Click "Generate Access Token"
4. Approve all permissions
5. Copy the SHORT-LIVED token (expires in 1 hour)

### Step 4: Exchange for Long-Lived Token (60 days)

Run this command (replace YOUR_SHORT_LIVED_TOKEN with token from Step 3):

```bash
python refresh_facebook_token.py YOUR_SHORT_LIVED_TOKEN
```

This will:
- Exchange short-lived token for 60-day token
- Get your Page Access Token
- Update your .env file automatically
- Show you the new token details

### Step 5: Verify
```bash
python check_fb_permissions.py
```

## Important Notes

1. **Token Expiry**: Long-lived tokens expire after 60 days. Set a reminder to refresh.

2. **Page Access Token**: The script will also get your Page Access Token which never expires (as long as you don't change page permissions).

3. **Permissions**: Make sure you have admin access to "Kinzaa's Bazar" page.

4. **App Review**: For production use, you may need to submit your app for Facebook review to get certain permissions approved.

## Troubleshooting

**Error: "This app is in Development Mode"**
- Solution: Add your Facebook account as a Test User in App Settings

**Error: "Permission denied"**
- Solution: Make sure you're admin of the page and have granted all permissions

**Error: "Invalid OAuth access token"**
- Solution: Generate a fresh token from Graph API Explorer

## Automation (Optional)

To avoid manual token refresh every 60 days, you can:
1. Set up a cron job to run token refresh script every 50 days
2. Use Facebook's webhook to get notified when token is about to expire
3. Implement automatic token refresh in your application

## Security

- Never commit tokens to Git
- Keep .env file in .gitignore
- Rotate tokens if compromised
- Use environment variables in production
