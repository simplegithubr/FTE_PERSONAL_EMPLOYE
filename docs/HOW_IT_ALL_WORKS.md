# How Your AI Employee Works - Complete Guide

**Date**: 2026-03-14
**Status**: Facebook ✓ Working | Odoo ✓ Running | Ready for Full Operation

---

## Table of Contents
1. [System Architecture](#system-architecture)
2. [How Each Component Works](#how-each-component-works)
3. [End-to-End Workflows](#end-to-end-workflows)
4. [What to Do Next](#what-to-do-next)
5. [Daily Operations](#daily-operations)
6. [Troubleshooting](#troubleshooting)

---

## System Architecture

Your AI Employee follows a **Perception → Reasoning → Action** pattern:

```
┌─────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER                          │
│  (Watchers monitor external sources and create tasks)       │
├─────────────────────────────────────────────────────────────┤
│  File System → Drop_Folder → Detects new files              │
│  Gmail       → Inbox        → Detects important emails       │
│  Facebook    → Notifications → Detects messages/alerts       │
│  LinkedIn    → (Manual)     → Posts when you create drafts   │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    Creates action files
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     REASONING LAYER                          │
│         (Claude Code reads tasks and decides actions)        │
├─────────────────────────────────────────────────────────────┤
│  1. Reads task from /Needs_Action                            │
│  2. Consults Company_Handbook.md for rules                   │
│  3. Creates plan in /Plans                                   │
│  4. Determines if approval needed                            │
│  5. Creates approval request OR executes directly            │
└─────────────────────────────────────────────────────────────┘
                            ↓
                  Approval needed? → Yes/No
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      ACTION LAYER                            │
│        (MCP Servers execute external actions)                │
├─────────────────────────────────────────────────────────────┤
│  If approval needed:                                         │
│    → Create file in /Pending_Approval                        │
│    → Human reviews and moves to /Approved or /Rejected       │
│    → Orchestrator detects approval                           │
│    → Executes action via MCP server                          │
│                                                              │
│  If auto-approved (per Company_Handbook):                    │
│    → Execute directly via MCP server                         │
│    → Log to /Logs                                            │
│    → Move task to /Done                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## How Each Component Works

### 1. File System Watcher (`filesystem_watcher.py`)

**What it does**: Monitors `Drop_Folder` for new files every 30 seconds

**How it works**:
1. Scans Drop_Folder for files
2. Detects new files (not seen before)
3. Creates action file in `/Needs_Action` with metadata:
   - File name, size, type
   - Detection timestamp
   - File content preview
4. Moves original file to a processed folder (optional)

**Example**:
```bash
# You drop a file
Drop_Folder/invoice_march.pdf

# Watcher creates
Needs_Action/FILE_20260314_103045_invoice_march.md
```

**Use cases**:
- Drop invoices to process
- Drop documents to analyze
- Drop images to categorize
- Drop data files to import

---

### 2. Gmail Watcher (`gmail_watcher.py`)

**What it does**: Monitors Gmail inbox for important unread emails every 2 minutes

**How it works**:
1. Connects to Gmail API via OAuth
2. Searches for: `is:unread is:important`
3. Fetches email metadata (subject, sender, body preview)
4. Creates action file in `/Needs_Action`
5. Marks email as processed (adds label or marks read - configurable)

**Example**:
```bash
# Email arrives: "Invoice Request from Client"
# Watcher creates
Needs_Action/EMAIL_20260314_103045_Invoice_Request_from_Client.md
```

**Use cases**:
- Client requests (invoices, quotes)
- Important notifications
- Action items from emails
- Follow-up reminders

**Setup required**: Follow `GMAIL_SETUP.md` to enable OAuth

---

### 3. Facebook Watcher (`facebook_watcher.py`)

**What it does**: Monitors Facebook notifications and messages every 3 minutes

**How it works**:
1. Opens Facebook in Playwright browser (headless)
2. Loads saved session (no re-login needed)
3. Checks notifications and messages
4. Creates action files for new items
5. Saves session for next run

**Example**:
```bash
# Someone messages you on Facebook
# Watcher creates
Needs_Action/FACEBOOK_MESSAGE_20260314_103045_John_Doe.md
```

**Use cases**:
- Customer inquiries via Facebook
- Business page messages
- Important notifications
- Lead generation from social media

**Status**: ✅ Session exists, ready to use

---

### 4. LinkedIn Poster (`linkedin_poster.py`)

**What it does**: Posts content to LinkedIn with approval workflow

**How it works**:
1. You create a draft post file in `/Pending_Approval`
2. Human reviews and moves to `/Approved`
3. Orchestrator detects approved post
4. Playwright opens LinkedIn and posts
5. Moves to `/Done` with confirmation

**Example**:
```bash
# Create draft
Pending_Approval/LINKEDIN_POST_draft.md

# After approval, orchestrator posts
# Result in
Done/LINKEDIN_POST_20260314_103045.md
```

**Use cases**:
- Business updates
- Product launches
- Thought leadership
- Sales generation

---

### 5. Facebook Poster (`facebook_poster.py`)

**What it does**: Posts content to Facebook with approval workflow

**How it works**: Same as LinkedIn poster but for Facebook

**Use cases**:
- Business page updates
- Product announcements
- Customer engagement
- Marketing campaigns

---

### 6. Odoo Accounting (Docker + MCP)

**What it does**: Manages invoices, payments, and financial reports

**How it works**:
1. Odoo runs in Docker container (always on)
2. MCP server connects to Odoo via JSON-RPC API
3. Claude Code uses MCP tools to:
   - Create invoices
   - Record payments
   - Generate financial reports
   - Manage customers

**Example workflow**:
```bash
# Email arrives: "Please send invoice for $500"
# Gmail Watcher creates task
# Claude reads task
# Claude uses Odoo MCP to create invoice
# Invoice created in Odoo
# Email sent to client with invoice
```

**Access**: http://localhost:8069
**Status**: ✅ Running (Up 2 hours)

---

### 7. CEO Briefing (`ceo_briefing.py`)

**What it does**: Generates weekly business intelligence report every Sunday at 8 PM

**How it works**:
1. Reads all completed tasks from `/Done`
2. Analyzes task types and completion times
3. Connects to Odoo for financial data
4. Identifies bottlenecks (tasks >3 days)
5. Generates proactive suggestions
6. Creates markdown report in `/Briefings`

**Example output**:
```markdown
# CEO Briefing: Week of March 4-11, 2026

## Summary
- 23 tasks completed
- $8,450 revenue
- $1,200 expenses
- 2 bottlenecks identified

## Recommendations
1. Automate invoice follow-ups
2. Review slow-moving tasks
3. Consider hiring for bottleneck areas
```

**Use cases**:
- Weekly business review
- Performance tracking
- Proactive problem identification
- Strategic planning

---

### 8. Ralph Wiggum Loop (`ralph_loop.py`)

**What it does**: Completes multi-step tasks autonomously without human intervention

**How it works**:
1. You start a loop with a task: `python ralph_loop.py start "Process all pending invoices"`
2. Claude works on the task
3. When Claude tries to exit, loop checks if task is complete
4. If not complete, loop re-injects the prompt
5. Claude continues working
6. Loop exits when task signals completion

**Example**:
```bash
# Start loop
python ralph_loop.py start "Create invoices for all clients in March" --promise "ALL_INVOICES_CREATED"

# Claude iterates:
# - Reads client list
# - Creates invoice 1
# - Creates invoice 2
# - ...
# - Creates invoice N
# - Outputs: <promise>ALL_INVOICES_CREATED</promise>
# - Loop exits
```

**Use cases**:
- Batch invoice creation
- Multi-step data processing
- Repetitive task automation
- Complex workflows

---

### 9. Orchestrator (`orchestrator.py`)

**What it does**: Runs all watchers simultaneously and processes approvals

**How it works**:
1. Starts each enabled watcher in a separate thread
2. Monitors `/Approved` folder every 30 seconds
3. When approval detected:
   - Reads approved action
   - Executes via appropriate tool (LinkedIn, Facebook, Email)
   - Moves to `/Done`
   - Logs action
4. Handles graceful shutdown (Ctrl+C)

**Example**:
```bash
# Start orchestrator
python orchestrator.py

# Output:
[2026-03-14 10:30:45] Starting orchestrator...
[2026-03-14 10:30:45] File System Watcher: Started
[2026-03-14 10:30:45] Gmail Watcher: Disabled
[2026-03-14 10:30:45] Facebook Watcher: Disabled
[2026-03-14 10:30:45] Approval monitor: Started
```

---

## End-to-End Workflows

### Workflow 1: Client Invoice Request

```
1. CLIENT SENDS EMAIL
   "Hi, please send me an invoice for $500 for March consulting"

2. GMAIL WATCHER (2 min later)
   → Detects email
   → Creates: Needs_Action/EMAIL_20260314_103045_Invoice_Request.md

3. YOU (or Claude Code)
   → Read task in Obsidian
   → See: Client wants invoice for $500

4. CLAUDE CODE (via you or automation)
   → Reads Company_Handbook: "Invoices <$1000 auto-approved"
   → Uses Odoo MCP: create_invoice(client="John Doe", amount=500)
   → Invoice created in Odoo
   → Uses Email MCP: send_email(to=client, subject="Invoice", attachment=invoice_pdf)
   → Moves task to /Done
   → Logs action to /Logs

5. CLIENT RECEIVES
   → Invoice email with PDF attachment
   → Can pay via Odoo portal

6. WEEKLY BRIEFING
   → Sunday 8 PM: CEO briefing includes this invoice
   → Shows: "$500 invoice created and sent"
```

**Time**: 2-5 minutes from email to invoice sent (mostly automated)

---

### Workflow 2: Social Media Post

```
1. YOU CREATE DRAFT
   → Write post in: Pending_Approval/LINKEDIN_POST_product_launch.md
   → Content: "Excited to announce our new product! 🚀"

2. YOU REVIEW
   → Open file in Obsidian
   → Check content, links, hashtags
   → Move to: Approved/LINKEDIN_POST_product_launch.md

3. ORCHESTRATOR (30 sec later)
   → Detects approved post
   → Calls linkedin_poster.py
   → Playwright opens LinkedIn
   → Posts content
   → Takes screenshot (proof)
   → Moves to: Done/LINKEDIN_POST_20260314_103045.md
   → Logs action

4. POST IS LIVE
   → Visible on your LinkedIn profile
   → Screenshot saved for records
```

**Time**: 30 seconds from approval to live post

---

### Workflow 3: File Processing

```
1. YOU DROP FILE
   → Drop: Drop_Folder/client_data_march.csv

2. FILE SYSTEM WATCHER (30 sec later)
   → Detects new file
   → Creates: Needs_Action/FILE_20260314_103045_client_data_march.md
   → Includes: file size, type, preview

3. CLAUDE CODE (via you)
   → Reads task
   → Analyzes CSV structure
   → Creates plan: "Import to Odoo as customers"
   → Saves: Plans/PLAN_import_client_data.md

4. YOU APPROVE
   → Review plan
   → Create approval: Pending_Approval/IMPORT_client_data.md
   → Move to: Approved/

5. CLAUDE EXECUTES
   → Reads CSV
   → For each row: create customer in Odoo via MCP
   → Logs each import
   → Moves to: Done/

6. RESULT
   → All clients imported to Odoo
   → Ready for invoicing
```

**Time**: 1-2 minutes per 100 records

---

### Workflow 4: Autonomous Batch Processing

```
1. YOU START RALPH LOOP
   → Command: python ralph_loop.py start "Send invoices to all March clients" --promise "INVOICES_SENT"

2. CLAUDE ITERATES
   Iteration 1:
   → Reads client list from Odoo
   → Finds 10 clients needing invoices

   Iteration 2:
   → Creates invoice for Client 1
   → Logs action

   Iteration 3:
   → Creates invoice for Client 2
   → Logs action

   ... (continues for all 10 clients)

   Iteration 11:
   → All invoices created
   → Outputs: <promise>INVOICES_SENT</promise>
   → Loop exits

3. RESULT
   → 10 invoices created in Odoo
   → 10 emails sent to clients
   → All logged to /Logs
   → Task moved to /Done
```

**Time**: 2-3 minutes for 10 invoices (fully autonomous)

---

## What to Do Next

### Step 1: Enable Watchers (5 minutes)

Edit `.env` file:

```bash
# Enable the watchers you want to use
ENABLE_FILE_WATCHER=true        # Always safe to enable
ENABLE_GMAIL_WATCHER=true       # If Gmail OAuth is set up
ENABLE_FACEBOOK_WATCHER=true    # If Facebook session exists
ENABLE_LINKEDIN_POSTER=false    # Enable when you want to post
```

### Step 2: Test File System Watcher (2 minutes)

```bash
# Start orchestrator
python orchestrator.py

# In another terminal, drop a test file
echo "Test document" > "AI_Employee_Vault/Drop_Folder/test.txt"

# Wait 30 seconds, check Needs_Action folder
ls AI_Employee_Vault/Needs_Action/

# You should see: FILE_20260314_XXXXXX_test.md
```

### Step 3: Test Facebook Watcher (5 minutes)

```bash
# Make sure Facebook watcher is enabled in .env
ENABLE_FACEBOOK_WATCHER=true

# Start orchestrator
python orchestrator.py

# Send yourself a Facebook message from another account
# Wait 3 minutes
# Check Needs_Action folder for FACEBOOK_MESSAGE_*.md
```

### Step 4: Set Up Odoo Database (10 minutes)

```bash
# 1. Open Odoo in browser
http://localhost:8069

# 2. Create database
Database Name: ai_employee_db
Email: sagarkshaikh@gmail.com
Password: 1234
Country: India (or your country)
Demo data: No

# 3. Install Accounting module
Apps → Search "Accounting" → Install

# 4. Configure company
Settings → General Settings → Company
Fill in your business details

# 5. Test MCP connection
# In Claude Code, try:
# "Create a test invoice in Odoo for $100"
```

### Step 5: Test LinkedIn Posting (5 minutes)

```bash
# 1. Create draft post
# Create file: Pending_Approval/LINKEDIN_POST_test.md

---
type: linkedin_post
status: pending
created: 2026-03-14T10:30:00
---

# LinkedIn Post Draft

Testing my AI Employee's LinkedIn posting capability! 🤖

#AI #Automation #PersonalAI

# 2. Review and approve
# Move file to: Approved/LINKEDIN_POST_test.md

# 3. Wait for orchestrator to post (30 seconds)
# Check Done/ folder for confirmation
```

### Step 6: Generate First CEO Briefing (2 minutes)

```bash
# Run manually (don't wait for Sunday)
python ceo_briefing.py

# Check output
cat "AI_Employee_Vault/Briefings/CEO_BRIEFING_*.md"

# Review insights and recommendations
```

### Step 7: Test Ralph Loop (5 minutes)

```bash
# Simple test task
python ralph_loop.py start "Count all files in Needs_Action and report the number" --promise "COUNT_COMPLETE" --max-iterations 5

# Watch Claude work autonomously
# Loop will exit when task completes
```

### Step 8: Set Up Automated Scheduling (10 minutes)

```powershell
# Windows - Run as Administrator
.\setup_scheduler.ps1

# This creates:
# - Task: AI_Employee_Orchestrator (runs at startup)
# - Task: AI_Employee_CEO_Briefing (runs Sunday 8 PM)

# Verify tasks created
Get-ScheduledTask | Where-Object {$_.TaskName -like "AI_Employee*"}
```

---

## Daily Operations

### Morning Routine (5 minutes)

1. **Check Dashboard**
   - Open: `AI_Employee_Vault/Dashboard.md`
   - Review: Pending tasks, recent activity

2. **Review Needs_Action**
   - Open: `AI_Employee_Vault/Needs_Action/`
   - Process urgent items first

3. **Check Pending Approvals**
   - Open: `AI_Employee_Vault/Pending_Approval/`
   - Review and approve/reject

4. **Start Orchestrator** (if not auto-started)
   ```bash
   python orchestrator.py
   ```

### Throughout the Day

- **Watchers run automatically** (if orchestrator is running)
- **New tasks appear in Needs_Action** (check every few hours)
- **Approve sensitive actions** (check Pending_Approval)
- **Drop files to process** (use Drop_Folder)

### Evening Routine (5 minutes)

1. **Review Done folder**
   - See what was accomplished today

2. **Check Logs**
   - Review: `AI_Employee_Vault/Logs/YYYY-MM-DD.json`
   - Verify all actions logged correctly

3. **Plan tomorrow**
   - Create draft posts for next day
   - Queue tasks in Needs_Action

### Weekly Routine (Sunday evening)

1. **CEO Briefing auto-generates** (8 PM)
2. **Review briefing** (Monday morning)
3. **Act on recommendations**
4. **Adjust Company_Handbook** if needed

---

## Troubleshooting

### Orchestrator won't start

```bash
# Check Python dependencies
pip install -r requirements.txt

# Check .env file exists
ls .env

# Run with verbose output
python orchestrator.py
```

### Facebook watcher fails

```bash
# Re-authenticate
python facebook_watcher.py

# Follow login prompts
# Session will be saved for future runs
```

### Odoo not accessible

```bash
# Check containers
docker-compose ps

# Restart if needed
docker-compose restart

# Check logs
docker logs odoo_app --tail 50
```

### Gmail watcher fails

```bash
# Re-run OAuth flow
python gmail_watcher.py

# Follow browser authentication
# Token will be saved to token.json
```

### MCP server not working

```bash
# Check Node.js installed
node --version

# Install dependencies
cd mcp_servers/email_mcp
npm install

cd ../odoo_mcp
npm install
```

---

## Summary: Your AI Employee is Ready

You now have a **fully autonomous digital employee** that:

✅ **Monitors** 5 sources (files, email, Facebook, LinkedIn, manual)
✅ **Reasons** using Claude Code + Company Handbook
✅ **Acts** via 2 MCP servers (Email, Odoo)
✅ **Reports** weekly business intelligence
✅ **Automates** multi-step tasks autonomously
✅ **Logs** everything for audit trail
✅ **Requires approval** for sensitive actions

**Next steps**:
1. Enable watchers in `.env`
2. Test each component
3. Set up automated scheduling
4. Start using it daily!

**Questions?** Check the setup guides:
- `GMAIL_SETUP.md`
- `LINKEDIN_SETUP.md`
- `FACEBOOK_SETUP.md`
- `ODOO_SETUP.md`
- `SCHEDULING.md`

---

*Last Updated: 2026-03-14*
*Your AI Employee is ready to work 24/7!* 🚀
