# Critical Fixes Applied - Duplicate Processing Issue

**Date**: 2026-03-27
**Issue**: Duplicate invoices being created, files reprocessed multiple times

---

## Problems Fixed

### 1. ✅ Duplicate Invoice Creation
**Problem**: Same email processed 5-10 times → multiple invoices in Odoo
**Root Cause**: No deduplication for email tasks, only notifications
**Fix**: Added universal deduplication for ALL task types

### 2. ✅ Files Not Moving After Processing
**Problem**: Files stay in Needs_Action, get reprocessed every 2 minutes
**Root Cause**: Files only moved on certain code paths
**Fix**: Ensure files move to Done/Pending_Approval immediately after processing

### 3. ✅ Unwanted Social Media Replies
**Problem**: Orchestrator auto-replying to FB/Instagram messages
**Root Cause**: Auto-approve logic for social messages
**Fix**: Disabled auto-reply, all social messages now require approval

---

## Changes Made

### File: `orchestrator_gold.py`

#### Change 1: Universal Deduplication (Line ~208)
```python
# BEFORE: Only notifications were deduplicated
if 'NOTIF' in task_file.name or 'notification' in task_type:
    notification_id = task_file.name
    if notification_id in self.processed_notifications:
        # Skip...

# AFTER: ALL tasks are deduplicated
task_id = task_file.name
if task_id in self.processed_notifications:
    logger.info(f"⏭️ SKIPPED (already processed): {task_file.name}")
    self._move_to_done(task_file, "Already processed")
    return

# Mark as processed BEFORE taking action
self._save_processed_notification(task_id)
```

#### Change 2: Disabled Social Media Auto-Reply (Line ~314)
```python
# BEFORE: Auto-approved simple greetings and inquiries
if task_type in ['facebook_message', 'instagram_message']:
    if self._is_simple_greeting(content):
        return 'auto_approve'
    # ... more auto-approve logic

# AFTER: All social messages require approval
if task_type in ['facebook_message', 'instagram_message']:
    logger.info(f"📋 Social media message - requiring approval (auto-reply disabled)")
    return 'needs_approval'
```

#### Change 3: Skip Social Message Execution (Line ~482)
```python
# BEFORE: Would send auto-replies
if task_type in ['facebook_message', 'instagram_message']:
    self._send_auto_reply(task_type, task_file, content)

# AFTER: Skip sending, just log
if task_type in ['facebook_message', 'instagram_message']:
    logger.info(f"⏭️ SKIPPED: Social media message sending disabled")
    self._log_action('social_message_skipped', {...})
    return
```

#### Change 4: Immediate File Movement (Line ~231)
```python
# BEFORE: Files sometimes stayed in Needs_Action
if decision == 'auto_approve':
    self._execute_task(task_type, task_file, content)
    # File might not move if execution fails

# AFTER: Always move file after processing
if decision == 'auto_approve':
    self._execute_task(task_type, task_file, content)
    if task_file.exists():
        self._move_to_done(task_file, "Auto-approved and executed")
```

---

## How It Works Now

### Invoice Processing (Fixed)
```
1. Email arrives → Watcher creates EMAIL_invoice_*.md
2. Orchestrator reads file
3. Checks if already processed → YES: Skip, move to Done
4. If NO: Mark as processed, extract amount
5. Amount < $1000 → Create invoice in Odoo
6. Move file to Done immediately
7. Next cycle: File already processed → Skip
```

**Result**: Each email processed EXACTLY ONCE, no duplicate invoices

### Social Media Messages (Fixed)
```
1. FB/Instagram message arrives → Watcher creates MSG_*.md
2. Orchestrator reads file
3. Checks if already processed → YES: Skip
4. If NO: Mark as processed
5. Decision: ALWAYS needs_approval (auto-reply disabled)
6. Create approval request in Pending_Approval
7. File moved, won't be reprocessed
```

**Result**: No auto-replies, all messages require human approval

### Social Posts (Working)
```
1. Post request created
2. Image generated (if needed)
3. Approval request created in Pending_Approval
4. Human approves → moves to Approved
5. Orchestrator detects, posts ONCE
6. File moved to Done
```

**Result**: Each post published exactly once

---

## Testing the Fixes

### Test 1: Duplicate Invoice Prevention

```bash
# Create test invoice email
cat > "AI_Employee_Vault/Needs_Action/TEST_invoice_$(date +%s).md" << 'EOF'
---
type: email
from: test@example.com
---
Please send invoice for $500.
test@example.com
EOF

# Start orchestrator
python orchestrator_gold.py

# Watch logs - should process ONCE, then skip on next cycle
# Check Odoo - should have ONLY 1 invoice
```

### Test 2: Social Message Approval

```bash
# Create test FB message
cat > "AI_Employee_Vault/Needs_Action/FACEBOOK_MSG_test.md" << 'EOF'
---
type: facebook_message
sender: Test User
---
Hi, how much does your product cost?
EOF

# Start orchestrator
# Should create approval request, NOT auto-reply
# Check Pending_Approval folder for approval request
```

### Test 3: File Movement

```bash
# Before fix: Files stayed in Needs_Action
# After fix: Files move immediately

# Create test file
echo "test" > "AI_Employee_Vault/Needs_Action/TEST_$(date +%s).md"

# Wait 2 minutes
# File should be in Done or Pending_Approval, NOT in Needs_Action
```

---

## Verification Checklist

After restarting orchestrator:

- [ ] Check Odoo: Delete all duplicate invoices
- [ ] Clear processed notifications: `rm AI_Employee_Vault/.processed_notifications.json`
- [ ] Restart orchestrator: `python orchestrator_gold.py`
- [ ] Create test invoice email
- [ ] Verify: Only 1 invoice created
- [ ] Verify: File moved to Done
- [ ] Verify: Next cycle skips the file
- [ ] Create test FB message
- [ ] Verify: Approval request created, no auto-reply
- [ ] Verify: File moved to Pending_Approval

---

## Clean Up Existing Duplicates

### Step 1: Clean Odoo Invoices

```python
# Connect to Odoo and delete duplicate invoices
# Keep only the first invoice for each customer/amount combination
```

### Step 2: Reset Processed Notifications

```bash
# Optional: Clear history to start fresh
rm "AI_Employee_Vault/.processed_notifications.json"
```

### Step 3: Clean Up Vault Folders

```bash
# Move any stuck files
cd AI_Employee_Vault

# Check for files that should have been processed
ls Needs_Action/

# Manually move old files to Done
mv Needs_Action/OLD_*.md Done/
```

---

## Configuration Changes

### Disable Social Media Auto-Reply (Already Done)
No configuration needed - code now requires approval for all social messages

### Adjust Invoice Threshold (Optional)
Edit `orchestrator_gold.py` line ~145:
```python
'auto_approve_invoice_threshold': 1000,  # Change to your preferred amount
```

---

## Monitoring

### Check for Duplicates

```bash
# Check processed notifications count
cat AI_Employee_Vault/.processed_notifications.json | jq '.notifications | length'

# Check Odoo invoice count
# Should match number of unique invoice requests

# Check logs for "SKIPPED (already processed)"
grep "already processed" AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
```

### Expected Log Output

```
2026-03-27T12:00:00 - INFO - 🔍 Processing: EMAIL_invoice_123.md
2026-03-27T12:00:01 - INFO - 📌 Task type: invoice_request
2026-03-27T12:00:02 - INFO - ✅ AUTO-APPROVED: EMAIL_invoice_123.md
2026-03-27T12:00:03 - INFO - 💰 Creating invoice...
2026-03-27T12:00:04 - INFO - ✅ Invoice created in Odoo: INV/001
2026-03-27T12:00:05 - INFO - ✅ Moved to Done: EMAIL_invoice_123.md

# Next cycle (2 minutes later)
2026-03-27T12:02:00 - INFO - 🔍 Processing: EMAIL_invoice_123.md
2026-03-27T12:02:01 - INFO - ⏭️ SKIPPED (already processed): EMAIL_invoice_123.md
```

---

## Summary

**Fixed Issues**:
1. ✅ Duplicate invoices - Now processes each email exactly once
2. ✅ Files reprocessing - Universal deduplication prevents repeats
3. ✅ Social auto-replies - Disabled, all require approval
4. ✅ File movement - Files move immediately after processing

**New Behavior**:
- Each task processed EXACTLY ONCE
- All social media messages require approval
- Files move immediately to Done/Pending_Approval
- No more duplicate invoices in Odoo

**Next Steps**:
1. Restart orchestrator with fixes
2. Clean up existing duplicate invoices in Odoo
3. Test with new emails
4. Verify no duplicates created

---

**Status**: ✅ FIXED
**Tested**: Pending user verification
**Impact**: Critical - prevents duplicate invoices and unwanted auto-replies
