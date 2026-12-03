'use strict';
const GOLD_PERCENT = 5;
const PLATINUM_PERCENT = 10;

function discountFor(tier, subtotal) {
    let percent = 0;
    if (tier === 'GOLD') percent = GOLD_PERCENT;
    else if (tier === 'PLATINUM') percent = PLATINUM_PERCENT;
    const rate = percent / 100;      // every JS number is a double, so 5 / 100 === 0.05
    return subtotal * rate;
}
module.exports = { discountFor };
