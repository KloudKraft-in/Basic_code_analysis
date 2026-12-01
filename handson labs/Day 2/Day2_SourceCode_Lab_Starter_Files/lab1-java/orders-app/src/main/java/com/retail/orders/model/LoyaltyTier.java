package com.retail.orders.model;

public enum LoyaltyTier {
    SILVER(5), GOLD(10), PLATINUM(15);

    private final int discountPercent;

    LoyaltyTier(int discountPercent) {
        this.discountPercent = discountPercent;
    }

    public int getDiscountPercent() {
        return discountPercent;
    }
}
