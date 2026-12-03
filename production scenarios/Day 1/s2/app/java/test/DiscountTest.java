import pricing.Discount;

public class DiscountTest {
    static int failed = 0;
    static void check(String name, double expected, double actual) {
        boolean ok = Math.abs(expected - actual) < 1e-9;
        System.out.println("[" + (ok ? "PASS" : "FAIL") + "] " + name + ": expected " + expected + ", got " + actual);
        if (!ok) failed++;
    }
    public static void main(String[] args) {
        check("GOLD 200", 10.0, Discount.discountFor("GOLD", 200.0));
        check("PLATINUM 1000", 100.0, Discount.discountFor("PLATINUM", 1000.0));
        check("STANDARD 500", 0.0, Discount.discountFor("STANDARD", 500.0));
        System.exit(failed == 0 ? 0 : 1);
    }
}
