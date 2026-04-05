# 🔐 Secrets Configuration Guide

## Overview

This project uses separate environment files for Cloud and Local agents to maintain security.

## Files

### `.env.cloud` (Safe for Cloud Deployment)
- **Location**: Can be deployed to Oracle Cloud
- **Contains**: OAuth tokens, API endpoints, configuration
- **Does NOT contain**: Session data, passwords, banking credentials
- **Permissions**: Cloud agent can only DRAFT, not SEND/POST
- **Git**: Included in repository (safe to commit)

### `.env.local` (Sensitive - Local Only)
- **Location**: Your laptop only
- **Contains**: Session paths, passwords, banking credentials
- **Permissions**: Local agent can SEND/POST/EXECUTE
- **Git**: NEVER committed (in .gitignore)

## Security Rules

### Cloud Agent Restrictions
```
✅ Can monitor Gmail
✅ Can draft email replies
✅ Can draft social media posts
✅ Can draft Odoo invoices
❌ Cannot send emails
❌ Cannot post to social media
❌ Cannot execute payments
❌ Cannot access WhatsApp
❌ Cannot post Odoo invoices
```

### Local Agent Permissions
```
✅ Can send emails (after approval)
✅ Can post to social media (after approval)
✅ Can execute payments (after approval)
✅ Can access WhatsApp
✅ Can post Odoo invoices (after approval)
```

## Setup Instructions

### For Cloud Deployment (Oracle Cloud)
1. Copy `.env.cloud` to cloud server
2. Rename to `.env` on cloud server
3. Update `VAULT_PATH` to cloud path
4. Fill in your Gmail OAuth credentials
5. Deploy cloud_agent.py

### For Local Agent (Your Laptop)
1. Copy `.env.local` to your laptop
2. Rename to `.env` on your laptop
3. Keep `VAULT_PATH` as local path
4. Fill in ALL credentials (including sessions)
5. Run local_agent.py

## What Gets Synced via Git

### ✅ Synced (Safe)
- Vault markdown files (tasks, plans, approvals)
- .env.cloud (no sensitive data)
- Code files (agents, watchers)
- Documentation

### ❌ Never Synced (Sensitive)
- .env.local
- Session folders (facebook_session, instagram_session, etc.)
- Token files (token.json)
- Credentials (client_secret*.json)
- Banking/payment credentials

## Verification

Before deploying to cloud, verify:
```bash
# Check what would be committed
git status

# Verify .env.local is NOT listed
# Verify session folders are NOT listed
# Verify .env.cloud IS safe to commit
```

## Emergency: If Secrets Leaked

If you accidentally commit sensitive data:
1. Immediately revoke all tokens/credentials
2. Remove from git history: `git filter-branch` or BFG Repo-Cleaner
3. Force push: `git push --force`
4. Rotate all credentials
5. Update .env.local with new credentials
