# Instagram Access Token Refresh Instructions

## Problem
Your Instagram access token expired on: **Monday, 30-Mar-26 09:00:00 PDT**

Error: `Session has expired`

## Solution: Get New Access Token

### Method 1: Facebook Graph API Explorer (Easiest)

1. **Visit Graph API Explorer:**
   - Go to: https://developers.facebook.com/tools/explorer/

2. **Select Your App:**
   - Top right: Select your Facebook App
   - If no app exists, create one at: https://developers.facebook.com/apps/

3. **Get User Access Token:**
   - Click "Generate Access Token" button
   - Login and grant permissions:
     - `instagram_basic`
     - `instagram_content_publish`
     - `pages_read_engagement`
     - `pages_show_list`

4. **Get Long-Lived Token (60 days):**
   - Copy the short-lived token
   - Use this API call to exchange for long-lived token:
   ```
   https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=SHORT_LIVED_TOKEN
   ```

5. **Update .env File:**
   - Open: `E:\Personal AI Employee Hackathon 0\.env`
   - Line 26: Replace `INSTAGRAM_ACCESS_TOKEN=...` with new token
   - Save file

### Method 2: Facebook Business Settings

1. Go to: https://business.facebook.com/settings/
2. Navigate to: Business Settings → Users → System Users
3. Generate new token with Instagram permissions
4. Copy and update in .env

## Test After Update

Run this command to verify:
```bash
python instagram_graph_api_simple.py test
```

Should show: `[OK] Instagram Graph API is configured`

## Current Status

✅ Image generation - Working
✅ ImgBB upload - Working
❌ Instagram posting - Token expired (needs refresh)

## After Token Refresh

Full automation will work:
1. Invoice email sent → Auto-detect
2. Generate invoice image → Auto-generate
3. Upload to ImgBB → Auto-upload
4. Post to Instagram → Auto-post

**No manual steps!**
