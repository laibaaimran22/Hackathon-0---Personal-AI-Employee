/**
 * MCP Odoo Server
 * Run with: node mcp_odoo_server.js
 * Setup: npm install @modelcontextprotocol/sdk xmlrpc dotenv
 * 
 * Provides MCP tools for Odoo ERP integration
 * - read_transactions: Get recent journal entries
 * - create_invoice: Create draft invoice (requires approval to post)
 */

const { McpServer } = require('@modelcontextprotocol/sdk/server/mcp.js');
const { StreamableHTTPServerTransport } = require('@modelcontextprotocol/sdk/server/streamableHttp.js');
const xmlrpc = require('xmlrpc');
const express = require('express');
require('dotenv').config();

function resolvePort() {
  if (process.env.ODOO_PORT) {
    const explicit = parseInt(process.env.ODOO_PORT, 10);
    if (!Number.isNaN(explicit)) {
      return explicit;
    }
  }
  try {
    const parsed = new URL(process.env.ODOO_URL || 'http://localhost:8069');
    if (parsed.port) {
      return parseInt(parsed.port, 10);
    }
  } catch (_) {
    // fallback below
  }
  return 8069;
}

// Odoo Configuration from environment variables
const ODOO_CONFIG = {
  url: process.env.ODOO_URL || 'http://localhost:8069',
  db: process.env.ODOO_DB || 'ai_employee',
  username: process.env.ODOO_USERNAME || 'admin',
  password: process.env.ODOO_PASSWORD || '',
  port: resolvePort()
};

// Server Configuration
const SERVER_PORT = parseInt(process.env.MCP_SERVER_PORT) || 3001;

// Initialize MCP server
const mcpServer = new McpServer({
  name: 'odoo-mcp-server',
  version: '1.0.0',
  capabilities: {
    tools: {}
  }
});

// Cache for Odoo UID (authentication token)
let odooUid = null;
let odooVersion = null;

/**
 * Create Odoo XML-RPC client for common operations (authentication)
 */
function createCommonClient() {
  const url = new URL(ODOO_CONFIG.url);
  return xmlrpc.createClient({
    host: url.hostname,
    port: ODOO_CONFIG.port,
    path: '/xmlrpc/2/common',
    secure: url.protocol === 'https:'
  });
}

/**
 * Create Odoo XML-RPC client for object operations (CRUD)
 */
function createObjectClient() {
  const url = new URL(ODOO_CONFIG.url);
  return xmlrpc.createClient({
    host: url.hostname,
    port: ODOO_CONFIG.port,
    path: '/xmlrpc/2/object',
    secure: url.protocol === 'https:'
  });
}

/**
 * Authenticate with Odoo and cache UID
 */
async function authenticate() {
  // Return cached UID if available
  if (odooUid) {
    return odooUid;
  }

  const common = createCommonClient();

  return new Promise((resolve, reject) => {
    common.methodCall('authenticate', [
      ODOO_CONFIG.db,
      ODOO_CONFIG.username,
      ODOO_CONFIG.password,
      {}
    ], (error, uid) => {
      if (error) {
        reject(new Error(`Odoo authentication failed: ${error.message}`));
      } else if (!uid) {
        reject(new Error('Odoo authentication failed: Invalid credentials'));
      } else {
        odooUid = uid;
        console.log(`Successfully authenticated with Odoo. UID: ${uid}`);
        resolve(uid);
      }
    });
  });
}

/**
 * Get Odoo version
 */
async function getOdooVersion() {
  if (odooVersion) {
    return odooVersion;
  }

  const common = createCommonClient();

  return new Promise((resolve, reject) => {
    common.methodCall('version', [], (error, version) => {
      if (error) {
        reject(new Error(`Failed to get Odoo version: ${error.message}`));
      } else {
        odooVersion = version;
        resolve(version);
      }
    });
  });
}

/**
 * Execute Odoo model method
 */
async function executeModel(model, method, args = [], kwargs = {}) {
  const uid = await authenticate();
  const client = createObjectClient();

  return new Promise((resolve, reject) => {
    client.methodCall('execute_kw', [
      ODOO_CONFIG.db,
      uid,
      ODOO_CONFIG.password,
      model,
      method,
      args,
      kwargs
    ], (error, result) => {
      if (error) {
        reject(new Error(`Odoo ${method} failed on ${model}: ${error.message}`));
      } else {
        resolve(result);
      }
    });
  });
}

// ============================================================================
// MCP TOOLS
// ============================================================================

async function modelExists(modelName) {
  try {
    const count = await executeModel('ir.model', 'search_count', [[['model', '=', modelName]]]);
    return Number(count) > 0;
  } catch (_) {
    return false;
  }
}

async function ensureAccountingModuleInstalled() {
  if (await modelExists('account.move')) {
    return true;
  }
  try {
    const modules = await executeModel(
      'ir.module.module',
      'search_read',
      [[['name', '=', 'account']]],
      { fields: ['id', 'name', 'state'], limit: 1 }
    );
    if (!modules || modules.length === 0) {
      return false;
    }
    const mod = modules[0];
    if (mod.state !== 'installed') {
      console.log('Accounting module not installed. Installing "account"...');
      await executeModel('ir.module.module', 'button_immediate_install', [[mod.id]]);
    }
    // Wait for model registration after module install.
    for (let i = 1; i <= 24; i += 1) {
      if (await modelExists('account.move')) {
        return true;
      }
      await new Promise((resolve) => setTimeout(resolve, 5000));
    }
    return false;
  } catch (error) {
    console.error('Failed to ensure accounting module:', error.message);
    return false;
  }
}

async function readTransactionsTool({ limit = 10, state = 'all', date_from = null, date_to = null } = {}) {
  try {
    if (!(await modelExists('account.move'))) {
      await ensureAccountingModuleInstalled();
    }
    if (!(await modelExists('account.move'))) {
      return {
        success: false,
        error: 'account.move model unavailable (accounting module not installed)',
        transactions: [],
        count: 0
      };
    }

    console.log(`Reading transactions: limit=${limit}, state=${state}, from=${date_from}, to=${date_to}`);
    const domain = [];
    if (state !== 'all') {
      domain.push(['state', '=', state]);
    }
    if (date_from) {
      domain.push(['date', '>=', date_from]);
    }
    if (date_to) {
      domain.push(['date', '<=', date_to]);
    }
    const fields = [
      'id', 'name', 'date', 'ref', 'state', 'amount_total',
      'currency_id', 'partner_id', 'journal_id', 'invoice_origin',
      'narration', 'create_date', 'write_date'
    ];
    const transactions = await executeModel(
      'account.move',
      'search_read',
      [domain],
      { fields: fields, limit: limit, order: 'date DESC, create_date DESC' }
    );

    const formattedTransactions = transactions.map(tx => ({
      id: tx.id,
      name: tx.name || 'Draft Entry',
      date: tx.date,
      reference: tx.ref,
      state: tx.state,
      amount: tx.amount_total,
      currency: tx.currency_id?.[1] || 'USD',
      partner: tx.partner_id?.[1] || 'N/A',
      journal: tx.journal_id?.[1] || 'N/A',
      origin: tx.invoice_origin,
      description: tx.narration,
      created: tx.create_date,
      updated: tx.write_date
    }));

    return {
      success: true,
      count: formattedTransactions.length,
      transactions: formattedTransactions,
      filters: { limit, state, date_from, date_to },
      message: `Retrieved ${formattedTransactions.length} transaction(s) from Odoo`
    };
  } catch (error) {
    console.error('Error reading transactions:', error);
    return { success: false, error: error.message, transactions: [], count: 0 };
  }
}

async function getPartnerInfoTool({ partner_id = null, email = null, name = null } = {}) {
  try {
    const domain = [];
    if (partner_id) domain.push(['id', '=', partner_id]);
    if (email) domain.push(['email', '=', email]);
    if (name) domain.push(['name', 'ilike', name]);

    const fields = [
      'id', 'name', 'email', 'phone', 'mobile', 'website',
      'street', 'city', 'zip', 'country_id', 'vat',
      'is_company', 'customer_rank', 'supplier_rank'
    ];

    const partners = await executeModel(
      'res.partner',
      'search_read',
      [domain],
      { fields: fields, limit: 10 }
    );
    const formattedPartners = partners.map(p => ({
      id: p.id,
      name: p.name,
      email: p.email,
      phone: p.phone,
      mobile: p.mobile,
      website: p.website,
      address: `${p.street || ''}, ${p.city || ''} ${p.zip || ''}`,
      country: p.country_id?.[1] || 'N/A',
      vat: p.vat,
      is_company: p.is_company,
      customer_rank: p.customer_rank,
      supplier_rank: p.supplier_rank
    }));

    return { success: true, count: formattedPartners.length, partners: formattedPartners };
  } catch (error) {
    console.error('Error getting partner info:', error);
    return { success: false, error: error.message, partners: [], count: 0 };
  }
}

/**
 * Tool 1: read_transactions
 * Get recent journal entries from Odoo Accounting
 */
mcpServer.registerTool('read_transactions', {
  description: 'Get recent journal entries (transactions) from Odoo Accounting. Returns draft and posted entries.',
  inputSchema: {
    limit: { 
      type: 'number', 
      description: 'Maximum number of transactions to retrieve', 
      default: 10 
    },
    state: { 
      type: 'string', 
      description: 'Filter by state: draft, posted, or all', 
      default: 'all',
      enum: ['draft', 'posted', 'all']
    },
    date_from: { 
      type: 'string', 
      description: 'Filter transactions from this date (YYYY-MM-DD)', 
      default: null 
    },
    date_to: { 
      type: 'string', 
      description: 'Filter transactions to this date (YYYY-MM-DD)', 
      default: null 
    }
  }
}, async (args = {}) => readTransactionsTool(args));

/**
 * Tool 2: create_invoice
 * Create a draft invoice in Odoo (requires approval to post)
 */
mcpServer.registerTool('create_invoice', {
  description: 'Create a draft customer invoice in Odoo. Invoice will be in draft state and requires approval to post.',
  inputSchema: {
    partner_id: { 
      type: 'number', 
      description: 'Customer/Partner ID in Odoo' 
    },
    invoice_date: { 
      type: 'string', 
      description: 'Invoice date (YYYY-MM-DD)', 
      default: null 
    },
    invoice_date_due: { 
      type: 'string', 
      description: 'Payment due date (YYYY-MM-DD)', 
      default: null 
    },
    lines: { 
      type: 'array', 
      description: 'Invoice line items',
      items: {
        type: 'object',
        properties: {
          product_id: { 
            type: 'number', 
            description: 'Product ID' 
          },
          name: { 
            type: 'string', 
            description: 'Product/service description' 
          },
          quantity: { 
            type: 'number', 
            description: 'Quantity', 
            default: 1 
          },
          price_unit: { 
            type: 'number', 
            description: 'Unit price' 
          },
          account_id: { 
            type: 'number', 
            description: 'Account ID (optional, will use product account if not provided)', 
            default: null 
          }
        },
        required: ['name', 'price_unit']
      }
    },
    narration: { 
      type: 'string', 
      description: 'Internal notes/terms and conditions', 
      default: null 
    },
    invoice_origin: { 
      type: 'string', 
      description: 'Source document (e.g., sales order number)', 
      default: null 
    }
  }
}, async ({ 
  partner_id, 
  invoice_date = null, 
  invoice_date_due = null, 
  lines = [], 
  narration = null,
  invoice_origin = null 
} = {}) => {
  try {
    console.log(`Creating invoice for partner ${partner_id} with ${lines.length} line(s)`);

    // Validate input
    if (!partner_id) {
      throw new Error('partner_id is required');
    }

    if (!lines || lines.length === 0) {
      throw new Error('At least one invoice line is required');
    }

    // Prepare invoice data
    const invoiceData = {
      move_type: 'out_invoice', // Customer invoice
      partner_id: partner_id,
      invoice_line_ids: [],
      state: 'draft' // Always create in draft state
    };

    // Add optional fields
    if (invoice_date) {
      invoiceData.invoice_date = invoice_date;
    }

    if (invoice_date_due) {
      invoiceData.invoice_date_due = invoice_date_due;
    }

    if (narration) {
      invoiceData.narration = narration;
    }

    if (invoice_origin) {
      invoiceData.invoice_origin = invoice_origin;
    }

    // Prepare invoice lines
    invoiceData.invoice_line_ids = lines.map(line => {
      const lineData = [0, 0, {
        name: line.name,
        price_unit: line.price_unit,
        quantity: line.quantity || 1
      }];

      if (line.product_id) {
        lineData[2].product_id = line.product_id;
      }

      if (line.account_id) {
        lineData[2].account_id = line.account_id;
      }

      return lineData;
    });

    // Create the invoice
    const invoiceId = await executeModel('account.move', 'create', [invoiceData]);

    if (!invoiceId) {
      throw new Error('Failed to create invoice: No ID returned');
    }

    // Read back the created invoice to get full details
    const createdInvoice = await executeModel(
      'account.move',
      'search_read',
      [[['id', '=', invoiceId]]],
      { fields: ['id', 'name', 'state', 'amount_total', 'currency_id', 'partner_id', 'invoice_date', 'invoice_date_due'] }
    );

    const invoice = createdInvoice[0];

    return {
      success: true,
      invoice_id: invoiceId,
      invoice: {
        id: invoice.id,
        name: invoice.name || 'Draft Invoice',
        state: invoice.state,
        amount: invoice.amount_total,
        currency: invoice.currency_id?.[1] || 'USD',
        partner: invoice.partner_id?.[1] || 'N/A',
        date: invoice.invoice_date,
        due_date: invoice.invoice_date_due
      },
      warning: 'Invoice created in DRAFT state. Requires approval before posting.',
      message: `Draft invoice ${invoice.name} created successfully. Requires approval to post.`
    };

  } catch (error) {
    console.error('Error creating invoice:', error);
    return {
      success: false,
      error: error.message,
      invoice_id: null,
      invoice: null,
      warning: null
    };
  }
});

/**
 * Tool 3: get_partner_info (Bonus tool for customer lookup)
 */
mcpServer.registerTool('get_partner_info', {
  description: 'Get customer/partner information from Odoo',
  inputSchema: {
    partner_id: { 
      type: 'number', 
      description: 'Partner ID to lookup' 
    },
    email: { 
      type: 'string', 
      description: 'Search by email address', 
      default: null 
    },
    name: { 
      type: 'string', 
      description: 'Search by name', 
      default: null 
    }
  }
}, async (args = {}) => getPartnerInfoTool(args));

// ============================================================================
// SERVER SETUP
// ============================================================================

/**
 * Start HTTP server for MCP
 */
async function startHTTPServer() {
  const app = express();
  app.use(express.json());

  // Create transport for HTTP streaming
  const transport = new StreamableHTTPServerTransport({
    sessionIdGenerator: () => Math.random().toString(36).substring(2, 15)
  });

  // Connect MCP server to transport
  await mcpServer.connect(transport);

  // MCP endpoint
  app.post('/mcp', async (req, res) => {
    try {
      await transport.handleRequest(req, res, req.body);
    } catch (error) {
      console.error('Error handling MCP request:', error);
      res.status(500).json({ error: error.message });
    }
  });

  // Health check endpoint
  app.get('/health', async (req, res) => {
    try {
      await authenticate();
      const version = await getOdooVersion();
      res.json({
        status: 'healthy',
        odoo_connected: true,
        odoo_version: version,
        database: ODOO_CONFIG.db,
        timestamp: new Date().toISOString()
      });
    } catch (error) {
      res.status(503).json({
        status: 'unhealthy',
        odoo_connected: false,
        error: error.message
      });
    }
  });

  // Tools list endpoint
  app.get('/tools', (req, res) => {
    res.json({
      tools: [
        {
          name: 'read_transactions',
          description: 'Get recent journal entries from Odoo Accounting'
        },
        {
          name: 'create_invoice',
          description: 'Create draft customer invoice (requires approval to post)'
        },
        {
          name: 'get_partner_info',
          description: 'Get customer/partner information from Odoo'
        }
      ]
    });
  });

  // Direct invoke endpoint for autonomous loops (no MCP session handshake required)
  app.post('/invoke', async (req, res) => {
    try {
      const name = req.body?.name;
      const args = req.body?.arguments || {};
      let result;
      if (name === 'read_transactions') {
        result = await readTransactionsTool(args);
      } else if (name === 'get_partner_info') {
        result = await getPartnerInfoTool(args);
      } else if (name === 'create_invoice') {
        // Reuse MCP route behavior by calling existing tool through executeModel path in callback would require refactor.
        // Keep strict support to required autonomous audit tools for now.
        return res.status(400).json({ success: false, error: 'create_invoice direct invoke not implemented' });
      } else {
        return res.status(400).json({ success: false, error: `Unknown tool: ${name}` });
      }
      return res.json(result);
    } catch (error) {
      return res.status(500).json({ success: false, error: error.message });
    }
  });

  // Start server
  app.listen(SERVER_PORT, () => {
    console.log('='.repeat(60));
    console.log('MCP Odoo Server Started');
    console.log('='.repeat(60));
    console.log(`Server running on port: ${SERVER_PORT}`);
    console.log(`Odoo URL: ${ODOO_CONFIG.url}`);
    console.log(`Odoo Database: ${ODOO_CONFIG.db}`);
    console.log(`Odoo User: ${ODOO_CONFIG.username}`);
    console.log('');
    console.log('Endpoints:');
    console.log(`  - MCP Endpoint: http://localhost:${SERVER_PORT}/mcp`);
    console.log(`  - Health Check: http://localhost:${SERVER_PORT}/health`);
    console.log(`  - Tools List:   http://localhost:${SERVER_PORT}/tools`);
    console.log('');
    console.log('Available Tools:');
    console.log('  - read_transactions: Get recent journal entries');
    console.log('  - create_invoice: Create draft invoice (approval required)');
    console.log('  - get_partner_info: Get customer information');
    console.log('='.repeat(60));
  });
}

/**
 * Main function
 */
async function main() {
  console.log('Initializing MCP Odoo Server...');

  // Validate configuration
  if (!ODOO_CONFIG.password) {
    console.error('ERROR: ODOO_PASSWORD not set in environment variables');
    console.error('Please set the following in your .env file:');
    console.error('  ODOO_URL=http://localhost:8069');
    console.error('  ODOO_DB=ai_employee');
    console.error('  ODOO_USERNAME=admin');
    console.error('  ODOO_PASSWORD=your_password');
    console.error('  MCP_SERVER_PORT=3001');
    process.exit(1);
  }

  try {
    // Test Odoo connection with retries so startup is autonomous.
    const maxAttempts = parseInt(process.env.ODOO_CONNECT_RETRIES || '20', 10);
    const retryDelayMs = parseInt(process.env.ODOO_CONNECT_RETRY_MS || '5000', 10);
    let connected = false;
    let lastError = null;

    console.log(`Testing Odoo connection (max ${maxAttempts} attempts)...`);
    for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
      try {
        await authenticate();
        const version = await getOdooVersion();
        console.log(`Connected to Odoo version: ${version.server_version || 'Unknown'}`);
        connected = true;
        break;
      } catch (error) {
        lastError = error;
        console.log(`Odoo not ready (attempt ${attempt}/${maxAttempts}): ${error.message}`);
        if (attempt < maxAttempts) {
          await new Promise((resolve) => setTimeout(resolve, retryDelayMs));
        }
      }
    }
    if (!connected) {
      throw lastError || new Error('Unable to connect to Odoo');
    }
    console.log('');

    // Start HTTP server
    await startHTTPServer();

  } catch (error) {
    console.error('Failed to start MCP Odoo Server:', error.message);
    process.exit(1);
  }
}

// Start the server
main().catch(error => {
  console.error('Server error:', error);
  process.exit(1);
});
