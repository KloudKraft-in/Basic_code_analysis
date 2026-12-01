package com.retail.orders.payment;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Approves every payment without calling anything - for local development only. */
public class StubPaymentClient implements PaymentClient {

    private static final Logger log = LoggerFactory.getLogger(StubPaymentClient.class);

    public StubPaymentClient() {
        log.info("StubPaymentClient created - payments are NOT sent anywhere");
    }

    @Override
    public String authorize(String orderId, long amountPaise) {
        return "STUB-AUTH-" + orderId;
    }

    @Override
    public String describe() {
        return "stub";
    }
}
