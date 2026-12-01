// Reads settings from environment variables when the module is first loaded.
module.exports = {
  paymentUrl: process.env.PAYMENT_URL,
  paymentTimeoutMs: Number(process.env.PAYMENT_TIMEOUT_MS || 3000),
  taxRate: Number(process.env.TAX_RATE || 0.18),
};
