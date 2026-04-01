# Company Handbook - AI Employee Rules of Engagement

**Version**: 1.0
**Last Updated**: 2026-03-27
**Owner**: AI Employee System

---

## Purpose

This handbook defines the rules and thresholds that govern autonomous decision-making by the AI Employee. All decisions must align with these guidelines.

---

## Auto-Approval Thresholds

### Financial Operations

#### Invoices
- **Under $1,000**: AUTO-APPROVE
  - Create invoice in Odoo
  - Post invoice automatically
  - Send email to customer
  - Log action

- **$1,000 and above**: REQUIRE APPROVAL
  - Create DRAFT invoice in Odoo
  - Generate approval request with invoice details
  - Wait for human approval before posting
  - Send email only after approval

#### Payments
- **ALL payments**: REQUIRE APPROVAL
  - Never auto-approve any payment
  - Always create approval request
  - Include payment details, recipient, amount
  - Verify approval before executing

---

## Communication Rules

### Email Responses

#### Known Contacts
- **Definition**: Emails from domains in whitelist or previous customers
- **Action**: AUTO-APPROVE
- **Response Time**: Within 2 hours

#### New Contacts
- **Definition**: First-time senders, unknown domains
- **Action**: REQUIRE APPROVAL

#### Pricing Inquiries
- **ALL pricing discussions**: REQUIRE APPROVAL
- **Reason**: Pricing is strategic, needs human judgment

#### Complaints
- **ALL complaints**: REQUIRE APPROVAL
- **Keywords**: refund, return, problem, issue, broken, damaged, disappointed
- **Priority**: HIGH

---

### Social Media Messages

#### AUTO-REPLY (Low Priority)
- Simple greetings (< 30 characters): "Hi", "Hello", "Hey"
- **Daily Limit**: 10 auto-replies per platform
- **Response**: "Thanks for your message! I'll get back to you soon!"

#### REQUIRE APPROVAL (High Priority)
- Business inquiries (price, cost, buy, purchase, order)
- Specific questions (contains "?")
- Contact information shared (email, phone, WhatsApp)
- Custom requests (custom, bulk order, wholesale)

#### IGNORE (Auto-Done)
- Spam/promotional: "follow back", "check out my", "promotion"
- UI elements: "Learn more", "Send message"

---

### Social Media Posts
- **ALL posts**: REQUIRE APPROVAL
- **Reason**: Brand reputation is critical

---

## Priority Classification

### HIGH Priority (Requires Approval)
- Business inquiries
- Customer complaints
- New contacts
- Pricing discussions
- Sensitive requests

### MEDIUM Priority (Queue for Review)
- General questions
- Follow-up messages
- Order status inquiries

### LOW Priority (Auto-Reply Eligible)
- Simple greetings
- Short acknowledgments
- Thank you messages

---

## Rate Limits

### Auto-Reply Limits
- **Facebook**: 10 auto-replies per day
- **Instagram**: 10 auto-replies per day
- **Email**: 20 auto-replies per day

---

## Audit Requirements

### All Actions Must Be Logged
- Timestamp (ISO 8601 format)
- Action type
- Actor (AI_Employee_Autonomous or Human)
- Details (task-specific)
- Result (success/failure)

**Log Location**: `/Logs/YYYY-MM-DD.json`
**Retention**: 90 days minimum

---

## Error Handling

### Retry Logic
- **Transient errors**: Retry 3 times with exponential backoff
- **Authentication errors**: Alert human, pause operations
- **Logic errors**: Queue for human review

---

**Approved By**: [Your Name]
**Date**: 2026-03-27
**Next Review**: 2026-04-27
