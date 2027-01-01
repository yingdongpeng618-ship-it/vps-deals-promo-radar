# ::ILANG
# ::ROLE{Publish only the reviewed Vultr article and timestamped official evidence; no other route edits.}
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE_PATH = ROOT / "data" / "vultr-vc2-2026-12-27.json"
EVIDENCE = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
CHECKED = EVIDENCE["fetched_at"]
CHECKED_LABEL = CHECKED[:10]


def _money(value):
    return f"${float(value):.2f}"


def _hourly(value):
    return f"${float(value):.3f}".rstrip("0").rstrip(".") if float(value) else "$0"


def _ladder_rows():
    rows = []
    plans = sorted(EVIDENCE["plans"], key=lambda p: (float(p["monthly_cost"]), float(p["hourly_cost"]), p["id"]))
    for plan in plans:
        rows.append(
            "<tr>"
            f'<td><code>{plan["id"]}</code></td>'
            f'<td>{plan["ram"]} MB</td>'
            f'<td>{plan["vcpu_count"]} vCPU</td>'
            f'<td>{plan["disk"]} GB {plan["disk_type"]}</td>'
            f'<td>{plan["bandwidth"]} GB</td>'
            f'<td>{_hourly(plan["hourly_cost"])}</td>'
            f'<td>{_money(plan["monthly_cost"])}</td>'
            "<td>Not obtained</td>"
            "<td>Not obtained</td>"
            "<td>Not obtained</td>"
            "<td>Not obtained</td>"
            f"<td>{CHECKED_LABEL}</td>"
            "</tr>"
        )
    return "".join(rows)


LADDER = (
    '<h2>Current vc2 Cloud Compute ladder, checked ' + CHECKED_LABEL + '</h2>'
    '<p>This ladder supplements the retained 2026-11-12 snapshot below. The public plans response was read on <time datetime="' + CHECKED + '">2026-12-27 02:09 UTC</time>; RAM is MB, disk is GB SSD, and traffic is plan bandwidth in GB. Annual/prepaid price is <strong>Not obtained</strong> from the public API and pricing pages; no annual total is derived by multiplying the monthly price by twelve. These vc2 plans are billed monthly, and the public page does not publish a separate first-year list price, a separate renewal tariff, or a list-price increase; those three cells are <strong>Not obtained</strong> and are not carried over from any domain-registration price comparison.</p>'
    '<div class="table-wrap" tabindex="0" role="region" aria-label="Vultr vc2 Cloud Compute current price ladder, scroll horizontally"><table>'
    '<thead><tr><th scope="col">Plan</th><th scope="col">Memory</th><th scope="col">vCPU</th><th scope="col">Disk</th><th scope="col">Traffic</th><th scope="col">Hourly price</th><th scope="col">Monthly price</th><th scope="col">Annual price</th><th scope="col">First-year price</th><th scope="col">Renewal price</th><th scope="col">Price increase</th><th scope="col">Checked</th></tr></thead><tbody>'
    + _ladder_rows() +
    '</tbody></table></div>'
    '<p>Source: <a href="https://api.vultr.com/v2/plans">Vultr public plans API, GET /v2/plans, vc2 records</a>; <a href="https://docs.vultr.com/reference/terraform/data-sources/plan">field units: vultr_plan Attributes Reference</a>. Catalog records do not establish live stock, account eligibility, tax-inclusive checkout, or negotiated pricing.</p>'
)

BILLING = (
    '<h2>Billing boundaries: hourly cap, traffic, storage and changes</h2>'
    '<h3>Hourly cap and powered-off billing</h3>'
    '<p>Cloud Compute, Optimized Cloud Compute and Bare Metal plans are billed up to 672 hours per month; GPU instances and Vultr VX1 Cloud Compute use a 730-hour monthly model. The minimum billing unit is one hour, and charges begin when a server is deployed whether it is powered on or off. A stopped but not destroyed instance continues to be billed for reserved resources such as compute, storage and IP address allocation. Destroying the instance is the step that stops billing for that instance; invoices are generated on the first of each month.</p>'
    '<p>Source: <a href="https://docs.vultr.com/support/platform/billing/how-am-i-billed-for-my-servers">How Am I Billed for My Servers? — hourly cap, minimum unit, stopped-but-retained resources and destruction</a>.</p>'
    '<h3>Excess outbound traffic</h3>'
    '<p>Bandwidth usage is calculated on outbound traffic; inbound traffic is not charged against the quota. The account receives a monthly free bandwidth allotment that resets each month and does not carry over; an instance contributes its bandwidth allowance by the hours it runs. Outbound traffic beyond the free, instance and purchased bandwidth quota is charged at $0.01 per GB worldwide. The account-specific remaining quota, purchased bandwidth and final invoice are <strong>Not obtained</strong> from the public page.</p>'
    '<p>Source: <a href="https://www.vultr.com/resources/faq/">Vultr FAQ — bandwidth calculation, free monthly allotment, no carryover and $0.01/GB overage</a>; <a href="https://www.vultr.com/products/regular-performance-compute/">Regular Performance Compute — consistent $0.01/GB worldwide egress overage</a>; <a href="https://docs.vultr.com/platform/billing/view-bandwidth-usage">View Bandwidth Usage — overage review in Console or API</a>.</p>'
    '<h3>Snapshots and Automatic Backups</h3>'
    '<p>Snapshots are point-in-time images created manually, billed at $0.05/GB per month for compressed snapshot size; Bare Metal instances do not support snapshots. Automatic Backups are a separate scheduled add-on: when enabled on an eligible Cloud Compute instance, the base hourly or monthly price attracts a 20% charge. Automatic Backups include the instance active file system and do not include attached Block Storage volumes; a backup can be converted to a snapshot, and schedules may be daily, every other day, weekly or monthly.</p>'
    '<p>Source: <a href="https://docs.vultr.com/products/storage/snapshots/faq.md">Snapshots FAQ — compressed-size rate, manual creation and Bare Metal limit</a>; <a href="https://docs.vultr.com/products/storage/backups/faq.md">Backups FAQ — Block Storage exclusion, backup-to-snapshot conversion and schedule choices</a>; <a href="https://docs.vultr.com/support/platform/billing/how-much-does-it-cost-to-enable-automatic-backups">Automatic Backup Costs — 20% base-price charge</a>.</p>'
    '<h3>Public terms and price changes</h3>'
    '<p>The Terms of Service reserve Vultr’s right to change prices for paid subscriptions. A pricing change becomes effective after the then-current subscription expires or terminates; Vultr does not provide price protection or refunds for promotions or price decreases. For automatic renewal, Vultr gives advance notice; if the subscription is not canceled or auto-renewal is not turned off within the notice period, it renews at the price stated in that notice. Taxes are listed separately, and the pricing overview states that list prices are indicative and subject to change. A specific historical public list-price increase announcement for these vc2 plans is <strong>Not obtained</strong>; no forum, review or community thread is used as that price-change source.</p>'
    '<p>Source: <a href="https://www.vultr.com/legal/tos/">Vultr Terms of Service — Section 3(c) paid-subscription changes, Section 6(b) pricing, Section 6(c) automatic renewal and taxes</a>; <a href="https://www.vultr.com/pricing/">Vultr Pricing overview — indicative prices, subject to change, Last updated December 10, 2026</a>.</p>'
)

SCHEMA = json.dumps(
    {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": "Vultr pricing: Cloud Compute ladder, regional prices and backup boundaries",
        "url": "https://vpscostlens.com/pricing/vultr/",
        "description": "Official-source Vultr vc2 Cloud Compute rates, hourly and monthly prices, bandwidth, regional overrides, snapshot and backup boundaries, and public billing terms.",
        "inLanguage": "en-US",
        "dateModified": CHECKED,
    },
    ensure_ascii=False,
)

SOURCES_JSON = json.dumps(
    {
        "api_url": EVIDENCE["source_url"],
        "fetched_at": CHECKED,
        "all_records": EVIDENCE["all_records"],
        "type_counts": EVIDENCE["type_counts"],
        "vc2_records": len(EVIDENCE["plans"]),
        "plans": EVIDENCE["plans"],
        "historical_snapshot": {
            "fetched_at": "2026-11-12T10:42:48.327690+00:00",
            "all_records": 140,
            "note": "Retained prior deployed snapshot. The body keeps its original vc2 rows and Sao Paulo override table; this date is historical and must not be read as today's conclusion.",
        },
        "billing_sources": [
            "https://docs.vultr.com/support/platform/billing/how-am-i-billed-for-my-servers",
            "https://www.vultr.com/resources/faq/",
            "https://www.vultr.com/products/regular-performance-compute/",
            "https://docs.vultr.com/products/storage/snapshots/faq.md",
            "https://docs.vultr.com/products/storage/backups/faq.md",
            "https://docs.vultr.com/support/platform/billing/how-much-does-it-cost-to-enable-automatic-backups",
            "https://www.vultr.com/legal/tos/",
            "https://www.vultr.com/pricing/",
        ],
        "not_obtained": [
            "Annual or prepaid vc2 list price",
            "Separate renewal tariff for vc2 plans",
            "Tax-inclusive checkout total",
            "Account-specific credits, eligibility or live inventory",
            "Final invoice rounding",
            "Specific historical public vc2 list-price increase announcement",
        ],
    },
    ensure_ascii=False,
    indent=2,
)


def publish_vultr_article(output):
    target = Path(output) / "pricing" / "vultr"
    target.mkdir(parents=True, exist_ok=True)
    html = ARTICLE.replace("</head>", '<script type="application/ld+json">' + SCHEMA + "</script></head>", 1)
    html = html.replace('<h2>Complete vc2 Cloud Compute plans</h2>', LADDER + '<h2>Complete vc2 Cloud Compute plans</h2>', 1)
    html = html.replace('<h2>Field-level sources and freshness</h2>', BILLING + '<h2>Field-level sources and freshness</h2>', 1)
    (target / "index.html").write_text(html, encoding="utf-8")
    (target / "page.css").write_text(STYLES, encoding="utf-8")
    (target / "sources.json").write_text(SOURCES_JSON, encoding="utf-8")
    return ("/pricing/vultr/", CHECKED)

ARTICLE = '<!doctype html><html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vultr pricing: Cloud Compute ladder, regional prices and backup boundaries | VPS Cost Lens</title><meta name="description" content="Official-source Vultr vc2 Cloud Compute hourly and monthly rates, bandwidth, regional overrides, snapshot and backup boundaries, and public billing terms."><link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="canonical" href="https://vpscostlens.com/pricing/vultr/"><link rel="stylesheet" href="./page.css"></head><body><header><a href="/">VPS Cost Lens</a><span>Official-source price index</span></header><main><h1>vultr pricing</h1>\n<p>Vultr&#x27;s <code>vc2-1c-1gb</code> lists a default price of <strong>$5.00/month</strong> [P2.monthly_cost] or <strong>$0.007/hour</strong> [P2.hourly_cost], with <strong>1024 GB</strong> of plan bandwidth [P2.bandwidth]. Its <code>sao</code> regional price is <strong>$7.50/month</strong> [P2.location_cost.sao.monthly_cost]. The regional price replaces the default price; it is not an extra charge added on top. With Automatic Backups enabled, the corresponding monthly base-plus-backup estimates are <strong>$6.00</strong> and <strong>$9.00</strong> respectively [default or regional monthly × (1 + B)]. These are Cloud Compute catalog rates, not a claim about Vultr&#x27;s cheapest product or a final invoice.</p>\n<h2>Complete vc2 Cloud Compute plans</h2>\n<p>The table below is the retained 2026-11-12 historical snapshot. Its old retrieval time is historical context; an omitted field there must not be treated as a current conclusion. All amounts are USD. Default prices remain separate from regional overrides. Backup amounts are calculated estimates for an eligible instance with Automatic Backups enabled; they are not additional API price fields.</p>\n<div class="table-wrap"><table><tr><th>Plan</th><th>Default monthly</th><th>Default hourly</th><th>Plan bandwidth</th><th>Backup addition on default monthly base</th></tr><tr><td><code>vc2-1c-0.5gb-free</code> [P4.id]</td><td>$0.00 [P4.monthly_cost]</td><td>$0 [P4.hourly_cost]</td><td>0 GB [P4.bandwidth]</td><td>$0.00/month, estimate [P4.monthly_cost × B]</td></tr><tr><td><code>vc2-1c-0.5gb-v6</code> [P5.id]</td><td>$2.50 [P5.monthly_cost]</td><td>$0.003 [P5.hourly_cost]</td><td>512 GB [P5.bandwidth]</td><td>$0.50/month, estimate [P5.monthly_cost × B]</td></tr><tr><td><code>vc2-1c-0.5gb</code> [P1.id]</td><td>$3.50 [P1.monthly_cost]</td><td>$0.005 [P1.hourly_cost]</td><td>512 GB [P1.bandwidth]</td><td>$0.70/month, estimate [P1.monthly_cost × B]</td></tr><tr><td><code>vc2-1c-1gb</code> [P2.id]</td><td>$5.00 [P2.monthly_cost]</td><td>$0.007 [P2.hourly_cost]</td><td>1024 GB [P2.bandwidth]</td><td>$1.00/month, estimate [P2.monthly_cost × B]</td></tr><tr><td><code>vc2-1c-2gb</code> [P3.id]</td><td>$10.00 [P3.monthly_cost]</td><td>$0.014 [P3.hourly_cost]</td><td>2048 GB [P3.bandwidth]</td><td>$2.00/month, estimate [P3.monthly_cost × B]</td></tr><tr><td><code>vc2-2c-2gb</code> [P6.id]</td><td>$15.00 [P6.monthly_cost]</td><td>$0.021 [P6.hourly_cost]</td><td>3072 GB [P6.bandwidth]</td><td>$3.00/month, estimate [P6.monthly_cost × B]</td></tr><tr><td><code>vc2-2c-4gb</code> [P7.id]</td><td>$20.00 [P7.monthly_cost]</td><td>$0.027 [P7.hourly_cost]</td><td>3072 GB [P7.bandwidth]</td><td>$4.00/month, estimate [P7.monthly_cost × B]</td></tr><tr><td><code>vc2-4c-8gb</code> [P8.id]</td><td>$40.00 [P8.monthly_cost]</td><td>$0.055 [P8.hourly_cost]</td><td>4096 GB [P8.bandwidth]</td><td>$8.00/month, estimate [P8.monthly_cost × B]</td></tr><tr><td><code>vc2-6c-16gb</code> [P9.id]</td><td>$80.00 [P9.monthly_cost]</td><td>$0.11 [P9.hourly_cost]</td><td>5120 GB [P9.bandwidth]</td><td>$16.00/month, estimate [P9.monthly_cost × B]</td></tr><tr><td><code>vc2-8c-32gb</code> [P10.id]</td><td>$160.00 [P10.monthly_cost]</td><td>$0.219 [P10.hourly_cost]</td><td>6144 GB [P10.bandwidth]</td><td>$32.00/month, estimate [P10.monthly_cost × B]</td></tr><tr><td><code>vc2-16c-64gb</code> [P11.id]</td><td>$320.00 [P11.monthly_cost]</td><td>$0.438 [P11.hourly_cost]</td><td>10240 GB [P11.bandwidth]</td><td>$64.00/month, estimate [P11.monthly_cost × B]</td></tr><tr><td><code>vc2-24c-96gb</code> [P12.id]</td><td>$640.00 [P12.monthly_cost]</td><td>$0.877 [P12.hourly_cost]</td><td>15360 GB [P12.bandwidth]</td><td>$128.00/month, estimate [P12.monthly_cost × B]</td></tr></table></div>\n<p>Data source: official Vultr API · 2026-11-12 10:42 UTC · <a href="https://api.vultr.com/v2/plans">GET /v2/plans</a>. Backup multiplier: <a href="https://docs.vultr.com/support/platform/billing/how-much-does-it-cost-to-enable-automatic-backups">B, official documentation, opening body paragraph</a>.</p>\n<p>This table includes all 12 records whose API <code>type</code> is <code>vc2</code> in this fetch, sorted by default monthly price. All pages of the response were checked. Catalog records, including IDs ending in <code>-free</code> or <code>-v6</code>, do not establish eligibility or live availability. Backup additions apply only if the instance is eligible and backups are enabled; the arithmetic is not an eligibility confirmation. Bandwidth is the plan field in GB; it is not a statement of the account&#x27;s combined allowance or a guarantee of transfer available for a partial billing period. Unit definitions: <a href="https://docs.vultr.com/reference/terraform/data-sources/plan">Attributes Reference, bandwidth and monthly_cost</a>.</p>\n<h2>Regional prices: replacement price, not an extra fee</h2>\n<p>The table reproduces numeric <code>location_cost</code> records for the vc2 plans. Regions are ranked by the largest absolute monthly difference from the default price of the same plan. This fetch contains only 1 distinct region code with numeric override prices: <code>sao</code>. Other region columns are omitted; they cannot be filled from this response. Region codes are kept exactly as returned. A regional price is shown in its own column; the calculated difference is not another charge to add to that regional price.</p>\n<div class="table-wrap"><table><tr><th>Plan</th><th>Default USD: month / hour</th><th>sao replacement USD: month / hour; monthly difference</th></tr><tr><td><code>vc2-1c-1gb</code> [P2.id]</td><td>$5.00 / $0.007 [P2.monthly_cost / P2.hourly_cost]</td><td>$7.50 / $0.01 [P2.location_cost.sao.monthly_cost / P2.location_cost.sao.hourly_cost]<br>Monthly difference: $2.50, estimate [P2.location_cost.sao.monthly_cost − P2.monthly_cost]</td></tr><tr><td><code>vc2-1c-2gb</code> [P3.id]</td><td>$10.00 / $0.014 [P3.monthly_cost / P3.hourly_cost]</td><td>$15.00 / $0.021 [P3.location_cost.sao.monthly_cost / P3.location_cost.sao.hourly_cost]<br>Monthly difference: $5.00, estimate [P3.location_cost.sao.monthly_cost − P3.monthly_cost]</td></tr><tr><td><code>vc2-2c-2gb</code> [P6.id]</td><td>$15.00 / $0.021 [P6.monthly_cost / P6.hourly_cost]</td><td>$22.50 / $0.031 [P6.location_cost.sao.monthly_cost / P6.location_cost.sao.hourly_cost]<br>Monthly difference: $7.50, estimate [P6.location_cost.sao.monthly_cost − P6.monthly_cost]</td></tr><tr><td><code>vc2-2c-4gb</code> [P7.id]</td><td>$20.00 / $0.027 [P7.monthly_cost / P7.hourly_cost]</td><td>$30.00 / $0.041 [P7.location_cost.sao.monthly_cost / P7.location_cost.sao.hourly_cost]<br>Monthly difference: $10.00, estimate [P7.location_cost.sao.monthly_cost − P7.monthly_cost]</td></tr><tr><td><code>vc2-4c-8gb</code> [P8.id]</td><td>$40.00 / $0.055 [P8.monthly_cost / P8.hourly_cost]</td><td>$60.00 / $0.082 [P8.location_cost.sao.monthly_cost / P8.location_cost.sao.hourly_cost]<br>Monthly difference: $20.00, estimate [P8.location_cost.sao.monthly_cost − P8.monthly_cost]</td></tr><tr><td><code>vc2-6c-16gb</code> [P9.id]</td><td>$80.00 / $0.11 [P9.monthly_cost / P9.hourly_cost]</td><td>$120.00 / $0.164 [P9.location_cost.sao.monthly_cost / P9.location_cost.sao.hourly_cost]<br>Monthly difference: $40.00, estimate [P9.location_cost.sao.monthly_cost − P9.monthly_cost]</td></tr><tr><td><code>vc2-8c-32gb</code> [P10.id]</td><td>$160.00 / $0.219 [P10.monthly_cost / P10.hourly_cost]</td><td>$240.00 / $0.329 [P10.location_cost.sao.monthly_cost / P10.location_cost.sao.hourly_cost]<br>Monthly difference: $80.00, estimate [P10.location_cost.sao.monthly_cost − P10.monthly_cost]</td></tr></table></div>\n<p>Data source: official Vultr API · 2026-11-12 10:42 UTC · <a href="https://api.vultr.com/v2/plans">GET /v2/plans</a>; differences are calculated from the cited fields.</p>\n<p>An empty <code>location_cost</code> object does not establish a zero charge, regional availability or an N/A billing rule. No regional price is invented from an empty object. The <code>locations</code> list is catalog metadata, not a live stock check.</p>\n<h2>Automatic Backups: the source sentence and the calculation</h2>\n<p>Vultr&#x27;s <strong>How Much Does It Cost to Enable Automatic Backups?</strong>, opening body paragraph, states:</p>\n<blockquote>Enabling Automatic Backups on a Vultr instance incurs an additional 20% charge based on the instance’s base hourly or monthly price.</blockquote>\n<p><a href="https://docs.vultr.com/support/platform/billing/how-much-does-it-cost-to-enable-automatic-backups">B: Vultr backup-cost documentation, opening body paragraph</a>. The next body paragraph limits the charge to eligible instances with the feature enabled; the following paragraph says backup fees are prorated by instance uptime.</p>\n<p><strong>Calculated estimates for <code>vc2-1c-1gb</code>, using the listed monthly bases:</strong></p>\n<ul>\n<li>Default backup addition: $5.00 [P2.monthly_cost] × 20% [B] = <strong>$1.00/month, estimate</strong>.</li>\n<li>Default base plus backup: $5.00 + $1.00 = <strong>$6.00/month, estimate</strong> [preceding formula].</li>\n<li><code>sao</code> backup addition: $7.50 [P2.location_cost.sao.monthly_cost] × 20% [B] = <strong>$1.50/month, estimate</strong>.</li>\n<li><code>sao</code> base plus backup: $7.50 + $1.50 = <strong>$9.00/month, estimate</strong> [preceding formula].</li>\n</ul>\n<p>These estimates cover only the listed base and the documented backup percentage. They do not estimate an entire invoice or imply that unlisted costs are zero.</p>\n<h2>Audit check: keep hourly and monthly calculations separate</h2>\n<p>Do not reconstruct a listed hourly price by dividing a monthly price. For <code>vc2-1c-2gb</code>, the API independently returns <strong>$10.00/month</strong> [P3.monthly_cost] and <strong>$0.014/hour</strong> [P3.hourly_cost]. For an eligible instance, applying the documented backup percentage to that hourly base gives $0.014 × 20% = <strong>$0.0028/hour estimated backup addition</strong>, and $0.014 + $0.0028 = <strong>$0.0168/hour estimated base plus backup</strong> [P3.hourly_cost and B]. This calculation is not a separately quoted Vultr rate or a prediction of invoice rounding.</p>\n<h2>Field-level sources and freshness</h2>\n<ul>\n<li><a href="https://api.vultr.com/v2/plans">Vultr public plans API</a>. Select each <code>plans[]</code> record by its exact <code>id</code>, not array position: P1 = <code>vc2-1c-0.5gb</code>; P2 = <code>vc2-1c-1gb</code>; P3 = <code>vc2-1c-2gb</code>; P4 = <code>vc2-1c-0.5gb-free</code>; P5 = <code>vc2-1c-0.5gb-v6</code>; P6 = <code>vc2-2c-2gb</code>; P7 = <code>vc2-2c-4gb</code>; P8 = <code>vc2-4c-8gb</code>; P9 = <code>vc2-6c-16gb</code>; P10 = <code>vc2-8c-32gb</code>; P11 = <code>vc2-16c-64gb</code>; P12 = <code>vc2-24c-96gb</code>. Labels identify the exact property of that record. B remains the documented backup percentage.</li>\n<li><a href="https://docs.vultr.com/support/platform/billing/how-much-does-it-cost-to-enable-automatic-backups">B: Automatic Backup Costs</a>, opening body paragraph: backup percentage; subsequent body paragraphs: eligibility and proration.</li>\n<li><a href="https://docs.vultr.com/reference/terraform/data-sources/plan">Field units: vultr_plan, Attributes Reference</a>: <code>bandwidth</code> is GB and <code>monthly_cost</code> is USD per month.</li>\n<li>API retrieval: <strong>2026-11-12 10:42 UTC</strong>. The saved response, rather than any third-party table, is the input for every displayed plan figure. Prices and catalog entries may change after retrieval.</li>\n</ul>\n<p>No fields are labelled N/A. Unverified billing details are omitted rather than treated as inapplicable.</p><p><a href="./sources.json">Download the timestamped source records</a></p></main><footer>VPS Cost Lens · Independent price research</footer></body></html>'

STYLES = '*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#dce6f4;font:16px/1.7 system-ui,sans-serif}header,main,footer{max-width:1120px;margin:auto;padding:28px}header{display:flex;justify-content:space-between;border-bottom:1px solid #263449}header>a{font-weight:800;font-size:22px}header span,footer{color:#9caec6}a{color:#8bd5ef;text-underline-offset:4px}h1{font-size:clamp(36px,7vw,64px);letter-spacing:-.04em;line-height:1.1;color:#fff}h2{margin-top:52px;line-height:1.25;color:#fff}main>p:first-of-type{font-size:21px;padding:26px;background:#14243b;border-left:4px solid #7bd8c5;border-radius:8px}code{font-size:.85em;color:#abdace;overflow-wrap:anywhere}strong{color:#fff}.table-wrap{overflow-x:auto;border:1px solid #30415a;border-radius:12px}table{border-collapse:collapse;width:100%;min-width:760px;font-size:14px}td,th{padding:18px;text-align:left;border-bottom:1px solid #30415a;vertical-align:top}th{color:#fff;background:#1c304a}tr:last-child td{border-bottom:0}blockquote{margin:24px 0;padding:20px 26px;border-left:3px solid #8bd5ef;background:#14243b}li{margin:14px 0}footer{border-top:1px solid #263449;font-size:14px}@media(max-width:600px){header,main,footer{padding:20px}header span{display:none}main>p:first-of-type{font-size:18px;padding:18px}h2{font-size:25px}}'
