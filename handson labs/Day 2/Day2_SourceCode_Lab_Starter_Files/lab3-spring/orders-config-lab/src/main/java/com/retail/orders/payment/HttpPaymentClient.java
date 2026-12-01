package com.retail.orders.payment;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Calls the real payment-service over HTTP (network call omitted in this lab). */
public class HttpPaymentClient implements PaymentClient {

    private static final Logger log = LoggerFactory.getLogger(HttpPaymentClient.class);

    private final String baseUrl;
    private final int timeoutMs;

    public HttpPaymentClient(String baseUrl, int timeoutMs) {
        this.baseUrl = baseUrl;
        this.timeoutMs = timeoutMs;
        log.info("HttpPaymentClient created: baseUrl={} timeoutMs={}", baseUrl, timeoutMs);
    }

    @Override
    public String authorize(String orderId, long amountPaise) {
        return "HTTP-AUTH-" + orderId;
    }

    @Override
    public String describe() {
        return "http(" + baseUrl + ", " + timeoutMs + " ms)";
    }
}
