# Escalation: orders-api - checkout fails (HTTP 500) for every percent coupon - since 2026-03-26 14:05 IST

| Field | Value |
|---|---|
| Incident | INC-3107 |
| Severity | P1 |
| Raised by | (learner name), L2 Application Support |
| Escalated to | checkout-team (#team-checkout, pagerduty:checkout-primary) and marketing-ops - co-owners of config/**/promotions.json |
| Raised at (IST) | 2026-03-26 14:40 |

## 1. Summary
Since 14:05:08 IST every order that uses a percent coupon (WELCOME5, SUMMER15, FESTIVE10) fails with HTTP 500:
promoService.applyPromotion (promoService.js:31) reads rule.discount.percent, but config release CFG-552 (commit eca52de,
MKT-88) renamed the "discount" block to "benefit" in config/prod/promotions.json. The orders-api 2.5.0 code release at
14:02 is not the trigger: coupon orders worked on 2.5.0 until the configuration reload at 14:05:08.

## 2. Impact
- 137 failed orders between 14:05 and 14:40 IST (25-43 % of all orders per 5 minutes; normal 0-2 %).
- 100 % of percent-coupon orders fail; orders without a coupon and BOGOTEE orders succeed.
- Festive campaign live since 14:05: checkout conversion down 34 %. Workaround for customers: order without a coupon (loses the discount).

## 3. Timeline (IST)
| Time | Event | Source |
|---|---|---|
| 14:02:10-14:03:40 | orders-api 2.5.0 rolled out; "promotion rules loaded (3 rules)" on every pod | evidence/rules-and-restarts.txt |
| 14:03:40-14:05:07 | Coupon orders succeed on 2.5.0 (metrics bucket 14:00: FESTIVE10 17/0) | evidence/metrics.txt |
| 14:04:52 | CFG-552 config release of promotions.json (commit eca52de), validation SKIPPED | deploy-events.txt |
| 14:05:08 | "promotion rules reloaded (4 rules)" on orders-api-1, -2, -3 | evidence/rules-and-restarts.txt |
| 14:05:18 | First TypeError, req-40f150, HTTP 500 | evidence/first-error.txt |

## 4. Root Cause Evidence
Root-cause exception for req-40f150 (identical on all 137 failures):
`TypeError: Cannot read properties of undefined (reading 'percent')` at applyPromotion (promoService.js:31:72).
Line 31 reads `rule.discount.percent`; in the new promotions.json the percent rules have a `benefit` block and no
`discount` block, so `rule.discount` is undefined (evidence/MKT-88-promotions.diff). Proof: the same 2.5.0 code works
with the previous promotions.json (discount=350) and fails with the new one (evidence/replay.txt); the repository's
validator reports 3 problems in the prod file and 0 in staging (evidence/validate-promotions.txt). git blame shows line
31 unchanged since 2026-03-10 (ORD-501).

## 5. Code Location
| Item | Value |
|---|---|
| Repository | retail-platform @ main (orders-api 2.5.0 = tag v2026.03.2; config commit eca52de) |
| File | services/orders-api/src/services/promoService.js (config: config/prod/promotions.json) |
| Class / module | promoService module (@retail/orders-api) |
| Method / function | applyPromotion(order, couponCode) |
| Line | 31 |
| Introduced by | eca52de - MKT-88: unify rule format (benefit block) - Megha Joshi - 2026-03-26 13:55, released as CFG-552 at 14:05 |

## 6. Supporting Logs
Attached files (relative to this document):
- evidence/first-error.txt - first failing request (req-40f150, 14:05:18 IST)
- evidence/typeerror-req-40f150.log - full Node.js stack trace
- evidence/rules-and-restarts.txt - pod restarts (2.5.0) and promotion rule reloads
- evidence/metrics.txt - 5xx rate and orders by coupon per 5 minutes
- evidence/MKT-88-promotions.diff - discount -> benefit rename in config/prod/promotions.json
- evidence/replay.txt - same code, old vs new rules file
- evidence/validate-promotions.txt - validator output for prod and staging files

Key lines:
```
2026-03-26T08:35:08.120Z INFO  [orders-api] req=- promotion rules reloaded (4 rules)
2026-03-26T08:35:18.766Z ERROR [orders-api] req=req-40f150 POST /api/orders status=500 TypeError: Cannot read properties of undefined (reading 'percent')
    at applyPromotion (/srv/retail-platform/services/orders-api/src/services/promoService.js:31:72)
-    { "code": "FESTIVE10", "type": "percent", "discount": { "percent": 10, "maxRupees": 500 } }
+    { "code": "FESTIVE10", "type": "percent", "benefit": { "percent": 10, "maxRupees": 500 } },
```

## 7. Checked and Ruled Out
- Code release 2.5.0 (14:02): coupon orders succeeded after the rollout until 14:05:08; line 31 unchanged since 10 March.
- payment-service (integration): 502s at 0-2 per 5 minutes before and after 14:05 - normal background rate.
- orders-api-2 high CPU (environment): 13:40-13:48, resolved before the incident, no errors in that window.

## 8. Recommended Next Steps
1. Immediate (marketing-ops with release-ops): revert eca52de / restore the "discount" block for WELCOME5, SUMMER15, FESTIVE10 (keep BOGOTEE with "benefit") and re-release; verify with validate-promotions.js and a FESTIVE10 test order.
2. Fix (checkout-team): make applyPromotion validate rules on load and reject or skip a malformed rule with a clear error instead of a 500; agree one rule format with marketing-ops.
3. Prevention (release-ops + checkout-team): run validate-promotions.js in the config release pipeline (it was skipped) and apply config changes to staging first.

## 9. Classification
configuration - a production configuration change broke the rule format the unchanged code expects; code hardening is the follow-up.
