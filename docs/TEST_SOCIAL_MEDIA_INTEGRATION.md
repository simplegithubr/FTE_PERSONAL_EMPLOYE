# Testing Social Media Integration for Invoices

## Current Status
✅ Code implemented in `orchestrator_gold.py`
✅ Invoice INV/2026/00011 created ($750)
⚠️ Social media posts not created (old orchestrator instance processed it)

## How to Test

### Step 1: Stop All Orchestrators
```bash
# Kill any running Python processes
tasklist | findstr python
taskkill /F /PID <process_id>
```

### Step 2: Create Test Invoice Request
```bash
# Create file in Needs_Action folder
E:\Personal AI Employee Hackathon 0\AI_Employee_Vault\Needs_Action\EMAIL_TEST_SOCIAL_850.md
```

Content:
```markdown
---
type: email
from: socialtest@example.com
subject: Invoice for Social Media Test
created: 2026-03-30T19:00:00
priority: high
---

## Email Details

**From**: socialtest@example.com
**Subject**: Invoice for Social Media Test

### Preview

Please send invoice for $850 for services rendered.

Thank you!
```

### Step 3: Start Fresh Orchestrator
```bash
cd "E:\Personal AI Employee Hackathon 0"
python orchestrator_gold.py
```

### Step 4: Wait 2 Minutes
The orchestrator processes Needs_Action every 2 minutes.

### Step 5: Check Results

**Expected in /Pending_Approval/**:
- `FACEBOOK_POST_Invoice_INV-2026-00012_*.md`
- `LINKEDIN_POST_Invoice_INV-2026-00012_*.md`
- `INSTAGRAM_POST_Invoice_INV-2026-00012_*.md`

**Expected in /Done/**:
- `EMAIL_TEST_SOCIAL_850.md`

**Expected in Odoo**:
- Invoice INV/2026/00012 created and posted

**Expected Email**:
- Email sent to socialtest@example.com

## Code Changes Summary

### Location: orchestrator_gold.py:678-730

**Added email sending to auto-approved invoices**:
```python
# Send email to customer
email_sent = False
if self.gmail_sender:
    try:
        logger.info(f"📧 Sending invoice email to: {customer_email}")
        email_body = f"""Dear Customer,

Thank you for your business. Please find your invoice details below:

Invoice Number: {invoice_number}
Amount: ${invoice['amount_total']}
Status: Posted

Please process the payment at your earliest convenience.

Best regards,
AI Employee"""

        success = self.gmail_sender.send_email(
            to=customer_email,
            subject=f"Invoice {invoice_number} - ${invoice['amount_total']}",
            body=email_body
        )
        if success:
            logger.info(f"✅ Email sent successfully to {customer_email}")
            email_sent = True
```

**Added social media posting**:
```python
# Post to social media if email was sent
if email_sent:
    self._post_invoice_to_social_media(
        invoice_id=invoice_number,
        customer_email=customer_email,
        amount=str(invoice['amount_total'])
    )
```

### Location: orchestrator_gold.py:1514-1680

**New method: _post_invoice_to_social_media()**
- Creates 3 social media post approval files
- Uses SocialPostSkill if available
- Falls back to manual approval file creation
- Anonymizes customer email for privacy
- Generates AI image prompt for Instagram

## Benefits

✅ **Automatic social proof** - Every invoice becomes a business update
✅ **Multi-platform presence** - Facebook, LinkedIn, Instagram
✅ **AI-generated visuals** - Professional images for Instagram
✅ **Human-in-the-loop** - All posts require approval before publishing
✅ **Privacy-conscious** - Customer data anonymized
✅ **Fully integrated** - Works seamlessly with existing workflow

## Troubleshooting

### No social media posts created?
- Check if email was sent successfully (Gmail sender initialized?)
- Check orchestrator logs for errors
- Verify SocialPostSkill is loaded

### Posts not appearing in /Pending_Approval/?
- Check /Logs/2026-03-30.json for action logs
- Look for "social_post_approval_created" entries

### Email not sent?
- Run `python gmail_sender.py` to authenticate
- Check GMAIL_CREDENTIALS_PATH in .env
- Verify token_sender.json exists

## Next Steps

1. Test with fresh orchestrator restart
2. Verify all 3 social media posts are created
3. Review and approve posts
4. Confirm posts are published to platforms
5. Monitor engagement and adjust content as needed
