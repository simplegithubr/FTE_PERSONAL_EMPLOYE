---
type: plan
task: Process XYZ Corp Invoice
created: 2026-03-23T22:37:00
status: in_progress
priority: high
---

# Plan: Process XYZ Corp Invoice

## Task Summary
Create and send invoice for XYZ Corp - $5,000

## Source
- **File**: new_invoice.txt
- **Location**: Drop_Folder
- **Detected**: 2026-03-23T22:29:14

## Steps to Complete

### 1. Verify Invoice Details ✓
- [x] Client: XYZ Corp
- [x] Amount: $5,000
- [x] Check Company_Handbook for invoicing rules

### 2. Create Invoice (Requires Approval)
- [ ] Generate invoice using Odoo MCP server
- [ ] Include standard payment terms (Net 30)
- [ ] Add company details from Accounting/Rates.md

### 3. Get Approval
- [ ] Create approval request in Pending_Approval
- [ ] Wait for human review
- [ ] Adjust if needed

### 4. Send Invoice
- [ ] Send via email using Email MCP
- [ ] Log action in Logs folder
- [ ] Move task to Done

## Notes
- Per Company_Handbook: All invoices require approval before sending
- Follow-up reminder: 7 days after due date
- Payment terms: Net 30 days

## Next Action
Create invoice approval request in Pending_Approval folder.
