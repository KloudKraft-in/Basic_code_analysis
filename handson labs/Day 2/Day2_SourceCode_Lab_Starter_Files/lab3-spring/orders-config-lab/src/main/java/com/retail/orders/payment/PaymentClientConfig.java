package com.retail.orders.payment;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Creates exactly one PaymentClient bean, chosen by orders.payment.mode. */
@Configuration
public class PaymentClientConfig {

    @Bean
    @ConditionalOnProperty(prefix = "orders.payment", name = "mode", havingValue = "http")
    public PaymentClient httpPaymentClient(PaymentProperties properties,
                                           @Value("${orders.payment.base-url}") String baseUrl) {
        return new HttpPaymentClient(baseUrl, properties.timeoutMs());
    }

    @Bean
    @ConditionalOnProperty(prefix = "orders.payment", name = "mode", havingValue = "stub")
    public PaymentClient stubPaymentClient() {
        return new StubPaymentClient();
    }
}
