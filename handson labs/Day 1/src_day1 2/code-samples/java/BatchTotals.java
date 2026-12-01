// Sample 2 - The nightly batch crashes after processing every order. Why?
// Run: java BatchTotals.java
import java.util.List;

public class BatchTotals {

    public static void main(String[] args) {
        List<Double> orderTotals = List.of(1800.0, 500.0, 950.0);
        double sum = 0;
        for (int i = 0; i <= orderTotals.size(); i++) {
            sum += orderTotals.get(i);
            System.out.println("processed order " + (i + 1) + ", running total " + sum);
        }
        System.out.println("batch total " + sum);
    }
}
