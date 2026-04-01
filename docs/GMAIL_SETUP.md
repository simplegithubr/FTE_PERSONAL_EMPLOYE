# Gmail Setup Guide

Complete guide to setting up Gmail API for the AI Employee system.

## Prerequisites

- Google account with Gmail
- Python 3.13+ installed
- Gmail API libraries installed (`pip install -r requirements.txt`)

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: "AI Employee Gmail"
4. Click "Create"

## Step 2: Enable Gmail API

1. In the Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on "Gmail API"
4. Click "Enable"

## Step 3: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: "AI Employee"
   - User support email: Your email
   - Developer contact: Your email
   - Click "Save and Continue"
   - Scopes: Skip for now
   - Test users: Add your email
   - Click "Save and Continue"

4. Create OAuth Client ID:
   - Application type: "Desktop app"
   - Name: "AI Employee Gmail Watcher"
   - Click "Create"

5. Download the credentials:
   - Click "Download JSON"
   - Save as: `client_secret_613852748888-28hb70il72umi1q0ncnnae3rdkboe0mt.apps.googleusercontent.com.json`
   - Move to project root: `E:\Personal AI Employee Hackathon 0\`

## Step 4: Configure Environment

1. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

2. Edit `.env` and set:
```env
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
ENABLE_GMAIL_WATCHER=true
GMAIL_CREDENTIALS_PATH=client_secret_613852748888-28hb70il72umi1q0ncnnae3rdkboe0mt.apps.googleusercontent.com.json
GMAIL_TOKEN_PATH=token.json
GMAIL_CHECK_INTERVAL=120
```

## Step 5: First Run (Authentication)

1. Run the Gmail watcher:
```bash
python gmail_watcher.py
```

2. A browser window will open automatically
3. Sign in with your Google account
4. Click "Allow" to grant permissions
5. The browser will show "The authentication flow has completed"
6. Close the browser
7. A `token.json` file will be created (this stores your authentication)

## Step 6: Verify Setup

The watcher should now be running and monitoring your inbox for important emails.

Check the console output:
```
[OK] Gmail Watcher started successfully
Monitoring inbox for important emails...
```

## Step 7: Test with Orchestrator

Run the full orchestrator:
```bash
python orchestrator.py
```

The Gmail watcher will run alongside other watchers.

## Troubleshooting

### "Credentials file not found"
- Ensure the credentials JSON file is in the project root
- Check the filename matches exactly in `.env`

### "Access blocked: This app's request is invalid"
- Go to OAuth consent screen in Cloud Console
- Add your email to "Test users"
- Make sure app is in "Testing" mode

### "Token has been expired or revoked"
- Delete `token.json`
- Run `python gmail_watcher.py` again to re-authenticate

### "Gmail API has not been used in project"
- Wait 1-2 minutes after enabling the API
- Try again

## Security Notes

- **Never commit** `token.json` or credentials JSON to git
- Both files are in `.gitignore`
- Rotate credentials if compromised
- Use app-specific passwords if 2FA is enabled

## What Gets Monitored

The watcher checks for emails that are:
- ✓ Unread
- ✓ Marked as Important by Gmail

To customize, edit the query in `gmail_watcher.py`:
```python
q='is:unread is:important'
```

Other query options:
- `is:unread from:client@example.com` - Specific sender
- `is:unread subject:invoice` - Specific subject
- `is:unread newer_than:1d` - Last 24 hours

## Next Steps

Once Gmail watcher is running:
1. Send yourself a test email marked as important
2. Wait up to 2 minutes (check interval)
3. Check `AI_Employee_Vault/Needs_Action/` for new email action file
4. Use Claude Code to process the email task

---

**Status**: Gmail Setup Complete ✓
