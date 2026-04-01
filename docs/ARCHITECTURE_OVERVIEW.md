# Personal AI Employee - Gold Tier Architecture

## System Overview

This is a **Perception → Reasoning → Action** autonomous agent system that manages personal and business affairs 24/7.

```
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL SOURCES                          │
│  Gmail │ Facebook │ Instagram │ Twitter │ File System       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              PERCEPTION LAYER (Watchers)                     │
│  - Monitor external sources every 2-5 minutes                │
│  - Create markdown files in /Needs_Action                    │
│  - Deduplication to prevent reprocessing                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│         REASONING LAYER (Orchestrator + Skills)              │
│                                                               │
│  Orchestrator (orchestrator_gold.py):                        │
│  - Reads /Needs_Action every 2 minutes                       │
│  - Classifies tasks using Classification Skill               │
│  - Makes decisions based on Company_Handbook.md              │
│  - Auto-approves eligible tasks                              │
│  - Creates approval requests for sensitive actions           │
│                                                               │
│  Skills System (skills/*.py):                                │
│  - Classification: Prioritize tasks                          │
│  - Invoice: Create Odoo invoices                             │
│  - Reply: Generate reply suggestions                         │
│  - SocialPost: Create social media posts                     │
│  - Summary: Generate summaries                               │
│  - CEOBriefing: Weekly business reports                      │
│  - ImageGeneration: AI-generated images                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              ACTION LAYER (MCP Servers + Posters)            │
│                                                               │
│  MCP Servers:                                                │
│  - Odoo MCP: Invoice creation, customer management           │
│  - Email MCP: Send emails (planned)                          │
│                                                               │
│  Automation Scripts:                                         │
│  - facebook_poster.py: Post to Facebook with images          │
│  - instagram_poster.py: Post to Instagram with images        │
│  - linkedin_poster.py: Post to LinkedIn                      │
│  - twitter_poster.py: Post to Twitter (needs completion)     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              HUMAN-IN-THE-LOOP (HITL)                        │
│                                                               │
│  /Pending_Approval: Actions requiring human review           │
│  /Approved: Human-approved actions ready for execution       │
│  /Rejected: Rejected actions                                 │
│  /Done: Completed tasks                                      │
└─────────────────────────────────────────────────────────────┘
```

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time status (planned)
├── Company_Handbook.md       # Decision rules (needs creation)
├── Business_Goals.md         # Objectives (needs creation)
├── Needs_Action/            # Tasks detected by watchers
├── Plans/                   # Generated action plans
├── Pending_Approval/        # Actions requiring human review
├── Approved/                # Human-approved actions
├── Rejected/                # Rejected actions
├── Done/                    # Completed tasks
├── Logs/                    # Audit trail (JSON format)
├── Accounting/              # Financial data (Odoo integration)
├── Briefings/               # CEO briefings
└── Images/                  # Generated images for posts
```

## Decision Flow

### 1. Task Classification

```python
# orchestrator_gold.py: _determine_task_type()

FACEBOOK_NOTIF_* → notification (auto-done)
FACEBOOK_MSG_*   → facebook_message (needs decision)
INSTAGRAM_MSG_*  → instagram_message (needs decision)
EMAIL_*invoice*  → invoice_request (check amount)
EMAIL_*          → email (check known contact)
```

### 2. Decision Rules (Company Handbook)

```python
# orchestrator_gold.py: _make_decision()

Notifications:
  → auto_done (informational only)

Invoice Requests:
  amount < $1000 → auto_approve
  amount >= $1000 → needs_approval

Facebook/Instagram Messages:
  spam/promotional → auto_done (ignore)
  simple greeting → auto_approve (auto-reply)
  pricing discussion → needs_approval
  complaint → needs_approval
  business inquiry → needs_approval

Social Media Posts:
  → always needs_approval

Emails:
  known contact → auto_approve
  new contact → needs_approval
```

### 3. Execution Paths

```
AUTO-APPROVE:
  Task → Execute via Skill → Log → Move to /Done

NEEDS APPROVAL:
  Task → Create approval file in /Pending_Approval
       → Human reviews and moves to /Approved
       → Orchestrator detects and executes
       → Log → Move to /Done

AUTO-DONE:
  Task → Log → Move to /Done (no action needed)
```

## Key Components

### Watchers (Perception)

**facebook_watcher.py**
- Monitors notifications and messages every 3 minutes
- Uses Playwright for browser automation
- Persistent session to avoid re-login
- Creates FACEBOOK_MSG_* and FACEBOOK_NOTIF_* files
- Deduplication via processed_notifications set

**instagram_watcher.py**
- Monitors DMs every 3 minutes
- Intelligent priority classification
- Auto-replies to low-priority messages (greetings)
- Creates approval requests for high-priority (business inquiries)
- Daily reply limit (10/day) to prevent spam

**gmail_watcher.py** (via skill)
- Monitors inbox for important emails
- Creates EMAIL_* files
- Filters by importance

**filesystem_watcher.py**
- Monitors drop folder for new files
- Creates FILE_* action files

**twitter_watcher.py** (needs completion)
- Basic structure exists
- Needs integration testing

### Skills (Reasoning)

**Classification Skill**
- Analyzes content for priority (high/medium/low)
- Determines task type (invoice/reply/social_post/email)
- Suggests appropriate action

**Invoice Skill**
- Creates draft invoices in Odoo
- Generates invoice approval requests
- Includes customer email and amount

**Reply Skill**
- Generates multiple reply options (professional/friendly/custom)
- Platform-aware (Facebook/Instagram/Email)
- Context-aware based on message content

**Social Post Skill**
- Creates social media posts
- Integrates with Image Generation Skill
- Supports Facebook, Instagram, both
- Creates approval requests with image preview

**CEO Briefing Skill**
- Scheduled weekly (Sunday 8 PM)
- Analyzes completed tasks
- Reviews Odoo financial data
- Generates proactive suggestions

### Orchestrator (Coordination)

**orchestrator_gold.py**
- Main autonomous loop
- Processes /Needs_Action every 2 minutes
- Monitors /Approved every 30 seconds
- Makes decisions based on Company Handbook
- Executes actions via Skills and MCP servers
- Comprehensive audit logging

### MCP Servers (External Actions)

**odoo_mcp_server.py**
- Connects to Odoo via JSON-RPC
- Creates customers (res.partner)
- Creates invoices (account.move)
- Posts invoices (action_post)
- Retrieves financial data

## Autonomous Features

### Auto-Approval Rules

1. **Invoices < $1000**: Automatically create in Odoo and send
2. **Simple Greetings**: Auto-reply with acknowledgment
3. **Notifications**: Auto-mark as done (informational only)
4. **Known Contacts**: Auto-process emails from known domains

### Approval Required

1. **Invoices >= $1000**: Human review before posting
2. **Pricing Discussions**: Human review before replying
3. **Complaints**: Human review before responding
4. **New Contacts**: Human review before replying
5. **Social Media Posts**: Always require approval
6. **Business Inquiries**: Human review for context

### Intelligent Classification

**Instagram Message Priority:**
- **Ignore**: Spam, promotional, UI elements
- **Low (Auto-reply)**: Simple greetings, short messages
- **High (Approval)**: Business inquiries, pricing, questions, contact info

## Data Flow Example

### Scenario: Client Requests Invoice via Email

```
1. Gmail Watcher
   └─> Creates: EMAIL_20260327_120000_client@example.com.md
       Location: /Needs_Action

2. Orchestrator (every 2 min)
   └─> Reads file
   └─> Classifies: invoice_request
   └─> Extracts: amount=$500, email=client@example.com
   └─> Decision: auto_approve (< $1000)

3. Invoice Skill
   └─> Connects to Odoo
   └─> Creates customer (if not exists)
   └─> Creates draft invoice
   └─> Posts invoice → gets invoice number

4. Email Reply (planned)
   └─> Generates reply with invoice details
   └─> Sends via Email MCP

5. Cleanup
   └─> Logs action to /Logs/2026-03-27.json
   └─> Moves file to /Done
```

## Security & Audit

### Audit Logging

Every action logged to `/Logs/YYYY-MM-DD.json`:
```json
{
  "timestamp": "2026-03-27T12:00:00",
  "action_type": "invoice_created",
  "details": {
    "invoice_number": "INV/20260327120000",
    "customer_email": "client@example.com",
    "amount": 500,
    "odoo_id": 123
  },
  "actor": "AI_Employee_Autonomous"
}
```

### Permission Boundaries

Defined in Company_Handbook.md:
- Auto-approve threshold: $1000
- Daily reply limit: 10 messages
- Auto-reply only for low-priority
- All payments require approval

### Credential Management

- Stored in `.env` file (not committed)
- Odoo credentials
- Social media credentials
- Email credentials
- API keys

## Ralph Wiggum Loop

Multi-step task execution with iteration:

```python
# Usage
orchestrator.execute_multi_step_task(
    task_file=Path("MULTI_STEP_TASK.md"),
    content=task_content,
    max_iterations=10
)

# Continues until:
# 1. Task outputs <promise>TASK_COMPLETE</promise>
# 2. Max iterations reached
# 3. Error occurs
```

## Deployment

### Local Development
- Watchers run as separate Python processes
- Orchestrator runs continuously
- Browser automation visible (headless=False)

### Production (Platinum Tier)
- Watchers managed by PM2/supervisord
- Cloud deployment with always-on watchers
- Vault sync via Git/Syncthing
- Health monitoring and auto-recovery

## Performance

- **Watcher Check Interval**: 2-5 minutes
- **Orchestrator Processing**: Every 2 minutes
- **Approval Monitoring**: Every 30 seconds
- **CEO Briefing**: Weekly (Sunday 8 PM)
- **Daily Reply Limit**: 10 auto-replies per platform

## Error Handling

- **Transient Errors**: Exponential backoff retry
- **Authentication Errors**: Alert human, pause operations
- **Logic Errors**: Queue for human review
- **Data Errors**: Quarantine file and alert
- **System Errors**: Watchdog auto-restart

## Current Status

### ✅ Completed
- Facebook Watcher with message detection
- Instagram Watcher with auto-reply
- Skills system (8 skills)
- Orchestrator with autonomous decision-making
- Odoo integration
- Social media posting with images
- Audit logging
- HITL approval workflow

### 🚧 In Progress
- Twitter integration (watcher exists, needs testing)
- Email MCP server (planned)
- Company Handbook creation
- Dashboard.md generation

### 📋 Planned
- 24/7 cloud deployment
- Health monitoring
- Vault synchronization
- Claim-by-move delegation
- Advanced error recovery
