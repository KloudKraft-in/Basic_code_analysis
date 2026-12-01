"""Builds the retail-platform monorepo with a fixed history and writes a git bundle."""
import os, subprocess, sys, shutil
sys.path.insert(0, os.path.dirname(__file__))
from repo_files import *

OUT = sys.argv[1]            # repo dir
BUNDLE = sys.argv[2]
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)

def git(*a, env=None):
    subprocess.run(["git", *a], cwd=OUT, check=True, env=env, stdout=subprocess.DEVNULL)

def write(path, text):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)

PEOPLE = {
    "platform": ("Priya Nair", "priya.nair@retailco.example"),
    "checkout": ("Karan Mehta", "karan.mehta@retailco.example"),
    "catalog": ("Sneha Kulkarni", "sneha.kulkarni@retailco.example"),
    "inventory": ("Kiran Shetty", "kiran.shetty@retailco.example"),
    "payments": ("Farah Khan", "farah.khan@retailco.example"),
    "releaseops": ("Rohit Das", "rohit.das@retailco.example"),
    "marketing": ("Megha Joshi", "megha.joshi@retailco.example"),
}

def commit(who, date, msg, files):
    for p, t in files.items():
        write(p, t)
    git("add", "-A")
    name, mail = PEOPLE[who]
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_COMMITTER_NAME=name,
               GIT_COMMITTER_EMAIL=mail, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    git("commit", "-q", "-m", msg, env=env)

def tag(name, date, msg):
    env = dict(os.environ, GIT_COMMITTER_NAME="Rohit Das", GIT_COMMITTER_EMAIL="rohit.das@retailco.example",
               GIT_COMMITTER_DATE=date)
    git("tag", "-a", name, "-m", msg, env=env)

git("init", "-q", "-b", "main")
git("config", "user.name", "x"); git("config", "user.email", "x@x")

OA = "services/orders-api/"
OA_SERVER_V2 = OA_SERVER.replace(
    "const ordersRouter = require('./routes/orders');",
    "const ordersRouter = require('./routes/orders');\nconst fs = require('fs');\nconst config = require('./config');\nconst { loadRules } = require('./services/promoService');"
).replace(
    "app.listen(Number(process.env.PORT || 3000));",
    "log.info(null, `promotion rules loaded (${loadRules()} rules)`);\n"
    "fs.watchFile(config.promoRulesFile, () => log.info(null, `promotion rules reloaded (${loadRules()} rules)`));\n\n"
    "app.listen(Number(process.env.PORT || 3000));")

commit("platform", "2026-02-02T10:00:00+05:30", "Initial monorepo layout: README, CODEOWNERS, service catalog",
       {"README.md": ROOT_README, ".github/CODEOWNERS": CODEOWNERS, "catalog/services.yaml": SERVICES_YAML,
        "package.json": ROOT_PACKAGE, ".gitignore": GITIGNORE})
commit("platform", "2026-02-03T11:30:00+05:30", "node-common 1.3.0: shared logger and HTTP client",
       {"libs/node-common/package.json": NC_PACKAGE, "libs/node-common/src/index.js": NC_INDEX,
        "libs/node-common/src/logger.js": NC_LOGGER, "libs/node-common/src/httpClient.js": NC_HTTP})
commit("platform", "2026-02-03T15:10:00+05:30", "java-common: shared dispatcher and HTTP server",
       {JC + "web/Dispatcher.java": JC_DISPATCHER, JC + "web/RequestFailedException.java": JC_RFE,
        JC + "web/HttpServer.java": JC_SERVER})
commit("checkout", "2026-02-05T12:20:00+05:30", "orders-api 2.4.0: order creation with stock reservation and payment",
       {OA + "package.json": OA_PACKAGE, OA + "src/server.js": OA_SERVER, OA + "src/routes/orders.js": OA_ROUTES,
        OA + "src/controllers/orderController.js": OA_CONTROLLER, OA + "src/config/index.js": OA_CONFIG,
        OA + "src/services/inventoryClient.js": OA_INVENTORY, OA + "src/services/paymentClient.js": OA_PAYMENT,
        OA + "src/services/orderService.js": OA_SERVICE})
commit("catalog", "2026-02-06T16:45:00+05:30", "catalog-api 1.6.0: products endpoint (NestJS)",
       {"services/catalog-api/package.json": CA_PACKAGE,
        "services/catalog-api/src/products/products.controller.ts": CA_CONTROLLER,
        "services/catalog-api/src/products/products.service.ts": CA_SERVICE})
commit("inventory", "2026-02-09T14:05:00+05:30", "inventory-service 3.1.0: stock reservations by PIN code",
       {"services/inventory-service/pom.xml": IV_POM, IV + "warehouse/Warehouse.java": IV_WAREHOUSE,
        IV + "warehouse/WarehouseRouter.java": IV_ROUTER_V1, IV + "reservation/ReservationService.java": IV_RES_SERVICE,
        IV + "web/ReservationController.java": IV_CONTROLLER})
commit("payments", "2026-02-10T10:40:00+05:30", "payment-service 1.4.2: authorization endpoint",
       {"services/payment-service/src/Retail.Payments/Retail.Payments.csproj": PS_CSPROJ,
        "services/payment-service/src/Retail.Payments/Services/PaymentProcessor.cs": PS_PROCESSOR})
commit("releaseops", "2026-02-12T18:00:00+05:30", "config: staging and prod settings for orders-api",
       {"config/prod/orders-api.env": PROD_ENV.replace("PROMO_RULES_FILE=/etc/retail/config/promotions.json\n", ""),
        "config/staging/orders-api.env": STAGING_ENV.replace("PROMO_RULES_FILE=/etc/retail/config/promotions.json\n", "")})
tag("v2026.02", "2026-02-13T18:00:00+05:30", "Platform release 2026.02")
commit("checkout", "2026-03-10T15:25:00+05:30", "ORD-501: coupon codes with percent discounts (promotions.json)",
       {OA + "src/services/promoService.js": PROMO_SERVICE_V1, OA + "src/config/index.js": OA_CONFIG_V2,
        OA + "src/services/orderService.js": OA_SERVICE_V2, OA + "src/server.js": OA_SERVER_V2,
        "config/prod/promotions.json": PROMO_V1, "config/staging/promotions.json": PROMO_V1,
        "config/prod/orders-api.env": PROD_ENV, "config/staging/orders-api.env": STAGING_ENV})
commit("inventory", "2026-03-20T17:40:00+05:30", "INV-233: table-driven warehouse routing by region",
       {IV + "warehouse/WarehouseRouter.java": IV_ROUTER_V2})
commit("releaseops", "2026-03-21T12:15:00+05:30", "Release notes for 2026.03.1",
       {"RELEASES.md": "# Releases\n\n## 2026.03.1 (deployed 2026-03-23 19:00 IST)\n- ORD-501 coupon codes (orders-api)\n- INV-233 warehouse routing (inventory-service 3.2.0)\n"})
tag("v2026.03.1", "2026-03-23T19:00:00+05:30", "Platform release 2026.03.1 - deployed 2026-03-23 19:00 IST")
commit("checkout", "2026-03-26T11:05:00+05:30", "ORD-540: BOGO promotion type; promotions validator and replay script",
       {OA + "src/services/promoService.js": PROMO_SERVICE_V2, OA + "scripts/validate-promotions.js": VALIDATE,
        OA + "scripts/replay-order.js": REPLAY, OA + "package.json": OA_PACKAGE.replace('"2.4.0"', '"2.5.0"')})
tag("v2026.03.2", "2026-03-26T14:00:00+05:30", "orders-api 2.5.0 - deployed 2026-03-26 14:02 IST")
commit("marketing", "2026-03-26T13:55:00+05:30", "MKT-88: festive campaign - unify rule format (benefit block), add BOGOTEE",
       {"config/prod/promotions.json": PROMO_V2})
subprocess.run(["git", "bundle", "create", BUNDLE, "--all"], cwd=OUT, check=True, stderr=subprocess.DEVNULL)
print(subprocess.run(["git", "log", "--oneline", "--all"], cwd=OUT, capture_output=True, text=True).stdout)
