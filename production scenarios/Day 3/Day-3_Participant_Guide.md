# Day 3: Participant Incident Handbook

## Middleware Flow, Runtime Error Patterns & Developer Escalation

> **Your Role:** You are the Lead Incident Commander and Operational Troubleshooter at RetailCorp Technologies. Critical outages are disrupting a middleware pipeline, webhook ingestion and a distributed ledger. Trace the failure points across the request lifecycle, apply resilient defensive coding, pinpoint the exact line in the owning microservice, and author an escalation package a developer can act on immediately.

---

### Master Setup: Prepare Your Lab Machine

Before starting any ticket, copy the `Production_Scenarios` package onto your lab machine and confirm the prerequisites:

- **Local Lab Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)
- **Day 3 tools you will use:** `node`, `grep`/`Select-String`, the trace analyzer script, and a text editor
- **Windows (once per PowerShell window):** `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- **Ubuntu (once):** `chmod +x /opt/labs/Production_Scenarios/Day*/s*/lab.sh`

| Prerequisite | Version | Needed for |
|---|---|---|
| Node.js | 18+ (18, 20 or 22) | D3-1, D3-2 |
| Python | 3.10+ | D3-3 trace analyzer + lab harness |

**Every ticket uses the same three commands** (run from the scenario folder):

| Action | Windows | Ubuntu |
|---|---|---|
| Start the incident | `.\lab.ps1 start` | `./lab.sh start` |
| Validate your work (target **10/10 PASS**) | `.\lab.ps1 check` | `./lab.sh check` |
| Restore the broken starting state | `.\lab.ps1 reset` | `./lab.sh reset` |

> Evidence files contain `<<FILL ...>>` placeholders. Replace every one - the check will not reach 10/10 while any placeholder remains.

---

## Ticket 1: PRD-INC-301 — "Express API Gateway Hanging & Request Timeout"

* **Priority:** P1 (Production Outage)  
* **Estimated Time:** 40-50 minutes  
* **Scenario Path:** `Day 3/s1/`  
* **Course TOC topic:** Express.js & NestJS Request Processing

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s1"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 3/s1"
./lab.sh start
```

### The Story (In Plain English)

Authenticated requests to `/api/v1/orders` hang indefinitely and the gateway returns HTTP 504. Requests *without* a token do get an answer - but it is an HTML page, not the JSON the clients expect.

The middleware pipeline is stuck somewhere, and the error path is not doing what its author intended.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. `cd app` and run `node test_middleware.js` - the two authenticated cases hang for 800 ms (reported as a gateway timeout) and the unauthenticated case returns an HTML page instead of JSON.
3. Read `logs/api-gateway-access.log` for the production symptoms.
4. Open `app/server.js` (yours to fix) and skim `app/miniexpress.js` (the framework - **do not edit**).

### Your Investigation Clues

* **Chain order:** `logger` -> `authGuard` -> `controller` -> `errorHandler`. Each middleware must either **end the response** or **call `next()`**.
* If auth succeeds, what tells the framework to continue? If it fails, how does the error travel?
* **Arity matters:** Express (and `miniexpress.js`) treats a function with exactly **4 declared parameters** `(err, req, res, next)` as an error handler. Check `fn.length`.
* A 3-parameter 'error handler' is just normal middleware that is skipped while an error is in flight - so the default final handler answers with HTML.

### Your Goal

1. Identify the hanging middleware and the missing call.
2. Document the request lifecycle in order.
3. Explain why the error handler is not invoked (declared vs required arity).
4. Fix `server.js`: valid token -> 200, no token -> 401 JSON, controller exception -> 500 JSON.
5. Complete `evidence/evidence_D3_1.json` and run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
6. Reset when complete: `.\lab.ps1 reset`.

---

## Ticket 2: PRD-INC-302 — "Webhook Ingestion Failure & Runtime TypeError"

* **Priority:** P2 (Integration Degradation)  
* **Estimated Time:** 40-50 minutes  
* **Scenario Path:** `Day 3/s2/`  
* **Course TOC topic:** Common Runtime Error Patterns

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s2"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 3/s2"
./lab.sh start
```

### The Story (In Plain English)

High-volume external webhook payloads are crashing the invoice calculation service with `TypeError: Cannot read properties of undefined (reading 'rate')`. About 8% of payloads fail and the partner is retrying aggressively.

The partner contract calls tax and address data 'optional' for digital goods. The code assumed the opposite.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. `cd app` and run `node test_defensive.js` - the first dirty payload crashes the calculator.
3. Read `logs/webhook-errors.log` - the TypeErrors name **different** properties (`rate`, `zipCode`, `amount`).
4. Open `app/invoiceCalculator.js`.

### Your Investigation Clues

* Every `.` on a value that might be `undefined`/`null` is a potential crash. Which expressions in the function are unsafe?
* **Optional chaining** `a?.b?.c` stops at the first missing link and yields `undefined`. **Nullish coalescing** `x ?? 0` replaces only `null`/`undefined`.
* **Trap:** `Number(undefined)` is `NaN`, and `NaN ?? 0` is still `NaN` - a silent wrong invoice is worse than a crash. Convert and validate (`Number.isFinite`).
* What are sensible defaults? Missing tax -> `0`; missing zip -> `"UNKNOWN_ZIP"`. Payloads may also arrive as strings (`"120.50"`).

### Your Goal

1. Identify the error type and the failing expression.
2. Make `calculateInvoice` survive every dirty payload in `test_defensive.js` **with the exact expected totals**.
3. Document the techniques, the defaults and the `NaN` pitfall.
4. Complete `evidence/evidence_D3_2.json` and run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10 (the harness also fires hidden hostile payloads).
5. Reset when complete: `.\lab.ps1 reset`.

---

## Ticket 3: PRD-INC-303 — "Multi-Tier Outage Workshop & Developer Escalation Package"

* **Priority:** P1 (Enterprise Outage)  
* **Estimated Time:** 60-75 minutes  
* **Scenario Path:** `Day 3/s3/`  
* **Course TOC topic:** Service Ownership & Module Mapping + Writing Effective Developer Escalations (Integrated Troubleshooting)

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 3\s3"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 3/s3"
./lab.sh start
```

### The Story (In Plain English)

A cascading outage took down enterprise checkout (HTTP 504). Distributed log traces span the API Gateway, the Order Service and the Billing Ledger. Several customers are affected, but the incident ticket quotes one trace id.

Operations needs a formal **Developer Escalation Report** with pinpoint accuracy: who owns the fault, which file, class, method and line, why it happens, and what to change.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. Browse `logs/` - one log file per service, with unrelated traffic mixed in.
3. Run `python scripts/trace_analyzer.py 9f8c12a7e4b501d8` to see the waterfall (or use `grep` / `Select-String` on the trace id yourself).
4. Read `app/OWNERSHIP.md` and open `app/services/billing-ledger/BillingLedgerService.java`.

### Your Investigation Clues

* **Follow the trace id** across services; sort by timestamp. The first `ERROR` is the origin - upstream errors are consequences (`DEADLINE_EXCEEDED`, `504`).
* **Read the stack trace top-down** and stop at the first frame inside `com.retailcorp`.
* **Where the thread waits vs where the leak is:** the failing line is where a thread *timed out waiting* for a connection. Which method never gives its connection back? Compare `recordTransaction` with `findBalance` in the same file.
* Look at the pool statistics lines in `billing_ledger.log` (`active=20, idle=0, waiting=31`) - what do they tell you?
* A good escalation is self-contained: a developer should fix the bug without asking you a single question.

### Your Goal

1. Trace the failing request and identify the first failing service and its exact first-error timestamp.
2. Find the owning team and lead contact in `OWNERSHIP.md`.
3. Pinpoint file, class, method and line - then verify it in the source.
4. Explain the root cause and the permanent fix (with a short Java snippet).
5. Author **both** `evidence/developer_escalation.json` and `evidence/developer_escalation.md`.
6. Run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
7. Reset when complete: `.\lab.ps1 reset`.

---
