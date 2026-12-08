# T1 appearance baseline and iteration rules

Baseline captured 2026-12-08 on /guides/vps-price-extra-fees/ (Lighthouse 13.7.0, desktop, local build).

## Baseline readings
- Performance 0.75; LCP 1420.4 ms (good threshold ≤2500 ms); CLS 0 (good ≤0.1); INP not produced (headless run had no interaction).
- Accessibility 1.0; SEO 1.0.
- Weak shared-template items: unused CSS rules, unused JavaScript, FCP, Speed Index, Total Blocking Time. These are template-level, not article-body defects.

## What to inspect each iteration
- First-screen layout: hero answer above the fold on mobile; table does not overflow awkwardly.
- Type scale, line height, whitespace; mobile squeeze at 360 px.
- Color contrast on body, links, muted labels.
- Card and table rhythm across home, plan, guide pages.

## Hard rules
- Any appearance change must keep: page opens 200, CWP thresholds still met, a11y and SEO checks pass.
- Re-run the four-row web.dev audit before publishing a visual change; if it breaks openability or CWP, roll back and try again.
- No appearance change may introduce Chinese text, broken internal links, or missing canonical/sitemap entry.
