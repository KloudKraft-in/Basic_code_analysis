const { runScenario } = require('./harness');
const { authorize } = require('../src/paymentClient');

runScenario('r2', () => authorize('ORD-2208', 1179));
