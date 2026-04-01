# Quick Start Guide - Gold Tier AI Employee

Get your autonomous AI Employee running in 30 minutes.

---

## Prerequisites

### Required Software
- Python 3.10+ installed
- Git installed
- Text editor (VS Code recommended)

### Required Accounts
- Facebook account (for Facebook/Instagram integration)
- Twitter/X account (optional)
- Gmail account (optional)
- Odoo instance (optional, for invoicing)

---

## Step 1: Installation (5 minutes)

### 1.1 Install Python Dependencies

```bash
cd "E:\Personal AI Employee Hackathon 0"
pip install -r requirements.txt
```

### 1.2 Install Playwright Browsers

```bash
playwright install chromium
```

---

## Step 2: Configuration (10 minutes)

### 2.1 Verify .env File

Your `.env` should contain:

```bash
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
FACEBOOK_EMAIL=your_email@example.com
FACEBOOK_PASSWORD=your_password
ENABLE_FACEBOOK_WATCHER=true
ENABLE_INSTAGRAM_WATCHER=true
```

### 2.2 Verify Vault Structure

```bash
ls AI_Employee_Vault/
# Should show: Needs_Action, Pending_Approval, Approved, Done, Logs, etc.
```

---

## Step 3: First Run (10 minutes)

### 3.1 Test Orchestrator

```bash
python orchestrator_gold.py
```

**Expected output**:
```
============================================================
AI EMPLOYEE - GOLD TIER AUTONOMOUS SYSTEM
============================================================
System Status: OPERATIONAL
Monitoring Needs_Action folder every 2 minutes
Press Ctrl+C to stop
```

### 3.2 Create Test Task

While orchestrator is running, create:
`AI_Employee_Vault/Needs_Action/TEST_invoice.md`

```markdown
---
type: email
from: test@example.com
created: 2026-03-27T12:00:00
---

## Email from test@example.com

Please send invoice for $500 for consulting work.
test@example.com
```

### 3.3 Watch It Process

Within 2 minutes, the orchestrator will:
1. Detect the file
2. Classify as invoice_request
3. Auto-approve ($500 < $1000)
4. Move to /Done
5. Log the action

---

## Step 4: Verify (5 minutes)

### Check Results

```bash
# File should be in Done
ls AI_Employee_Vault/Done/TEST_invoice.md

# Check logs
cat AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
```

---

## Common Issues

### "Playwright not found"
```bash
pip install playwright
playwright install chromium
```

### "Permission denied"
Run terminal as administrator

### "Odoo connection failed"
Odoo is optional. Set `ODOO_AVAILABLE=false` in code or skip Odoo features.

---

## Next Steps

1. **Customize Company Handbook**: Edit `AI_Employee_Vault/Company_Handbook.md`
2. **Update Business Goals**: Edit `AI_Employee_Vault/Business_Goals.md`
3. **Test Social Media**: Run `python facebook_watcher.py`
4. **Enable More Watchers**: Update `.env` to enable Gmail, Twitter

---

## Running in Production

```bash
# Using PM2
npm install -g pm2
pm2 start orchestrator_gold.py --interpreter python3 --name ai-employee
pm2 logs ai-employee
```

---

## Success Checklist

- [ ] Orchestrator running
- [ ] Test task processed
- [ ] File moved to /Done
- [ ] Log entry created
- [ ] Company Handbook customized
- [ ] Business Goals updated

**Congratulations!** Your AI Employee is operational. 🎉

---

**Documentation**:
- `ARCHITECTURE_OVERVIEW.md` - System architecture
- `COMPLETION_ROADMAP.md` - What's left to complete
- `TEST_WORKFLOW.md` - Detailed testing guide
