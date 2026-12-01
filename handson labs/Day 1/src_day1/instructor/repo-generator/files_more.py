from files_base import F

# ---------------- payment-service (C#) ----------------
F["payment-service/PaymentService.csproj@4"] = """<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <RootNamespace>Retail.Payments</RootNamespace>
    <Version>{VERSION}</Version>
  </PropertyGroup>

</Project>
"""

F["payment-service/Program.cs@4"] = """using Retail.Payments.Services;

var builder = WebApplication.CreateBuilder(args);

// Configuration is loaded in this order (later sources override earlier ones):
//   appsettings.json -> appsettings.{ASPNETCORE_ENVIRONMENT}.json -> environment variables
builder.Services.AddControllers();
builder.Services.Configure<PaymentGatewayOptions>(builder.Configuration.GetSection("PaymentGateway"));
builder.Services.AddSingleton<PaymentProcessor>();

var app = builder.Build();
app.MapControllers();
app.Run();
"""

F["payment-service/Controllers/PaymentsController.cs@4"] = """using Microsoft.AspNetCore.Mvc;
using Retail.Payments.Models;
using Retail.Payments.Services;

namespace Retail.Payments.Controllers;

[ApiController]
[Route("api/payments")]
public class PaymentsController : ControllerBase
{
    private readonly PaymentProcessor _processor;

    public PaymentsController(PaymentProcessor processor)
    {
        _processor = processor;
    }

    [HttpPost("authorize")]
    public ActionResult<PaymentResult> Authorize([FromBody] PaymentRequest request)
    {
        return Ok(_processor.Authorize(request));
    }
}
"""

F["payment-service/Models/PaymentModels.cs@4"] = """namespace Retail.Payments.Models;

public record PaymentRequest(string OrderId, decimal Amount, string Currency);

public record PaymentResult(string OrderId, bool Approved, string GatewayEndpoint);
"""

F["payment-service/Services/PaymentGatewayOptions.cs@4"] = """namespace Retail.Payments.Services;

public class PaymentGatewayOptions
{
    public string? BaseUrl { get; set; }
    public int TimeoutSeconds { get; set; } = 10;
    public int RetryCount { get; set; } = 0;
}
"""

F["payment-service/Services/PaymentProcessor.cs@4"] = """using Microsoft.Extensions.Options;
using Retail.Payments.Models;

namespace Retail.Payments.Services;

public class PaymentProcessor
{
    private readonly PaymentGatewayOptions _options;

    public PaymentProcessor(IOptions<PaymentGatewayOptions> options)
    {
        _options = options.Value;
    }

    public PaymentResult Authorize(PaymentRequest request)
    {
        var endpoint = _options.BaseUrl.TrimEnd('/') + "/authorize";
        var approved = request.Amount > 0 && request.Currency == "INR";
        return new PaymentResult(request.OrderId, approved, endpoint);
    }
}
"""

F["payment-service/Services/PaymentProcessor.cs@9"] = """using Microsoft.Extensions.Options;
using Retail.Payments.Models;

namespace Retail.Payments.Services;

public class PaymentProcessor
{
    private readonly PaymentGatewayOptions _options;

    public PaymentProcessor(IOptions<PaymentGatewayOptions> options)
    {
        _options = options.Value;
    }

    public PaymentResult Authorize(PaymentRequest request)
    {
        var endpoint = _options.BaseUrl.TrimEnd('/') + "/authorize";
        for (var attempt = 0; attempt <= _options.RetryCount; attempt++)
        {
            var approved = request.Amount > 0 && request.Currency == "INR";
            if (approved)
            {
                return new PaymentResult(request.OrderId, true, endpoint);
            }
        }
        return new PaymentResult(request.OrderId, false, endpoint);
    }
}
"""

F["payment-service/appsettings.json@4"] = """{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*",
  "PaymentGateway": {
    "TimeoutSeconds": 10,
    "RetryCount": 0
  },
  "ConnectionStrings": {
    "PaymentsDb": "Host=localhost;Database=payments;Username=payments_app"
  }
}
"""

F["payment-service/appsettings.Development.json@4"] = """{
  "Logging": {
    "LogLevel": {
      "Default": "Debug"
    }
  },
  "PaymentGateway": {
    "BaseUrl": "https://sandbox.pay.retailco.example/api"
  }
}
"""

F["payment-service/appsettings.json@9"] = F["payment-service/appsettings.json@4"].replace('"RetryCount": 0', '"RetryCount": 2')

F["payment-service/appsettings.Production.json@7"] = """{
  "PaymentGateway": {
    "BaseUrl": "https://pay.retailco.example/api",
    "TimeoutSeconds": 5
  },
  "ConnectionStrings": {
    "PaymentsDb": "Host=payments-db.prod.retailco.internal;Database=payments;Username=payments_app"
  }
}
"""

F["payment-service/tests/PaymentService.Tests/PaymentProcessorTests.cs@4"] = """using Microsoft.Extensions.Options;
using Retail.Payments.Models;
using Retail.Payments.Services;
using Xunit;

namespace Retail.Payments.Tests;

public class PaymentProcessorTests
{
    [Fact]
    public void ApprovesPositiveInrAmount()
    {
        var options = Options.Create(new PaymentGatewayOptions { BaseUrl = "https://sandbox.pay.retailco.example/api" });
        var result = new PaymentProcessor(options).Authorize(new PaymentRequest("O1", 100m, "INR"));
        Assert.True(result.Approved);
    }
}
"""

# ---------------- web-frontend (JavaScript) ----------------
F["web-frontend/package.json@5"] = """{
  "name": "web-frontend",
  "version": "{VERSION}",
  "description": "RetailCo customer web pages",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "test": "node --test test/"
  },
  "engines": {
    "node": ">=20"
  }
}
"""

F["web-frontend/src/index.js@5"] = """// Entry point of the web-frontend (started with: npm start)
const config = require('./config/loadConfig');
const { createOrder } = require('./api/orderClient');
const { formatOrderSummary } = require('./utils/format');

async function main() {
  console.log(`web-frontend starting (env=${config.env}, api=${config.apiBaseUrl})`);
  const order = await createOrder(config.apiBaseUrl, { customerId: 'G1', subtotal: 500 });
  console.log(formatOrderSummary(order, config.currency));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""

F["web-frontend/src/config/loadConfig.js@5"] = """// Loads config/default.json, then overrides it with config/<NODE_ENV>.json if that file exists.
const fs = require('fs');
const path = require('path');

const env = process.env.NODE_ENV || 'development';
const configDir = path.join(__dirname, '..', '..', 'config');

function readJson(file) {
  return JSON.parse(fs.readFileSync(path.join(configDir, file), 'utf8'));
}

const defaults = readJson('default.json');
const envFile = `${env}.json`;
const overrides = fs.existsSync(path.join(configDir, envFile)) ? readJson(envFile) : {};

module.exports = { ...defaults, ...overrides, env };
"""

F["web-frontend/src/api/orderClient.js@5"] = """// Calls order-service: POST {apiBaseUrl}/api/orders
async function createOrder(apiBaseUrl, request) {
  const response = await fetch(`${apiBaseUrl}/api/orders`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });
  if (!response.ok) {
    throw new Error(`order-service returned HTTP ${response.status}`);
  }
  return response.json();
}

module.exports = { createOrder };
"""

F["web-frontend/src/utils/format.js@5"] = """// Formatting helpers for order pages
function formatMoney(amount, currency) {
  return `${currency} ${amount.toFixed(2)}`;
}

function formatOrderSummary(order, currency) {
  return [
    `Order ${order.id}`,
    `Subtotal: ${formatMoney(order.subtotal, currency)}`,
    `Total:    ${formatMoney(order.total, currency)}`,
  ].join('\\n');
}

module.exports = { formatMoney, formatOrderSummary };
"""

F["web-frontend/src/utils/format.js@12"] = """// Formatting helpers for order pages
function formatMoney(amount, currency) {
  return `${currency} ${amount.toFixed(2)}`;
}

function formatOrderSummary(order, currency) {
  // ORD-412: show the loyalty discount separately
  const loyalty = order.discounts.loyalty;
  return [
    `Order ${order.id}`,
    `Subtotal: ${formatMoney(order.subtotal, currency)}`,
    `Loyalty:  -${formatMoney(loyalty, currency)}`,
    `Total:    ${formatMoney(order.total, currency)}`,
  ].join('\\n');
}

module.exports = { formatMoney, formatOrderSummary };
"""

F["web-frontend/config/default.json@5"] = """{
  "apiBaseUrl": "http://localhost:8080",
  "currency": "INR",
  "requestTimeoutMs": 5000
}
"""

F["web-frontend/config/production.json@7"] = """{
  "apiBaseUrl": "https://shop.retailco.example",
  "requestTimeoutMs": 3000
}
"""

F["web-frontend/test/format.test.js@5"] = """const test = require('node:test');
const assert = require('node:assert');
const { formatMoney } = require('../src/utils/format');

test('formats money with two decimals', () => {
  assert.strictEqual(formatMoney(500, 'INR'), 'INR 500.00');
});
"""

# ---------------- inventory-service (Gradle) ----------------
F["inventory-service/settings.gradle@6"] = """rootProject.name = 'inventory-service'
"""

F["inventory-service/build.gradle@6"] = """plugins {
    id 'java'
    id 'org.springframework.boot' version '3.3.5'
    id 'io.spring.dependency-management' version '1.1.6'
}

group = 'com.retail'
version = '{VERSION}'

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(17)
    }
}

repositories {
    mavenCentral()
}

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-web'
    testImplementation 'org.springframework.boot:spring-boot-starter-test'
}
"""

F["inventory-service/src/main/java/com/retail/inventory/InventoryApplication.java@6"] = """package com.retail.inventory;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class InventoryApplication {

    public static void main(String[] args) {
        SpringApplication.run(InventoryApplication.class, args);
    }
}
"""

F["inventory-service/src/main/java/com/retail/inventory/StockController.java@6"] = """package com.retail.inventory;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StockController {

    private final int reorderThreshold;

    public StockController(@Value("${inventory.reorder-threshold}") int reorderThreshold) {
        this.reorderThreshold = reorderThreshold;
    }

    @GetMapping("/api/stock/{sku}")
    public String stock(@PathVariable String sku) {
        int onHand = 42;
        return onHand <= reorderThreshold ? sku + ":REORDER" : sku + ":OK";
    }
}
"""

F["inventory-service/src/main/resources/application.properties@6"] = """server.port=8081
spring.application.name=inventory-service
inventory.reorder-threshold=20
inventory.warehouse-code=BLR-01
"""

F["inventory-service/src/test/java/com/retail/inventory/StockControllerTest.java@6"] = """package com.retail.inventory;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class StockControllerTest {

    @Test
    void reportsOkAboveThreshold() {
        assertEquals("SKU-1:OK", new StockController(20).stock("SKU-1"));
    }
}
"""

# ---------------- deploy ----------------
F["deploy/docker-compose.yml@7"] = """# Runtime environment for all services. Environment variables select the configuration profile.
services:
  order-service:
    image: retailco/order-service:{VERSION}
    environment:
      SPRING_PROFILES_ACTIVE: prod
      ORDERS_DB_PASSWORD: ${ORDERS_DB_PASSWORD}
    ports: ["8080:8080"]
  inventory-service:
    image: retailco/inventory-service:{VERSION}
    ports: ["8081:8081"]
  payment-service:
    image: retailco/payment-service:{VERSION}
    environment:
      ASPNETCORE_ENVIRONMENT: Production
      PaymentGateway__RetryCount: "1"
    ports: ["5080:8080"]
  web-frontend:
    image: retailco/web-frontend:{VERSION}
    environment:
      NODE_ENV: production
    ports: ["3000:3000"]
"""

# ---------------- release 1.2 commit 13 (prod config, valid) ----------------
F["order-service/src/main/resources/application-prod.yml@13"] = """server:
  port: 8080

orders:
  payment:
    base-url: http://payment-service:5080
    timeout-ms: 4000
  inventory:
    base-url: http://inventory-service:8081

spring:
  datasource:
    url: jdbc:postgresql://orders-db-02.prod.retailco.internal:5432/orders
    username: orders_app
    password: ${ORDERS_DB_PASSWORD}
"""

# ---------------- config/release-1.3 branch: files WITH ERRORS (Lab 5) ----------------
F["order-service/src/main/resources/application-prod.yml@cfg"] = (
    "server:\n"
    "  port: 8080\n"
    "\n"
    "orders:\n"
    "  discount:\n"
    "    seasonal-percent: 10\n"
    "  payment:\n"
    "    base-url: http://payment-service:5080\n"
    "\ttimeout-ms: 30s\n"
    "  inventory:\n"
    "    base-url: http://inventory-service:8081\n"
    "\n"
    "spring:\n"
    "  datasource:\n"
    "    url: jdbc:postgresql://orders-db-02.prod.retailco.internal:5432/orders\n"
    "    username: orders_app\n"
    "    password: ${ORDERS_DB_PASSWORD}\n"
)

F["inventory-service/src/main/resources/application.properties@cfg"] = """server.port=8081
spring.application.name=inventory-service
inventory.reorder-threshold=20
inventory.warehouse-code=BLR-01
# 1.3.0: lower threshold for the festive season
inventory.reorder-threshold=1O
"""

F["payment-service/appsettings.json@cfg"] = """{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*",
  "PaymentGateway": {
    "TimeoutSeconds": 10,
    "RetryCount": 2,
  },
  "ConnectionStrings": {
    "PaymentsDb": "Host=localhost;Database=payments;Username=payments_app"
  }
}
"""

F["payment-service/appsettings.Production.json@cfg"] = """{
  "PaymentGatway": {
    "BaseUrl": "https://pay.retailco.example/api/v2",
    "TimeoutSeconds": 5
  },
  "ConnectionStrings": {
    "PaymentsDb": "Host=payments-db.prod.retailco.internal;Database=payments;Username=payments_app"
  }
}
"""

F["web-frontend/config/production.json@cfg"] = """{
  "apiBaseUrl": "http://localhost:8080",
  "requestTimeoutMs": 3000
}
"""
