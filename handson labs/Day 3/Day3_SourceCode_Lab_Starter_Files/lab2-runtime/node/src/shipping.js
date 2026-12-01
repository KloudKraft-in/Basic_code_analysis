// Builds the text printed on the parcel label.
function shippingLabel(order) {
  const address = order.customer.address;
  return `${order.customer.name}, ${address.line1}, ${address.city} ${address.pin}`;
}

module.exports = { shippingLabel };
