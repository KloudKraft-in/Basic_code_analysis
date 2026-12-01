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
