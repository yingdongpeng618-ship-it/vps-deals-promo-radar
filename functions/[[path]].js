// Cloudflare Pages Functions catch-all.
// Adds: Markdown content negotiation, read-only search API, MCP endpoint,
// RFC 9727 API catalog, homepage Link headers and public CORS.
// Everything else is served unchanged from static assets.
import { loadIndex, searchPages, readPageMarkdown, jsonResponse } from "./_lib/content.js";
import { handleMcp, corsHeaders } from "./_lib/mcp.js";

const LINK_VALUE = [
  '</.well-known/api-catalog>; rel="api-catalog"',
  '</openapi.json>; rel="service-desc"',
  '</ai/>; rel="service-doc"',
  '</ai/agent-guide.md>; rel="describedby"',
].join(", ");

// Keep in sync with the baseline headers generated in build.py. Applied only
// when the static asset response did not already carry them.
const HTML_SECURITY_HEADERS = {
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "X-Frame-Options": "DENY",
  "Content-Security-Policy":
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; " +
    "connect-src 'self' https://www.googletagmanager.com https://*.google-analytics.com https://analytics.google.com; " +
    "style-src 'self'; img-src 'self' data: https://*.google-analytics.com https://www.googletagmanager.com; " +
    "frame-src https://www.youtube.com https://www.youtube-nocookie.com; " +
    "frame-ancestors 'none'",
};

function acceptsMarkdown(request) {
  const accept = request.headers.get("accept") || "";
  if (!/text\/markdown/i.test(accept)) return false;
  const qOf = (wanted) => {
    let best = null;
    for (const part of accept.split(",")) {
      const [media, ...params] = part.trim().split(";");
      if (media.trim().toLowerCase() !== wanted) continue;
      let qv = 1;
      for (const p of params) {
        const [k, v] = p.split("=");
        if (k && k.trim() === "q") qv = Number(v);
      }
      best = best === null ? qv : Math.max(best, qv);
    }
    return best;
  };
  const md = qOf("text/markdown");
  if (md === null) return false;
  const html = qOf("text/html");
  return html === null || md >= html;
}

function negotiablePage(pathname) {
  if (pathname.startsWith("/.well-known/") || pathname.startsWith("/api") || pathname === "/mcp") return false;
  const last = pathname.split("/").pop() || "";
  if (!last.includes(".")) return true; // directory route -> index.html
  return /\.x?html?$/i.test(last);
}

function markdownResponse(md) {
  return new Response(md, {
    status: 200,
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      Vary: "Accept",
      "x-markdown-tokens": String(Math.max(1, Math.ceil(md.length / 4))),
      "Cache-Control": "public, max-age=60",
      "Access-Control-Allow-Origin": "*",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

function apiCatalog(origin) {
  const doc = {
    linkset: [
      {
        anchor: origin + "/api",
        "service-desc": [{ href: origin + "/openapi.json", type: "application/json" }],
        "service-doc": [{ href: origin + "/ai/", type: "text/markdown" }],
        status: [{ href: origin + "/api/health", type: "application/json" }],
      },
    ],
  };
  return new Response(JSON.stringify(doc, null, 2) + "\n", {
    status: 200,
    headers: {
      "Content-Type": "application/linkset+json",
      "Access-Control-Allow-Origin": "*",
      "Cache-Control": "public, max-age=300",
    },
  });
}

function withDiscoveryHeaders(response, pathname) {
  const headers = new Headers(response.headers);
  const ct = headers.get("content-type") || "";
  const isHtml = ct.includes("html");

  if (isHtml) {
    const vary = headers.get("Vary");
    if (!vary) headers.set("Vary", "Accept");
    else if (!/\bAccept\b/i.test(vary)) headers.set("Vary", vary + ", Accept");

    if (pathname === "/" || pathname === "/index.html") {
      headers.set("Link", LINK_VALUE);
    }
    for (const [k, v] of Object.entries(HTML_SECURITY_HEADERS)) {
      if (!headers.has(k)) headers.set(k, v);
    }
  }

  if (
    pathname.startsWith("/.well-known/") ||
    pathname.startsWith("/ai/") ||
    pathname.startsWith("/api/") ||
    pathname === "/mcp"
  ) {
    if (!headers.has("Access-Control-Allow-Origin")) headers.set("Access-Control-Allow-Origin", "*");
  }

  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const { pathname } = url;
  const origin = url.origin;

  try {
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders() });
    }

    if (pathname === "/mcp") {
      return await handleMcp(request, env, origin);
    }

    if (pathname === "/api" || pathname === "/api/") {
      return jsonResponse({
        service: "vpscostlens-public",
        readOnly: true,
        endpoints: {
          search: "/api/search?q=<query>&limit=8",
          health: "/api/health",
          mcp: "/mcp",
          openapi: "/openapi.json",
        },
      });
    }

    if (pathname === "/api/health") {
      return jsonResponse({ status: "ok", time: new Date().toISOString() });
    }

    if (pathname === "/api/search") {
      const q = (url.searchParams.get("q") || "").trim();
      if (!q) return jsonResponse({ error: "Missing required query parameter 'q'." }, 400);
      const limit = Number(url.searchParams.get("limit") || "8");
      const index = await loadIndex(env, origin);
      const results = searchPages(index, q, limit);
      return jsonResponse({ query: q, count: results.length, results });
    }

    if (pathname === "/.well-known/api-catalog") {
      return apiCatalog(origin);
    }

    // The agent guide is a Markdown-only resource; serve it with the exact type.
    if (pathname === "/ai" || pathname === "/ai/" || pathname === "/ai/agent-guide.md") {
      const md = await readPageMarkdown("/ai/agent-guide.md", env, origin);
      if (md != null) return markdownResponse(md);
    }

    if (request.method === "GET" && acceptsMarkdown(request) && negotiablePage(pathname)) {
      const md = await readPageMarkdown(pathname, env, origin);
      if (md != null) return markdownResponse(md);
    }

    const assetResponse = await env.ASSETS.fetch(request);
    return withDiscoveryHeaders(assetResponse, pathname);
  } catch (err) {
    // Never break ordinary browsing because an agent-only path failed.
    try {
      const fallback = await env.ASSETS.fetch(request);
      return withDiscoveryHeaders(fallback, pathname);
    } catch {
      return new Response("Internal error", {
        status: 500,
        headers: { "Content-Type": "text/plain; charset=utf-8" },
      });
    }
  }
}
