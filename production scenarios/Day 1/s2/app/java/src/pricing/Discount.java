package pricing;

public class Discount {
    private static final int GOLD_PERCENT = 5;
    private static final int PLATINUM_PERCENT = 10;

    public static double discountFor(String tier, double subtotal) {
        int percent = 0;
        if ("GOLD".equals(tier)) {
            percent = GOLD_PERCENT;
        } else if ("PLATINUM".equals(tier)) {
            percent = PLATINUM_PERCENT;
        }
        double rate = percent / 100;
        return subtotal * rate;
    }
}
