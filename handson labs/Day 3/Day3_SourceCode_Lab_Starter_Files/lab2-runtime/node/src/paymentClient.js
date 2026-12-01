const config = require('./config');

// Sends an authorization to the payment gateway. The gateway is simulated: it answers after 40 ms.
function authorize(orderId, amount) {
  const url = new URL('/v1/authorize', config.paymentUrl);
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      reject(new Error(`payment authorization timed out after ${config.paymentTimeoutMs} ms (order ${orderId})`));
    }, config.paymentTimeoutMs);
    setTimeout(() => {
      clearTimeout(timer);
      resolve({ orderId, amount, approved: true, gateway: url.href });
    }, 40);
  });
}

module.exports = { authorize };
