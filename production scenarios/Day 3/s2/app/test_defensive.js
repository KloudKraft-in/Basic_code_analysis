const { calculateInvoice } = require('./invoiceCalculator');

// Real-world webhook payloads: the contract says everything is present - production says otherwise.
const CASES = [
    ['Standard payload',               { order: { amount: 100, tax: { rate: 0.08 } }, customer: { address: { zipCode: '94107' } } }, 108,    '94107'],
    ['Missing tax object',             { order: { amount: 200 }, customer: { address: { zipCode: '10001' } } },                         200,    '10001'],
    ['Missing customer address',       { order: { amount: 350, tax: { rate: 0.05 } }, customer: {} },                                   367.5,  'UNKNOWN_ZIP'],
    ['order is null',                  { order: null, customer: { address: { zipCode: '60601' } } },                                    0,      '60601'],
    ['Numbers sent as strings',        { order: { amount: '120.50', tax: { rate: '0.10' } }, customer: { address: { zipCode: '73301' } } }, 132.55, '73301'],
    ['Garbage amount',                 { order: { amount: 'abc', tax: { rate: 0.2 } }, customer: { address: { zipCode: '30301' } } },  0,      '30301'],
    ['Empty object {}',                {},                                                                                              0,      'UNKNOWN_ZIP'],
    ['Payload is null',                null,                                                                                            0,      'UNKNOWN_ZIP'],
];

let failed = 0;
for (const [name, payload, total, zip] of CASES) {
    try {
        const r = calculateInvoice(payload);
        const ok = Number.isFinite(r.total) && r.total === total && r.zipCode === zip;
        console.log(`[${ok ? 'PASS' : 'FAIL'}] ${name}: total=${r.total} zip=${r.zipCode}${ok ? '' : `  (expected total=${total} zip=${zip})`}`);
        failed += ok ? 0 : 1;
    } catch (err) {
        console.error(`[FAIL] ${name}: crashed with ${err.name}: ${err.message}`);
        failed++;
    }
}
process.exit(failed ? 1 : 0);
