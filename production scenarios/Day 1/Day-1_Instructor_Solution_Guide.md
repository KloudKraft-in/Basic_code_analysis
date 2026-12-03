# Day 1: Instructor Solution Guide & Coaching Manual

## Source Code Navigation, Repository Analysis & Configuration Fundamentals (Module 1)

*(Instructor & Mentor Reference Only — Do Not Distribute Directly to Students)*

---

### Master Setup: Provisioning & Lab Architecture

- **OS:** Windows 11 / Server 2022+ **or** Ubuntu 22.04 / 24.04 LTS
- **Network:** none required at run time (self-contained simulators; no external services, no database).
- **Runtimes:** Git 2.30+; JDK 17+; Node.js 18+; Python 3.10+. Python 3.10+ is always required (it runs the harness).
- **Local Working Directory:** `C:\Labs\Production_Scenarios\` (Windows) or `/opt/labs/Production_Scenarios/` (Ubuntu)

**Harness architecture.** `lab.sh` / `lab.ps1` are thin wrappers that call `common/lab_engine.py <ticket> <start|check|reset>`, so Windows and Ubuntu grade identically. `start` provisions the incident and stores a state file under `.state/`; `check` refuses to run before `start`, reads the evidence JSON, **executes the code under test** (tests, compilers, validators) and prints 10 `[PASS]/[FAIL]` lines; `reset` restores the pristine broken files from `common/baseline/`. Check logic per ticket lives in `common/scenarios/`.

**Placeholder rule.** Any evidence value that still contains `<<FILL` is treated as empty, so an untouched template can never earn points.

#### Scenario Index & Learning Objectives

| Scenario | Module Topic | Injected Production Fault | Learning Objective |
|---|---|---|---|
| **D1-S1** (PRD-INC-101) | Git Navigation & Hotfix Regression | ZeroDivisionError in a production hotfix (git history) | `git log`, `git diff`, `git blame`, commit-hash tracking, safe regression revert |
| **D1-S2** (PRD-INC-102) | Programming Fundamentals for Support | Java `int / int` integer division zeroing the loyalty discount (C# and JS correct) | Reading Java, C# and JavaScript: data types, constants, arithmetic, comparing implementations |
| **D1-S3** (PRD-INC-103) | Configuration Files & Environment Drift | Illegal TAB + string-typed port in the prod profile | YAML syntax rules, hierarchy resolution, environment configuration drift |

#### TOC Alignment

| Scenario | TOC topic covered | Sub-topics practised |
|---|---|---|
| **D1-S1** | Git Repository Navigation for Support | git log / diff / blame / tag, identifying the breaking commit, safe revert |
| **D1-S2** | Programming Fundamentals for Support | Variables, data types, constants and operators in Java, C# and JavaScript; reading unfamiliar code |
| **D1-S3** | Configuration Files & Environment | YAML syntax and types, base vs profile files, environment drift |

#### Instructor smoke test (all three labs of the day)

```bash
for s in s1 s2 s3; do (cd "Day 1/$s" && ./lab.sh start >/dev/null && ./lab.sh check | tail -2); done
```

---

## Ticket PRD-INC-101: Git Navigation & Hotfix Regression (45 min)

### Setup

- Scenario path: `Day 1/s1/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 1\s1` (Ubuntu: `/opt/labs/Production_Scenarios/Day 1/s1`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** Commit `fix(calc): hotfix enterprise tiered tax offset for large orders` by **Alex Mercer** (`alex.mercer@retailcorp.internal`) introduced `margin_factor = subtotal / (subtotal - 10000)`. When `subtotal == 10000` the denominator is zero, raising `ZeroDivisionError`; for larger orders the factor silently inflates the price.
- **Why it escaped:** the repository already had a regression test for the $10,000 threshold (added in `v1.1.0`); the hotfix was shipped without running it.
- **Distractors:** Priya Nair (PLATINUM tier) and Marcus Lee (README) are in the history but did not cause the incident.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s1"
.\lab.ps1 start
cd repo
python test_calculator.py                       # reproduces the crash
git log --oneline --graph --decorate
git diff v1.1.0..v1.1.1-hotfix
git blame -L 1,15 OrderCalculator.py
git tag --contains (git rev-parse v1.1.1-hotfix)
git revert --no-edit HEAD                       # non-destructive fix
python test_calculator.py                       # all PASS
cd ..
# edit evidence\evidence_D1_1.json (values below), then:
.\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 1/s1"
./lab.sh start
cd repo
python3 test_calculator.py
git log --oneline --graph --decorate
git diff v1.1.0..v1.1.1-hotfix
git blame -L 1,15 OrderCalculator.py
git tag --contains "$(git rev-parse v1.1.1-hotfix)"
git revert --no-edit HEAD
python3 test_calculator.py
cd .. && ./lab.sh check
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `gitInvestigation.breakingCommitHash` | first 7+ characters of `git rev-parse v1.1.1-hotfix` |
| `gitInvestigation.author` | Alex Mercer |
| `gitInvestigation.authorEmail` | alex.mercer@retailcorp.internal |
| `gitInvestigation.introducedInTag` | v1.1.1-hotfix |
| `gitInvestigation.offendingLine` | margin_factor = subtotal / (subtotal - 10000) |
| `rootCause` | Division by zero when subtotal equals exactly 10000 |
| `remediation.strategy` | revert |
| `remediation.reason` | Non-destructive, keeps audit history, restores v1.1.0 behaviour immediately |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Breaking commit hash matches git history | 1 |
| 4 | Author name and email identified from blame | 1 |
| 5 | First affected release tag identified (v1.1.1-hotfix) | 1 |
| 6 | Offending line captured exactly | 1 |
| 7 | Root cause explained (division by zero at threshold) | 1 |
| 8 | Remediation strategy chosen and justified | 1 |
| 9 | Production test suite passes (test_calculator.py) | 1 |
| 10 | Remediation committed cleanly to history | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"Which commits are inside `git log v1.1.0..v1.1.1-hotfix`? How does that isolate the change?"*
- *"If you blame the `margin_factor` line, whose name and email appear?"*
- *"Why is `git revert` safer in production operations than modifying code directly on the branch?"*

**Common pitfalls:**

- Students run `git reset --hard` - the harness requires a *new* commit (HEAD must differ from the hotfix tag) and a clean tree.
- Using `git blame` on a later commit and naming the wrong person - the tag/commit must be the one that *introduced* the line.
- Forgetting to commit the revert (`git revert --no-edit` commits automatically; a manual fix needs `git commit`).
- Pasting the line with different spacing - the harness ignores spaces, but the expression must be exact.

---

## Ticket PRD-INC-102: Programming Fundamentals for Support (40 min)

### Setup

- Scenario path: `Day 1/s2/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 1\s2` (Ubuntu: `/opt/labs/Production_Scenarios/Day 1/s2`)

### 1. Root Cause Analysis (RCA)

- **Root cause:** `double rate = percent / 100;` divides two `int` values. Java performs integer division (5 / 100 = 0) and only then widens the result to `double`, so every discount becomes 0.0.
- **Why the others work:** C# uses `100m`, forcing decimal division (0.05). JavaScript has a single floating-point number type, so 5 / 100 is 0.05.
- **Fix:** divide by a floating-point literal (`percent / 100.0`) or declare `percent` as `double`.
- **Teaching point:** the same-looking line can behave differently per language - support engineers must know data types before trusting a code reading.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s2"
.\lab.ps1 start
Get-Content logs\support_ticket.txt
cd app\node ; node test_discount.js ; cd ..\..
New-Item -ItemType Directory -Force out | Out-Null
javac -d out app\java\src\pricing\Discount.java app\java\test\DiscountTest.java ; java -cp out DiscountTest   # FAIL
(Get-Content app\java\src\pricing\Discount.java) -replace 'percent / 100;', 'percent / 100.0;' | Set-Content app\java\src\pricing\Discount.java
javac -d out app\java\src\pricing\Discount.java app\java\test\DiscountTest.java ; java -cp out DiscountTest   # PASS
# fill evidence\evidence_D1_2.json, then:
.\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 1/s2"
./lab.sh start
cat logs/support_ticket.txt
(cd app/node && node test_discount.js)
mkdir -p /tmp/d12 && javac -d /tmp/d12 app/java/src/pricing/Discount.java app/java/test/DiscountTest.java && java -cp /tmp/d12 DiscountTest   # FAIL
sed -i 's|percent / 100;|percent / 100.0;|' app/java/src/pricing/Discount.java
javac -d /tmp/d12 app/java/src/pricing/Discount.java app/java/test/DiscountTest.java && java -cp /tmp/d12 DiscountTest   # PASS
./lab.sh check
```

#### Model code fix:
```java
double rate = percent / 100.0;   // was: percent / 100 (integer division)
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `reproduction.expectedDiscountGold200` | 10 |
| `reproduction.actualDiscountGold200` | 0 |
| `defect.language` | java |
| `defect.file` | app/java/src/pricing/Discount.java |
| `defect.offendingLine` | double rate = percent / 100; |
| `defect.concept` | integer division |
| `whyOthersWork.csharp` | decimal literal `100m` => decimal division |
| `whyOthersWork.javascript` | all numbers are doubles |
| `languageMap.*` | final / const / const |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Expected (10.0) vs actual (0.0) discount for GOLD / 200.00 reproduced | 1 |
| 4 | Defective implementation identified (Java Discount.java) | 1 |
| 5 | Offending line captured exactly | 1 |
| 6 | Concept named (integer division) | 1 |
| 7 | Explained why C# and JavaScript are correct | 1 |
| 8 | Constant keywords mapped per language (final / const / const) | 1 |
| 9 | Fixed Java passes DiscountTest | 1 |
| 10 | Hidden regression cases pass and reference Node code untouched | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"What is 5 / 100 when both numbers are `int`? Where does the `.05` go?"*
- *"Why does `100m` in C# change the outcome? What does the `m` stand for?"*
- *"If you only read the Node code, would you ever have spotted this? What does that tell you about reading code in a language you don't write?"*

**Common pitfalls:**

- Changing the *test* instead of the code - the hidden regression cases will still fail.
- Editing the Node file to 'match' Java - the harness verifies the reference implementation is untouched.
- Writing `percent / 100f` and being surprised by float rounding - the harness allows tiny tolerances, but `100.0` is cleaner.
- Naming the concept 'rounding' - the fraction is discarded before any rounding happens.

---

## Ticket PRD-INC-103: Configuration Files & Environment Drift (40 min)

### Setup

- Scenario path: `Day 1/s3/`  |  Local working directory: `C:\Labs\Production_Scenarios\Day 1\s3` (Ubuntu: `/opt/labs/Production_Scenarios/Day 1/s3`)

### 1. Root Cause Analysis (RCA)

- **Root cause (1):** line 4 of `application-prod.yml` starts with a hard TAB. YAML prohibits tabs for indentation -> `ScannerException`.
- **Root cause (2):** `database.port` was the string `"NOT_A_PORT_NUMBER"`. The prod file overrides the base integer `5432` with a string - a type collision.
- **Governance:** the file was hand-edited on the host. Real fix = change in git + pipeline redeploy; config drift detection should alert on direct edits.

### 2. Step-by-Step Solution Path

#### Windows PowerShell Commands:
```powershell
cd "C:\Labs\Production_Scenarios\Day 1\s3"
.\lab.ps1 start
cd app
python validate_config.py                              # tab error
Select-String -Path config\application-prod.yml -Pattern "`t"
# fix: replace the tab with two spaces and set port: 5432
@"
server:
  port: 8443
database:
  host: db-cluster.internal.corp
  port: 5432
  pool-size: 50
"@ | Set-Content config\application-prod.yml -Encoding UTF8
python validate_config.py                              # PASS
cd ..; .\lab.ps1 check
```

#### Ubuntu / Bash Commands:
```bash
cd "/opt/labs/Production_Scenarios/Day 1/s3"
./lab.sh start
cd app && python3 validate_config.py
grep -nP '\t' config/application-prod.yml
sed -i 's/\t/  /; s/"NOT_A_PORT_NUMBER"/5432/' config/application-prod.yml
python3 validate_config.py
cd .. && ./lab.sh check
```

#### Evidence values to enter:

| Evidence field | Expected value |
|---|---|
| `syntaxDefect.file` | application-prod.yml |
| `syntaxDefect.line` | 4 |
| `syntaxDefect.offendingCharacter` | TAB (\t) |
| `typeDefect.key` | database.port |
| `typeDefect.badValue / expectedType` | NOT_A_PORT_NUMBER / integer |
| `hierarchy.winningFile` | application-prod.yml |
| `hierarchy.effectiveDatabasePort` | 5432 |
| `hierarchy.rule` | Profile file overrides the base file key by key |

### 3. Grading Rubric (10 Points)

| # | Check | Points |
|---|---|---|
| 1 | Participant identity provided | 1 |
| 2 | No placeholder <<FILL remaining in evidence | 1 |
| 3 | Syntax defect located in application-prod.yml | 1 |
| 4 | Syntax defect line number correct (line 4) | 1 |
| 5 | Illegal TAB character named | 1 |
| 6 | Type defect key identified (database.port) | 1 |
| 7 | Expected type identified (integer) | 1 |
| 8 | Hierarchy: prod file wins, effective port correct, rule explained | 1 |
| 9 | application-prod.yml has no TAB indentation | 1 |
| 10 | Runtime configuration loads and validates; prod overrides preserved | 1 |

### 4. Coaching Tips & Common Pitfalls

**Socratic questions:**

- *"Does the YAML specification permit tab characters for indentation?"*
- *"When `application-prod.yml` overrides `application.yml`, what happens to the data type of `database.port`?"*
- *"How would you detect a hand-edit on a production host before it causes an outage?"*

**Common pitfalls:**

- Fixing only the tab: the validator then fails on the string port (this is intentional).
- Deleting `host`, `pool-size` or `server.port` from prod - the harness verifies the overrides survive.
- Using the base value (5432) *and* the prod file - both are fine, but the evidence must state the *effective* value.
- Editors that silently convert spaces to tabs - turn on 'show whitespace'.

---
