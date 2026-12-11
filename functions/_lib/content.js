// Read-only content index search and same-origin page markdown retrieval.
import { htmlToMarkdown } from "./html2md.js";

let indexCache = null;
let indexCacheAt = 0;
const INDEX_TTL_MS = 5 * 60 * 1000;

export function jsonResponse(data, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=60",
      ...extraHeaders,
    },
  });
}

export async function loadIndex(env, origin) {
  const now = Date.now();
  if (indexCache && now - indexCacheAt < INDEX_TTL_MS) return indexCache;
  const res = await env.ASSETS.fetch(new Request(origin + "/ai/data/content-index.json", { method: "GET" }));
  if (!res.ok) throw new Error("content index unavailable: " + res.status);
  indexCache = await res.json();
  indexCacheAt = now;
  return indexCache;
}

function tokens(q) {
  return (q.toLowerCase().match(/[a-z0-9][a-z0-9.+-]*/g) || []).filter((t) => t.length > 1 || /^\d/.test(t));
}

function countOccurrences(haystack, token) {
  if (!haystack) return 0;
  let count = 0;
  let idx = 0;
  const h = haystack.toLowerCase();
  while ((idx = h.indexOf(token, idx)) !== -1) {
    count++;
    idx += token.length;
    if (count > 25) break;
  }
  return count;
}

function makeExcerpt(text, terms) {
  const lower = (text || "").toLowerCase();
  let pos = -1;
  for (const t of terms) {
    const i = lower.indexOf(t);
    if (i !== -1 && (pos === -1 || i < pos)) pos = i;
  }
  if (pos === -1) return (text || "").slice(0, 240).trim();
  const start = Math.max(0, pos - 90);
  const end = Math.min(text.length, pos + 240);
  return (start > 0 ? "…" : "") + text.slice(start, end).replace(/\s+/g, " ").trim() + (end < text.length ? "…" : "");
}

export function searchPages(index, query, limit = 8) {
  const terms = tokens(query);
  if (!terms.length) return [];
  const phrase = query.toLowerCase().trim();
  const scored = [];
  for (const p of index.pages || []) {
    const title = p.title || "";
    const h1 = p.h1 || "";
    const desc = p.description || "";
    const heads = (p.headings || []).join(" ");
    const body = p.text || "";
    let score = 0;
    for (const t of terms) {
      score += countOccurrences(title, t) * 8;
      score += countOccurrences(h1, t) * 7;
      score += countOccurrences(heads, t) * 4;
      score += countOccurrences(desc, t) * 4;
      score += countOccurrences(body, t) * 1;
    }
    if (phrase.length > 3) {
      if (title.toLowerCase().includes(phrase)) score += 25;
      if (h1.toLowerCase().includes(phrase)) score += 18;
      if (body.toLowerCase().includes(phrase)) score += 6;
    }
    if (score > 0) {
      scored.push({
        score,
        title: h1 || title,
        url: p.url,
        description: desc,
        excerpt: makeExcerpt(body || desc, terms),
      });
    }
  }
  scored.sort((a, b) => b.score - a.score);
  const n = Math.max(1, Math.min(20, Number(limit) || 8));
  return scored.slice(0, n).map(({ title, url, description, excerpt }) => ({ title, url, description, excerpt }));
}

// Map a same-origin path to its built static file and return Markdown.
// Returns null when no HTML/markdown asset exists (caller falls through).
export async function readPageMarkdown(pathname, env, origin) {
  let assetPath = pathname;
  if (assetPath === "/ai" || assetPath === "/ai/") assetPath = "/ai/agent-guide.md";
  const hasExt = /\.[a-z0-9]+$/i.test(assetPath);
  if (!hasExt) {
    if (!assetPath.endsWith("/")) assetPath += "/";
    assetPath += "index.html";
  }
  const res = await env.ASSETS.fetch(new Request(origin + assetPath, { method: "GET" }));
  if (!res.ok) return null;
  const ct = res.headers.get("content-type") || "";
  const body = await res.text();
  if (assetPath.endsWith(".md") || ct.includes("text/markdown")) return body;
  if (ct.includes("html") || assetPath.endsWith(".html")) return htmlToMarkdown(body, origin + pathname);
  return null;
}
