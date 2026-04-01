---
type: demo_scenario
created: 2026-03-17
priority: high
---

# Gold Tier Demo Scenario

## Demo Flow (5 minutes)

### Scene 1: System Overview (30 seconds)
**Show**: Obsidian vault structure
- Dashboard.md (system status)
- Company_Handbook.md (rules)
- Business_Goals.md (targets)
- Folder structure

**Narration**: "This is the AI Employee vault - the central hub where all components communicate. Watchers detect tasks, Claude reasons about them, and MCP servers execute actions."

---

### Scene 2: Task Detection (45 seconds)
**Action**: Drop a file in Drop_Folder OR show Gmail watcher detecting email

**Option A - File System**:
1. Drop `client_invoice_request.txt` in Drop_Folder
2. Show filesystem_watcher.py running
3. Watch it create `FILE_20260317_XXXXXX_client_invoice_request.md` in Needs_Action/

**Option B - Email**:
1. Show Gmail inbox with unread email
2. Show gmail_watcher.py running
3. Watch it create `EMAIL_20260317_XXXXXX_client_inquiry.md` in Needs_Action/

**Narration**: "The File System Watcher detected a new file and created an actionable task in the Needs_Action folder."

---

### Scene 3: Claude Reasoning (1 minute)
**Action**: Run orchestrator or manually invoke Claude

1. Show Claude reading the task file
2. Show it consulting Company_Handbook.md
3. Show it checking Business_Goals.md
4. Show it creating a plan in Plans/
5. Show it determining this needs approval (social post)

**Narration**: "Claude Code reads the task, checks the company handbook for rules, and creates an execution plan. Since this is a social media post, it requires human approval."

---

### Scene 4: Social Media Post (1.5 minutes)
**Action**: Facebook/Instagram post with approval workflow

1. Show approval file created in Pending_Approval/
   - `FACEBOOK_POST_gold_tier_demo.md`
   - Contains drafted post content

2. **Human reviews** (show file content):
   ```markdown
   # Facebook Post Approval Request

   **Post Content**:
   🚀 Excited to share our AI Employee system is now Gold Tier complete!

   ✅ Cross-domain integration
   ✅ Odoo accounting
   ✅ Social media automation
   ✅ 24/7 autonomous operation

   #AI #Automation #Productivity

   **Approve**: Move this file to /Approved/
   **Reject**: Move this file to /Rejected/
   ```

3. **Human approves**: Move file to Approved/

4. **Orchestrator detects approval**:
   - Calls facebook-poster skill
   - Playwright opens browser
   - Logs into Facebook
   - Posts content
   - Takes screenshot
   - Saves to Screenshots/

5. **Task completion**:
   - File moved to Done/
   - Action logged to Logs/2026-03-17.json
   - Dashboard updated

**Narration**: "The human reviews and approves the post. The orchestrator detects the approval, invokes the Facebook poster skill, and Playwright automates the browser to publish the post. A screenshot is captured for verification."

---

### Scene 5: Odoo Accounting Integration (1 minute)
**Action**: Create invoice via Odoo MCP

1. Show task: "Create invoice for TechStartup Inc - Milestone 2 - $1,500"

2. Claude reads Accounting/Rates.md

3. Generates invoice details

4. Calls Odoo MCP server:
   ```javascript
   // Show MCP call
   {
     "client": "TechStartup Inc",
     "description": "Website Development - Milestone 2",
     "amount": 1500.00,
     "due_date": "2026-04-17"
   }
   ```

5. Odoo creates invoice (show Odoo UI at localhost:8069)

6. Invoice PDF saved to Accounting/Invoices/

7. Transaction logged to Accounting/Transactions_2026_03.md

**Narration**: "For accounting, Claude reads the rate card, generates invoice details, and calls the Odoo MCP server. The invoice is created in Odoo and logged to the accounting folder."

---

### Scene 6: CEO Briefing (45 seconds)
**Action**: Show weekly CEO briefing

1. Open Briefings/CEO_BRIEFING_latest.md

2. Show sections:
   - **Revenue Summary**: $3,200 / $5,000 (64%)
   - **Completed Tasks**: 15 this week
   - **Social Media**: 8 posts published
   - **Bottlenecks**: 2 tasks delayed
   - **Proactive Suggestions**:
     - Follow up with ConsultCorp (invoice due)
     - Unused Canva subscription (consider downgrade)
     - TechStartup milestone due in 8 days

**Narration**: "Every Sunday, the AI Employee generates a CEO briefing analyzing revenue, completed tasks, bottlenecks, and proactive suggestions based on Business Goals."

---

### Scene 7: System Dashboard (30 seconds)
**Action**: Show final Dashboard.md

**Show**:
- ✅ All watchers active
- ✅ 15 tasks completed today
- ✅ 0 pending approvals
- ✅ Gold Tier complete
- 📊 Revenue: 64% of target
- 🎯 Next milestone: TechStartup Inc (Mar 25)

**Narration**: "The dashboard provides real-time status of the entire system. All components are working together autonomously with human oversight for sensitive actions."

---

## Demo Preparation Checklist

### Before Recording:
- [ ] Start Odoo: `docker-compose up -d`
- [ ] Verify Odoo accessible at localhost:8069
- [ ] Clear Needs_Action/ folder
- [ ] Clear Pending_Approval/ folder
- [ ] Have test file ready: `client_invoice_request.txt`
- [ ] Have Facebook/Instagram logged in (session saved)
- [ ] Open Obsidian vault
- [ ] Open VS Code with project
- [ ] Open browser with Odoo tab
- [ ] Test orchestrator: `python orchestrator.py`

### Test Run:
1. Drop test file → verify watcher creates task
2. Run orchestrator → verify task processed
3. Create approval request → verify file created
4. Approve → verify post published
5. Check logs → verify all logged
6. Check Dashboard → verify updated

### Recording Setup:
- Screen resolution: 1920x1080
- OBS Studio or similar
- Microphone ready
- Script/narration prepared
- Background music (optional)
- Zoom in on important parts

---

## Quick Test Commands

```bash
# Start Odoo
docker-compose up -d

# Test file watcher
echo "Test invoice request" > AI_Employee_Vault/Drop_Folder/test.txt

# Run orchestrator
python orchestrator.py

# Generate CEO briefing
python ceo_briefing.py

# Test Facebook poster (draft mode)
python facebook_poster.py draft "Test post for demo"

# Test Instagram poster (draft mode)
python instagram_poster.py draft "Test post for demo"

# Check logs
cat AI_Employee_Vault/Logs/2026-03-17.json | jq

# View Dashboard
cat AI_Employee_Vault/Dashboard.md
```

---

## Backup Demo (If Live Demo Fails)

Have pre-recorded clips ready:
1. Watcher detecting task (10 sec)
2. Approval workflow (15 sec)
3. Facebook post being published (20 sec)
4. Odoo invoice creation (15 sec)
5. CEO briefing (10 sec)

Total: 70 seconds of backup footage

---

*This scenario is designed for a 5-minute demo video showcasing Gold Tier capabilities*
