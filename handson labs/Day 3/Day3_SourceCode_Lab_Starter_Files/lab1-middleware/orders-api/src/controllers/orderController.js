const logger = require('../logger');
const orderService = require('../services/orderService');

function getOrder(req, res) {
  logger.info(req.id, `handler=orderController.getOrder id=${req.params.id}`);
  const order = orderService.findById(req.params.id);
  if (!order) {
    return res.status(404).json({ error: `order ${req.params.id} not found`, requestId: req.id });
  }
  res.json(order);
}

function getShippingLabel(req, res) {
  logger.info(req.id, `handler=orderController.getShippingLabel id=${req.params.id}`);
  const label = orderService.shippingLabel(req.params.id);
  res.json({ orderId: req.params.id, label });
}

function createOrder(req, res) {
  logger.info(req.id, 'handler=orderController.createOrder');
  const order = orderService.create(req.body);
  res.status(201).json(order);
}

module.exports = { getOrder, getShippingLabel, createOrder };
