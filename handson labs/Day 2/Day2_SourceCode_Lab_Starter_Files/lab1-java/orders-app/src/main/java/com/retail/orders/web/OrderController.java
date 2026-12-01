package com.retail.orders.web;

import com.retail.orders.model.OrderRequest;
import com.retail.orders.model.StoreSales;
import com.retail.orders.report.ReportService;
import com.retail.orders.service.OrderService;
import java.sql.SQLException;
import java.util.List;

public class OrderController {

    private final OrderService orderService;
    private final ReportService reportService;

    public OrderController(OrderService orderService, ReportService reportService) {
        this.orderService = orderService;
        this.reportService = reportService;
    }

    public String create(String orderId, OrderRequest request) throws SQLException {
        return orderService.placeOrder(orderId, request);
    }

    public List<Long> storeReport(List<StoreSales> stores) {
        return reportService.averageOrderValues(stores);
    }
}
