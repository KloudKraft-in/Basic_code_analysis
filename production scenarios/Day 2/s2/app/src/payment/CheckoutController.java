package payment;

import org.springframework.stereotype.Component;

@Component
public class CheckoutController {
    private final PaymentGateway gateway;

    public CheckoutController(PaymentGateway gateway) {
        this.gateway = gateway;
    }

    public String checkout(double amount) {
        return gateway.processPayment(amount);
    }
}
