# Complete Workflow - Customer to Sale to Marketing

## 🔥 The Complete Cycle

```
Customer Message (FB/Instagram)
        ↓
AI Detection & Reply
        ↓
Human Approval
        ↓
Reply Sent
        ↓
Order Detected
        ↓
Odoo Invoice Created
        ↓
Invoice Sent to Customer
        ↓
Payment Received
        ↓
Order Fulfilled
        ↓
Success Posts (FB + Instagram)
        ↓
More Customers See Posts 🔥
        ↓
[CYCLE REPEATS]
```

---

## Step-by-Step Testing Checklist

### ✅ Step 1: Customer Message
**Action:** Send message to your Facebook Page
- Open Facebook on phone
- Search "Kinzaa's Bazar"
- Send: "Blue dress available hai? Price kya hai?"

**Verify:**
```bash
python test_fb_page_watcher.py
```
**Expected:** "Found 1 new message"

---

### ✅ Step 2: AI Reply Generation
**Action:** Create reply draft

**Manual:**
```bash
# Check message
ls AI_Employee_Vault/Needs_Action/FBPAGE_MSG_*.md

# Create reply draft (copy template below)
# Save to: AI_Employee_Vault/Pending_Approval/FBPAGE_REPLY_[timestamp].md
```

**Reply Template:**
```markdown
---
type: facebook_page_reply
sender_id: [copy from message file]
conversation_id: [copy from message file]
status: pending_approval
---

### Proposed Reply
Hello! 👋

Yes, blue dress available hai!

Price: Rs. 1,500
Sizes: S, M, L, XL

Order karne ke liye:
- Size batayein
- Delivery address share karein
- Payment: COD ya bank transfer

Kya aap order confirm karna chahte hain?

Thank you! 🛍️
```

---

### ✅ Step 3: Approve & Send Reply
**Action:**
```bash
# Approve
mv AI_Employee_Vault/Pending_Approval/FBPAGE_REPLY_*.md AI_Employee_Vault/Approved/

# Send
python facebook_page_poster.py process
```

**Verify:** Check phone - customer got reply!

---

### ✅ Step 4: Customer Confirms Order
**Action:** Send order confirmation from phone
- "Yes! Size M chahiye. Address: 123 Main Street, Karachi. COD please."

**Detect:**
```bash
python test_fb_page_watcher.py
```

---

### ✅ Step 5: Detect Order
**Action:**
```bash
python detect_orders.py
```

**Expected:**
```
🎉 ORDER DETECTED!
   Size: M
   Address: 123 Main Street, Karachi
   Payment: COD
   ✓ Order file created
```

---

### ✅ Step 6: Create Odoo Invoice
**Action:**
```bash
python create_odoo_invoice.py
```

**Expected:**
```
✓ Authenticated with Odoo
✓ Invoice created: ID 123
✓ Order moved to Done
```

**Note:** If Odoo not running, this will fail. That's OK for testing - you can skip to next step.

---

### ✅ Step 7: Send Invoice to Customer
**Action:**
```bash
python send_invoice_message.py
```

**Then approve and send:**
```bash
# Edit draft with correct customer_id and conversation_id
# Move to Approved
mv AI_Employee_Vault/Pending_Approval/FBPAGE_INVOICE_MSG_*.md AI_Employee_Vault/Approved/

# Send
python facebook_page_poster.py process
```

**Verify:** Customer receives invoice message on Facebook!

---

### ✅ Step 8: Mark Order Fulfilled
**Action:**
```bash
python mark_order_fulfilled.py
```

**Expected:**
```
✓ Order marked as fulfilled
✓ Facebook success post draft created
✓ Instagram success post draft created
```

---

### ✅ Step 9: Post Success Stories
**Action:**
```bash
# Review drafts
ls AI_Employee_Vault/Pending_Approval/*SUCCESS*.md

# Approve Facebook post
mv AI_Employee_Vault/Pending_Approval/FBPAGE_POST_SUCCESS_*.md AI_Employee_Vault/Approved/

# Post to Facebook
python facebook_page_poster.py process
```

**For Instagram:**
```bash
# Approve Instagram post
mv AI_Employee_Vault/Pending_Approval/INSTAGRAM_POST_SUCCESS_*.md AI_Employee_Vault/Approved/

# Post to Instagram
python instagram_poster.py process
```

**Verify:**
- Check Facebook Page - success post is live!
- Check Instagram - success post is live!

---

### ✅ Step 10: More Customers! 🔥

**What Happens:**
- People see your success posts
- They get interested
- They message your Page
- **CYCLE REPEATS FROM STEP 1!**

---

## Quick Test (Without Odoo)

If you want to test quickly without Odoo:

```bash
# 1. Send message to Page (phone)
# 2. Detect message
python test_fb_page_watcher.py

# 3. Create & send reply
# (manual draft creation + approve + process)

# 4. Customer confirms order (phone)
# 5. Detect order
python detect_orders.py

# 6. Skip Odoo, go straight to success posts
python mark_order_fulfilled.py

# 7. Approve and post success stories
python facebook_page_poster.py process
```

---

## Automation Scripts Created

| Script | Purpose |
|--------|---------|
| `facebook_page_watcher.py` | Monitor Page messages/comments |
| `facebook_page_poster.py` | Post to Page & send replies |
| `test_fb_page_watcher.py` | Quick test - check for messages |
| `detect_orders.py` | Detect orders from messages |
| `create_odoo_invoice.py` | Create invoice in Odoo |
| `send_invoice_message.py` | Send invoice to customer |
| `mark_order_fulfilled.py` | Mark complete & create success posts |
| `check_fb_permissions.py` | Verify token & permissions |
| `refresh_facebook_token.py` | Refresh expired token |

---

## 24/7 Automation Setup

### Run Watcher Continuously
```bash
# Windows (PowerShell - keep window open)
python facebook_page_watcher.py

# Or use PM2 (recommended)
pm2 start facebook_page_watcher.py --name fb-watcher --interpreter python3
pm2 save
pm2 startup
```

### Auto-Process Approved Items (Every 5 min)
**Windows Task Scheduler:**
- Program: `python`
- Arguments: `E:\Personal AI Employee Hackathon 0\facebook_page_poster.py process`
- Trigger: Every 5 minutes
- Start in: `E:\Personal AI Employee Hackathon 0`

---

## Success Metrics

After running for 1 week, you should see:

- ✅ Messages detected automatically
- ✅ AI replies sent (with approval)
- ✅ Orders detected from conversations
- ✅ Invoices created in Odoo
- ✅ Success posts attracting new customers
- ✅ **More sales with less manual work!**

---

## Troubleshooting

**No messages detected:**
- Check token: `python check_fb_permissions.py`
- Send test message from different account

**Reply not sending:**
- Check sender_id and conversation_id in draft
- Verify token has `pages_messaging` permission

**Order not detected:**
- Check message contains: size, address, or confirmation keywords
- Adjust detection logic in `detect_orders.py`

**Odoo connection failed:**
- Verify Odoo is running: http://localhost:8069
- Check credentials in .env file

**Token expired:**
- Run: `python refresh_facebook_token.py <new_token>`

---

## Next Level Features (Optional)

1. **AI Auto-Reply** - Simple queries answered automatically
2. **WhatsApp Integration** - Same workflow for WhatsApp
3. **Payment Gateway** - Accept online payments
4. **Inventory Sync** - Auto-update stock in Odoo
5. **Analytics Dashboard** - Track sales, response time, conversion rate
6. **Multi-Language** - Support Urdu, English, etc.

---

## Support Files

- Setup Guide: `docs/FACEBOOK_PAGE_SETUP_COMPLETE.md`
- Token Guide: `docs/FACEBOOK_TOKEN_REFRESH_GUIDE.md`
- Agent Skills: `.claude/skills/facebook-page-*.md`

---

**🎉 Your AI Employee is Ready!**

Test the complete workflow and watch your business grow on autopilot! 🚀
