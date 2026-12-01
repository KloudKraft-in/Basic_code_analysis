# File contents for the retail-orders sample repository, by version.
F = {}

F["README.md@1"] = """# retail-orders

Monorepo for the RetailCo online ordering platform.

| Module | Technology | Build | Owner |
|---|---|---|---|
| order-service | Java 17, Spring Boot | Maven (`pom.xml`) | Orders team |
| payment-service | C#, ASP.NET Core 8 | .NET (`PaymentService.csproj`) | Payments team |
| inventory-service | Java 17, Spring Boot | Gradle (`build.gradle`) | Inventory team |
| web-frontend | JavaScript, Node.js 20 | npm (`package.json`) | Web team |

See `docs/architecture.md` for how the services call each other and `.github/CODEOWNERS` for review ownership.

## Repository layout

```
order-service/       src/main/java (code)  src/main/resources (config)  src/test/java (tests)
payment-service/     Controllers/ Services/ (code)  appsettings*.json (config)  tests/ (tests)
inventory-service/   src/main/java  src/main/resources  src/test/java
web-frontend/        src/ (code)  config/ (config)  test/ (tests)
deploy/              docker-compose.yml (runtime environment variables)
docs/                architecture and runbooks
```

## Build

| Module | Command |
|---|---|
| order-service | `cd order-service && mvn -q package` |
| inventory-service | `cd inventory-service && gradle build` |
| payment-service | `cd payment-service && dotnet build` |
| web-frontend | `cd web-frontend && npm install && npm test` |

## Releases

Releases are tagged `vMAJOR.MINOR.PATCH` on `main`. Release notes are in the tag message (`git show v1.2.0`).
"""

F["CODEOWNERS@1"] = """# Review owners. The LAST matching pattern wins.
*                               @retailco/platform-team
/order-service/                 @retailco/orders-team
/inventory-service/             @retailco/inventory-team
/payment-service/               @retailco/payments-team
/web-frontend/                  @retailco/web-team
/deploy/                        @retailco/platform-team
**/application-prod.yml         @retailco/platform-team @retailco/orders-team
**/appsettings.Production.json  @retailco/platform-team @retailco/payments-team
"""

F["docs/architecture.md@1"] = """# Architecture

```
 Browser
    |
 web-frontend (Node.js)  --HTTP-->  order-service (Spring Boot, :8080)
                                        |  POST /api/orders
                                        |----HTTP----> payment-service (ASP.NET Core, :5080)  /api/payments/authorize
                                        |----HTTP----> inventory-service (Spring Boot, :8081)  /api/stock/{sku}
                                        |
                                     orders database (PostgreSQL)
```

| Business capability | Service | Entry point |
|---|---|---|
| Place and view orders, discounts | order-service | `OrderServiceApplication.main` |
| Card payment authorisation | payment-service | `Program.cs` (top-level statements) |
| Stock availability | inventory-service | `InventoryApplication.main` |
| Customer web pages | web-frontend | `src/index.js` |

Incident routing: the owning team of a service is the team in `.github/CODEOWNERS` for that folder.
"""

F[".gitignore@1"] = """target/
build/
bin/
obj/
node_modules/
*.log
.idea/
.vscode/
"""

# ---------------- order-service ----------------
F["order-service/pom.xml@2"] = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.3.5</version>
    </parent>

    <groupId>com.retail</groupId>
    <artifactId>order-service</artifactId>
    <version>{VERSION}</version>
    <name>order-service</name>

    <properties>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>
</project>
"""

F["order-service/src/main/java/com/retail/orders/OrderServiceApplication.java@2"] = """package com.retail.orders;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class OrderServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderServiceApplication.class, args);
    }
}
"""

F["order-service/src/main/java/com/retail/orders/controller/OrderController.java@2"] = """package com.retail.orders.controller;

import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.service.OrderService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping
    public Order create(@RequestBody OrderRequest request) {
        return orderService.placeOrder(request);
    }

    @GetMapping("/{id}")
    public Order get(@PathVariable String id) {
        return orderService.findOrder(id);
    }
}
"""

F["order-service/src/main/java/com/retail/orders/model/Order.java@2"] = """package com.retail.orders.model;

public class Order {

    private final String id;
    private final String customerId;
    private final double subtotal;
    private final double discount;

    public Order(String id, String customerId, double subtotal, double discount) {
        this.id = id;
        this.customerId = customerId;
        this.subtotal = subtotal;
        this.discount = discount;
    }

    public String getId() { return id; }
    public String getCustomerId() { return customerId; }
    public double getSubtotal() { return subtotal; }
    public double getDiscount() { return discount; }
    public double getTotal() { return subtotal - discount; }
}
"""

F["order-service/src/main/java/com/retail/orders/model/OrderRequest.java@2"] = """package com.retail.orders.model;

public class OrderRequest {

    private Customer customer;
    private double subtotal;

    public OrderRequest() { }

    public OrderRequest(Customer customer, double subtotal) {
        this.customer = customer;
        this.subtotal = subtotal;
    }

    public Customer getCustomer() { return customer; }
    public double getSubtotal() { return subtotal; }
}
"""

F["order-service/src/main/java/com/retail/orders/model/Customer.java@2"] = """package com.retail.orders.model;

public class Customer {

    private String id;
    private String name;
    private LoyaltyTier loyaltyTier;   // null for guest customers

    public Customer() { }

    public Customer(String id, String name, LoyaltyTier loyaltyTier) {
        this.id = id;
        this.name = name;
        this.loyaltyTier = loyaltyTier;
    }

    public String getId() { return id; }
    public String getName() { return name; }
    public LoyaltyTier getLoyaltyTier() { return loyaltyTier; }
}
"""

F["order-service/src/main/java/com/retail/orders/model/LoyaltyTier.java@2"] = """package com.retail.orders.model;

public enum LoyaltyTier {
    SILVER(5),
    GOLD(10),
    PLATINUM(15);

    private final int discountPercent;

    LoyaltyTier(int discountPercent) {
        this.discountPercent = discountPercent;
    }

    public int getDiscountPercent() {
        return discountPercent;
    }
}
"""

F["order-service/src/main/resources/application.yml@2"] = """server:
  port: 8080

spring:
  application:
    name: order-service

orders:
  currency: INR
  payment:
    base-url: http://localhost:5080
    timeout-ms: 5000
  inventory:
    base-url: http://localhost:8081
"""

F["order-service/src/main/java/com/retail/orders/repository/OrderRepository.java@3"] = """package com.retail.orders.repository;

import com.retail.orders.model.Order;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Repository;

@Repository
public class OrderRepository {

    private final Map<String, Order> orders = new ConcurrentHashMap<>();

    public Order save(Order order) {
        orders.put(order.getId(), order);
        return order;
    }

    public Order findById(String id) {
        return orders.get(id);
    }
}
"""

F["order-service/src/main/java/com/retail/orders/service/OrderService.java@3"] = """package com.retail.orders.service;

import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class OrderService {

    private final OrderRepository repository;

    public OrderService(OrderRepository repository) {
        this.repository = repository;
    }

    public Order placeOrder(OrderRequest request) {
        double subtotal = request.getSubtotal();
        Order order = new Order(UUID.randomUUID().toString(), request.getCustomer().getId(), subtotal, 0.0);
        return repository.save(order);
    }

    public Order findOrder(String id) {
        return repository.findById(id);
    }
}
"""

F["order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@3"] = """package com.retail.orders.service;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.retail.orders.model.Customer;
import com.retail.orders.model.LoyaltyTier;
import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import org.junit.jupiter.api.Test;

class OrderServiceTest {

    @Test
    void placesOrderWithoutDiscount() {
        OrderService service = new OrderService(new OrderRepository());
        Order order = service.placeOrder(new OrderRequest(new Customer("C1", "Asha", LoyaltyTier.SILVER), 1000.0));
        assertEquals(1000.0, order.getTotal());
    }
}
"""

# v8: seasonal discount
F["order-service/src/main/java/com/retail/orders/service/DiscountService.java@8"] = """package com.retail.orders.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class DiscountService {

    private final double seasonalPercent;

    public DiscountService(@Value("${orders.discount.seasonal-percent:0}") double seasonalPercent) {
        this.seasonalPercent = seasonalPercent;
    }

    public double seasonalDiscount(double subtotal) {
        return round(subtotal * seasonalPercent / 100);
    }

    static double round(double value) {
        return Math.round(value * 100) / 100.0;
    }
}
"""

F["order-service/src/main/java/com/retail/orders/service/OrderService.java@8"] = """package com.retail.orders.service;

import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class OrderService {

    private final OrderRepository repository;
    private final DiscountService discountService;

    public OrderService(OrderRepository repository, DiscountService discountService) {
        this.repository = repository;
        this.discountService = discountService;
    }

    public Order placeOrder(OrderRequest request) {
        double subtotal = request.getSubtotal();
        double discount = discountService.seasonalDiscount(subtotal);
        Order order = new Order(UUID.randomUUID().toString(), request.getCustomer().getId(), subtotal, discount);
        return repository.save(order);
    }

    public Order findOrder(String id) {
        return repository.findById(id);
    }
}
"""

F["order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@8"] = """package com.retail.orders.service;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.retail.orders.model.Customer;
import com.retail.orders.model.LoyaltyTier;
import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import org.junit.jupiter.api.Test;

class OrderServiceTest {

    @Test
    void appliesSeasonalDiscount() {
        OrderService service = new OrderService(new OrderRepository(), new DiscountService(10));
        Order order = service.placeOrder(new OrderRequest(new Customer("C1", "Asha", LoyaltyTier.SILVER), 1000.0));
        assertEquals(900.0, order.getTotal());
    }
}
"""

F["order-service/src/main/resources/application.yml@8"] = """server:
  port: 8080

spring:
  application:
    name: order-service

orders:
  currency: INR
  discount:
    seasonal-percent: 0
  payment:
    base-url: http://localhost:5080
    timeout-ms: 5000
  inventory:
    base-url: http://localhost:8081
"""

# v11: loyalty discount (introduces the bug)
F["order-service/src/main/java/com/retail/orders/service/DiscountService.java@11"] = """package com.retail.orders.service;

import com.retail.orders.model.Customer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class DiscountService {

    private final double seasonalPercent;

    public DiscountService(@Value("${orders.discount.seasonal-percent:0}") double seasonalPercent) {
        this.seasonalPercent = seasonalPercent;
    }

    public double seasonalDiscount(double subtotal) {
        return round(subtotal * seasonalPercent / 100);
    }

    // ORD-412: loyalty members get their tier discount on every order
    public double loyaltyDiscount(Customer customer, double subtotal) {
        int percent = customer.getLoyaltyTier().getDiscountPercent();
        return round(subtotal * percent / 100);
    }

    static double round(double value) {
        return Math.round(value * 100) / 100.0;
    }
}
"""

F["order-service/src/main/java/com/retail/orders/service/OrderService.java@11"] = """package com.retail.orders.service;

import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class OrderService {

    private final OrderRepository repository;
    private final DiscountService discountService;

    public OrderService(OrderRepository repository, DiscountService discountService) {
        this.repository = repository;
        this.discountService = discountService;
    }

    public Order placeOrder(OrderRequest request) {
        double subtotal = request.getSubtotal();
        double discount = discountService.seasonalDiscount(subtotal)
                + discountService.loyaltyDiscount(request.getCustomer(), subtotal);
        Order order = new Order(UUID.randomUUID().toString(), request.getCustomer().getId(), subtotal, discount);
        return repository.save(order);
    }

    public Order findOrder(String id) {
        return repository.findById(id);
    }
}
"""

F["order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@11"] = """package com.retail.orders.service;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.retail.orders.model.Customer;
import com.retail.orders.model.LoyaltyTier;
import com.retail.orders.model.Order;
import com.retail.orders.model.OrderRequest;
import com.retail.orders.repository.OrderRepository;
import org.junit.jupiter.api.Test;

class OrderServiceTest {

    @Test
    void appliesSeasonalDiscount() {
        OrderService service = new OrderService(new OrderRepository(), new DiscountService(10));
        Order order = service.placeOrder(new OrderRequest(new Customer("C1", "Asha", LoyaltyTier.SILVER), 1000.0));
        assertEquals(850.0, order.getTotal());
    }

    @Test
    void appliesGoldLoyaltyDiscount() {
        OrderService service = new OrderService(new OrderRepository(), new DiscountService(0));
        Order order = service.placeOrder(new OrderRequest(new Customer("C2", "Ravi", LoyaltyTier.GOLD), 2000.0));
        assertEquals(1800.0, order.getTotal());
    }
}
"""

# fix branch (ORD-415)
F["order-service/src/main/java/com/retail/orders/service/DiscountService.java@fix"] = """package com.retail.orders.service;

import com.retail.orders.model.Customer;
import com.retail.orders.model.LoyaltyTier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class DiscountService {

    private final double seasonalPercent;

    public DiscountService(@Value("${orders.discount.seasonal-percent:0}") double seasonalPercent) {
        this.seasonalPercent = seasonalPercent;
    }

    public double seasonalDiscount(double subtotal) {
        return round(subtotal * seasonalPercent / 100);
    }

    // ORD-412: loyalty members get their tier discount on every order
    // ORD-415: guest customers have no loyalty tier - no loyalty discount
    public double loyaltyDiscount(Customer customer, double subtotal) {
        LoyaltyTier tier = customer.getLoyaltyTier();
        if (tier == null) {
            return 0.0;
        }
        return round(subtotal * tier.getDiscountPercent() / 100);
    }

    static double round(double value) {
        return Math.round(value * 100) / 100.0;
    }
}
"""

F["order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@fix"] = F["order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@11"].rstrip()[:-1] + """
    @Test
    void guestCustomerGetsNoLoyaltyDiscount() {
        OrderService service = new OrderService(new OrderRepository(), new DiscountService(0));
        Order order = service.placeOrder(new OrderRequest(new Customer("G1", "Guest", null), 500.0));
        assertEquals(500.0, order.getTotal());
    }
}
"""

F["order-service/src/main/resources/application-dev.yml@7"] = """orders:
  discount:
    seasonal-percent: 5

logging:
  level:
    com.retail: DEBUG
"""

F["order-service/src/main/resources/application-prod.yml@7"] = """server:
  port: 8080

orders:
  payment:
    base-url: http://payment-service:5080
    timeout-ms: 3000
  inventory:
    base-url: http://inventory-service:8081

spring:
  datasource:
    url: jdbc:postgresql://orders-db.prod.retailco.internal:5432/orders
    username: orders_app
    password: ${ORDERS_DB_PASSWORD}
"""
