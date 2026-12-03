package payment;

import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

@Component
@Profile("dev")
public class MockPaymentGateway implements PaymentGateway {
    public String processPayment(double amount) {
        return "DEV_MOCK_SUCCESS: " + amount;
    }
}
