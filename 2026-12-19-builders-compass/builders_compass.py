#!/usr/bin/env python3
"""Builder's Compass — Guided Kit Finder Audit & Preview Generator."""

from __future__ import annotations

import argparse
import csv
import html
import json
from collections import Counter
from pathlib import Path

GOALS = [
    ("automate", "Automate work with AI prompts & workflows"),
    ("launch", "Plan and launch a concrete project"),
    ("create", "Build worlds, games, or turn ideas into reality"),
    ("research", "Map future trends & run a research prototype"),
]

FORMATS = [
    ("workbook", "Self-paced workbook (start fast on my own)"),
    ("toolkit", "Hands-on toolkit / local prototype"),
    ("guided", "Human-delivered 1-on-1 business review"),
]

BUDGETS = [
    ("under_55", "Under CA$55 (Starter / Gift)"),
    ("mid_55_100", "CA$55 - CA$100 (Builder Kit)"),
    ("over_100", "CA$100+ (Full Diagnostic)"),
]

PRODUCT_PROFILES = {
    "justice-dynamics-fiction-to-fact-workbook": {
        "short_name": "Fiction-to-Fact Workbook v2.1",
        "tagline": "Turn bold ideas into grounded, testable steps.",
        "goals": {"create": 4, "research": 2, "launch": 1},
        "formats": {"workbook": 4, "toolkit": 1},
        "best_for": "Makers and thinkers who want a fast CA$39 workbook to move an idea from concept to reality.",
    },
    "justice-dynamics-project-launch-kit": {
        "short_name": "Project Launch Kit v2.0.1",
        "tagline": "Structured workbook for taking a project from plan to launch.",
        "goals": {"launch": 5, "automate": 1},
        "formats": {"workbook": 4, "toolkit": 2},
        "best_for": "Builders who need a clear launch checklist and execution rhythm under CA$50.",
    },
    "justice-origins-creator-add-on": {
        "short_name": "Justice Origins Creator Add-On v2.2",
        "tagline": "Worldbuilding and game-creation tools for creators.",
        "goals": {"create": 5, "launch": 1},
        "formats": {"toolkit": 4, "workbook": 2},
        "best_for": "Game designers, writers, and worldbuilders expanding the Justice Origins universe.",
    },
    "justice-dynamics-ai-command-pack": {
        "short_name": "AI Command Pack v2.1",
        "tagline": "Structured AI prompt & automation command library.",
        "goals": {"automate": 5, "launch": 2},
        "formats": {"toolkit": 4, "workbook": 2, "guided": 1},
        "best_for": "Operators and builders ready to standardize daily AI prompts and automation workflows.",
    },
    "justice-dynamics-future-engine-v1": {
        "short_name": "Future Engine v1.2 Prototype",
        "tagline": "Local research prototype & technology radar for foresight.",
        "goals": {"research": 5, "automate": 2},
        "formats": {"toolkit": 5, "workbook": 1},
        "best_for": "Researchers and strategists exploring open futures with a hands-on local prototype.",
    },
    "justice-dynamics-workflow-diagnostic-one-workflow": {
        "short_name": "One-Workflow Diagnostic (Service)",
        "tagline": "Human-delivered business process review for one key workflow.",
        "goals": {"automate": 4, "launch": 3, "research": 2},
        "formats": {"guided": 6, "toolkit": 1},
        "best_for": "Business owners who want a direct, human-led audit of one real operational bottleneck.",
    },
}


def budget_score(price_cad: float, budget_key: str) -> int:
    if budget_key == "under_55":
        return 4 if price_cad <= 55 else (-2 if price_cad <= 100 else -5)
    if budget_key == "mid_55_100":
        return 4 if 55 <= price_cad <= 100 else (2 if price_cad < 55 else -2)
    return 5 if price_cad > 100 else 1


def score_products(products: list[dict], goal: str, fmt: str, budget: str) -> list[tuple[int, dict]]:
    scored = []
    for p in products:
        if p.get("status") != "ACTIVE":
            continue
        prof = PRODUCT_PROFILES.get(p["handle"])
        if not prof:
            continue
        s = (
            prof["goals"].get(goal, 0)
            + prof["formats"].get(fmt, 0)
            + budget_score(float(p["price_cad"]), budget)
        )
        scored.append((s, p))
    scored.sort(key=lambda pair: (-pair[0], float(pair[1]["price_cad"]), pair[1]["handle"]))
    return scored


def generate_html_preview(shop: dict, products: list[dict], date_str: str) -> str:
    js_products = []
    for p in products:
        if p.get("status") != "ACTIVE" or p["handle"] not in PRODUCT_PROFILES:
            continue
        prof = PRODUCT_PROFILES[p["handle"]]
        js_products.append({
            "handle": p["handle"],
            "title": p["title"],
            "shortName": prof["short_name"],
            "tagline": prof["tagline"],
            "bestFor": prof["best_for"],
            "price": float(p["price_cad"]),
            "currency": p["currency"],
            "url": p["online_store_url"],
            "productType": p["product_type"],
            "deliveryUnverified": bool(p.get("delivery_unverified_notice")),
            "goals": prof["goals"],
            "formats": prof["formats"],
        })
    data_json = json.dumps(js_products, indent=2)
    goal_btns = "".join(
        '<button type="button" class="opt" data-group="goal" data-val="' + k + '" aria-pressed="false">' + html.escape(lbl) + "</button>"
        for k, lbl in GOALS
    )
    fmt_btns = "".join(
        '<button type="button" class="opt" data-group="format" data-val="' + k + '" aria-pressed="false">' + html.escape(lbl) + "</button>"
        for k, lbl in FORMATS
    )
    bud_btns = "".join(
        '<button type="button" class="opt" data-group="budget" data-val="' + k + '" aria-pressed="false">' + html.escape(lbl) + "</button>"
        for k, lbl in BUDGETS
    )
    return (
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Builder's Compass Preview — " + html.escape(shop["name"]) + " (" + html.escape(date_str) + ")</title>"
        "<style>"
        ":root{--bg:#0f172a;--card:#1e293b;--border:#334155;--accent:#f59e0b;--text:#f8fafc;--muted:#94a3b8;}"
        "*{box-sizing:border-box}body{margin:0;padding:2rem 1rem;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.5}"
        ".wrap{max-width:780px;margin:0 auto}.badge{display:inline-block;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);font-weight:700;margin-bottom:.4rem}"
        "h1{margin:0 0 .5rem;font-size:1.9rem}.sub{color:var(--muted);margin:0 0 1.5rem}"
        ".step{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:1.25rem;margin-bottom:1rem}"
        ".step h2{margin:0 0 .75rem;font-size:1.05rem}.opts{display:grid;gap:.6rem}"
        ".opt{text-align:left;width:100%;padding:.8rem 1rem;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text);cursor:pointer;font-size:.95rem}"
        ".opt:hover,.opt[aria-pressed=\"true\"]{border-color:var(--accent)}.opt[aria-pressed=\"true\"]{background:rgba(245,158,11,.14);font-weight:600}"
        ".result{background:linear-gradient(145deg,#1e293b,#0f172a);border:2px solid var(--accent);border-radius:14px;padding:1.5rem;margin-top:1.25rem}"
        ".price{font-size:1.35rem;font-weight:700;color:var(--accent)}.cta{display:inline-block;margin-top:.9rem;padding:.75rem 1.25rem;border-radius:8px;background:var(--accent);color:#0f172a;font-weight:700;text-decoration:none}"
        ".reset{margin-left:.75rem;background:transparent;border:1px solid var(--border);color:var(--text);padding:.7rem 1rem;border-radius:8px;cursor:pointer}"
        ".runner{margin-top:1rem;font-size:.92rem;color:var(--muted)}.runner a{color:#fbbf24}"
        ".notice{margin-top:.9rem;font-size:.85rem;color:var(--muted);border-top:1px solid var(--border);padding-top:.75rem}"
        "</style></head><body><div class=\"wrap\">"
        "<span class=\"badge\">Justice Dynamics · Builder's Compass (Local Preview)</span>"
        "<h1>Find Your Starting Kit in 3 Questions</h1>"
        "<p class=\"sub\">Builder, not barbarian. Answer three quick questions to match with the live Justice Dynamics kit or diagnostic that fits your goal and CAD budget.</p>"
        "<div class=\"step\"><h2>1. What are you trying to build right now?</h2><div class=\"opts\">" + goal_btns + "</div></div>"
        "<div class=\"step\"><h2>2. How do you prefer to work?</h2><div class=\"opts\">" + fmt_btns + "</div></div>"
        "<div class=\"step\"><h2>3. What is your target budget (CAD)?</h2><div class=\"opts\">" + bud_btns + "</div></div>"
        "<div id=\"bc-result\" class=\"result\" aria-live=\"polite\" hidden></div>"
        "</div><script>"
        "const PRODUCTS=" + data_json + ";"
        "const state={goal:null,format:null,budget:null};"
        "function budgetScore(price,b){if(b===\"under_55\")return price<=55?4:(price<=100?-2:-5);if(b===\"mid_55_100\")return(price>=55&&price<=100)?4:(price<55?2:-2);return price>100?5:1;}"
        "function render(){const box=document.getElementById(\"bc-result\");if(!state.goal||!state.format||!state.budget){box.hidden=true;return;}"
        "const ranked=PRODUCTS.map(function(p){return{p:p,score:(p.goals[state.goal]||0)+(p.formats[state.format]||0)+budgetScore(p.price,state.budget)};}).sort(function(a,b){return(b.score-a.score)||(a.p.price-b.p.price);});"
        "const top=ranked[0].p;const alt=ranked[1]?ranked[1].p:null;"
        "const notice=top.deliveryUnverified?\"Note: Digital download delivery is currently being verified on JusticeDynamics.ca. Review the product listing before ordering.\":\"Note: Human-delivered service review. Review scope and scheduling details on the product page.\";"
        "box.innerHTML=\"<span class=\\\"badge\\\">Recommended Match</span><h2 style=\\\"margin:.2rem 0 .4rem\\\">\"+top.title+\"</h2><div class=\\\"price\\\">CA$\"+top.price.toFixed(2)+\" \"+top.currency+\"</div><p>\"+top.bestFor+\"</p><a class=\\\"cta\\\" href=\\\"\"+top.url+\"\\\" target=\\\"_blank\\\" rel=\\\"noopener\\\">Explore This Offering →</a><button type=\\\"button\\\" class=\\\"reset\\\" id=\\\"bc-reset\\\">Start Over</button>\"+(alt?\"<div class=\\\"runner\\\">Runner-up: <a href=\\\"\"+alt.url+\"\\\" target=\\\"_blank\\\" rel=\\\"noopener\\\">\"+alt.shortName+\"</a> (CA$\"+alt.price.toFixed(2)+\")</div>\":\"\")+\"<div class=\\\"notice\\\">\"+notice+\"</div>\";"
        "box.hidden=false;"
        "document.getElementById(\"bc-reset\").addEventListener(\"click\",function(){state.goal=state.format=state.budget=null;document.querySelectorAll(\".opt\").forEach(function(b){b.setAttribute(\"aria-pressed\",\"false\");});box.hidden=true;});}"
        "document.querySelectorAll(\".opt\").forEach(function(btn){btn.addEventListener(\"click\",function(){var g=btn.dataset.group;state[g]=btn.dataset.val;document.querySelectorAll(\".opt[data-group=\\\"\"+g+\"\\\"]\").forEach(function(b){b.setAttribute(\"aria-pressed\",\"false\");});btn.setAttribute(\"aria-pressed\",\"true\");render();});});"
        "</script></body></html>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Builder's Compass audit & preview generator")
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--reports-dir", required=True)
    parser.add_argument("--date", required=True)
    args = parser.parse_args()

    snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    shop = snap["shop"]
    products = snap["active_products"]
    reports_dir = Path(args.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    active_handles = {p["handle"] for p in products if p.get("status") == "ACTIVE"}
    missing_from_store = sorted(set(PRODUCT_PROFILES) - active_handles)
    unmapped_in_store = sorted(active_handles - set(PRODUCT_PROFILES))

    rows = []
    winner_counts: Counter[str] = Counter()
    for g_key, _ in GOALS:
        for f_key, _ in FORMATS:
            for b_key, _ in BUDGETS:
                ranked = score_products(products, g_key, f_key, b_key)
                top_score, top_prod = ranked[0]
                _, alt_prod = ranked[1]
                winner_counts[top_prod["handle"]] += 1
                rows.append({
                    "goal": g_key,
                    "format": f_key,
                    "budget": b_key,
                    "top_handle": top_prod["handle"],
                    "top_title": top_prod["title"],
                    "top_price_cad": f"{float(top_prod['price_cad']):.2f}",
                    "top_score": top_score,
                    "runner_up_handle": alt_prod["handle"],
                    "runner_up_price_cad": f"{float(alt_prod['price_cad']):.2f}",
                    "top_url": top_prod["online_store_url"],
                })

    csv_path = reports_dir / f"builders-compass-matrix-{args.date}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    html_path = reports_dir / f"builders-compass-preview-{args.date}.html"
    html_path.write_text(generate_html_preview(shop, products, args.date), encoding="utf-8")

    md_lines = [
        f"# Builder's Compass — Audit & Decision-Tree Report ({args.date})",
        "",
        f"- **Store:** {shop['name']} ({shop['primaryDomain']['host']}, `{shop['myshopifyDomain']}`)",
        f"- **Currency / Timezone:** {shop['currencyCode']} / {shop['ianaTimezone']}",
        f"- **Snapshot captured:** {snap['captured_at']}",
        f"- **Active products verified:** {len(active_handles)}",
        f"- **Quiz combinations tested:** {len(rows)} (4 goals x 3 formats x 3 budgets)",
        "",
        "## Integrity Checks (Truth Without Illusion)",
        f"- Missing/inactive handles referenced by quiz: **{len(missing_from_store)}** ({', '.join(missing_from_store) if missing_from_store else 'none'})",
        f"- Unmapped active store products: **{len(unmapped_in_store)}** ({', '.join(unmapped_in_store) if unmapped_in_store else 'none'})",
        f"- Reachable active products as #1 recommendation: **{len(winner_counts)} / {len(active_handles)}**",
        "- Dead-end or draft paths: **0**",
        "",
        "## Live Product Reachability & Delivery Status",
        "| Product | Price (CAD) | Paths Won (of 36) | Delivery Verified? |",
        "| --- | ---: | ---: | --- |",
    ]
    for p in sorted(products, key=lambda x: float(x["price_cad"])):
        verified = "No (notice in description)" if p.get("delivery_unverified_notice") else "Service (human-delivered)"
        md_lines.append(
            f"| [{p['title']}]({p['online_store_url']}) | CA${float(p['price_cad']):.2f} | {winner_counts[p['handle']]} | {verified} |"
        )
    md_lines.extend([
        "",
        "## Storefront Safety Guardrail",
        "- In `theme/sections/builders-compass.liquid`, direct **Add to Cart** is gated behind `section.settings.show_add_to_cart` (default: `false`).",
        "- Until digital download delivery is verified with a test order, shoppers are routed to the live product page (`Explore This Offering`) rather than straight into checkout.",
    ])
    md_path = reports_dir / f"builders-compass-{args.date}.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"OK: {len(active_handles)} active products verified, {len(rows)} paths scored, {len(winner_counts)}/{len(active_handles)} reachable.")
    for h, cnt in winner_counts.most_common():
        print(f"  {h}: {cnt} paths")


if __name__ == "__main__":
    main()
