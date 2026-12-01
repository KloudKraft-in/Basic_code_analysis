const app = require('./app');
const logger = require('./logger');

const port = Number(process.env.PORT || 3000);
app.listen(port, () => logger.info(null, `orders-api 2.4.0 listening on http://localhost:${port}`));
