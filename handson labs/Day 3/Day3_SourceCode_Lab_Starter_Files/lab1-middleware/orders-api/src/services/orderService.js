// In-memory data for the lab. ORD-1002 is a guest order without a delivery address.
const orders = new Map([
  ['ORD-1001', { id: 'ORD-1001', customer: { name: 'Asha Rao', address: { city: 'Pune', pin: '411001' } }, total: 1299 }],
  ['ORD-1002', { id: 'ORD-1002', customer: { name: 'Guest' }, total: 499 }],
]);
let nextId = 1003;

function findById(id) {
  return orders.get(id);
}

function shippingLabel(id) {
  const order = orders.get(id);
  return `${order.customer.name}, ${order.customer.address.city} ${order.customer.address.pin}`;
}

function create(body) {
  const total = body.items.reduce((sum, item) => sum + item.qty * item.price, 0);
  const order = { id: `ORD-${nextId++}`, customer: body.customer || { name: 'Guest' }, total };
  orders.set(order.id, order);
  return order;
}

module.exports = { findById, shippingLabel, create };
