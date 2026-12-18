# Round 1 benchmark gap queue — keyword `vps cost`

- Locked keyword: `vps cost` (en-US, geo US). TOP3 locked: getdeploying.com, vpspricetracker.com, comparevps.com. Do not change during this 28-day round.
- Site: https://vpscostlens.com/. Sources of truth: GSC (index/clicks/ranking), GA4 (visitors). No estimates.

## Reading scope (recorded honestly; not all 30 pages read)

| Site | Read page by page | Not read page by page (catalog entries same type) |
|---|---|---|
| getdeploying.com | /reference/compute-prices; /oracle-cloud | Other provider subpages, /gpus/<model> routes; sitemap 403 |
| vpspricetracker.com | Home; /providers | /provider/<Name>/vps and /server subpages; no sitemap |
| comparevps.com | Home; /vps; /cheap-servers; /how-to-compare; /blog | /vps /dedicated /gpu /windows-servers /crypto-servers /storage /deals and /hosting/<provider> subpages |

## Gap queue (largest first; one gap per article)

1. **Bill composition breakdown**: extras beyond headline price (IPv4, backups, transfer overage, block storage, snapshots, OS license, tax) with per-field official anchors. — Published: /guides/vps-price-extra-fees/ (2026-12-08).
2. **Hourly billing, monthly cap, shutdown, deletion**: reproducible state-cost arithmetic with official billing-doc paragraphs. — Published: /guides/vps-hourly-billing-cap-shutdown-deletion/ (2026-12-09).
3. **Cost by workload**: blog, small site, game server, database, small app → which shape → verified official monthly price. — Published: /guides/vps-cost-by-workload-shape/ (2026-12-13; editorial workload-to-shape mapping over the seven verified shared-CPU plans; game-server and database rows flagged on-paper lower bounds with dedicated/optimized tiers Not obtained).
4. **Monthly vs annual prepayment arithmetic**: 12-month cash flow, renewal drop-off, balance vs service term. — Published: /guides/monthly-vs-annual-vps-prepayment/ (2026-12-14; monthly x12 compute totals reproduced over the seven verified DigitalOcean Basic Regular plans; annual prepay prices, prepay discounts, unused-balance refunds and other-provider renewal tariffs Not obtained; Hostinger 24-month promo-to-renewal drop-off reused from an earlier repo check).
5. **$ / GB RAM, $ / GB SSD derived efficiency**: formula and scope stated; excludes network/support/uptime scoring. — Published: /low-cost-vps-server/ (2026-12-13; per-GiB RAM and disk unit columns with stated limits; entry-tier five-provider comparison also in that page).
6. **US-region view**: US-region price and extras; unverified regions marked Not obtained. — Published: /guides/us-region-vps-cost/ (2026-12-15; seven DigitalOcean Basic Regular USD list prices reused from the 2026-12-15 snapshot; live US data-center list, per-region available sizes, regional price difference and other-provider US-region rates Not obtained; older non-US/EUR observations kept their own scope).
7. **Cost-style question-and-answer blocks**: pick questions from content/ammo/questions.md, one block per question. — Published: /guides/vps-cost-questions/ (2026-12-16; transfer, backups, block storage, IPv4, OS license and tax direct-answer blocks with deep links; usage-based backup tiers and detached-volume billing added from 2026-12-16 official reads).
8. **Free tier → paid entry**: limits, reclamation conditions, upgrade path. — Published: /guides/free-vps-paid-entry-limits/ (2026-12-17; Oracle-only free-tier evidence re-checked 2026-12-17 across Always Free Resources, Free Tier overview and FAQ; four independent stop clocks and upgrade mechanics; Oracle paid unit rates Not obtained; paid entry floor uses DigitalOcean snapshot cells only, cross-provider and not an Oracle quote; links to the existing /oracle-cloud-free-tier/ provider page rather than repeating it).
9. **Upgrade ladder**: adjacent-tier price and spec change within one provider. — Published: /guides/vps-upgrade-ladder/ (2026-12-18; six adjacent DigitalOcean Basic Regular deltas from the 2026-12-17/18 snapshot, bundled-resource attribution caveat, percentage-backup feedback and official resize/disk-irreversibility mechanics; other-provider ladders and resize proration Not obtained).

## Evidence rules

- Numbers only from official pages or existing verified observations in this repo; unobtained items labelled Not obtained.
- Do not copy TOP3 wording; learn structure and angle only.
- Each article: first screen answers the question; exclusive ≥30%; no Chinese traces, no video title/channel name; one gap.
