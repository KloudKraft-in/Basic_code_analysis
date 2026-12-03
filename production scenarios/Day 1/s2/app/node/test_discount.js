const assert = require('assert');
const { discountFor } = require('./discount');
assert.strictEqual(discountFor('GOLD', 200), 10);
assert.strictEqual(discountFor('PLATINUM', 1000), 100);
assert.strictEqual(discountFor('STANDARD', 500), 0);
console.log('[PASS] node discount tests');
