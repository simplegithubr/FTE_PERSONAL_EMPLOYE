# Personal AI Employee - Autonomous Digital FTE

[![Status](https://img.shields.io/badge/Status-Gold%20Tier%20Complete-success)](docs/GOLD_TIER_FINAL_SUMMARY.md)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-20+-green.svg)](https://nodejs.org/)

A fully autonomous AI Employee system that manages personal and business affairs 24/7 using Claude Code as the reasoning engine, Obsidian as the knowledge base, and Model Context Protocol (MCP) servers for external actions.

## 🎯 What Is This?

This project implements a **Perception → Reasoning → Action** architecture where an AI employee autonomously:
- **Monitors** external sources (Gmail, files, social media) for new tasks
- **Reasons** about what actions to take using business rules
- **Acts** by executing tasks through MCP servers (emails, accounting, posting)
- **Reports** weekly business intelligence to you

Think of it as a digital employee that works 24/7, handling routine tasks while asking for approval on sensitive operations.

## 🏆 Current Status

**Gold Tier Complete** - Production Ready ✅

| Component | Count | Status |
|-----------|-------|--------|
| Watchers | 5 | ✅ Working |
| MCP Servers | 2 | ✅ Operational |
| Agent Skills | 12 | ✅ Complete |
| Python Scripts | 39 | ✅ Implemented |
| Documentation | 15+ | ✅ Comprehensive |
| Lines of Code | ~12,000 | ✅ Tested |

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  PERCEPTION LAYER                        │
│  Watchers monitor sources and create tasks              │
├─────────────────────────────────────────────────────────┤
│  • File System → Drop_Folder (30s)                      │
│  • Gmail → Inbox via OAuth (2min)                       │
│  • Facebook → Messages/Notifications (3min)             │
│  • Instagram → DMs and comments (Graph API)             │
│  • LinkedIn → Automated posting (on-demand)             │
└─────────────────────────────────────────────────────────┘
                          ↓
              Creates markdown files in
              AI_Employee_Vault/Needs_Action/
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   REASONING LAYER                        │
│  Claude Code reads tasks and creates plans              │
├─────────────────────────────────────────────────────────┤
│  1. Read task from /Needs_Action                        │
│  2. Consult Company_Handbook.md for rules               │
│  3. Create execution plan in /Plans                     │
│  4. Determine if approval needed                        │
│  5. Execute or request approval                         │
└─────────────────────────────────────────────────────────┘
                          ↓
                  Approval needed?
                          ↓
┌─────────────────────────────────────────────────────────┐
│                    ACTION LAYER                          │
│  MCP Servers execute external actions                   │
├─────────────────────────────────────────────────────────┤
│  • Email MCP → Send emails via Gmail API                │
│  • Odoo MCP → Create invoices, record payments          │
│  • Browser Automation → Social media posting            │
│  • Audit Logger → Track all actions                     │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
```bash
# Required
Python 3.8+
Node.js 20+
Docker & Docker Compose

# Optional
Obsidian (for vault visualization)
```

### Installation
```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Playwright browsers
playwright install chromium

# 3. Configure environment
cp .env.example .env
# Edit .env with your settings

# 4. Start Odoo accounting (optional)
docker-compose up -d

# 5. Install MCP dependencies
cd mcp_servers/email_mcp && npm install
cd ../odoo_mcp && npm install
```

### First Run
```bash
# Test file system watcher
python filesystem_watcher.py
# Drop a file in AI_Employee_Vault/Drop_Folder/
# Check AI_Employee_Vault/Needs_Action/ for task file

# Or run all watchers
python orchestrator.py

# Generate CEO briefing
python ceo_briefing.py
```

## 📁 Project Structure

```
Personal AI Employee Hackathon 0/
├── AI_Employee_Vault/          # Obsidian knowledge base
│   ├── Dashboard.md            # Real-time status
│   ├── Company_Handbook.md     # Business rules
│   ├── Business_Goals.md       # Objectives and KPIs
│   ├── Needs_Action/           # Incoming tasks
│   ├── Pending_Approval/       # HITL workflow
│   ├── Approved/               # Ready to execute
│   ├── Done/                   # Completed tasks
│   ├── Logs/                   # Audit trail
│   ├── Accounting/             # Financial data
│   └── Briefings/              # CEO reports
│
├── .claude/skills/             # 12 Agent Skills
│   ├── filesystem-watcher/
│   ├── gmail-watcher/
│   ├── linkedin-poster/
│   ├── facebook-watcher/
│   ├── instagram-watcher/
│   ├── odoo-integration/
│   ├── ceo-briefing/
│   ├── orchestrator/
│   └── ralph-loop/
│
├── mcp_servers/                # MCP implementations
│   ├── email_mcp/              # Gmail integration
│   └── odoo_mcp/               # Accounting integration
│
├── docs/                       # 15+ documentation files
│   ├── HOW_IT_ALL_WORKS.md     # Complete guide
│   ├── QUICK_START.md          # Get started fast
│   ├── GMAIL_SETUP.md          # Email setup
│   ├── LINKEDIN_SETUP.md       # LinkedIn automation
│   ├── FACEBOOK_SETUP.md       # Facebook integration
│   ├── INSTAGRAM_SETUP.md      # Instagram setup
│   ├── ODOO_SETUP.md           # Accounting system
│   └── SCHEDULING.md           # Automated scheduling
│
├── Python Watchers (39 files)
│   ├── base_watcher.py         # Base class
│   ├── filesystem_watcher.py   # File monitoring
│   ├── gmail_watcher.py        # Email monitoring
│   ├── facebook_watcher.py     # Facebook monitoring
│   ├── instagram_watcher.py    # Instagram monitoring
│   ├── linkedin_poster.py      # LinkedIn automation
│   ├── ceo_briefing.py         # Business intelligence
│   ├── ralph_loop.py           # Autonomous loops
│   ├── orchestrator.py         # Multi-watcher manager
│   └── ... (30 more support files)
│
├── docker-compose.yml          # Odoo + PostgreSQL
├── requirements.txt            # Python dependencies
├── .env.example                # Configuration template
├── CLAUDE.md                   # Architecture guide
└── README.md                   # This file
```

## 💡 Key Features

### 1. Multi-Source Monitoring
- **File System**: Monitors Drop_Folder for new files every 30 seconds
- **Gmail**: Monitors inbox for important emails every 2 minutes (OAuth)
- **Facebook**: Monitors messages and notifications every 3 minutes (Playwright)
- **Instagram**: Monitors DMs and comments via Graph API
- **LinkedIn**: Automated posting with approval workflow

### 2. Intelligent Reasoning
- Reads tasks from Obsidian vault
- Consults `Company_Handbook.md` for business rules
- Creates execution plans in `/Plans` folder
- Auto-approves routine tasks, requests approval for sensitive ones
- Comprehensive audit logging

### 3. External Actions via MCP
- **Email MCP**: Send emails, create drafts via Gmail API
- **Odoo MCP**: Create invoices, record payments, generate financial reports
- **Browser Automation**: LinkedIn/Facebook/Instagram posting via Playwright

### 4. Human-in-the-Loop Workflow
```
Sensitive Action → /Pending_Approval → Human Review → /Approved or /Rejected
→ Orchestrator Executes → /Done → Logged
```

### 5. Business Intelligence
- **Weekly CEO Briefing**: Automated every Sunday at 8 PM
- Analyzes completed tasks, revenue, expenses
- Identifies bottlenecks (tasks taking >3 days)
- Provides proactive suggestions
- Tracks KPIs from `Business_Goals.md`

### 6. Autonomous Task Completion
- **Ralph Wiggum Loop**: Multi-step task automation
- Iterates until completion or max iterations
- State persistence across sessions
- Promise-based completion detection

## 📖 Documentation

### Essential Guides
- **[How It All Works](docs/HOW_IT_ALL_WORKS.md)** - Complete system explanation with workflows
- **[Quick Start](docs/QUICK_START.md)** - Get started in 15 minutes
- **[Tier Verification](docs/TIER_COMPLETION_VERIFICATION.md)** - Detailed status report

### Setup Guides
- [Gmail Setup](docs/GMAIL_SETUP.md) - OAuth configuration
- [LinkedIn Setup](docs/LINKEDIN_SETUP.md) - Playwright automation
- [Facebook Setup](docs/FACEBOOK_SETUP.md) - Session management
- [Instagram Setup](docs/INSTAGRAM_SETUP.md) - Graph API integration
- [Odoo Setup](docs/ODOO_SETUP.md) - Accounting system deployment
- [Scheduling](docs/SCHEDULING.md) - Automated task scheduling

### Architecture
- [CLAUDE.md](CLAUDE.md) - Architecture patterns and conventions
- [Gold Tier Summary](docs/GOLD_TIER_FINAL_SUMMARY.md) - Achievement report

## 🎬 Usage Examples

### Example 1: Client Invoice Request
```
1. Client emails: "Please send invoice for $500"
2. Gmail Watcher detects → Creates EMAIL_*.md in /Needs_Action
3. Claude reads task → Consults Company_Handbook
4. Rule: "Invoices <$1000 auto-approved"
5. Odoo MCP creates invoice
6. Email MCP sends invoice to client
7. Task moved to /Done → Logged
Time: 2-5 minutes (automated)
```

### Example 2: Social Media Post
```
1. Create draft: /Pending_Approval/LINKEDIN_POST_announcement.md
2. Review and move to: /Approved/
3. Orchestrator detects (30s polling)
4. Playwright opens LinkedIn → Posts content
5. Screenshot saved → Moved to /Done
6. Action logged with timestamp
Time: 30 seconds from approval
```

### Example 3: Autonomous Batch Processing
```bash
python ralph_loop.py start "Create invoices for all March clients" \
  --promise "INVOICES_COMPLETE" --max-iterations 20

# Claude autonomously:
# - Reads client list from Odoo
# - Creates invoice for each client
# - Sends email with invoice
# - Logs each action
# - Outputs completion promise
# - Loop exits
Time: 2-3 minutes for 10 invoices
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Watcher Configuration
ENABLE_FILE_WATCHER=true
ENABLE_GMAIL_WATCHER=false
ENABLE_FACEBOOK_WATCHER=false

# Vault Location
VAULT_PATH=./AI_Employee_Vault

# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=admin@example.com
ODOO_PASSWORD=admin

# Check Intervals (seconds)
FILE_CHECK_INTERVAL=30
GMAIL_CHECK_INTERVAL=120
FACEBOOK_CHECK_INTERVAL=180
```

### Company Handbook Rules
Edit `AI_Employee_Vault/Company_Handbook.md` to define:
- Auto-approval thresholds (e.g., "Invoices <$1000 auto-approved")
- Communication tone and style
- Financial rules (payments always require approval)
- Priority levels (Urgent, High, Medium, Low)
- Error handling policies
- Prohibited actions

## 🔐 Security

### Implemented Safeguards
- ✅ OAuth 2.0 for Gmail (no password storage)
- ✅ Token-based authentication for APIs
- ✅ `.env` for configuration (gitignored)
- ✅ Session persistence for social media
- ✅ No hardcoded credentials
- ✅ HITL approval for sensitive actions
- ✅ Comprehensive audit logging
- ✅ File-based approval system

### Prohibited Actions
- Never delete files without explicit approval
- Never commit credentials or API keys
- Never make financial commitments without approval
- Never send messages without review
- Never modify system files

## 🛠️ Troubleshooting

### Orchestrator won't start
```bash
pip install -r requirements.txt
python orchestrator.py
```

### Facebook/LinkedIn watcher fails
```bash
# Re-authenticate
python facebook_watcher.py
# Follow login prompts
```

### Odoo not accessible
```bash
docker-compose ps
docker-compose restart
# Wait 30 seconds, then open http://localhost:8069
```

### Gmail watcher fails
```bash
# Re-run OAuth flow
python gmail_watcher.py
# Follow browser authentication
```

## 📊 Tier Completion

| Tier | Status | Components | Documentation |
|------|--------|------------|---------------|
| **Bronze** | ✅ 100% | 4/4 | Complete |
| **Silver** | ✅ 100% | 7/7 | Complete |
| **Gold** | ✅ 100% | 10/10 | Complete |
| **Platinum** | ⏳ 0% | 0/7 | Not started |

### Gold Tier Achievements
- ✅ Cross-domain integration (Personal + Business + Social)
- ✅ Odoo Community accounting integration
- ✅ Facebook/Instagram/LinkedIn integration
- ✅ Multiple MCP servers (Email + Odoo)
- ✅ Weekly CEO Briefing generation
- ✅ Ralph Wiggum loop (autonomous tasks)
- ✅ Error recovery and graceful degradation
- ✅ Comprehensive audit logging
- ✅ All AI functionality as Agent Skills

## 🚀 Roadmap

### Next: Platinum Tier
- ⏳ 24/7 cloud deployment (Oracle/AWS VM)
- ⏳ Cloud/Local work-zone specialization
- ⏳ Vault sync via Git/Syncthing
- ⏳ Multi-agent coordination
- ⏳ Odoo on cloud VM with HTTPS
- ⏳ Health monitoring and auto-recovery
- ⏳ Advanced ML-based insights

## 🤝 Contributing

This is a hackathon project demonstrating autonomous AI employee capabilities. Feel free to:
- Fork and extend for your own use cases
- Add new watchers for different data sources
- Create additional MCP servers
- Improve error handling and recovery

## 📄 License

MIT License - For educational and personal use

## 🙏 Acknowledgments

- **[Claude Code](https://claude.ai/code)** by Anthropic - Reasoning engine
- **[Obsidian](https://obsidian.md)** - Knowledge base and dashboard
- **[Model Context Protocol](https://modelcontextprotocol.io)** - External action framework
- **[Odoo Community](https://odoo.com)** - Open-source accounting
- **[Playwright](https://playwright.dev)** - Browser automation

## 📞 Support

- **Documentation**: See `docs/` folder for comprehensive guides
- **Architecture**: Read `CLAUDE.md` for patterns and conventions
- **Setup Help**: Follow setup guides for each component
- **Logs**: Check `AI_Employee_Vault/Logs/` for audit trail

---

**Project Status**: 🟢 Gold Tier Complete - Production Ready
**Last Updated**: March 2026
**Built with**: Claude Code (Sonnet 4.6)
**Total Development**: ~60 hours (Bronze + Silver + Gold)

*Your AI Employee is ready to work 24/7!* 🚀
