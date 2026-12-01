const logger = require('../logger');

// Error-handling middleware has FOUR parameters. Express calls it when a handler throws
// or calls next(err). It must be registered after all routes.
module.exports = function errorHandler(err, req, res, next) {
  const status = err.status || err.statusCode || 500;
  logger.error(req.id, `mw=errorHandler status=${status} ${err.name}: ${err.message}`);
  if (status >= 500) {
    console.error(err.stack);
  }
  res.status(status).json({
    error: status >= 500 ? 'internal error' : err.message,
    requestId: req.id,
  });
};
