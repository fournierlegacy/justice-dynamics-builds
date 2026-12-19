# Builder's Compass — Audit & Decision-Tree Report (2026-12-19)

- **Store:** Justice Dynamics (justicedynamics.ca, `uma1df-10.myshopify.com`)
- **Currency / Timezone:** CAD / America/Toronto
- **Snapshot captured:** 2026-12-19T10:10:00-05:00
- **Active products verified:** 6
- **Quiz combinations tested:** 36 (4 goals x 3 formats x 3 budgets)

## Integrity Checks (Truth Without Illusion)
- Missing/inactive handles referenced by quiz: **0** (none)
- Unmapped active store products: **0** (none)
- Reachable active products as #1 recommendation: **6 / 6**
- Dead-end or draft paths: **0**

## Live Product Reachability & Delivery Status
| Product | Price (CAD) | Paths Won (of 36) | Delivery Verified? |
| --- | ---: | ---: | --- |
| [Justice Dynamics Fiction-to-Fact Workbook v2.1](https://justicedynamics.ca/products/justice-dynamics-fiction-to-fact-workbook) | CA$39.00 | 7 | No (notice in description) |
| [Justice Dynamics Project Launch Kit — Workbook Edition v2.0.1](https://justicedynamics.ca/products/justice-dynamics-project-launch-kit) | CA$49.00 | 9 | No (notice in description) |
| [Justice Origins Creator Add-On v2.2](https://justicedynamics.ca/products/justice-origins-creator-add-on) | CA$59.00 | 4 | No (notice in description) |
| [Justice Dynamics AI Command Pack v2.1](https://justicedynamics.ca/products/justice-dynamics-ai-command-pack) | CA$79.00 | 5 | No (notice in description) |
| [Justice Dynamics Future Engine v1.2 — Local Research Prototype](https://justicedynamics.ca/products/justice-dynamics-future-engine-v1) | CA$99.00 | 5 | No (notice in description) |
| [One-Workflow Diagnostic: CA$250 Business Process Review](https://justicedynamics.ca/products/justice-dynamics-workflow-diagnostic-one-workflow) | CA$250.00 | 6 | Service (human-delivered) |

## Storefront Safety Guardrail
- In `theme/sections/builders-compass.liquid`, direct **Add to Cart** is gated behind `section.settings.show_add_to_cart` (default: `false`).
- Until digital download delivery is verified with a test order, shoppers are routed to the live product page (`Explore This Offering`) rather than straight into checkout.
