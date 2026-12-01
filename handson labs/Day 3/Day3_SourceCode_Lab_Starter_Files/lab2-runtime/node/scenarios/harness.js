// Lab harness: runs one scenario the way the web framework would run a request handler,
// and logs the result or the error with its stack trace.
async function runScenario(name, handler) {
  const reqId = 'req-' + name;
  console.log(`INFO  [orders-api] req=${reqId} start scenario ${name}`);
  try {
    const result = await handler();
    console.log(`INFO  [orders-api] req=${reqId} result ${JSON.stringify(result)}`);
  } catch (err) {
    console.log(`ERROR [orders-api] req=${reqId} ${err.name}: ${err.message}${err.code ? ' (code ' + err.code + ')' : ''}`);
    console.log(err.stack.split('\n').slice(1, 5).join('\n'));
    process.exitCode = 1;
  }
}

module.exports = { runScenario };
