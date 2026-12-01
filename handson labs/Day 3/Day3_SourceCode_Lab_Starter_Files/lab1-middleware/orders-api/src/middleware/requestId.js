const crypto = require('crypto');
const logger = require('../logger');

// Gives every request an id, taken from the caller or generated here.
module.exports = function requestId(req, res, next) {
  req.id = req.get('x-request-id') || 'req-' + crypto.randomBytes(3).toString('hex');
  res.set('x-request-id', req.id);
  logger.info(req.id, 'mw=requestId');
  next();
};
