package com.ecommerce.customer;

/** REST-style controller: GET /api/customers/{id}/discount?amount=NNN */
public class CustomerController {
    private final CustomerProfileService service;

    public CustomerController(CustomerProfileService service) {
        this.service = service;
    }

    public String getDiscount(String customerId, double amount) {
        double discount = service.calculateDiscount(customerId, amount);
        return "{\"discount\":" + discount + "}";
    }
}
