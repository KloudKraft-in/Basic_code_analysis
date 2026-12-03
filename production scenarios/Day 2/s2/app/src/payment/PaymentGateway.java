package payment;

public interface PaymentGateway {
    String processPayment(double amount);
}
