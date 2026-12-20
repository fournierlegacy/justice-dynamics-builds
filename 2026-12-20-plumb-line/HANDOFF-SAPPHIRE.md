# HANDOFF → Sapphire: The Plumb Line Comparison Matrix & SKU Backfill (2026-12-20)
**Status: HOLD. Do not send or execute until Tyrael approves in chat.**
Store: **Justice Dynamics (justicedynamics.ca, uma1df-10)** · Currency: CAD · Timezone: America/Toronto (UTC-05:00).

## Scope (only after Tyrael approves)
1. **Install comparison section into an unpublished preview theme**:
   - Confirm target unpublished theme with Tyrael (never upload directly to the live theme `gid://shopify/OnlineStoreTheme/161179336759`).
   - Upload `theme/sections/plumb-line-comparison.liquid` as `sections/plumb-line-comparison.liquid`.
   - In Theme Editor, add 6 `Offering row` blocks linked to the 6 active products:
     - `justice-dynamics-fiction-to-fact-workbook` (CA$39 · Digital Kit)
     - `justice-dynamics-project-launch-kit` (CA$49 · Digital Kit)
     - `justice-origins-creator-add-on` (CA$59 · Digital Kit)
     - `justice-dynamics-ai-command-pack` (CA$79 · Digital Kit)
     - `justice-dynamics-future-engine-v1` (CA$99 · Digital Kit)
     - `justice-dynamics-workflow-diagnostic-one-workflow` (CA$250 · Human Service)
2. **Optional SKU backfill (only if Tyrael approves the 4 SKUs)**:
   - Execute the 4 schema-verified `productVariantsBulkUpdate` operations in `reports/sku-patch-payloads-2026-12-20.json` on **Justice Dynamics (`justicedynamics.ca`)**:
     - `justice-dynamics-ai-command-pack` → `JD-ACP-21`
     - `justice-dynamics-fiction-to-fact-workbook` → `JD-FFW-21`
     - `justice-origins-creator-add-on` → `JD-JOC-22`
     - `justice-dynamics-future-engine-v1` → `JD-FE-12`

## Verification checklist
- Preview `plumb-line-comparison.liquid` on desktop and mobile in the unpublished theme preview link.
- Confirm category filter pills (All / Digital Kits / Human Services) and CAD price sort toggle work without console errors.
- Confirm live CAD prices and product links resolve for all 6 active offerings.
- Confirm zero changes were made to the live theme or any product's published status.
