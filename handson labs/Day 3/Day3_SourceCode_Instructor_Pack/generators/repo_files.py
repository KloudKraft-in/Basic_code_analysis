"""File contents of the retail-platform monorepo, grouped by commit."""

ROOT_README = """# retail-platform

RetailCo's application monorepo. One folder per service; shared libraries in libs/.

| Folder | Service / library | Language | Package / namespace |
|---|---|---|---|
| services/orders-api | Orders API (checkout) | Node.js (Express) | @retail/orders-api |
| services/catalog-api | Product catalog | Node.js (NestJS) | @retail/catalog-api |
| services/inventory-service | Stock reservations | Java 17 | com.retail.inventory |
| services/payment-service | Payment authorization | C# / .NET 8 | Retail.Payments |
| libs/node-common | Logger, HTTP client for Node services | Node.js | @retail/node-common |
| libs/java-common | Web dispatcher and HTTP server for Java services | Java | com.retail.platform |
| config/ | Environment configuration (staging, prod) | JSON / env | - |

Ownership: see .github/CODEOWNERS (who reviews changes) and catalog/services.yaml (who runs the service, on-call).
Every service logs one line per event with `req=<request id>`; the id is passed between services in the
`x-request-id` HTTP header.
"""

CODEOWNERS = """# CODEOWNERS - the LAST matching pattern wins.
# Default owner for everything not listed below
*                                   @retail/platform-team

/services/orders-api/               @retail/checkout-team
/services/catalog-api/              @retail/catalog-team
/services/inventory-service/        @retail/inventory-team
/services/payment-service/          @retail/payments-team

/libs/                              @retail/platform-team

/config/                            @retail/release-ops
/config/**/promotions.json          @retail/marketing-ops @retail/checkout-team
"""

SERVICES_YAML = """# Service catalog - who runs each service in production
services:
  - name: orders-api
    path: services/orders-api
    language: nodejs-express
    package: "@retail/orders-api"
    team: checkout-team
    slack: "#team-checkout"
    oncall: pagerduty:checkout-primary
    log_tag: "[orders-api]"
    depends_on: [inventory-service, payment-service, catalog-api]

  - name: catalog-api
    path: services/catalog-api
    language: nodejs-nestjs
    package: "@retail/catalog-api"
    team: catalog-team
    slack: "#team-catalog"
    oncall: pagerduty:catalog-primary
    log_tag: "[catalog-api]"
    depends_on: []

  - name: inventory-service
    path: services/inventory-service
    language: java
    package: com.retail.inventory
    team: inventory-team
    slack: "#team-inventory"
    oncall: pagerduty:inventory-primary
    log_tag: "[inventory-service]"
    depends_on: [inventory-db]

  - name: payment-service
    path: services/payment-service
    language: dotnet
    package: Retail.Payments
    team: payments-team
    slack: "#team-payments"
    oncall: pagerduty:payments-primary
    log_tag: "Retail.Payments"
    depends_on: [bank-gateway, fraudshield-partner]

libraries:
  - name: node-common
    path: libs/node-common
    package: "@retail/node-common"
    team: platform-team
    slack: "#team-platform"
  - name: java-common
    path: libs/java-common
    package: com.retail.platform
    team: platform-team
    slack: "#team-platform"
"""

ROOT_PACKAGE = """{
  "name": "retail-platform",
  "private": true,
  "workspaces": ["services/orders-api", "services/catalog-api", "libs/node-common"]
}
"""

GITIGNORE = "node_modules/\ndist/\ntarget/\nbin/\nobj/\n*.class\n"

# ---------------- libs/node-common ----------------
NC_PACKAGE = """{
  "name": "@retail/node-common",
  "version": "1.3.0",
  "main": "src/index.js"
}
"""
NC_INDEX = """module.exports = {
  logger: require('./logger'),
  HttpClient: require('./httpClient'),
};
"""
NC_LOGGER = """// Shared log format for every Node service: <ISO time> <LEVEL> [<service>] req=<id> <message>
function create(service) {
  const write = (level, reqId, message) => {
    const line = `${new Date().toISOString()} ${level.padEnd(5)} [${service}] req=${reqId || '-'} ${message}`;
    (level === 'ERROR' ? console.error : console.log)(line);
  };
  return {
    info: (reqId, msg) => write('INFO', reqId, msg),
    warn: (reqId, msg) => write('WARN', reqId, msg),
    error: (reqId, msg) => write('ERROR', reqId, msg),
  };
}

module.exports = { create };
"""
NC_HTTP = """// Shared HTTP client: forwards x-request-id and turns non-2xx answers into UpstreamError.
class UpstreamError extends Error {
  constructor(service, status, method, path, reqId) {
    super(`${service} responded ${status} for ${method} ${path} (requestId=${reqId})`);
    this.name = 'UpstreamError';
    this.service = service;
    this.status = 502;
    this.upstreamStatus = status;
  }
}

class HttpClient {
  constructor(service, baseUrl, timeoutMs = 3000) {
    this.service = service;
    this.baseUrl = baseUrl;
    this.timeoutMs = timeoutMs;
  }

  async request(method, path, body, reqId) {
    const response = await fetch(new URL(path, this.baseUrl), {
      method,
      headers: { 'content-type': 'application/json', 'x-request-id': reqId },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(this.timeoutMs),
    });
    if (!response.ok) {
      throw new UpstreamError(this.service, response.status, method, path, reqId);
    }
    return response.json();
  }
}

HttpClient.UpstreamError = UpstreamError;
module.exports = HttpClient;
"""

# ---------------- services/orders-api ----------------
OA_PACKAGE = """{
  "name": "@retail/orders-api",
  "version": "2.4.0",
  "private": true,
  "main": "src/server.js",
  "dependencies": {
    "@retail/node-common": "1.3.0",
    "express": "4.21.1"
  }
}
"""
OA_SERVER = """const express = require('express');
const { logger } = require('@retail/node-common');
const ordersRouter = require('./routes/orders');

const log = logger.create('orders-api');
const app = express();

app.use((req, res, next) => {
  req.id = req.get('x-request-id') || 'req-' + Math.random().toString(16).slice(2, 8);
  res.set('x-request-id', req.id);
  next();
});
app.use(express.json());
app.use('/api/orders', ordersRouter);
app.use((err, req, res, next) => {
  const status = err.status || 500;
  log.error(req.id, `${req.method} ${req.originalUrl} status=${status} ${err.name}: ${err.message}`);
  if (err.stack) console.error(err.stack);
  res.status(status).json({ error: status >= 500 ? 'internal error' : err.message, requestId: req.id });
});

app.listen(Number(process.env.PORT || 3000));
"""
OA_ROUTES = """const express = require('express');
const controller = require('../controllers/orderController');

const router = express.Router();
router.post('/', controller.createOrder);

module.exports = router;
"""
OA_CONTROLLER = """const { logger } = require('@retail/node-common');
const orderService = require('../services/orderService');

const log = logger.create('orders-api');

async function createOrder(req, res, next) {
  try {
    log.info(req.id, `POST /api/orders items=${req.body.items.length} pin=${req.body.delivery.pin}`);
    const order = await orderService.createOrder(req.body, req.id);
    log.info(req.id, `order ${order.id} created total=${order.total}`);
    res.status(201).json(order);
  } catch (err) {
    next(err);
  }
}

module.exports = { createOrder };
"""
OA_CONFIG = """// Settings for orders-api, read from environment variables (see config/<env>/orders-api.env)
module.exports = {
  inventoryUrl: process.env.INVENTORY_URL || 'http://localhost:8081',
  paymentUrl: process.env.PAYMENT_URL || 'http://localhost:5080',
};
"""
OA_INVENTORY = """const { HttpClient } = require('@retail/node-common');
const config = require('../config');

const inventory = new HttpClient('inventory-service', config.inventoryUrl);

// Reserves stock for every item at the warehouse that serves the delivery PIN code.
async function reserveStock(items, pin, reqId) {
  const reservation = await inventory.request('POST', '/v1/reservations', { items, pin }, reqId);
  return reservation.reservationId;
}

module.exports = { reserveStock };
"""
OA_PAYMENT = """const { HttpClient } = require('@retail/node-common');
const config = require('../config');

const payments = new HttpClient('payment-service', config.paymentUrl);

async function authorize(orderId, amount, reqId) {
  return payments.request('POST', '/api/payments/authorize', { orderId, amount }, reqId);
}

module.exports = { authorize };
"""
OA_SERVICE = """const { reserveStock } = require('./inventoryClient');
const { authorize } = require('./paymentClient');

let sequence = 31000;

async function createOrder(request, reqId) {
  const subtotal = request.items.reduce((sum, item) => sum + item.qty * item.price, 0);
  const orderId = `ORD-${sequence++}`;
  const reservationId = await reserveStock(request.items, request.delivery.pin, reqId);
  await authorize(orderId, subtotal, reqId);
  return { id: orderId, reservationId, total: subtotal };
}

module.exports = { createOrder };
"""

# ---------------- libs/java-common ----------------
JC = "libs/java-common/src/main/java/com/retail/platform/"
JC_DISPATCHER = """package com.retail.platform.web;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/** Shared web framework: routes a request to a controller method by reflection. */
public class Dispatcher {

    public Object dispatch(String route, Object controller, String methodName, Object... args) {
        try {
            Method handler = findHandler(controller, methodName);
            return handler.invoke(controller, args);
        } catch (InvocationTargetException e) {
            throw new RequestFailedException("Request processing failed: " + route, e.getCause());
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("No handler for " + route, e);
        }
    }

    private Method findHandler(Object controller, String name) throws NoSuchMethodException {
        for (Method m : controller.getClass().getMethods()) {
            if (m.getName().equals(name)) {
                return m;
            }
        }
        throw new NoSuchMethodException(name);
    }
}
"""
JC_RFE = """package com.retail.platform.web;

public class RequestFailedException extends RuntimeException {
    public RequestFailedException(String message, Throwable cause) {
        super(message, cause);
    }
}
"""
JC_SERVER = """package com.retail.platform.web;

import java.io.PrintWriter;
import java.io.StringWriter;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** Shared web framework: runs each request on a worker thread and logs failures with the request id. */
public class HttpServer {

    private final String service;
    private final Dispatcher dispatcher = new Dispatcher();

    public HttpServer(String service) {
        this.service = service;
    }

    public String submit(String timestamp, String workerName, String requestId, String route,
                         Object controller, String method, Object... args) throws Exception {
        ExecutorService worker = Executors.newSingleThreadExecutor(r -> new Thread(r, workerName));
        try {
            Future<String> result = worker.submit(() -> handleRequest(timestamp, requestId, route, controller, method, args));
            return result.get();
        } finally {
            worker.shutdown();
        }
    }

    private String handleRequest(String timestamp, String requestId, String route, Object controller,
                                 String method, Object[] args) {
        try {
            dispatcher.dispatch(route, controller, method, args);
            return "";
        } catch (RuntimeException e) {
            StringWriter log = new StringWriter();
            log.write(timestamp + " ERROR 1 --- [" + service + "] [" + Thread.currentThread().getName()
                    + "] c.r.platform.web.HttpServer          : req=" + requestId + " " + e.getMessage() + "\\n");
            e.printStackTrace(new PrintWriter(log));
            return log.toString();
        }
    }
}
"""

# ---------------- services/inventory-service ----------------
IV = "services/inventory-service/src/main/java/com/retail/inventory/"
IV_POM = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.retail</groupId>
    <artifactId>inventory-service</artifactId>
    <version>3.1.0</version>
    <properties>
        <maven.compiler.release>17</maven.compiler.release>
    </properties>
</project>
"""
IV_WAREHOUSE = """package com.retail.inventory.warehouse;

public record Warehouse(String code, String city) { }
"""
IV_ROUTER_V1 = """package com.retail.inventory.warehouse;

/** Chooses the warehouse that ships to a delivery PIN code. */
public class WarehouseRouter {

    public Warehouse warehouseFor(String pin) {
        if (pin.startsWith("56")) {
            return new Warehouse("BLR-1", "Bengaluru");
        }
        if (pin.startsWith("40") || pin.startsWith("41")) {
            return new Warehouse("BOM-1", "Mumbai");
        }
        return new Warehouse("DEL-1", "Delhi");
    }
}
"""
IV_ROUTER_V2 = """package com.retail.inventory.warehouse;

import java.util.Map;

/** Chooses the warehouse that ships to a delivery PIN code (INV-233: table-driven routing). */
public class WarehouseRouter {

    private static final Map<String, Warehouse> BY_REGION = Map.of(
            "MH", new Warehouse("BOM-1", "Mumbai"),
            "DL", new Warehouse("DEL-1", "Delhi"),
            "TN", new Warehouse("MAA-1", "Chennai"));

    public Warehouse warehouseFor(String pin) {
        return BY_REGION.get(regionOf(pin));
    }

    String regionOf(String pin) {
        return switch (pin.substring(0, 2)) {
            case "56" -> "KA";
            case "40", "41" -> "MH";
            case "60" -> "TN";
            default -> "DL";
        };
    }
}
"""
IV_RES_SERVICE = """package com.retail.inventory.reservation;

import com.retail.inventory.warehouse.Warehouse;
import com.retail.inventory.warehouse.WarehouseRouter;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

public class ReservationService {

    private final WarehouseRouter router;
    private final AtomicInteger sequence = new AtomicInteger(88000);

    public ReservationService(WarehouseRouter router) {
        this.router = router;
    }

    public String reserve(List<String> skus, String pin) {
        Warehouse warehouse = router.warehouseFor(pin);
        String reservationId = "RES-" + warehouse.code() + "-" + sequence.incrementAndGet();
        return reservationId + " (" + skus.size() + " items)";
    }
}
"""
IV_CONTROLLER = """package com.retail.inventory.web;

import com.retail.inventory.reservation.ReservationService;
import java.util.List;

public class ReservationController {

    private final ReservationService reservations;

    public ReservationController(ReservationService reservations) {
        this.reservations = reservations;
    }

    /** POST /v1/reservations */
    public String create(List<String> skus, String pin) {
        return reservations.reserve(skus, pin);
    }
}
"""

# ---------------- services/catalog-api (summary) ----------------
CA_PACKAGE = """{
  "name": "@retail/catalog-api",
  "version": "1.6.0",
  "private": true,
  "dependencies": { "@nestjs/common": "10.4.15", "@nestjs/core": "10.4.15", "@retail/node-common": "1.3.0" }
}
"""
CA_CONTROLLER = """import { Controller, Get, Param, ParseIntPipe } from '@nestjs/common';
import { ProductsService } from './products.service';

@Controller('api/products')
export class ProductsController {
  constructor(private readonly products: ProductsService) {}

  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.products.findOne(id);
  }
}
"""
CA_SERVICE = """import { Injectable, NotFoundException } from '@nestjs/common';

@Injectable()
export class ProductsService {
  private readonly items = [
    { id: 1, name: 'Cotton T-shirt', price: 499 },
    { id: 2, name: 'Denim Jacket', price: 2499 },
  ];

  findOne(id: number) {
    const product = this.items.find((p) => p.id === id);
    if (!product) throw new NotFoundException(`product ${id} not found`);
    return product;
  }
}
"""

# ---------------- services/payment-service (summary) ----------------
PS = "services/payment-service/src/Retail.Payments/"
PS_CSPROJ = """<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <Version>1.4.2</Version>
  </PropertyGroup>
</Project>
"""
PS_PROCESSOR = """namespace Retail.Payments.Services;

public class PaymentProcessor
{
    private readonly ILogger<PaymentProcessor> _logger;

    public PaymentProcessor(ILogger<PaymentProcessor> logger)
    {
        _logger = logger;
    }

    public object Authorize(string orderId, decimal amount, string requestId)
    {
        _logger.LogInformation("req={RequestId} authorizing {OrderId} amount {Amount}", requestId, orderId, amount);
        return new { orderId, approved = true, reference = $"PAY-{orderId}" };
    }
}
"""

# ---------------- config ----------------
PROD_ENV = """# orders-api - production
INVENTORY_URL=http://inventory-service.prod.internal:8081
PAYMENT_URL=http://payment-service.prod.internal:5080
PROMO_RULES_FILE=/etc/retail/config/promotions.json
"""
STAGING_ENV = """# orders-api - staging
INVENTORY_URL=http://inventory-service.staging.internal:8081
PAYMENT_URL=http://payment-service.staging.internal:5080
PROMO_RULES_FILE=/etc/retail/config/promotions.json
"""
PROMO_V1 = """{
  "version": 3,
  "promotions": [
    { "code": "WELCOME5",  "type": "percent", "discount": { "percent": 5,  "maxRupees": 200 } },
    { "code": "SUMMER15",  "type": "percent", "discount": { "percent": 15, "maxRupees": 750 } },
    { "code": "FESTIVE10", "type": "percent", "discount": { "percent": 10, "maxRupees": 500 } }
  ]
}
"""
PROMO_V2 = """{
  "version": 4,
  "promotions": [
    { "code": "WELCOME5",  "type": "percent", "benefit": { "percent": 5,  "maxRupees": 200 } },
    { "code": "SUMMER15",  "type": "percent", "benefit": { "percent": 15, "maxRupees": 750 } },
    { "code": "FESTIVE10", "type": "percent", "benefit": { "percent": 10, "maxRupees": 500 } },
    { "code": "BOGOTEE",   "type": "bogo",    "benefit": { "sku": "TSHIRT-M" } }
  ]
}
"""
PROMO_SERVICE_V1 = """const fs = require('fs');
const config = require('../config');

class PromotionError extends Error {
  constructor(message) {
    super(message);
    this.name = 'PromotionError';
    this.status = 422;
  }
}

let rules = [];

// Promotion rules are read from a JSON file owned by marketing (see config/<env>/promotions.json).
function loadRules(file = config.promoRulesFile) {
  rules = JSON.parse(fs.readFileSync(file, 'utf8')).promotions;
  return rules.length;
}

function applyPromotion(order, couponCode) {
  if (!couponCode) {
    return { code: null, discount: 0 };
  }
  const rule = rules.find((r) => r.code === couponCode);
  if (!rule) {
    throw new PromotionError(`unknown coupon ${couponCode}`);
  }
  const discount = Math.min(Math.round((order.subtotal * rule.discount.percent) / 100), rule.discount.maxRupees);
  return { code: rule.code, discount };
}

module.exports = { loadRules, applyPromotion, PromotionError };
"""
PROMO_SERVICE_V2 = """const fs = require('fs');
const config = require('../config');

class PromotionError extends Error {
  constructor(message) {
    super(message);
    this.name = 'PromotionError';
    this.status = 422;
  }
}

let rules = [];

// Promotion rules are read from a JSON file owned by marketing (see config/<env>/promotions.json).
function loadRules(file = config.promoRulesFile) {
  rules = JSON.parse(fs.readFileSync(file, 'utf8')).promotions;
  return rules.length;
}

function applyPromotion(order, couponCode) {
  if (!couponCode) {
    return { code: null, discount: 0 };
  }
  const rule = rules.find((r) => r.code === couponCode);
  if (!rule) {
    throw new PromotionError(`unknown coupon ${couponCode}`);
  }
  if (rule.type === 'bogo') {
    return { code: rule.code, discount: bogoDiscount(order, rule) };
  }
  const discount = Math.min(Math.round((order.subtotal * rule.discount.percent) / 100), rule.discount.maxRupees);
  return { code: rule.code, discount };
}

// ORD-540: buy one get one - the cheapest qualifying item is free.
function bogoDiscount(order, rule) {
  const item = order.items.find((i) => i.sku === rule.benefit.sku && i.qty >= 2);
  return item ? item.price : 0;
}

module.exports = { loadRules, applyPromotion, PromotionError };
"""
OA_CONFIG_V2 = """// Settings for orders-api, read from environment variables (see config/<env>/orders-api.env)
module.exports = {
  inventoryUrl: process.env.INVENTORY_URL || 'http://localhost:8081',
  paymentUrl: process.env.PAYMENT_URL || 'http://localhost:5080',
  promoRulesFile: process.env.PROMO_RULES_FILE || 'config/prod/promotions.json',
};
"""
OA_SERVICE_V2 = """const { reserveStock } = require('./inventoryClient');
const { authorize } = require('./paymentClient');
const { applyPromotion } = require('./promoService');

let sequence = 31000;

async function createOrder(request, reqId) {
  const subtotal = request.items.reduce((sum, item) => sum + item.qty * item.price, 0);
  const promo = applyPromotion({ subtotal, items: request.items }, request.coupon);
  const total = subtotal - promo.discount;
  const orderId = `ORD-${sequence++}`;
  const reservationId = await reserveStock(request.items, request.delivery.pin, reqId);
  await authorize(orderId, total, reqId);
  return { id: orderId, reservationId, total, coupon: promo.code };
}

module.exports = { createOrder };
"""
REPLAY = """#!/usr/bin/env node
// Replays the pricing step of POST /api/orders without any other service.
// Usage: node services/orders-api/scripts/replay-order.js --rules <promotions.json> [--coupon CODE]
const path = require('path');
const { loadRules, applyPromotion } = require('../src/services/promoService');

const args = process.argv.slice(2);
const opt = (name, fallback) => (args.includes(name) ? args[args.indexOf(name) + 1] : fallback);
const rulesFile = path.resolve(opt('--rules', 'config/prod/promotions.json'));
const coupon = opt('--coupon', null);

const items = [{ sku: 'TSHIRT-M', qty: 2, price: 499 }, { sku: 'JACKET-L', qty: 1, price: 2499 }];
const subtotal = items.reduce((sum, i) => sum + i.qty * i.price, 0);
console.log(`rules=${path.relative(process.cwd(), rulesFile)} loaded=${loadRules(rulesFile)} coupon=${coupon} subtotal=${subtotal}`);
const promo = applyPromotion({ subtotal, items }, coupon);
console.log(`discount=${promo.discount} total=${subtotal - promo.discount}`);
"""
VALIDATE = """#!/usr/bin/env node
// Checks a promotions.json file against the format orders-api expects.
// Usage: node services/orders-api/scripts/validate-promotions.js <promotions.json>
const fs = require('fs');

const file = process.argv[2];
const doc = JSON.parse(fs.readFileSync(file, 'utf8'));
const problems = [];
for (const rule of doc.promotions) {
  if (rule.type === 'percent') {
    const d = rule.discount;
    if (!d || typeof d.percent !== 'number' || typeof d.maxRupees !== 'number') {
      problems.push(`${rule.code}: type 'percent' needs discount.percent and discount.maxRupees (numbers); found keys: ${Object.keys(rule).join(', ')}`);
    }
  } else if (rule.type === 'bogo') {
    if (!rule.benefit || typeof rule.benefit.sku !== 'string') {
      problems.push(`${rule.code}: type 'bogo' needs benefit.sku`);
    }
  } else {
    problems.push(`${rule.code}: unknown type '${rule.type}'`);
  }
}
console.log(`${file}: ${doc.promotions.length} rules, ${problems.length} problem(s)`);
problems.forEach((p) => console.log('  - ' + p));
process.exitCode = problems.length ? 1 : 0;
"""
PROMO_LOAD_IN_SERVER = None
