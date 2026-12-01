import com.retail.orders.client.PaymentClient;
import com.retail.orders.model.*;
import com.retail.orders.report.ReportService;
import com.retail.orders.repository.OrderRepository;
import com.retail.orders.service.DiscountService;
import com.retail.orders.service.OrderService;
import com.retail.orders.web.OrderController;
import com.retail.platform.db.ConnectionPool;
import com.retail.platform.web.HttpServer;
import java.io.FileWriter;
import java.util.List;

/** Instructor tool: generates the Lab 1 log files by really running the code. */
public class Scenarios {
    public static void main(String[] a) throws Exception {
        String dir = a[0];
        int open = Integer.parseInt(a[1]);
        HttpServer server = new HttpServer();
        DiscountService disc = new DiscountService();
        PaymentClient okPay = new PaymentClient("payment-service:5080", "127.0.0.1", open);
        PaymentClient badPay = new PaymentClient("payment-service:5080", "127.0.0.1", 1);
        OrderRepository okDb = new OrderRepository(new ConnectionPool("orders-db", "127.0.0.1", open));
        OrderRepository badDb = new OrderRepository(new ConnectionPool("orders-db", "127.0.0.1", 2));
        ReportService rep = new ReportService();
        write(dir + "/T1-guest-checkout.log", server.submit("2026-03-12T10:14:03.221+05:30", "http-nio-8080-exec-3",
            "POST /api/orders", new OrderController(new OrderService(disc, okPay, okDb), rep), "create",
            "ORD-10442", new OrderRequest(new Customer("G-77", "Guest", null), 500.0)));
        write(dir + "/T3-payment-unavailable.log", server.submit("2026-03-12T11:02:47.905+05:30", "http-nio-8080-exec-7",
            "POST /api/orders", new OrderController(new OrderService(disc, badPay, okDb), rep), "create",
            "ORD-10518", new OrderRequest(new Customer("C-12", "Ravi", LoyaltyTier.GOLD), 2000.0)));
        write(dir + "/T4-database-pool.log", server.submit("2026-03-12T11:40:12.316+05:30", "http-nio-8080-exec-2",
            "POST /api/orders", new OrderController(new OrderService(disc, okPay, badDb), rep), "create",
            "ORD-10561", new OrderRequest(new Customer("C-31", "Meera", LoyaltyTier.SILVER), 1200.0)));
        write(dir + "/T5-store-report.log", server.submit("2026-03-12T12:05:58.774+05:30", "http-nio-8080-exec-5",
            "GET /api/reports/stores", new OrderController(new OrderService(disc, okPay, okDb), rep), "storeReport",
            List.of(new StoreSales("S01", 182000, 91), new StoreSales("S02", 96000, 40), new StoreSales("S09", 0, 0))));
    }

    static void write(String file, String text) throws Exception {
        try (FileWriter w = new FileWriter(file)) { w.write(text); }
    }
}
