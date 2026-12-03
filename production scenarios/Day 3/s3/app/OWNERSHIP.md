# Microservice Ownership Matrix

| Service | Owning team | Lead contact | On-call rotation |
|---|---|---|---|
| `api-gateway` | Edge & Traffic Routing Team | edge-team@retailcorp.internal | edge-oncall |
| `order-service` | Checkout & Core Commerce Team | checkout-team@retailcorp.internal | checkout-oncall |
| `billing-ledger-service` | Financial Ledger & Settlement Guild | fintech-billing@retailcorp.internal | ledger-oncall |
| `fraud-service` | Risk & Trust Engineering | risk-eng@retailcorp.internal | risk-oncall |

Escalation rule: page the on-call of the service that logged the FIRST error in the trace, and CC the callers.
