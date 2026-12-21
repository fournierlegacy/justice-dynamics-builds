# HANDOFF → Sapphire: The Steward's Ledger Calculator & Service Metadata (2026-12-21)
**Status: HOLD. Do not send or execute until Tyrael approves in chat.**
Store: **Justice Dynamics (justicedynamics.ca, uma1df-10.myshopify.com)** · Currency: CAD · Timezone: America/Toronto (UTC-05:00).

## Scope (only after Tyrael approves)
1. **Install calculator section into an unpublished preview theme**:
   - Confirm target unpublished theme with Tyrael (never upload directly to the live MAIN theme `gid://shopify/OnlineStoreTheme/161179336759`).
   - Upload `theme/sections/stewards-ledger-calculator.liquid` as `sections/stewards-ledger-calculator.liquid`.
   - In Theme Editor, add **Steward's Ledger Calculator** to the `One-Workflow Diagnostic` product template and/or `/pages/services` template, and bind the `Diagnostic product` setting to `justice-dynamics-workflow-diagnostic-one-workflow` (CA$250 CAD).
2. **Optional service metafield definitions (only if Tyrael approves)**:
   - Execute the 2 schema-verified `metafieldDefinitionCreate` operations in `reports/metafield-definitions-draft-2026-12-21.json` on **Justice Dynamics (`justicedynamics.ca`)**:
     - `justice_dynamics.diagnostic_turnaround` (`single_line_text_field`, pinned on `PRODUCT`)
     - `justice_dynamics.deliverable_summary` (`multi_line_text_field`, pinned on `PRODUCT`)
3. **Optional navigation fix (only if Tyrael approves)**:
   - Decide whether to publish `justice-dynamics-website-clarity-snapshot` (`gid://shopify/Product/15427561685047`, currently `DRAFT`) or repoint the #1 link in `main-menu` and `footer` to an active offering.

## Verification checklist for Sapphire
- Confirm sliders update CAD numbers smoothly with keyboard and pointer input on desktop and mobile.
- Confirm the live price on the CTA pulls dynamically from `One-Workflow Diagnostic` (`CA$250.00`).
- Confirm zero changes were made to the live MAIN theme without explicit approval.
