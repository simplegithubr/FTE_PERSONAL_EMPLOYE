# Scheduling Guide - AI Employee Orchestrator

This guide explains how to set up automated scheduling for the AI Employee orchestrator on Windows, Linux, and macOS.

## Overview

The orchestrator should run continuously to monitor:
- Gmail inbox (every 2 minutes)
- LinkedIn approvals (every 30 seconds)
- File system drops (every 30 seconds)

You can schedule it to:
- **Start at boot** (recommended for 24/7 operation)
- **Run daily** at specific times
- **Run hourly** for periodic checks

---

## Windows - Task Scheduler

### Quick Setup (Recommended)

1. **Open PowerShell as Administrator**
   - Right-click Start → Windows PowerShell (Admin)

2. **Navigate to project directory**
   ```powershell
   cd "E:\Personal AI Employee Hackathon 0"
   ```

3. **Run setup script**
   ```powershell
   .\setup_scheduler.ps1
   ```

4. **Verify task created**
   - Open Task Scheduler: `taskschd.msc`
   - Look for "AI_Employee_Orchestrator"

### Custom Schedules

#### Start at System Startup (Default)
```powershell
.\setup_scheduler.ps1 -Schedule AtStartup
```

#### Run Daily at 9 AM
```powershell
.\setup_scheduler.ps1 -Schedule Daily -Time "09:00"
```

#### Run Every Hour
```powershell
.\setup_scheduler.ps1 -Schedule Hourly
```

### Manual Task Creation

If you prefer GUI setup:

1. Open Task Scheduler (`taskschd.msc`)
2. Click "Create Task" (not "Create Basic Task")
3. **General Tab**:
   - Name: `AI_Employee_Orchestrator`
   - Description: `Monitors Gmail, LinkedIn, and file system`
   - Run whether user is logged on or not: ✓
   - Run with highest privileges: ✓
4. **Triggers Tab**:
   - New → At startup (or your preferred schedule)
5. **Actions Tab**:
   - New → Start a program
   - Program: `E:\Personal AI Employee Hackathon 0\start_orchestrator.bat`
   - Start in: `E:\Personal AI Employee Hackathon 0`
6. **Settings Tab**:
   - Allow task to be run on demand: ✓
   - If task fails, restart every: 5 minutes (3 attempts)
   - Stop task if runs longer than: Unchecked
   - If running task does not end when requested: Do not stop

### Management Commands

```powershell
# Start task manually
Start-ScheduledTask -TaskName "AI_Employee_Orchestrator"

# Stop running task
Stop-ScheduledTask -TaskName "AI_Employee_Orchestrator"

# Disable task (won't run on schedule)
Disable-ScheduledTask -TaskName "AI_Employee_Orchestrator"

# Enable task
Enable-ScheduledTask -TaskName "AI_Employee_Orchestrator"

# Remove task
.\setup_scheduler.ps1 -Remove

# View task status
Get-ScheduledTask -TaskName "AI_Employee_Orchestrator" | Format-List
```

### Troubleshooting Windows

| Issue | Solution |
|-------|----------|
| Task not running | Check Task Scheduler History (enable in Actions menu) |
| Permission denied | Run PowerShell as Administrator |
| Python not found | Add Python to PATH, restart Task Scheduler service |
| Task runs but exits | Check logs in `AI_Employee_Vault\Logs\` |
| .env not found | Ensure .env exists in project root |

---

## Linux - Systemd (Recommended)

### Create Service File

1. **Create service file**
   ```bash
   sudo nano /etc/systemd/system/ai-employee.service
   ```

2. **Add configuration**
   ```ini
   [Unit]
   Description=AI Employee Orchestrator
   After=network.target

   [Service]
   Type=simple
   User=YOUR_USERNAME
   WorkingDirectory=/path/to/Personal AI Employee Hackathon 0
   Environment="PATH=/usr/bin:/usr/local/bin"
   ExecStart=/usr/bin/python3 /path/to/Personal AI Employee Hackathon 0/orchestrator.py
   Restart=always
   RestartSec=10
   StandardOutput=append:/path/to/AI_Employee_Vault/Logs/orchestrator.log
   StandardError=append:/path/to/AI_Employee_Vault/Logs/orchestrator_error.log

   [Install]
   WantedBy=multi-user.target
   ```

3. **Replace placeholders**
   - `YOUR_USERNAME` → your Linux username
   - `/path/to/...` → actual paths

4. **Enable and start**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable ai-employee.service
   sudo systemctl start ai-employee.service
   ```

### Management Commands

```bash
# Check status
sudo systemctl status ai-employee

# View logs
sudo journalctl -u ai-employee -f

# Stop service
sudo systemctl stop ai-employee

# Restart service
sudo systemctl restart ai-employee

# Disable auto-start
sudo systemctl disable ai-employee

# Remove service
sudo systemctl stop ai-employee
sudo systemctl disable ai-employee
sudo rm /etc/systemd/system/ai-employee.service
sudo systemctl daemon-reload
```

---

## Linux/Mac - Cron (Alternative)

### Setup Cron Job

1. **Edit crontab**
   ```bash
   crontab -e
   ```

2. **Add entry** (choose one):

   ```bash
   # Run at system startup
   @reboot cd /path/to/project && /usr/bin/python3 orchestrator.py >> AI_Employee_Vault/Logs/cron.log 2>&1

   # Run every hour
   0 * * * * cd /path/to/project && /usr/bin/python3 orchestrator.py >> AI_Employee_Vault/Logs/cron.log 2>&1

   # Run daily at 9 AM
   0 9 * * * cd /path/to/project && /usr/bin/python3 orchestrator.py >> AI_Employee_Vault/Logs/cron.log 2>&1
   ```

3. **Save and exit** (Ctrl+X, Y, Enter in nano)

### Management Commands

```bash
# List cron jobs
crontab -l

# Edit cron jobs
crontab -e

# Remove all cron jobs
crontab -r

# View cron logs
tail -f AI_Employee_Vault/Logs/cron.log
```

---

## macOS - LaunchAgent

### Create Launch Agent

1. **Create plist file**
   ```bash
   nano ~/Library/LaunchAgents/com.aiemployee.orchestrator.plist
   ```

2. **Add configuration**
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.aiemployee.orchestrator</string>
       <key>ProgramArguments</key>
       <array>
           <string>/usr/local/bin/python3</string>
           <string>/path/to/orchestrator.py</string>
       </array>
       <key>WorkingDirectory</key>
       <string>/path/to/Personal AI Employee Hackathon 0</string>
       <key>RunAtLoad</key>
       <true/>
       <key>KeepAlive</key>
       <true/>
       <key>StandardOutPath</key>
       <string>/path/to/AI_Employee_Vault/Logs/orchestrator.log</string>
       <key>StandardErrorPath</key>
       <string>/path/to/AI_Employee_Vault/Logs/orchestrator_error.log</string>
   </dict>
   </plist>
   ```

3. **Load launch agent**
   ```bash
   launchctl load ~/Library/LaunchAgents/com.aiemployee.orchestrator.plist
   ```

### Management Commands

```bash
# Start agent
launchctl start com.aiemployee.orchestrator

# Stop agent
launchctl stop com.aiemployee.orchestrator

# Unload agent
launchctl unload ~/Library/LaunchAgents/com.aiemployee.orchestrator.plist

# View status
launchctl list | grep aiemployee
```

---

## Process Managers (Cross-Platform)

### PM2 (Node.js Process Manager)

**Install PM2**:
```bash
npm install -g pm2
```

**Start orchestrator**:
```bash
pm2 start orchestrator.py --interpreter python3 --name ai-employee
pm2 save
pm2 startup  # Follow instructions to enable auto-start
```

**Management**:
```bash
pm2 status              # View status
pm2 logs ai-employee    # View logs
pm2 restart ai-employee # Restart
pm2 stop ai-employee    # Stop
pm2 delete ai-employee  # Remove
```

### Supervisord (Python Process Manager)

**Install**:
```bash
pip install supervisor
```

**Create config** (`/etc/supervisor/conf.d/ai-employee.conf`):
```ini
[program:ai-employee]
command=/usr/bin/python3 /path/to/orchestrator.py
directory=/path/to/Personal AI Employee Hackathon 0
user=YOUR_USERNAME
autostart=true
autorestart=true
stderr_logfile=/path/to/AI_Employee_Vault/Logs/orchestrator_error.log
stdout_logfile=/path/to/AI_Employee_Vault/Logs/orchestrator.log
```

**Management**:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl status ai-employee
sudo supervisorctl start ai-employee
sudo supervisorctl stop ai-employee
```

---

## Verification

After setting up scheduling, verify it's working:

### 1. Check Process Running
```bash
# Windows
tasklist | findstr python

# Linux/Mac
ps aux | grep orchestrator
```

### 2. Check Logs
```bash
# View today's log
cat AI_Employee_Vault/Logs/2026-03-10.json

# Monitor in real-time (Linux/Mac)
tail -f AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
```

### 3. Test Detection
- Drop a file in `AI_Employee_Vault/Drop_Folder/`
- Wait 30 seconds
- Check `AI_Employee_Vault/Needs_Action/` for new file

### 4. Check Dashboard
Open `AI_Employee_Vault/Dashboard.md` and verify "Last Check" timestamp is recent.

---

## Best Practices

1. **Start with manual runs** to verify everything works
2. **Monitor logs** for first 24 hours after scheduling
3. **Set appropriate intervals** (don't poll too frequently)
4. **Use systemd/LaunchAgent** for production (better than cron)
5. **Enable auto-restart** on failure
6. **Backup vault** before enabling auto-start
7. **Test approval workflow** before leaving unattended

---

## Troubleshooting

### Orchestrator Not Starting

1. **Check Python path**
   ```bash
   which python3  # Linux/Mac
   where python   # Windows
   ```

2. **Verify .env exists**
   ```bash
   ls -la .env
   ```

3. **Test manual run**
   ```bash
   python orchestrator.py
   ```

4. **Check permissions**
   - Ensure user has read/write access to vault
   - Ensure credentials files are readable

### High Resource Usage

- Increase check intervals in .env
- Disable unused watchers
- Check for infinite loops in logs

### Tasks Not Being Detected

- Verify VAULT_PATH in .env is correct
- Check folder permissions
- Ensure watchers are enabled in .env

---

## Security Considerations

- **Credentials**: Never commit .env or token files
- **Logs**: Rotate logs regularly (don't let them grow indefinitely)
- **Permissions**: Run as regular user, not root/Administrator
- **Network**: Consider firewall rules for API access
- **Approval**: Always require approval for sensitive actions

---

## Next Steps

After scheduling is set up:

1. Monitor for 24 hours to ensure stability
2. Test all approval workflows
3. Set up log rotation
4. Configure backup for vault
5. Document any custom configurations
6. Consider Gold Tier features (WhatsApp, Odoo, etc.)

---

**Need Help?**
- Check logs in `AI_Employee_Vault/Logs/`
- Review individual watcher documentation
- Test components individually before orchestrator
- Ensure all prerequisites are installed
