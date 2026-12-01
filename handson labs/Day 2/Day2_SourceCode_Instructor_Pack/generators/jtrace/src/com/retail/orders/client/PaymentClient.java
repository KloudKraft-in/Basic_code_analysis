package com.retail.orders.client;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;

public class PaymentClient {

    private final String label;
    private final String host;
    private final int port;

    public PaymentClient(String label, String host, int port) {
        this.label = label;
        this.host = host;
        this.port = port;
    }

    public boolean authorize(String orderId, double amount) {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress(host, port), 3000);
            return true;
        } catch (IOException e) {
            throw new PaymentUnavailableException("payment-service unreachable at " + label + " for order " + orderId, e);
        }
    }
}
