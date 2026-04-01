# Instagram Access Token Refresh Guide

## Your Token Has Expired

**Expired:** March 16, 2026, 02:00 PDT (10:00 PM local time)
**Current Time:** March 16, 2026, 09:33 PDT

## Quick Refresh Steps (5 minutes)

### Step 1: Go to Graph API Explorer
https://developers.facebook.com/tools/explorer/

### Step 2: Select Your App
- Dropdown: Select app ID **2031214797807219**

### Step 3: Generate User Access Token
Click "Generate Access Token" and grant these permissions:
- ✅ pages_show_list
- ✅ pages_read_engagement
- ✅ instagram_basic
- ✅ instagram_content_publish
- ✅ instagram_manage_messages
- ✅ pages_manage_posts

### Step 4: Get Page Access Token
In the Graph API Explorer, run this query:
```
GET /me/accounts
```

Find "Kinzaa's Bazar" in the response and copy:
- `access_token` (this is your new Page Access Token)
- `id` (should be 1034464899752623)

### Step 5: Update .env Files

Update both files:
1. `E:\Personal AI Employee Hackathon 0\.env`
2. `E:\Personal AI Employee Hackathon 0\mcp_servers\instagram_mcp\.env`

Replace the old token with new one:
```env
INSTAGRAM_ACCESS_TOKEN=YOUR_NEW_TOKEN_HERE
INSTAGRAM_BUSINESS_ACCOUNT_ID=17841480702123174
FACEBOOK_PAGE_ID=1034464899752623
```

### Step 6: Test
```bash
cd "E:\Personal AI Employee Hackathon 0\mcp_servers\instagram_mcp"
node diagnose.js
```

## Generate Long-Lived Token (60 Days)

To avoid frequent refreshes, generate a long-lived token:

```bash
curl -i -X GET "https://graph.facebook.com/v19.0/oauth/access_token?grant_type=fb_exchange_token&client_id=2031214797807219&client_secret=YOUR_APP_SECRET&fb_exchange_token=YOUR_SHORT_LIVED_TOKEN"
```

This will give you a token that lasts 60 days instead of hours.

## After Refresh

Test the posting workflow again:
```bash
cd "E:\Personal AI Employee Hackathon 0"
python instagram_poster.py draft "Test after token refresh" "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Cat03.jpg/1200px-Cat03.jpg"
# Move file from Pending_Approval to Approved
python instagram_poster.py process
```

## Set Reminder

Set a reminder to refresh token before it expires:
- Short-lived tokens: Expire in hours
- Long-lived tokens: Expire in 60 days
- Page tokens: Can be made permanent (never expire)

## Make Token Permanent (Best Option)

For production use, make your Page Access Token permanent:
1. Get long-lived User Access Token (60 days)
2. Use it to get Page Access Token
3. Page tokens don't expire as long as:
   - The app is not deleted
   - The user doesn't change password
   - The user doesn't revoke permissions

Your current Page Access Token should already be permanent, but it was tied to an expired User session.
