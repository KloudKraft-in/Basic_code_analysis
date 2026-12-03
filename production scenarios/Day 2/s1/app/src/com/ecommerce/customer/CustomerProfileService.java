package com.ecommerce.customer;

import java.util.HashMap;
import java.util.Map;

/** Looks up customer tiers and calculates the loyalty discount. */
public class CustomerProfileService {
    private final Map<String, CustomerProfile> repository = new HashMap<>();

    public CustomerProfileService() {
        repository.put("CUST-100", new CustomerProfile("CUST-100", "STANDARD"));
        repository.put("CUST-200", new CustomerProfile("CUST-200", "GOLD"));
    }

    public double calculateDiscount(String customerId, double amount) {
        // Look up the profile for this customer id
        CustomerProfile customer = repository.get(customerId);
        // NOTE: unregistered ids are simply not in the repository
        String tier = customer.getTier();
        if ("GOLD".equals(tier)) return amount * 0.10;
        return 0.0;
    }
}
