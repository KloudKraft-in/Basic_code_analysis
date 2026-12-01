const express = require('express');
const requestId = require('./middleware/requestId');
const requestLogger = require('./middleware/requestLogger');
const apiKeyAuth = require('./middleware/apiKeyAuth');
const ordersRouter = require('./routes/orders');
const notFound = require('./middleware/notFound');
const errorHandler = require('./middleware/errorHandler');

const app = express();

// Middleware runs in the order it is registered with app.use()
app.use(requestId);
app.use(requestLogger);
app.get('/health', (req, res) => res.json({ status: 'UP' }));
app.use(apiKeyAuth);
app.use(express.json());
app.use('/api/orders', ordersRouter);

// Registered last: only reached when nothing above has sent a response
app.use(notFound);
app.use(errorHandler);

module.exports = app;
