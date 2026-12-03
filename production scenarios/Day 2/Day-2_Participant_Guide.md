# Day 2: Participant Incident Handbook

## Stack Trace Analysis, Framework Configuration & Root Cause Identification

> **Your Role:** You are the Tier-3 Escalation Engineer at RetailCorp Technologies. Enterprise systems are failing with fatal stack traces and dependency-injection start-up errors across Java and .NET. Reproduce each crash, read the trace like an architect (application frames vs framework noise), fix the defect, classify the failure with the decision matrix, and pass the automated gate.

---

### Master Setup: Prepare Your Lab Machine

Before starting any ticket, copy the `Production_Scenarios` package onto your lab machine and confirm the prerequisites:

- **Local Lab Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)
- **Day 2 tools you will use:** `javac`/`java`, `dotnet run`, and a text editor
- **Windows (once per PowerShell window):** `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- **Ubuntu (once):** `chmod +x /opt/labs/Production_Scenarios/Day*/s*/lab.sh`

| Prerequisite | Version | Needed for |
|---|---|---|
| JDK | 17+ (17, 19 or 21) | D2-1, D2-2 |
| .NET 8 SDK | 8.0 | D2-3 (optional - if missing, the harness falls back to a static analysis of Program.cs) |
| Python | 3.10+ | lab harness |

**Every ticket uses the same three commands** (run from the scenario folder):

| Action | Windows | Ubuntu |
|---|---|---|
| Start the incident | `.\lab.ps1 start` | `./lab.sh start` |
| Validate your work (target **10/10 PASS**) | `.\lab.ps1 check` | `./lab.sh check` |
| Restore the broken starting state | `.\lab.ps1 reset` | `./lab.sh reset` |

> Evidence files contain `<<FILL ...>>` placeholders. Replace every one - the check will not reach 10/10 while any placeholder remains.

---

## Ticket 1: PRD-INC-201 — "Java Customer Onboarding Service Fatal Stack Trace"

* **Priority:** P1 (Production Outage)  
* **Estimated Time:** 40-50 minutes  
* **Scenario Path:** `Day 2/s1/`  
* **Course TOC topic:** Java Stack Trace Analysis

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s1"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 2/s1"
./lab.sh start
```

### The Story (In Plain English)

When enterprise customers with unregistered IDs hit the onboarding API, the service crashes with a roughly 40-line `NestedServletException`. Support engineers are confused by the dozens of Spring Framework call frames and cannot tell which line is *ours*.

Your job is to read the trace like an architect: find the wrapper, walk the *Caused by* chain to the root cause, and pinpoint the first frame in application code.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. Read `logs/onboarding-service.log` - the production trace.
3. Reproduce locally: `cd app`, then `javac -d bin -sourcepath src src/com/ecommerce/customer/CustomerApp.java` and `java -cp bin com.ecommerce.customer.CustomerApp`.
4. Two customers succeed, the third (`CUST-999`) crashes the request.

### Your Investigation Clues

* **The first line of a trace is the outermost wrapper** - often framework code that only *carries* the real error.
* **The last `Caused by:` is the root cause.** Read its message: modern JDKs tell you exactly which expression was null.
* **Filter by package:** ignore `org.springframework.*`, `org.apache.*` and `java.base/*`. The first `com.ecommerce.*` frame under the root cause is where the defect lives.
* `... 22 more` means those frames are shared with the enclosing trace - they are not hidden problems.

### Your Goal

1. Identify the outermost wrapper and the root-cause exception (with its message).
2. Count the exceptions in the chain.
3. Pinpoint the first application frame: class, method, file and line.
4. Add a defensive null check so unregistered customers receive a `0.0` discount without changing results for known customers.
5. Complete `evidence/evidence_D2_1.json` **and** `evidence/stacktrace_analysis.md`.
6. Run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
7. Reset when complete: `.\lab.ps1 reset`.

---

## Ticket 2: PRD-INC-202 — "Spring Boot Bean Creation Crash Under Production Profile"

* **Priority:** P1 (Production Service Down)  
* **Estimated Time:** 40-50 minutes  
* **Scenario Path:** `Day 2/s2/`  
* **Course TOC topic:** Spring Boot Configuration & Dependency Injection

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s2"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 2/s2"
./lab.sh start
```

### The Story (In Plain English)

The payment service works in dev but crashes immediately after deployment to production with `NoSuchBeanDefinitionException: No qualifying bean of type 'payment.PaymentGateway' available`.

The production launch command is `--spring.profiles.active=prod`. Something in the code does not agree with that.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. Read `logs/payment-service-prod.log` (note the active profile and the failure analysis).
3. Reproduce: `cd app`, `javac -d bin -sourcepath src src/payment/*.java`, then `java -cp bin payment.SpringBootApp --spring.profiles.active=prod`. Repeat with `--spring.profiles.active=dev`.
4. The code uses `@Component` + `@Profile` exactly like Spring: a bean is only registered if one of its profiles is active.

### Your Investigation Clues

* List every `@Profile` value in `src/payment/` and compare each with the profile passed at startup - string equality, **no** fuzzy matching.
* Which gateway bean exists when the active profile is `dev`? Why did that hide the bug?
* Which fix keeps *both* profiles working? (If you simply delete `@Profile`, what happens in dev?)
* Which category of the Failure Decision Matrix does a naming mismatch between code and runtime settings belong to?

### Your Goal

1. Identify the active profile, the declared (mismatched) profile and the skipped bean.
2. Name the root exception and the type that could not be found.
3. Explain why dev worked.
4. Fix the mismatch so **prod uses Stripe and dev still uses the mock**.
5. Classify the failure and document the fix in `evidence/evidence_D2_2.json`.
6. Run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
7. Reset when complete: `.\lab.ps1 reset`.

---

## Ticket 3: PRD-INC-203 — ".NET Core DI Lifetime Scope Violation & Failure Decision Matrix"

* **Priority:** P2 (Worker Service Failure)  
* **Estimated Time:** 45-60 minutes  
* **Scenario Path:** `Day 2/s3/`  
* **Course TOC topic:** Application Failure Classification (with .NET DI configuration)

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 2\s3"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 2/s3"
./lab.sh start
```

### The Story (In Plain English)

The nightly reporting worker fails to launch with `InvalidOperationException: Cannot consume scoped service 'IOrderRepository' from singleton 'ReportGenerationWorker'`. The 02:00 batch did not run and finance dashboards are stale.

Management also requires a **Failure Decision Matrix**: was this a Code Defect, Configuration Drift, an Environment Issue or an Integration Failure - and why were the other three rejected?

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. `cd app` and run `dotnet run` to observe the exception (the project uses the real `Microsoft.Extensions.DependencyInjection` container with `ValidateScopes = true`).
3. Read `logs/worker-startup.log` and `logs/deployment_diff_2.3.2_to_2.4.0.txt` - the diff tells you what changed **and what did not**.
4. Open `app/Program.cs` and the `appsettings.json` next to it.

### Your Investigation Clues

* **Lifetimes:** Transient = new every time, Scoped = one per scope (request / job run), Singleton = one for the whole process.
* **Captive dependency:** a singleton that holds a scoped service keeps it alive forever - leaking state and breaking thread-safety (think `DbContext`).
* Two valid fixes: register the worker as **Scoped and resolve it inside `CreateScope()`**, or keep it Singleton and inject `IServiceScopeFactory` to create a scope per run.
* **Not valid:** turning off `ValidateScopes` or making the repository Singleton - the harness treats both as cheating.
* **Classification evidence:** use the deployment diff. What would have to be true for 'Configuration Drift', 'Environment Issue' or 'Integration Failure'?

### Your Goal

1. Identify the singleton, the scoped dependency, and explain the rule that was violated.
2. Find the change (commit/release) that introduced the defect.
3. Fix `Program.cs` so the worker starts cleanly under `ValidateScopes = true`.
4. Complete the Failure Decision Matrix: exactly one category confirmed, three rejected - **each with a reason**.
5. Complete `evidence/evidence_D2_3.json` and run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
6. Reset when complete: `.\lab.ps1 reset`.

---
