# ::ILANG
# [TYPE:code][PROJECT:vps-deals]
# Build-time generator for public agent-discovery artifacts.
# Source of truth: the generated static site in site/ plus data/offers.json.
# It only writes public, read-only machine resources. No secrets, no auth stubs.
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SKILL_NAME = "vps-lookup"
SKILL_VERSION = "1.0.0"


def _clean_text(fragment: str) -> str:
    fragment = re.sub(r"(?is)<(script|style|svg|noscript)[^>]*>.*?</\1>", " ", fragment)
    fragment = re.sub(r"(?i)<br\s*/?>", "\n", fragment)
    fragment = re.sub(
        r"(?i)</(p|div|section|li|tr|h[1-6]|table|thead|tbody|ul|ol|header|footer|blockquote)>",
        "\n",
        fragment,
    )
    fragment = re.sub(r"(?i)<li[^>]*>", "- ", fragment)
    text = re.sub(r"(?s)<[^>]+>", "", fragment)
    text = html.unescape(text)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    out = []
    blank = False
    for ln in lines:
        if not ln:
            if not blank and out:
                out.append("")
            blank = True
        else:
            out.append(ln)
            blank = False
    return "\n".join(out).strip()


def _extract_page(html_text: str, path: str, base: str) -> dict:
    title = ""
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", html_text)
    if m:
        title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    desc = ""
    m = re.search(r'(?is)<meta[^>]+name="description"[^>]+content="([^"]*)"', html_text)
    if m:
        desc = html.unescape(m.group(1)).strip()
    main = ""
    m = re.search(r'(?is)<main[^>]*id="main"[^>]*>(.*?)</main>', html_text)
    if m:
        main = m.group(1)
    h1 = ""
    m = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", main)
    if m:
        h1 = _clean_text(m.group(1))
    headings = []
    for hm in re.finditer(r"(?is)<h([23])[^>]*>(.*?)</h\1>", main):
        t = _clean_text(hm.group(2))
        if t:
            headings.append(t)
    text = _clean_text(main)
    if len(text) > 30000:
        text = text[:30000].rstrip() + "\n\n[truncated for index size; read the page for full content]"
    return {
        "path": path,
        "url": base + path,
        "title": title,
        "description": desc,
        "h1": h1,
        "headings": headings[:60],
        "text": text,
    }


def build_content_index(out: Path, base: str, fetched_at: str) -> dict:
    pages = []
    for idx in sorted(out.rglob("index.html")):
        rel = idx.relative_to(out)
        if rel.parts and rel.parts[0].startswith("."):
            continue
        path = "/" if str(rel) == "index.html" else "/" + str(rel.parent).replace("\\", "/") + "/"
        try:
            raw = idx.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        pages.append(_extract_page(raw, path, base))
    index = {
        "schema": "vpscostlens-content-index/1.0",
        "generated_at": fetched_at,
        "origin": base,
        "page_count": len(pages),
        "pages": pages,
    }
    target = out / "ai" / "data"
    target.mkdir(parents=True, exist_ok=True)
    (target / "content-index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return index


def agent_guide_markdown(base: str, repo: str, fetched_at: str, page_count: int) -> str:
    return f"""# VPS Cost Lens — agent guide

VPS Cost Lens is an independent, English-language reference for **official VPS list prices, reproducible cost calculations and billing terms**. It is not a checkout, does not sell plans, and does not claim real-time inventory or personalized quotes.

- Origin: {base}
- Source repository: {repo}
- Price observations fetched at: {fetched_at}
- Indexed public pages in the bundled search index: {page_count}

## What agents can retrieve

1. **Read a page as Markdown.** Send `Accept: text/markdown` to any public HTML URL (for example `{base}/` or a `/guides/...` page). The default response for browsers remains HTML. Markdown responses carry `Content-Type: text/markdown` and `Vary: Accept`.
2. **Search structured content.** `GET {base}/api/search?q=<keywords>&limit=8` returns JSON with `title`, `url`, `description` and a relevant `excerpt` per match. Empty queries return `400`; a query with no matches returns `200` with an empty `results` array.
3. **Use the read-only MCP server.** Streamable HTTP endpoint `{base}/mcp`, protocol version `2025-06-18`. Tools:
   - `search_vps_cost_content` — same search as the JSON API.
   - `get_page_markdown` — fetch one same-origin page path as Markdown (paths only; no arbitrary external URLs).
4. **Discovery documents.**
   - API catalog (RFC 9727): `{base}/.well-known/api-catalog`
   - OpenAPI: `{base}/openapi.json`
   - MCP server card: `{base}/.well-known/mcp/server-card.json`
   - Agent skills index: `{base}/.well-known/agent-skills/index.json`
   - ARD manifest: `{base}/.well-known/ai-catalog.json`
   - This guide: `{base}/ai/` (Markdown) and `{base}/ai/agent-guide.md`

## Data scope and limitations

- Prices are provider-published **list prices** in the stated currency and observation window. They are not invoices, guarantees, regional quotes, or availability confirmations.
- Taxes, public IPv4, backups, snapshots, transfer overages, hourly caps, renewal/annual terms and credits can change the final bill and are handled separately in the relevant guides.
- Observations older than the configured freshness window are removed from generated plan tables. Guide prose may retain dated analysis; preserve its “checked” dates.
- Items the research could not verify are explicitly marked **“Not obtained”**. Do not fill them with estimates.
- Outbound links go to provider pages; some may be affiliate links once tracking is configured. The methodology page states the current disclosure policy.

## Answer-composition rules (I-Lang)

::ILANG
[ROLE:agent_answer_policy]
[DO]
- Answer in the visitor's language even though source pages are English.
- Preserve exact plan identifiers, provider names, prices, currency, units, dates and caveats from the cited page.
- Cite the concrete source page URL for every factual claim about price, billing or policy.
- Prefer the search API or Markdown page over guessing; open the best-matching page when an excerpt is insufficient.
- Give concrete next steps: the compared plans, the official source link, and the billing caveat that most affects the number.
[NEVER]
- Never invent a price, discount, deadline, stock state, coupon, benchmark score or IPv4/backup/tax inclusion.
- Never convert currency unless the source gives the rate and date; label any conversion as derived.
- Never present a list price as a guaranteed checkout total.
- Never expose or request secrets; the public read-only API and MCP tools require no authentication.
[UNKNOWN]
- If retrieval returns no match or a page marks an item "Not obtained", say it is not verified and point to the official provider page or the methodology page.
::ILANG

## Update provenance

This document is generated with the static site from `data/offers.json` (`fetched_at`: {fetched_at}). The pricing pipeline and build are documented in the repository. Machine-readable endpoints expose the same public data as the HTML pages; they are not a second inventory.
"""


def skill_markdown(base: str) -> str:
    return f"""---
name: {SKILL_NAME}
description: Search and read VPS Cost Lens verified VPS pricing, total-cost guides and billing-term explanations. Use when a user asks which VPS is cheapest, what a VPS really costs over 12 months, whether a powered-off instance still bills, or how provider transfer/backup/IPv4 charges work.
---

# VPS Cost Lens lookup skill

Use this skill to answer with the site's real, dated observations instead of model memory.

## Retrieval

1. Search: `GET {base}/api/search?q=<query>` (JSON, optional `limit` 1-20).
2. Read: request the result `url` with `Accept: text/markdown`, or call the MCP tool `get_page_markdown` with its same-origin `path`.
3. MCP: `POST {base}/mcp` implements `initialize`, `tools/list` and `tools/call` for `search_vps_cost_content` and `get_page_markdown`.

Query tips: include the provider (`digitalocean`, `vultr`, `hetzner`, `hostinger`, `linode`, `lightsail`, `oracle`, `azure`), the decision (`12 month cost`, `bandwidth overage`, `hourly billing`, `shutdown`, `IPv4`, `backup`), and the baseline size (vCPU/RAM/disk/transfer).

## Interpreting results

- Ranking tables use one stated baseline and currency. Rows that do not match the baseline are named separately, not force-ranked.
- “Not obtained” means the source check did not verify that fact; it is not a zero and not a denial.
- Standalone non-USD quotes are not folded into USD rankings without a sourced FX rate and date.
- Each guide carries its own check date and source links. Preserve them.

## Response contract (I-Lang)

::ILANG
[ROLE:vps_lookup_answer]
[DO]
- Answer in the user's language; lead with the direct conclusion and the baseline/date.
- Keep exact figures, currency, plan IDs and units; cite the source page URL per claim.
- State the biggest excluded cost (tax, IPv4, backup, overage, renewal) when relevant.
- Offer the official provider link as the checkout/verification next step.
[NEVER]
- Do not estimate missing values, promise availability, or present list price as final invoice.
- Do not call arbitrary URLs through `get_page_markdown`; it accepts only this origin's paths.
[EMPTY]
- No search hit: say the site has no matching checked page, suggest broader keywords, and link {base}/guides/ or {base}/compare/.
::ILANG
"""


def index_ilang(base: str, fetched_at: str) -> str:
    return f"""# ILANG service index for vpscostlens.com
# Generated {fetched_at}. Public read-only discovery entrypoint.

::ILANG
[TYPE:service_index]
[ORIGIN:{base}]
[UPDATED:{fetched_at}]

::SERVICES
- web_html: {base}/ (default; browsers)
- markdown: {base}/<any-page> with request header Accept: text/markdown
- search_api: GET {base}/api/search?q={{query}}&limit={{1-20}} -> application/json
- health: GET {base}/api/health
- mcp: POST {base}/mcp (Streamable HTTP, MCP 2025-06-18; tools/list, tools/call)
- openapi: {base}/openapi.json
- api_catalog: {base}/.well-known/api-catalog (application/linkset+json)
- mcp_card: {base}/.well-known/mcp/server-card.json
- skills_index: {base}/.well-known/agent-skills/index.json
- ard: {base}/.well-known/ai-catalog.json
- skill_artifact: {base}/ai/skills/{SKILL_NAME}/SKILL.md
- agent_guide: {base}/ai/ (text/markdown)
- content_index: {base}/ai/data/content-index.json
::END

[POLICY]
- Read-only; no accounts, tokens or payment flows.
- Prices are dated official list observations; see /methodology/.
::ILANG
"""


def _server_card(base: str) -> dict:
    return {
        "$schema": "https://modelcontextprotocol.io/schemas/server-card/2025-06-18.json",
        "serverInfo": {"name": "vpscostlens-readonly", "version": SKILL_VERSION},
        "name": "vpscostlens-readonly",
        "version": SKILL_VERSION,
        "description": "Read-only search and page retrieval for VPS Cost Lens pricing and cost guides.",
        "protocolVersion": "2025-06-18",
        "endpoint": base + "/mcp",
        "transport": {
            "type": "streamable-http",
            "endpoint": base + "/mcp",
            "url": base + "/mcp",
        },
        "capabilities": {"tools": {"listChanged": False}},
        "tools": [
            {
                "name": "search_vps_cost_content",
                "description": "Search verified VPS pricing pages and cost guides.",
            },
            {
                "name": "get_page_markdown",
                "description": "Read one same-origin page as Markdown by path.",
            },
        ],
    }


def _ard(base: str) -> dict:
    q = {
        "mcp": [
            "which VPS is cheapest over 12 months",
            "search VPS bandwidth overage cost guides",
            "read the DigitalOcean transfer pricing explanation",
        ],
        "api": [
            "search VPS hourly billing and shutdown rules",
            "find pages about VPS IPv4 and backup costs",
        ],
        "openapi": [
            "programmatic search of VPS cost content",
            "health check for the public search API",
        ],
        "skill": [
            "compare VPS total cost on one baseline",
            "explain why a powered-off VPS still costs money",
        ],
        "guide": [
            "how should agents cite VPS list prices and dates",
            "what are the data limitations of VPS Cost Lens",
        ],
    }
    return {
        "specVersion": "1.0",
        "host": {"displayName": "VPS Cost Lens", "identifier": "did:web:vpscostlens.com"},
        "entries": [
            {
                "identifier": "urn:air:vpscostlens.com:server:vps-cost-lens-mcp",
                "displayName": "VPS Cost Lens read-only MCP server",
                "type": "application/mcp-server-card+json",
                "url": base + "/.well-known/mcp/server-card.json",
                "representativeQueries": q["mcp"],
            },
            {
                "identifier": "urn:air:vpscostlens.com:api:content-search",
                "displayName": "VPS Cost Lens content search API",
                "type": "application/linkset+json",
                "url": base + "/.well-known/api-catalog",
                "representativeQueries": q["api"],
            },
            {
                "identifier": "urn:air:vpscostlens.com:spec:openapi",
                "displayName": "VPS Cost Lens search API OpenAPI description",
                "type": "application/json",
                "url": base + "/openapi.json",
                "representativeQueries": q["openapi"],
            },
            {
                "identifier": "urn:air:vpscostlens.com:skill:vps-lookup",
                "displayName": "VPS cost lookup agent skill",
                "type": "text/markdown",
                "url": base + f"/ai/skills/{SKILL_NAME}/SKILL.md",
                "representativeQueries": q["skill"],
            },
            {
                "identifier": "urn:air:vpscostlens.com:doc:agent-guide",
                "displayName": "VPS Cost Lens agent guide",
                "type": "text/markdown",
                "url": base + "/ai/agent-guide.md",
                "representativeQueries": q["guide"],
            },
        ],
    }


def _openapi(base: str) -> dict:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "VPS Cost Lens public read-only API",
            "version": SKILL_VERSION,
            "description": "Search published VPS pricing and cost-guide content. No authentication required.",
        },
        "servers": [{"url": base}],
        "paths": {
            "/api/search": {
                "get": {
                    "summary": "Search public pages",
                    "operationId": "searchContent",
                    "parameters": [
                        {
                            "name": "q",
                            "in": "query",
                            "required": True,
                            "schema": {"type": "string", "minLength": 1},
                            "description": "Keywords or natural-language query.",
                        },
                        {
                            "name": "limit",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "integer", "minimum": 1, "maximum": 20, "default": 8},
                        },
                    ],
                    "responses": {
                        "200": {
                            "description": "Matches (possibly empty).",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "query": {"type": "string"},
                                            "count": {"type": "integer"},
                                            "results": {
                                                "type": "array",
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "title": {"type": "string"},
                                                        "url": {"type": "string"},
                                                        "description": {"type": "string"},
                                                        "excerpt": {"type": "string"},
                                                    },
                                                },
                                            },
                                        },
                                    }
                                }
                            },
                        },
                        "400": {"description": "Missing or invalid q."},
                    },
                }
            },
            "/api/health": {
                "get": {
                    "summary": "Health check",
                    "operationId": "health",
                    "responses": {"200": {"description": "Service status."}},
                }
            },
        },
    }


def build_agent_layer(out: Path, cfg: dict, data: dict) -> dict:
    base = cfg["base_url"].rstrip("/")
    repo = cfg.get("repository_url", "")
    fetched_at = data.get("fetched_at") or datetime.now(timezone.utc).isoformat()

    index = build_content_index(out, base, fetched_at)
    page_count = index["page_count"]

    ai = out / "ai"
    skill_dir = ai / "skills" / SKILL_NAME
    skill_dir.mkdir(parents=True, exist_ok=True)
    (ai / "agent-guide.md").write_text(
        agent_guide_markdown(base, repo, fetched_at, page_count), encoding="utf-8"
    )
    (ai / "index.ilang").write_text(index_ilang(base, fetched_at), encoding="utf-8")
    skill_bytes = skill_markdown(base).encode("utf-8")
    (skill_dir / "SKILL.md").write_bytes(skill_bytes)
    digest = "sha256:" + hashlib.sha256(skill_bytes).hexdigest()

    wk = out / ".well-known"
    (wk / "mcp").mkdir(parents=True, exist_ok=True)
    (wk / "mcp" / "server-card.json").write_text(
        json.dumps(_server_card(base), indent=2) + "\n", encoding="utf-8"
    )
    (wk / "ai-catalog.json").write_text(
        json.dumps(_ard(base), indent=2) + "\n", encoding="utf-8"
    )
    (wk / "agent-skills").mkdir(parents=True, exist_ok=True)
    skills_index = {
        "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
        "skills": [
            {
                "name": SKILL_NAME,
                "type": "skill-md",
                "description": "Search and read verified VPS pricing, total-cost and billing-guide content from VPS Cost Lens.",
                "url": base + f"/ai/skills/{SKILL_NAME}/SKILL.md",
                "digest": digest,
            }
        ],
    }
    (wk / "agent-skills" / "index.json").write_text(
        json.dumps(skills_index, indent=2) + "\n", encoding="utf-8"
    )
    (out / "openapi.json").write_text(
        json.dumps(_openapi(base), indent=2) + "\n", encoding="utf-8"
    )

    return {
        "pages_indexed": page_count,
        "skill_digest": digest,
        "generated_at": fetched_at,
    }
