# Odoo Setup - Step by Step Guide

## Current Status
✅ Odoo containers running (Up 2+ hours)
✅ Database exists: `ai_employee_db`
✅ Web interface accessible: http://localhost:8069

## Step 1: Access Odoo Web Interface

1. Open your browser and go to: **http://localhost:8069**

2. You should see the Odoo login page

3. Login with these credentials:
   - **Email**: sagarkshaikh@gmail.com
   - **Password**: 1234
   - **Database**: ai_employee_db

## Step 2: Install Accounting Module

Once logged in:

1. Click on **Apps** in the top menu
2. Search for **"Accounting"** or **"Invoicing"**
3. Click **Install** on the Accounting app
4. Wait 1-2 minutes for installation

## Step 3: Configure Company Information

After Accounting is installed:

1. Go to **Settings** (gear icon)
2. Click **General Settings**
3. Under **Companies**, click **Update Info**
4. Fill in:
   - Company Name: Your Business Name
   - Address: Your business address
   - Phone: Your phone number
   - Email: Your business email
   - Tax ID: Your tax ID (if applicable)
5. Click **Save**

## Step 4: Test Invoice Creation via Web Interface

1. Go to **Accounting** → **Customers** → **Invoices**
2. Click **Create**
3. Fill in:
   - **Customer**: Click "Create and Edit" to add a test customer
     - Name: Test Client
     - Email: testclient@example.com
   - **Invoice Lines**: Click "Add a line"
     - Product: Consulting Services
     - Quantity: 1
     - Unit Price: 500
4. Click **Save**
5. Click **Confirm** to finalize the invoice

## Step 5: Test MCP Server Connection

Once you've completed the web setup, I'll test the MCP server by creating an invoice programmatically.

---

## Quick Access

- **Odoo URL**: http://localhost:8069
- **Username**: sagarkshaikh@gmail.com
- **Password**: 1234
- **Database**: ai_employee_db

---

**Let me know when you've completed Steps 1-4, and I'll test the MCP server integration!**
