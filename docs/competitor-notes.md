# TOP3 structural notes (angles only; no copied wording)

Round 1, recorded 2026-12-08. Learn structure and angle; never reproduce their sentences.

## getdeploying.com
- Cross-vendor table on three fixed shapes (Small / Medium / Large) with median price per shape.
- Provider subpages split PAYG vs annual credits; list storage, object storage, load balancer, PostgreSQL, Redis, serverless and egress estimate lines; GPU hourly tables per model.
- Takeaway: fixed-shape comparison is easy to scan; per-provider extras deserve their own lines.

## vpspricetracker.com
- Very large filterable database; facets include tenancy, region, country/state, term, virtualization, OS, CPU brand, shared/dedicated CPU, RAM, disk type/size, monthly bandwidth, port speed, IPv4/IPv6/NAT, DMCA, adult, BGP, crypto-mining, stock status, reliability.
- Richest lists: cheapest by memory tier, Windows RDP, authorized.
- Takeaway: filter facets reveal what shoppers compare; our answers should name the same decision factors with verified prices.

## comparevps.com
- Normalized monthly USD cards: vendor, plan, price, RAM, vCPU Intel/AMD, SSD/NVMe, transfer, port, IPv4, region count, crypto badge, Verified.
- Value method: common price for same vCPU/RAM/disk type/size plan divided by this plan's price; 2x+ marked; method note excludes CPU speed, network, support, uptime; managed and Windows plans not scored.
- Selection checklist, glossary, FAQ; blog covers WordPress, Windows license add, crypto payment, Vultr vs DigitalOcean, NVMe vs SSD, beginner guide, cheap VPS, VPS vs VDS vs dedicated.
- Takeaway: transparent scoring method and plain-language FAQ build trust; state our own method's limits the same way.

## Our structural edge to keep
- Invoice-line decomposition, state-cost arithmetic, workload-to-shape answers, official-doc anchors with check dates, labelled scenario assumptions.

## Round 1 region view note (2026-12-15)
- The region facet competitors filter on (country/state, region) maps on our side to two separate official fields: the region's `available` flag and its `sizes` list; the public pricing table carries neither live inventory nor a per-region size list.
- Edge: keep catalog list price and region availability as two distinct lines. Live region list, per-region available sizes and any regional price difference stay Not obtained where the authenticated source was not read; non-US or EUR observations keep their own scope and are not folded into a US comparison.
