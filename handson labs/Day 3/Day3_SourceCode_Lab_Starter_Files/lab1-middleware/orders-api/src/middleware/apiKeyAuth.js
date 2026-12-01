const logger = require('../logger');

const expectedKey = process.env.ORDERS_API_KEY || 'lab-key-123';

// Rejects requests without the right x-api-key header. A rejected request never reaches the routes.
module.exports = function apiKeyAuth(req, res, next) {
  if (req.get('x-api-key') !== expectedKey) {
    logger.warn(req.id, 'mw=apiKeyAuth REJECT missing or invalid x-api-key');
    return res.status(401).json({ error: 'missing or invalid API key', requestId: req.id });
  }
  logger.info(req.id, 'mw=apiKeyAuth ok');
  next();
};
