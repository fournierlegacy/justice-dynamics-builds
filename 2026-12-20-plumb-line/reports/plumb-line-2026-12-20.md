# The Plumb Line — Live Offering Comparison & Spec Readiness Report

- **Store**: Justice Dynamics (`justicedynamics.ca`, `uma1df-10.myshopify.com`)
- **Captured**: `2026-12-20T10:15:00-05:00` (CAD)
- **Active offerings audited**: 6
- **Average Plumb Line readiness score**: 73%
- **Missing SKUs**: 4 of 6 active products
- **Missing structured `shopify.*` spec metafields**: 4 of 5 active digital kits

## Side-by-Side Offering Matrix (Sorted by CAD Price)

| Offering | Category | Price (CAD) | Current SKU | Proposed SKU | Spec Metafields | Readiness |
|---|---|---:|---|---|---|---:|
| [Justice Dynamics Fiction-to-Fact Workbook v2.1](https://justicedynamics.ca/products/justice-dynamics-fiction-to-fact-workbook) | Digital Kit | CA$39 | `NONE` | `JD-FFW-21` | Missing 4/4 | 60% |
| [Justice Dynamics Project Launch Kit — Workbook Edition v2.0.1](https://justicedynamics.ca/products/justice-dynamics-project-launch-kit) | Digital Kit | CA$49 | `JD-PLK-13` | `—` | Complete (4/4) | 100% |
| [Justice Origins Creator Add-On v2.2](https://justicedynamics.ca/products/justice-origins-creator-add-on) | Digital Kit | CA$59 | `NONE` | `JD-JOC-22` | Missing 4/4 | 60% |
| [Justice Dynamics AI Command Pack v2.1](https://justicedynamics.ca/products/justice-dynamics-ai-command-pack) | Digital Kit | CA$79 | `NONE` | `JD-ACP-21` | Missing 4/4 | 60% |
| [Justice Dynamics Future Engine v1.2 — Local Research Prototype](https://justicedynamics.ca/products/justice-dynamics-future-engine-v1) | Digital Kit | CA$99 | `NONE` | `JD-FE-12` | Missing 4/4 | 60% |
| [One-Workflow Diagnostic: CA$250 Business Process Review](https://justicedynamics.ca/products/justice-dynamics-workflow-diagnostic-one-workflow) | Human Service | CA$250 | `JD-WD-ONE-250` | `—` | N/A (Service) | 100% |

## Detailed Findings

- **Justice Dynamics Fiction-to-Fact Workbook v2.1** (`justice-dynamics-fiction-to-fact-workbook`): MISSING_SKU (proposed: JD-FFW-21); MISSING_SPEC_METAFIELDS (4: shopify.file-format-type, shopify.compatible-software-platform, shopify.software-features, shopify.template-type)
- **Justice Dynamics Project Launch Kit — Workbook Edition v2.0.1** (`justice-dynamics-project-launch-kit`): PASS — all 5 readiness checks met.
- **Justice Origins Creator Add-On v2.2** (`justice-origins-creator-add-on`): MISSING_SKU (proposed: JD-JOC-22); MISSING_SPEC_METAFIELDS (4: shopify.file-format-type, shopify.compatible-software-platform, shopify.software-features, shopify.template-type)
- **Justice Dynamics AI Command Pack v2.1** (`justice-dynamics-ai-command-pack`): MISSING_SKU (proposed: JD-ACP-21); MISSING_SPEC_METAFIELDS (4: shopify.file-format-type, shopify.compatible-software-platform, shopify.software-features, shopify.template-type)
- **Justice Dynamics Future Engine v1.2 — Local Research Prototype** (`justice-dynamics-future-engine-v1`): MISSING_SKU (proposed: JD-FE-12); MISSING_SPEC_METAFIELDS (4: shopify.file-format-type, shopify.compatible-software-platform, shopify.software-features, shopify.template-type)
- **One-Workflow Diagnostic: CA$250 Business Process Review** (`justice-dynamics-workflow-diagnostic-one-workflow`): PASS — all 5 readiness checks met.

## Honest Delivery Notice Check

All 6 active listings currently carry an informational preview / unverified-delivery notice. Accordingly, the `plumb-line-comparison.liquid` storefront section defaults to linking directly to each product page and displays a transparent delivery-status pill rather than claiming instant download.

## Draft Action Items (Require Tyrael's Explicit Approval)

1. Install `theme/sections/plumb-line-comparison.liquid` into an **unpublished** preview theme and wire the 6 active products via Theme Editor blocks.
2. Optionally execute the 4 draft `productVariantsBulkUpdate` payloads in `reports/sku-patch-payloads-2026-12-20.json` to backfill clean SKUs (`JD-ACP-21`, `JD-FFW-21`, `JD-JOC-22`, `JD-FE-12`).
3. Optionally populate the 4 standard `shopify.*` spec metafields on the remaining 4 digital kits to match `Project Launch Kit`.
