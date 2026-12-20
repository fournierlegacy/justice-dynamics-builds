# The Plumb Line — Live Offering Comparison Matrix & Spec Readiness Tool
*Anvil daily build · 2026-12-20 · named for Amos 7:7–8 ("Behold, the Lord stood upon a wall made by a plumbline") and the Justice Dynamics Prime Chamber (#1 Dr. Grey — Verification & Evidence): measure every live offering against the exact same straight vertical standard.*

## Why
A read-only Admin API audit of **Justice Dynamics (`justicedynamics.ca`, `uma1df-10`)** on 2026-12-20 found:
1. **4 of the 6 active products have no SKU** (`AI Command Pack`, `Fiction-to-Fact Workbook`, `Justice Origins Creator Add-On`, `Future Engine v1.2`). Only `Project Launch Kit` (`JD-PLK-13`) and `One-Workflow Diagnostic` (`JD-WD-ONE-250`) carry SKUs.
2. **4 of the 5 active digital kits are missing structured `shopify.*` spec metafields** (`file-format-type`, `compatible-software-platform`, `software-features`, `template-type`) that `Project Launch Kit` already uses.
3. Shoppers comparing the 6 active offerings (CA$39 to CA$250) have no side-by-side comparison table showing live CAD pricing, format/edition, honest delivery status, time to value, and SKU in one view.

## What it does
- `theme/sections/plumb-line-comparison.liquid` — drop-in Shopify OS 2.0 theme section:
  - Native Shopify `product` resource blocks in `{% schema %}` so live CAD prices, titles, URLs, and variant SKUs pull straight from Shopify.
  - Interactive category filter pills (All Offerings / Digital Kits / Human Services) and CAD price sort (Low → High / High → Low), zero external JS/CSS dependencies, WCAG `aria-pressed` & `aria-live="polite"`, responsive desktop table / mobile stacked cards.
  - Optional JSON-LD `ItemList` structured data toggle.
  - Transparent delivery-status badges so unverified digital downloads are never misrepresented as instant checkout delivery.
- `plumb_line.py` — zero-dependency Python 3 readiness auditor & report generator:
  - Reads `data/plumb-line-snapshot.json` (captured read-only from Admin GraphQL).
  - Writes `reports/plumb-line-2026-12-20.md`, `reports/plumb-line-matrix-2026-12-20.csv`, standalone browser preview `reports/plumb-line-preview-2026-12-20.html`, and draft-only schema-verified `productVariantsBulkUpdate` SKU patch payloads in `reports/sku-patch-payloads-2026-12-20.json`.
- `HANDOFF-SAPPHIRE.md` — execution handoff held until Tyrael approves in chat.

## Usage
```bash
python3 plumb_line.py --snapshot data/plumb-line-snapshot.json --out-dir reports --date 2026-12-20
```

## Store Safety & Approvals Needed
- **Zero live store changes were made.** No theme files were uploaded, no products were edited, and no SKUs were written.
- **Needs Tyrael's explicit approval in chat before going live:**
  1. Which **unpublished** preview theme should receive `theme/sections/plumb-line-comparison.liquid` (never the live theme without approval).
  2. Whether to execute the 4 draft `productVariantsBulkUpdate` SKU patches (`JD-ACP-21`, `JD-FFW-21`, `JD-JOC-22`, `JD-FE-12`) on **Justice Dynamics (`justicedynamics.ca`)**.
  3. Whether to release `HANDOFF-SAPPHIRE.md` to Sapphire for execution.
