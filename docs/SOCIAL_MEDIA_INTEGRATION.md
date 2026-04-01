# Social Media Integration for Invoices

## Overview
When an invoice email is sent successfully, the system automatically creates social media posts for Facebook, LinkedIn, and Instagram.

## Workflow

### 1. Invoice Created & Email Sent
- Invoice generated in Odoo
- Email sent to customer
- Email delivery confirmed ✅

### 2. Automatic Social Media Posts
After successful email delivery, the system creates 3 approval files:

#### Facebook Post
- **File**: `FACEBOOK_POST_Invoice_{invoice_id}_{timestamp}.md`
- **Location**: `/Pending_Approval/`
- **Content**: Invoice announcement with amount and status
- **Action**: Move to `/Approved` to publish

#### LinkedIn Post
- **File**: `LINKEDIN_POST_Invoice_{invoice_id}_{timestamp}.md`
- **Location**: `/Pending_Approval/`
- **Content**: Professional business update
- **Action**: Move to `/Approved` to publish

#### Instagram Post
- **File**: `INSTAGRAM_POST_Invoice_{invoice_id}_{timestamp}.md`
- **Location**: `/Pending_Approval/`
- **Content**: Invoice announcement + AI-generated image
- **Image Prompt**: "Professional invoice document with ${amount} amount, modern business aesthetic, clean design, blue and white color scheme"
- **Action**: Move to `/Approved` to generate image and publish

## Post Content Template

```
🎉 New Invoice Generated!

Invoice #{invoice_id} has been successfully created and sent.

💰 Amount: ${amount}
📧 Status: Sent to customer
✅ Payment pending

Thank you for your business!

#Business #Invoice #ProfessionalServices #Entrepreneurship
```

## Privacy & Security
- Customer email is anonymized in posts (only first part shown)
- No sensitive customer information is shared publicly
- All posts require human approval before publishing

## How to Test

1. Create an invoice request in `/Needs_Action/`:
   ```
   EMAIL_20260330_test_invoice.md

   From: customer@example.com
   Subject: Invoice Request

   Please send invoice for $500
   ```

2. Wait for orchestrator to process (auto-approves < $1000)

3. Check `/Pending_Approval/` for 3 new files:
   - `FACEBOOK_POST_Invoice_*`
   - `LINKEDIN_POST_Invoice_*`
   - `INSTAGRAM_POST_Invoice_*`

4. Review and move to `/Approved/` to publish

## Technical Details

### Code Location
- **File**: `orchestrator_gold.py`
- **Function**: `_post_invoice_to_social_media()`
- **Trigger**: After successful email sending
- **Line**: ~1498

### Integration Points
- Uses `SocialPostSkill` if available (Agent Skills)
- Falls back to manual approval file creation
- Integrates with `ImageGenerationSkill` for Instagram
- Posts processed by existing social media posters

### Configuration
No additional configuration needed. Works automatically when:
- Gmail sender is initialized
- Invoice email sent successfully
- Social media credentials configured in `.env`

## Benefits

✅ Automatic social proof of business activity
✅ Consistent brand presence across platforms
✅ AI-generated professional images for Instagram
✅ Human-in-the-loop approval for safety
✅ Privacy-conscious (customer data anonymized)
✅ Fully integrated with existing workflow

## Future Enhancements

- [ ] Customize post content per platform
- [ ] Add Twitter/X integration
- [ ] Schedule posts for optimal engagement times
- [ ] A/B test different post formats
- [ ] Analytics tracking for post performance
