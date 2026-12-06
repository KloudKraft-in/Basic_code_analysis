const logger = require('../logger');

// Logs the start of every request and, when the response is sent, its status and duration.
module.exports = function requestLogger(req, res, next) {
  const started = Date.now();
  logger.info(req.id, `mw=requestLogger start ${req.method} ${req.originalUrl}`);
  res.on('finish', () => {
    logger.info(req.id, `mw=requestLogger finish status=${res.statusCode} ${Date.now() - started}ms`);
  });
  next();
};
