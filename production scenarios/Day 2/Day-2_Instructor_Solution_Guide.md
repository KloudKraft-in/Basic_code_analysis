# Day 2: Instructor Solution Guide & Coaching Manual

## Stack Trace Analysis, Framework Configuration & Root Cause Identification (Module 2)

*(Instructor & Mentor Reference Only — Do Not Distribute Directly to Students)*

---

### Master Setup: Provisioning & Lab Architecture

- **OS:** Windows 11 / Server 2022+ **or** Ubuntu 22.04 / 24.04 LTS
- **Network:** none required at run time (self-contained simulators; no external services, no database).
- **Runtimes:** JDK 17+ (17, 19 or 21); .NET 8 SDK 8.0; Python 3.10+. Python 3.10+ is always required (it runs the harness).
- **Local Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)

**Harness architecture.** `lab.sh` / `lab.ps1` are thin wrappers that call `common/lab_engine.py <ticket> <start|check|reset>`, so Windows and Ubuntu grade identically. `start` provisions the incident and stores a state file under `.state/`; `check` refuses to run before `start`, reads the evidence JSON, **executes the code under test** (tests, compilers, validators) and prints 10 `[PASS]/[FAIL]` lines; `reset` restores the pristine broken files from `common/baseline/`. Check logic per ticket lives in `common/scenarios/`.

**Placeholder rule.** Any evidence value that still contains `<<FILL` is treated as empty, so an untouched template can never earn points.

#### Scenario Index & Learning Objectives

| Scenario | Module Topic | Injected Production Fault | Learning Objective |
|---|---|---|---|
| **D2-S1** (PRD-INC-201) | Java Stack Trace Analysis & Root Cause | NestedServletException wrapping a NullPointerException | Call-stack analysis, isolating application code from framework noise, root-cause pinpointing |
| **D2-S2** (PRD-INC-202) | Spring Boot Configuration, Profiles & DI | `@Profile("production")` vs active profile `prod` -> NoSuchBeanDefinitionException | Spring profiles, `@Profile` resolution, autowiring failure resolution |
| **D2-S3** (PRD-INC-203) | ASP.NET Core DI & Failure Classification Matrix | Captive dependency (Scoped in Singleton) + failure classification | Service lifetimes (Transient/Scoped/Singleton), Application Failure Classification Decision Matrix |

#### TOC Alignment

| Scenario | TOC topic covered | Sub-topics practised |
|---|---|---|
| **D2-S1** | Java Stack Trace Analysis | Exception chains, root cause vs wrapper, first application frame |
| **D2-S2** | Spring Boot Configuration & Dependency Injection | Profiles, @Profile, bean resolution, NoSuchBeanDefinitionException |
| **D2-S3** | Application Failure Classification (with .NET DI configuration) | Code defect vs configuration vs environment vs integration; service lifetimes |

#### Instructor smoke test (all three labs of the day)

```bash
for s in s1 s2 s3; do (cd "Day 2/$s" && ./lab.sh start >/dev/null && ./lab.sh check | tail -2); done
```

---

## Ticket PRD-INC-201: Java Stack Trace Analysis & Root Cause (50 min)

### Setup

- Scenario path: `Day 2/s1/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 2\s1` (Ubuntu: `/opt/labs/Production_Scenarios/Day 2/s1`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** `repository.get(customerId)` returns `null` for an unregistered id, and `customer.getTier()` is invoked without a guard at `CustomerProfileService.java:19` -> `java.lang.NullPointerException`.
- **Wrapper:** `org.springframework.web.util.NestedServletException` ("Request processing failed") wraps the NPE. Chain depth = 2.
- **Fix:** guard `if (customer == null) return 0.0;` before dereferencing.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s1"
.\lab.ps1 start
Select-String -Path logs\onboarding-service.log -Pattern "Caused by|com\.ecommerce"
cd app
javac -d bin -sourcepath src src\com\ecommerce\customer\CustomerApp.java
java -cp bin com.ecommerce.customer.CustomerApp        # crashes on CUST-999
# edit src\com\ecommerce\customer\CustomerProfileService.java (see fix below), recompile, rerun
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 2/s1"
./lab.sh start
grep -n -A3 "Caused by" logs/onboarding-service.log
cd app
javac -d bin -sourcepath src src/com/ecommerce/customer/CustomerApp.java
java -cp bin com.ecommerce.customer.CustomerApp
cd .. && ./lab.sh check
```

#### Model code fix:
```java
public double calculateDiscount(String customerId, double amount) {
    CustomerProfile customer = repository.get(customerId);
    if (customer == null) {
        return 0.0;                 // unregistered customers get no discount
    }
    String tier = customer.getTier();
    if ("GOLD".equals(tier)) return amount * 0.10;
    return 0.0;
}
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `stackTraceAnalysis.outermostException` | org.springframework.web.util.NestedServletException |
| `stackTraceAnalysis.rootCauseException` | java.lang.NullPointerException |
| `stackTraceAnalysis.rootCauseMessage` | Cannot invoke "...CustomerProfile.getTier()" because "<local4>" is null |
| `stackTraceAnalysis.exceptionChainDepth` | 2 |
| `firstApplicationFrame` | com.ecommerce.customer.CustomerProfileService / calculateDiscount / CustomerProfileService.java / 19 |
| `triggerCondition` | Request for an unregistered customer id (CUST-999) |
| `fix` | CustomerProfileService.java - defensive null check returning 0.0 |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Outermost wrapper identified (NestedServletException) | 1 |
| 4 | Root cause identified (java.lang.NullPointerException) with its message | 1 |
| 5 | Exception chain depth = 2 | 1 |
| 6 | First application frame pinpointed (class, method, file, line) | 1 |
| 7 | Trigger condition identified (unregistered customer id) | 1 |
| 8 | stacktrace_analysis.md completed | 1 |
| 9 | Fix documented (file + defensive null handling) | 1 |
| 10 | Application runs clean: known customers unchanged, unregistered handled | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"Which line belongs to our package `com.ecommerce.customer` versus Spring framework classes?"*
- *"What is the difference between the top of the stack and the 'Caused by' clause?"*
- *"Why does the JDK print `... 22 more`?"*

**Common pitfalls:**

- Citing `CustomerApp.main` (it also appears in the outer trace) instead of the first `com.ecommerce` frame **under Caused by**.
- Reporting `NestedServletException` as the root cause - it is only the wrapper.
- Catching the NPE in the controller instead of preventing it - the harness only tests behaviour, but discuss why prevention is better.
- Forgetting `stacktrace_analysis.md` - it is graded.

---

## Ticket PRD-INC-202: Spring Boot Configuration, Profiles & DI (50 min)

### Setup

- Scenario path: `Day 2/s2/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 2\s2` (Ubuntu: `/opt/labs/Production_Scenarios/Day 2/s2`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** `StripePaymentGateway` is annotated `@Profile("production")` but the runtime profile is `prod`. The bean is skipped, so `CheckoutController` cannot autowire a `PaymentGateway`.
- **Why dev worked:** with `dev` active, `MockPaymentGateway` (`@Profile("dev")`) satisfied the dependency; the Stripe bean was never needed.
- **Classification:** Configuration Drift (code and runtime configuration disagree on a value). **Fix:** `@Profile("prod")`.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s2"
.\lab.ps1 start
Select-String -Path app\src\payment\*.java -Pattern "@Profile"
cd app
javac -d bin -sourcepath src src\payment\*.java
java -cp bin payment.SpringBootApp --spring.profiles.active=prod    # fails
(Get-Content src\payment\StripePaymentGateway.java) -replace '@Profile\("production"\)', '@Profile("prod")' | Set-Content src\payment\StripePaymentGateway.java
javac -d bin -sourcepath src src\payment\*.java
java -cp bin payment.SpringBootApp --spring.profiles.active=prod    # STRIPE_PROD_SUCCESS
java -cp bin payment.SpringBootApp --spring.profiles.active=dev     # DEV_MOCK_SUCCESS
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 2/s2"
./lab.sh start
grep -rn "@Profile" app/src/payment/
cd app
javac -d bin -sourcepath src src/payment/*.java
java -cp bin payment.SpringBootApp --spring.profiles.active=prod
sed -i 's/@Profile("production")/@Profile("prod")/' src/payment/StripePaymentGateway.java
javac -d bin -sourcepath src src/payment/*.java
java -cp bin payment.SpringBootApp --spring.profiles.active=prod
java -cp bin payment.SpringBootApp --spring.profiles.active=dev
cd .. && ./lab.sh check
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `profileAnalysis.activeProfile` | prod |
| `profileAnalysis.declaredProfile` | production |
| `profileAnalysis.failingBean` | StripePaymentGateway |
| `profileAnalysis.exception` | NoSuchBeanDefinitionException |
| `profileAnalysis.missingType` | payment.PaymentGateway |
| `whyDevWorked` | MockPaymentGateway matched @Profile("dev") so a PaymentGateway bean existed |
| `rootCauseCategory` | Configuration Drift |
| `fix` | StripePaymentGateway.java -> prod |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Active runtime profile identified (prod) | 1 |
| 4 | Mismatched declared profile identified (production) | 1 |
| 5 | Failing bean + missing type identified (StripePaymentGateway / payment.PaymentGateway) | 1 |
| 6 | Root exception named (NoSuchBeanDefinitionException) | 1 |
| 7 | Explained why dev worked (mock bean matched the dev profile) | 1 |
| 8 | Classified as Configuration Drift and fix documented | 1 |
| 9 | Production profile boots and routes payments through Stripe | 1 |
| 10 | Dev profile still boots with the mock gateway (no regression) | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"What active profile was passed into the JVM startup parameters?"*
- *"Why did this pass in the development environment?"*
- *"If both gateways had no `@Profile`, which exception would you see instead?"*

**Common pitfalls:**

- Removing `@Profile` from Stripe: prod works but **dev now fails with NoUniqueBeanDefinitionException** - the harness tests both profiles.
- Compiling only `SpringBootApp.java`: the `@Component` classes are not referenced statically, so they are never compiled - always compile `src/payment/*.java`.
- Putting 'Code Defect' as the category - the lab teaches that value drift between code and runtime config is Configuration Drift.
- Editing the launch profile to `production` instead of the code: possible in real life, but the deployment contract here is `prod`.

---

## Ticket PRD-INC-203: ASP.NET Core DI & Failure Classification Matrix (60 min)

### Setup

- Scenario path: `Day 2/s3/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 2\s3` (Ubuntu: `/opt/labs/Production_Scenarios/Day 2/s3`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** release 2.4.0 (commit `3fa91c2`, "perf: reuse one ReportGenerationWorker instance") changed `AddScoped<ReportGenerationWorker>()` to `AddSingleton<...>()`. The singleton consumes the scoped `IOrderRepository` -> captive dependency, caught by scope validation.
- **Classification:** *Code Defect* - the registration in `Program.cs` is wrong. Rejected: Configuration Drift (appsettings/env unchanged), Environment Issue (runtime and base image unchanged), Integration Failure (no external call before the failure).
- **Fix:** register the worker as Scoped and resolve it from `provider.CreateScope()`.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s3"
.\lab.ps1 start
cd app
dotnet run                                           # [FAIL] Cannot consume scoped service ...
Get-Content ..\logs\deployment_diff_2.3.2_to_2.4.0.txt
# edit Program.cs (see fix below)
dotnet run                                           # [PASS] Worker executed successfully.
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 2/s3"
./lab.sh start
cd app && dotnet run
cat ../logs/deployment_diff_2.3.2_to_2.4.0.txt
# edit Program.cs (see fix below)
dotnet run
cd .. && ./lab.sh check
```

#### Model code fix:
```csharp
services.AddScoped<IOrderRepository, OrderRepository>();
services.AddScoped<ReportGenerationWorker>();          // was: AddSingleton

using var provider = services.BuildServiceProvider(new ServiceProviderOptions { ValidateScopes = true });
using var scope = provider.CreateScope();               // one scope per job run
var worker = scope.ServiceProvider.GetRequiredService<ReportGenerationWorker>();
worker.Execute();
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `failureClassification.failureType` | Code Defect |
| `lifetimeAnalysis.singletonService / scopedDependency` | ReportGenerationWorker / IOrderRepository |
| `lifetimeAnalysis.ruleViolated` | A singleton outlives and captures the scoped service it depends on |
| `introducedBy` | Commit 3fa91c2 / release 2.4.0 changed AddScoped -> AddSingleton |
| `fix.approach` | Register worker Scoped and resolve inside CreateScope() |
| `decisionMatrix` | Code Defect = Confirmed; Configuration Drift, Environment Issue, Integration Failure = Rejected - each with a reason from the deployment diff |
| `evidenceSource / businessImpact` | logs + diff / nightly report batch missed, stale dashboards |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Failure classified as Code Defect | 1 |
| 4 | Singleton and scoped services identified; captive-dependency rule explained | 1 |
| 5 | Decision matrix verdicts correct (Code Defect confirmed, 3 others rejected) | 1 |
| 6 | Matrix reasons, evidence source and business impact documented | 1 |
| 7 | Fix approach documented (scope / CreateScope / IServiceScopeFactory) | 1 |
| 8 | Worker starts cleanly under ValidateScopes=true | 1 |
| 9 | No cheating: scope validation kept ON and repository still Scoped | 1 |
| 10 | Introducing change identified (release 2.4.0 / commit 3fa91c2: AddScoped -> AddSingleton) | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"What is the lifetime of a Singleton vs a Scoped service?"*
- *"Why does ASP.NET Core refuse to inject a Scoped service into a Singleton?"*
- *"Using the Failure Decision Matrix, which three categories can you *reject*, and which line of the diff proves each?"*

**Common pitfalls:**

- Setting `ValidateScopes = false` - the error disappears, the bug stays (and DbContext is shared across threads). The harness rejects it.
- Changing `IOrderRepository` to Singleton - same problem, different symptom.
- Writing only 'Rejected' without reasons - every verdict needs a reason (>= 15 characters).
- VM without .NET SDK: the harness runs a static analysis of `Program.cs` instead of `dotnet run`; the instructor should still run it once on a machine that has the SDK.

---
