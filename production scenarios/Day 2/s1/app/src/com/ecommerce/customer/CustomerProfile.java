package com.ecommerce.customer;

public class CustomerProfile {
    private final String id;
    private final String tier;

    public CustomerProfile(String id, String tier) {
        this.id = id;
        this.tier = tier;
    }

    public String getId() { return id; }
    public String getTier() { return tier; }
}
