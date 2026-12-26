# ::ILANG
# Insert the generated data figures into the rendered pricing routes.
# Placement rule: the main figure sits after the first-screen answer paragraph, never before it;
# the second figure sits under the heading of the section it explains. Every drawn value comes from
# that route's own tables, so the figures are produced from the same observations the pages publish.
from pathlib import Path

FIGURES = {
    '/pricing/linode/': {
        'main': ('linode-shared-cpu-monthly-vs-backup.webp', 1200, 760,
                 "Grouped horizontal bar chart of Linode North America Shared CPU monthly caps in USD: compute runs from $5.00 for Nanode 1 GB to $1,152.00 for Linode 192 GB, with the optional instance-backup add-on from $2.00 to $240.00 beside it; checked 2026-12-26.",
                 "Compute cap and the optional backup add-on are separate monthly lines across all ten Shared CPU plans; the annual price column is Not obtained, so no prepaid bar is drawn. Source: the Shared CPU price ladder table, checked 2026-12-26."),
        'aux': ('linode-monthly-bill-by-resource-state.webp', 1200, 560,
                "Bar chart of one modelled Linode billed month in USD: $9.00 powered off with the Nanode and a 40 GB volume retained, $4.00 with the Nanode deleted and the volume kept, and $0.00 once both are deleted; checked 2026-12-26.",
                "The page's own sums: $5 compute plus $4 volume is $9 while powered off, and the retained volume alone is $4. Source: the Shutdown and deletion section, checked 2026-12-26.",
                '<h2>Shutdown and deletion: the volume is an independent service</h2>'),
        'anchor': '<h2>North America Shared CPU',
    },
    '/pricing/vultr/': {
        'main': ('vultr-vc2-monthly-and-backup.webp', 1200, 800,
                 "Horizontal bar chart of Vultr vc2 monthly prices in USD: the default monthly cap runs from $0.00 for the free plan to $640.00 for vc2-24c-96gb, with the estimated backup addition at 20% of that cap; log scale, list rates before tax, checked 2026-12-26.",
                 "Monthly cap and the page's estimated backup addition, by vc2 plan, in USD per month on a log scale. Source: the section 1 table, checked 2026-12-26."),
        'aux': ('vultr-sao-replacement-monthly.webp', 1200, 620,
                "Grouped bar chart of the same Vultr vc2 SKUs at their default price and their sao replacement price, from $5.00 versus $7.50 up to $160.00 versus $240.00 per month, with the monthly difference labelled; checked 2026-12-26.",
                "São Paulo replaces the default monthly price instead of adding to it; the difference shown is the page's own subtraction. Source: the section 2 table, checked 2026-12-26.",
                '<h2>Regional prices: replacement price, not an extra fee</h2>'),
        'anchor': '<h2>Complete vc2 Cloud Compute plans</h2>',
    },
    '/pricing/hostinger-vps/': {
        'main': ('hostinger-kvm-monthly.webp', 1200, 520,
                 "Grouped horizontal bar chart of Hostinger KVM prices in USD: the 24-month promotional monthly equivalent versus the renewal monthly equivalent, KVM 1 $6.49 vs $11.99, KVM 2 $8.99 vs $14.99, KVM 4 $12.99 vs $28.99 and KVM 8 $25.99 vs $49.99; annual price Not obtained; checked 2026-12-26 09:44 UTC.",
                 "The promotional bar covers the first 24-month term; the renewal bar is the rate the official card states for the next 24-month term. KVM 2 reads $8.99 here on the 2026-12-26 read, where an earlier 2026-11-12 snapshot had $8.79; both tables now carry the current read. Source: promotional, regular and renewal table, checked 2026-12-26 09:44 UTC."),
        'aux': ('hostinger-prepaid-cash.webp', 1200, 620,
                "Grouped bar chart of cash actually paid on Hostinger KVM in USD: the official first payment runs from $155.76 to $623.76 (KVM 2 $215.76), and the estimated cash including one renewal from $443.52 to $1,823.52 (KVM 2 $575.52); checked 2026-12-26 09:44 UTC.",
                "First payment is official; the renewal purchase and the combined cash are the page's estimates at the renewal monthly rate. The KVM 2 row uses the corrected $215.76 first payment. Source: cash-flow table, checked 2026-12-26 09:44 UTC.",
                '<h2>Cash-flow estimate: a renewal term is a whole prepaid purchase</h2>'),
        'anchor': '<h2>Current KVM ladder and checked specifications</h2>',
    },
    '/pricing/digitalocean/': {
        'main': ('digitalocean-monthly-ladder.webp', 1200, 640,
                 "Horizontal bar chart of DigitalOcean Basic Regular monthly caps in USD, from $4.00 for 512 MiB to $96.00 for 16 GiB, with each plan's hourly rate labelled.",
                 "Monthly cap per Basic Regular plan with the matching hourly rate. Source: the Basic Regular table, columns USD/hour and USD/month cap."),
        'aux': ('digitalocean-state-bill.webp', 1200, 560,
                "Bar chart of one modelled DigitalOcean month by resource state: $12.20 powered off with every resource kept, $6.20 with the Droplet destroyed and the volume plus snapshot kept, and no further charge once all three are deleted.",
                "Stopping the Droplet does not stop the volume or the snapshot; the retained resources hold the bill at $6.20. Source: the power-state table, column Resource subtotal.",
                '<h2>Off, destroyed, or fully cleaned up: follow the surviving resources</h2>'),
        'anchor': '<h2>Basic Regular plans: the price you are comparing</h2>',
    },
    '/pricing/hetzner/': {
        'main': ('hetzner-full-lineup-monthly.webp', 1200, 800,
                 "Horizontal bar chart of all sixteen Hetzner Cloud CX and CPX plans in EUR per month including IPv4, from 5.49 euro for CPX02 to 238.49 euro for CPX51, coloured by product family; log scale, checked 2026-11-13.",
                 "All sixteen published Cloud SKUs, in euro per month with IPv4 included, on a log scale and coloured by family. Source: the CX and CPX lineup tables, checked 2026-11-13."),
        'aux': ('hetzner-same-sku-locations.webp', 1200, 520,
                "Bar chart of the same CPX02 plan quoted in three locations: 5.49 euro in HEL1, 6.49 euro in FSN1 or NBG1 and 7.99 euro in SIN1, with included traffic dropping from 20 TB to 0.5 TB.",
                "One SKU, three quotes: the price and the traffic allowance move together by location. Source: the location table, checked 2026-11-13.",
                '<h2>CPX: same SKU, different location and traffic allowance</h2>'),
        'anchor': '<h2>Hetzner Cloud pricing: CX (Cost-Optimized) full lineup</h2>',
    },
    '/pricing/aws-lightsail/': {
        'main': ('lightsail-ipv4-vs-ipv6-monthly.webp', 1200, 560,
                 "Grouped bar chart of AWS Lightsail bundle prices in USD per month with IPv4 versus IPv6-only, from $5.00 versus $3.50 up to $44.00 versus $40.00, with the page's twelve-month difference labelled.",
                 "IPv4 and IPv6-only monthly prices for the same bundle, with the page's twelve-month difference. Source: the bundle table."),
        'aux': ('lightsail-state-bill.webp', 1200, 560,
                "Bar chart of one modelled Lightsail period by resource state: $12.20 while running, $8.80 with the instance deleted but disk, snapshots and detached IP kept, $5.20 once the IP is released, and no further charge after deletion.",
                "Four resources stop billing at different moments; releasing the IP is the step that removes the $3.60 static-IP line. Source: the post-deletion table.",
                '<h2>After deletion: inspect the disk, snapshot and static IP separately</h2>'),
        'anchor': '<h2>Choose the networking type before comparing prices</h2>',
    },
    '/pricing/azure-virtual-server/': {
        'main': ('azure-power-state-730h.webp', 1200, 500,
                 "Bar chart of Azure Standard_D2s_v5 compute for 730 hours at $0.096 per hour: $70.08 running, $70.08 stopped but still allocated, and $0.00 when stopped and deallocated; eastus pay-as-you-go Linux.",
                 "730 hours of compute at the published hourly rate, by power state; disks, networking and retained backups stay separate lines. Source: the power-state table."),
        'aux': ('azure-backup-meters.webp', 1200, 440,
                "Bar chart of the two Azure backup meters in USD per month: $10.00 for one protected-instance unit and $2.24 for 100 GB-month of backup data at $0.0224 per GB-month.",
                "The protected-instance unit and the stored GB are separate meters; the page states no combined total. Source: the backup table.",
                '<h2>Backup: protected-instance units and stored GB are separate</h2>'),
        'anchor': '<h2>Pay-as-you-go compute: fixed region, SKU, OS and purchase type</h2>',
    },
    '/oracle-cloud-free-tier/': {
        'main': ('oracle-a1-idle-threshold.webp', 1200, 520,
                 "Dot chart of the three published A1 idle-reclamation scenarios against the 20% line: scenario A reads 19/19/19 and stays below it, B fails on CPU at 21% and C fails on memory at 21%; percent, checked 2026-12-26.",
                 "The three tests are read together against the published 20% line; no A1 unit price is drawn because the page records it as Not obtained. Source: the idle-reclamation scenario table, checked 2026-12-26."),
        'aux': None,
        'anchor': '<h2>The free-resource budget, before you create a VM</h2>',
    },
}


def _figure(spec, eager):
    name, w, h, alt, caption = spec[0], spec[1], spec[2], spec[3], spec[4]
    loading = ' loading="eager" fetchpriority="high"' if eager else ' loading="lazy"'
    return ('<figure class="data-figure">'
            '<img src="/assets/figures/' + name + '" alt="' + alt + '" width="' + str(w) +
            '" height="' + str(h) + '"' + loading + ' decoding="async">'
            '<figcaption>' + caption + '</figcaption></figure>')


def inject_figures(output):
    """Rewrite the rendered routes in place; raise if an anchor moved so the build fails loudly."""
    out = Path(output)
    done = []
    for route, spec in FIGURES.items():
        page = out / route.strip('/') / 'index.html'
        html = page.read_text(encoding='utf-8')
        anchor = spec['anchor']
        if html.count(anchor) != 1:
            raise SystemExit('figure anchor not unique on ' + route + ': ' + anchor)
        html = html.replace(anchor, _figure(spec['main'], True) + anchor, 1)
        aux = spec.get('aux')
        if aux:
            aux_anchor = aux[5]
            if html.count(aux_anchor) != 1:
                raise SystemExit('secondary figure anchor not unique on ' + route + ': ' + aux_anchor)
            html = html.replace(aux_anchor, aux_anchor + _figure(aux, False), 1)
        if html.count('class="data-figure"') > 2:
            raise SystemExit('more than two figures on ' + route)
        page.write_text(html, encoding='utf-8')
        done.append(route)
    return done
