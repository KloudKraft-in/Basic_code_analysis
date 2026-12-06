package com.retail.billing;

import com.retail.billing.config.TaxConfig;
import com.retail.billing.invoice.InvoiceService;
import com.retail.billing.model.Customer;
import java.io.FileReader;
import java.io.IOException;
import java.util.List;
import java.util.Properties;

public class BillingApplication {

    public static void main(String[] args) throws IOException {
        Properties props = new Properties();
        try (FileReader reader = new FileReader(args[0])) {
            props.load(reader);
        }
        TaxConfig tax = TaxConfig.load(props);
        System.out.println("billing-service started (tax rate " + tax.rate() + ")");

        InvoiceService invoices = new InvoiceService(tax);
        List<Customer> customers = List.of(
                new Customer("C-101", "Asha Rao", "Asha.Rao@Example.com"),
                new Customer("G-907", "Guest", null));
        for (Customer customer : customers) {
            System.out.println(invoices.invoiceHeader(customer, 1000.0));
        }
    }
}
