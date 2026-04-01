# 🚀 Gold Tier Orchestrator - Usage Guide

## What's Different from Original Orchestrator?

### **Original Orchestrator** (orchestrator.py)
```
❌ Only runs watchers
❌ Only monitors Approved folder
❌ No decision-making
❌ No auto-processing
❌ Requires manual approval for everything
```

### **Gold Tier Orchestrator** (orchestrator_gold.py)
```
✅ Runs watchers
✅ Monitors Needs_Action folder (NEW!)
✅ Makes autonomous decisions (NEW!)
✅ Auto-processes eligible tasks (NEW!)
✅ Calls MCP servers automatically (NEW!)
✅ Comprehensive audit logging (NEW!)
✅ Posts images to social media (NEW!)
```

---

## 🎯 How It Works

### **Step 1: Watcher Detects Task**
```
File System Watcher → Detects new file
Gmail Watcher → Detects new email
Facebook Watcher → Detects new message
    ↓
Creates task file in /Needs_Action
```

### **Step 2: Orchestrator Reads Task (Every 2 minutes)**
```
Orchestrator checks /Needs_Action folder
Finds: EMAIL_20260325_224841_Hi, please send invoice for $500.md
```

### **Step 3: Autonomous Decision Making**
```python
# Orchestrator analyzes task
Task Type: invoice_request
Amount: $500

# Checks Company Handbook rules
Rule: "Invoices < $1000 auto-approve"

# Decision
$500 < $1000 → AUTO-APPROVE ✅
```

### **Step 4: Automatic Execution**
```
1. Create invoice in Odoo (via MCP)
2. Send email with invoice (via MCP)
3. Log action to /Logs
4. Move task to /Done
```

### **Step 5: Result**
```
✅ Invoice created: INV/20260325224841
✅ Email sent to customer
✅ Action logged
✅ Task completed
⏱️ Total time: 5 seconds (fully autonomous!)
```

---

## 🚀 Quick Start

### **Option 1: Run Gold Tier Orchestrator**

```bash
# Start the autonomous system
python orchestrator_gold.py
```

**What happens:**
- Watchers start monitoring
- Every 2 minutes: Checks Needs_Action folder
- Auto-processes eligible tasks
- Moves tasks to Done or Pending_Approval
- Logs everything

### **Option 2: Test with Sample Task**

```bash
# Create a test invoice request
cat > "AI_Employee_Vault/Needs_Action/TEST_invoice_300.md" << 'EOF'
---
type: email
from: test@example.com
subject: Please send invoice for $300
---

# Invoice Request

Please send me an invoice for $300 for consulting services.

Thank you!
EOF

# Wait 2 minutes (or less)
# Orchestrator will:
# 1. Detect task
# 2. Analyze: $300 < $1000 → auto-approve
# 3. Create invoice (simulated)
# 4. Send email (simulated)
# 5. Move to Done
```

---

## 📊 Decision Rules

### **Auto-Approve (Executed Immediately)**

| Task Type | Condition | Action |
|-----------|-----------|--------|
| Invoice Request | Amount < $1000 | Create invoice + Send email |
| Facebook Notification | Always | Move to Done (informational) |
| Simple Message | No pricing discussion | Send acknowledgment |
| File Upload | Always | Process and move to Done |
| Known Contact Email | In contact list | Send reply |

### **Needs Approval (Moved to Pending_Approval)**

| Task Type | Condition | Reason |
|-----------|-----------|--------|
| Invoice Request | Amount ≥ $1000 | High value transaction |
| Pricing Discussion | Contains pricing keywords | Company policy |
| New Contact Email | Not in contact list | Unknown sender |
| Social Media Post | Always | Brand reputation |
| Payment Request | Always | Financial security |

### **Auto-Done (No Action Needed)**

| Task Type | Reason |
|-----------|--------|
| Facebook Notification | Informational only |
| Test Files | Cleanup |
| Duplicate Tasks | Already processed |

---

## 🎬 Live Demo - What You'll See

### **Terminal Output:**

```
============================================================
🚀 AI EMPLOYEE - GOLD TIER AUTONOMOUS SYSTEM
============================================================

📋 Configuration:
  Vault: E:\Personal AI Employee Hackathon 0\AI_Employee_Vault
  File Watcher: ✅ Enabled
  Gmail Watcher: ✅ Enabled
  Facebook Watcher: ❌ Disabled
  Instagram Watcher: ❌ Disabled

🤖 Autonomous Features:
  ✅ Auto-processes tasks from Needs_Action
  ✅ Makes decisions based on Company Handbook
  ✅ Auto-approves eligible tasks
  ✅ Executes actions via MCP servers
  ✅ Comprehensive audit logging
============================================================

🚀 Starting orchestrator...
Press Ctrl+C to stop

============================================================
🚀 AI EMPLOYEE - GOLD TIER AUTONOMOUS SYSTEM
============================================================

🤖 Autonomous Features:
  ✅ Auto-processes Needs_Action folder
  ✅ Makes decisions based on Company Handbook
  ✅ Auto-approves eligible tasks
  ✅ Calls MCP servers (Odoo + Gmail)
  ✅ Logs all actions
  ✅ Posts to social media with images

============================================================

✅ Starting FileSystemWatcher
👀 Starting approval monitor

🎯 System Status: OPERATIONAL
👀 Monitoring Needs_Action folder every 2 minutes
📋 Monitoring Approved folder every 30 seconds

Press Ctrl+C to stop
============================================================

[2026-03-25 23:00:00] 📋 Found 1 task(s) in Needs_Action
[2026-03-25 23:00:00] 🔍 Processing: TEST_invoice_300.md
[2026-03-25 23:00:00] 📌 Task type: invoice_request
[2026-03-25 23:00:00] ✅ AUTO-APPROVED: TEST_invoice_300.md
[2026-03-25 23:00:01] 💰 Creating invoice...
[2026-03-25 23:00:01] ✅ Invoice created: INV/20260325230001
[2026-03-25 23:00:02] 📧 Sending invoice to test@example.com
[2026-03-25 23:00:02] ✅ Moved to Done: TEST_invoice_300.md (Invoice INV/20260325230001 sent)
```

---

## 🔧 Configuration

### **Enable/Disable Features in .env:**

```bash
# Watchers
ENABLE_FILE_WATCHER=true
ENABLE_GMAIL_WATCHER=true
ENABLE_FACEBOOK_WATCHER=false
ENABLE_INSTAGRAM_WATCHER=false

# Auto-processing (always enabled in Gold Tier)
# Checks Needs_Action every 2 minutes
# Checks Approved every 30 seconds
```

### **Adjust Decision Rules:**

Edit `orchestrator_gold.py`:

```python
rules = {
    'auto_approve_invoice_threshold': 1000,  # Change to 500 or 2000
    'auto_approve_known_contacts': True,     # Set to False to require approval
    'require_approval_payments': True,       # Always True for safety
    'auto_process_notifications': True,      # Auto-process FB notifications
}
```

---

## 📝 Comparison: Original vs Gold Tier

### **Scenario: Invoice Request Email Arrives**

**Original Orchestrator:**
```
1. Gmail Watcher detects email → Creates task in Needs_Action
2. Task sits in Needs_Action (no processing)
3. You manually read task
4. You manually create approval file
5. You manually move to Approved
6. Orchestrator detects approval
7. Executes action
⏱️ Time: 10+ minutes (manual steps)
```

**Gold Tier Orchestrator:**
```
1. Gmail Watcher detects email → Creates task in Needs_Action
2. Orchestrator reads task (2 min later)
3. Analyzes: $500 < $1000 → auto-approve
4. Creates invoice in Odoo
5. Sends email to customer
6. Logs action
7. Moves to Done
⏱️ Time: 2-3 minutes (fully autonomous!)
```

---

## 🎯 Use Cases

### **Use Case 1: Small Invoice Requests**
```
Email: "Please send invoice for $300"
→ AUTO-APPROVED
→ Invoice created and sent
→ No human intervention needed
```

### **Use Case 2: Large Invoice Requests**
```
Email: "Please send invoice for $5000"
→ NEEDS APPROVAL (> $1000)
→ Moved to Pending_Approval
→ You review and approve manually
```

### **Use Case 3: Facebook Notifications**
```
Notification: "Someone is waiting for reply"
→ AUTO-DONE (informational only)
→ Moved to Done
→ No action needed
```

### **Use Case 4: Client Message with Pricing**
```
Message: "How much for logo design?"
→ NEEDS APPROVAL (pricing discussion)
→ Moved to Pending_Approval
→ You craft response manually
```

---

## 🚀 Next Steps

### **1. Test the System**
```bash
python orchestrator_gold.py
```

### **2. Create Test Tasks**
```bash
# Small invoice (auto-approved)
echo "Please send invoice for $200" > "AI_Employee_Vault/Needs_Action/TEST_small_invoice.md"

# Large invoice (needs approval)
echo "Please send invoice for $2000" > "AI_Employee_Vault/Needs_Action/TEST_large_invoice.md"

# Wait 2 minutes and check results
```

### **3. Monitor Logs**
```bash
# Check audit trail
cat "AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json"
```

### **4. Review Results**
```bash
# Check Done folder
ls "AI_Employee_Vault/Done/"

# Check Pending_Approval folder
ls "AI_Employee_Vault/Pending_Approval/"
```

---

## 🎊 You Now Have a Fully Autonomous AI Employee!

**What It Does:**
- ✅ Monitors 24/7
- ✅ Makes intelligent decisions
- ✅ Auto-processes routine tasks
- ✅ Requires approval for sensitive operations
- ✅ Logs everything for audit
- ✅ Posts to social media with images

**Your Role:**
- 📋 Review Pending_Approval folder
- ✅ Approve sensitive operations
- 📊 Review weekly CEO briefings
- 🔧 Adjust rules as needed

---

**Ready to run? Execute:**
```bash
python orchestrator_gold.py
```

🚀 **Your AI Employee is ready to work autonomously!**
