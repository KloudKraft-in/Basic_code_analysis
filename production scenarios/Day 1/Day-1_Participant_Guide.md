# Day 1: Participant Incident Handbook

## Source Code Navigation, Repository Analysis & Configuration Fundamentals

> **Your Role:** You are the on-duty Site Reliability Engineer (SRE) and Operational Support Engineer at RetailCorp Technologies. Three production incidents have been raised across a git repository, a three-language pricing rule, and an environment configuration hierarchy. Reproduce each failure, investigate with developer tooling (git, Java/C#/JavaScript code reading, YAML validation), fix the root cause, and prove it with the automated lab harness.

---

### Master Setup: Prepare Your Lab Machine

Before starting any ticket, copy the `Production_Scenarios` package onto your lab machine and confirm the prerequisites:

- **Local Lab Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)
- **Day 1 tools you will use:** `git log`, `git diff`, `git blame`, `git revert`, `javac`/`java`, `node` and a text editor
- **Windows (once per PowerShell window):** `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- **Ubuntu (once):** `chmod +x /opt/labs/Production_Scenarios/Day*/s*/lab.sh`

| Prerequisite | Version | Needed for |
|---|---|---|
| Git | 2.30+ | D1-1 |
| JDK | 17+ | D1-2 |
| Node.js | 18+ | D1-2 |
| Python | 3.10+ | all labs + the lab harness |

**Every ticket uses the same three commands** (run from the scenario folder):

| Action | Windows | Ubuntu |
|---|---|---|
| Start the incident | `.\lab.ps1 start` | `./lab.sh start` |
| Validate your work (target **10/10 PASS**) | `.\lab.ps1 check` | `./lab.sh check` |
| Restore the broken starting state | `.\lab.ps1 reset` | `./lab.sh reset` |

> Evidence files contain `<<FILL ...>>` placeholders. Replace every one - the check will not reach 10/10 while any placeholder remains.

---

## Ticket 1: PRD-INC-101 — "Enterprise Orders Crashing Following Midnight Hotfix"

* **Priority:** P1 (Production Outage)  
* **Estimated Time:** 30-45 minutes  
* **Scenario Path:** `Day 1/s1/`  
* **Course TOC topic:** Git Repository Navigation for Support

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s1"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 1/s1"
./lab.sh start
```

### The Story (In Plain English)

At 00:15 AM, release `v1.1.1-hotfix` was deployed to production. Immediately, customers placing enterprise orders of exactly $10,000 started receiving HTTP 500 errors. Automated billing alerts report `ZeroDivisionError`.

Nobody remembers who pushed the hotfix or what else changed in that release. The only reliable witness is the git history.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`). A fresh incident repository is created in `repo/` with four commits and three release tags (`v1.0.0`, `v1.1.0`, `v1.1.1-hotfix`).
2. `cd repo` and run `python test_calculator.py`. The $10,000 PLATINUM case crashes and the $25,000 case returns a nonsense total.
3. The history contains commits by several people - not all of them are relevant to the outage.

### Your Investigation Clues

* **Compare releases:** `git diff v1.1.0..v1.1.1-hotfix` shows exactly what the hotfix changed. `git log v1.1.0..v1.1.1-hotfix` lists the commits inside that range.
* **Blame, don't guess:** `git blame -L 1,15 OrderCalculator.py` shows who last touched each line - then `git show <hash>` shows the whole commit.
* **Which release first contained it?** `git tag --contains <hash>` answers that in one command.
* **Safe remediation:** why is `git revert <hash>` safer on a shared production branch than editing history with `git reset --hard`? Think about audit trail and other people's clones.

### Your Goal

1. Reproduce the crash with `python test_calculator.py`.
2. Identify the breaking commit hash, author name/email and the first release tag that contains it.
3. Copy the exact offending line into your evidence.
4. Remediate: revert (preferred) or fix-forward, and **commit** the remediation.
5. Record findings in `evidence/evidence_D1_1.json`.
6. Run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
7. Reset when complete: `.\lab.ps1 reset`.

---

## Ticket 2: PRD-INC-102 — "Loyalty Discount Missing on the Storefront"

* **Priority:** P2 (Incorrect Customer Pricing)  
* **Estimated Time:** 30-40 minutes  
* **Scenario Path:** `Day 1/s2/`  
* **Course TOC topic:** Programming Fundamentals for Support

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s2"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 1/s2"
./lab.sh start
```

### The Story (In Plain English)

Customer Support escalated ticket CS-88213: Gold and Platinum customers are not getting their loyalty discount on the storefront. The same basket shows the correct discount in the Node.js web basket and in the .NET back-office report.

Three teams implemented the same pricing rule in three languages. You are not asked to be a developer - you are asked to read each implementation, compare them, and spot which one behaves differently and why.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. Read `logs/support_ticket.txt` and `app/README.md` (the rule: GOLD 5%, PLATINUM 10%, otherwise 0%).
3. Open the three implementations: `app/java/src/pricing/Discount.java`, `app/dotnet/Discount.cs`, `app/node/discount.js`.
4. Run the Node reference tests and the Java test (commands below). Java fails, Node passes.

### Your Investigation Clues

* **Same rule, three syntaxes:** variables, `if/else`, constants and the division line look almost identical - find the one line where behaviour can differ.
* **Types matter:** in Java, `int / int` is calculated as an integer; the fraction is thrown away before it is stored in a `double`.
* **Compare the divisors:** the C# line uses `100m` (decimal literal), JavaScript has only one numeric type (a double). What does the Java line use?
* **Constants:** Java `final`, C# `const`, JavaScript `const` - three spellings of the same idea.

### Your Goal

1. Reproduce the problem: expected discount for GOLD / 200.00 versus the value the Java code returns.
2. Identify the defective implementation, file and exact line.
3. Name the programming concept and explain why the C# and JavaScript versions are safe.
4. Map the constant keyword used in each language.
5. Fix the Java file so `DiscountTest` passes (and hidden regression cases still pass).
6. Complete `evidence/evidence_D1_2.json`, run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10, then `reset`.

---

## Ticket 3: PRD-INC-103 — "Production Configuration Drift & Tab Syntax Collision"

* **Priority:** P1 (Production Startup Crash)  
* **Estimated Time:** 30-40 minutes  
* **Scenario Path:** `Day 1/s3/`  
* **Course TOC topic:** Configuration Files & Environment

### Setup: Open the scenario

- **Execute:**

```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s3"
.\lab.ps1 start
```

```bash
cd "/opt/labs/Production_Scenarios/Day 1/s3"
./lab.sh start
```

### The Story (In Plain English)

The Order Billing service failed to launch in production with `ScannerException ... found character '\t' that cannot start any token`. A developer manually adjusted `application-prod.yml` on the deployment host at 03:12 - outside the pipeline.

Fixing the syntax is only half the job: once the file parses, there is a second defect hiding in it.

### What You See When You Start

1. Run `.\lab.ps1 start` (Ubuntu: `./lab.sh start`).
2. `cd app` and run `python validate_config.py` - it loads `application.yml` plus the `prod` profile exactly like the service does.
3. Read `app/logs/order-billing-service-prod.log` for the production stack trace.
4. Compare `config/application-prod.yml` with the healthy `config/application-staging.yml`.

### Your Investigation Clues

* **YAML forbids TAB characters for indentation.** The log tells you the line and column.
* After you fix the tab, run the validator again - what does it say about `database.port`?
* **Hierarchy:** the profile file overrides the base file *key by key*. Keys the profile does not define fall back to `application.yml`.
* Keep the prod-only overrides (host, server port, pool size). Deleting them 'to make it pass' is a different outage.

### Your Goal

1. Locate the syntax defect (file, line, character) from the production log.
2. Find the type defect and the key it affects.
3. Fix both defects in `application-prod.yml`, preserving the prod overrides.
4. Document the hierarchy rule and the effective `database.port`.
5. Complete `evidence/evidence_D1_3.json` and run `.\lab.ps1 check` (Ubuntu: `./lab.sh check`) - target 10/10.
6. Reset when complete: `.\lab.ps1 reset`.

---
