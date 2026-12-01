const { runScenario } = require('./harness');
const { orderTotal } = require('../src/pricing');

// What the API receives for GET /api/quote?sku=TSHIRT-M&qty=... (value given on the command line)
const qty = process.argv[2] || '2';
runScenario('r3', () => ({ sku: 'TSHIRT-M', qty, total: orderTotal([{ sku: 'TSHIRT-M', qty, price: 499 }]) }));
