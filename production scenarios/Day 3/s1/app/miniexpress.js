'use strict';
/*
 * miniexpress.js - a tiny Express-4-compatible middleware engine (framework code: DO NOT EDIT).
 * Dispatch rules are identical to Express:
 *   - app.use(fn):   fn.length === 4  -> error-handling middleware, anything else -> normal middleware
 *   - next()         -> runs the next NORMAL middleware
 *   - next(err)      -> skips normal middleware and runs the next 4-argument error handler
 *   - a thrown error inside middleware is caught and routed like next(err)
 *   - nobody ends the response and nobody calls next()  -> the request HANGS (no implicit end)
 *   - end of stack: error -> default final handler (err.status || 500, HTML body); no error -> 404
 */
function createApp() {
    const stack = [];
    const app = {
        use(fn) { stack.push(fn); return app; },
        handle(req, res) {
            let i = 0;
            function next(err) {
                while (i < stack.length) {
                    const fn = stack[i++];
                    const isErrorHandler = fn.length === 4;
                    if (err && !isErrorHandler) continue;
                    if (!err && isErrorHandler) continue;
                    try {
                        if (err) fn(err, req, res, next); else fn(req, res, next);
                    } catch (thrown) {
                        next(thrown);
                    }
                    return;
                }
                if (err) {
                    res.statusCode = err.status || 500;
                    res.setHeader('Content-Type', 'text/html; charset=utf-8');
                    res.end('<pre>' + String(err.message) + '</pre>');
                } else {
                    res.statusCode = 404;
                    res.setHeader('Content-Type', 'text/html; charset=utf-8');
                    res.end('Cannot ' + req.method + ' ' + req.url);
                }
            }
            next();
        }
    };
    return app;
}
module.exports = { createApp };
