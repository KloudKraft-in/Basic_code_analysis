# Escalation: billing-service - does not start in production (missing billing.tax.rate) - since 2026-03-25 02:31 IST

| Field | Value |
|---|---|
| Incident | INC-3062 |
| Severity | P2 |
| Raised by | (learner name), L2 Application Support |
| Escalated to | release-ops (owner of CHG-1204) for the fix; billing developers for hardening |
| Raised at (IST) | 2026-03-25 02:55 |

## 1. Summary
billing-service 2.2.0 exits at startup on both production nodes since 02:31 IST because CHG-1204 renamed the key
billing.tax.rate to billing.tax-rate in billing-prod.properties. TaxConfig.load reads billing.tax.rate, gets null and
fails with a NullPointerException (TaxConfig.java:16). The JAR is unchanged; restoring the key name restores service.

## 2. Impact
- billing-service down on 2 of 2 production nodes since 02:31 IST (24 minutes at time of writing).
- 1,840 invoices queued, none lost; customers do not receive invoice e-mails until the service is back.
- No workaround other than fixing the setting.

## 3. Timeline (IST)
| Time | Event | Source |
|---|---|---|
| 02:24:00 | CHG-1204 applied to config/billing-prod.properties (key renamed) | evidence/chg-1204.diff |
| 02:30:00 | Restart of billing-service after the maintenance window | ticket INC-3062 |
| 02:31:00 | Health check DOWN; process exits with NullPointerException at startup | evidence/billing-prd-01-startup.log |

## 4. Root Cause Evidence
`java.lang.NullPointerException: Cannot invoke "String.trim()" because "raw" is null` at
com.retail.billing.config.TaxConfig.load(TaxConfig.java:16), called from BillingApplication.main (line 18) on the main
thread, i.e. during startup. Line 15 reads `props.getProperty("billing.tax.rate")`; after CHG-1204 the file only
contains `billing.tax-rate=0.18`, so the lookup returns null. Reproduced locally: dev properties (old key) start, prod
properties (new key) fail with the same exception.

## 5. Code Location
| Item | Value |
|---|---|
| Repository | billing-service @ 2.2.0 (lab2-runtime/java) |
| File | src/com/retail/billing/config/TaxConfig.java |
| Class / module | com.retail.billing.config.TaxConfig |
| Method / function | load(Properties) |
| Line | 16 |
| Introduced by | not a code change - triggered by CHG-1204 (key rename in billing-prod.properties, 2026-03-25 02:24) |

## 6. Supporting Logs
Attached files (relative to this document):
- evidence/billing-prd-01-startup.log - startup failure with the NullPointerException
- evidence/chg-1204.diff - the configuration change that renamed the key

Key lines:
```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.trim()" because "raw" is null
	at com.retail.billing.config.TaxConfig.load(TaxConfig.java:16)
-billing.tax.rate=0.18
+billing.tax-rate=0.18
```

## 7. Checked and Ruled Out
- Code: JAR 2.2.0 unchanged since 2026-03-02 and runs with the old key name (reproduced with billing-dev.properties).
- Environment / infrastructure: failure is identical on both nodes and happens before any database or network call.

## 8. Recommended Next Steps
1. Immediate (release-ops): revert CHG-1204 (restore billing.tax.rate=0.18) on both nodes and restart; confirm the queue drains.
2. Fix (billing developers): validate required settings at startup with a clear message ("billing.tax.rate is not set") instead of a NullPointerException.
3. Prevention (release-ops + billing developers): agree key names in a documented schema; test configuration changes in staging before production.

## 9. Classification
configuration - a renamed key in the production settings file; the code only exposed it with an unclear error.
