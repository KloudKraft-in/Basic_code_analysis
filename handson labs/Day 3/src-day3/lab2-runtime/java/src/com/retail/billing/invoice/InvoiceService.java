package com.retail.billing.invoice;

import com.retail.billing.config.TaxConfig;
import com.retail.billing.model.Customer;
import java.math.BigDecimal;
import java.math.RoundingMode;

public class InvoiceService {

    private final TaxConfig tax;

    public InvoiceService(TaxConfig tax) {
        this.tax = tax;
    }

    public String invoiceHeader(Customer customer, double net) {
        BigDecimal gross = BigDecimal.valueOf(net).multiply(BigDecimal.ONE.add(tax.rate()))
                .setScale(2, RoundingMode.HALF_UP);
        String sendTo = customer.email().toLowerCase();
        return "INVOICE for " + customer.name() + " <" + sendTo + "> gross " + gross;
    }
}
