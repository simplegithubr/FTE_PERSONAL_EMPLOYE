# Updated Workflow - Artwork Business Edition

## 🎨 What's Fixed

### ✅ Problem 1: Artwork-Specific Replies (Not Dress)
**Solution:** `generate_artwork_replies.py`
- Detects inquiry type (price, order, customization)
- Generates context-aware replies for artwork business
- Mentions: handmade art, sizes (12x16, 18x24, 24x36), customization options

### ✅ Problem 2: Instagram Image Posting
**Solution:** `sync_fb_to_instagram.py`
- Automatically creates Instagram post when Facebook post is created
- Prompts for image URL before posting
- Same content on both platforms

### ✅ Problem 3: Odoo Integration (Docker Ready)
**Solution:** `create_odoo_artwork_invoice.py`
- Works with Odoo in Docker
- Creates customers automatically
- Generates invoices for artwork orders
- Sends invoice details to customer via Facebook

---

## 🚀 Complete Updated Workflow

```
Customer Message (FB Page)
        ↓
✅ Watcher Detects Message
        ↓
✅ AI Generates ARTWORK Reply (not dress!)
        ↓
Human Reviews & Approves
        ↓
✅ Reply Sent to Customer
        ↓
Customer Confirms Order
        ↓
✅ Order Detected
        ↓
✅ Odoo Invoice Created (Docker)
        ↓
✅ Invoice Sent to Customer
        ↓
✅ Success Post Created (FB + Instagram)
        ↓
Human Adds Image URL for Instagram
        ↓
✅ Posts Published (FB + Instagram with image)
        ↓
🔥 More Customers See & Order!
```

---

## 📝 Step-by-Step Usage

### Step 1: Monitor Messages
```bash
python facebook_page_watcher.py
```
Continuously monitors Facebook Page for messages.

---

### Step 2: Generate Artwork Replies (NEW!)
```bash
python generate_artwork_replies.py
```

**What it does:**
- Reads all messages in `/Needs_Action`
- Detects inquiry type (price, order, customization)
- Generates appropriate artwork reply
- Creates draft in `/Pending_Approval`

**Reply Types:**
- **Price Inquiry:** Shows sizes (12x16, 18x24, 24x36) with prices
- **Order Inquiry:** Asks for size, customization, address, payment
- **Customization:** Explains custom colors, text, styles
- **General:** Overview of artwork offerings

---

### Step 3: Review & Approve Replies
```bash
# Check drafts
ls AI_Employee_Vault/Pending_Approval/FBPAGE_REPLY_*.md

# Edit if needed (optional)
notepad "AI_Employee_Vault/Pending_Approval/FBPAGE_REPLY_*.md"

# Approve
move "AI_Employee_Vault\Pending_Approval\FBPAGE_REPLY_*.md" "AI_Employee_Vault\Approved\"
```

---

### Step 4: Send Approved Replies
```bash
python facebook_page_poster.py process
```
Sends all approved replies to customers.

---

### Step 5: Detect Orders
```bash
python detect_orders.py
```
Scans messages for order confirmations (size, address, payment method).

---

### Step 6: Create Odoo Invoice (NEW!)
```bash
python create_odoo_artwork_invoice.py
```

**Requirements:**
- Odoo running in Docker
- Credentials in `.env` file

**What it does:**
- Connects to Odoo
- Creates/finds customer
- Creates invoice with artwork details
- Generates invoice message draft for customer

**Check Docker:**
```bash
docker ps | grep odoo
```

---

### Step 7: Send Invoice to Customer
```bash
# Edit invoice message with correct sender_id and conversation_id
notepad "AI_Employee_Vault/Pending_Approval/FBPAGE_INVOICE_MSG_*.md"

# Approve
move "AI_Employee_Vault\Pending_Approval\FBPAGE_INVOICE_MSG_*.md" "AI_Employee_Vault\Approved\"

# Send
python facebook_page_poster.py process
```

---

### Step 8: Create Success Posts
```bash
python mark_order_fulfilled.py
```
Creates Facebook and Instagram success post drafts.

---

### Step 9: Sync to Instagram with Image (NEW!)
```bash
python sync_fb_to_instagram.py
```

**What it does:**
- Finds Facebook post drafts
- Creates matching Instagram post drafts
- Prompts for image URL

**Then:**
```bash
# Edit Instagram post and add image URL
notepad "AI_Employee_Vault/Pending_Approval/INSTAGRAM_POST_SYNC_*.md"

# Add line like:
# ### Image URL
# https://example.com/artwork-image.jpg
```

---

### Step 10: Publish Posts
```bash
# Approve Facebook post
move "AI_Employee_Vault\Pending_Approval\FBPAGE_POST_*.md" "AI_Employee_Vault\Approved\"

# Approve Instagram post (with image URL added)
move "AI_Employee_Vault\Pending_Approval\INSTAGRAM_POST_*.md" "AI_Employee_Vault\Approved\"

# Publish Facebook
python facebook_page_poster.py process

# Publish Instagram
python instagram_poster.py process
```

---

## 🎯 Quick Test - Artwork Reply

Test the new artwork reply generator:

```bash
# Generate replies for existing messages
python generate_artwork_replies.py
```

**Expected Output:**
```
Found 5 message(s) to process
Processing: FBPAGE_MSG_20260325_142400_366299_Unknown.md
✓ Reply draft created: FBPAGE_REPLY_20260325_143000.md
```

**Check the reply:**
```bash
cat "AI_Employee_Vault/Pending_Approval/FBPAGE_REPLY_*.md"
```

Should mention:
- ✅ Handmade artwork (not dress!)
- ✅ Sizes: 12x16, 18x24, 24x36
- ✅ Prices: Rs. 1,200 / 2,000 / 3,500
- ✅ Customization options
- ✅ Kinzaa's Bazar branding

---

## 🐳 Odoo Docker Setup

If Odoo not running, start it:

```bash
# Check if running
docker ps | grep odoo

# If not running, start container
docker start odoo-container-name

# Or run new container
docker run -d -p 8069:8069 --name odoo odoo:17.0
```

**Access Odoo:**
- URL: http://localhost:8069
- Create database: `ai_employee_db`
- Set admin password
- Update `.env` with credentials

---

## 📋 Updated Scripts Summary

| Script | Purpose | When to Use |
|--------|---------|-------------|
| `facebook_page_watcher.py` | Monitor messages | Run 24/7 |
| `generate_artwork_replies.py` | **NEW** - Artwork replies | After new messages |
| `facebook_page_poster.py` | Send replies & posts | After approvals |
| `detect_orders.py` | Find orders in messages | After customer confirms |
| `create_odoo_artwork_invoice.py` | **NEW** - Odoo invoices | After order detected |
| `mark_order_fulfilled.py` | Create success posts | After order complete |
| `sync_fb_to_instagram.py` | **NEW** - FB → Instagram | Before posting |
| `instagram_poster.py` | Post to Instagram | After image added |

---

## 🔧 Environment Variables (.env)

Make sure these are set:

```bash
# Vault
VAULT_PATH=E:\Personal AI Employee Hackathon 0\AI_Employee_Vault

# Facebook Page
FACEBOOK_PAGE_ID=1034464899752623
INSTAGRAM_ACCESS_TOKEN=your_token_here

# Odoo (Docker)
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_USERNAME=admin
ODOO_PASSWORD=your_odoo_password
```

---

## ✅ Testing Checklist

- [ ] Generate artwork reply (not dress)
- [ ] Reply mentions correct products (artwork, not dress)
- [ ] Reply mentions correct sizes (12x16, 18x24, 24x36)
- [ ] Odoo connection works
- [ ] Invoice created in Odoo
- [ ] Instagram post includes image URL
- [ ] Both FB and Instagram posts published

---

## 🎨 Business-Specific Customization

**Product Details (in replies):**
- Small: 12x16 inches - Rs. 1,200
- Medium: 18x24 inches - Rs. 2,000
- Large: 24x36 inches - Rs. 3,500

**Customization Options:**
- Custom colors
- Personalized text/quotes
- Different art styles (floral, abstract, calligraphy)
- Custom sizes

**Delivery:**
- 5-7 business days
- Across Pakistan

**Payment:**
- COD
- JazzCash / EasyPaisa
- Bank Transfer

---

## 🚀 Next Steps

1. **Test artwork reply generator:**
   ```bash
   python generate_artwork_replies.py
   ```

2. **Test Odoo connection:**
   ```bash
   python create_odoo_artwork_invoice.py
   ```

3. **Set up 24/7 automation:**
   ```bash
   pm2 start facebook_page_watcher.py --name fb-watcher --interpreter python3
   ```

4. **Add images for Instagram posts**

---

**All fixed! Ready to test? 🎨**
