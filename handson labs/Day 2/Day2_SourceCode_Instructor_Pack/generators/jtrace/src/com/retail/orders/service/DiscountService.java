package com.retail.orders.service;

import com.retail.orders.model.Customer;

public class DiscountService {

    public double loyaltyDiscount(Customer customer, double subtotal) {
        int percent = customer.loyaltyTier().getDiscountPercent();
        return Math.round(subtotal * percent) / 100.0;
    }
}
