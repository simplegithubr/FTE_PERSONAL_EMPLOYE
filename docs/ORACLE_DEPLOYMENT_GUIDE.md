# Oracle Cloud Deployment Guide - Step by Step

## Prerequisites

- [ ] Oracle Cloud account created
- [ ] Credit/debit card for verification (₹2 charge, refunded)
- [ ] Domain name (optional, can use IP)
- [ ] SSH client (Windows: built-in, or PuTTY)
- [ ] Git installed locally

## Phase 1: Oracle Cloud Account Setup (30 minutes)

### Step 1: Create Account

1. Go to: https://www.oracle.com/cloud/free/
2. Click "Start for free"
3. Fill form:
   - Country: Your country
   - Email: Your email
   - Name: Your name
4. Verify email
5. Complete profile:
   - Password (strong)
   - Cloud Account Name (unique, lowercase)
   - Home Region: **Mumbai (ap-mumbai-1)** or Singapore
6. Add payment method (card verification)
7. Wait for account activation (5-15 minutes)

### Step 2: Login to Console

1. Go to: cloud.oracle.com
2. Login with credentials
3. You'll see the Oracle Cloud Console

## Phase 2: Create VM Instance (45 minutes)

### Step 1: Create Compute Instance

1. Click "Create a VM instance" or Menu → Compute → Instances
2. Name: `ai-employee-server`
3. Placement: Default (your home region)

### Step 2: Choose Image

1. Click "Edit" next to Image and shape
2. Click "Change Image"
3. Select "Canonical Ubuntu"
4. Choose "22.04" (latest LTS)
5. Click "Select Image"

### Step 3: Choose Shape (CRITICAL!)

1. Click "Change Shape"
2. Select **"Ampere"** (ARM-based)
3. Choose **"VM.Standard.A1.Flex"**
4. Configure:
   - Number of OCPUs: **4** (max free)
   - Amount of memory (GB): **24** (max free)
5. Click "Select Shape"

**Note:** If "Out of capacity" error:
- Try different availability domain (AD-1, AD-2, AD-3)
- Try at different time (early morning works best)
- Keep trying, capacity fluctuates

### Step 4: Networking

1. Create new VCN: Yes (default)
2. Subnet: Public subnet (default)
3. Assign public IPv4 address: **Yes** ✅
4. Leave other settings default

### Step 5: Add SSH Keys

**Option A: Generate new key pair (Easiest)**
1. Select "Generate a key pair for me"
2. Click "Save Private Key" → Save to safe location
3. Click "Save Public Key" (optional)

**Option B: Use existing key**
1. On your laptop, generate key:
   ```bash
   ssh-keygen -t rsa -b 4096 -C "your@email.com"
   ```
2. Upload the public key (.pub file)

### Step 6: Boot Volume

1. Boot volume size: **200 GB** (max free)
2. Leave other settings default

### Step 7: Create Instance

1. Review all settings
2. Click "Create" (orange button)
3. Wait 2-3 minutes
4. Status: Provisioning → **Running**
5. **Note the Public IP address** (e.g., 143.110.xxx.xxx)

## Phase 3: Configure Firewall (20 minutes)

### Step 1: Oracle Cloud Firewall

1. On instance details page
2. Click "Subnet" link (under Primary VNIC)
3. Click your subnet name
4. Click "Default Security List"
5. Click "Add Ingress Rules"

**Add these rules:**

**Rule 1: HTTP**
```
Source CIDR: 0.0.0.0/0
IP Protocol: TCP
Destination Port: 80
Description: HTTP
```

**Rule 2: HTTPS**
```
Source CIDR: 0.0.0.0/0
IP Protocol: TCP
Destination Port: 443
Description: HTTPS
```

**Rule 3: Odoo**
```
Source CIDR: 0.0.0.0/0
IP Protocol: TCP
Destination Port: 8069
Description: Odoo
```

### Step 2: Ubuntu Firewall (UFW)

We'll configure this after SSH connection.

## Phase 4: Initial Server Setup (1 hour)

### Step 1: Connect via SSH

**Windows:**
```powershell
# Navigate to where you saved the private key
cd Downloads

# Connect
ssh -i private-key.key ubuntu@YOUR_PUBLIC_IP

# If permission error:
# Right-click key → Properties → Security → Advanced
# Remove all users except yourself
```

**Mac/Linux:**
```bash
# Set correct permissions
chmod 400 private-key.key

# Connect
ssh -i private-key.key ubuntu@YOUR_PUBLIC_IP
```

### Step 2: Update System

```bash
# Update package list
sudo apt update

# Upgrade packages (5-10 minutes)
sudo apt upgrade -y

# Reboot
sudo reboot

# Wait 1 minute, reconnect
ssh -i private-key.key ubuntu@YOUR_PUBLIC_IP
```

### Step 3: Install Docker

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add ubuntu user to docker group
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo apt install -y docker-compose

# Logout and login for group to take effect
exit

# Reconnect
ssh -i private-key.key ubuntu@YOUR_PUBLIC_IP

# Verify
docker --version
docker-compose --version
```

### Step 4: Install Python & Node.js

```bash
# Python (pre-installed)
python3 --version

# Install pip
sudo apt install -y python3-pip

# Install Node.js 20.x
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Install additional tools
sudo apt install -y git curl wget vim nano htop

# Verify
node --version
npm --version
```

### Step 5: Configure Firewall (Ubuntu)

```bash
# Install UFW
sudo apt install -y ufw

# Allow SSH (CRITICAL!)
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow Odoo
sudo ufw allow 8069/tcp

# Enable firewall
sudo ufw --force enable

# Check status
sudo ufw status
```

## Phase 5: Deploy Project (1-2 hours)

### Step 1: Setup GitHub Access

```bash
# Configure git
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

# Generate SSH key for GitHub
ssh-keygen -t rsa -b 4096 -C "your@email.com"
# Press Enter for all prompts

# Display public key
cat ~/.ssh/id_rsa.pub
# Copy this key
```

**Add to GitHub:**
1. Go to github.com → Settings → SSH and GPG keys
2. Click "New SSH key"
3. Title: "Oracle Cloud Server"
4. Paste the key
5. Click "Add SSH key"

### Step 2: Clone Project

```bash
# Clone project
cd ~
git clone git@github.com:YOUR_USERNAME/ai-employee-hackathon.git
cd ai-employee-hackathon
```

### Step 3: Setup Environment

```bash
# Copy cloud environment file
cp .env.cloud .env

# Edit with your credentials
nano .env

# Update VAULT_PATH to:
# VAULT_PATH=/home/ubuntu/ai-employee-hackathon/AI_Employee_Vault

# Save: Ctrl+O, Enter, Ctrl+X
```

### Step 4: Install Dependencies

```bash
# Install Python packages
pip3 install -r requirements.txt

# Install Playwright
pip3 install playwright
playwright install
sudo playwright install-deps

# Install MCP server dependencies
cd mcp_servers/email_mcp
npm install

cd ../odoo_mcp
npm install

cd ~/ai-employee-hackathon
```

## Phase 6: Deploy Odoo (45 minutes)

### Step 1: Start Odoo

```bash
cd ~/ai-employee-hackathon

# Start Odoo containers
docker-compose up -d

# Check status
docker ps
# Should show: odoo_app, odoo_postgres

# Watch logs
docker-compose logs -f odoo_app
# Wait for: "HTTP service (werkzeug) running"
# Press Ctrl+C to exit
```

### Step 2: Setup Nginx

```bash
# Install Nginx
sudo apt install -y nginx

# Create Odoo config
sudo nano /etc/nginx/sites-available/odoo
```

**Add this content:**
```nginx
server {
    listen 80;
    server_name YOUR_DOMAIN_OR_IP;

    location / {
        proxy_pass http://localhost:8069;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/odoo /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Step 3: Setup SSL (If you have domain)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com

# Follow prompts:
# - Enter email
# - Agree to terms
# - Redirect HTTP to HTTPS: Yes

# Test auto-renewal
sudo certbot renew --dry-run
```

## Phase 7: Deploy Cloud Agent (1 hour)

### Step 1: Create Systemd Service

```bash
sudo nano /etc/systemd/system/cloud-agent.service
```

**Add:**
```ini
[Unit]
Description=AI Employee Cloud Agent
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ai-employee-hackathon
ExecStart=/usr/bin/python3 /home/ubuntu/ai-employee-hackathon/cloud_agent.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### Step 2: Enable and Start

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable cloud-agent

# Start service
sudo systemctl start cloud-agent

# Check status
sudo systemctl status cloud-agent

# View logs
sudo journalctl -u cloud-agent -f
```

## Phase 8: Setup Vault Sync (30 minutes)

### Step 1: Initialize Vault

```bash
cd ~/ai-employee-hackathon/AI_Employee_Vault
git init
git add .
git commit -m "Initial vault from cloud"
```

### Step 2: Connect to GitHub

```bash
# Add remote
git remote add origin git@github.com:YOUR_USERNAME/ai-employee-vault.git
git branch -M main
git push -u origin main
```

### Step 3: Create Auto-Sync Script

```bash
nano ~/sync_vault.sh
```

**Add:**
```bash
#!/bin/bash
cd /home/ubuntu/ai-employee-hackathon/AI_Employee_Vault
git pull origin main
git add .
git commit -m "Auto-sync $(date)"
git push origin main
```

**Make executable:**
```bash
chmod +x ~/sync_vault.sh
```

### Step 4: Setup Cron Job

```bash
crontab -e

# Add this line (sync every 5 minutes):
*/5 * * * * /home/ubuntu/sync_vault.sh >> /home/ubuntu/sync.log 2>&1

# Save and exit
```

## Phase 9: Deploy Health Monitor (30 minutes)

```bash
sudo nano /etc/systemd/system/health-monitor.service
```

**Add:**
```ini
[Unit]
Description=AI Employee Health Monitor
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ai-employee-hackathon
ExecStart=/usr/bin/python3 /home/ubuntu/ai-employee-hackathon/health_monitor.py --mode cloud --interval 60
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable health-monitor
sudo systemctl start health-monitor
sudo systemctl status health-monitor
```

## Phase 10: Verification (30 minutes)

### Checklist

```bash
# Check all services
sudo systemctl status cloud-agent
sudo systemctl status health-monitor
docker ps

# Check Odoo access
curl http://localhost:8069
# Should return HTML

# Check logs
sudo journalctl -u cloud-agent -n 50
sudo journalctl -u health-monitor -n 50

# Check vault sync
cat ~/sync.log

# Test from browser
# http://YOUR_IP:8069 (or https://yourdomain.com)
```

## Troubleshooting

### Service Not Starting
```bash
sudo journalctl -u cloud-agent -n 100
sudo systemctl restart cloud-agent
```

### Odoo Not Accessible
```bash
docker ps
docker-compose logs odoo_app
docker-compose restart
```

### Git Sync Failing
```bash
cat ~/sync.log
cd ~/ai-employee-hackathon/AI_Employee_Vault
git status
git pull
```

## Cost Verification

After deployment, verify you're on free tier:
1. Oracle Console → Billing → Cost Analysis
2. Should show $0.00
3. All resources should be marked "Always Free"

## Next Steps

1. Test cloud agent (check logs)
2. Setup local agent on your laptop
3. Test Platinum demo workflow
4. Monitor for 24 hours
5. Optimize based on logs

## Support

If you encounter issues:
- Check logs: `sudo journalctl -u cloud-agent -f`
- Check Oracle Cloud forums
- Check GitHub issues
- Contact support

---

**Deployment Complete!** 🎉

Your Cloud Agent is now running 24/7 on Oracle Cloud (FREE forever).
