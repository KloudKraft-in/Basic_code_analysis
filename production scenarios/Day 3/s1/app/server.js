const { createApp } = require('./miniexpress');

const app = createApp();

// 1. Request logger
function logger(req, res, next) {
    req.log = `[LOG] ${req.method} ${req.url}`;
    next();
}

// 2. Authentication guard
function authGuard(req, res, next) {
    const header = req.headers['authorization'];
    if (header === 'Bearer valid-corp-token') {
        req.user = { id: 'usr-4421', role: 'admin' };
    } else {
        const err = new Error('Unauthorized');
        err.status = 401;
        next(err);
    }
}

// 3. Controller
function controller(req, res, next) {
    if (req.url === '/api/v1/orders/explode') {
        throw new Error('Order store unavailable');
    }
    res.statusCode = 200;
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ status: 'success', user: req.user }));
}

// 4. Global error handler
function errorHandler(err, req, res) {
    res.statusCode = err.status || 500;
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ error: err.message }));
}

app.use(logger);
app.use(authGuard);
app.use(controller);
app.use(errorHandler);

module.exports = { app, errorHandler };
