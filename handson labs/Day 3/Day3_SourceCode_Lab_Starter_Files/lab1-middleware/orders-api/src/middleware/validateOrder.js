const logger = require('../logger');

// Route-level middleware: runs only for POST /api/orders, before the controller.
module.exports = function validateOrder(req, res, next) {
  const items = req.body && req.body.items;
  if (!Array.isArray(items) || items.length === 0) {
    const err = new Error('items must be a non-empty array');
    err.status = 400;
    logger.warn(req.id, 'mw=validateOrder FAIL ' + err.message);
    return next(err);
  }
  logger.info(req.id, `mw=validateOrder ok items=${items.length}`);
  next();
};
