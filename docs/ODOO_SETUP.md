# Odoo Community Setup Guide

This guide walks you through setting up Odoo 19 Community Edition using Docker Compose for the Gold Tier Personal AI Employee system.

## Prerequisites

- Docker Desktop installed (Windows/Mac) or Docker Engine + Docker Compose (Linux)
- At least 4GB RAM available for containers
- 10GB free disk space

## Quick Start

### 1. Start Odoo Services

```bash
# From project root
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f odoo
```

### 2. Initial Setup

1. Open browser to http://localhost:8069
2. Create your first database:
   - **Master Password**: admin (change this in production!)
   - **Database Name**: ai_employee_db
   - **Email**: your_email@example.com
   - **Password**: Choose a strong password
   - **Language**: English
   - **Country**: Your country
   - **Demo data**: Uncheck (we want clean data)

3. Click "Create Database" and wait 2-3 minutes

### 3. Install Required Modules

After database creation, install these modules:

1. **Accounting** (account)
   - Go to Apps menu
   - Search "Accounting"
   - Click Install
   - Configure chart of accounts for your country

2. **Contacts** (base)
   - Already installed by default
   - Used for customers and vendors

3. **Invoicing** (account_invoicing)
   - Included with Accounting module
   - For creating and managing invoices

## Configuration for AI Employee

### Enable JSON-RPC API Access

Odoo's JSON-RPC API is enabled by default on port 8069. No additional configuration needed.

### Create API User

1. Go to Settings → Users & Companies → Users
2. Click "Create"
3. Fill in details:
   - **Name**: AI Employee
   - **Email**: ai_employee@localhost
   - **Access Rights**:
     - Accounting: Accountant
     - Sales: User
     - Contacts: User
4. Set password: `ai_employee_password` (store in .env)
5. Save

### Test API Access

```bash
# Test authentication
curl -X POST http://localhost:8069/jsonrpc \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
      "service": "common",
      "method": "authenticate",
      "args": ["ai_employee_db", "ai_employee@localhost", "ai_employee_password", {}]
    },
    "id": 1
  }'
```

Expected response: `{"jsonrpc": "2.0", "id": 1, "result": <user_id>}`

## Environment Variables

Add to your `.env` file:

```env
# Odoo Configuration
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=ai_employee@localhost
ODOO_PASSWORD=ai_employee_password
```

## Common Operations

### Stop Services

```bash
docker-compose stop
```

### Restart Services

```bash
docker-compose restart
```

### View Logs

```bash
# All services
docker-compose logs -f

# Just Odoo
docker-compose logs -f odoo

# Just PostgreSQL
docker-compose logs -f postgres
```

### Backup Database

```bash
# From Odoo web interface
# Settings → Database Manager → Backup

# Or via command line
docker exec odoo_postgres pg_dump -U odoo ai_employee_db > backup.sql
```

### Restore Database

```bash
docker exec -i odoo_postgres psql -U odoo ai_employee_db < backup.sql
```

### Reset Everything

```bash
# WARNING: This deletes all data!
docker-compose down -v
docker-compose up -d
```

## Odoo Accounting Basics

### Chart of Accounts

After installing Accounting module:
1. Go to Accounting → Configuration → Chart of Accounts
2. Review default accounts for your country
3. Common accounts:
   - **1000**: Bank Account
   - **4000**: Product Sales
   - **6000**: Expenses
   - **2000**: Accounts Receivable
   - **4400**: Accounts Payable

### Creating Customers

1. Go to Contacts
2. Click "Create"
3. Fill in:
   - Name
   - Email
   - Phone
   - Address
   - Check "Is a Customer"
4. Save

### Creating Invoices

1. Go to Accounting → Customers → Invoices
2. Click "Create"
3. Select customer
4. Add invoice lines (products/services)
5. Validate invoice
6. Send to customer or register payment

### Recording Payments

1. Open invoice
2. Click "Register Payment"
3. Select payment method
4. Enter amount
5. Confirm

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs odoo

# Common issues:
# - Port 8069 already in use: Change port in docker-compose.yml
# - Database connection failed: Check postgres container is healthy
```

### Can't Access Web Interface

1. Check containers are running: `docker-compose ps`
2. Check firewall isn't blocking port 8069
3. Try http://127.0.0.1:8069 instead of localhost

### Database Creation Fails

1. Check PostgreSQL is healthy: `docker-compose logs postgres`
2. Ensure enough disk space available
3. Try restarting: `docker-compose restart`

### API Authentication Fails

1. Verify database name is correct
2. Check username/password
3. Ensure user has proper access rights
4. Check Odoo logs for errors

## Security Notes

### For Development (Current Setup)

- Default passwords are used (CHANGE THESE!)
- No HTTPS (fine for localhost)
- No firewall rules (containers only accessible locally)

### For Production (Platinum Tier)

- Use strong passwords
- Enable HTTPS with Let's Encrypt
- Configure firewall rules
- Use environment variables for secrets
- Regular backups
- Update Odoo regularly

## Next Steps

1. Configure your chart of accounts
2. Add your customers and vendors
3. Test creating an invoice manually
4. Test the Odoo MCP server integration
5. Let AI Employee manage your accounting!

## Resources

- [Odoo Documentation](https://www.odoo.com/documentation/19.0/)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
