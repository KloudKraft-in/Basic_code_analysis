package payment;

import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

@Component
@Profile("production")
public class StripePaymentGateway implements PaymentGateway {
    public String processPayment(double amount) {
        return "STRIPE_PROD_SUCCESS: " + amount;
    }
}
