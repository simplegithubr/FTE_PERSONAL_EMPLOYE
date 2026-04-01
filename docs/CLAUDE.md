# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains a Personal AI Employee (Digital FTE) hackathon project that builds an autonomous agent system using Claude Code as the reasoning engine, Obsidian as the knowledge base/dashboard, and various integration components for managing personal and business affairs 24/7.

The system follows a **Perception → Reasoning → Action** architecture with human-in-the-loop (HITL) approval for sensitive operations.

## Core Architecture

### Three-Layer System

1. **Perception Layer (Watchers)**: Lightweight Python scripts that monitor external sources (Gmail, WhatsApp, file system, banking APIs) and create actionable markdown files in the Obsidian vault's `/Needs_Action` folder.

2. **Reasoning Layer (Claude Code)**: Reads tasks from the vault, creates plans, and determines next actions. Uses the vault's `Company_Handbook.md` for decision-making rules and `Business_Goals.md` for context.

3. **Action Layer (MCP Servers)**: Model Context Protocol servers that execute external actions (send emails, browser automation, payments). Sensitive actions require human approval via the `/Pending_Approval` folder.

### Obsidian Vault Structure

```
/Vault/
├── Dashboard.md              # Real-time status summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives and metrics
├── /Needs_Action/           # Tasks detected by Watchers
├── /Plans/                  # Generated action plans
├── /Pending_Approval/       # Actions requiring human review
├── /Approved/               # Human-approved actions
├── /Rejected/               # Rejected actions
├── /Done/                   # Completed tasks
├── /Logs/                   # Audit trail (JSON format)
├── /Accounting/             # Financial data
└── /Briefings/              # Generated CEO briefings
```

## Key Patterns

### Watcher Pattern

All Watchers inherit from `BaseWatcher` and implement:
- `check_for_updates()`: Poll external source for new items
- `create_action_file()`: Write markdown file to `/Needs_Action`
- Continuous loop with configurable check intervals
- Error handling with logging

Watchers should be managed by a process manager (PM2, supervisord) for auto-restart and persistence.

### Human-in-the-Loop (HITL) Pattern

For sensitive actions (payments, emails to new contacts, bulk operations):
1. Claude creates an approval request file in `/Pending_Approval/`
2. File includes action details, parameters, and expiration
3. Human moves file to `/Approved` or `/Rejected`
4. Orchestrator watches `/Approved` and triggers MCP action
5. Result logged to `/Logs/`

### Ralph Wiggum Loop

A Stop hook pattern that keeps Claude iterating on multi-step tasks until completion:
- Orchestrator creates state file with task prompt
- Claude works on task
- On exit attempt, Stop hook checks if task file moved to `/Done`
- If not complete, hook blocks exit and re-injects prompt
- Loop continues until completion or max iterations

Usage: `/ralph-loop "Process all files in /Needs_Action" --completion-promise "TASK_COMPLETE" --max-iterations 10`

## Development Workflow

### Setting Up Watchers

1. Create watcher script inheriting from `BaseWatcher`
2. Implement required methods with proper error handling
3. Test in dry-run mode first (`DRY_RUN=true`)
4. Deploy with process manager: `pm2 start watcher.py --interpreter python3`
5. Verify logs and file creation in `/Needs_Action`

### Creating MCP Servers

Configure in `~/.config/claude-code/mcp.json`:
```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp/index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    }
  ]
}
```

### Testing Autonomous Flows

1. Manually create test file in `/Needs_Action/`
2. Run Claude Code pointed at vault: `claude --cwd /path/to/vault`
3. Verify Claude reads task, creates plan in `/Plans/`
4. Check for approval requests in `/Pending_Approval/`
5. Approve and verify action execution
6. Confirm files moved to `/Done/` and logged

## Security Requirements

- **Never commit credentials**: Use `.env` files (add to `.gitignore`)
- **Dry-run mode**: All action scripts must support `--dry-run` flag
- **Audit logging**: Every action logged to `/Logs/YYYY-MM-DD.json` with timestamp, actor, target, parameters, approval status, result
- **Permission boundaries**: Define auto-approve thresholds in `Company_Handbook.md`
- **Credential rotation**: Monthly rotation schedule for API keys and tokens

## Tiered Deliverables

### Bronze (Foundation)
- Obsidian vault with Dashboard.md and Company_Handbook.md
- One working Watcher (Gmail OR file system)
- Claude Code reading/writing to vault
- Basic folder structure
- All AI functionality as Agent Skills

### Silver (Functional Assistant)
- Two+ Watchers (Gmail + WhatsApp/LinkedIn)
- Automated LinkedIn posting
- Plan.md generation by Claude
- One working MCP server
- HITL approval workflow
- Scheduling via cron/Task Scheduler
- All AI functionality as Agent Skills

### Gold (Autonomous Employee)
- Full cross-domain integration
- Odoo Community accounting integration via MCP
- Facebook/Instagram/Twitter integration
- Multiple MCP servers
- Weekly CEO Briefing generation
- Error recovery and graceful degradation
- Comprehensive audit logging
- Ralph Wiggum loop implementation
- All AI functionality as Agent Skills

### Platinum (Production)
- 24/7 cloud deployment with always-on watchers
- Cloud/Local work-zone specialization
- Vault sync via Git/Syncthing
- Claim-by-move delegation pattern
- Cloud drafts, Local approvals for sensitive actions
- Odoo on cloud VM with HTTPS
- Health monitoring and auto-recovery

## Important Conventions

- **File naming**: Use prefixes for task types: `EMAIL_`, `WHATSAPP_`, `FILE_`, `PAYMENT_`
- **Frontmatter**: All action files use YAML frontmatter with `type`, `status`, `created`, `priority`
- **Completion markers**: Tasks signal completion by moving to `/Done/` or outputting `<promise>TASK_COMPLETE</promise>`
- **Agent Skills**: All AI functionality should be implemented as Agent Skills (see platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

## Error Handling

- **Transient errors** (network timeout, rate limit): Exponential backoff retry
- **Authentication errors**: Alert human, pause operations
- **Logic errors**: Queue for human review
- **Data errors**: Quarantine file and alert
- **System errors**: Watchdog auto-restart

Never retry payments automatically. Always require fresh approval after any payment failure.

## Weekly Business Audit

Scheduled task (Sunday night) that:
1. Reads `Business_Goals.md` for targets and metrics
2. Analyzes `/Done/` folder for completed tasks
3. Reviews bank transactions for revenue and subscriptions
4. Generates CEO Briefing in `/Briefings/` with:
   - Revenue summary (week, MTD, vs target)
   - Completed tasks
   - Bottlenecks (tasks exceeding expected duration)
   - Proactive suggestions (unused subscriptions, upcoming deadlines)

## Resources

- Claude Code Documentation: agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows
- Agent Skills: platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- MCP Introduction: modelcontextprotocol.io/introduction
- Ralph Wiggum Reference: github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
- Odoo JSON-RPC API: odoo.com/documentation/19.0/developer/reference/external_api.html
