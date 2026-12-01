import com.retail.orders.client.PaymentClient;
import com.retail.orders.model.*;
import com.retail.orders.report.ReportService;
import com.retail.orders.repository.OrderRepository;
import com.retail.orders.service.DiscountService;
import com.retail.orders.service.OrderService;
import com.retail.orders.web.OrderController;
import com.retail.platform.db.ConnectionPool;
import com.retail.platform.web.HttpServer;

public class DnsScenario {
    public static void main(String[] a) throws Exception {
        int open = Integer.parseInt(a[0]);
        HttpServer server = new HttpServer();
        PaymentClient okPay = new PaymentClient("payment-service:5080", "127.0.0.1", open);
        OrderRepository db = new OrderRepository(new ConnectionPool("orders-db", "orders-db-prd.internal", 5432));
        System.out.print(server.submit("2026-03-14T10:05:31.208+05:30", "http-nio-8080-exec-4", "POST /api/orders",
            new OrderController(new OrderService(new DiscountService(), okPay, db), new ReportService()), "create",
            "ORD-11902", new OrderRequest(new Customer("C-08", "Anil", LoyaltyTier.PLATINUM), 3400.0)));
    }
}
