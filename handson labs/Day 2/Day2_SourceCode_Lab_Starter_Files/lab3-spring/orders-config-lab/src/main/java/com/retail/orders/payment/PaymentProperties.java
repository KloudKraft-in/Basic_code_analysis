package com.retail.orders.payment;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * Binds every property that starts with "orders.payment".
 * orders.payment.timeout-ms is bound to timeoutMs (relaxed binding).
 */
@ConfigurationProperties(prefix = "orders.payment")
public record PaymentProperties(String mode, int timeoutMs, String gatewayName) {
}
