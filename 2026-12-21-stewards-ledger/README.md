# The Steward's Ledger — Workflow Bottleneck Calculator & Service Readiness Tool
*Anvil daily build · 2026-12-21 · named for Luke 14:28 ("count the cost"), Philippians 4:8 ("whatever is true"), and the Justice Dynamics Commerce Chamber / Fournier Legacy principle of honest stewardship.*

## Why
A read-only Admin API audit of **Justice Dynamics (`justicedynamics.ca`, `uma1df-10.myshopify.com`)** on 2026-12-21 found:
1. **`One-Workflow Diagnostic` (`justice-dynamics-workflow-diagnostic-one-workflow`, CA$250 CAD, `JD-WD-ONE-250`)** is the store's primary active human-delivered business service, linked in both `main-menu` and `footer`, yet visitors have no way to estimate the real monthly/annual CAD cost of their bottleneck before booking.
2. **The #1 link in both `main-menu` and `footer` (`/products/justice-dynamics-website-clarity-snapshot`) currently points to a `DRAFT` product** (`gid://shopify/Product/15427561685047`), sending top-of-funnel visitors to a dead link.
3. **No `justice_dynamics.*` service metafield definitions exist** on `PRODUCT` for structured turnaround time or deliverable scope summaries.
4. A 7th active product (`global-currency-intake-portal-daily-build-dec-21-access-kit`, CA$497 CAD) is active today with an empty `productType` and no SKU.

## What it does
- `theme/sections/stewards-ledger-calculator.liquid` — drop-in Shopify OS 2.0 theme section:
  - Native Shopify `product` resource setting in `{% schema %}` so live CAD price and product URL pull straight from `One-Workflow Diagnostic`.
  - Three plain-language sliders (hours lost/week, team size, loaded hourly CAD rate) with live `aria-live="polite"` CAD readouts, conservative (25%) vs. realistic (50%) monthly recovery, and estimated diagnostic payback window.
  - Zero external JS/CSS dependencies, WCAG 2.1 accessible labels and keyboard controls, plus a collapsible **"How this estimate works (truth without illusion)"** `<details>` disclosure stating clearly that results are user-entered arithmetic estimates, not guaranteed savings.
- `stewards_ledger.py` — zero-dependency Python 3 readiness auditor & report generator:
  - Reads `data/stewards-ledger-snapshot.json` (captured read-only from Admin GraphQL).
  - Generates `reports/stewards-ledger-2026-12-21.md`, `reports/stewards-ledger-scenarios-2026-12-21.csv`, standalone browser preview `reports/stewards-ledger-preview-2026-12-21.html`, and draft-only schema-verified `metafieldDefinitionCreate` payloads in `reports/metafield-definitions-draft-2026-12-21.json`.
- `HANDOFF-SAPPHIRE.md` — execution handoff held until Tyrael approves in chat.

## Usage
```bash
python3 stewards_ledger.py --snapshot data/stewards-ledger-snapshot.json --out-dir reports --date 2026-12-21
```

## Store Safety & Approvals Needed
- **Zero live store changes were made.** No theme files were uploaded, no metafield definitions were created, and no menus or products were edited.
- **Needs Tyrael's explicit approval in chat before going live:**
  1. Which **unpublished** preview theme should receive `theme/sections/stewards-ledger-calculator.liquid` (never the live MAIN theme `161179336759` without approval).
  2. Whether to create the 2 draft `justice_dynamics.*` service metafield definitions (`diagnostic_turnaround`, `deliverable_summary`) on **Justice Dynamics (`justicedynamics.ca`)**.
  3. How to resolve the `DRAFT` #1 nav link (`/products/justice-dynamics-website-clarity-snapshot`) in `main-menu` and `footer`.
  4. Whether to release `HANDOFF-SAPPHIRE.md` to Sapphire for execution.
