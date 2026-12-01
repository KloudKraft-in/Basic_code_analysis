# Escalation: payment-service (Retail.Payments) - process crashes when a settlement batch is empty - since 2026-03-12 14:38 IST

| Field | Value |
|---|---|
| Incident | INC-2290 |
| Severity | P2 |
| Raised by | Anita Verma, L2 Application Support |
| Escalated to | payments-team, #team-payments, pagerduty:payments-primary |
| Raised at (IST) | 2026-03-12 15:20 |

## 1. Summary
Retail.Payments 1.4.0 crashed on PAYAPP-PRD-01 at 14:38:03 IST and was restarted by Windows after 60 s. The crash is an
unhandled InvalidOperationException in SettlementWorker.OnSettlementTick() (SettlementWorker.cs:32) that happens when the
30-minute settlement batch contains no payments; it will repeat at every empty batch.

## 2. Impact
- 1 crash so far (14:38:03-14:39:04 IST): about 60 s of downtime, all payment authorizations in that minute failed (42 requests).
- Repeats whenever a batch is empty - most likely overnight (00:00-06:00 IST) when traffic is low.
- Workaround: none needed for customers (automatic restart), but each crash drops in-flight payments.

## 3. Timeline (IST)
| Time | Event | Source |
|---|---|---|
| 14:08:02 | Settlement tick: batch with 14 payments - OK | payment-service-E4.log |
| 14:38:02 | Settlement tick: batch B-202603120908 has 0 payments | payment-service-E4.log |
| 14:38:03 | Unhandled exception, process 6700 terminated (events 1026, 1000) | windows-events-1438.txt |
| 14:38:04 | Service Control Manager 7034/7031 - restart in 60 s | windows-events-1438.txt |

## 4. Root Cause Evidence
`System.InvalidOperationException: Sequence contains no elements` thrown by `Enumerable.Min` inside
`SettlementWorker.OnSettlementTick()`. The log line just before shows the batch had 0 payments, and `Min()` throws on an
empty sequence. `OnSettlementTick` is `async void`, so the exception cannot be caught by `ExecuteAsync` and terminates the
process (event 1026 has the same exception; PID 0x1a2c = 6700 matches the running instance).

## 5. Code Location
| Item | Value |
|---|---|
| Repository | retail-payments @ release 1.4.0 |
| File | src/Retail.Payments/Workers/SettlementWorker.cs |
| Class / module | Retail.Payments.Workers.SettlementWorker |
| Method / function | OnSettlementTick() (called from ExecuteAsync, line 22) |
| Line | 32 |
| Introduced by | not determined - present since the worker was added |

## 6. Supporting Logs
Attached files (relative to this document):
- evidence-INC-2290/payment-service-E4.log - last settlement ticks and the unhandled exception
- evidence-INC-2290/windows-events-1438.txt - Windows events 1026, 1000, 7034, 7031 for the crash

Key lines:
```
2026-03-12T09:08:02.977Z info: Retail.Payments.Workers.SettlementWorker[0]  Settlement tick: batch B-202603120908 has 0 payments
Unhandled exception. System.InvalidOperationException: Sequence contains no elements
   at Retail.Payments.Workers.SettlementWorker.OnSettlementTick() in ...\Workers\SettlementWorker.cs:line 32
2026-03-12 14:38:03  Application 1000 Application Error   Faulting application Retail.Payments.exe, process id 0x1a2c (6700)
```

## 7. Checked and Ruled Out
- Configuration: appsettings.Production.json unchanged since the 11:08 restart; the 14:08 tick worked with the same settings.
- Infrastructure: no CPU, memory or disk alerts on PAYAPP-PRD-01 between 14:30 and 14:40.
- Integrations: the crash happens before any bank or fraud-check call in the worker.

## 8. Recommended Next Steps
1. Immediate (payments-team): no action needed for customers; watch for crashes at the next empty batch.
2. Fix (payments-team): return early when `batch.Payments.Count == 0`, and change `async void OnSettlementTick` to
   `async Task` awaited inside a try/catch in `ExecuteAsync`.
3. Prevention (payments-team): unit test with an empty batch; alert on event 1026 for Retail.Payments.exe.

## 9. Classification
code - the crash is caused by the worker's handling of an empty batch; configuration, environment and integrations are unchanged and healthy.
