package com.retail.orders.service;

import com.retail.orders.payment.PaymentClient;
import com.retail.orders.payment.PaymentProperties;
import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class OrderService {

    private static final Logger log = LoggerFactory.getLogger(OrderService.class);

    private final PaymentClient paymentClient;
    private final PaymentProperties paymentProperties;
    private final String currency;

    public OrderService(PaymentClient paymentClient, PaymentProperties paymentProperties,
                        @Value("${orders.currency}") String currency) {
        this.paymentClient = paymentClient;
        this.paymentProperties = paymentProperties;
        this.currency = currency;
        log.info("1. OrderService constructor called - dependencies injected");
    }

    @PostConstruct
    void ready() {
        log.info("2. OrderService @PostConstruct: payment={} timeoutMs={} gateway={} currency={}",
                paymentClient.describe(), paymentProperties.timeoutMs(), paymentProperties.gatewayName(), currency);
    }

    @PreDestroy
    void stopping() {
        log.info("3. OrderService @PreDestroy - application is shutting down");
    }

    public String placeOrder(String orderId, long amountPaise) {
        return paymentClient.authorize(orderId, amountPaise);
    }

    public String summary() {
        return "payment=" + paymentClient.describe() + ", timeoutMs=" + paymentProperties.timeoutMs()
                + ", gateway=" + paymentProperties.gatewayName() + ", currency=" + currency;
    }
}
