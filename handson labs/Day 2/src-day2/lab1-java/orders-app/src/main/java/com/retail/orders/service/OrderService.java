package com.retail.orders.service;

import com.retail.orders.client.PaymentClient;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import java.sql.SQLException;

public class OrderService {

    private final DiscountService discounts;
    private final PaymentClient payments;
    private final OrderRepository repository;

    public OrderService(DiscountService discounts, PaymentClient payments, OrderRepository repository) {
        this.discounts = discounts;
        this.payments = payments;
        this.repository = repository;
    }

    public String placeOrder(String orderId, OrderRequest request) throws SQLException {
        double discount = discounts.loyaltyDiscount(request.customer(), request.subtotal());
        double total = request.subtotal() - discount;
        payments.authorize(orderId, total);
        repository.save(orderId, total);
        return orderId;
    }
}
