// Minimal structured logger: one line per event, request id on every line.
function log(level, reqId, message) {
  const line = `${new Date().toISOString()} ${level.padEnd(5)} [orders-api] req=${reqId || '-'} ${message}`;
  (level === 'ERROR' ? console.error : console.log)(line);
}

module.exports = {
  info: (reqId, msg) => log('INFO', reqId, msg),
  warn: (reqId, msg) => log('WARN', reqId, msg),
  error: (reqId, msg) => log('ERROR', reqId, msg),
};
