# 🎬 Quick Demo Run Guide

## Pre-Demo Setup (5 minutes)

### 1. Start Odoo
```bash
cd "E:\Personal AI Employee Hackathon 0"
docker-compose up -d
```
Wait 30 seconds, then verify: http://localhost:8069

### 2. Clear Folders (Optional - for clean demo)
```bash
# Clear pending tasks (or keep demo_test_post for live demo)
rm -f AI_Employee_Vault/Needs_Action/*.md
rm -f AI_Employee_Vault/Pending_Approval/*.md
```

### 3. Open Required Windows
- **Window 1**: Obsidian vault (`AI_Employee_Vault/`)
- **Window 2**: VS Code with project root
- **Window 3**: Browser with tabs:
  - Tab 1: http://localhost:8069 (Odoo)
  - Tab 2: https://facebook.com (logged in)
  - Tab 3: https://instagram.com (logged in)

---

## Demo Flow (5 minutes)

### Scene 1: System Overview (30 sec)
**Show in Obsidian:**
1. Open `Dashboard.md` - show system status
2. Open `ARCHITECTURE_DIAGRAM.txt` - explain layers
3. Show folder structure in sidebar

**Say:**
> "This is the AI Employee vault - the central hub. Watchers detect tasks, Claude reasons about them, and MCP servers execute actions."

---

### Scene 2: Task Detection (45 sec)

**Option A - Live File Drop:**
```bash
# In terminal
echo "Please create a Facebook post announcing our Gold Tier completion" > AI_Employee_Vault/Drop_Folder/facebook_request_$(date +%s).txt

# Run watcher
python filesystem_watcher.py --check-once
```

**Option B - Use Existing Task:**
Show the existing task file in `Needs_Action/`

**Show:**
- File appears in Drop_Folder
- Watcher detects it
- Task file created in `Needs_Action/`
- Open the task file to show metadata

**Say:**
> "The File System Watcher detected the file and created an actionable task with metadata."

---

### Scene 3: Claude Reasoning (1 min)

**Run Orchestrator:**
```bash
python orchestrator.py
```

**Show:**
1. Claude reads the task from `Needs_Action/`
2. Consults `Company_Handbook.md` for rules
3. Checks `Business_Goals.md` for context
4. Creates plan in `Plans/` folder
5. Determines approval needed (social post)
6. Creates approval request in `Pending_Approval/`

**Say:**
> "Claude analyzes the task, checks company rules, and creates an execution plan. Since this is a social media post, it requires human approval."

---

### Scene 4: Social Media Post (1.5 min)

**Show Approval File:**
Open `Pending_Approval/FACEBOOK_POST_*.md`

**Content Example:**
```markdown
---
type: social_post
platform: facebook
status: pending_approval
created: 2026-03-17T11:30:00
---

# Facebook Post Approval Request

**Post Content:**
🚀 Excited to announce our AI Employee system is now Gold Tier complete!

✅ Cross-domain integration
✅ Odoo accounting
✅ Social media automation
✅ 24/7 autonomous operation

Building the future of work, one automation at a time.

#AI #Automation #GoldTier #Productivity

**Approve**: Move this file to /Approved/
**Reject**: Move this file to /Rejected/
```

**Human Action:**
Drag file from `Pending_Approval/` to `Approved/`

**Run Poster:**
```bash
# Orchestrator will auto-detect, or manually run:
python facebook_poster.py post "AI_Employee_Vault/Approved/FACEBOOK_POST_*.md"
```

**Show:**
1. Playwright opens browser
2. Navigates to Facebook
3. Posts content
4. Takes screenshot → saved to `Screenshots/`
5. Task moved to `Done/`
6. Action logged to `Logs/2026-03-17.json`

**Say:**
> "Human approved the post. The orchestrator detected it, invoked the Facebook poster skill, and Playwright automated the browser to publish. Screenshot captured for verification."

---

### Scene 5: Odoo Accounting (1 min)

**Show Invoice Creation:**

**In terminal:**
```bash
# Create test invoice via Odoo integration
node test_odoo_invoice.js
```

**Or show existing invoice in Odoo UI:**
1. Open http://localhost:8069
2. Navigate to Accounting → Invoices
3. Show invoice details

**Show in Vault:**
1. Open `Accounting/Rates.md` - show pricing
2. Open `Accounting/Transactions_2026_03.md` - show logged transaction
3. Show invoice PDF in `Accounting/Invoices/` (if generated)

**Say:**
> "For accounting, Claude reads the rate card, generates invoice details, and calls the Odoo MCP server. The invoice is created and logged."

---

### Scene 6: CEO Briefing (45 sec)

**Show Briefing:**
Open `Briefings/CEO_BRIEFING_20260309_20260316.md`

**Highlight Sections:**
- **Revenue Summary**: $3,200 / $5,000 (64% of target)
- **Completed Tasks**: 15 this week
  - 8 social media posts
  - 3 client emails
  - 2 invoices generated
- **Bottlenecks**: 2 tasks delayed
- **Proactive Suggestions**:
  - Follow up with client (invoice overdue)
  - Unused subscription detected
  - Upcoming deadline in 8 days

**Say:**
> "Every Sunday, the AI Employee generates a CEO briefing analyzing revenue, completed tasks, bottlenecks, and proactive suggestions based on Business Goals."

---

### Scene 7: Dashboard Summary (30 sec)

**Show Final Dashboard:**
Open `Dashboard.md`

**Highlight:**
- ✅ All watchers active (5 total)
- ✅ 15 tasks completed today
- ✅ 0 pending approvals
- ✅ Gold Tier complete
- 📊 Revenue: 64% of monthly target
- 🎯 Next milestone: TechStartup Inc (Mar 25)
- 🔧 System health: All green

**Say:**
> "The dashboard provides real-time status. All components work together autonomously with human oversight for sensitive actions. This is a fully functional AI Employee."

---

## Backup Commands (If Something Fails)

### If Watcher Fails:
```bash
# Manual task creation
cat > AI_Employee_Vault/Needs_Action/MANUAL_TEST.md << 'EOF'
---
type: social_post
status: pending
created: 2026-03-17T12:00:00
priority: high
---

# Manual Test Task
Create a Facebook post about Gold Tier completion.
EOF
```

### If Facebook Poster Fails:
```bash
# Use draft mode to show what would happen
python facebook_poster.py draft "Test post content"
```

### If Odoo Fails:
```bash
# Show existing invoice in UI
# Or show transaction logs instead
cat AI_Employee_Vault/Accounting/Transactions_2026_03.md
```

---

## Recording Tips

### Camera Setup:
- 1920x1080 resolution
- 60 FPS for smooth playback
- Screen recording software: OBS Studio / Camtasia

### Audio:
- Clear microphone
- No background noise
- Speak clearly and confidently
- Pause between scenes for editing

### Editing:
- Add transitions between scenes
- Zoom in on important parts
- Add text overlays for key points
- Background music (optional, low volume)
- Total length: 5-6 minutes

### Key Points to Emphasize:
1. **Autonomous operation** - System works 24/7
2. **Human-in-the-loop** - Approval for sensitive actions
3. **Cross-domain** - Email, social media, accounting
4. **Business intelligence** - CEO briefing with insights
5. **Production-ready** - All components tested

---

## Post-Demo Cleanup

```bash
# Stop Odoo (optional)
docker-compose down

# Archive demo files
mkdir -p AI_Employee_Vault/Archive/Demo_2026_03_17
mv AI_Employee_Vault/Done/FACEBOOK_POST_*.md AI_Employee_Vault/Archive/Demo_2026_03_17/

# Clear test data
rm -f AI_Employee_Vault/Drop_Folder/*.txt
```

---

## Troubleshooting

### Odoo not accessible:
```bash
docker-compose restart
# Wait 30 seconds
curl http://localhost:8069
```

### Playwright session expired:
```bash
# Re-login to Facebook/Instagram
python facebook_poster.py login
python instagram_poster.py login
```

### Watcher not detecting:
```bash
# Check watcher is running
ps aux | grep watcher

# Test manually
python filesystem_watcher.py --check-once
```

---

## Success Criteria

✅ Task detected by watcher
✅ Task file created in Needs_Action
✅ Approval workflow demonstrated
✅ Social media post published
✅ Screenshot captured
✅ Odoo invoice shown
✅ CEO briefing displayed
✅ Dashboard updated

---

**Demo Confidence**: 🟢 HIGH
**Estimated Recording Time**: 15-20 minutes (for 5-minute final video)
**Editing Time**: 30-45 minutes

**Good luck with your demo! 🚀**

---

*Quick Demo Guide created: 2026-03-17*
*For detailed scenario, see: DEMO_SCENARIO.md*
