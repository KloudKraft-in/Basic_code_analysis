package com.retail.orders.web;

import com.retail.orders.service.OrderService;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @GetMapping("/orders/config-summary")
    public Map<String, String> configSummary() {
        return Map.of("summary", orderService.summary());
    }

    @PostMapping("/orders/{orderId}")
    public Map<String, String> place(@PathVariable String orderId) {
        return Map.of("authorization", orderService.placeOrder(orderId, 150000));
    }
}
