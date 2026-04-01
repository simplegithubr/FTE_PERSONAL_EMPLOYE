# Gold Tier Testing Workflow

## Prerequisites
1. Ensure `.env` file is configured with all credentials
2. Odoo server running (if testing invoices)
3. Vault folder structure exists

## Test 1: Facebook Message Classification

### Setup
```bash
# Create test message file
cd "E:\Personal AI Employee Hackathon 0\AI_Employee_Vault\Needs_Action"
```

Create file: `FACEBOOK_MSG_20260327_120000_TestUser.md`
```markdown
---
type: facebook_message
sender: Test User
created: 2026-03-27T12:00:00
status: needs_action
---

## Facebook Message

**From**: Test User
**Received**: 2026-03-27T12:00:00

### Message Content
Hi! How much does your product cost? I'm interested in buying.

## Next Steps
- AI should classify this as HIGH priority (pricing discussion)
- Should create approval request in /Pending_Approval
```

### Run Orchestrator
```bash
python orchestrator_gold.py
```

### Expected Result
- File moved from /Needs_Action to /Pending_Approval
- Approval file contains 3 reply options
- Log entry created in /Logs/YYYY-MM-DD.json

---

## Test 2: Invoice Request (Auto-Approve)

### Setup
Create file: `EMAIL_20260327_120100_client@example.com.md`
```markdown
---
type: email
from: client@example.com
subject: Invoice Request
created: 2026-03-27T12:01:00
status: needs_action
---

## Email from client@example.com

### Subject
Invoice Request

### Preview
Hi, please send me an invoice for $500 for the consulting work.

client@example.com
```

### Expected Result
- Orchestrator auto-approves (< $1000)
- Draft invoice created in Odoo
- Email reply prepared
- File moved to /Done
- Audit log created

---

## Test 3: Social Media Post with AI Image

### Setup
Create file: `SOCIAL_POST_REQUEST_20260327.md`
```markdown
---
type: social_post_request
platform: both
created: 2026-03-27T12:02:00
status: needs_action
---

## Social Media Post Request

**Platform**: Facebook & Instagram
**Content**: "Excited to announce our new AI-powered service! 🚀 #AI #Innovation"
**Image Prompt**: "Modern AI technology, futuristic digital interface, professional business setting"

## Instructions
Generate post with AI image and create approval request.
```

### Run Social Post Skill
```bash
cd skills
python social_post_skill.py
```

### Expected Result
- AI image generated in /Images
- Approval request in /Pending_Approval with image preview
- After approval → posts to Facebook & Instagram

---

## Test 4: Ralph Wiggum Loop (Multi-Step Task)

### Setup
Create file: `MULTI_STEP_TASK_20260327.md`
```markdown
---
type: multi_step_task
created: 2026-03-27T12:03:00
status: needs_action
max_iterations: 5
---

## Multi-Step Task: Process All Pending Invoices

### Task Description
1. Find all invoice requests in /Needs_Action
2. Create invoices in Odoo for each
3. Generate email replies
4. Move to /Done

### Completion Promise
Output: <promise>TASK_COMPLETE</promise> when all invoices processed
```

### Expected Result
- Orchestrator iterates through all invoice files
- Creates invoices one by one
- Continues until all done or max iterations
- Outputs completion promise

---

## Test 5: CEO Briefing Generation

### Manual Trigger
```bash
cd "E:\Personal AI Employee Hackathon 0"
python -c "from orchestrator_gold import GoldTierOrchestrator; import os; from dotenv import load_dotenv; load_dotenv(); config = {'vault_path': os.getenv('VAULT_PATH')}; orch = GoldTierOrchestrator(config['vault_path'], config); orch._generate_ceo_briefing()"
```

### Expected Result
- Briefing file created in /Briefings
- Contains revenue summary, completed tasks, bottlenecks
- Odoo data integrated (if available)

---

## Verification Checklist

After running tests, verify:

- [ ] Files moved correctly between folders
- [ ] Approval requests contain proper content
- [ ] Audit logs created in /Logs
- [ ] Odoo invoices created (if Odoo running)
- [ ] Skills executed without errors
- [ ] Browser automation works (Facebook/Instagram)
- [ ] Image generation works
- [ ] Email notifications sent (if configured)

---

## Troubleshooting

### Issue: Orchestrator not processing files
**Solution**: Check that orchestrator is running and vault path is correct

### Issue: Odoo connection failed
**Solution**: Verify Odoo server is running and credentials in .env are correct

### Issue: Browser automation fails
**Solution**: Check Playwright installation: `pip install playwright && playwright install chromium`

### Issue: Skills not found
**Solution**: Verify skills/registry.py exists and skills are registered

---

## Next Steps After Testing

1. Document any issues found
2. Fix bugs and edge cases
3. Add error handling where needed
4. Create production deployment guide
5. Write lessons learned document
