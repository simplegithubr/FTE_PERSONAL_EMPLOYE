---
created: 2026-03-17
type: vault_guide
---

# Obsidian Vault Structure Guide

This vault is the central hub for the AI Employee system. All watchers, Claude Code, and MCP servers interact with this vault.

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time system status
├── Company_Handbook.md       # Rules and decision-making guidelines
├── Business_Goals.md         # Objectives, KPIs, and targets
│
├── Needs_Action/            # 📥 Tasks detected by Watchers
│   ├── EMAIL_*.md           # Gmail watcher creates these
│   ├── FILE_*.md            # File system watcher creates these
│   ├── WHATSAPP_*.md        # WhatsApp watcher creates these
│   └── PAYMENT_*.md         # Banking API creates these
│
├── Plans/                   # 📋 Action plans created by Claude
│   └── PLAN_*.md            # Generated execution plans
│
├── Pending_Approval/        # ⏳ Actions requiring human review
│   ├── FACEBOOK_POST_*.md   # Social media drafts
│   ├── EMAIL_DRAFT_*.md     # Email drafts to new contacts
│   └── PAYMENT_*.md         # Payment requests
│
├── Approved/                # ✅ Human-approved actions
│   └── (Files moved here by human)
│
├── Rejected/                # ❌ Rejected actions
│   └── (Files moved here by human)
│
├── Done/                    # ✓ Completed tasks
│   └── (Files moved here after completion)
│
├── Logs/                    # 📊 Audit trail
│   └── YYYY-MM-DD.json      # Daily activity logs
│
├── Accounting/              # 💰 Financial data
│   ├── Rates.md             # Service pricing
│   ├── Transactions_*.md    # Monthly transaction logs
│   └── Invoices/            # Generated invoices
│
├── Briefings/               # 📈 CEO Briefings
│   └── CEO_BRIEFING_*.md    # Weekly business reports
│
├── Drop_Folder/             # 📂 File system watcher monitors this
│   └── (Drop files here for processing)
│
└── Screenshots/             # 📸 Browser automation screenshots
    └── (Playwright saves screenshots here)
```

## File Naming Conventions

### Task Files (in Needs_Action/)
- **Format**: `{TYPE}_{TIMESTAMP}_{DESCRIPTION}.md`
- **Examples**:
  - `EMAIL_20260317_123456_client_inquiry.md`
  - `FILE_20260317_140530_invoice_draft.md`
  - `WHATSAPP_20260317_151200_urgent_request.md`

### Approval Files (in Pending_Approval/)
- **Format**: `{ACTION_TYPE}_{DESCRIPTION}.md`
- **Examples**:
  - `FACEBOOK_POST_product_launch.md`
  - `EMAIL_DRAFT_new_client_proposal.md`
  - `PAYMENT_vendor_invoice_500.md`

### Log Files (in Logs/)
- **Format**: `YYYY-MM-DD.json`
- **Example**: `2026-03-17.json`

## YAML Frontmatter

All task files use YAML frontmatter for metadata:

```yaml
---
type: email | file | whatsapp | payment | social_post
status: pending | in_progress | approved | rejected | completed
created: 2026-03-17T14:30:00
priority: urgent | high | medium | low
source: gmail_watcher | filesystem_watcher | etc
---
```

## Workflow

### 1. Perception (Watchers)
Watchers monitor external sources and create task files in `/Needs_Action/`

### 2. Reasoning (Claude Code)
Claude reads tasks, consults `Company_Handbook.md` and `Business_Goals.md`, creates plans

### 3. Approval (Human-in-the-Loop)
For sensitive actions, Claude creates approval request in `/Pending_Approval/`
Human moves file to `/Approved/` or `/Rejected/`

### 4. Action (MCP Servers)
Orchestrator watches `/Approved/` and triggers MCP servers to execute actions

### 5. Completion
Task file moved to `/Done/`, action logged to `/Logs/`

## Key Files

### Dashboard.md
- Real-time system status
- Active watchers and components
- Recent activity
- Quick stats
- Alerts

### Company_Handbook.md
- Rules of engagement
- Auto-approve thresholds
- Communication guidelines
- Financial rules
- Error handling procedures

### Business_Goals.md
- Revenue targets
- KPIs and metrics
- Active projects
- Monthly expenses
- Strategic priorities

## Usage Examples

### Example 1: Email Response
1. Gmail Watcher detects important email
2. Creates `EMAIL_20260317_143000_client_question.md` in `/Needs_Action/`
3. Claude reads email, checks if sender is known contact
4. If known: drafts reply, sends via Email MCP
5. If new: creates draft in `/Pending_Approval/`
6. Human approves → moves to `/Approved/`
7. Orchestrator sends email via MCP
8. Task moved to `/Done/`, logged

### Example 2: Social Media Post
1. Human or scheduler triggers post request
2. Claude drafts post content
3. Creates `FACEBOOK_POST_announcement.md` in `/Pending_Approval/`
4. Human reviews and moves to `/Approved/`
5. Orchestrator calls `facebook-poster` skill
6. Playwright posts to Facebook
7. Screenshot saved to `/Screenshots/`
8. Task moved to `/Done/`, logged

### Example 3: Invoice Generation
1. Project milestone completed
2. Claude reads `/Accounting/Rates.md`
3. Generates invoice based on rates
4. Creates approval request in `/Pending_Approval/`
5. Human approves
6. Odoo MCP creates invoice
7. Invoice PDF saved to `/Accounting/Invoices/`
8. Transaction logged to `/Accounting/Transactions_*.md`

## Automation Rules

### Auto-Approve (No human review needed)
- Email replies to known contacts
- File organization tasks
- Data backups
- Report generation
- Social media post scheduling (not immediate posting)

### Require Approval
- Emails to new contacts
- Immediate social media posts
- All payments
- File deletions
- System configuration changes
- Bulk operations

## Maintenance

### Daily
- Check `/Needs_Action/` for pending tasks
- Review `/Pending_Approval/` for items needing approval
- Monitor Dashboard.md for alerts

### Weekly
- Review CEO Briefing (generated Sunday 8 PM)
- Archive completed tasks from `/Done/`
- Check `/Logs/` for errors or anomalies

### Monthly
- Update `Business_Goals.md` with new targets
- Review and update `Accounting/Rates.md` if needed
- Archive old transaction logs
- Clean up `/Screenshots/` folder

## Troubleshooting

### Task not being processed
1. Check if file is in correct folder (`/Needs_Action/`)
2. Verify YAML frontmatter is valid
3. Check Dashboard.md for system status
4. Review `/Logs/` for errors

### Approval not triggering action
1. Ensure file moved to `/Approved/` (not copied)
2. Check if Orchestrator is running
3. Verify MCP server is configured
4. Check `/Logs/` for execution errors

### Watcher not detecting items
1. Check watcher is running (Task Scheduler / PM2)
2. Verify credentials in `.env` file
3. Check watcher logs for errors
4. Test with manual trigger

---

*This guide is for both humans and AI Employee to understand vault structure*
