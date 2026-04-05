# Platinum Tier Architecture Guide

## Overview

The Platinum Tier implements a **Cloud + Local** dual-agent architecture where:
- **Cloud Agent** runs 24/7 on Oracle Cloud (draft-only operations)
- **Local Agent** runs on your laptop (approval processing & final actions)
- Both agents coordinate via Git-synced Obsidian vault

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    ORACLE CLOUD (24/7)                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Cloud Agent (cloud_agent.py)                        │  │
│  │  ════════════════════════════════════════════════    │  │
│  │  ✅ Monitor Gmail                                    │  │
│  │  ✅ Draft email replies                              │  │
│  │  ✅ Draft social posts                               │  │
│  │  ✅ Draft Odoo invoices                              │  │
│  │  ❌ Cannot send/post/execute                         │  │
│  │                                                       │  │
│  │  Writes to: /Pending_Approval/<domain>/             │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Odoo (Docker)                                       │  │
│  │  ✅ HTTPS (Nginx + Let's Encrypt)                   │  │
│  │  ✅ Automated backups                                │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Health Monitor (health_monitor.py --mode cloud)     │  │
│  │  ✅ Auto-restart services                            │  │
│  │  ✅ Alert on failures                                │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            ↕
                    Git Sync (Every 5 min)
                            ↕
┌─────────────────────────────────────────────────────────────┐
│                  YOUR LAPTOP (On-Demand)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Local Agent (local_agent.py)                        │  │
│  │  ════════════════════════════════════════════════    │  │
│  │  ✅ Process approvals                                │  │
│  │  ✅ Send emails (after approval)                     │  │
│  │  ✅ Post to social (after approval)                  │  │
│  │  ✅ Execute payments (after approval)                │  │
│  │  ✅ Access WhatsApp (local only)                     │  │
│  │  ✅ Post Odoo invoices (after approval)              │  │
│  │                                                       │  │
│  │  Reads from: /Approved/                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Health Monitor (health_monitor.py --mode local)     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Work-Zone Specialization

### Cloud Agent Responsibilities
- **Email Domain**: Monitor Gmail, draft replies
- **Social Domain**: Draft LinkedIn/Facebook/Instagram posts
- **Accounting Domain**: Draft Odoo invoices
- **General Domain**: Create execution plans

### Local Agent Responsibilities
- **Approval Processing**: Monitor /Approved folder
- **Final Actions**: Send emails, post social, execute payments
- **WhatsApp**: Handle WhatsApp (session stays local)
- **Banking**: Execute payments (credentials stay local)

## Folder Structure

```
AI_Employee_Vault/
├── Needs_Action/
│   ├── email/          # Email tasks
│   ├── social/         # Social media tasks
│   ├── accounting/     # Accounting tasks
│   └── general/        # General tasks
├── In_Progress/
│   ├── cloud_agent/    # Tasks claimed by cloud
│   └── local_agent/    # Tasks claimed by local
├── Pending_Approval/
│   ├── email/          # Email drafts awaiting approval
│   ├── social/         # Social drafts awaiting approval
│   ├── accounting/     # Invoice drafts awaiting approval
│   └── general/        # General approvals
├── Approved/           # User-approved actions
├── Rejected/           # User-rejected actions
├── Done/               # Completed tasks
├── Updates/            # Cloud → Local signals
└── Logs/               # Audit trail
```

## Claim-by-Move Pattern

Prevents double-work between agents:

```python
# Agent tries to claim task
source = vault / "Needs_Action" / "email" / "task.md"
dest = vault / "In_Progress" / "cloud_agent" / "task.md"

try:
    shutil.move(source, dest)  # Atomic operation
    # Success! This agent owns the task
except FileNotFoundError:
    # Another agent already claimed it
    pass
```

## Security Model

### Secrets Isolation

**Cloud (.env.cloud)**
```bash
✅ Gmail OAuth tokens (revocable)
✅ Odoo credentials (read-only)
✅ API endpoints
❌ NO session data
❌ NO passwords
❌ NO banking credentials
```

**Local (.env.local)**
```bash
✅ All cloud secrets
✅ Session paths (LinkedIn, Facebook, Instagram)
✅ Passwords
✅ Banking credentials
✅ Payment tokens
✅ WhatsApp session
```

### Git Sync Rules

**Synced:**
- Vault markdown files (tasks, plans, approvals)
- .env.cloud (safe)
- Code files

**Never Synced:**
- .env.local
- Session folders
- Token files
- Credentials

## Workflow Example

### Email Arrives While Local is Offline

1. **Cloud Agent** (running 24/7):
   - Gmail watcher detects new email
   - Creates task in /Needs_Action/email/
   - Cloud agent claims task (moves to /In_Progress/cloud_agent/)
   - Drafts reply
   - Writes to /Pending_Approval/email/DRAFT_xxx.md
   - Git push

2. **Local Agent** (when laptop turns on):
   - Git pull
   - User sees draft in /Pending_Approval/email/
   - User reviews draft
   - User moves to /Approved/
   - Git push

3. **Local Agent** (detects approval):
   - Claims approval (moves to /In_Progress/local_agent/)
   - Sends email via Email MCP
   - Logs action to /Logs/
   - Moves to /Done/
   - Git push

4. **Cloud Agent** (sees completion):
   - Git pull
   - Sees task in /Done/
   - Updates monitoring

## Running the Agents

### On Oracle Cloud

```bash
# Start cloud agent
python3 cloud_agent.py &

# Start health monitor
python3 health_monitor.py --mode cloud --interval 60 &

# Start vault sync
bash sync_vault.sh &
```

### On Your Laptop

```bash
# Start local agent
python local_agent.py &

# Start health monitor
python health_monitor.py --mode local --interval 30 &

# Sync vault (manual or scheduled)
git pull
# ... review approvals ...
git push
```

## Monitoring & Health

### Health Monitor Features
- Auto-restart failed services
- Alert on repeated failures
- Log uptime statistics
- Track restart counts

### Logs
- **cloud_agent.log**: Cloud agent activity
- **local_agent.log**: Local agent activity
- **health_monitor.log**: Health check results
- **/Logs/*.json**: Audit trail (all actions)

## Deployment Checklist

### Cloud Setup
- [ ] Oracle Cloud account created
- [ ] VM provisioned (4 cores, 24GB RAM)
- [ ] Project deployed
- [ ] .env.cloud configured
- [ ] cloud_agent.py running as service
- [ ] health_monitor.py running
- [ ] Vault sync running (cron)
- [ ] Odoo deployed with HTTPS
- [ ] Firewall configured

### Local Setup
- [ ] .env.local configured (with sensitive secrets)
- [ ] local_agent.py ready to run
- [ ] health_monitor.py configured
- [ ] Git sync scripts created
- [ ] Desktop shortcuts created

### Testing
- [ ] Cloud agent can draft (not send)
- [ ] Local agent can send (after approval)
- [ ] Claim-by-move prevents double-work
- [ ] Git sync working both ways
- [ ] Health monitor auto-restarts services
- [ ] Platinum demo workflow passes

## Troubleshooting

### Cloud Agent Not Drafting
```bash
# Check logs
tail -f cloud_agent.log

# Check permissions
grep "ALLOW_" .env.cloud
# Should all be false

# Restart
pkill -f cloud_agent.py
python3 cloud_agent.py &
```

### Local Agent Not Sending
```bash
# Check logs
tail -f local_agent.log

# Check permissions
grep "ALLOW_" .env.local
# Should all be true

# Check /Approved folder
ls -la AI_Employee_Vault/Approved/
```

### Git Sync Issues
```bash
# Check sync log
tail -f sync.log

# Manual sync
cd AI_Employee_Vault
git pull
git add .
git commit -m "Manual sync"
git push
```

## Performance Metrics

### Expected Performance
- **Cloud Agent**: Process task in <5 seconds
- **Local Agent**: Execute action in <10 seconds
- **Git Sync**: Every 5 minutes
- **Health Check**: Every 60 seconds (cloud), 30 seconds (local)

### Resource Usage
- **Cloud Agent**: ~100MB RAM, <5% CPU
- **Local Agent**: ~100MB RAM, <5% CPU
- **Health Monitor**: ~50MB RAM, <1% CPU
- **Odoo**: ~500MB RAM, 10-20% CPU

## Next Steps

1. Deploy to Oracle Cloud (see ORACLE_DEPLOYMENT_GUIDE.md)
2. Test Platinum demo workflow
3. Monitor for 1 week
4. Optimize based on logs
5. Add more integrations as needed
