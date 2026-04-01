# Email Sending Setup Guide

## Problem
Orchestrator invoice emails nahi bhej raha tha.

## Solution
Gmail API use karke direct email sending enable ki.

---

## Setup Steps

### Step 1: Gmail API Authentication (One-time)

Pehli baar email bhejne se pehle authenticate karna hoga:

```bash
python gmail_sender.py test@example.com "Test Subject" "Test body"
```

Yeh command:
1. Browser khol ke Google login mangega
2. Gmail send permission mangega
3. Token save karega (`token_sender.json`)
4. Test email bhejega

**Important**: Yeh sirf EK BAAR karna hai. Token save ho jayega.

### Step 2: Verify Token Created

```bash
ls -la token_sender.json
```

Agar file ban gayi to authentication successful hai.

### Step 3: Restart Orchestrator

```bash
# Stop orchestrator (Ctrl+C)
# Start again
python orchestrator_gold.py
```

Logs mein yeh dikhna chahiye:
```
📧 Gmail sender initialized
```

---

## How It Works Now

### Before (Not Working)
```
Invoice created in Odoo
  ↓
⚠️ EMAIL NOT SENT - Email MCP server not configured
  ↓
File moved to Done
```

### After (Working)
```
Invoice created in Odoo
  ↓
📧 Sending invoice email to: customer@example.com
  ↓
✅ Email sent successfully
  ↓
File moved to Done
```

---

## Testing

### Test 1: Manual Email Test
```bash
python gmail_sender.py sagarsheikh514@gmail.com "Test Invoice" "This is a test invoice email"
```

Expected output:
```
✅ Email sent successfully! Message ID: ...
```

### Test 2: Full Workflow Test

1. Create test invoice request:
```bash
cat > "AI_Employee_Vault/Needs_Action/TEST_invoice_email.md" << 'EOF'
---
type: email
from: test@example.com
subject: Invoice Request
created: 2026-03-27T21:30:00
status: needs_action
---

## Email from test@example.com

### Subject
Invoice Request

### Preview
Please send me an invoice for $500 for consulting services.

test@example.com
EOF
```

2. Watch orchestrator logs:
```
🔍 Processing: TEST_invoice_email.md
📌 Task type: invoice_request
✅ AUTO-APPROVED
💰 Creating invoice in Odoo...
✅ Invoice created: INV/2026/0001
📧 Sending invoice email to: test@example.com
✅ Email sent successfully to test@example.com
✅ Moved to Done
```

3. Check your email inbox - invoice email should arrive

---

## Troubleshooting

### Error: "Gmail sender not initialized"
**Solution**: Run authentication first:
```bash
python gmail_sender.py test@example.com "Test" "Test"
```

### Error: "Failed to load credentials"
**Solution**: Check credentials file exists:
```bash
ls -la client_secret_*.json
```

### Error: "Gmail API error: 403"
**Solution**: Enable Gmail API in Google Cloud Console:
1. Go to https://console.cloud.google.com/
2. Select your project
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download credentials JSON

### Error: "Token expired"
**Solution**: Delete old token and re-authenticate:
```bash
rm token_sender.json
python gmail_sender.py test@example.com "Test" "Test"
```

---

## Email Format

Orchestrator sends emails with:
- **To**: Customer email from invoice request
- **Subject**: `Invoice #INV/2026/0001 - $500`
- **Body**: Professional invoice email with:
  - Invoice number
  - Amount
  - Payment instructions
  - Thank you message

---

## Next Steps

1. ✅ Email sending - DONE
2. ⏳ Facebook/LinkedIn posting - TODO
3. ⏳ Instagram posting with images - TODO

---

**Status**: ✅ Email sending enabled
**Action Required**: Run authentication once, then restart orchestrator
