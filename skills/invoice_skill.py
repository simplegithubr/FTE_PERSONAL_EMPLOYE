"""
Invoice Skill
Creates and manages invoices using Odoo integration
"""
from datetime import datetime
from typing import Dict, Any
try:
    from skills.base_skill import BaseSkill
except ModuleNotFoundError:
    from base_skill import BaseSkill


class InvoiceSkill(BaseSkill):
    """Skill for creating and managing invoices"""

    def __init__(self, vault_path: str, orchestrator=None):
        super().__init__(
            vault_path=vault_path,
            orchestrator=orchestrator,
            name="Invoice",
            description="Create and manage invoices via Odoo",
            version="1.0.0"
        )

    def execute(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create an invoice

        Args:
            task_data: {
                'customer_email': str,
                'amount': float,
                'description': str,
                'items': list (optional),
                'due_date': str (optional)
            }

        Returns:
            Result dictionary with invoice details
        """
        # Validate required fields
        is_valid, error_msg = self.validate_task_data(
            task_data,
            ['customer_email', 'amount', 'description']
        )
        if not is_valid:
            return {
                'success': False,
                'error': error_msg,
                'message': 'Missing required invoice fields'
            }

        customer_email = task_data['customer_email']
        amount = task_data['amount']
        description = task_data['description']

        try:
            self.logger.info(f'Creating invoice for {customer_email}: ${amount}')

            # Create approval request for invoice
            invoice_number = f"INV/{datetime.now().strftime('%Y%m%d%H%M%S')}"

            approval_content = f"""## Invoice Approval

**Invoice Number**: {invoice_number}
**Customer**: {customer_email}
**Amount**: ${amount:.2f}
**Description**: {description}
**Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### Actions
1. Review invoice details
2. Move to `/Approved` to create and send invoice
3. Move to `/Rejected` to cancel

### Invoice Data
```json
{{
  "customer_email": "{customer_email}",
  "amount": {amount},
  "description": "{description}",
  "invoice_number": "{invoice_number}"
}}
```
"""

            filepath = self.create_approval_request(
                action_type='INVOICE',
                content=approval_content,
                priority='high'
            )

            # Log the action
            self.log_action('invoice_approval_created', {
                'customer_email': customer_email,
                'amount': amount,
                'invoice_number': invoice_number,
                'approval_file': filepath.name
            })

            return {
                'success': True,
                'message': f'Invoice approval created: {invoice_number}',
                'data': {
                    'invoice_number': invoice_number,
                    'approval_file': str(filepath),
                    'customer_email': customer_email,
                    'amount': amount
                }
            }

        except Exception as e:
            self.logger.error(f'Invoice creation error: {e}', exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'message': f'Failed to create invoice: {str(e)}'
            }


if __name__ == "__main__":
    # Test the invoice skill
    import os

    # Use actual vault path instead of temporary directory
    vault_path = r"E:\Personal AI Employee Hackathon 0\AI_Employee_Vault"

    print("Testing Invoice Skill...")
    print("-" * 50)
    print(f"Using vault path: {vault_path}")

    # Create required directories if they don't exist
    os.makedirs(os.path.join(vault_path, "Pending_Approval"), exist_ok=True)
    os.makedirs(os.path.join(vault_path, "Logs"), exist_ok=True)

    skill = InvoiceSkill(vault_path=vault_path)

    # Test cases
    test_invoices = [
        {
            'customer_email': 'client@example.com',
            'amount': 5000.00,
            'description': 'Web Development Services - March 2026'
        },
        {
            'customer_email': 'customer@business.com',
            'amount': 1250.50,
            'description': 'Consulting Services - Project Alpha'
        },
        {
            'customer_email': 'buyer@company.com',
            'amount': 750.00,
            'description': 'Monthly Subscription - Premium Plan'
        }
    ]

    for i, invoice_data in enumerate(test_invoices, 1):
        print(f"\nTest {i}:")
        print(f"Customer: {invoice_data['customer_email']}")
        print(f"Amount: ${invoice_data['amount']:.2f}")
        print(f"Description: {invoice_data['description']}")

        result = skill.execute(invoice_data)

        if result['success']:
            data = result['data']
            print(f"Status: SUCCESS")
            print(f"Invoice Number: {data['invoice_number']}")
            print(f"Approval File: {data['approval_file']}")
        else:
            print(f"Status: FAILED")
            print(f"Error: {result['error']}")

    print("\n" + "-" * 50)

    # Check created files
    pending_dir = os.path.join(vault_path, "Pending_Approval")
    approval_files = os.listdir(pending_dir)
    print(f"\nCreated {len(approval_files)} approval request(s) in /Pending_Approval")

    if approval_files:
        print("\nApproval files:")
        for file in approval_files:
            print(f"  - {file}")

    print("\nAll tests completed!")
