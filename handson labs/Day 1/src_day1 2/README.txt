Day 1 Starter Files - Source Code Navigation, Repository Analysis & Configuration Fundamentals
=============================================================================================
DEPLOY to every learner VM as /labfiles/src-day1   (do NOT deploy the instructor/ folder)

LEARNER VM REQUIREMENTS (no internet access needed)
  * Git 2.34+            * Python 3.10+ with PyYAML (sudo apt install python3-yaml)
  * Node.js 18+          * JDK 17+ (single-file launch: java Sample.java)    * nano or any editor
  * .NET SDK is NOT needed (C# is read, not run)

FILES
  retail-orders.bundle   the sample repository (git clone retail-orders.bundle retail-orders)
                         4 services: order-service (Java/Spring Boot/Maven), payment-service (C#/ASP.NET Core 8),
                         inventory-service (Java/Gradle), web-frontend (JavaScript/Node.js); deploy/, docs/, .github/CODEOWNERS
                         main = v1.2.0 (14 commits); tags v1.0.0 v1.1.0 v1.2.0; branches release/1.1,
                         feature/ORD-415-guest-checkout (fix), config/release-1.3 (configuration with planted errors)
  incident-logs/         order-service.log + access log (INC-2041, Java NPE), web-frontend.log (JS TypeError),
                         payment-service-staging.log (C# NullReferenceException from the 1.3.0 config)
  code-samples/          5 short programs with classic mistakes (Lab 4)
  tools/                 cfgcheck.py (config validation), effective_config.py (merged config per environment) (Lab 5)
  instructor/repo-generator/  rebuilds the identical bundle: python3 build_repo.py <outdir>  (same commit ids every time)

LAB ORDER (each 48 min core; buffers total 60 min)
  Lab 1  Git navigation: clone, history, branches, releases, file history     + 10 min
  Lab 2  git diff / blame: trace INC-2041 to its commit                       + 10 min
  Lab 3  Repository structure, build files, entry points, ownership            + 10 min
  Lab 4  Java / C# / JavaScript code reading, execution flow, mistakes         + 15 min
  Lab 5  YAML / properties / appsettings.json: validate, correct, environments + 15 min

EXPECTED VALUES (exact)
  Lab 1: main 898d3ef, 14 commits; v1.1.0..v1.2.0 = 898d3ef c43ab4a c602538 eb8ed65; DiscountService history eb8ed65, 10fd4c8
  Lab 2: 4 x HTTP 500 (18:42:07-18:51:12); DiscountService.java:22 blamed to eb8ed65 (Karan Mehta, 2026-03-02, ORD-412);
         config commit c43ab4a ruled out; fix 45d0264 on feature/ORD-415-guest-checkout; owner @retailco/orders-team
  Lab 3: 43 tracked files, 4 test files, 10 config files, all descriptors at version 1.2.0
  Lab 4: call chain OrderController.java:25 -> OrderService.java:23 -> DiscountService.java:22;
         JS format.js:8 order.discounts undefined; C# PaymentProcessor.cs:17 BaseUrl null (PaymentGatway typo)
  Lab 5: config/release-1.3 -> cfgcheck 7 errors (5 files); after fixes 0 errors; diff 5 files, 5 insertions(+), 6 deletions(-)
