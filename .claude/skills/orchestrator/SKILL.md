---
name: orchestrator
description: |
  Multi-watcher orchestration system that manages all watchers (Gmail, LinkedIn, File System) and
  monitors approval workflows. Use when you need to run multiple watchers simultaneously with
  centralized management. Handles threaded execution and approval automation.
---

# Orchestrator

Centralized management system for all AI Employee watchers and approval workflows.

## Prerequisites

- All watcher dependencies installed (see individual watcher skills)
- Configured .env file with all credentials
- Obsidian vault structure in place

## Quick Start

```bash
# Start all enabled watchers
python orchestrator.py

# Stop with Ctrl+C (graceful shutdown)
```

## Configuration

Set in `.env`:
```env
# Vault
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault

# Enable/disable watchers
ENABLE_FILE_WATCHER=true
ENABLE_GMAIL_WATCHER=true
ENABLE_LINKEDIN_POSTER=true

# Orchestrator settings
ORCHESTRATOR_CHECK_INTERVAL=30  # seconds
ORCHESTRATOR_LOG_LEVEL=INFO
```

## How It Works

### Multi-Watcher Management
1. **Loads**: Configuration from .env
2. **Starts**: Each enabled watcher in separate thread
3. **Monitors**: Approval workflow (Approved folder)
4. **Executes**: Approved actions automatically
5. **Logs**: All activity to audit trail

### Approval Workflow
1. Watcher or Claude creates file in `Pending_Approval/`
2. Human reviews and moves to `Approved/` or `Rejected/`
3. Orchestrator detects approved files (30-second intervals)
4. Executes action (e.g., LinkedIn post, email send)
5. Moves file to `Done/` with timestamp
6. Logs action to `Logs/YYYY-MM-DD.json`

## Architecture

```
Orchestrator (Main Thread)
├── File System Watcher (Thread 1)
├── Gmail Watcher (Thread 2)
├── LinkedIn Poster (Thread 3)
└── Approval Monitor (Main Thread Loop)
```

## Usage Examples

### Example 1: Run All Watchers
```bash
python orchestrator.py
```

Output:
```
[INFO] Starting orchestrator...
[INFO] File System Watcher: ENABLED
[INFO] Gmail Watcher: ENABLED
[INFO] LinkedIn Poster: ENABLED
[INFO] All watchers started. Press Ctrl+C to stop.
```

### Example 2: Selective Watchers
Edit `.env`:
```env
ENABLE_FILE_WATCHER=true
ENABLE_GMAIL_WATCHER=false  # Disable Gmail
ENABLE_LINKEDIN_POSTER=true
```

### Example 3: Approval Workflow
1. Create `Pending_Approval/LINKEDIN_POST_*.md`
2. Review content
3. Move to `Approved/`
4. Orchestrator posts within 30 seconds
5. Check `Done/` for confirmation

## Verification

```bash
# Check if orchestrator is running
ps aux | grep orchestrator  # Linux/Mac
tasklist | findstr python   # Windows

# Check logs
tail -f AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json  # Linux/Mac
type AI_Employee_Vault\Logs\2026-03-10.json            # Windows
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Watcher not starting | Check .env configuration and credentials |
| Approval not detected | Verify VAULT_PATH is correct |
| Thread crashes | Check individual watcher logs |
| High CPU usage | Increase check intervals in .env |
| Graceful shutdown fails | Force kill: `pkill -f orchestrator` |

## Logging

All actions logged to `Logs/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-03-10T10:30:00",
  "action": "linkedin_post",
  "status": "success",
  "details": {
    "content_preview": "Excited to share...",
    "file": "LINKEDIN_POST_20260310_103000.md"
  }
}
```

## Integration with Claude Code

Claude Code can:
- Read orchestrator logs for activity summary
- Create approval requests
- Monitor task completion
- Generate reports from logs

## Features

- ✓ Multi-threaded watcher management
- ✓ Centralized configuration
- ✓ Approval workflow automation
- ✓ Graceful shutdown (Ctrl+C)
- ✓ Comprehensive logging
- ✓ Error handling per watcher
- ✓ Selective watcher enable/disable
- ✓ Health monitoring

## Process Management

### Development
```bash
# Run in foreground
python orchestrator.py
```

### Production (Windows)
```bash
# Use Task Scheduler (see SCHEDULING.md)
# Or run as background process
start /B python orchestrator.py
```

### Production (Linux/Mac)
```bash
# Use systemd, PM2, or supervisord
pm2 start orchestrator.py --interpreter python3 --name ai-employee
pm2 save
pm2 startup
```

## Performance

- **Memory**: ~150MB (all watchers)
- **CPU**: <5% idle, <20% active
- **Threads**: 3-4 (one per watcher + main)
- **Check Intervals**: Configurable (default 30-120s)

## Security

- All credentials in .env (gitignored)
- No credential logging
- Approval required for sensitive actions
- Audit trail for all executions
- Thread isolation for watchers

## Best Practices

1. **Start with one watcher** to verify setup
2. **Monitor logs** for first 24 hours
3. **Set appropriate intervals** (don't poll too frequently)
4. **Use Task Scheduler** for production
5. **Backup vault** before major changes
6. **Review approvals promptly** (don't let queue build up)

## Extending

To add a new watcher:

1. Create watcher class inheriting from `BaseWatcher`
2. Add to orchestrator.py imports
3. Add enable flag to .env
4. Add thread creation in orchestrator
5. Create Agent Skill documentation
6. Update this README

## Monitoring

Check orchestrator health:
```bash
# Check process
pgrep -f orchestrator

# Check recent activity
tail -20 AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json

# Check pending approvals
ls AI_Employee_Vault/Pending_Approval/
```
