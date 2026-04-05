# Platinum Tier Demo Testing Guide

## Overview

This guide walks through testing the complete Platinum Tier workflow to verify all components work correctly before deploying to Oracle Cloud.

## Test Scenario: Email Arrives While Local is Offline

This is the **minimum passing gate** for Platinum Tier certification.

### Expected Flow

```
1. Local laptop OFF
2. Email arrives → Cloud agent detects
3. Cloud agent drafts reply
4. Cloud agent writes to /Pending_Approval/email/
5. Cloud agent git push
6. Local laptop ON
7. Local agent git pull
8. User sees approval request
9. User moves to /Approved
10. Local agent git push
11. Cloud agent git pull (sees approval)
12. Local agent sends email
13. Local agent logs action
14. Local agent moves to /Done
15. Local agent git push
```

## Prerequisites

Before testing, ensure:
- [ ] Vault folder structure updated (domain-specific folders)
- [ ] .env.cloud and .env.local created
- [ ] cloud_agent.py created
- [ ] local_agent.py created
- [ ] health_monitor.py created
- [ ] Git repository initialized for vault
- [ ] GitHub repository created for vault sync

## Phase 1: Local Testing (Before Cloud Deployment)

### Test 1: Cloud Agent (Draft-Only Mode)

**Objective:** Verify cloud agent can draft but NOT send

```bash
# On your laptop (simulating cloud)
cd "E:\Personal AI Employee Hackathon 0"

# Use cloud environment
cp .env.cloud .env

# Start cloud agent
python cloud_agent.py
```

**Create test task:**
```bash
# Create test email task
cd AI_Employee_Vault/Needs_Action/email
```

Create file: `TEST_EMAIL_20260402.md`
```markdown
---
type: email
from: test@example.com
subject: Test Email
priority: high
---

## Email Content
This is a test email to verify cloud agent drafting.

Please draft a reply.
```

**Expected Result:**
- Cloud agent claims task (moves to /In_Progress/cloud_agent/)
- Cloud agent creates draft in /Pending_Approval/email/DRAFT_TEST_EMAIL_20260402.md
- Cloud agent moves original to /Done/
- Cloud agent writes update to /Updates/
- **Cloud agent does NOT send email** (no send permission)

**Verify:**
```bash
# Check logs
tail -f cloud_agent.log

# Check folders
ls AI_Employee_Vault/In_Progress/cloud_agent/
ls AI_Employee_Vault/Pending_Approval/email/
ls AI_Employee_Vault/Done/
ls AI_Employee_Vault/Updates/
```

### Test 2: Local Agent (Approval Processing)

**Objective:** Verify local agent can send after approval

```bash
# Stop cloud agent (Ctrl+C)

# Use local environment
cp .env.local .env

# Start local agent
python local_agent.py
```

**Simulate approval:**
```bash
# Move draft to Approved
cd AI_Employee_Vault
mv Pending_Approval/email/DRAFT_TEST_EMAIL_20260402.md Approved/
```

**Expected Result:**
- Local agent detects approval
- Local agent claims approval (moves to /In_Progress/local_agent/)
- Local agent executes send (logs action)
- Local agent moves to /Done/
- Action logged to /Logs/

**Verify:**
```bash
# Check logs
tail -f local_agent.log

# Check folders
ls AI_Employee_Vault/In_Progress/local_agent/
ls AI_Employee_Vault/Done/
ls AI_Employee_Vault/Logs/
```

### Test 3: Claim-by-Move Pattern

**Objective:** Verify agents don't double-work

```bash
# Create multiple test tasks
cd AI_Employee_Vault/Needs_Action/email
echo "Task 1" > TASK1.md
echo "Task 2" > TASK2.md
echo "Task 3" > TASK3.md

# Start both agents simultaneously
# Terminal 1:
python cloud_agent.py

# Terminal 2:
python local_agent.py
```

**Expected Result:**
- Each task claimed by only ONE agent
- No duplicate processing
- Tasks distributed between agents

**Verify:**
```bash
# Check In_Progress folders
ls AI_Employee_Vault/In_Progress/cloud_agent/
ls AI_Employee_Vault/In_Progress/local_agent/

# Should see tasks split between agents, no duplicates
```

### Test 4: Security Restrictions

**Objective:** Verify cloud agent CANNOT send

```bash
# Edit .env to give cloud agent send permission (WRONG!)
# ALLOW_EMAIL_SEND=true

# Start cloud agent
python cloud_agent.py

# Create test task
cd AI_Employee_Vault/Needs_Action/email
echo "Test" > SECURITY_TEST.md
```

**Expected Result:**
- Cloud agent should log **SECURITY VIOLATION**
- Cloud agent should NOT send email
- Error logged

**Verify:**
```bash
grep "SECURITY VIOLATION" cloud_agent.log
```

### Test 5: Health Monitor

**Objective:** Verify health monitor restarts failed services

```bash
# Start cloud agent
python cloud_agent.py &

# Start health monitor
python health_monitor.py --mode local --interval 10

# Kill cloud agent
pkill -f cloud_agent.py

# Wait 10 seconds
# Health monitor should detect and restart
```

**Expected Result:**
- Health monitor detects cloud agent is down
- Health monitor restarts cloud agent
- Alert logged

**Verify:**
```bash
tail -f health_monitor.log
ls AI_Employee_Vault/Logs/ALERT_*.json
```

## Phase 2: Git Sync Testing

### Test 6: Vault Sync

**Objective:** Verify vault syncs between "cloud" and "local"

**Setup:**
```bash
# Create two vault clones (simulating cloud and local)
cd "E:\Personal AI Employee Hackathon 0"

# Clone 1: "Cloud" vault
git clone https://github.com/YOUR_USERNAME/ai-employee-vault.git AI_Employee_Vault_Cloud

# Clone 2: "Local" vault
git clone https://github.com/YOUR_USERNAME/ai-employee-vault.git AI_Employee_Vault_Local
```

**Test sync:**
```bash
# In "Cloud" vault
cd AI_Employee_Vault_Cloud
echo "Cloud draft" > Pending_Approval/email/CLOUD_DRAFT.md
git add .
git commit -m "Cloud draft"
git push

# In "Local" vault
cd AI_Employee_Vault_Local
git pull
ls Pending_Approval/email/
# Should see CLOUD_DRAFT.md

# Move to Approved
mv Pending_Approval/email/CLOUD_DRAFT.md Approved/
git add .
git commit -m "Approved"
git push

# In "Cloud" vault
cd AI_Employee_Vault_Cloud
git pull
ls Approved/
# Should see CLOUD_DRAFT.md
```

**Expected Result:**
- Changes sync both ways
- No conflicts
- Files appear in correct folders

## Phase 3: End-to-End Platinum Demo

### Test 7: Complete Workflow (Simulated)

**Objective:** Full Platinum demo workflow

**Setup:**
```bash
# Terminal 1: "Cloud" agent
cd AI_Employee_Vault_Cloud
python cloud_agent.py

# Terminal 2: "Local" agent (start AFTER cloud creates draft)
cd AI_Employee_Vault_Local
# Don't start yet

# Terminal 3: Monitoring
tail -f cloud_agent.log local_agent.log
```

**Execute:**

1. **Create email task (simulating Gmail watcher):**
```bash
cd AI_Employee_Vault_Cloud/Needs_Action/email
cat > EMAIL_TEST_PLATINUM.md << 'EOF'
---
type: email
from: client@example.com
subject: Need invoice
priority: high
---

Hi, can you send me the invoice for $2000?

Thanks!
EOF
```

2. **Cloud agent processes:**
   - Wait 60 seconds (cloud agent check interval)
   - Cloud agent claims task
   - Cloud agent drafts reply
   - Cloud agent writes to /Pending_Approval/email/
   - Cloud agent git push

3. **Verify draft created:**
```bash
cd AI_Employee_Vault_Cloud
git log -1
ls Pending_Approval/email/
cat Pending_Approval/email/DRAFT_EMAIL_TEST_PLATINUM.md
```

4. **Local agent pulls (simulating laptop turning on):**
```bash
cd AI_Employee_Vault_Local
git pull
ls Pending_Approval/email/
# Should see DRAFT_EMAIL_TEST_PLATINUM.md
```

5. **User approves:**
```bash
# Review draft
cat Pending_Approval/email/DRAFT_EMAIL_TEST_PLATINUM.md

# Approve
mv Pending_Approval/email/DRAFT_EMAIL_TEST_PLATINUM.md Approved/
git add .
git commit -m "Approved email draft"
git push
```

6. **Start local agent:**
```bash
# Terminal 2
python local_agent.py
```

7. **Local agent processes:**
   - Detects approval in /Approved
   - Claims approval
   - Executes send
   - Logs action
   - Moves to /Done
   - Git push

8. **Verify completion:**
```bash
# Check logs
grep "Email sent" local_agent.log

# Check folders
ls AI_Employee_Vault_Local/Done/
ls AI_Employee_Vault_Local/Logs/

# Check git
git log -1
```

9. **Cloud agent sees completion:**
```bash
cd AI_Employee_Vault_Cloud
git pull
ls Done/
# Should see EMAIL_TEST_PLATINUM.md
```

**Expected Result:**
- ✅ Cloud drafted (not sent)
- ✅ Local approved and sent
- ✅ Git sync worked both ways
- ✅ Logs created
- ✅ Files in correct folders
- ✅ No errors

## Phase 4: Production Readiness Checks

### Checklist

**Code:**
- [ ] cloud_agent.py has ALLOW_EMAIL_SEND=false
- [ ] local_agent.py has ALLOW_EMAIL_SEND=true
- [ ] Claim-by-move pattern working
- [ ] No duplicate processing
- [ ] Security violations logged

**Vault:**
- [ ] Domain-specific folders created
- [ ] /In_Progress/<agent>/ folders exist
- [ ] /Updates/ folder exists
- [ ] Git repository initialized
- [ ] .gitignore updated (allows .env.cloud)

**Secrets:**
- [ ] .env.cloud has NO sensitive data
- [ ] .env.local has ALL credentials
- [ ] Session folders in .gitignore
- [ ] Tokens in .gitignore

**Services:**
- [ ] cloud_agent.py runs without errors
- [ ] local_agent.py runs without errors
- [ ] health_monitor.py detects failures
- [ ] health_monitor.py restarts services

**Git Sync:**
- [ ] Vault syncs to GitHub
- [ ] Changes sync both ways
- [ ] No conflicts
- [ ] Sync every 5 minutes (cron)

**Logs:**
- [ ] cloud_agent.log created
- [ ] local_agent.log created
- [ ] health_monitor.log created
- [ ] /Logs/*.json created
- [ ] Alerts logged on failures

## Troubleshooting

### Cloud Agent Not Claiming Tasks
```bash
# Check permissions
ls -la AI_Employee_Vault/Needs_Action/email/

# Check logs
tail -f cloud_agent.log

# Check environment
grep "AGENT_NAME" .env
```

### Local Agent Not Sending
```bash
# Check permissions
grep "ALLOW_EMAIL_SEND" .env.local

# Check logs
tail -f local_agent.log

# Check /Approved folder
ls -la AI_Employee_Vault/Approved/
```

### Git Sync Conflicts
```bash
# Reset to remote
git fetch origin
git reset --hard origin/main

# Or resolve manually
git status
git pull
# Fix conflicts
git add .
git commit
git push
```

## Success Criteria

**Platinum Tier is COMPLETE when:**
- ✅ Cloud agent drafts (not sends)
- ✅ Local agent sends (after approval)
- ✅ Claim-by-move prevents double-work
- ✅ Git sync works both ways
- ✅ Health monitor restarts services
- ✅ Security restrictions enforced
- ✅ Logs created for all actions
- ✅ Platinum demo workflow passes

## Next Steps

After local testing passes:
1. Deploy to Oracle Cloud (see ORACLE_DEPLOYMENT_GUIDE.md)
2. Test with real cloud/local setup
3. Monitor for 24 hours
4. Optimize based on logs
5. Add more integrations

---

**Testing Complete!** 🎉

If all tests pass, you're ready to deploy to Oracle Cloud.
