package com.retail.orders.report;

import com.retail.orders.model.StoreSales;
import java.util.List;

public class ReportService {

    /** Average order value per store, in rupees. */
    public List<Long> averageOrderValues(List<StoreSales> stores) {
        return stores.stream()
                .map(s -> s.revenue() / s.orders())
                .toList();
    }
}
