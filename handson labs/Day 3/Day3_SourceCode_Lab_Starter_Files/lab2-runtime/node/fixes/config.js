// Defensive version: validates every setting ONCE at startup and stops with a clear message.
function required(name) {
  const value = process.env[name];
  if (value === undefined || value.trim() === '') {
    throw new Error(`Configuration error: ${name} is not set`);
  }
  return value;
}

function positiveInt(name, fallback) {
  const raw = process.env[name] ?? String(fallback);
  if (!/^\d+$/.test(raw) || Number(raw) <= 0) {
    throw new Error(`Configuration error: ${name} must be a whole number of milliseconds, got '${raw}'`);
  }
  return Number(raw);
}

function rate(name, fallback) {
  const raw = process.env[name] ?? String(fallback);
  const value = Number(raw);
  if (Number.isNaN(value) || value < 0 || value >= 1) {
    throw new Error(`Configuration error: ${name} must be a fraction between 0 and 1 (e.g. 0.18), got '${raw}'`);
  }
  return value;
}

const paymentUrl = required('PAYMENT_URL');
try {
  new URL(paymentUrl);
} catch {
  throw new Error(`Configuration error: PAYMENT_URL is not a valid URL: '${paymentUrl}'`);
}

module.exports = {
  paymentUrl,
  paymentTimeoutMs: positiveInt('PAYMENT_TIMEOUT_MS', 3000),
  taxRate: rate('TAX_RATE', 0.18),
};
