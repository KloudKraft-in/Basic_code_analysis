const { runScenario } = require('./harness');
const { shippingLabel } = require('../src/shipping');

const guestOrder = { id: 'ORD-2207', customer: { name: 'Guest' } };   // guest checkout: no address yet

runScenario('r1', () => shippingLabel(guestOrder));
