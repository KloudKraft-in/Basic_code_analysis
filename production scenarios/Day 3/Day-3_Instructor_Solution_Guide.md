# Day 3: Instructor Solution Guide & Coaching Manual

## Middleware Flow, Runtime Error Patterns & Developer Escalation (Module 3)

*(Instructor & Mentor Reference Only — Do Not Distribute Directly to Students)*

---

### Master Setup: Provisioning & Lab Architecture

- **OS:** Windows 11 / Server 2022+ **or** Ubuntu 22.04 / 24.04 LTS
- **Network:** none required at run time (self-contained simulators; no external services, no database).
- **Runtimes:** Node.js 18+ (18, 20 or 22); Python 3.10+. Python 3.10+ is always required (it runs the harness).
- **Local Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)

**Harness architecture.** `lab.sh` / `lab.ps1` are thin wrappers that call `common/lab_engine.py <ticket> <start|check|reset>`, so Windows and Ubuntu grade identically. `start` provisions the incident and stores a state file under `.state/`; `check` refuses to run before `start`, reads the evidence JSON, **executes the code under test** (tests, compilers, validators) and prints 10 `[PASS]/[FAIL]` lines; `reset` restores the pristine broken files from `common/baseline/`. Check logic per ticket lives in `common/scenarios/`.

**Placeholder rule.** Any evidence value that still contains `<<FILL` is treated as empty, so an untouched template can never earn points.

#### Scenario Index & Learning Objectives

| Scenario | Module Topic | Injected Production Fault | Learning Objective |
|---|---|---|---|
| **D3-S1** (PRD-INC-301) | Express Middleware Flow & Error-Handler Arity | Missing `next()` in auth guard + 3-parameter error handler | Request lifecycle, middleware chain order, guard execution, error propagation |
| **D3-S2** (PRD-INC-302) | Runtime Error Patterns & Defensive Coding | Unsafe property dereferencing on dirty payloads (`TypeError`, `NaN` trap) | Null/undefined safety, optional chaining (`?.`), nullish coalescing (`??`), defensive input handling |
| **D3-S3** (PRD-INC-303) | Integrated Troubleshooting & Developer Escalation | Distributed connection-pool starvation from an unclosed JDBC connection | Distributed log correlation, service ownership, writing high-impact developer escalation packages |

#### TOC Alignment

| Scenario | TOC topic covered | Sub-topics practised |
|---|---|---|
| **D3-S1** | Express.js & NestJS Request Processing | Middleware order, next(), guards, error-handling middleware signature |
| **D3-S2** | Common Runtime Error Patterns | TypeError / undefined, optional chaining, nullish coalescing, NaN |
| **D3-S3** | Service Ownership & Module Mapping + Writing Effective Developer Escalations (Integrated Troubleshooting) | Log correlation, owning team, exact source line, escalation write-up |

#### Instructor smoke test (all three labs of the day)

```bash
for s in s1 s2 s3; do (cd "Day 3/$s" && ./lab.sh start >/dev/null && ./lab.sh check | tail -2); done
```

---

## Ticket PRD-INC-301: Express Middleware Flow & Error-Handler Arity (50 min)

### Setup

- Scenario path: `Day 3/s1/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 3\s1` (Ubuntu: `/opt/labs/Production_Scenarios/Day 3/s1`)

### 1. Root Cause Analysis (RCA)

- **Root cause (1):** `authGuard` sets `req.user` on success but never calls `next()` and never ends the response -> the request hangs until the gateway returns 504.
- **Root cause (2):** `errorHandler(err, req, res)` declares 3 parameters. Express detects error-handling middleware via `fn.length === 4`, so it is skipped and the default HTML handler responds.
- **Fix:** call `next()` after setting the user; declare `errorHandler(err, req, res, next)`.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s1"
.\lab.ps1 start
cd app
node test_middleware.js                              # cases 1 and 3 hang, case 2 returns HTML
# edit server.js: add next() in authGuard success branch; add 4th parameter to errorHandler
node test_middleware.js                              # 3 x PASS
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 3/s1"
./lab.sh start
cd app && node test_middleware.js
# edit server.js
node test_middleware.js
cd .. && ./lab.sh check
```

#### Model code fix:
```javascript
function authGuard(req, res, next) {
    const header = req.headers['authorization'];
    if (header === 'Bearer valid-corp-token') {
        req.user = { id: 'usr-4421', role: 'admin' };
        next();                                   // <-- was missing
    } else {
        const err = new Error('Unauthorized');
        err.status = 401;
        next(err);
    }
}

function errorHandler(err, req, res, next) {        // <-- 4 parameters
    res.statusCode = err.status || 500;
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ error: err.message }));
}
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `middlewareChain.hangingMiddleware` | authGuard |
| `middlewareChain.missingCall` | next() |
| `middlewareChain.requestLifecycle` | logger, authGuard, controller, errorHandler |
| `middlewareChain.httpSymptomSeenByClients` | 504 Gateway Timeout |
| `errorHandler.arityBeforeFix / arityRequired` | 3 / 4 |
| `errorHandler.whyArityMatters` | Express recognises error handlers by fn.length === 4 |
| `remediation` | next() added in authGuard; errorHandler signature (err, req, res, next) |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Hanging middleware identified (authGuard) | 1 |
| 4 | Missing call identified (next()) | 1 |
| 5 | Request lifecycle order correct | 1 |
| 6 | Client symptom identified (HTTP 504 Gateway Timeout) | 1 |
| 7 | Error-handler arity explained (3 declared, 4 required) | 1 |
| 8 | Remediation described | 1 |
| 9 | Middleware pipeline test passes (200 / 401 JSON / 500 JSON) | 1 |
| 10 | errorHandler really declares 4 parameters | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"If auth succeeds, what signals Express to move to the next handler in the chain?"*
- *"Why does Express care whether a function has 3 versus 4 arguments?"*
- *"What response would the client see if an error reached the end of the stack with no 4-argument handler?"*

**Common pitfalls:**

- Calling `res.end()` inside `authGuard` on success - the controller never runs (the test expects the controller's JSON).
- Adding `next` to the handler but forgetting `err` first - argument *order* matters, not just the count.
- Editing `miniexpress.js` to 'make the test pass' - it is the framework and must stay unchanged.
- Using `return next()` vs `next()` - both are fine; discuss why `return` prevents double-calls.

---

## Ticket PRD-INC-302: Runtime Error Patterns & Defensive Coding (50 min)

### Setup

- Scenario path: `Day 3/s2/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 3\s2` (Ubuntu: `/opt/labs/Production_Scenarios/Day 3/s2`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** third-party webhooks do not guarantee schema compliance; direct dereferencing (`payload.order.tax.rate`, `payload.customer.address.zipCode`) throws `TypeError` when an intermediate object is missing or `null`.
- **Hardening:** optional chaining + nullish coalescing + numeric validation (`Number.isFinite`) with explicit defaults (tax `0`, zip `UNKNOWN_ZIP`).
- **Pitfall:** `Number(payload?.order?.tax?.rate) ?? 0` does not help - `Number(undefined)` is `NaN`, which is not nullish. The test suite and the hidden fuzz check catch this.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s2"
.\lab.ps1 start
cd app
node test_defensive.js                               # crashes
Select-String -Path ..\logs\webhook-errors.log -Pattern "reading"
# edit invoiceCalculator.js (see fix below)
node test_defensive.js                               # 8 x PASS
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 3/s2"
./lab.sh start
cd app && node test_defensive.js
grep -o "reading '[a-zA-Z]*'" ../logs/webhook-errors.log | sort | uniq -c
# edit invoiceCalculator.js
node test_defensive.js
cd .. && ./lab.sh check
```

#### Model code fix:
```javascript
function toNumber(v, fallback = 0) {
    const n = Number(v ?? fallback);
    return Number.isFinite(n) ? n : fallback;
}

function calculateInvoice(payload) {
    const baseAmount = toNumber(payload?.order?.amount, 0);
    const taxRate    = toNumber(payload?.order?.tax?.rate, 0);
    const zip        = payload?.customer?.address?.zipCode ?? 'UNKNOWN_ZIP';

    const totalTax = baseAmount * taxRate;
    return { total: Math.round((baseAmount + totalTax) * 100) / 100, zipCode: String(zip) };
}
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `errorPattern.errorType` | TypeError |
| `errorPattern.failingExpression` | payload.order.tax.rate |
| `rootCause` | Partner webhooks omit optional objects; the code dereferences undefined |
| `defensiveTechniques` | Optional chaining (?.), Nullish coalescing (??) |
| `defaults` | taxRate 0, zipCode UNKNOWN_ZIP |
| `pitfall` | Number(undefined) is NaN and ?? does not replace NaN |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Error type identified (TypeError) | 1 |
| 4 | Failing expression pinpointed (payload.order.tax.rate) | 1 |
| 5 | Root cause explained (missing/optional fields in partner payloads) | 1 |
| 6 | Defensive techniques listed (?. and ??) | 1 |
| 7 | Safe defaults documented (tax 0, zip UNKNOWN_ZIP) | 1 |
| 8 | Pitfall understood (Number(undefined) is NaN, which ?? does not replace) | 1 |
| 9 | All 8 dirty-payload test cases pass with exact totals | 1 |
| 10 | Hidden hostile payloads handled (no throw, finite totals) | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"What modern JavaScript operator allows safe navigation of deeply nested properties?"*
- *"What default value should be applied if the tax rate is omitted - and who decides?"*
- *"What does `Number(undefined) ?? 0` evaluate to? Why is a silent `NaN` worse than a crash?"*

**Common pitfalls:**

- Submitting `Number(x) ?? 0` - tests show `NaN` totals; this is the single most common wrong answer.
- Fixing only `rate` - the log names `zipCode` and `amount` too, and `payload` itself can be `null`.
- Wrapping the whole function in try/catch and returning 0 - hides real bugs; prefer targeted guards.
- Returning `undefined` for `zipCode` - the contract expects a string.

---

## Ticket PRD-INC-303: Integrated Troubleshooting & Developer Escalation (75 min)

### Setup

- Scenario path: `Day 3/s3/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 3\s3` (Ubuntu: `/opt/labs/Production_Scenarios/Day 3/s3`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** `BillingLedgerService.recordTransaction` acquires a JDBC connection on **line 142** and never closes it (no try-with-resources / finally). Each call leaks a connection; under concurrency HikariPool-1 reaches `active=20, idle=0`, new callers wait 30 s and fail with `SQLTransientConnectionException`.
- **Propagation:** billing-ledger ERROR (14:02:41.315Z) -> order-service `DEADLINE_EXCEEDED` -> api-gateway HTTP 504. The *first* ERROR identifies the origin.
- **Owner:** Financial Ledger & Settlement Guild (`fintech-billing@retailcorp.internal`). **Severity:** SEV-1 (checkout down).
- **Subtlety:** line 142 is the *waiter* that timed out; the leak is the missing `close()` in the same method (earlier invocations). `findBalance` (line ~51) shows the correct pattern.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s3"
.\lab.ps1 start
python scripts\trace_analyzer.py 9f8c12a7e4b501d8
Select-String -Path logs\*.log -Pattern "9f8c12a7e4b501d8" | Select-Object Path, LineNumber
Select-String -Path logs\billing_ledger.log -Pattern "Pool stats"
Get-Content app\OWNERSHIP.md
(Get-Content app\services\billing-ledger\BillingLedgerService.java)[141]       # line 142
# fill evidence\developer_escalation.json and developer_escalation.md, then:
.\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 3/s3"
./lab.sh start
python3 scripts/trace_analyzer.py 9f8c12a7e4b501d8
grep -rn "9f8c12a7e4b501d8" logs/ | sort
grep -n "Pool stats" logs/billing_ledger.log
cat app/OWNERSHIP.md
sed -n '142p' app/services/billing-ledger/BillingLedgerService.java
./lab.sh check
```

#### Model code fix:
```java
try (Connection conn = dataSource.getConnection();
     PreparedStatement ps = conn.prepareStatement(INSERT_SQL)) {
    ps.setString(1, accountId);
    ps.setBigDecimal(2, amount);
    ps.setTimestamp(3, java.sql.Timestamp.from(Instant.now()));
    ps.executeUpdate();
}   // connection and statement are always returned to the pool
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `incident` | SEV-1 / trace 9f8c12a7e4b501d8 / customer impact sentence |
| `ownership` | billing-ledger-service / Financial Ledger & Settlement Guild / fintech-billing@retailcorp.internal |
| `forensics.firstFailingService / firstErrorTimestampUtc` | billing-ledger / 2026-11-12T14:02:41.315Z |
| `forensics.offending*` | services/billing-ledger/BillingLedgerService.java / com.retailcorp.billing.ledger.BillingLedgerService / recordTransaction / 142 |
| `rootCause` | Connection pool leak (HikariPool exhaustion) - connection never closed |
| `recommendedFix` | try-with-resources around Connection and PreparedStatement |
| `developer_escalation.md` | all sections filled; includes trace id, line 142, owning team and a ```java fix block |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Severity SEV-1 and correct trace id | 1 |
| 4 | First failing service + exact first-error timestamp | 1 |
| 5 | Owning team and contact from OWNERSHIP.md | 1 |
| 6 | Impacted service, class and method identified | 1 |
| 7 | Offending file and line number exact (verified against source) | 1 |
| 8 | Root cause: connection-pool leak with missing close() | 1 |
| 9 | Recommended fix: try-with-resources (or finally + close) | 1 |
| 10 | developer_escalation.md complete and consistent | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"Looking at the distributed log, which service was the first to log an ERROR-level event?"*
- *"Who owns `billing-ledger-service` according to `OWNERSHIP.md` - and who do you CC?"*
- *"Why is line 142 where threads *wait* but not where connections *leak*? How does try-with-resources prevent it?"*

**Common pitfalls:**

- Escalating to the gateway or order team because they logged errors last - the *first* error identifies the owner.
- Writing the line number from memory instead of the stack trace - the harness verifies it against the log **and** the source file.
- A markdown report that restates the template without a java fix block - it is graded for completeness.
- Skipping the pool-stats evidence: it is what proves a leak rather than a slow database.

---
