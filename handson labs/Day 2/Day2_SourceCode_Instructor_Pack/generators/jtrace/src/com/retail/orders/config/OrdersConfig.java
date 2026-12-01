package com.retail.orders.config;

import java.util.Properties;

public class OrdersConfig {

    private final int paymentTimeoutMs;

    private OrdersConfig(int paymentTimeoutMs) {
        this.paymentTimeoutMs = paymentTimeoutMs;
    }

    public static OrdersConfig load(Properties props) {
        String raw = props.getProperty("orders.payment.timeout-ms");
        try {
            return new OrdersConfig(Integer.parseInt(raw));
        } catch (NumberFormatException e) {
            throw new IllegalStateException("Invalid value for orders.payment.timeout-ms: '" + raw + "'", e);
        }
    }

    public int paymentTimeoutMs() {
        return paymentTimeoutMs;
    }
}
