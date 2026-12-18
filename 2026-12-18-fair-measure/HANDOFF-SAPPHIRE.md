# HANDOFF → Sapphire: Fair Measure Discounts & Promo Bar (2026-12-18)
**Status: HOLD. Do not send or execute until Tyrael approves in chat.**
Store: **Justice Dynamics (justicedynamics.ca, uma1df-10)** · Currency: CAD · Timezone: America/Toronto (UTC-05:00).

## Decisions needed from Tyrael before execution
1. **Delivery test code (`ANVIL-DELIVERY-TEST`)**: Approve running `reports/payload-delivery-test-code.json` via `discountCodeBasicCreate` so Tyrael can place 1 test order for a digital kit and confirm download email/link delivery (unblocks Good Tidings' `--delivery-verified` copy).
2. **Holiday promo choice (pick one, both, or neither — they are configured non-stacking)**:
   - `reports/payload-christmas-code.json` — Code `FAIRMEASURE20` (20% off the 5 digital kits, Dec 19 00:00 EST → Jan 1 23:59 EST).
   - `reports/payload-builders-bundle-auto.json` — Automatic 15% off when buying 2+ digital kits (Dec 19 00:00 EST → Jan 1 23:59 EST).
   - Confirm whether the CA$250 One-Workflow Diagnostic should stay excluded (recommended).
3. **Storefront promo bar (optional)**: Approve adding `theme/sections/fair-measure-promo-bar.liquid` to an **unpublished** preview theme first (never directly to the live MAIN theme) and confirm whether to keep `discount_is_live: false` until the chosen discount is active.
4. **Cleanup (optional)**: Confirm whether to delete the expired `BFCM30` discount (`gid://shopify/DiscountCodeNode/1618025775159`) from Admin.

## Execution order after approval
1. Refresh `startsAt` / `endsAt` if approval occurs after 2026-12-19T05:00:00Z.
2. Execute only the approved GraphQL mutation payload(s) against `justicedynamics.ca` and confirm `userErrors: []`.
3. Verify the created discount(s) in Shopify Admin (exact CAD scope, product list, non-stacking flags, EST dates).
4. If approved, upload `fair-measure-promo-bar.liquid` to an unpublished theme for Tyrael's preview before any theme publish.

Privacy and safety: discount rules and unpublished theme section only. Never modify live theme, product prices, customer data, or payment settings.
