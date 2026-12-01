import com.retail.inventory.reservation.ReservationService;
import com.retail.inventory.warehouse.WarehouseRouter;
import com.retail.inventory.web.ReservationController;
import com.retail.platform.web.HttpServer;
import java.util.List;

public class InventoryScenario {
    public static void main(String[] a) throws Exception {
        HttpServer server = new HttpServer("inventory-service");
        ReservationController c = new ReservationController(new ReservationService(new WarehouseRouter()));
        System.out.print(server.submit(a[0], a[1], a[2], "POST /v1/reservations", c, "create",
                List.of("TSHIRT-M", "JACKET-L"), a[3]));
    }
}
