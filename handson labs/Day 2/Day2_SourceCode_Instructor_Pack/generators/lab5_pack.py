"""Builds the Lab 5 incident evidence pack (9 incidents) + decision matrix + template + instructor key."""
import os, sys, shutil
OUT, JLOGS, DLOGS, KEYDIR = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
INC = OUT + "/incidents"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(INC); os.makedirs(KEYDIR, exist_ok=True)

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        f.write(text.strip("\n") + "\n")

def ticket(i, title, opened, priority, service, reported, symptoms, scope, recent):
    return (f"INCIDENT   : {i}\nTITLE      : {title}\nOPENED     : {opened} IST\nPRIORITY   : {priority}\n"
            f"SERVICE    : {service}\nREPORTED BY: {reported}\n\nSYMPTOMS\n{symptoms}\n\nSCOPE (what is / is not affected)\n{scope}\n\n"
            f"RECENT CHANGES (from the change calendar)\n{recent}\n")

def cp(src, dst):
    shutil.copy(src, dst)

# ---------- INC-2201 code defect ----------
d = INC + "/INC-2201"
w(d + "/ticket.txt", ticket("INC-2201", "Guest checkout returns HTTP 500", "2026-03-12 10:16", "P2", "orders-app v1.3.0",
  "Customer support (14 complaints)",
  "- Customers who check out as GUEST get 'Something went wrong' (HTTP 500).\n- Logged-in customers can order normally.",
  "- Affected: POST /api/orders for guest customers only, on all 3 nodes.\n- Not affected: logged-in checkout, store reports, payment-service, orders database.",
  "- 2026-03-12 09:40  orders-app v1.3.0 deployed (feature ORD-415: guest checkout).\n- No configuration changes this week."))
cp(JLOGS + "/T1-guest-checkout.log", d + "/app.log")
w(d + "/metrics.txt", """
# Requests to POST /api/orders, 09:30-10:30 IST, all nodes (from the monitoring dashboard)
customer_type   requests   http_5xx   error_rate
REGISTERED      1184       0          0.0 %
GUEST           212        212        100.0 %

# Dependency health at 10:15
payment-service   UP   p95 180 ms
orders-db         UP   connections 18/50
""")
w(d + "/code-snippet.txt", """
# order-service/src/main/java/com/retail/orders/service/DiscountService.java (v1.3.0)
 7    public double loyaltyDiscount(Customer customer, double subtotal) {
 8        int percent = customer.loyaltyTier().getDiscountPercent();
 9        return Math.round(subtotal * percent) / 100.0;
10    }

# order-service/.../model/Customer.java - guest customers are created with loyaltyTier = null (ORD-415)
""")

# ---------- INC-2202 config error ----------
d = INC + "/INC-2202"
w(d + "/ticket.txt", ticket("INC-2202", "orders-app does not start after restart", "2026-03-12 10:02", "P1", "orders-app v1.3.0",
  "Monitoring alert: orders-app health check DOWN",
  "- After the scheduled 09:55 restart, orders-app exits within 2 seconds.\n- The same version ran without problems until 09:55.",
  "- Affected: orders-app on all nodes (restart applied to all).\n- Not affected: payment-service, database, other applications.",
  "- 2026-03-12 09:50  CHG-881: ops config repository - 'increase payment timeout to 30 seconds'.\n- 2026-03-12 09:55  rolling restart to pick up CHG-881."))
cp(JLOGS + "/T2-startup-config.log", d + "/app.log")
w(d + "/config-change.diff", """
commit 7d41c0a (CHG-881)
Author: Ops Automation <ops@retailco.example>
Date:   Thu Mar 12 09:50:12 2026 +0530

    Increase payment timeout to 30 seconds

--- a/orders-app/application-prod.properties
+++ b/orders-app/application-prod.properties
@@ -3,3 +3,3 @@
 orders.db.pool-size=50
-orders.payment.timeout-ms=5000
+orders.payment.timeout-ms=30s
 orders.payment.retries=2
""")

# ---------- INC-2203 configuration drift ----------
d = INC + "/INC-2203"
w(d + "/ticket.txt", ticket("INC-2203", "orders-app node-2 fails to start, node-1 healthy", "2026-03-13 08:47", "P3", "orders-config-lab (Spring Boot) v2.0.0",
  "Platform team (node-2 replaced after hardware fault)",
  "- node-2 was rebuilt from the old 'golden' VM image and fails at startup.\n- node-1 runs the same JAR and has been healthy for 10 days.",
  "- Affected: node-2 only.\n- Not affected: node-1 (serving all traffic), payment-service, database.",
  "- 2026-03-13 08:30  node-2 rebuilt from image 'orders-golden-2025-11' and started with profile prod.\n- JAR checksum identical on both nodes (see checksums.txt)."))
w(d + "/node2-startup.log", """
2026-03-13T08:44:51.302+05:30  INFO 2207 --- [orders-config-lab] [           main] c.r.orders.OrdersConfigLabApplication    : Starting OrdersConfigLabApplication v2.0.0 using Java 17.0.12 with PID 2207
2026-03-13T08:44:51.306+05:30  INFO 2207 --- [orders-config-lab] [           main] c.r.orders.OrdersConfigLabApplication    : The following 1 profile is active: "prod"
2026-03-13T08:44:53.118+05:30  WARN 2207 --- [orders-config-lab] [           main] ConfigServletWebServerApplicationContext : Exception encountered during context initialization - cancelling refresh attempt: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'orderController' defined in URL [jar:nested:/opt/orders/orders-config-lab.jar/!BOOT-INF/classes/!/com/retail/orders/web/OrderController.class]: Unsatisfied dependency expressed through constructor parameter 0: Error creating bean with name 'orderService' defined in URL [jar:nested:/opt/orders/orders-config-lab.jar/!BOOT-INF/classes/!/com/retail/orders/service/OrderService.class]: Unsatisfied dependency expressed through constructor parameter 0: No qualifying bean of type 'com.retail.orders.payment.PaymentClient' available: expected at least 1 bean which qualifies as autowire candidate. Dependency annotations: {}

***************************
APPLICATION FAILED TO START
***************************

Description:

Parameter 0 of constructor in com.retail.orders.service.OrderService required a bean of type 'com.retail.orders.payment.PaymentClient' that could not be found.

The following candidates were found but could not be injected:
	- Bean method 'httpPaymentClient' in 'PaymentClientConfig' not loaded because @ConditionalOnProperty (orders.payment.mode=http) found different value in property 'mode'
	- Bean method 'stubPaymentClient' in 'PaymentClientConfig' not loaded because @ConditionalOnProperty (orders.payment.mode=stub) found different value in property 'mode'


Action:

Consider revisiting the entries above or defining a bean of type 'com.retail.orders.payment.PaymentClient' in your configuration.
""")
w(d + "/checksums.txt", """
# sha256sum /opt/orders/orders-config-lab.jar /opt/orders/config/application-prod.yml
node-1  4be0a9f2c51d...e81f  /opt/orders/orders-config-lab.jar
node-1  91c3d7e0aa42...07bd  /opt/orders/config/application-prod.yml
node-2  4be0a9f2c51d...e81f  /opt/orders/orders-config-lab.jar
node-2  d5f81b64c0e9...3a12  /opt/orders/config/application-prod.yml
""")
w(d + "/config-diff.txt", """
# diff node-1:/opt/orders/config/application-prod.yml node-2:/opt/orders/config/application-prod.yml
2c2
<     mode: http
---
>     mode: rest
5c5
<     timeout-ms: 3000
---
>     timeout-ms: 2500

# node-2 file last modified: 2025-11-04 (hand-edited during an old incident and baked into the golden image)
""")

# ---------- INC-2204 environment issue ----------
d = INC + "/INC-2204"
w(d + "/ticket.txt", ticket("INC-2204", "New node-3 cannot start orders-config-lab", "2026-03-13 15:12", "P3", "orders-config-lab v2.0.0",
  "Platform team (capacity expansion)",
  "- node-3 was added today; the application exits during startup.\n- node-1 and node-2 (after INC-2203 fix) run normally.",
  "- Affected: node-3 only.\n- Not affected: node-1, node-2, payment-service, database.",
  "- 2026-03-13 14:55  node-3 provisioned by a new automation script (CHG-902).\n- application-prod.yml on node-3 is byte-identical to node-1 (see evidence.txt)."))
w(d + "/node3-startup.log", """
2026-03-13T15:08:40.771+05:30  INFO 1388 --- [orders-config-lab] [           main] c.r.orders.OrdersConfigLabApplication    : The following 1 profile is active: "prod"
2026-03-13T15:08:42.540+05:30  WARN 1388 --- [orders-config-lab] [           main] ConfigServletWebServerApplicationContext : Exception encountered during context initialization - cancelling refresh attempt: org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'orderController' ...: Unsatisfied dependency expressed through constructor parameter 0: Error creating bean with name 'orderService' ...: Unsatisfied dependency expressed through constructor parameter 0: Error creating bean with name 'httpPaymentClient' defined in class path resource [com/retail/orders/payment/PaymentClientConfig.class]: Unsatisfied dependency expressed through method 'httpPaymentClient' parameter 1: Could not resolve placeholder 'PAYMENT_BASE_URL' in value "${PAYMENT_BASE_URL}"
2026-03-13T15:08:42.611+05:30 ERROR 1388 --- [orders-config-lab] [           main] o.s.boot.SpringApplication               : Application run failed

org.springframework.beans.factory.UnsatisfiedDependencyException: Error creating bean with name 'orderController' ...
	...
Caused by: java.lang.IllegalArgumentException: Could not resolve placeholder 'PAYMENT_BASE_URL' in value "${PAYMENT_BASE_URL}"
	at org.springframework.util.PropertyPlaceholderHelper.parseStringValue(PropertyPlaceholderHelper.java:180)
	at org.springframework.util.PropertyPlaceholderHelper.replacePlaceholders(PropertyPlaceholderHelper.java:126)
	...
""")
w(d + "/evidence.txt", """
# 1. Configuration file comparison
$ sha256sum /opt/orders/config/application-prod.yml        (node-1 and node-3)
node-1  91c3d7e0aa42...07bd
node-3  91c3d7e0aa42...07bd

# 2. Environment of the running service process
node-1 $ sudo cat /proc/$(pgrep -f orders-config-lab)/environ | tr '\\0' '\\n' | grep PAYMENT
PAYMENT_BASE_URL=http://payment-service.internal:5080
node-3 $ systemctl show orders-config-lab -p Environment -p EnvironmentFiles
Environment=SPRING_PROFILES_ACTIVE=prod
EnvironmentFiles=

# 3. systemd unit difference
node-1 /etc/systemd/system/orders-config-lab.service contains: EnvironmentFile=/etc/orders/orders.env
node-3 /etc/systemd/system/orders-config-lab.service: line missing; /etc/orders/orders.env does not exist
""")

# ---------- INC-2205 integration ----------
d = INC + "/INC-2205"
w(d + "/ticket.txt", ticket("INC-2205", "Orders failing with 'payment unavailable'", "2026-03-12 11:04", "P2", "orders-app v1.3.0",
  "Monitoring alert: order error rate 38 %",
  "- POST /api/orders fails for all customer types with HTTP 500.\n- Store reports and order history pages work.",
  "- Affected: every call path that authorizes a payment.\n- Not affected: orders database, reports, inventory.",
  "- orders-app: no changes since 2026-03-12 09:40.\n- payment-service (owned by Payments team): release 4.2.0 scheduled 2026-03-12 11:00-11:10."))
cp(JLOGS + "/T3-payment-unavailable.log", d + "/app.log")
w(d + "/dependency-status.txt", """
# Health checks from the orders-app nodes (curl -s -o /dev/null -w '%{http_code}')
11:01:30  payment-service:5080/health   000 (connection refused)
11:03:30  payment-service:5080/health   000 (connection refused)
11:05:30  payment-service:5080/health   000 (connection refused)
11:09:30  payment-service:5080/health   200
11:01:30  orders-db:5432 (pg_isready)  accepting connections

# Payments team status page
11:00  Release 4.2.0 started - payment-service instances restarting (planned)
11:09  Release 4.2.0 complete - all instances healthy
# orders-app error rate returned to 0 % at 11:09 without any change to orders-app.
""")

# ---------- INC-2206 database connectivity -> infrastructure ----------
d = INC + "/INC-2206"
w(d + "/ticket.txt", ticket("INC-2206", "Orders cannot be saved - database errors", "2026-03-12 11:41", "P1", "orders-app v1.3.0",
  "Monitoring alert: orders-app and inventory-service DB errors",
  "- POST /api/orders fails while saving the order.\n- inventory-service also reports database errors at the same time.",
  "- Affected: every application that uses the shared PostgreSQL server orders-db-01.\n- Not affected: payment-service (own database).",
  "- No application or configuration changes today after 09:40.\n- Nightly batch 'archive-export' ran long and was still writing at 11:30."))
cp(JLOGS + "/T4-database-pool.log", d + "/app.log")
w(d + "/monitoring.txt", """
# Host orders-db-01 (PostgreSQL 15)
11:28  disk /var/lib/postgresql  96 %
11:36  disk /var/lib/postgresql 100 %   ALERT  filesystem full
11:37  postgresql.service  failed  "could not write to file \\"pg_wal/xlogtemp.1902\\": No space left on device"
11:37  port 5432  closed
11:40  inventory-service  ERROR  Connection to orders-db-01:5432 refused
11:40  orders-app         ERROR  Unable to acquire JDBC connection from pool 'orders-db'
12:05  DBA freed 40 GB (old archive-export files removed), postgresql.service started, port 5432 open
""")

# ---------- INC-2207 database connectivity -> configuration ----------
d = INC + "/INC-2207"
w(d + "/ticket.txt", ticket("INC-2207", "orders-app cannot reach database after release", "2026-03-14 10:07", "P1", "orders-app v1.4.0",
  "Monitoring alert: orders-app DB errors",
  "- Every order save fails since the 10:00 release.\n- inventory-service, which uses the same database server, is healthy.",
  "- Affected: orders-app only.\n- Not affected: inventory-service, database server, payment-service.",
  "- 2026-03-14 10:00  orders-app v1.4.0 deployed together with CHG-915 'move orders DB to new DNS name'."))
cp(JLOGS + "/INC-dns.log", d + "/app.log")
w(d + "/checks.txt", """
$ getent hosts orders-db-prod.internal
10.20.4.15      orders-db-prod.internal
$ getent hosts orders-db-prd.internal
(no output - name does not exist)
$ pg_isready -h orders-db-prod.internal -p 5432
orders-db-prod.internal:5432 - accepting connections

# CHG-915 diff (application-prod.properties)
-orders.db.host=orders-db-01.internal
+orders.db.host=orders-db-prd.internal
""")

# ---------- INC-2208 integration, .NET, partner TLS ----------
d = INC + "/INC-2208"
w(d + "/ticket.txt", ticket("INC-2208", "All payments declined - fraud check errors", "2026-03-12 05:34", "P1", "Retail.Payments v1.4.0 (ASP.NET Core)",
  "Monitoring alert: payment success rate 0 %",
  "- Every payment authorization fails with HTTP 500.\n- Started at 05:30 IST; no deployments overnight.",
  "- Affected: all payments, all nodes.\n- Not affected: Retail.Payments health endpoint, ledger database, settlement.",
  "- No changes to Retail.Payments since 2026-03-10.\n- Fraud scoring is provided by an external partner: api.fraudshield.example."))
w(d + "/app.log", """
2026-03-12T00:00:04.117Z fail: Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddleware[1]
      An unhandled exception has occurred while executing the request.
      System.Net.Http.HttpRequestException: The SSL connection could not be established, see inner exception.
       ---> System.Security.Authentication.AuthenticationException: The remote certificate is invalid because of errors in the certificate chain: NotTimeValid
         at System.Net.Security.SslStream.SendAuthResetSignal(ReadOnlySpan`1 alert, ExceptionDispatchInfo exception)
         at System.Net.Security.SslStream.CompleteHandshake(SslAuthenticationOptions sslAuthenticationOptions)
         at System.Net.Security.SslStream.ForceAuthenticationAsync[TIOAdapter](Boolean receiveFirst, Byte[] reAuthenticationData, CancellationToken cancellationToken)
         at System.Net.Http.ConnectHelper.EstablishSslConnectionAsync(SslClientAuthenticationOptions sslOptions, HttpRequestMessage request, Boolean async, Stream stream, CancellationToken cancellationToken)
         --- End of inner exception stack trace ---
         at System.Net.Http.ConnectHelper.EstablishSslConnectionAsync(SslClientAuthenticationOptions sslOptions, HttpRequestMessage request, Boolean async, Stream stream, CancellationToken cancellationToken)
         at System.Net.Http.HttpConnectionPool.ConnectAsync(HttpRequestMessage request, Boolean async, CancellationToken cancellationToken)
         at System.Net.Http.HttpConnectionPool.CreateHttp11ConnectionAsync(HttpRequestMessage request, Boolean async, CancellationToken cancellationToken)
         at System.Net.Http.HttpConnectionPool.AddHttp11ConnectionAsync(QueueItem queueItem)
         at System.Net.Http.HttpClient.<SendAsync>g__Core|83_0(HttpRequestMessage request, HttpCompletionOption completionOption, CancellationTokenSource cts, Boolean disposeCts, CancellationTokenSource pendingRequestsCts, CancellationToken originalCancellationToken)
         at Retail.Payments.Clients.FraudCheckClient.ScoreAsync(PaymentRequest request, CancellationToken ct) in C:\\build\\retail-payments\\src\\Retail.Payments\\Clients\\FraudCheckClient.cs:line 23
         at Retail.Payments.Services.PaymentProcessor.AuthorizeAsync(PaymentRequest request, CancellationToken ct) in C:\\build\\retail-payments\\src\\Retail.Payments\\Services\\PaymentProcessor.cs:line 29
         at Retail.Payments.Endpoints.PaymentEndpoints.AuthorizeAsync(PaymentRequest request, PaymentProcessor processor, CancellationToken ct) in C:\\build\\retail-payments\\src\\Retail.Payments\\Endpoints\\PaymentEndpoints.cs:line 17
         at Microsoft.AspNetCore.Http.RequestDelegateFactory.ExecuteTaskResult[T](Task`1 task, HttpContext httpContext)
         at Microsoft.AspNetCore.Routing.EndpointMiddleware.<Invoke>g__AwaitRequestTask|7_0(Endpoint endpoint, Task requestTask, ILogger logger)
         at Microsoft.AspNetCore.Diagnostics.ExceptionHandlerMiddlewareImpl.<Invoke>g__Awaited|10_0(ExceptionHandlerMiddlewareImpl middleware, HttpContext context, Task task)
""")
w(d + "/tls-check.txt", """
# Run from PAYAPP-PRD-01 at 05:40 IST
$ openssl s_client -connect api.fraudshield.example:443 -servername api.fraudshield.example </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates
subject=CN = api.fraudshield.example
issuer=C = US, O = Example Trust, CN = Example Trust TLS CA R3
notBefore=Mar 12 00:00:00 2025 GMT
notAfter=Mar 11 23:59:59 2026 GMT

$ date -u
Thu Mar 12 00:10:22 UTC 2026

# Our own certificate on the payments load balancer: notAfter=Jan 30 23:59:59 2027 GMT (valid)
# FraudShield status page 06:20 IST: "Expired certificate on api.fraudshield.example - renewal in progress"
""")

# ---------- INC-2209 infrastructure ----------
d = INC + "/INC-2209"
w(d + "/ticket.txt", ticket("INC-2209", "Invoices missing for orders on node-1", "2026-03-14 16:30", "P3", "orders-app v1.4.0",
  "Finance team",
  "- Customers served by node-1 receive order confirmations without the PDF invoice.\n- Orders themselves are saved and paid normally.",
  "- Affected: node-1 only, invoice writing only.\n- Not affected: node-2, node-3, payments, database.",
  "- No deployments or configuration changes since 2026-03-14 10:00 (same build on all nodes)."))
w(d + "/app.log", """
2026-03-14T16:22:09.441+05:30 ERROR 1 --- [orders-app] [invoice-writer-1] c.r.orders.invoice.InvoiceWriter        : Failed to write invoice INV-88213 for order ORD-12207

java.io.IOException: No space left on device
	at java.base/sun.nio.ch.UnixFileDispatcherImpl.write0(Native Method)
	at java.base/sun.nio.ch.UnixFileDispatcherImpl.write(UnixFileDispatcherImpl.java:65)
	at java.base/sun.nio.ch.IOUtil.writeFromNativeBuffer(IOUtil.java:137)
	at java.base/sun.nio.ch.IOUtil.write(IOUtil.java:102)
	at java.base/sun.nio.ch.IOUtil.write(IOUtil.java:72)
	at java.base/sun.nio.ch.FileChannelImpl.implWrite(FileChannelImpl.java:300)
	at java.base/sun.nio.ch.FileChannelImpl.write(FileChannelImpl.java:285)
	at java.base/sun.nio.ch.ChannelOutputStream.writeFully(ChannelOutputStream.java:68)
	at java.base/sun.nio.ch.ChannelOutputStream.write(ChannelOutputStream.java:105)
	at java.base/java.nio.file.Files.write(Files.java:3487)
	at com.retail.orders.invoice.InvoiceWriter.write(InvoiceWriter.java:31)
	at com.retail.orders.invoice.InvoiceListener.onOrderPlaced(InvoiceListener.java:22)
	at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)
	at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:642)
	at java.base/java.lang.Thread.run(Thread.java:1583)
""")
w(d + "/host-checks.txt", """
node-1 $ df -h /var/orders
Filesystem      Size  Used Avail Use% Mounted on
/dev/sdb1        50G   50G     0 100% /var/orders
node-2 $ df -h /var/orders
/dev/sdb1        50G   21G   29G  42% /var/orders

node-1 $ sudo du -sh /var/orders/* | sort -h | tail -3
1.2G    /var/orders/invoices
48G     /var/orders/heapdumps
node-1 $ ls -l /var/orders/heapdumps | head -3
-rw------- 1 orders orders 8.1G Mar  9 02:14 java_pid1.hprof
# 6 heap dumps from JVM restarts on 9-14 March; the cleanup cron job was not installed on node-1.
""")

# ---------- decision matrix, template, key ----------
w(OUT + "/decision-matrix.md", """
# Failure Classification Decision Matrix (Day 2 Lab 5)

Work through the questions IN ORDER. Stop at the first question whose answer is YES.

| # | Question (look at the evidence) | If YES -> Category | Group |
|---|---|---|---|
| 1 | Is the root cause a database connection error (SQL state 08xxx, pool cannot connect, DB host unknown or refused)? Decide the group with the evidence: DB server down/unreachable for ALL its apps -> INFRASTRUCTURE; only OUR app fails because of a wrong URL/host/user/password -> CONFIGURATION; pool exhausted because our code does not return connections -> CODE | Database connectivity | INFRASTRUCTURE / CONFIGURATION / CODE |
| 2 | Is the root cause a network/protocol error when calling ANOTHER service or partner (connection refused, timeout, TLS/certificate, HTTP 5xx from them) and does that service's own status confirm the problem? | Integration failure | INTEGRATION |
| 3 | Did a host resource fail or run out (disk full, memory, CPU, VM/host down, DNS server, network)? | Infrastructure failure | INFRASTRUCTURE |
| 4 | Is a setting the app expects missing or different on THIS host only (environment variable, secret, runtime version, truststore, file permission) while config files and build are identical? | Environment issue | CONFIGURATION |
| 5 | Does the root cause name a property/setting value, OR did a config change / a config difference between nodes or environments happen just before? (the same build worked before or elsewhere) | Configuration error or drift | CONFIGURATION |
| 6 | Does the deepest exception start in OUR code with a programming error (NullPointerException, NullReferenceException, / by zero, empty sequence, index out of range), affecting only certain inputs, after a code release? | Code defect | CODE |

Evidence rules
- Quote at least TWO pieces of evidence from DIFFERENT files in the incident folder (file name + what it shows).
- One piece of evidence must come from the stack trace (root-cause exception and/or originating frame).
- The second must CONFIRM the category: scope, change record, health check, config diff, host check or partner status.
- "Is NOT affected" information is evidence too - it rules categories out.
""")
w(OUT + "/triage-template.csv", "incident_id,category,group,root_cause_exception,originating_location,evidence_1,evidence_2,justification\n" +
  "".join(f"INC-22{n:02d},,,,,,,\n" for n in range(1, 10)))
key = [
 ("INC-2201", "Code defect", "CODE", "java.lang.NullPointerException", "DiscountService.java:8", "app.log: NPE because Customer.loyaltyTier() is null", "metrics.txt: only GUEST checkouts fail; dependencies UP; ORD-415 release 09:40", "New guest feature creates customers without a tier; code does not handle null"),
 ("INC-2202", "Configuration error or drift", "CONFIGURATION", "java.lang.NumberFormatException", "OrdersConfig.java:16", "app.log: For input string \"30s\" while loading orders.payment.timeout-ms", "config-change.diff: CHG-881 changed 5000 to 30s just before restart", "Value must be milliseconds as a number (30000); same build ran fine before the change"),
 ("INC-2203", "Configuration error or drift", "CONFIGURATION", "NoSuchBean / UnsatisfiedDependencyException (PaymentClient)", "PaymentClientConfig: @ConditionalOnProperty mode", "node2-startup.log: no PaymentClient bean - mode has a different value", "config-diff.txt: node-2 config has mode: rest (old hand edit); checksums.txt shows the same JAR", "Drift: node-2 config differs from node-1; restore the managed config"),
 ("INC-2204", "Environment issue", "CONFIGURATION", "IllegalArgumentException: Could not resolve placeholder 'PAYMENT_BASE_URL'", "application-prod.yml base-url placeholder", "node3-startup.log: placeholder PAYMENT_BASE_URL not resolved", "evidence.txt: config identical; EnvironmentFile missing on node-3", "Host environment not provisioned (env file missing in new automation)"),
 ("INC-2205", "Integration failure", "INTEGRATION", "java.net.ConnectException: Connection refused", "PaymentClient.java:21", "app.log: PaymentUnavailableException caused by ConnectException to payment-service:5080", "dependency-status.txt: payment-service release 11:00-11:09; recovered with no change on our side", "Downstream service unavailable during its planned release"),
 ("INC-2206", "Database connectivity", "INFRASTRUCTURE", "java.net.ConnectException: Connection refused", "ConnectionPool.borrow / OrderRepository.java:16", "app.log: SQLTransientConnectionException caused by ConnectException", "monitoring.txt: orders-db-01 disk 100 %, PostgreSQL stopped; inventory-service also failing", "Database host ran out of disk; all apps on it affected"),
 ("INC-2207", "Database connectivity", "CONFIGURATION", "java.net.UnknownHostException: orders-db-prd.internal", "ConnectionPool.borrow / OrderRepository.java:16", "app.log: UnknownHostException orders-db-prd.internal", "checks.txt: correct name is orders-db-prod.internal; DB accepting connections; CHG-915 typo", "Wrong DB host name in config; DB itself healthy"),
 ("INC-2208", "Integration failure", "INTEGRATION", "System.Security.Authentication.AuthenticationException: NotTimeValid", "FraudCheckClient.cs:23", "app.log: SSL connection failed - remote certificate NotTimeValid", "tls-check.txt: partner certificate expired 11 Mar 23:59 GMT; partner status page confirms", "External partner's expired TLS certificate"),
 ("INC-2209", "Infrastructure failure", "INFRASTRUCTURE", "java.io.IOException: No space left on device", "InvoiceWriter.java:31", "app.log: IOException No space left on device writing invoice", "host-checks.txt: node-1 /var/orders 100 % (heap dumps); node-2 42 %", "Disk full on one host; cleanup job missing"),
]
import csv
with open(KEYDIR + "/Lab5_triage_answer_key.csv", "w", newline="") as f:
    cw = csv.writer(f); cw.writerow(["incident_id","category","group","root_cause_exception","originating_location","evidence_1","evidence_2","justification"]); cw.writerows(key)
print("lab5 pack ok")
