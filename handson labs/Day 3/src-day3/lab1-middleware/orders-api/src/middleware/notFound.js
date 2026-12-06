const logger = require('../logger');

module.exports = function notFound(req, res) {
  logger.warn(req.id, `mw=notFound no route for ${req.method} ${req.originalUrl}`);
  res.status(404).json({ error: 'route not found', requestId: req.id });
};
