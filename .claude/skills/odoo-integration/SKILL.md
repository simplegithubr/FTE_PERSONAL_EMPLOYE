# odoo-integration

Integrates Odoo Community accounting system via MCP server for business management.

## Description

The Odoo Integration skill provides Claude Code with tools to manage accounting, invoicing, payments, and financial reporting through Odoo Community Edition. It uses a Model Context Protocol (MCP) server to communicate with Odoo's JSON-RPC API.

## When to Use

- User wants to create invoices
- User needs to record payments
- User asks for financial reports
- User wants to manage customers/vendors
- User needs accounting automation
- User asks about "Odoo" or "accounting"

## Prerequisites

- Docker and Docker Compose installed
- Odoo 19 Community Edition running
- Node.js 24+ for MCP server
- Odoo database configured
- API user created in Odoo

## Setup

### 1. Start Odoo with Docker Compose

```bash
# From project root
docker-compose up -d

# Check status
docker-compose ps
```

### 2. Initial Odoo Configuration

1. Open http://localhost:8069
2. Create database: `ai_employee_db`
3. Install Accounting module
4. Create API user with Accountant access

### 3. Install MCP Server

```bash
cd mcp_servers/odoo_mcp
npm install
```

### 4. Configure Environment

Add to `.env`:
```env
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=ai_employee@localhost
ODOO_PASSWORD=ai_employee_password
```

### 5. Configure Claude Code

Add to `~/.config/claude-code/mcp.json`:
```json
{
  "mcpServers": {
    "odoo": {
      "command": "node",
      "args": ["E:\\Personal AI Employee Hackathon 0\\mcp_servers\\odoo_mcp\\server.js"],
      "env": {
        "ODOO_URL": "http://localhost:8069",
        "ODOO_DB": "ai_employee_db",
        "ODOO_USERNAME": "ai_employee@localhost",
        "ODOO_PASSWORD": "ai_employee_password"
      }
    }
  }
}
```

## Available Tools

### create_invoice

Create a new customer invoice.

**Example:**
```javascript
{
  "customer_name": "Acme Corp",
  "invoice_lines": [
    {
      "description": "Web Development Services",
      "quantity": 40,
      "price": 100
    }
  ],
  "due_date": "2026-04-10"
}
```

### record_payment

Record a payment for an invoice.

**Example:**
```javascript
{
  "invoice_id": 5,
  "amount": 4050.00,
  "payment_date": "2026-03-15"
}
```

### get_financial_report

Generate revenue or expense reports.

**Example:**
```javascript
{
  "report_type": "revenue",
  "start_date": "2026-03-01",
  "end_date": "2026-03-31"
}
```

### list_customers

List all customers in Odoo.

**Example:**
```javascript
{
  "limit": 100
}
```

### get_invoice_status

Get detailed status of an invoice.

**Example:**
```javascript
{
  "invoice_id": 5
}
```

## Usage Examples

### Create Invoice
```
User: Create an invoice for John Doe for $500 consulting work

Claude: I'll create that invoice using the Odoo MCP server.
[Uses create_invoice tool]
Invoice #INV/2026/0001 created successfully.
```

### Record Payment
```
User: Record a $500 payment for invoice 5

Claude: I'll record that payment.
[Uses record_payment tool]
Payment recorded and reconciled with invoice.
```

### Financial Report
```
User: Show me revenue for March 2026

Claude: Let me get that financial report.
[Uses get_financial_report tool]

Revenue Summary for March 2026:
- Total Revenue: $12,450.00
- Invoices Created: 8
- Paid Invoices: 6
- Unpaid Invoices: 2
```

## Workflow Integration

### Invoice Creation Workflow
1. **Trigger**: Email from client requesting invoice
2. **Detection**: Gmail Watcher creates action file
3. **Processing**: Claude reads request and Company_Handbook
4. **Draft**: Claude creates invoice draft in Odoo
5. **Approval**: Human reviews invoice details
6. **Execution**: MCP server creates invoice in Odoo
7. **Notification**: Client receives invoice email
8. **Logging**: Action logged to audit trail

### Payment Recording Workflow
1. **Trigger**: Bank notification of payment received
2. **Detection**: Banking watcher creates action file
3. **Processing**: Claude matches payment to invoice
4. **Execution**: MCP server records payment in Odoo
5. **Reconciliation**: Payment reconciled with invoice
6. **Logging**: Transaction logged

## Configuration

### Odoo Settings
- Chart of Accounts: Configure for your country
- Payment Terms: Set default terms
- Tax Configuration: Configure applicable taxes
- Email Templates: Customize invoice emails

### MCP Server Settings
- Connection timeout: 30 seconds
- Retry logic: 3 attempts with exponential backoff
- Error handling: Comprehensive error messages

## Security Notes

- Never commit Odoo credentials
- Use strong passwords for API user
- Restrict API user to minimum permissions
- For production, use HTTPS
- Regular database backups
- Rotate credentials monthly

## Troubleshooting

### Authentication Failed
- Verify Odoo is running: `docker-compose ps`
- Check credentials in `.env`
- Ensure user has Accounting access rights

### Invoice Creation Fails
- Check Accounting module is installed
- Verify chart of accounts is configured
- Check user permissions

### Connection Refused
- Ensure Odoo container is running
- Check port 8069 is accessible
- Verify ODOO_URL is correct

### MCP Server Not Responding
- Check server logs: `docker-compose logs odoo`
- Restart MCP server
- Verify Node.js version (24+)

## Odoo Operations

### Common Tasks
- Create customers/vendors
- Generate invoices
- Record payments
- Reconcile accounts
- Generate financial reports
- Manage products/services

### Accounting Basics
- **Chart of Accounts**: 1000 (Bank), 4000 (Revenue), 6000 (Expenses)
- **Invoice States**: Draft → Posted → Paid
- **Payment Methods**: Bank, Cash, Check
- **Reconciliation**: Match payments to invoices

## Files

- `mcp_servers/odoo_mcp/server.js` - MCP server implementation
- `mcp_servers/odoo_mcp/package.json` - Dependencies
- `docker-compose.yml` - Odoo deployment
- `ODOO_SETUP.md` - Detailed setup guide

## Related Skills

- `ceo-briefing` - Uses Odoo data for financial reports
- `orchestrator` - Coordinates accounting workflows

## Resources

- [Odoo Documentation](https://www.odoo.com/documentation/19.0/)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [MCP Protocol](https://modelcontextprotocol.io/)
- [ODOO_SETUP.md](../../ODOO_SETUP.md)

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
