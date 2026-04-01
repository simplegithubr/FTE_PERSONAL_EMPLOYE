# Gold Tier Implementation - Quick Start Guide

## 🎉 Congratulations! Gold Tier is Complete

Your Personal AI Employee is now a fully autonomous Digital FTE with:
- 5 Watchers (File, Gmail, LinkedIn, Facebook x2)
- 2 MCP Servers (Email, Odoo)
- 8 Agent Skills
- CEO Briefing Generator
- Ralph Wiggum Loop for autonomous tasks
- Comprehensive documentation

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies (2 minutes)

```bash
# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Install Odoo MCP dependencies
cd mcp_servers/odoo_mcp
npm install
cd ../..
```

### Step 2: Start Odoo (1 minute)

```bash
# Start Odoo and PostgreSQL
docker-compose up -d

# Verify it's running
docker-compose ps
```

### Step 3: Configure Odoo (2 minutes)

1. Open http://localhost:8069 in your browser
2. Create database: `ai_employee_db`
3. Install "Accounting" module
4. Create API user (see ODOO_SETUP.md for details)

### Step 4: Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env with your credentials
# At minimum, set:
# - VAULT_PATH
# - ENABLE_FILE_WATCHER=true
```

### Step 5: Test the System

```bash
# Start orchestrator
python orchestrator.py

# In another terminal, drop a file
echo "Test file" > "AI_Employee_Vault/Drop_Folder/test.txt"

# Check Needs_Action folder for new task file
ls AI_Employee_Vault/Needs_Action/
```

## 📋 What to Do Next

### For Testing (Day 1)
1. ✅ Test file system watcher (drop a file)
2. ✅ Generate a CEO briefing: `python ceo_briefing.py`
3. ✅ Test Ralph loop: `python ralph_loop.py start "Test task" --promise "DONE"`
4. ✅ Explore the vault in Obsidian

### For Gmail Integration (Day 2)
1. Follow GMAIL_SETUP.md to configure OAuth
2. Set `ENABLE_GMAIL_WATCHER=true` in .env
3. Restart orchestrator
4. Send yourself a test email marked as important

### For LinkedIn Integration (Day 3)
1. Follow LINKEDIN_SETUP.md
2. Set `ENABLE_LINKEDIN_POSTER=true` in .env
3. Create a draft: `python linkedin_poster.py draft "Test post"`
4. Approve and watch it post

### For Facebook Integration (Day 4)
1. Follow FACEBOOK_SETUP.md
2. Set `ENABLE_FACEBOOK_WATCHER=true` in .env
3. Test posting: `python facebook_poster.py draft "Test post"`

### For Odoo Accounting (Day 5)
1. Complete Odoo setup (ODOO_SETUP.md)
2. Configure Claude Code MCP (see README.md)
3. Test invoice creation via Claude Code
4. Record a test payment

### For Production Use (Week 2)
1. Set up automated scheduling (SCHEDULING.md)
2. Configure all watchers with real credentials
3. Customize Company_Handbook.md for your business
4. Set up weekly CEO briefing review routine
5. Monitor logs and adjust thresholds

## 🎯 Key Files to Know

### Configuration
- `.env` - All credentials and settings
- `Company_Handbook.md` - Business rules and policies
- `~/.config/claude-code/mcp.json` - MCP server config

### Running Components
- `orchestrator.py` - Main process (run this)
- `docker-compose.yml` - Odoo deployment

### Documentation
- `README.md` - Main documentation
- `GOLD_TIER_COMPLETE.md` - Implementation summary
- `ODOO_SETUP.md` - Accounting setup
- `FACEBOOK_SETUP.md` - Social media setup

### Vault Folders
- `/Needs_Action` - Tasks waiting for processing
- `/Pending_Approval` - Actions requiring your approval
- `/Approved` - Ready for execution
- `/Done` - Completed tasks
- `/Logs` - Audit trail
- `/Briefings` - CEO briefings

## 🔧 Common Commands

```bash
# Start everything
python orchestrator.py

# Start Odoo
docker-compose up -d

# Stop Odoo
docker-compose down

# Generate CEO briefing
python ceo_briefing.py

# Create LinkedIn draft
python linkedin_poster.py draft "Your content"

# Create Facebook draft
python facebook_poster.py draft "Your content"

# Start Ralph loop
python ralph_loop.py start "Your task" --promise "COMPLETE"

# Check Ralph loop status
python ralph_loop.py list

# View Odoo logs
docker-compose logs -f odoo
```

## 🐛 Troubleshooting Quick Fixes

### Orchestrator won't start
```bash
# Check Python version
python --version  # Should be 3.13+

# Reinstall dependencies
pip install -r requirements.txt
```

### Odoo won't start
```bash
# Check Docker is running
docker ps

# Restart Odoo
docker-compose restart

# Check logs
docker-compose logs odoo
```

### Watcher crashes
```bash
# Check .env file exists
ls -la .env

# Verify credentials are set
cat .env | grep EMAIL
```

### MCP server not working
```bash
# Check Node.js version
node --version  # Should be 20+

# Reinstall dependencies
cd mcp_servers/odoo_mcp
npm install
```

## 📊 Success Metrics

After 1 week of use, you should see:
- ✅ 50+ tasks processed automatically
- ✅ 5+ emails monitored and actioned
- ✅ 3+ social media posts published
- ✅ 1 CEO briefing generated
- ✅ 0 security incidents (all approvals working)

## 🎓 Learning Path

1. **Week 1**: Understand the architecture, test each component
2. **Week 2**: Integrate with your real accounts (Gmail, LinkedIn)
3. **Week 3**: Add Facebook and Odoo accounting
4. **Week 4**: Customize for your business needs
5. **Month 2**: Optimize and add custom workflows
6. **Month 3**: Consider Platinum tier (24/7 cloud deployment)

## 🚀 Ready for Platinum Tier?

Once you're comfortable with Gold tier, consider:
- 24/7 cloud deployment on Oracle/AWS
- Multi-agent coordination (Cloud + Local)
- Advanced analytics and ML insights
- Custom integrations for your industry

## 📞 Need Help?

- **Documentation**: Check individual setup guides
- **Issues**: Review troubleshooting sections
- **Community**: Join Wednesday Research Meetings

---

**You're all set! Start with `python orchestrator.py` and watch your AI Employee come to life.**

*Last Updated: 2026-03-11*
