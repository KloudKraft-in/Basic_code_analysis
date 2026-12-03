function calculateInvoice(payload) {
    const baseAmount = Number(payload.order.amount);
    const taxRate = Number(payload.order.tax.rate);
    const zip = payload.customer.address.zipCode;

    const totalTax = baseAmount * taxRate;
    return {
        total: Math.round((baseAmount + totalTax) * 100) / 100,
        zipCode: zip
    };
}

module.exports = { calculateInvoice };
