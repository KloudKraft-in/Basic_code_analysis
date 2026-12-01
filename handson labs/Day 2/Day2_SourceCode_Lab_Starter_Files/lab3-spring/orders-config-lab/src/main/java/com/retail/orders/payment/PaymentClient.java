package com.retail.orders.payment;

public interface PaymentClient {

    String authorize(String orderId, long amountPaise);

    String describe();
}
