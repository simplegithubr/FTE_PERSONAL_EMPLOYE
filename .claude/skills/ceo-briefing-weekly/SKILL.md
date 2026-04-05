# ceo-briefing-weekly

Weekly Business and Accounting Audit with CEO Briefing generation.

## Description

Automatically collects data from all business systems (Odoo, social media, email, tasks) and generates a comprehensive CEO briefing document every week.

## When to Use

- User asks for weekly business summary
- User wants CEO briefing
- User asks "how did this week go?"
- Scheduled to run automatically every Sunday night
- User asks for business performance report

## Prerequisites

- Odoo integration configured
- Social media watchers running
- Gmail watcher active
- Obsidian vault with proper folder structure

## Setup

### 1. Environment Variables

Add to `.env`:
```bash
# CEO Briefing
VAULT_PATH=AI_Employee_Vault
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USERNAME=your_username
ODOO_PASSWORD=your_password
```

### 2. Vault Folder Structure

Ensure these folders exist:
```
AI_Employee_Vault/
├── CEO_Briefings/     # Generated briefings saved here
├── Social_Media/      # Social media posts
├── Email/             # Email records
├── Done/              # Completed tasks
└── Needs_Action/      # Pending tasks
```

### 3. Schedule Weekly Run

**Option A: Windows Task Scheduler**
```bash
# Run every Sunday at 11:59 PM
schtasks /create /tn "CEO_Briefing_Weekly" /tr "python E:\Personal AI Employee Hackathon 0\ceo_briefing_weekly.py" /sc weekly /d SUN /st 23:59
```

**Option B: Cron (Linux/Mac)**
```bash
# Add to crontab
59 23 * * 0 cd /path/to/project && python ceo_briefing_weekly.py
```

**Option C: Orchestrator Integration**
Add to `orchestrator_gold.py`:
```python
# Schedule CEO briefing every Sunday
if datetime.now().weekday() == 6 and datetime.now().hour == 23:
    from ceo_briefing_weekly import WeeklyCEOBriefing
    briefing = WeeklyCEOBriefing(vault_path)
    briefing.generate_briefing()
```

## Usage

### Manual Generation

```bash
# Generate briefing for current week
python ceo_briefing_weekly.py

# Generate briefing for specific week
python -c "from ceo_briefing_weekly import WeeklyCEOBriefing; from datetime import datetime; b = WeeklyCEOBriefing('AI_Employee_Vault'); b.generate_briefing(datetime(2026, 3, 24))"
```

### Via Claude Skill

```
User: "Generate this week's CEO briefing"
Claude: [Runs ceo_briefing_weekly.py and shows summary]
```

## What Gets Collected

### Financial Data (from Odoo)
- Total invoices created
- Invoices paid vs pending
- Total revenue
- Average invoice value
- Collection rate

### Social Media Metrics
- LinkedIn posts and engagement
- Facebook posts and engagement
- Instagram posts and engagement
- Total social media activity

### Email Activity
- Total emails processed
- Important/urgent emails
- Emails sent

### Task Management
- Tasks completed this week
- Pending tasks count

## Output Format

Briefing is saved as markdown in `CEO_Briefings/` folder:

```markdown
---
title: CEO Briefing - Week of March 24, 2026
date: 2026-03-31
type: ceo-briefing
---

# CEO Briefing
## Week of March 24 - March 31, 2026

## 📊 Financial Summary
- Total Invoices: 10
- Paid Invoices: 7
- Total Revenue: $15,000

## 📱 Social Media Performance
- LinkedIn: 5 posts
- Facebook: 3 posts
- Instagram: 4 posts

## 📧 Email Activity
- Total Emails: 25
- Important Emails: 5

## ✅ Task Management
- Tasks Completed: 15
- Pending Tasks: 8

## 🎯 Action Items for Next Week
- Follow up on 3 pending invoices
- Address 5 important emails
```

## Integration with Ralph Loop

CEO briefing can trigger Ralph loops for action items:

```python
# After generating briefing, start Ralph loop for follow-ups
if pending_invoices > 0:
    ralph = RalphLoop(vault_path)
    ralph.start_loop(
        task_prompt=f"Follow up on {pending_invoices} pending invoices via email",
        completion_promise="FOLLOWUPS_SENT",
        max_iterations=10
    )
```

## Customization

### Add Custom Metrics

Edit `ceo_briefing_weekly.py`:

```python
def collect_custom_data(self, start_date, end_date):
    """Add your custom data collection"""
    return {
        "custom_metric": 123
    }
```

### Modify Briefing Template

Edit the `generate_briefing()` method to customize output format.

### Email Briefing

Add email sending:

```python
from gmail_sender import send_email

# After generating briefing
send_email(
    to="ceo@company.com",
    subject=f"CEO Briefing - Week of {week_start.date()}",
    body=briefing
)
```

## Best Practices

### Data Quality
- Ensure all watchers are running consistently
- Verify Odoo connection before generating
- Check vault folder structure

### Timing
- Generate on Sunday night for full week data
- Allow time for all systems to sync
- Run after all watchers complete

### Review
- Review first few briefings manually
- Adjust metrics based on what's useful
- Add/remove sections as needed

## Troubleshooting

### Missing Data
- Check if watchers are running
- Verify Odoo connection
- Ensure vault folders exist

### Incomplete Metrics
- Some weeks may have partial data
- System handles missing data gracefully
- Check logs for errors

### Scheduling Issues
- Verify task scheduler is running
- Check Python path in scheduled task
- Review logs for execution errors

## Files

- `ceo_briefing_weekly.py` - Main briefing generator
- `CEO_Briefings/*.md` - Generated briefings

## Related Skills

- `orchestrator` - Runs briefing automatically
- `odoo-integration` - Provides financial data
- `gmail-watcher` - Provides email data
- All social media skills - Provide social metrics

## Example Output

See `CEO_Briefings/` folder for examples after first run.

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
