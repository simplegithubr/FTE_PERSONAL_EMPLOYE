---
name: odoo-accounting
description: Query Odoo accounting system for business metrics, revenue, expenses, and financial data
---

# Odoo Accounting Integration

Queries Odoo Community Edition for accounting and business data via JSON-RPC API.

## Usage

Get weekly business audit:
```
/odoo-accounting --audit weekly
```

Get revenue summary:
```
/odoo-accounting --revenue --start-date 2024-01-01 --end-date 2024-01-31
```

Get expenses summary:
```
/odoo-accounting --expenses --start-date 2024-01-01 --end-date 2024-01-31
```

Get bank balance:
```
/odoo-accounting --bank-balance
```

Get outstanding invoices:
```
/odoo-accounting --outstanding-invoices
```

## What This Skill Does

1. Connects to Odoo via XML-RPC
2. Authenticates with configured credentials
3. Queries accounting data based on parameters
4. Returns formatted results
5. Logs all queries to audit trail

## Implementation

```python
import os
import sys
import json
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from odoo_mcp_server import OdooMCPServer
from audit_logger import AuditLogger

def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', choices=['weekly', 'monthly'], help='Generate business audit')
    parser.add_argument('--revenue', action='store_true', help='Get revenue summary')
    parser.add_argument('--expenses', action='store_true', help='Get expenses summary')
    parser.add_argument('--bank-balance', action='store_true', help='Get bank balance')
    parser.add_argument('--outstanding-invoices', action='store_true', help='Get outstanding invoices')
    parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    args = parser.parse_args()

    # Load Odoo configuration
    url = os.getenv('ODOO_URL', 'http://localhost:8069')
    db = os.getenv('ODOO_DB', 'ai_employee_db')
    username = os.getenv('ODOO_USERNAME')
    password = os.getenv('ODOO_PASSWORD')

    if not username or not password:
        print("ERROR: ODOO_USERNAME and ODOO_PASSWORD must be set in .env")
        return

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    logger = AuditLogger(vault_path)

    # Initialize Odoo server
    server = OdooMCPServer(url, db, username, password)

    print(f"Connecting to Odoo at {url}...")
    if not server.authenticate():
        print("✗ Authentication failed")
        logger.log_accounting_query(
            query_type='authentication',
            parameters={'url': url, 'db': db},
            result=None,
            success=False
        )
        return

    print("✓ Connected to Odoo")

    # Process request
    result = None
    query_type = None

    if args.audit:
        query_type = f'audit_{args.audit}'
        print(f"\nGenerating {args.audit} business audit...")
        result = server.get_weekly_business_audit()

    elif args.revenue:
        query_type = 'revenue_summary'
        start = args.start_date or (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        end = args.end_date or datetime.now().strftime('%Y-%m-%d')
        print(f"\nGetting revenue summary ({start} to {end})...")
        result = server.get_revenue_summary(start, end)

    elif args.expenses:
        query_type = 'expenses_summary'
        start = args.start_date or (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        end = args.end_date or datetime.now().strftime('%Y-%m-%d')
        print(f"\nGetting expenses summary ({start} to {end})...")
        result = server.get_expenses_summary(start, end)

    elif args.bank_balance:
        query_type = 'bank_balance'
        print("\nGetting bank balance...")
        result = server.get_bank_balance()

    elif args.outstanding_invoices:
        query_type = 'outstanding_invoices'
        print("\nGetting outstanding invoices...")
        result = server.get_outstanding_invoices()

    else:
        print("Error: Must specify an operation (--audit, --revenue, --expenses, etc.)")
        return

    # Display result
    if 'error' in result:
        print(f"\n✗ Error: {result['error']}")
        success = False
    else:
        print("\n" + "=" * 60)
        print("RESULT")
        print("=" * 60)
        print(json.dumps(result, indent=2))
        success = True

    # Log query
    logger.log_accounting_query(
        query_type=query_type,
        parameters={'start_date': args.start_date, 'end_date': args.end_date} if args.start_date else {},
        result=result,
        success=success
    )

if __name__ == '__main__':
    main()
```

## Requirements

- Odoo Community Edition 19+ installed and running
- Odoo database configured with accounting module
- ODOO_URL, ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD in .env

## Available Queries

- **Weekly Business Audit**: Comprehensive business metrics
- **Revenue Summary**: Total revenue for date range
- **Expenses Summary**: Total expenses for date range
- **Bank Balance**: Current bank account balances
- **Outstanding Invoices**: Unpaid customer invoices
- **Subscription Expenses**: Recurring subscription costs

## Notes

- All queries are logged to audit trail
- Requires Odoo server to be accessible
- Uses XML-RPC for communication
- Supports Odoo's JSON-RPC API
