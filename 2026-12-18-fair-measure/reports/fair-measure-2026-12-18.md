# Fair Measure — Discount & Pricing Audit (2026-12-18)

Store: **Justice Dynamics** (justicedynamics.ca) · Currency: CAD · Timezone: America/Toronto (UTC-05:00)

## Audit Findings
- Store has **0 active and 0 scheduled discounts** (1 expired). No holiday promo or delivery-test code is live with 7 days left until Christmas.
- Expired discount still in admin: **Black Friday Cyber Monday 2026 — 30% off everything** (code: BFCM30) — ended 2026-12-02T04:59:00Z.

## Live Catalogue Eligibility
- **Eligible for holiday/bundle discounts (5 digital products):** combined list price **CA$325.00**.
- **Excluded by default (1 service product):** One-Workflow Diagnostic (CA$250.00) — excluded so 1-on-1 consulting time is never discounted unintentionally.

## Per-Product CAD Pricing Table
| Product | Regular | 15% Bundle (2+ kits) | 20% Code (FAIRMEASURE20) | Eligible |
| --- | ---: | ---: | ---: | --- |
| Justice Dynamics Fiction-to-Fact Workbook v2.1 | CA$39.00 | CA$33.15 | CA$31.20 | Yes |
| Justice Dynamics Project Launch Kit — Workbook Edition v2.0.1 | CA$49.00 | CA$41.65 | CA$39.20 | Yes |
| Justice Origins Creator Add-On v2.2 | CA$59.00 | CA$50.15 | CA$47.20 | Yes |
| Justice Dynamics AI Command Pack v2.1 | CA$79.00 | CA$67.15 | CA$63.20 | Yes |
| Justice Dynamics Future Engine v1.2 — Local Research Prototype | CA$99.00 | CA$84.15 | CA$79.20 | Yes |
| One-Workflow Diagnostic: CA$250 Business Process Review | CA$250.00 | CA$250.00 | CA$250.00 | No (service) |

## Multi-Kit Bundle Scenarios (CAD)
- **Lowest 2-kit cart** (Justice Dynamics Fiction-to-Fact Workbook v2.1 + Justice Dynamics Project Launch Kit — Workbook Edition v2.0.1): CA$88.00 -> **CA$74.80** at 15% off (saves CA$13.20)
- **Highest 2-kit cart** (Justice Dynamics AI Command Pack v2.1 + Justice Dynamics Future Engine v1.2 — Local Research Prototype): CA$178.00 -> **CA$151.30** at 15% off (saves CA$26.70)
- **All 5 digital kits together**: CA$325.00 -> **CA$276.25** at 15% off (saves CA$48.75) or **CA$260.00** with FAIRMEASURE20 (saves CA$65.00)

## Ready-to-Run Admin GraphQL Payloads (Not Executed)
Shopify discounts have no DRAFT state (creating them with startsAt activates or auto-schedules them). None were created today. Each payload below is schema-checked against the store Admin GraphQL API (context: { all: ALL }, non-stacking combinesWith: false):
1. payload-delivery-test-code.json — ANVIL-DELIVERY-TEST: 100% off, 1 total use, digital products only, 48h window, to verify digital download email/link delivery.
2. payload-christmas-code.json — FAIRMEASURE20: 20% off digital products, once per customer, Dec 19 2026 00:00 EST -> Jan 1 2027 23:59 EST.
3. payload-builders-bundle-auto.json — Automatic 15% off when buying 2+ digital products, Dec 19 2026 00:00 EST -> Jan 1 2027 23:59 EST.
