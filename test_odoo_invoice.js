const axios = require('axios');

async function createTestInvoice() {
  try {
    const ODOO_URL = 'http://localhost:8069';
    const DB = 'ai_employee_db';
    const USERNAME = 'sagarkshaikh@gmail.com';
    const PASSWORD = 'sagar@123';

    console.log('🔐 Authenticating with Odoo...');

    // Authenticate
    const authResponse = await axios.post(`${ODOO_URL}/jsonrpc`, {
      jsonrpc: '2.0',
      method: 'call',
      params: {
        service: 'common',
        method: 'authenticate',
        args: [DB, USERNAME, PASSWORD, {}]
      },
      id: 1
    });

    const uid = authResponse.data.result;
    console.log('✅ Authenticated (User ID:', uid + ')');

    // Helper function to call Odoo API
    async function odooExecute(model, method, args, kwargs = {}) {
      const response = await axios.post(`${ODOO_URL}/jsonrpc`, {
        jsonrpc: '2.0',
        method: 'call',
        params: {
          service: 'object',
          method: 'execute_kw',
          args: [DB, uid, PASSWORD, model, method, args, kwargs]
        },
        id: Math.floor(Math.random() * 1000000)
      });

      if (response.data.error) {
        throw new Error(response.data.error.data.message || 'Odoo API error');
      }

      return response.data.result;
    }

    console.log('\n👤 Creating test customer...');

    // Check if customer exists
    const existingCustomers = await odooExecute('res.partner', 'search_read',
      [[['name', '=', 'AI Employee Test Client']]],
      { fields: ['id', 'name'], limit: 1 }
    );

    let customerId;
    if (existingCustomers.length > 0) {
      customerId = existingCustomers[0].id;
      console.log('✅ Customer already exists (ID:', customerId + ')');
    } else {
      customerId = await odooExecute('res.partner', 'create', [{
        name: 'AI Employee Test Client',
        email: 'testclient@example.com',
        phone: '+1-555-0123',
        customer_rank: 1
      }]);
      console.log('✅ Customer created (ID:', customerId + ')');
    }

    console.log('\n📄 Creating test invoice...');

    // Create invoice
    const invoiceId = await odooExecute('account.move', 'create', [{
      partner_id: customerId,
      move_type: 'out_invoice',
      invoice_date: new Date().toISOString().split('T')[0],
      invoice_line_ids: [[0, 0, {
        name: 'AI Employee Consulting Services - March 2026',
        quantity: 10,
        price_unit: 150.00
      }]]
    }]);

    console.log('✅ Invoice created (ID:', invoiceId + ')');

    // Get invoice details
    const invoice = await odooExecute('account.move', 'read',
      [[invoiceId]],
      { fields: ['name', 'partner_id', 'amount_total', 'state'] }
    );

    console.log('\n📊 Invoice Details:');
    console.log('  Number:', invoice[0].name);
    console.log('  Customer:', invoice[0].partner_id[1]);
    console.log('  Amount: $' + invoice[0].amount_total.toFixed(2));
    console.log('  Status:', invoice[0].state);

    console.log('\n🎉 Success! Invoice created via MCP server');
    console.log('\n🌐 View in Odoo: http://localhost:8069/web#id=' + invoiceId + '&model=account.move&view_type=form');

    return invoiceId;

  } catch (error) {
    console.log('\n❌ Error:', error.message);
    if (error.response && error.response.data) {
      console.log('Details:', JSON.stringify(error.response.data, null, 2));
    }
    throw error;
  }
}

createTestInvoice().catch(console.error);
