const { app } = require('./server');

function request(label, req, expect) {
    return new Promise((resolve) => {
        const res = {
            statusCode: 0, headers: {}, body: '',
            setHeader(k, v) { this.headers[k.toLowerCase()] = v; },
            end(data) { this.body = data || ''; finish(this); }
        };
        const timer = setTimeout(() => {
            console.error(`[FAIL] ${label}: request HUNG - no response after 800 ms (a gateway would return 504)`);
            resolve(false);
        }, 800);
        function finish(r) {
            clearTimeout(timer);
            let ok = r.statusCode === expect.status && (r.headers['content-type'] || '').includes('application/json');
            try { ok = ok && expect.check(JSON.parse(r.body)); } catch (e) { ok = false; }
            console.log(`[${ok ? 'PASS' : 'FAIL'}] ${label}: HTTP ${r.statusCode} ${ok ? '' : r.headers['content-type'] + ' ' + r.body}`);
            resolve(ok);
        }
        app.handle(req, res);
    });
}

(async () => {
    const good = { 'authorization': 'Bearer valid-corp-token' };
    const results = [
        await request('Valid token  -> 200 with user', { method: 'GET', url: '/api/v1/orders', headers: good },
            { status: 200, check: b => b.status === 'success' && b.user.id === 'usr-4421' }),
        await request('No token     -> 401 JSON from error handler', { method: 'GET', url: '/api/v1/orders', headers: {} },
            { status: 401, check: b => b.error === 'Unauthorized' }),
        await request('Controller throws -> 500 JSON from error handler', { method: 'GET', url: '/api/v1/orders/explode', headers: good },
            { status: 500, check: b => b.error === 'Order store unavailable' }),
    ];
    process.exit(results.every(Boolean) ? 0 : 1);
})();
