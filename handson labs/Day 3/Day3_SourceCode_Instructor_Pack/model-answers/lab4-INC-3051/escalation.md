# Escalation: inventory-service - stock reservation fails for Bengaluru PIN codes (56xxxx) - since 2026-03-23 19:00 IST

| Field | Value |
|---|---|
| Incident | INC-3051 |
| Severity | P2 |
| Raised by | (learner name), L2 Application Support |
| Escalated to | inventory-team, #team-inventory, pagerduty:inventory-primary |
| Raised at (IST) | 2026-03-24 11:40 |

## 1. Summary
Every order with a Bengaluru delivery PIN code (56xxxx) fails with HTTP 502 because inventory-service throws a
NullPointerException in ReservationService.reserve (ReservationService.java:19). WarehouseRouter, changed by INV-233
(commit 58b1db5, released in v2026.03.1 on 23 March 19:00 IST), has no entry for region KA and returns null.

## 2. Impact
- 11 of 37 order attempts failed between 11:10 and 11:25 IST (30 %); 26 orders with other PIN codes succeeded.
- 100 % of Bengaluru orders fail (PIN codes 560034, 560076, 560102 seen); 11 customer complaints so far.
- No workaround for customers in Bengaluru; other regions are not affected.

## 3. Timeline (IST)
| Time | Event | Source |
|---|---|---|
| 2026-03-23 19:00:00 | Release 2026.03.1 deployed (contains INV-233, 58b1db5) | git tag v2026.03.1 |
| 11:18:42.181 | orders-api receives POST /api/orders, pin=560034, req-5c1e9a | evidence/req-5c1e9a-timeline.txt |
| 11:18:42.377 | inventory-service: NullPointerException in ReservationService.reserve, returns 500 | evidence/inventory-service-npe.log |
| 11:18:42.407 | orders-api: UpstreamError (inventory-service responded 500), returns 502 | evidence/req-5c1e9a-timeline.txt |
| 11:18:42.411 | edge-gw: 502 to the customer | evidence/req-5c1e9a-timeline.txt |

## 4. Root Cause Evidence
Root-cause exception (request req-5c1e9a):
`java.lang.NullPointerException: Cannot invoke "com.retail.inventory.warehouse.Warehouse.code()" because "warehouse" is null`
at com.retail.inventory.reservation.ReservationService.reserve(ReservationService.java:19).
`warehouse` comes from `WarehouseRouter.warehouseFor(pin)`, which returns `BY_REGION.get(regionOf(pin))`. regionOf maps
"56" to "KA", but BY_REGION only contains MH, DL and TN, so get() returns null. Before INV-233 the router returned
BLR-1 for PIN codes starting with 56 (see evidence/INV-233.diff). Only 56xxxx PIN codes fail (evidence/failed-requests.txt).

## 5. Code Location
| Item | Value |
|---|---|
| Repository | retail-platform @ v2026.03.1 |
| File | services/inventory-service/src/main/java/com/retail/inventory/reservation/ReservationService.java |
| Class / module | com.retail.inventory.reservation.ReservationService (null produced by com.retail.inventory.warehouse.WarehouseRouter) |
| Method / function | reserve(List, String) - null returned by WarehouseRouter.warehouseFor(String), line 14 |
| Line | 19 |
| Introduced by | 58b1db5 - INV-233: table-driven warehouse routing by region - Kiran Shetty - 2026-03-20 |

## 6. Supporting Logs
Attached files (relative to this document):
- evidence/req-5c1e9a-timeline.txt - all entries of req-5c1e9a from edge-gw, orders-api, inventory-service (UTC)
- evidence/inventory-service-npe.log - full Java stack trace of the root cause
- evidence/failed-requests.txt - the 11 failed requests with their PIN codes (all 56xxxx)
- evidence/INV-233.diff - git show 58b1db5 (BLR-1 mapping removed, no KA entry added)

Key lines:
```
2026-03-24T11:18:42.377+05:30 ERROR 1 --- [inventory-service] [http-nio-8081-exec-6] c.r.platform.web.HttpServer : req=req-5c1e9a Request processing failed: POST /v1/reservations
Caused by: java.lang.NullPointerException: Cannot invoke "com.retail.inventory.warehouse.Warehouse.code()" because "warehouse" is null
	at com.retail.inventory.reservation.ReservationService.reserve(ReservationService.java:19)
2026-03-24T05:48:42.407Z ERROR [orders-api] req=req-5c1e9a POST /api/orders status=502 UpstreamError: inventory-service responded 500 for POST /v1/reservations
```

## 7. Checked and Ruled Out
- orders-api and @retail/node-common: only report the 500 from inventory-service (UpstreamError); no own exception.
- payment-service: never called for failing requests (no entries for req-5c1e9a); healthy for other orders.
- Infrastructure / configuration: other regions reserve stock normally on the same inventory-service instances.

## 8. Recommended Next Steps
1. Immediate (inventory-team): add "KA" -> BLR-1 (Bengaluru) to BY_REGION and redeploy, or roll back inventory-service to 3.1.0 (pre INV-233).
2. Fix (inventory-team): make warehouseFor fail clearly or fall back to a default warehouse for unknown regions instead of returning null.
3. Prevention (inventory-team): unit test covering every PIN prefix in regionOf; alert on 5xx rate per region (checkout-team / SRE).

## 9. Classification
code - a code change (INV-233) removed the Bengaluru mapping; configuration, environment and integrations are unchanged and healthy.
