# Builder's Compass — Interactive Guided Kit Finder (Shopify Section + Audit Tool)
*Anvil daily build · 2026-12-19 · named for the Justice Dynamics core principle ("be a builder, not a barbarian") and Philippians 4:8 ("whatever is true, whatever is noble, whatever is right"): point every visitor cleanly to the one live offering that actually fits their goal, work style, and CAD budget — with zero hype and zero dead links.*

## Why
A read-only Admin API check of **Justice Dynamics (justicedynamics.ca, uma1df-10)** on 2026-12-19 confirmed:
- The store currently has **6 active products**: 5 digital kits priced CA$39–CA$99 and 1 human-delivered service (`One-Workflow Diagnostic`, CA$250).
- First-time shoppers landing on the store have no guided way to choose between the 5 digital kits and the CA$250 diagnostic.
- All 5 digital kit descriptions still carry the honest notice that buyer download delivery has not yet been verified — so any storefront recommender should link to the product page by default and gate direct Add-to-Cart behind an explicit merchant toggle.

## What it does
- `theme/sections/builders-compass.liquid` — drop-in Shopify theme section with:
  - 3-step interactive quiz (Goal, Work Style, CAD Budget) with zero external JS/CSS dependencies and WCAG-friendly `aria-pressed` / `aria-live="polite"` markup.
  - Native Shopify `product` resource blocks in `{% schema %}` so Tyrael can link or swap live products directly in the Theme Editor without editing code, automatically pulling live CAD prices, URLs, and availability.
  - Built-in **"Enable direct Add to Cart"** guardrail checkbox (default `false`) so visitors go to the product page until digital download delivery is verified.
- `builders_compass.py` — reads `data/builders-compass-snapshot.json`, audits all 36 quiz combinations (4 goals × 3 work styles × 3 CAD budgets) against live active products, verifies 6/6 reachability and 0 draft/dead paths, and generates:
  - `reports/builders-compass-2026-12-19.md` — reachability & delivery-status audit
  - `reports/builders-compass-matrix-2026-12-19.csv` — all 36 quiz paths and winners
  - `reports/builders-compass-preview-2026-12-19.html` — standalone browser preview to test the quiz before installing it in a theme

## Store changes made today
**None.** Zero theme edits, zero products published, and zero store settings changed. Ready for preview-theme installation only after Tyrael approves.

## Run it
```bash
python3 builders_compass.py \
  --snapshot data/builders-compass-snapshot.json \
  --reports-dir reports \
  --date 2026-12-19
```
