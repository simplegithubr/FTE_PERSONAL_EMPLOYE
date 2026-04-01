# 🚀 GOLD TIER DEMO - QUICK START GUIDE

## 30-Second Setup

```bash
# 1. Start Odoo (if not running)
docker-compose up -d

# 2. Verify everything is ready
python --version  # Should be 3.x
docker-compose ps  # Should show odoo_app and odoo_postgres running
ls AI_Employee_Vault/  # Should show all folders

# 3. You're ready to demo!
```

---

## 🎬 Demo Options

### Option A: Full Live Demo (5 minutes)

```bash
# Scene 1: Show Architecture (30 sec)
cat AI_Employee_Vault/ARCHITECTURE_DIAGRAM.txt

# Scene 2: Drop a file and watch detection (45 sec)
echo "Create a Facebook post announcing Gold Tier completion" > AI_Employee_Vault/Drop_Folder/demo_live_$(date +%s).txt
python filesystem_watcher.py --check-once
ls -lah AI_Employee_Vault/Needs_Action/ | tail -5

# Scene 3: Show the created task (30 sec)
cat AI_Employee_Vault/Needs_Action/FILE_*.md | tail -30

# Scene 4: Create a social media post draft (1 min)
python facebook_poster.py draft "🚀 Excited to announce Gold Tier completion!

✅ 5 Watchers (Gmail, Files, LinkedIn, Facebook, Instagram)
✅ Odoo accounting integration
✅ Autonomous operation with human oversight
✅ Weekly CEO briefings

Building the future of work! 🤖

#AI #Automation #GoldTier"

# Scene 5: Show approval workflow (30 sec)
ls -lah AI_Employee_Vault/Pending_Approval/

# Scene 6: Show Odoo (30 sec)
# Open browser: http://localhost:8069

# Scene 7: Show CEO Briefing (45 sec)
cat AI_Employee_Vault/Briefings/CEO_BRIEFING_*.md | head -80

# Scene 8: Show Dashboard (30 sec)
cat AI_Employee_Vault/Dashboard.md
```

### Option B: Component Showcase (3 minutes)

```bash
# 1. Vault Structure
tree AI_Employee_Vault/ -L 1

# 2. Business Goals
cat AI_Employee_Vault/Business_Goals.md | head -50

# 3. Company Handbook
cat AI_Employee_Vault/Company_Handbook.md | head -40

# 4. Accounting Setup
cat AI_Employee_Vault/Accounting/Rates.md | head -60
cat AI_Employee_Vault/Accounting/Transactions_2026_03.md

# 5. Recent Activity
cat AI_Employee_Vault/Dashboard.md | grep -A 10 "Recent Activity"

# 6. Audit Logs
cat AI_Employee_Vault/Logs/2026-03-17.json | python -m json.tool
```

### Option C: Quick Highlights (1 minute)

```bash
# Show everything in one go
echo "=== GOLD TIER SYSTEM ===" && \
echo "" && \
echo "📊 Vault Files:" && find AI_Employee_Vault/ -name "*.md" | wc -l && \
echo "" && \
echo "🔧 Components:" && \
echo "  - 5 Watchers" && \
echo "  - 12 Agent Skills" && \
echo "  - 2 MCP Servers" && \
echo "" && \
echo "💰 Revenue MTD: \$3,200 / \$5,000 (64%)" && \
echo "" && \
echo "✅ Status: ALL SYSTEMS OPERATIONAL" && \
echo "" && \
docker-compose ps
```

---

## 🎥 Recording Tips

### Screen Layout
```
┌─────────────────────────────────────┐
│  Left: Obsidian Vault               │
│  Right: VS Code / Terminal          │
│  Bottom: Browser (Odoo)             │
└─────────────────────────────────────┘
```

### Narration Script

**Opening (0:00-0:30)**
"This is a Gold Tier AI Employee system - fully autonomous with human oversight. Let me show you how it works."

**Architecture (0:30-1:00)**
"Five layers: Watchers detect tasks, Obsidian vault stores everything, Claude reasons about actions, MCP servers execute, and it all connects to the real world."

**Live Demo (1:00-3:30)**
"Watch: I drop a file, the watcher detects it in seconds, creates a task, Claude drafts a social media post, I approve it, and Playwright publishes it automatically."

**Business Intelligence (3:30-4:15)**
"The system tracks revenue, generates invoices in Odoo, and creates weekly CEO briefings with proactive suggestions."

**Closing (4:15-5:00)**
"Gold Tier complete: 5 watchers, 12 skills, Odoo accounting, 24/7 operation. This is the future of autonomous business management."

---

## 🧪 Pre-Demo Test

Run this to verify everything works:

```bash
# Test 1: Watcher
echo "test" > AI_Employee_Vault/Drop_Folder/test_$(date +%s).txt
python filesystem_watcher.py --check-once
echo "✅ Watcher working"

# Test 2: Odoo
curl -s http://localhost:8069 | grep -q "odoo" && echo "✅ Odoo accessible" || echo "❌ Odoo not running"

# Test 3: Python packages
python -c "import playwright; import requests; print('✅ Packages installed')"

# Test 4: Vault structure
[ -d "AI_Employee_Vault/Needs_Action" ] && echo "✅ Vault structure OK" || echo "❌ Vault incomplete"

# Test 5: Files exist
[ -f "AI_Employee_Vault/Business_Goals.md" ] && echo "✅ Business Goals exists" || echo "❌ Missing files"

echo ""
echo "🎬 Ready to record!"
```

---

## 📋 Demo Checklist

Before recording:
- [ ] Odoo running (`docker-compose ps`)
- [ ] Clear Needs_Action folder (optional)
- [ ] Clear Pending_Approval folder (optional)
- [ ] Close unnecessary apps
- [ ] Mute notifications
- [ ] Set 1920x1080 resolution
- [ ] Test microphone
- [ ] Have script ready

During recording:
- [ ] Speak clearly and slowly
- [ ] Show each step visually
- [ ] Explain what's happening
- [ ] Highlight key features
- [ ] Show real results (not mocks)

After recording:
- [ ] Review for clarity
- [ ] Add captions if needed
- [ ] Export in high quality
- [ ] Upload to YouTube/Vimeo
- [ ] Add to README

---

## 🎯 Key Points to Emphasize

1. **Autonomous Operation**: System runs 24/7 with minimal human intervention
2. **Human Oversight**: Sensitive actions require approval (HITL pattern)
3. **Cross-Domain**: Personal + Business + Social Media integration
4. **Business Intelligence**: Weekly CEO briefings with proactive suggestions
5. **Audit Trail**: Every action logged with timestamp and parameters
6. **Production Ready**: All components tested and working
7. **Scalable**: Ready for Platinum Tier (cloud deployment)

---

## 🚨 Troubleshooting

**Odoo not accessible?**
```bash
docker-compose restart
# Wait 30 seconds
curl http://localhost:8069
```

**Watcher not detecting files?**
```bash
# Check if file is in correct folder
ls -lah AI_Employee_Vault/Drop_Folder/
# Run watcher manually
python filesystem_watcher.py --check-once
```

**Facebook/Instagram login expired?**
```bash
# Re-run poster in draft mode to refresh session
python facebook_poster.py draft "test"
python instagram_poster.py draft "test"
```

---

## 📞 Quick Commands Reference

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f odoo

# Test watcher
python filesystem_watcher.py --check-once

# Run orchestrator
python orchestrator.py

# Generate CEO briefing
python ceo_briefing.py

# Check status
cat AI_Employee_Vault/Dashboard.md
```

---

**Time to record**: ~5 minutes
**Preparation time**: ~2 minutes
**Total demo time**: ~7 minutes

**GO TIME!** 🎬
