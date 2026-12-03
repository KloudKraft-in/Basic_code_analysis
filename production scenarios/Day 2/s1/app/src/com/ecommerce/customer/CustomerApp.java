package com.ecommerce.customer;

import java.util.List;
import org.apache.catalina.core.ApplicationFilterChain;
import org.springframework.boot.web.servlet.support.ErrorPageFilter;
import org.springframework.web.filter.CharacterEncodingFilter;
import org.springframework.web.filter.FormContentFilter;
import org.springframework.web.filter.RequestContextFilter;
import org.springframework.web.servlet.DispatcherServlet;

/** Simulates three onboarding API calls hitting the web container. */
public class CustomerApp {
    public static void main(String[] args) {
        DispatcherServlet servlet = new DispatcherServlet(new CustomerController(new CustomerProfileService()));
        ApplicationFilterChain chain = new ApplicationFilterChain(
                List.of(new ErrorPageFilter(), new RequestContextFilter(), new FormContentFilter(), new CharacterEncodingFilter()),
                servlet);
        for (String id : new String[] {"CUST-200", "CUST-100", "CUST-999"}) {
            String response = chain.run("/api/customers/" + id + "/discount?amount=200");
            System.out.println(id + " -> " + response);
        }
    }
}
