package com.retail.billing.config;

import java.math.BigDecimal;
import java.util.Properties;

public class TaxConfig {

    private final BigDecimal rate;

    private TaxConfig(BigDecimal rate) {
        this.rate = rate;
    }

    public static TaxConfig load(Properties props) {
        String raw = props.getProperty("billing.tax.rate");
        return new TaxConfig(new BigDecimal(raw.trim()));
    }

    public BigDecimal rate() {
        return rate;
    }
}
