#!/usr/bin/env node

/**
 * Odoo MCP Server
 * Provides accounting and business management capabilities via Odoo JSON-RPC API
 */

import axios from 'axios';
import { createInterface } from 'readline';
import { config } from 'dotenv';

config();

const ODOO_URL = process.env.ODOO_URL || 'http://localhost:8069';
const ODOO_DB = process.env.ODOO_DB || 'ai_employee_db';
const ODOO_USERNAME = process.env.ODOO_USERNAME;
const ODOO_PASSWORD = process.env.ODOO_PASSWORD;

let uid = null;

/**
 * Call Odoo JSON-RPC API
 */
async function odooCall(service, method, args) {
  try {
    const response = await axios.post(`${ODOO_URL}/jsonrpc`, {
      jsonrpc: '2.0',
      method: 'call',
      params: {
        service,
        method,
        args
      },
      id: Math.floor(Math.random() * 1000000)
    }, {
      headers: { 'Content-Type': 'application/json' }
    });

    if (response.data.error) {
      throw new Error(response.data.error.data.message || 'Odoo API error');
    }

    return response.data.result;
  } catch (error) {
    throw new Error(`Odoo API call failed: ${error.message}`);
  }
}

/**
 * Authenticate with Odoo
 */
async function authenticate() {
  if (uid) return uid;

  uid = await odooCall('common', 'authenticate', [
    ODOO_DB,
    ODOO_USERNAME,
    ODOO_PASSWORD,
    {}
  ]);

  if (!uid) {
    throw new Error('Authentication failed');
  }

  return uid;
}

/**
 * Execute Odoo model method
 */
async function execute(model, method, args = [], kwargs = {}) {
  await authenticate();

  return await odooCall('object', 'execute_kw', [
    ODOO_DB,
    uid,
    ODOO_PASSWORD,
    model,
    method,
    args,
    kwargs
  ]);
}

/**
 * MCP Tool Handlers
 */

async function createInvoice(params) {
  const { customer_name, invoice_lines, due_date } = params;

  // Find or create customer
  const partners = await execute('res.partner', 'search_read', [
    [['name', '=', customer_name]]
  ], { fields: ['id', 'name'], limit: 1 });

  let partner_id;
  if (partners.length === 0) {
    partner_id = await execute('res.partner', 'create', [{
      name: customer_name,
      customer_rank: 1
    }]);
  } else {
    partner_id = partners[0].id;
  }

  // Create invoice
  const invoice_data = {
    partner_id: partner_id,
    move_type: 'out_invoice',
    invoice_date: new Date().toISOString().split('T')[0],
    invoice_date_due: due_date || null,
    invoice_line_ids: invoice_lines.map(line => [0, 0, {
      name: line.description,
      quantity: line.quantity || 1,
      price_unit: line.price
    }])
  };

  const invoice_id = await execute('account.move', 'create', [invoice_data]);

  return {
    success: true,
    invoice_id,
    message: `Invoice created for ${customer_name}`
  };
}

async function recordPayment(params) {
  const { invoice_id, amount, payment_date, payment_method } = params;

  // Get invoice
  const invoices = await execute('account.move', 'read', [[invoice_id]], {
    fields: ['id', 'name', 'amount_total', 'state']
  });

  if (invoices.length === 0) {
    throw new Error(`Invoice ${invoice_id} not found`);
  }

  const invoice = invoices[0];

  if (invoice.state !== 'posted') {
    throw new Error('Invoice must be posted before recording payment');
  }

  // Create payment
  const payment_data = {
    payment_type: 'inbound',
    partner_type: 'customer',
    amount: amount,
    date: payment_date || new Date().toISOString().split('T')[0],
    ref: `Payment for ${invoice.name}`,
    journal_id: 1 // Bank journal (adjust as needed)
  };

  const payment_id = await execute('account.payment', 'create', [payment_data]);

  // Reconcile payment with invoice
  await execute('account.payment', 'action_post', [[payment_id]]);

  return {
    success: true,
    payment_id,
    message: `Payment of ${amount} recorded for invoice ${invoice.name}`
  };
}

async function getFinancialReport(params) {
  const { report_type, start_date, end_date } = params;

  let domain = [];
  if (start_date) {
    domain.push(['date', '>=', start_date]);
  }
  if (end_date) {
    domain.push(['date', '<=', end_date]);
  }

  if (report_type === 'revenue') {
    // Get posted invoices
    domain.push(['move_type', '=', 'out_invoice']);
    domain.push(['state', '=', 'posted']);

    const invoices = await execute('account.move', 'search_read', [domain], {
      fields: ['name', 'partner_id', 'invoice_date', 'amount_total', 'payment_state']
    });

    const total_revenue = invoices.reduce((sum, inv) => sum + inv.amount_total, 0);
    const paid = invoices.filter(inv => inv.payment_state === 'paid').length;
    const unpaid = invoices.length - paid;

    return {
      report_type: 'revenue',
      period: { start_date, end_date },
      total_revenue,
      invoice_count: invoices.length,
      paid_invoices: paid,
      unpaid_invoices: unpaid,
      invoices: invoices.slice(0, 10) // Return first 10
    };
  } else if (report_type === 'expenses') {
    // Get vendor bills
    domain.push(['move_type', '=', 'in_invoice']);
    domain.push(['state', '=', 'posted']);

    const bills = await execute('account.move', 'search_read', [domain], {
      fields: ['name', 'partner_id', 'invoice_date', 'amount_total', 'payment_state']
    });

    const total_expenses = bills.reduce((sum, bill) => sum + bill.amount_total, 0);

    return {
      report_type: 'expenses',
      period: { start_date, end_date },
      total_expenses,
      bill_count: bills.length,
      bills: bills.slice(0, 10)
    };
  } else {
    throw new Error(`Unknown report type: ${report_type}`);
  }
}

async function listCustomers(params) {
  const { limit = 50 } = params;

  const customers = await execute('res.partner', 'search_read', [
    [['customer_rank', '>', 0]]
  ], {
    fields: ['id', 'name', 'email', 'phone', 'city', 'country_id'],
    limit
  });

  return {
    count: customers.length,
    customers
  };
}

async function getInvoiceStatus(params) {
  const { invoice_id } = params;

  const invoices = await execute('account.move', 'read', [[invoice_id]], {
    fields: ['id', 'name', 'partner_id', 'invoice_date', 'invoice_date_due',
             'amount_total', 'amount_residual', 'state', 'payment_state']
  });

  if (invoices.length === 0) {
    throw new Error(`Invoice ${invoice_id} not found`);
  }

  return invoices[0];
}

/**
 * MCP Protocol Handler
 */
async function handleRequest(request) {
  try {
    const { method, params } = request;

    switch (method) {
      case 'tools/list':
        return {
          tools: [
            {
              name: 'create_invoice',
              description: 'Create a new customer invoice in Odoo',
              inputSchema: {
                type: 'object',
                properties: {
                  customer_name: { type: 'string', description: 'Customer name' },
                  invoice_lines: {
                    type: 'array',
                    items: {
                      type: 'object',
                      properties: {
                        description: { type: 'string' },
                        quantity: { type: 'number' },
                        price: { type: 'number' }
                      },
                      required: ['description', 'price']
                    }
                  },
                  due_date: { type: 'string', description: 'Due date (YYYY-MM-DD)' }
                },
                required: ['customer_name', 'invoice_lines']
              }
            },
            {
              name: 'record_payment',
              description: 'Record a payment for an invoice',
              inputSchema: {
                type: 'object',
                properties: {
                  invoice_id: { type: 'number', description: 'Invoice ID' },
                  amount: { type: 'number', description: 'Payment amount' },
                  payment_date: { type: 'string', description: 'Payment date (YYYY-MM-DD)' },
                  payment_method: { type: 'string', description: 'Payment method' }
                },
                required: ['invoice_id', 'amount']
              }
            },
            {
              name: 'get_financial_report',
              description: 'Get financial report (revenue or expenses)',
              inputSchema: {
                type: 'object',
                properties: {
                  report_type: { type: 'string', enum: ['revenue', 'expenses'] },
                  start_date: { type: 'string', description: 'Start date (YYYY-MM-DD)' },
                  end_date: { type: 'string', description: 'End date (YYYY-MM-DD)' }
                },
                required: ['report_type']
              }
            },
            {
              name: 'list_customers',
              description: 'List all customers',
              inputSchema: {
                type: 'object',
                properties: {
                  limit: { type: 'number', description: 'Maximum number of results' }
                }
              }
            },
            {
              name: 'get_invoice_status',
              description: 'Get detailed status of an invoice',
              inputSchema: {
                type: 'object',
                properties: {
                  invoice_id: { type: 'number', description: 'Invoice ID' }
                },
                required: ['invoice_id']
              }
            }
          ]
        };

      case 'tools/call':
        const { name, arguments: args } = params;
        let result;

        switch (name) {
          case 'create_invoice':
            result = await createInvoice(args);
            break;
          case 'record_payment':
            result = await recordPayment(args);
            break;
          case 'get_financial_report':
            result = await getFinancialReport(args);
            break;
          case 'list_customers':
            result = await listCustomers(args);
            break;
          case 'get_invoice_status':
            result = await getInvoiceStatus(args);
            break;
          default:
            throw new Error(`Unknown tool: ${name}`);
        }

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(result, null, 2)
            }
          ]
        };

      default:
        throw new Error(`Unknown method: ${method}`);
    }
  } catch (error) {
    return {
      error: {
        code: -32000,
        message: error.message
      }
    };
  }
}

/**
 * Main server loop
 */
async function main() {
  console.error('Odoo MCP Server starting...');
  console.error(`Odoo URL: ${ODOO_URL}`);
  console.error(`Database: ${ODOO_DB}`);

  if (!ODOO_USERNAME || !ODOO_PASSWORD) {
    console.error('ERROR: ODOO_USERNAME and ODOO_PASSWORD must be set');
    process.exit(1);
  }

  // Test authentication
  try {
    await authenticate();
    console.error('✓ Authentication successful');
  } catch (error) {
    console.error(`✗ Authentication failed: ${error.message}`);
    process.exit(1);
  }

  const rl = createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
  });

  rl.on('line', async (line) => {
    try {
      const request = JSON.parse(line);
      const response = await handleRequest(request);
      console.log(JSON.stringify(response));
    } catch (error) {
      console.log(JSON.stringify({
        error: {
          code: -32700,
          message: `Parse error: ${error.message}`
        }
      }));
    }
  });

  console.error('Server ready for requests');
}

main().catch(error => {
  console.error('Fatal error:', error);
  process.exit(1);
});
