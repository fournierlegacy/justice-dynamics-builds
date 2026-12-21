#!/usr/bin/env python3
"""
The Steward's Ledger — Workflow Bottleneck Calculator, Service Readiness Auditor & Preview Generator
Anvil daily build · 2026-12-21 · Justice Dynamics (justicedynamics.ca)
Zero external dependencies (Python 3 stdlib only). Read-only against captured snapshot JSON.
"""

import argparse
import csv
import html
import json
import math
from pathlib import Path


SCENARIOS = [
    ("Solo founder chasing quotes", 2.0, 1, 65),
    ("Small shop manual order re-entry", 3.0, 2, 45),
    ("Service team intake & follow-up", 4.0, 3, 55),
    ("Contractor estimating & invoicing", 5.0, 2, 75),
    ("Agency client onboarding handoff", 3.5, 4, 85),
    ("Operations manager weekly reporting", 6.0, 2, 65),
    ("Multi-rep CRM hygiene & triage", 4.0, 5, 50),
    ("Owner-operator scheduling & billing", 2.5, 1, 95),
]


def fmt_cad(val: float) -> str:
    return "CA$" + f"{val:,.0f}"


def payback_days(diag_price: float, weekly_savings: float) -> int:
    if weekly_savings <= 0:
        return 0
    return max(1, math.ceil((diag_price / weekly_savings) * 7))


def build_draft_metafield_payloads() -> dict:
    mutation = """mutation CreateServiceMetafieldDefinition($definition: MetafieldDefinitionInput!) {
  metafieldDefinitionCreate(definition: $definition) {
    createdDefinition {
      id
      name
      namespace
      key
      type { name }
      ownerType
    }
    userErrors {
      field
      message
      code
    }
  }
}"""
    return {
        "status": "DRAFT_ONLY_NOT_EXECUTED",
        "store": "Justice Dynamics (justicedynamics.ca, uma1df-10.myshopify.com)",
        "note": "Requires Tyrael explicit approval in chat before execution via Shopify Admin GraphQL.",
        "mutation": mutation,
        "operations": [
            {
                "label": "Create justice_dynamics.diagnostic_turnaround on PRODUCT",
                "variables": {
                    "definition": {
                        "name": "Diagnostic turnaround",
                        "namespace": "justice_dynamics",
                        "key": "diagnostic_turnaround",
                        "description": "Honest human-delivery turnaround window shown on service product pages (e.g. 5 business days).",
                        "type": "single_line_text_field",
                        "ownerType": "PRODUCT",
                        "pin": True,
                    }
                },
            },
            {
                "label": "Create justice_dynamics.deliverable_summary on PRODUCT",
                "variables": {
                    "definition": {
                        "name": "Deliverable summary",
                        "namespace": "justice_dynamics",
                        "key": "deliverable_summary",
                        "description": "Concise bullet summary of what is included and excluded in a service or diagnostic.",
                        "type": "multi_line_text_field",
                        "ownerType": "PRODUCT",
                        "pin": True,
                    }
                },
            },
        ],
    }


def generate_preview_html(diag_title: str, diag_price: float, diag_url: str) -> str:
    price_label = fmt_cad(diag_price)
    safe_title = html.escape(diag_title)
    safe_url = html.escape(diag_url)
    template = """<!doctype html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>The Steward's Ledger — Standalone Preview (2026-12-21)</title>
  <style>
    body { margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #e2e8f0; color: #0f172a; }
    .banner { background: #0f172a; color: #f8fafc; padding: 0.75rem 1.25rem; font-size: 0.85rem; text-align: center; }
    .sl-calc { background: #f8fafc; color: #0f172a; padding: 3rem 1.25rem; }
    .sl-calc__inner { max-width: 1080px; margin: 0 auto; }
    .sl-calc__header { max-width: 680px; margin-bottom: 2rem; }
    .sl-calc__eyebrow { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: #1d4ed8; margin: 0 0 0.5rem; }
    .sl-calc__heading { font-size: clamp(1.5rem, 3vw, 2.25rem); line-height: 1.2; margin: 0 0 0.75rem; }
    .sl-calc__sub { font-size: 1rem; line-height: 1.6; opacity: 0.85; margin: 0; }
    .sl-calc__grid { display: grid; grid-template-columns: 1fr; gap: 1.75rem; }
    @media (min-width: 820px) { .sl-calc__grid { grid-template-columns: 1fr 1.1fr; align-items: start; } }
    .sl-calc__controls, .sl-calc__results { background: #fff; border: 1px solid rgba(15,23,42,0.1); border-radius: 14px; padding: 1.5rem; box-shadow: 0 4px 16px rgba(15,23,42,0.04); }
    .sl-field + .sl-field { margin-top: 1.5rem; }
    .sl-field__row { display: flex; justify-content: space-between; align-items: baseline; gap: 0.75rem; margin-bottom: 0.5rem; }
    .sl-field__label { font-weight: 600; font-size: 0.95rem; }
    .sl-field__val { font-weight: 700; color: #1d4ed8; font-variant-numeric: tabular-nums; }
    .sl-range { width: 100%; accent-color: #1d4ed8; cursor: pointer; }
    .sl-field__hint { font-size: 0.82rem; opacity: 0.72; margin: 0.4rem 0 0; line-height: 1.45; }
    .sl-metric--primary { padding-bottom: 1.25rem; border-bottom: 1px solid rgba(15,23,42,0.1); margin-bottom: 1.25rem; }
    .sl-metric__label { display: block; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.06em; opacity: 0.72; }
    .sl-metric__value { display: block; font-size: clamp(2rem, 4vw, 2.75rem); line-height: 1.1; margin: 0.35rem 0; font-variant-numeric: tabular-nums; }
    .sl-metric__meta { font-size: 0.9rem; opacity: 0.8; font-variant-numeric: tabular-nums; }
    .sl-scenarios { display: grid; grid-template-columns: 1fr 1fr; gap: 0.85rem; margin-bottom: 1.25rem; }
    .sl-card { background: #f8fafc; border: 1px solid rgba(15,23,42,0.08); border-radius: 10px; padding: 0.95rem 1rem; }
    .sl-card__badge { display: block; font-size: 0.75rem; font-weight: 600; opacity: 0.78; }
    .sl-card__num { display: block; font-size: 1.25rem; margin: 0.25rem 0; font-variant-numeric: tabular-nums; color: #1d4ed8; }
    .sl-card__sub { display: block; font-size: 0.8rem; opacity: 0.8; }
    .sl-cta { border-top: 1px solid rgba(15,23,42,0.1); padding-top: 1.25rem; }
    .sl-cta__offer { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; margin-bottom: 0.85rem; }
    .sl-cta__title { font-weight: 600; font-size: 0.95rem; }
    .sl-cta__price { font-weight: 700; font-size: 1.05rem; white-space: nowrap; }
    .sl-cta__actions { display: flex; flex-wrap: wrap; gap: 0.65rem; }
    .sl-btn { display: inline-block; text-decoration: none; font-weight: 600; font-size: 0.92rem; padding: 0.7rem 1.15rem; border-radius: 8px; }
    .sl-btn--primary { background: #1d4ed8; color: #fff; }
    .sl-btn--ghost { border: 1px solid rgba(15,23,42,0.22); color: #0f172a; }
    .sl-disclosure { margin-top: 1rem; font-size: 0.82rem; opacity: 0.82; }
    .sl-disclosure__summary { cursor: pointer; font-weight: 600; }
    .sl-disclosure__body { margin: 0.5rem 0 0; line-height: 1.5; }
  </style>
</head>
<body>
  <div class="banner">Standalone Draft Preview · The Steward's Ledger (2026-12-21) · Not yet installed on justicedynamics.ca</div>
  <section class="sl-calc" data-stewards-ledger data-diagnostic-price="__DIAG_PRICE__" data-currency="CAD">
    <div class="sl-calc__inner">
      <header class="sl-calc__header">
        <p class="sl-calc__eyebrow">The Steward's Ledger · Count the Cost</p>
        <h2 class="sl-calc__heading">What is one broken workflow actually costing you?</h2>
        <p class="sl-calc__sub">Enter your own numbers below to estimate the monthly and annual CAD cost of a single manual bottleneck—and how quickly a focused review pays back.</p>
      </header>
      <div class="sl-calc__grid">
        <div class="sl-calc__controls">
          <div class="sl-field">
            <div class="sl-field__row">
              <label class="sl-field__label" for="h">Hours lost per person, per week</label>
              <output class="sl-field__val" for="h" data-out-hours>3 hrs/wk</output>
            </div>
            <input id="h" class="sl-range" type="range" min="1" max="20" step="0.5" value="3" data-input-hours>
            <p class="sl-field__hint">Manual copy-pasting, chasing quotes, re-keying orders, or hunting for files in one workflow.</p>
          </div>
          <div class="sl-field">
            <div class="sl-field__row">
              <label class="sl-field__label" for="p">Team members touched by this workflow</label>
              <output class="sl-field__val" for="p" data-out-people>2 people</output>
            </div>
            <input id="p" class="sl-range" type="range" min="1" max="15" step="1" value="2" data-input-people>
            <p class="sl-field__hint">Include anyone who hands off, reviews, or fixes mistakes in the bottleneck.</p>
          </div>
          <div class="sl-field">
            <div class="sl-field__row">
              <label class="sl-field__label" for="r">Loaded hourly cost (CAD)</label>
              <output class="sl-field__val" for="r" data-out-rate>CA$55/hr</output>
            </div>
            <input id="r" class="sl-range" type="range" min="25" max="200" step="5" value="55" data-input-rate>
            <p class="sl-field__hint">Use your team's blended hourly rate or your own billable time.</p>
          </div>
        </div>
        <div class="sl-calc__results" aria-live="polite" aria-atomic="true">
          <div class="sl-metric sl-metric--primary">
            <span class="sl-metric__label">Estimated annual bottleneck cost</span>
            <strong class="sl-metric__value" data-res-annual>CA$0</strong>
            <span class="sl-metric__meta" data-res-monthly>CA$0 / month · 0 hrs / year</span>
          </div>
          <div class="sl-scenarios">
            <div class="sl-card">
              <span class="sl-card__badge">Conservative (25% recovered)</span>
              <strong class="sl-card__num" data-res-save-25>CA$0 / mo</strong>
              <span class="sl-card__sub" data-res-payback-25>Payback on diagnostic: —</span>
            </div>
            <div class="sl-card">
              <span class="sl-card__badge">Realistic (50% recovered)</span>
              <strong class="sl-card__num" data-res-save-50>CA$0 / mo</strong>
              <span class="sl-card__sub" data-res-payback-50>Payback on diagnostic: —</span>
            </div>
          </div>
          <div class="sl-cta">
            <div class="sl-cta__offer">
              <span class="sl-cta__title">__DIAG_TITLE__</span>
              <span class="sl-cta__price">__DIAG_PRICE_LABEL__</span>
            </div>
            <div class="sl-cta__actions">
              <a class="sl-btn sl-btn--primary" href="__DIAG_URL__">View One-Workflow Diagnostic</a>
              <a class="sl-btn sl-btn--ghost" href="https://justicedynamics.ca/pages/services">See all business services</a>
            </div>
          </div>
          <details class="sl-disclosure">
            <summary class="sl-disclosure__summary">How this estimate works (truth without illusion)</summary>
            <p class="sl-disclosure__body">These figures are plain arithmetic from the numbers you enter (hours x people x hourly rate x 52 weeks). They are planning estimates, not guaranteed savings. The One-Workflow Diagnostic delivers a current-state process map, up to 3 prioritized recommendations, 2 automation candidates, and a small test/handoff plan—not a full CRM build.</p>
          </details>
        </div>
      </div>
    </div>
  </section>
  <script>
    (function () {
      var root = document.querySelector('[data-stewards-ledger]');
      var diagCost = parseFloat(root.dataset.diagnosticPrice) || 250;
      var fmt = function (n) { return new Intl.NumberFormat('en-CA', { style: 'currency', currency: 'CAD', maximumFractionDigits: 0 }).format(n); };
      var pb = function (c, w) {
        var d = Math.max(1, Math.ceil((c / w) * 7));
        return d <= 14 ? 'Est. payback: ~' + d + ' days' : 'Est. payback: ~' + (Math.round((d / 7) * 10) / 10) + ' weeks';
      };
      var inH = root.querySelector('[data-input-hours]');
      var inP = root.querySelector('[data-input-people]');
      var inR = root.querySelector('[data-input-rate]');
      function upd() {
        var h = parseFloat(inH.value), p = parseInt(inP.value, 10), r = parseFloat(inR.value);
        var wkH = h * p, wkC = wkH * r, moC = wkC * 4.3333, yrC = wkC * 52;
        root.querySelector('[data-out-hours]').textContent = h + (h === 1 ? ' hr/wk' : ' hrs/wk');
        root.querySelector('[data-out-people]').textContent = p + (p === 1 ? ' person' : ' people');
        root.querySelector('[data-out-rate]').textContent = fmt(r) + '/hr';
        root.querySelector('[data-res-annual]').textContent = fmt(yrC);
        root.querySelector('[data-res-monthly]').textContent = fmt(moC) + ' / month · ' + Math.round(wkH * 52).toLocaleString() + ' hrs / year';
        root.querySelector('[data-res-save-25]').textContent = fmt(moC * 0.25) + ' / mo';
        root.querySelector('[data-res-payback-25]').textContent = pb(diagCost, wkC * 0.25);
        root.querySelector('[data-res-save-50]').textContent = fmt(moC * 0.5) + ' / mo';
        root.querySelector('[data-res-payback-50]').textContent = pb(diagCost, wkC * 0.5);
      }
      inH.addEventListener('input', upd); inP.addEventListener('input', upd); inR.addEventListener('input', upd);
      upd();
    })();
  </script>
</body>
</html>
"""
    return (
        template.replace("__DIAG_PRICE__", f"{diag_price:.2f}")
        .replace("__DIAG_TITLE__", safe_title)
        .replace("__DIAG_PRICE_LABEL__", price_label)
        .replace("__DIAG_URL__", safe_url)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="The Steward's Ledger — Service Readiness Auditor & Calculator Preview")
    parser.add_argument("--snapshot", required=True, help="Path to read-only Admin GraphQL snapshot JSON")
    parser.add_argument("--out-dir", required=True, help="Directory for generated reports and preview HTML")
    parser.add_argument("--date", default="2026-12-21", help="Report date (YYYY-MM-DD)")
    args = parser.parse_args()

    snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    diag = snap["diagnostic_product"]
    clarity = snap.get("clarity_product") or {}
    diag_price = float(diag["priceRangeV2"]["minVariantPrice"]["amount"])
    diag_title = diag["title"]
    diag_url = f"https://{snap['store']['primaryDomain']['host']}/products/{diag['handle']}"

    broken_nav_refs = []
    for menu in snap.get("menus_checked", []):
        for item in menu.get("items", []):
            if "justice-dynamics-website-clarity-snapshot" in (item.get("url") or ""):
                broken_nav_refs.append((menu["handle"], item["title"], item["url"]))

    active_gaps = []
    for prod in snap.get("active_products", []):
        sku = (prod.get("variants", {}).get("edges") or [{}])[0].get("node", {}).get("sku") or ""
        ptype = prod.get("productType") or ""
        if not sku or not ptype:
            active_gaps.append((prod["handle"], prod["title"], ptype or "MISSING", sku or "MISSING"))

    jd_defs = [
        d for d in snap.get("product_metafield_definitions", [])
        if d.get("namespace") == "justice_dynamics"
    ]

    csv_path = out_dir / f"stewards-ledger-scenarios-{args.date}.csv"
    rows = []
    for label, hrs, ppl, rate in SCENARIOS:
        wk_hrs = hrs * ppl
        wk_cost = wk_hrs * rate
        mo_cost = wk_cost * 4.3333
        yr_cost = wk_cost * 52
        rows.append({
            "scenario": label,
            "hours_per_person_week": hrs,
            "team_size": ppl,
            "hourly_rate_cad": rate,
            "annual_hours": round(wk_hrs * 52),
            "monthly_cost_cad": round(mo_cost, 2),
            "annual_cost_cad": round(yr_cost, 2),
            "monthly_savings_25pct_cad": round(mo_cost * 0.25, 2),
            "payback_days_25pct": payback_days(diag_price, wk_cost * 0.25),
            "monthly_savings_50pct_cad": round(mo_cost * 0.50, 2),
            "payback_days_50pct": payback_days(diag_price, wk_cost * 0.50),
        })

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    preview_path = out_dir / f"stewards-ledger-preview-{args.date}.html"
    preview_path.write_text(generate_preview_html(diag_title, diag_price, diag_url), encoding="utf-8")

    mf_path = out_dir / f"metafield-definitions-draft-{args.date}.json"
    mf_path.write_text(json.dumps(build_draft_metafield_payloads(), indent=2), encoding="utf-8")

    md_lines = [
        f"# The Steward's Ledger — Service Readiness & Bottleneck Audit ({args.date})",
        "",
        f"**Store:** {snap['store']['name']} (`{snap['store']['primaryDomain']['host']}`, `{snap['store']['myshopifyDomain']}`) · Currency: {snap['store']['currencyCode']} · Plan: {snap['store']['plan']['publicDisplayName']}",
        f"**Primary Active Service Audited:** `{diag['handle']}` ({diag_title}, {fmt_cad(diag_price)}, SKU `{diag['variants']['edges'][0]['node']['sku']}`)",
        "",
        "## Live Store Findings (Read-Only)",
        f"1. **Live navigation points to a DRAFT product:** `justice-dynamics-website-clarity-snapshot` (`{clarity.get('id', 'unknown')}`) has status `{clarity.get('status', 'UNKNOWN')}`, yet appears as the **#1 link** in {len(broken_nav_refs)} live menus:",
    ]
    for m_handle, item_title, item_url in broken_nav_refs:
        md_lines.append(f"   - `{m_handle}`: \"{item_title}\" → `{item_url}`")
    md_lines += [
        f"2. **Zero `justice_dynamics.*` service metafield definitions exist** (found {len(jd_defs)}). Draft payloads for `diagnostic_turnaround` and `deliverable_summary` are ready in `metafield-definitions-draft-{args.date}.json`.",
        f"3. **Active catalog metadata gaps ({len(active_gaps)} of {len(snap.get('active_products', []))} active products missing productType or SKU):**",
    ]
    for handle, title, ptype, sku in active_gaps:
        md_lines.append(f"   - `{handle}` ({title}) — productType: `{ptype}`, SKU: `{sku}`")

    md_lines += [
        "",
        f"## CAD Payback Benchmark Table (against {fmt_cad(diag_price)} One-Workflow Diagnostic)",
        "",
        "| Scenario | Hrs/wk × Team | Rate | Annual Leak | 25% Recovery / mo | Payback (25%) | 50% Recovery / mo | Payback (50%) |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['scenario']} | {r['hours_per_person_week']} × {r['team_size']} | CA${r['hourly_rate_cad']}/hr | "
            f"{fmt_cad(r['annual_cost_cad'])} | {fmt_cad(r['monthly_savings_25pct_cad'])} | ~{r['payback_days_25pct']}d | "
            f"{fmt_cad(r['monthly_savings_50pct_cad'])} | ~{r['payback_days_50pct']}d |"
        )

    md_path = out_dir / f"stewards-ledger-{args.date}.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"Wrote: {md_path}")
    print(f"Wrote: {csv_path}")
    print(f"Wrote: {preview_path}")
    print(f"Wrote: {mf_path}")


if __name__ == "__main__":
    main()
