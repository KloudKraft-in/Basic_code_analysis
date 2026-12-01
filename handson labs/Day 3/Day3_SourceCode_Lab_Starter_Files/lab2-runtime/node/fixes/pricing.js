const config = require('./config');

class BadRequestError extends Error {
  constructor(message) {
    super(message);
    this.name = 'BadRequestError';
    this.status = 400;
  }
}

// Defensive version: rejects invalid input instead of calculating with NaN.
function orderTotal(items) {
  const subtotal = items.reduce((sum, item) => {
    const qty = Number(item.qty);
    if (!Number.isInteger(qty) || qty <= 0) {
      throw new BadRequestError(`qty for ${item.sku} must be a positive whole number, got '${item.qty}'`);
    }
    return sum + qty * item.price;
  }, 0);
  return Math.round(subtotal * (1 + config.taxRate));
}

module.exports = { orderTotal, BadRequestError };
