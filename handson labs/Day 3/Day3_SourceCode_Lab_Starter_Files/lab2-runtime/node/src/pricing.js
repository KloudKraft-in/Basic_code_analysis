const config = require('./config');

// qty arrives as text from the query string (?qty=2), price is in rupees.
function orderTotal(items) {
  const subtotal = items.reduce((sum, item) => sum + Number(item.qty) * item.price, 0);
  return Math.round(subtotal * (1 + config.taxRate));
}

module.exports = { orderTotal };
