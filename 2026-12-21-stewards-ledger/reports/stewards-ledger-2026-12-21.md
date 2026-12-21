# The Steward's Ledger — Service Readiness & Bottleneck Audit (2026-12-21)

**Store:** Justice Dynamics (`justicedynamics.ca`, `uma1df-10.myshopify.com`) · Currency: CAD · Plan: Basic
**Primary Active Service Audited:** `justice-dynamics-workflow-diagnostic-one-workflow` (One-Workflow Diagnostic: CA$250 Business Process Review, CA$250, SKU `JD-WD-ONE-250`)

## Live Store Findings (Read-Only)
1. **Live navigation points to a DRAFT product:** `justice-dynamics-website-clarity-snapshot` (`gid://shopify/Product/15427561685047`) has status `DRAFT`, yet appears as the **#1 link** in 2 live menus:
   - `main-menu`: "Get the CA$49 Clarity Snapshot" → `/products/justice-dynamics-website-clarity-snapshot`
   - `footer`: "CA$49 Website Review" → `/products/justice-dynamics-website-clarity-snapshot`
2. **Zero `justice_dynamics.*` service metafield definitions exist** (found 0). Draft payloads for `diagnostic_turnaround` and `deliverable_summary` are ready in `metafield-definitions-draft-2026-12-21.json`.
3. **Active catalog metadata gaps (5 of 7 active products missing productType or SKU):**
   - `justice-dynamics-ai-command-pack` (Justice Dynamics AI Command Pack v2.1) — productType: `Digital Product`, SKU: `MISSING`
   - `justice-dynamics-fiction-to-fact-workbook` (Justice Dynamics Fiction-to-Fact Workbook v2.1) — productType: `Digital Product`, SKU: `MISSING`
   - `justice-origins-creator-add-on` (Justice Origins Creator Add-On v2.2) — productType: `Digital Product`, SKU: `MISSING`
   - `justice-dynamics-future-engine-v1` (Justice Dynamics Future Engine v1.2 — Local Research Prototype) — productType: `Digital Product`, SKU: `MISSING`
   - `global-currency-intake-portal-daily-build-dec-21-access-kit` (Global Currency Intake Portal - Daily Build Dec 21 Access Kit) — productType: `MISSING`, SKU: `MISSING`

## CAD Payback Benchmark Table (against CA$250 One-Workflow Diagnostic)

| Scenario | Hrs/wk × Team | Rate | Annual Leak | 25% Recovery / mo | Payback (25%) | 50% Recovery / mo | Payback (50%) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Solo founder chasing quotes | 2.0 × 1 | CA$65/hr | CA$6,760 | CA$141 | ~54d | CA$282 | ~27d |
| Small shop manual order re-entry | 3.0 × 2 | CA$45/hr | CA$14,040 | CA$292 | ~26d | CA$585 | ~13d |
| Service team intake & follow-up | 4.0 × 3 | CA$55/hr | CA$34,320 | CA$715 | ~11d | CA$1,430 | ~6d |
| Contractor estimating & invoicing | 5.0 × 2 | CA$75/hr | CA$39,000 | CA$812 | ~10d | CA$1,625 | ~5d |
| Agency client onboarding handoff | 3.5 × 4 | CA$85/hr | CA$61,880 | CA$1,289 | ~6d | CA$2,578 | ~3d |
| Operations manager weekly reporting | 6.0 × 2 | CA$65/hr | CA$40,560 | CA$845 | ~9d | CA$1,690 | ~5d |
| Multi-rep CRM hygiene & triage | 4.0 × 5 | CA$50/hr | CA$52,000 | CA$1,083 | ~7d | CA$2,167 | ~4d |
| Owner-operator scheduling & billing | 2.5 × 1 | CA$95/hr | CA$12,350 | CA$257 | ~30d | CA$515 | ~15d |
