# Gold Tier Features - Complete Guide

## Overview

Aapke Gold Tier mein 2 major features hain:

### 1. Weekly CEO Briefing 📊
**Kya hai:** Har week automatically business summary generate karta hai

**Data sources:**
- Odoo → Financial data (invoices, revenue)
- Social Media → Posts aur engagement (LinkedIn, FB, Instagram)
- Gmail → Email activity
- Obsidian Vault → Tasks completed

**Output:** Markdown report with:
- Financial summary
- Social media metrics
- Email activity
- Task completion
- Action items for next week

**Kab run hota hai:** Har Sunday raat 11:59 PM (scheduled)

---

### 2. Ralph Wiggum Loop 🔄
**Kya hai:** Autonomous multi-step task executor

**Kaise kaam karta hai:**
1. Aap ek complex task dete ho
2. Ralph loop autonomously steps complete karta hai
3. Jab tak complete nahi hota, retry karta rehta hai
4. Max iterations tak try karta hai

**Example:**
```
Task: "Create invoice for ABC Corp and email it"

Ralph automatically:
Step 1: Odoo mein invoice create karega
Step 2: PDF generate karega
Step 3: Email draft banayega
Step 4: Email send karega
Step 5: Vault mein log karega
Step 6: "TASK_COMPLETE" output karega
```

---

## Quick Start

### Setup CEO Briefing

**1. Environment variables check karo:**
```bash
# .env file mein ye hone chahiye
VAULT_PATH=AI_Employee_Vault
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USERNAME=your_username
ODOO_PASSWORD=your_password
```

**2. Vault folders create karo:**
```bash
mkdir -p AI_Employee_Vault/CEO_Briefings
mkdir -p AI_Employee_Vault/Social_Media
mkdir -p AI_Employee_Vault/Email
mkdir -p AI_Employee_Vault/Done
mkdir -p AI_Employee_Vault/Needs_Action
```

**3. Test run karo:**
```bash
python ceo_briefing_weekly.py
```

**4. Output check karo:**
```bash
# Briefing yahan save hogi
AI_Employee_Vault/CEO_Briefings/CEO_Briefing_2026-03-24.md
```

**5. Weekly schedule setup karo:**
```bash
# Windows Task Scheduler
schtasks /create /tn "CEO_Briefing" /tr "python E:\Personal AI Employee Hackathon 0\ceo_briefing_weekly.py" /sc weekly /d SUN /st 23:59
```

---

### Setup Ralph Loop

**1. Vault structure check karo:**
```bash
# Ye folder automatically create hoga
AI_Employee_Vault/.ralph_state/
```

**2. Simple test task run karo:**
```bash
# Start a simple loop
python ralph_loop.py start "Test task: Count to 5 and output DONE" --promise "DONE" --max-iterations 5
```

**3. Loop status check karo:**
```bash
# List active loops
python ralph_loop.py list

# Check specific loop
python ralph_loop.py status LOOP_ID
```

**4. Loop stop karo (if needed):**
```bash
python ralph_loop.py stop LOOP_ID
```

---

## Integration with Orchestrator

Orchestrator mein dono features automatically integrate ho jayenge:

**orchestrator_gold.py mein add karo:**

```python
# At the top, import both
from ceo_briefing_weekly import WeeklyCEOBriefing
from ralph_loop import RalphLoop

# In __init__ method
self.ralph = RalphLoop(str(self.vault_path))
self.ceo_briefing = WeeklyCEOBriefing(str(self.vault_path))

# In run() method, add scheduling
def run(self):
    # ... existing code ...
    
    # Schedule CEO briefing every Sunday
    schedule.every().sunday.at("23:59").do(self._generate_weekly_briefing)
    
    # Check for Ralph loops every 5 minutes
    schedule.every(5).minutes.do(self._check_ralph_loops)

def _generate_weekly_briefing(self):
    """Generate weekly CEO briefing"""
    try:
        logger.info("📊 Generating weekly CEO briefing...")
        self.ceo_briefing.generate_briefing()
        logger.info("✅ CEO briefing generated successfully")
        
        # Optional: Start Ralph loop for action items
        # self._process_briefing_action_items()
    except Exception as e:
        logger.error(f"❌ Error generating briefing: {e}")

def _check_ralph_loops(self):
    """Check status of active Ralph loops"""
    try:
        active_loops = self.ralph.list_active_loops()
        if active_loops:
            logger.info(f"🔄 {len(active_loops)} Ralph loop(s) active")
    except Exception as e:
        logger.error(f"❌ Error checking loops: {e}")
```

---

## Real-World Example: Complete Workflow

### Scenario: Invoice Follow-up Automation

**Week 1 - Sunday Night:**
1. CEO Briefing runs automatically
2. Detects: 3 pending invoices from last week
3. Generates briefing with action item: "Follow up on 3 invoices"

**Week 1 - Monday Morning:**
4. Orchestrator reads briefing
5. Starts Ralph Loop: "Follow up on pending invoices"
6. Ralph Loop autonomously:
   - Queries Odoo for pending invoices
   - Drafts polite follow-up emails
   - Sends emails via Gmail
   - Logs actions in vault
   - Outputs: "FOLLOWUPS_SENT"

**Week 2 - Sunday Night:**
7. Next CEO Briefing runs
8. Shows: 2 invoices paid (success!)
9. Shows: 1 invoice still pending
10. New action item: "Escalate 1 overdue invoice"

**This is FULL AUTONOMY!** 🚀

---

## Testing Checklist

### CEO Briefing Tests

- [ ] Environment variables configured
- [ ] Vault folders exist
- [ ] Odoo connection working
- [ ] Manual run successful: `python ceo_briefing_weekly.py`
- [ ] Output file created in CEO_Briefings/
- [ ] Briefing contains all sections
- [ ] Financial data accurate
- [ ] Social media metrics present
- [ ] Scheduled task created

### Ralph Loop Tests

- [ ] Simple test loop runs: `python ralph_loop.py start "Test" --promise "DONE"`
- [ ] Loop status command works
- [ ] Loop completes on promise
- [ ] Loop stops at max iterations
- [ ] State files created in .ralph_state/
- [ ] Manual stop works
- [ ] Integration with orchestrator tested

---

## Demo Script

Run the complete demo:

```bash
python demo_gold_tier.py
```

Options:
1. CEO Briefing Generation
2. Ralph Loop - Autonomous Tasks
3. Integrated Workflow
4. Weekly Scheduling Setup
5. Run All Demos

---

## Troubleshooting

### CEO Briefing Issues

**Problem:** No data in briefing
- **Fix:** Check if watchers are running
- **Fix:** Verify Odoo connection
- **Fix:** Ensure vault folders have data

**Problem:** Odoo connection fails
- **Fix:** Check ODOO_URL, ODOO_DB, credentials
- **Fix:** Verify Odoo is running: `http://localhost:8069`

**Problem:** Scheduled task not running
- **Fix:** Check Task Scheduler is active
- **Fix:** Verify Python path in task
- **Fix:** Check logs for errors

### Ralph Loop Issues

**Problem:** Loop never completes
- **Fix:** Check completion promise is correct
- **Fix:** Increase max_iterations
- **Fix:** Review task prompt clarity

**Problem:** Loop stops immediately
- **Fix:** Check if promise already in output
- **Fix:** Verify task file exists
- **Fix:** Review state file for errors

**Problem:** Too many iterations
- **Fix:** Break task into smaller steps
- **Fix:** Adjust completion criteria
- **Fix:** Add intermediate promises

---

## Files Created

```
E:\Personal AI Employee Hackathon 0\
├── ceo_briefing_weekly.py          # CEO briefing generator
├── ralph_loop.py                    # Ralph loop implementation (already exists)
├── demo_gold_tier.py                # Demo script
├── .claude/skills/
│   ├── ceo-briefing-weekly/
│   │   └── SKILL.md                 # CEO briefing skill
│   └── ralph-loop/
│       └── SKILL.md                 # Ralph loop skill (already exists)
└── AI_Employee_Vault/
    ├── CEO_Briefings/               # Generated briefings
    ├── .ralph_state/                # Ralph loop states
    └── ... (other folders)
```

---

## Next Steps

1. **Test CEO Briefing:**
   ```bash
   python ceo_briefing_weekly.py
   ```

2. **Test Ralph Loop:**
   ```bash
   python ralph_loop.py start "Simple test task" --promise "DONE" --max-iterations 5
   ```

3. **Run Demo:**
   ```bash
   python demo_gold_tier.py
   ```

4. **Schedule Weekly Briefing:**
   - Use Windows Task Scheduler
   - Or add to orchestrator

5. **Monitor & Adjust:**
   - Check first few briefings
   - Tune Ralph loop iterations
   - Adjust metrics as needed

---

## Gold Tier Completion Checklist

- [x] Odoo integration working
- [x] Social media posting (LinkedIn, FB, Instagram)
- [x] Email automation (Gmail)
- [x] Orchestrator running all watchers
- [ ] **CEO Briefing scheduled weekly** ← Setup this
- [ ] **Ralph Loop tested and working** ← Test this
- [ ] Documentation complete
- [ ] All features as Agent Skills

---

**Congratulations! Aapka Gold Tier almost complete hai! 🏆**

Bas CEO briefing schedule karo aur Ralph loop test karo, phir fully autonomous AI Employee ready hai!
