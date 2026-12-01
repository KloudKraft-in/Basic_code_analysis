package com.retail.orders;

import com.retail.orders.config.OrdersConfig;
import java.util.Properties;

public class OrdersApplication {

    public static void main(String[] args) {
        Properties props = new Properties();
        props.setProperty("orders.payment.timeout-ms", args.length > 0 ? args[0] : "5000");
        OrdersConfig config = OrdersConfig.load(props);
        System.out.println("Started OrdersApplication (payment timeout " + config.paymentTimeoutMs() + " ms)");
    }
}
