"""Publish the AWS Lightsail current price-boundary guide and retain the 2026-11-13 snapshot."""
from pathlib import Path
from html import escape
from string import Template
import json

from config import ROOT
from linode_article import publish_document, add_provider_link

EVIDENCE_PATH = ROOT / 'data' / 'lightsail-general-purpose-2026-12-28.json'
LEGACY_PATH = ROOT / 'data' / 'lightsail-legacy-2026-11-13.json'
EVIDENCE = json.loads(EVIDENCE_PATH.read_text(encoding='utf-8'))
LEGACY = json.loads(LEGACY_PATH.read_text(encoding='utf-8'))
CHECKED = EVIDENCE['fetched_at']
CHECKED_LABEL = EVIDENCE['checked_label']
CHECKED_DATE = '2026-12-28'


def _ladder_rows():
    rows = []
    for plan in EVIDENCE['plans']:
        hourly = '$' + escape(plan['hourly_price']) if plan['hourly_price'] != 'Not obtained' else 'Not obtained'
        monthly = '$' + escape(plan['monthly_price'])
        rows.append(
            '<tr data-source-url="' + escape(plan['source_url']) + '">'
            '<th scope="row">' + escape(plan['model']) + '</th>'
            '<td>' + escape(plan['memory']) + '</td>'
            '<td>' + escape(plan['vcpu']) + '</td>'
            '<td>' + escape(plan['disk']) + '</td>'
            '<td>' + escape(plan['transfer']) + '</td>'
            '<td>' + hourly + '</td>'
            '<td>' + monthly + '</td>'
            '<td>Not obtained</td>'
            '<td>' + CHECKED_DATE + '</td>'
            '</tr>'
        )
    return ''.join(rows)


LADDER = (
    '<h2>Current Linux/Unix General Purpose ladder, checked 2026-12-28</h2>'
    '<p>This ladder supplements the retained 2026-11-13 snapshot below. The official Lightsail pricing page was read on <time datetime="' + CHECKED + '">' + CHECKED_LABEL + '</time>. Scope: Linux/Unix, General Purpose, bundles with a public IPv4 address. Windows Server, IPv6-only, Memory Optimized, Compute Optimized, Lightsail for Research, managed databases, container services and object storage are outside this table. Annual or prepaid bundle price is <strong>Not obtained</strong> for every row; no annual total is derived by multiplying the monthly price by twelve. Catalog rows do not establish live stock, regional availability, account credits or a tax-inclusive checkout quote.</p>'
    '<div class="table-wrap" tabindex="0" role="region" aria-label="AWS Lightsail General Purpose current price ladder, scroll horizontally"><table>'
    '<thead><tr><th scope="col">Plan</th><th scope="col">Memory</th><th scope="col">vCPU</th><th scope="col">Disk</th><th scope="col">Traffic</th><th scope="col">Hourly price</th><th scope="col">Monthly price</th><th scope="col">Annual price</th><th scope="col">Checked</th></tr></thead><tbody>'
    + _ladder_rows() +
    '</tbody></table></div>'
    '<p>The first three cards carry the pricing page’s vCPU*** footnote: virtual servers created on or before June 29, 2023 have 1 vCPU. Source: <a href="https://aws.amazon.com/lightsail/pricing/">Amazon Lightsail pricing, Virtual servers → Bundles with public IPv4 address → Linux/Unix → General Purpose</a>; <a href="./sources.json">timestamped source record</a>.</p>'
)

BILLING = (
    '<h2>Billing boundaries: shutdown, traffic, snapshots and changes</h2>'
    '<h3>Hourly cap, minimum unit, shutdown versus deletion</h3>'
    '<p>Ordinary Lightsail instances remain chargeable while stopped; billing continues until the instance is deleted. The public billing FAQ describes an hourly on-demand basis capped at the maximum monthly plan cost, and deletion before month-end charges prorated hours used. The public docs do not state a sub-hour rounding rule for these bundles, so that smaller minimum unit is <strong>Not obtained</strong>. Stopping powers down the instance and releases its public IPv4 address; deleting is destructive. Unless a snapshot exists, instance data cannot be recovered, the public and private IP addresses are released, and a static IPv4 detaches but remains in the account.</p>'
    '<p>Source: <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-frequently-asked-questions-faq-billing-and-account-management.html">Billing and account management → When am I getting charged for a plan?</a>; <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-instances.html">Instances → What is the difference between stopping and deleting my instance?</a>. Checked ' + CHECKED_LABEL + '.</p>'
    '<h3>Excess outbound traffic</h3>'
    '<p>Both inbound and outbound traffic count toward the bundle allowance, but after the allowance is exceeded only qualifying outbound traffic is charged. In US East (Ohio), US East (N. Virginia), US West (Oregon), Canada (Central) and listed EU locations, the instance overage rate is $0.09/GB; other regions publish their own rates. The public documentation does not state a per-instance overage spending cap; account-level purchase limits, credits and final invoice rounding are <strong>Not obtained</strong>. View NetworkIn and NetworkOut on the instance Metrics tab in the Lightsail console.</p>'
    '<p>Source: <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-data-transfer-allowance.html">Data transfer in Lightsail → chargeable traffic, regional rates and allowance aggregation</a>; <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-viewing-instance-health-metrics.html">Monitor Lightsail instance performance with metrics → Metrics tab, NetworkIn and NetworkOut</a>. Checked ' + CHECKED_LABEL + '.</p>'
    '<h3>Snapshots and automatic snapshots</h3>'
    '<p>Manual and automatic snapshot storage costs $0.05/GB-month. Enabling automatic snapshots is free; you pay only for the actual storage used by snapshot copies. Automatic snapshots run daily and keep the seven most recent. A specific automatic snapshot must be copied as a manual snapshot before it can survive replacement. Manual snapshots remain until you choose to delete them; automatic snapshots are deleted with the instance unless kept as manual. Separately provisioned block storage costs $0.10/GB-month.</p>'
    '<p>Source: <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-snapshots.html">Manual and automatic snapshots → retention and billing</a>; <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-frequently-asked-questions-faq-billing-and-account-management.html">Billing and account management → snapshots and block storage</a>; <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-instances.html">Instances → automatic snapshots and deletion</a>. Checked ' + CHECKED_LABEL + '.</p>'
    '<h3>Public terms and price changes</h3>'
    '<p>The AWS Customer Agreement Section 3.1 says fees for a new service or feature are effective when posted unless otherwise stated; increases or new fees for existing services require at least 30 days’ prior notice. The public agreement does not provide a Lightsail-specific renewal tariff or a Lightsail-specific historical price-change announcement; those are <strong>Not obtained</strong>. Taxes are separate from the listed USD prices.</p>'
    '<p>Source: <a href="https://aws.amazon.com/agreement/app/?language=en_US">AWS Customer Agreement → Section 3.1 Service Fees</a>; <a href="https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-frequently-asked-questions-faq-billing-and-account-management.html">Billing and account management → legal terms of use</a>. Checked ' + CHECKED_LABEL + '.</p>'
)

CURRENT_ANSWER = (
    '<p>Linux/Unix General Purpose bundles with public IPv4 list <strong>$5–$1,764 per month</strong> across the 11 shapes checked on 2026-12-28. The 0.5 GB entry is $5/month, with the official billing FAQ listing $0.0067/hour; other bundle hourly rates and every annual/prepaid price are <strong>Not obtained</strong>. A stopped ordinary Lightsail instance still bills until deletion; excess qualifying outbound traffic is $0.09/GB in US Ohio and several listed regions. Snapshot storage is $0.05/GB-month. These are USD list rates before tax, account credits and regional checkout terms.</p>'
)

LEGACY_MARKER = '<h2>Choose the networking type before comparing prices</h2>'
legacy_head, legacy_rest = LEGACY['body'].split(LEGACY_MARKER, 1)
legacy_answer = '<p>' + legacy_head.split('<p>', 1)[1]
HISTORICAL_NOTE = (
    '<h2>Retained 2026-11-13 snapshot and earlier calculations</h2>'
    '<p><em>Historical snapshot checked 2026-11-13 04:06 UTC. Its five small IPv4/IPv6-only cards, break-even scenarios and resource budgets are preserved for audit; do not read them as today’s conclusion.</em></p>'
)


def publish_lightsail_articles(output, cfg):
    route = '/pricing/aws-lightsail/'
    title = 'AWS Lightsail pricing: General Purpose ladder, transfer and snapshot boundaries | ' + cfg['brand']
    description = 'Official-source AWS Lightsail Linux/Unix General Purpose monthly rates, stopped-instance billing, outbound transfer overage, snapshot storage, deletion retention and price-change terms.'
    url = cfg['base_url'] + route
    body = (
        '<h1>AWS Lightsail pricing</h1>' + CURRENT_ANSWER + LADDER + BILLING +
        HISTORICAL_NOTE + legacy_answer + LEGACY_MARKER + legacy_rest
    )
    schema = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': title,
        'url': url,
        'description': description,
        'inLanguage': 'en-US',
        'dateModified': CHECKED,
    }, ensure_ascii=False)
    document = Template((ROOT / 'templates/base.html').read_text(encoding='utf-8')).substitute(
        title=escape(title),
        description=escape(description),
        brand=escape(cfg['brand']),
        canonical='<link rel="canonical" href="' + escape(url) + '">' if cfg['base_url'] else '<meta name="robots" content="noindex">',
        schema=schema,
        url=escape(url),
        image=escape(cfg['base_url'] + '/assets/og.png'),
        asset_version='guide',
        body=body,
        repository=escape(cfg['repository_url']),
    )
    target = Path(output) / route.strip('/')
    target.mkdir(parents=True, exist_ok=True)
    (target / 'index.html').write_text(document, encoding='utf-8')
    (target / 'sources.json').write_text(json.dumps(EVIDENCE, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    hub_route = '/provider-guides/aws-lightsail/'
    pages = [
        (route, CHECKED),
        publish_document(output, cfg, hub_route, 'AWS Lightsail source index', 'Official pricing and billing sources for the AWS Lightsail guide.', LEGACY['hub'], LEGACY['checked']),
    ]
    add_provider_link(output, hub_route, 'AWS Lightsail')
    return pages
