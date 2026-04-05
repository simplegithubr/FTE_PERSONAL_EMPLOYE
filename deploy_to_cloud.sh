#!/bin/bash
# ========================================
# Oracle Cloud Deployment Script
# ========================================
# Run this script on Oracle Cloud VM after initial setup
# Prerequisites: Ubuntu 22.04, SSH access, sudo privileges

set -e  # Exit on error

echo "=========================================="
echo "AI Employee - Oracle Cloud Deployment"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if running as ubuntu user
if [ "$USER" != "ubuntu" ]; then
    echo -e "${RED}Error: This script must be run as 'ubuntu' user${NC}"
    exit 1
fi

echo -e "${GREEN}Step 1: Updating system...${NC}"
sudo apt update
sudo apt upgrade -y

echo -e "${GREEN}Step 2: Installing Docker...${NC}"
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu
sudo apt install -y docker-compose

echo -e "${GREEN}Step 3: Installing Python & Node.js...${NC}"
sudo apt install -y python3-pip
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

echo -e "${GREEN}Step 4: Installing additional tools...${NC}"
sudo apt install -y git curl wget vim nano htop nginx certbot python3-certbot-nginx

echo -e "${GREEN}Step 5: Configuring firewall...${NC}"
sudo apt install -y ufw
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 8069/tcp
sudo ufw --force enable

echo -e "${GREEN}Step 6: Setting up GitHub SSH key...${NC}"
if [ ! -f ~/.ssh/id_rsa ]; then
    ssh-keygen -t rsa -b 4096 -C "oracle-cloud-vm" -N "" -f ~/.ssh/id_rsa
    echo ""
    echo -e "${YELLOW}Add this public key to GitHub:${NC}"
    cat ~/.ssh/id_rsa.pub
    echo ""
    read -p "Press Enter after adding the key to GitHub..."
fi

echo -e "${GREEN}Step 7: Cloning project...${NC}"
cd ~
if [ ! -d "ai-employee-hackathon" ]; then
    git clone git@github.com:YOUR_USERNAME/ai-employee-hackathon.git
    cd ai-employee-hackathon
else
    cd ai-employee-hackathon
    git pull
fi

echo -e "${GREEN}Step 8: Setting up environment...${NC}"
if [ ! -f .env ]; then
    cp .env.cloud .env
    echo -e "${YELLOW}Please edit .env with your credentials:${NC}"
    echo "nano .env"
    read -p "Press Enter after editing .env..."
fi

echo -e "${GREEN}Step 9: Installing Python dependencies...${NC}"
pip3 install -r requirements.txt
pip3 install playwright
playwright install
sudo playwright install-deps

echo -e "${GREEN}Step 10: Installing MCP dependencies...${NC}"
cd mcp_servers/email_mcp && npm install
cd ../odoo_mcp && npm install
cd ~/ai-employee-hackathon

echo -e "${GREEN}Step 11: Starting Odoo...${NC}"
docker-compose up -d
echo "Waiting for Odoo to start..."
sleep 30

echo -e "${GREEN}Step 12: Creating systemd services...${NC}"

# Cloud Agent Service
sudo tee /etc/systemd/system/cloud-agent.service > /dev/null <<EOF
[Unit]
Description=AI Employee Cloud Agent
After=network.target docker.service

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
EOF

# Health Monitor Service
sudo tee /etc/systemd/system/health-monitor.service > /dev/null <<EOF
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
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

echo -e "${GREEN}Step 13: Enabling and starting services...${NC}"
sudo systemctl daemon-reload
sudo systemctl enable cloud-agent
sudo systemctl enable health-monitor
sudo systemctl start cloud-agent
sudo systemctl start health-monitor

echo -e "${GREEN}Step 14: Setting up vault sync...${NC}"
cat > ~/sync_vault.sh <<'EOF'
#!/bin/bash
cd /home/ubuntu/ai-employee-hackathon/AI_Employee_Vault
git pull origin main
git add .
git commit -m "Auto-sync $(date)"
git push origin main
EOF
chmod +x ~/sync_vault.sh

# Add to crontab
(crontab -l 2>/dev/null; echo "*/5 * * * * /home/ubuntu/sync_vault.sh >> /home/ubuntu/sync.log 2>&1") | crontab -

echo -e "${GREEN}Step 15: Configuring Nginx...${NC}"
sudo tee /etc/nginx/sites-available/odoo > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://localhost:8069;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_redirect off;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/odoo /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx

echo ""
echo -e "${GREEN}=========================================="
echo "Deployment Complete!"
echo "==========================================${NC}"
echo ""
echo "Services Status:"
sudo systemctl status cloud-agent --no-pager | head -3
sudo systemctl status health-monitor --no-pager | head -3
docker ps --format "table {{.Names}}\t{{.Status}}"
echo ""
echo "Next Steps:"
echo "1. Check logs: sudo journalctl -u cloud-agent -f"
echo "2. Access Odoo: http://$(curl -s ifconfig.me):8069"
echo "3. Setup SSL (if domain): sudo certbot --nginx -d yourdomain.com"
echo "4. Monitor health: tail -f health_monitor.log"
echo ""
echo -e "${YELLOW}Important: Update GitHub repo URL in this script before running!${NC}"
