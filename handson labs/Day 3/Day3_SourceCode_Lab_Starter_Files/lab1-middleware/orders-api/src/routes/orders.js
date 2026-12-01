const express = require('express');
const controller = require('../controllers/orderController');
const validateOrder = require('../middleware/validateOrder');

const router = express.Router();

router.get('/:id', controller.getOrder);
router.get('/:id/label', controller.getShippingLabel);
router.post('/', validateOrder, controller.createOrder);

module.exports = router;
