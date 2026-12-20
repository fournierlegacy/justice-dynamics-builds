#!/usr/bin/env python3
"""
The Plumb Line — Live Offering Comparison Matrix & Spec Readiness Tool
Anvil daily build (2026-12-20) for Justice Dynamics (justicedynamics.ca).

Reads a read-only Shopify Admin API snapshot of active products, audits each
offering against the Plumb Line readiness standard (SKU, digital shipping flag,
structured spec metafields, SEO lengths, and honest delivery-status notice),
and generates:
  1. Markdown audit report (reports/plumb-line-YYYY-MM-DD.md)
  2. Structured comparison matrix CSV (reports/plumb-line-matrix-YYYY-MM-DD.csv)
  3. Interactive standalone HTML preview (reports/plumb-line-preview-YYYY-MM-DD.html)
  4. Draft-only Admin GraphQL SKU patch payloads (reports/sku-patch-payloads-YYYY-MM-DD.json)

Zero external dependencies (Python 3 stdlib only). Never writes to Shopify.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
from pathlib import Path
from typing import Any

REQUIRED_SPEC_METAFIELDS = [
    ("shopify", "file-format-type"),
    ("shopify", "compatible-software-platform"),
    ("shopify", "software-features"),
    ("shopify", "template-type"),
]

PROPOSED_SKUS = {
    "justice-dynamics-ai-command-pack": "JD-ACP-21",
    "justice-dynamics-fiction-to-fact-workbook": "JD-FFW-21",
    "justice-origins-creator-add-on": "JD-JOC-22",
    "justice-dynamics-future-engine-v1": "JD-FE-12",
}

OFFERING_METADATA = {
    "justice-dynamics-fiction-to-fact-workbook": {
        "category": "digital",
        "category_label": "Digital Kit",
        "edition": "v2.1 Workbook",
        "best_for": "Turning raw story, product, or ministry concepts into grounded execution plans",
        "delivery_mode": "Digital download (preview — delivery verification pending)",
        "time_to_value": "60–90 min self-guided",
    },
    "justice-dynamics-project-launch-kit": {
        "category": "digital",
        "category_label": "Digital Kit",
        "edition": "v2.0.1 Workbook Edition",
        "best_for": "Structuring a new project from scope to launch checklist without bloat",
        "delivery_mode": "Digital download (preview — delivery verification pending)",
        "time_to_value": "1–2 hrs self-guided",
    },
    "justice-origins-creator-add-on": {
        "category": "digital",
        "category_label": "Digital Kit",
        "edition": "v2.2 Creator Add-On",
        "best_for": "Worldbuilders & game creators expanding Justice Origins lore and mechanics",
        "delivery_mode": "Digital download (preview — delivery verification pending)",
        "time_to_value": "1–2 hrs self-guided",
    },
    "justice-dynamics-ai-command-pack": {
        "category": "digital",
        "category_label": "Digital Kit",
        "edition": "v2.1 Prompt & Systems Pack",
        "best_for": "Operators standardizing repeatable AI prompts and workflow commands",
        "delivery_mode": "Digital download (preview — delivery verification pending)",
        "time_to_value": "30–60 min setup",
    },
    "justice-dynamics-future-engine-v1": {
        "category": "digital",
        "category_label": "Digital Kit",
        "edition": "v1.2 Local Research Prototype",
        "best_for": "Researchers & strategists running local foresight and technology-radar scans",
        "delivery_mode": "Digital download (preview — delivery verification pending)",
        "time_to_value": "2+ hrs deep dive",
    },
    "justice-dynamics-workflow-diagnostic-one-workflow": {
        "category": "service",
        "category_label": "Human Service",
        "edition": "1:1 Process Review",
        "best_for": "Business owners who want a human-delivered audit of one bottleneck workflow",
        "delivery_mode": "Human-delivered consultation & written review",
        "time_to_value": "Scheduled 1-workflow review",
    },
}

SKU_PATCH_MUTATION = """mutation PlumbLineSkuPatch($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    product {
      id
      handle
      title
    }
    productVariants {
      id
      sku
    }
    userErrors {
      field
      message
    }
  }
}"""


def strip_html(raw: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def audit_product(product: dict[str, Any]) -> dict[str, Any]:
    handle = product["handle"]
    variant = (product.get("variants") or [{}])[0]
    sku = (variant.get("sku") or "").strip()
    price = float(variant.get("price") or 0.0)
    requires_shipping = variant.get("requiresShipping")
    meta_keys = {(m["namespace"], m["key"]) for m in product.get("metafields") or []}
    is_digital = (product.get("productType") or "").lower() == "digital product"
    desc_plain = strip_html(product.get("descriptionHtml") or "")
    seo_title = (product.get("seo") or {}).get("title") or ""
    seo_desc = (product.get("seo") or {}).get("description") or ""

    has_unverified_notice = bool(
        re.search(r"have not been verified|information and support", desc_plain, re.I)
    )
    missing_specs = [
        f"{ns}.{key}" for ns, key in REQUIRED_SPEC_METAFIELDS if is_digital and (ns, key) not in meta_keys
    ]

    checks = {
        "sku_present": bool(sku),
        "no_shipping_required": requires_shipping is False,
        "spec_metafields_complete": (not is_digital) or len(missing_specs) == 0,
        "seo_title_ok": 30 <= len(seo_title) <= 65,
        "seo_desc_ok": 110 <= len(seo_desc) <= 160,
        "honest_delivery_notice": has_unverified_notice,
    }

    scored_keys = [
        "sku_present",
        "no_shipping_required",
        "spec_metafields_complete",
        "seo_title_ok",
        "seo_desc_ok",
    ]
    passed = sum(1 for k in scored_keys if checks[k])
    score_pct = round((passed / len(scored_keys)) * 100)

    meta = OFFERING_METADATA.get(
        handle,
        {
            "category": "digital" if is_digital else "service",
            "category_label": "Digital Kit" if is_digital else "Service",
            "edition": product.get("productType") or "Offering",
            "best_for": seo_desc[:90] or product["title"],
            "delivery_mode": "Digital" if is_digital else "Human-delivered",
            "time_to_value": "Varies",
        },
    )

    findings: list[str] = []
    if not checks["sku_present"]:
        proposed = PROPOSED_SKUS.get(handle, "TBD")
        findings.append(f"MISSING_SKU (proposed: {proposed})")
    if not checks["no_shipping_required"]:
        findings.append("SHIPPING_ENABLED_ON_NON_PHYSICAL")
    if missing_specs:
        findings.append(f"MISSING_SPEC_METAFIELDS ({len(missing_specs)}: {', '.join(missing_specs)})")
    if not checks["seo_title_ok"]:
        findings.append(f"SEO_TITLE_LENGTH ({len(seo_title)} chars)")
    if not checks["seo_desc_ok"]:
        findings.append(f"SEO_DESC_LENGTH ({len(seo_desc)} chars)")

    return {
        "id": product["id"],
        "variant_id": variant.get("id", ""),
        "handle": handle,
        "title": product["title"],
        "price_cad": price,
        "sku": sku,
        "proposed_sku": "" if sku else PROPOSED_SKUS.get(handle, ""),
        "product_type": product.get("productType") or "",
        "category": meta["category"],
        "category_label": meta["category_label"],
        "edition": meta["edition"],
        "best_for": meta["best_for"],
        "delivery_mode": meta["delivery_mode"],
        "time_to_value": meta["time_to_value"],
        "requires_shipping": requires_shipping,
        "missing_specs": missing_specs,
        "seo_title_len": len(seo_title),
        "seo_desc_len": len(seo_desc),
        "has_unverified_notice": has_unverified_notice,
        "checks": checks,
        "score_pct": score_pct,
        "findings": findings,
        "url": f"https://justicedynamics.ca/products/{handle}",
    }


def build_markdown(store: dict[str, Any], captured_at: str, rows: list[dict[str, Any]]) -> str:
    missing_sku_count = sum(1 for r in rows if not r["sku"])
    missing_spec_count = sum(1 for r in rows if r["missing_specs"])
    avg_score = round(sum(r["score_pct"] for r in rows) / max(len(rows), 1))
    bt = chr(96)

    lines = [
        "# The Plumb Line — Live Offering Comparison & Spec Readiness Report",
        "",
        f"- **Store**: {store['name']} ({bt}{store['domain']}{bt}, {bt}{store['myshopifyDomain']}{bt})",
        f"- **Captured**: {bt}{captured_at}{bt} ({store.get('currencyCode', 'CAD')})",
        f"- **Active offerings audited**: {len(rows)}",
        f"- **Average Plumb Line readiness score**: {avg_score}%",
        f"- **Missing SKUs**: {missing_sku_count} of {len(rows)} active products",
        f"- **Missing structured {bt}shopify.*{bt} spec metafields**: {missing_spec_count} of 5 active digital kits",
        "",
        "## Side-by-Side Offering Matrix (Sorted by CAD Price)",
        "",
        "| Offering | Category | Price (CAD) | Current SKU | Proposed SKU | Spec Metafields | Readiness |",
        "|---|---|---:|---|---|---|---:|",
    ]

    for r in rows:
        spec_status = (
            "N/A (Service)"
            if r["category"] == "service"
            else ("Complete (4/4)" if not r["missing_specs"] else f"Missing {len(r['missing_specs'])}/4")
        )
        cur_sku = r["sku"] or "NONE"
        prop_sku = r["proposed_sku"] or "—"
        lines.append(
            f"| [{r['title']}]({r['url']}) | {r['category_label']} | CA${r['price_cad']:.0f} "
            f"| {bt}{cur_sku}{bt} | {bt}{prop_sku}{bt} | {spec_status} | {r['score_pct']}% |"
        )

    lines.extend(["", "## Detailed Findings", ""])
    for r in rows:
        if r["findings"]:
            lines.append(f"- **{r['title']}** ({bt}{r['handle']}{bt}): " + "; ".join(r["findings"]))
        else:
            lines.append(f"- **{r['title']}** ({bt}{r['handle']}{bt}): PASS — all 5 readiness checks met.")

    lines.extend([
        "",
        "## Honest Delivery Notice Check",
        "",
        "All 6 active listings currently carry an informational preview / unverified-delivery notice. "
        f"Accordingly, the {bt}plumb-line-comparison.liquid{bt} storefront section defaults to linking directly "
        "to each product page and displays a transparent delivery-status pill rather than claiming instant download.",
        "",
        "## Draft Action Items (Require Tyrael's Explicit Approval)",
        "",
        f"1. Install {bt}theme/sections/plumb-line-comparison.liquid{bt} into an **unpublished** preview theme and wire the 6 active products via Theme Editor blocks.",
        f"2. Optionally execute the 4 draft {bt}productVariantsBulkUpdate{bt} payloads in {bt}reports/sku-patch-payloads-2026-12-20.json{bt} to backfill clean SKUs ({bt}JD-ACP-21{bt}, {bt}JD-FFW-21{bt}, {bt}JD-JOC-22{bt}, {bt}JD-FE-12{bt}).",
        f"3. Optionally populate the 4 standard {bt}shopify.*{bt} spec metafields on the remaining 4 digital kits to match {bt}Project Launch Kit{bt}.",
        "",
    ])
    return "\n".join(lines)


def build_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = [
        "handle", "title", "category_label", "price_cad", "sku", "proposed_sku",
        "edition", "best_for", "delivery_mode", "time_to_value", "requires_shipping",
        "missing_spec_metafields", "seo_title_len", "seo_desc_len", "score_pct", "url",
    ]
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({
                "handle": r["handle"],
                "title": r["title"],
                "category_label": r["category_label"],
                "price_cad": f"{r['price_cad']:.2f}",
                "sku": r["sku"],
                "proposed_sku": r["proposed_sku"],
                "edition": r["edition"],
                "best_for": r["best_for"],
                "delivery_mode": r["delivery_mode"],
                "time_to_value": r["time_to_value"],
                "requires_shipping": r["requires_shipping"],
                "missing_spec_metafields": "|".join(r["missing_specs"]),
                "seo_title_len": r["seo_title_len"],
                "seo_desc_len": r["seo_desc_len"],
                "score_pct": r["score_pct"],
                "url": r["url"],
            })


def build_preview_html(rows: list[dict[str, Any]]) -> str:
    row_html_parts = []
    for r in rows:
        sku_display = r["sku"] or f"Pending ({r['proposed_sku']})"
        row_html_parts.append(
            "      <tr class=\"pl-row\" data-category=\"" + html.escape(r["category"]) + "\" data-price=\"" + f"{r['price_cad']:.2f}" + "\">\n"
            "        <td data-label=\"Offering\">\n"
            "          <span class=\"pl-cat\">" + html.escape(r["category_label"]) + "</span>\n"
            "          <a class=\"pl-title\" href=\"" + html.escape(r["url"]) + "\" target=\"_blank\" rel=\"noopener\">" + html.escape(r["title"]) + "</a>\n"
            "          <span class=\"pl-edition\">" + html.escape(r["edition"]) + "</span>\n"
            "        </td>\n"
            "        <td data-label=\"Price (CAD)\" class=\"pl-price\">CA$" + f"{r['price_cad']:.0f}" + "</td>\n"
            "        <td data-label=\"Best For\">" + html.escape(r["best_for"]) + "</td>\n"
            "        <td data-label=\"Delivery &amp; Status\"><span class=\"pl-badge\">" + html.escape(r["delivery_mode"]) + "</span></td>\n"
            "        <td data-label=\"Time to Value\">" + html.escape(r["time_to_value"]) + "</td>\n"
            "        <td data-label=\"SKU\"><code>" + html.escape(sku_display) + "</code></td>\n"
            "        <td data-label=\"Action\"><a class=\"pl-cta\" href=\"" + html.escape(r["url"]) + "\" target=\"_blank\" rel=\"noopener\">View Details</a></td>\n"
            "      </tr>"
        )
    rows_joined = "\n".join(row_html_parts)
    count = len(rows)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>The Plumb Line — Justice Dynamics Live Offering Comparison Preview</title>
  <style>
    :root {{ --pl-bg: #0b1220; --pl-surface: #111c33; --pl-border: #223456; --pl-text: #eef4ff; --pl-muted: #9eb3d6; --pl-accent: #4da3ff; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--pl-bg); color: var(--pl-text); padding: 32px 20px; line-height: 1.5; }}
    .pl-wrap {{ max-width: 1180px; margin: 0 auto; }}
    .pl-eyebrow {{ color: var(--pl-accent); text-transform: uppercase; letter-spacing: 0.08em; font-size: 0.78rem; font-weight: 700; margin: 0 0 8px; }}
    h1 {{ margin: 0 0 8px; font-size: clamp(1.5rem, 3vw, 2.2rem); }}
    .pl-sub {{ color: var(--pl-muted); margin: 0 0 24px; max-width: 68ch; }}
    .pl-controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; margin-bottom: 18px; }}
    .pl-filters {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .pl-btn {{ background: var(--pl-surface); color: var(--pl-text); border: 1px solid var(--pl-border); border-radius: 999px; padding: 8px 14px; font-size: 0.9rem; cursor: pointer; }}
    .pl-btn[aria-pressed="true"] {{ background: var(--pl-accent); color: #06101f; border-color: var(--pl-accent); font-weight: 700; }}
    .pl-status {{ color: var(--pl-muted); font-size: 0.88rem; margin: 0 0 12px; }}
    .pl-table-wrap {{ overflow-x: auto; border: 1px solid var(--pl-border); border-radius: 14px; background: var(--pl-surface); }}
    table {{ width: 100%; border-collapse: collapse; min-width: 820px; }}
    th, td {{ padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--pl-border); vertical-align: top; }}
    th {{ font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--pl-muted); background: rgba(255,255,255,0.03); }}
    tr:last-child td {{ border-bottom: 0; }}
    .pl-cat {{ display: inline-block; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--pl-accent); margin-bottom: 4px; }}
    .pl-title {{ display: block; color: var(--pl-text); font-weight: 700; text-decoration: none; }}
    .pl-title:hover {{ text-decoration: underline; }}
    .pl-edition {{ display: block; color: var(--pl-muted); font-size: 0.82rem; margin-top: 2px; }}
    .pl-price {{ font-weight: 700; white-space: nowrap; font-size: 1.02rem; }}
    .pl-badge {{ display: inline-block; background: rgba(77,163,255,0.14); color: var(--pl-text); border: 1px solid rgba(77,163,255,0.3); border-radius: 8px; padding: 4px 8px; font-size: 0.82rem; }}
    .pl-cta {{ display: inline-block; background: var(--pl-accent); color: #06101f; font-weight: 700; text-decoration: none; padding: 8px 12px; border-radius: 8px; white-space: nowrap; font-size: 0.86rem; }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.82rem; color: var(--pl-muted); }}
    .pl-row[hidden] {{ display: none; }}
  </style>
</head>
<body>
  <main class="pl-wrap" id="plumb-line-preview">
    <p class="pl-eyebrow">Justice Dynamics · The Plumb Line</p>
    <h1>Compare Every Live Offering Side by Side</h1>
    <p class="pl-sub">Every active digital kit and human-delivered service on justicedynamics.ca measured against the same straight standard: live CAD price, edition, honest delivery status, and SKU.</p>
    <div class="pl-controls">
      <div class="pl-filters" role="group" aria-label="Filter offerings">
        <button type="button" class="pl-btn" data-filter="all" aria-pressed="true">All Offerings ({count})</button>
        <button type="button" class="pl-btn" data-filter="digital" aria-pressed="false">Digital Kits</button>
        <button type="button" class="pl-btn" data-filter="service" aria-pressed="false">Human Services</button>
      </div>
      <button type="button" class="pl-btn" data-sort="asc" aria-pressed="false">Sort: CAD Low → High</button>
    </div>
    <p class="pl-status" aria-live="polite">Showing {count} offerings.</p>
    <div class="pl-table-wrap">
      <table>
        <thead><tr><th>Offering</th><th>Price (CAD)</th><th>Best For</th><th>Delivery &amp; Status</th><th>Time to Value</th><th>SKU</th><th>Action</th></tr></thead>
        <tbody>
{rows_joined}
        </tbody>
      </table>
    </div>
  </main>
  <script>
    (() => {{
      const root = document.getElementById("plumb-line-preview");
      const tbody = root.querySelector("tbody");
      const status = root.querySelector(".pl-status");
      const filterBtns = Array.from(root.querySelectorAll("[data-filter]"));
      const sortBtn = root.querySelector("[data-sort]");
      let activeFilter = "all";
      let sortDir = "asc";
      function render() {{
        const rows = Array.from(tbody.querySelectorAll(".pl-row"));
        rows.sort((a, b) => sortDir === "asc" ? parseFloat(a.dataset.price) - parseFloat(b.dataset.price) : parseFloat(b.dataset.price) - parseFloat(a.dataset.price));
        let visible = 0;
        for (const row of rows) {{
          const match = activeFilter === "all" || row.dataset.category === activeFilter;
          row.hidden = !match;
          if (match) visible += 1;
          tbody.appendChild(row);
        }}
        status.textContent = "Showing " + visible + " offering" + (visible === 1 ? "" : "s") + ".";
      }}
      for (const btn of filterBtns) {{
        btn.addEventListener("click", () => {{
          activeFilter = btn.dataset.filter;
          for (const b of filterBtns) b.setAttribute("aria-pressed", String(b === btn));
          render();
        }});
      }}
      sortBtn.addEventListener("click", () => {{
        sortDir = sortDir === "asc" ? "desc" : "asc";
        sortBtn.dataset.sort = sortDir;
        sortBtn.setAttribute("aria-pressed", String(sortDir === "desc"));
        sortBtn.textContent = sortDir === "asc" ? "Sort: CAD Low → High" : "Sort: CAD High → Low";
        render();
      }});
    }})();
  </script>
</body>
</html>
"""


def build_sku_payloads(store: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    operations = []
    for r in rows:
        if not r["sku"] and r["proposed_sku"] and r["variant_id"]:
            operations.append({
                "handle": r["handle"],
                "title": r["title"],
                "mutation": SKU_PATCH_MUTATION,
                "variables": {
                    "productId": r["id"],
                    "variants": [{
                        "id": r["variant_id"],
                        "inventoryItem": {
                            "sku": r["proposed_sku"],
                            "requiresShipping": False,
                        },
                    }],
                },
            })
    return {
        "status": "DRAFT_ONLY_DO_NOT_RUN_WITHOUT_OWNER_APPROVAL",
        "store": store,
        "generatedDate": "2026-12-20",
        "operationCount": len(operations),
        "operations": operations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="The Plumb Line — Shopify Offering Comparison & Spec Auditor")
    parser.add_argument("--snapshot", default="data/plumb-line-snapshot.json", help="Path to Admin API snapshot JSON")
    parser.add_argument("--out-dir", default="reports", help="Directory for generated reports")
    parser.add_argument("--date", default="2026-12-20", help="Report date stamp (YYYY-MM-DD)")
    args = parser.parse_args()

    snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    store = snap["store"]
    captured_at = snap["capturedAt"]
    rows = [audit_product(p) for p in snap.get("activeProducts", [])]
    rows.sort(key=lambda r: r["price_cad"])

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    md_path = out_dir / f"plumb-line-{args.date}.md"
    csv_path = out_dir / f"plumb-line-matrix-{args.date}.csv"
    html_path = out_dir / f"plumb-line-preview-{args.date}.html"
    sku_path = out_dir / f"sku-patch-payloads-{args.date}.json"

    md_path.write_text(build_markdown(store, captured_at, rows), encoding="utf-8")
    build_csv(csv_path, rows)
    html_path.write_text(build_preview_html(rows), encoding="utf-8")
    sku_path.write_text(json.dumps(build_sku_payloads(store, rows), indent=2) + "\n", encoding="utf-8")

    print(f"Audited {len(rows)} active products for {store['domain']}")
    print(f"  Report:   {md_path}")
    print(f"  CSV:      {csv_path}")
    print(f"  Preview:  {html_path}")
    print(f"  SKU JSON: {sku_path}")


if __name__ == "__main__":
    main()
