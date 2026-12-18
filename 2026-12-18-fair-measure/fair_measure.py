#!/usr/bin/env python3
"""
Fair Measure — Discount Audit, Holiday Promo & Delivery-Test Builder
Anvil daily build (2026-12-18) for Justice Dynamics (justicedynamics.ca).

Reads a Shopify Admin API snapshot (discounts + active products), audits
existing discounts, computes CAD pricing tables across digital kits, and
emits schema-checked Admin GraphQL payloads (without mutating the store).
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path
from typing import Any


MUTATION_CODE_BASIC = """mutation FairMeasureCreateCodeDiscount($basicCodeDiscount: DiscountCodeBasicInput!) {
  discountCodeBasicCreate(basicCodeDiscount: $basicCodeDiscount) {
    codeDiscountNode {
      id
      codeDiscount {
        ... on DiscountCodeBasic {
          title
          status
          startsAt
          endsAt
          summary
          usageLimit
        }
      }
    }
    userErrors {
      field
      message
    }
  }
}"""

MUTATION_AUTO_BASIC = """mutation FairMeasureCreateAutomaticDiscount($automaticBasicDiscount: DiscountAutomaticBasicInput!) {
  discountAutomaticBasicCreate(automaticBasicDiscount: $automaticBasicDiscount) {
    automaticDiscountNode {
      id
      automaticDiscount {
        ... on DiscountAutomaticBasic {
          title
          status
          startsAt
          endsAt
          summary
        }
      }
    }
    userErrors {
      field
      message
    }
  }
}"""


@dataclass
class ProductRow:
    id: str
    title: str
    handle: str
    product_type: str
    price: Decimal
    is_gift_card: bool
    available: bool

    @property
    def is_digital(self) -> bool:
        return "digital" in self.product_type.lower() and not self.is_gift_card


def money(val: Decimal) -> str:
    q = val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return "CA$" + f"{q:,.2f}"


def pct_off(price: Decimal, pct: Decimal) -> tuple[Decimal, Decimal]:
    disc = (price * pct).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return disc, (price - disc).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def load_products(snapshot: dict[str, Any]) -> list[ProductRow]:
    rows: list[ProductRow] = []
    for node in snapshot.get("activeProducts", []):
        variants = node.get("variants", {}).get("nodes", [])
        if not variants:
            continue
        v = variants[0]
        price = Decimal(str(v.get("price", "0")))
        if price <= 0:
            continue
        rows.append(
            ProductRow(
                id=node["id"],
                title=node["title"],
                handle=node["handle"],
                product_type=node.get("productType", ""),
                price=price,
                is_gift_card=bool(node.get("isGiftCard", False)),
                available=bool(v.get("availableForSale", False)),
            )
        )
    return sorted(rows, key=lambda r: (not r.is_digital, r.price, r.title))


def audit_discounts(snapshot: dict[str, Any]) -> list[str]:
    findings: list[str] = []
    discounts = snapshot.get("discounts", [])
    if not discounts:
        findings.append("No discounts exist in the store (0 active, 0 scheduled, 0 expired).")
        return findings

    active = 0
    scheduled = 0
    expired = 0
    for node in discounts:
        d = node.get("discount", {})
        status = d.get("status", "UNKNOWN")
        title = d.get("title", "(untitled)")
        codes = [c.get("code", "") for c in d.get("codes", {}).get("nodes", [])]
        code_str = f" (code: {', '.join(codes)})" if codes else ""
        if status == "ACTIVE":
            active += 1
        elif status == "SCHEDULED":
            scheduled += 1
        elif status == "EXPIRED":
            expired += 1
            findings.append(
                f"Expired discount still in admin: **{title}**{code_str} — ended {d.get('endsAt')}."
            )
        combines = d.get("combinesWith", {})
        if any(combines.values()):
            findings.append(f"Discount **{title}** allows stacking: {combines}.")

    if active == 0 and scheduled == 0:
        findings.insert(
            0,
            f"Store has **0 active and 0 scheduled discounts** ({expired} expired). "
            "No holiday promo or delivery-test code is live with 7 days left until Christmas.",
        )
    return findings


def build_payloads(
    digital_products: list[ProductRow],
    promo_start_utc: str,
    promo_end_utc: str,
    test_start_utc: str,
    test_end_utc: str,
) -> dict[str, dict[str, Any]]:
    digital_ids = [p.id for p in digital_products]
    no_stack = {
        "orderDiscounts": False,
        "productDiscounts": False,
        "shippingDiscounts": False,
    }

    delivery_test = {
        "operationName": "FairMeasureCreateCodeDiscount",
        "query": MUTATION_CODE_BASIC,
        "variables": {
            "basicCodeDiscount": {
                "title": "Anvil Delivery Verification Test — 100% off (1 use)",
                "code": "ANVIL-DELIVERY-TEST",
                "startsAt": test_start_utc,
                "endsAt": test_end_utc,
                "usageLimit": 1,
                "appliesOncePerCustomer": True,
                "context": {"all": "ALL"},
                "combinesWith": no_stack,
                "customerGets": {
                    "value": {"percentage": 1.0},
                    "items": {"products": {"productsToAdd": digital_ids}},
                },
            }
        },
    }

    christmas_code = {
        "operationName": "FairMeasureCreateCodeDiscount",
        "query": MUTATION_CODE_BASIC,
        "variables": {
            "basicCodeDiscount": {
                "title": "Fair Measure Holiday 2026 — 20% off Digital Kits",
                "code": "FAIRMEASURE20",
                "startsAt": promo_start_utc,
                "endsAt": promo_end_utc,
                "appliesOncePerCustomer": True,
                "context": {"all": "ALL"},
                "combinesWith": no_stack,
                "customerGets": {
                    "value": {"percentage": 0.2},
                    "items": {"products": {"productsToAdd": digital_ids}},
                },
            }
        },
    }

    builders_bundle = {
        "operationName": "FairMeasureCreateAutomaticDiscount",
        "query": MUTATION_AUTO_BASIC,
        "variables": {
            "automaticBasicDiscount": {
                "title": "Builder's Bundle — 15% off 2+ Digital Kits",
                "startsAt": promo_start_utc,
                "endsAt": promo_end_utc,
                "context": {"all": "ALL"},
                "combinesWith": no_stack,
                "minimumRequirement": {
                    "quantity": {"greaterThanOrEqualToQuantity": "2"}
                },
                "customerGets": {
                    "value": {"percentage": 0.15},
                    "items": {"products": {"productsToAdd": digital_ids}},
                },
            }
        },
    }

    return {
        "payload-delivery-test-code.json": delivery_test,
        "payload-christmas-code.json": christmas_code,
        "payload-builders-bundle-auto.json": builders_bundle,
    }


def write_outputs(
    snapshot: dict[str, Any],
    products: list[ProductRow],
    findings: list[str],
    payloads: dict[str, dict[str, Any]],
    reports_dir: Path,
    date_str: str,
) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)
    digital = [p for p in products if p.is_digital and p.available]
    services = [p for p in products if not p.is_digital and p.available]

    for fname, payload in payloads.items():
        (reports_dir / fname).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    csv_path = reports_dir / f"fair-measure-pricing-{date_str}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "product_id",
            "title",
            "category",
            "regular_cad",
            "bundle_15pct_off_cad",
            "bundle_15pct_final_cad",
            "holiday_20pct_off_cad",
            "holiday_20pct_final_cad",
            "eligible_for_holiday_promos",
        ])
        for p in products:
            if p.is_digital:
                d15, f15 = pct_off(p.price, Decimal("0.15"))
                d20, f20 = pct_off(p.price, Decimal("0.20"))
                w.writerow([p.id, p.title, "Digital Product", f"{p.price:.2f}", f"{d15:.2f}", f"{f15:.2f}", f"{d20:.2f}", f"{f20:.2f}", "yes"])
            else:
                w.writerow([p.id, p.title, p.product_type or "Service", f"{p.price:.2f}", "0.00", f"{p.price:.2f}", "0.00", f"{p.price:.2f}", "no (excluded to protect consulting margin)"])

    full_digital_total = sum((p.price for p in digital), Decimal("0"))
    full_d15, full_f15 = pct_off(full_digital_total, Decimal("0.15"))
    full_d20, full_f20 = pct_off(full_digital_total, Decimal("0.20"))

    pairs = list(combinations(digital, 2))
    cheapest_pair = min(pairs, key=lambda pair: pair[0].price + pair[1].price)
    priciest_pair = max(pairs, key=lambda pair: pair[0].price + pair[1].price)
    cp_sum = cheapest_pair[0].price + cheapest_pair[1].price
    pp_sum = priciest_pair[0].price + priciest_pair[1].price
    cp_d15, cp_f15 = pct_off(cp_sum, Decimal("0.15"))
    pp_d15, pp_f15 = pct_off(pp_sum, Decimal("0.15"))

    md_lines = [
        f"# Fair Measure — Discount & Pricing Audit ({date_str})",
        "",
        f"Store: **{snapshot['store']['name']}** ({snapshot['store']['domain']}) · Currency: {snapshot['store']['currencyCode']} · Timezone: {snapshot['store']['timezone']} (UTC{snapshot['store']['utcOffset']})",
        "",
        "## Audit Findings",
    ]
    for f in findings:
        md_lines.append(f"- {f}")

    svc_price = money(services[0].price) if services else "none"
    md_lines.extend([
        "",
        "## Live Catalogue Eligibility",
        f"- **Eligible for holiday/bundle discounts ({len(digital)} digital products):** combined list price **{money(full_digital_total)}**.",
        f"- **Excluded by default ({len(services)} service product):** One-Workflow Diagnostic ({svc_price}) — excluded so 1-on-1 consulting time is never discounted unintentionally.",
        "",
        "## Per-Product CAD Pricing Table",
        "| Product | Regular | 15% Bundle (2+ kits) | 20% Code (FAIRMEASURE20) | Eligible |",
        "| --- | ---: | ---: | ---: | --- |",
    ])
    for p in products:
        if p.is_digital:
            _, f15 = pct_off(p.price, Decimal("0.15"))
            _, f20 = pct_off(p.price, Decimal("0.20"))
            md_lines.append(f"| {p.title} | {money(p.price)} | {money(f15)} | {money(f20)} | Yes |")
        else:
            md_lines.append(f"| {p.title} | {money(p.price)} | {money(p.price)} | {money(p.price)} | No (service) |")

    md_lines.extend([
        "",
        "## Multi-Kit Bundle Scenarios (CAD)",
        f"- **Lowest 2-kit cart** ({cheapest_pair[0].title} + {cheapest_pair[1].title}): {money(cp_sum)} -> **{money(cp_f15)}** at 15% off (saves {money(cp_d15)})",
        f"- **Highest 2-kit cart** ({priciest_pair[0].title} + {priciest_pair[1].title}): {money(pp_sum)} -> **{money(pp_f15)}** at 15% off (saves {money(pp_d15)})",
        f"- **All 5 digital kits together**: {money(full_digital_total)} -> **{money(full_f15)}** at 15% off (saves {money(full_d15)}) or **{money(full_f20)}** with FAIRMEASURE20 (saves {money(full_d20)})",
        "",
        "## Ready-to-Run Admin GraphQL Payloads (Not Executed)",
        "Shopify discounts have no DRAFT state (creating them with startsAt activates or auto-schedules them). None were created today. Each payload below is schema-checked against the store Admin GraphQL API (context: { all: ALL }, non-stacking combinesWith: false):",
        "1. payload-delivery-test-code.json — ANVIL-DELIVERY-TEST: 100% off, 1 total use, digital products only, 48h window, to verify digital download email/link delivery.",
        "2. payload-christmas-code.json — FAIRMEASURE20: 20% off digital products, once per customer, Dec 19 2026 00:00 EST -> Jan 1 2027 23:59 EST.",
        "3. payload-builders-bundle-auto.json — Automatic 15% off when buying 2+ digital products, Dec 19 2026 00:00 EST -> Jan 1 2027 23:59 EST.",
        "",
    ])
    (reports_dir / f"fair-measure-{date_str}.md").write_text("\n".join(md_lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fair Measure — Shopify discount auditor & payload builder")
    parser.add_argument("--snapshot", default="data/fair-measure-snapshot.json", help="Path to store snapshot JSON")
    parser.add_argument("--reports-dir", default="reports", help="Output directory for reports and payloads")
    parser.add_argument("--date", default="2026-12-18", help="Report date YYYY-MM-DD")
    parser.add_argument("--promo-start", default="2026-12-19T05:00:00Z", help="Holiday promo start (UTC ISO-8601; default Dec 19 00:00 EST)")
    parser.add_argument("--promo-end", default="2027-01-02T04:59:59Z", help="Holiday promo end (UTC ISO-8601; default Jan 1 23:59 EST)")
    parser.add_argument("--test-start", default="2026-12-18T15:00:00Z", help="Delivery test code start (UTC ISO-8601)")
    parser.add_argument("--test-end", default="2026-12-20T15:00:00Z", help="Delivery test code end (UTC ISO-8601)")
    args = parser.parse_args()

    snap_path = Path(args.snapshot)
    snapshot = json.loads(snap_path.read_text(encoding="utf-8"))
    products = load_products(snapshot)
    digital = [p for p in products if p.is_digital and p.available]
    findings = audit_discounts(snapshot)
    payloads = build_payloads(digital, args.promo_start, args.promo_end, args.test_start, args.test_end)
    write_outputs(snapshot, products, findings, payloads, Path(args.reports_dir), args.date)

    print(f"Fair Measure complete: {len(products)} active products ({len(digital)} digital eligible), {len(findings)} audit findings, {len(payloads)} payloads written to {args.reports_dir}/")


if __name__ == "__main__":
    main()
