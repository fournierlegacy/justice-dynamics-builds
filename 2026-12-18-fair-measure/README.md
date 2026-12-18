# Fair Measure — Discount Audit, Holiday Promo & Delivery-Test Builder
*Anvil daily build · 2026-12-18 · named for Proverbs 11:1 ("A false balance is abomination to the LORD: but a just weight is his delight") and the Justice Dynamics Scale of the Soul: every offer is weighed honestly, priced cleanly in CAD, bounded in America/Toronto time, and never advertised before it is actually live.*

## Why
With 7 days left until Christmas, an Admin API audit of **Justice Dynamics (justicedynamics.ca)** found:
1. **0 active and 0 scheduled discounts.** The only discount in the store is an expired Black Friday code (`BFCM30`, ended Dec 2, 2026).
2. **Yesterday's Good Tidings build** flagged that all 5 live digital products still state download delivery has not been verified — so Tyrael needs a single-use 100% owner test code to run one real checkout and confirm the download email and link.
3. Shoppers landing on the Three Gifts collection or Good Tidings gift page currently have no holiday promo code or multi-kit bundle incentive.

## What it does
- `fair_measure.py` reads a snapshot of the store's discounts and active products, audits discount hygiene (expired codes, stacking flags, timezone windows), separates the **5 eligible digital kits** (CA$39–CA$99, CA$325.00 combined) from the **CA$250 One-Workflow Diagnostic service** (excluded by default so consulting time isn't accidentally discounted), and generates:
  - `reports/fair-measure-2026-12-18.md` — full audit and CAD bundle scenarios
  - `reports/fair-measure-pricing-2026-12-18.csv` — per-product CAD discount table
  - **Three schema-checked Admin GraphQL mutation payloads** (using current `context: { all: "ALL" }` and non-stacking `combinesWith: false`, verified against the live store's Admin schema):
    1. `reports/payload-delivery-test-code.json` — `ANVIL-DELIVERY-TEST` (100% off, 1 use, 48h window, digital kits only)
    2. `reports/payload-christmas-code.json` — `FAIRMEASURE20` (20% off digital kits, once per customer, Dec 19 00:00 EST → Jan 1 23:59 EST)
    3. `reports/payload-builders-bundle-auto.json` — Automatic 15% off 2+ digital kits (Dec 19 00:00 EST → Jan 1 23:59 EST)
- `theme/sections/fair-measure-promo-bar.liquid` — drop-in Shopify theme section with click-to-copy code button and an explicit **"Discount is active in Shopify Admin"** checkbox (default `false`) so the storefront never advertises an inactive offer.

## Store changes made today
**None.** Shopify discounts have no `DRAFT` status (creating one with `startsAt` activates or auto-schedules it automatically), so zero store mutations were executed without Tyrael's approval.

## Run it
```bash
python3 fair_measure.py --snapshot data/fair-measure-snapshot.json --reports-dir reports --date 2026-12-18
```
