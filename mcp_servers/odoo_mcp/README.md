# Odoo MCP Server

Model Context Protocol server for Odoo accounting integration. Provides Claude Code with tools to manage invoices, payments, customers, and financial reports.

## Features

- **Invoice Management**: Create customer invoices with line items
- **Payment Recording**: Record payments and reconcile with invoices
- **Financial Reports**: Generate revenue and expense reports
- **Customer Management**: List and search customers
- **Invoice Status**: Check payment status and details

## Installation

```bash
cd mcp_servers/odoo_mcp
npm install
```

## Configuration

Add to your `.env` file:

```env
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=ai_employee@localhost
ODOO_PASSWORD=ai_employee_password
```

## Claude Code Configuration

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

**Parameters:**
- `customer_name` (string): Customer name (will be created if doesn't exist)
- `invoice_lines` (array): Array of line items
  - `description` (string): Product/service description
  - `quantity` (number): Quantity (default: 1)
  - `price` (number): Unit price
- `due_date` (string, optional): Due date in YYYY-MM-DD format

**Example:**
```javascript
{
  "customer_name": "Acme Corp",
  "invoice_lines": [
    {
      "description": "Web Development Services",
      "quantity": 40,
      "price": 100
    },
    {
      "description": "Hosting (Monthly)",
      "quantity": 1,
      "price": 50
    }
  ],
  "due_date": "2026-04-10"
}
```

### record_payment

Record a payment for an invoice.

**Parameters:**
- `invoice_id` (number): Invoice ID
- `amount` (number): Payment amount
- `payment_date` (string, optional): Payment date (YYYY-MM-DD)
- `payment_method` (string, optional): Payment method description

**Example:**
```javascript
{
  "invoice_id": 5,
  "amount": 4050.00,
  "payment_date": "2026-03-15",
  "payment_method": "Bank Transfer"
}
```

### get_financial_report

Generate financial report for a period.

**Parameters:**
- `report_type` (string): "revenue" or "expenses"
- `start_date` (string, optional): Start date (YYYY-MM-DD)
- `end_date` (string, optional): End date (YYYY-MM-DD)

**Example:**
```javascript
{
  "report_type": "revenue",
  "start_date": "2026-03-01",
  "end_date": "2026-03-31"
}
```

### list_customers

List all customers.

**Parameters:**
- `limit` (number, optional): Maximum results (default: 50)

**Example:**
```javascript
{
  "limit": 100
}
```

### get_invoice_status

Get detailed status of an invoice.

**Parameters:**
- `invoice_id` (number): Invoice ID

**Example:**
```javascript
{
  "invoice_id": 5
}
```

## Testing

```bash
# Start server manually
npm start

# Test authentication (in another terminal)
echo '{"method":"tools/list","params":{}}' | node server.js
```

## Usage with Claude Code

Once configured, Claude can use these tools naturally:

```
User: Create an invoice for John Doe for $500 consulting work

Claude: I'll create that invoice using the Odoo MCP server.
[Uses create_invoice tool]

User: Show me revenue for March 2026

Claude: Let me get that financial report.
[Uses get_financial_report tool]
```

## Troubleshooting

### Authentication Failed

- Verify Odoo is running: `docker-compose ps`
- Check credentials in `.env`
- Ensure user has Accounting access rights in Odoo

### Invoice Creation Fails

- Check Odoo accounting module is installed
- Verify chart of accounts is configured
- Check user permissions

### Connection Refused

- Ensure Odoo container is running
- Check port 8069 is accessible
- Verify ODOO_URL is correct

## Security Notes

- Never commit `.env` file with credentials
- Use strong passwords for Odoo users
- Restrict API user to minimum required permissions
- For production, use HTTPS and proper authentication

## API Reference

This server uses Odoo's JSON-RPC API:
- [Odoo External API Documentation](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)

## License

MIT

---

*Part of Personal AI Employee Hackathon 0 - Gold Tier*
