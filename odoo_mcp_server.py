"""
Odoo MCP Server - Gold Tier Requirement
Provides Model Context Protocol interface to Odoo Community Edition
Uses Odoo's JSON-RPC API for accounting and business data integration
"""

import json
import xmlrpc.client
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class OdooMCPServer:
    """MCP Server for Odoo Community Edition integration"""

    def __init__(self, url: str, db: str, username: str, password: str):
        """
        Initialize Odoo connection

        Args:
            url: Odoo server URL (e.g., http://localhost:8069)
            db: Database name
            username: Odoo username
            password: Odoo password
        """
        self.url = url
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.models = None
        self.common = None

    def authenticate(self) -> bool:
        """Authenticate with Odoo server"""
        try:
            self.common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            self.uid = self.common.authenticate(self.db, self.username, self.password, {})

            if self.uid:
                self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
                return True
            return False
        except Exception as e:
            print(f"Authentication failed: {e}")
            return False

    def execute_kw(self, model: str, method: str, args: List, kwargs: Dict = None) -> Any:
        """Execute Odoo model method"""
        if not self.uid:
            raise Exception("Not authenticated. Call authenticate() first.")

        kwargs = kwargs or {}
        return self.models.execute_kw(
            self.db, self.uid, self.password,
            model, method, args, kwargs
        )

    # ==================== ACCOUNTING QUERIES ====================

    def get_revenue_summary(self, start_date: str, end_date: str) -> Dict:
        """
        Get revenue summary for date range

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            Dict with total revenue, count, and breakdown
        """
        try:
            # Search for invoice lines in date range
            invoices = self.execute_kw(
                'account.move',
                'search_read',
                [[
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('invoice_date', '>=', start_date),
                    ('invoice_date', '<=', end_date)
                ]],
                {'fields': ['name', 'invoice_date', 'amount_total', 'partner_id']}
            )

            total_revenue = sum(inv['amount_total'] for inv in invoices)

            return {
                'start_date': start_date,
                'end_date': end_date,
                'total_revenue': total_revenue,
                'invoice_count': len(invoices),
                'invoices': invoices
            }
        except Exception as e:
            return {'error': str(e)}

    def get_expenses_summary(self, start_date: str, end_date: str) -> Dict:
        """Get expenses summary for date range"""
        try:
            bills = self.execute_kw(
                'account.move',
                'search_read',
                [[
                    ('move_type', '=', 'in_invoice'),
                    ('state', '=', 'posted'),
                    ('invoice_date', '>=', start_date),
                    ('invoice_date', '<=', end_date)
                ]],
                {'fields': ['name', 'invoice_date', 'amount_total', 'partner_id']}
            )

            total_expenses = sum(bill['amount_total'] for bill in bills)

            return {
                'start_date': start_date,
                'end_date': end_date,
                'total_expenses': total_expenses,
                'bill_count': len(bills),
                'bills': bills
            }
        except Exception as e:
            return {'error': str(e)}

    def get_bank_balance(self) -> Dict:
        """Get current bank account balances"""
        try:
            accounts = self.execute_kw(
                'account.account',
                'search_read',
                [[('account_type', '=', 'asset_cash')]],
                {'fields': ['name', 'code', 'current_balance']}
            )

            total_balance = sum(acc.get('current_balance', 0) for acc in accounts)

            return {
                'total_balance': total_balance,
                'accounts': accounts
            }
        except Exception as e:
            return {'error': str(e)}

    def get_outstanding_invoices(self) -> Dict:
        """Get unpaid customer invoices"""
        try:
            invoices = self.execute_kw(
                'account.move',
                'search_read',
                [[
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('payment_state', 'in', ['not_paid', 'partial'])
                ]],
                {'fields': ['name', 'invoice_date', 'invoice_date_due', 'amount_total', 'amount_residual', 'partner_id']}
            )

            total_outstanding = sum(inv['amount_residual'] for inv in invoices)

            return {
                'total_outstanding': total_outstanding,
                'invoice_count': len(invoices),
                'invoices': invoices
            }
        except Exception as e:
            return {'error': str(e)}

    def get_subscription_expenses(self, start_date: str, end_date: str) -> Dict:
        """Get recurring subscription expenses"""
        try:
            # Look for recurring bills/expenses
            bills = self.execute_kw(
                'account.move',
                'search_read',
                [[
                    ('move_type', '=', 'in_invoice'),
                    ('state', '=', 'posted'),
                    ('invoice_date', '>=', start_date),
                    ('invoice_date', '<=', end_date)
                ]],
                {'fields': ['name', 'invoice_date', 'amount_total', 'partner_id', 'ref']}
            )

            # Identify recurring patterns (same partner, similar amounts)
            subscriptions = {}
            for bill in bills:
                partner_name = bill['partner_id'][1] if bill['partner_id'] else 'Unknown'
                if partner_name not in subscriptions:
                    subscriptions[partner_name] = []
                subscriptions[partner_name].append(bill)

            # Filter to only recurring (2+ occurrences)
            recurring = {k: v for k, v in subscriptions.items() if len(v) >= 2}

            total_subscription_cost = sum(
                sum(b['amount_total'] for b in bills)
                for bills in recurring.values()
            )

            return {
                'start_date': start_date,
                'end_date': end_date,
                'total_subscription_cost': total_subscription_cost,
                'subscription_count': len(recurring),
                'subscriptions': recurring
            }
        except Exception as e:
            return {'error': str(e)}

    # ==================== BUSINESS AUDIT QUERIES ====================

    def get_weekly_business_audit(self) -> Dict:
        """Generate comprehensive weekly business audit"""
        try:
            # Calculate date ranges
            today = datetime.now()
            week_start = (today - timedelta(days=today.weekday())).strftime('%Y-%m-%d')
            week_end = today.strftime('%Y-%m-%d')
            month_start = today.replace(day=1).strftime('%Y-%m-%d')

            # Gather all metrics
            revenue_week = self.get_revenue_summary(week_start, week_end)
            revenue_month = self.get_revenue_summary(month_start, week_end)
            expenses_week = self.get_expenses_summary(week_start, week_end)
            expenses_month = self.get_expenses_summary(month_start, week_end)
            bank_balance = self.get_bank_balance()
            outstanding = self.get_outstanding_invoices()
            subscriptions = self.get_subscription_expenses(month_start, week_end)

            return {
                'audit_date': today.isoformat(),
                'period': {
                    'week_start': week_start,
                    'week_end': week_end,
                    'month_start': month_start
                },
                'revenue': {
                    'week': revenue_week.get('total_revenue', 0),
                    'month': revenue_month.get('total_revenue', 0),
                    'week_invoice_count': revenue_week.get('invoice_count', 0)
                },
                'expenses': {
                    'week': expenses_week.get('total_expenses', 0),
                    'month': expenses_month.get('total_expenses', 0),
                    'week_bill_count': expenses_week.get('bill_count', 0)
                },
                'profit': {
                    'week': revenue_week.get('total_revenue', 0) - expenses_week.get('total_expenses', 0),
                    'month': revenue_month.get('total_revenue', 0) - expenses_month.get('total_expenses', 0)
                },
                'cash': {
                    'bank_balance': bank_balance.get('total_balance', 0),
                    'outstanding_receivables': outstanding.get('total_outstanding', 0)
                },
                'subscriptions': {
                    'monthly_cost': subscriptions.get('total_subscription_cost', 0),
                    'count': subscriptions.get('subscription_count', 0)
                }
            }
        except Exception as e:
            return {'error': str(e)}

    # ==================== MCP PROTOCOL METHODS ====================

    def handle_request(self, request: Dict) -> Dict:
        """
        Handle MCP protocol request

        Request format:
        {
            "method": "get_revenue_summary",
            "params": {"start_date": "2024-01-01", "end_date": "2024-01-31"}
        }
        """
        method = request.get('method')
        params = request.get('params', {})

        # Map method names to functions
        methods = {
            'get_revenue_summary': self.get_revenue_summary,
            'get_expenses_summary': self.get_expenses_summary,
            'get_bank_balance': self.get_bank_balance,
            'get_outstanding_invoices': self.get_outstanding_invoices,
            'get_subscription_expenses': self.get_subscription_expenses,
            'get_weekly_business_audit': self.get_weekly_business_audit
        }

        if method not in methods:
            return {'error': f'Unknown method: {method}'}

        try:
            result = methods[method](**params)
            return {'result': result}
        except Exception as e:
            return {'error': str(e)}


def main():
    """Test Odoo MCP Server"""
    url = os.getenv('ODOO_URL', 'http://localhost:8069')
    db = os.getenv('ODOO_DB', 'ai_employee_db')
    username = os.getenv('ODOO_USERNAME')
    password = os.getenv('ODOO_PASSWORD')

    if not username or not password:
        print("ERROR: ODOO_USERNAME and ODOO_PASSWORD must be set in .env")
        return

    print("=" * 60)
    print("Odoo MCP Server - Gold Tier")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"Database: {db}")
    print(f"Username: {username}")
    print("=" * 60)

    server = OdooMCPServer(url, db, username, password)

    print("\nAuthenticating...")
    if server.authenticate():
        print("✓ Authentication successful")

        # Test weekly business audit
        print("\nGenerating weekly business audit...")
        audit = server.get_weekly_business_audit()

        if 'error' in audit:
            print(f"✗ Error: {audit['error']}")
        else:
            print("\n" + "=" * 60)
            print("WEEKLY BUSINESS AUDIT")
            print("=" * 60)
            print(json.dumps(audit, indent=2))
    else:
        print("✗ Authentication failed")
        print("Make sure Odoo is running and credentials are correct")


if __name__ == '__main__':
    main()
