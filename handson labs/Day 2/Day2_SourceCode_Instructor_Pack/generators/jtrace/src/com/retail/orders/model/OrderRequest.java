package com.retail.orders.model;

public record OrderRequest(Customer customer, double subtotal) { }
