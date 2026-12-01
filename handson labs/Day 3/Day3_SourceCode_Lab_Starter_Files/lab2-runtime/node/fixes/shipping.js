// Defensive version: checks for the missing address and returns a clear, expected error.
class UnprocessableError extends Error {
  constructor(message) {
    super(message);
    this.name = 'UnprocessableError';
    this.status = 422;
  }
}

function shippingLabel(order) {
  const address = order?.customer?.address;
  if (!address) {
    throw new UnprocessableError(`order ${order?.id} has no delivery address (guest checkout not completed)`);
  }
  return `${order.customer.name}, ${address.line1}, ${address.city} ${address.pin}`;
}

module.exports = { shippingLabel, UnprocessableError };
