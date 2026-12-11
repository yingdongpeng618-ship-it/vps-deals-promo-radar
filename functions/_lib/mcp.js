// Minimal stateless MCP Streamable HTTP server (2025-06-18) for the two
// real read-only site tasks. No sessions; initialize/tools/list/tools/call.
import { loadIndex, searchPages, readPageMarkdown, jsonResponse } from "./content.js";

export const SERVER_INFO = { name: "vpscostlens-readonly", version: "1.0.0" };
export const PROTOCOL_VERSION = "2025-06-18";

const TOOLS = [
  {
    name: "search_vps_cost_content",
    description:
      "Search VPS Cost Lens pages for verified VPS list prices, total-cost comparisons and billing-term guides. Returns title, URL, description and excerpt.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Keywords or natural-language question." },
        limit: { type: "integer", minimum: 1, maximum: 20, default: 8 },
      },
      required: ["query"],
    },
  },
  {
    name: "get_page_markdown",
    description:
      "Read one same-origin VPS Cost Lens page as Markdown by path (for example /guides/example/). Paths only; arbitrary external URLs are rejected.",
    inputSchema: {
      type: "object",
      properties: { path: { type: "string", description: "Same-origin absolute path beginning with /." } },
      required: ["path"],
    },
  },
];

function rpcResult(id, result) {
  return { jsonrpc: "2.0", id, result };
}
function rpcError(id, code, message) {
  return { jsonrpc: "2.0", id: id ?? null, error: { code, message } };
}

async function callTool(name, args, env, origin) {
  if (name === "search_vps_cost_content") {
    const query = String(args?.query || "").trim();
    if (!query) {
      return { isError: true, content: [{ type: "text", text: "Parameter 'query' is required." }] };
    }
    const index = await loadIndex(env, origin);
    const results = searchPages(index, query, args?.limit);
    return {
      content: [{ type: "text", text: JSON.stringify({ query, count: results.length, results }, null, 2) }],
      structuredContent: { query, count: results.length, results },
    };
  }
  if (name === "get_page_markdown") {
    const path = String(args?.path || "");
    if (!path.startsWith("/") || path.startsWith("//") || path.includes("..")) {
      return { isError: true, content: [{ type: "text", text: "Only same-origin absolute paths without '..' are allowed." }] };
    }
    const md = await readPageMarkdown(path, env, origin);
    if (md == null) {
      return { isError: true, content: [{ type: "text", text: "Page not found: " + path }] };
    }
    return { content: [{ type: "text", text: md.slice(0, 80000) }] };
  }
  return { isError: true, content: [{ type: "text", text: "Unknown tool: " + name }] };
}

async function handleMessage(msg, env, origin) {
  if (!msg || typeof msg !== "object" || msg.jsonrpc !== "2.0") {
    return rpcError(msg?.id ?? null, -32600, "Invalid Request");
  }
  const { id, method, params } = msg;
  // Notifications (no id) -> null signals 202.
  const isNotification = id === undefined || id === null;

  switch (method) {
    case "initialize":
      return rpcResult(id, {
        protocolVersion: PROTOCOL_VERSION,
        capabilities: { tools: { listChanged: false } },
        serverInfo: SERVER_INFO,
      });
    case "ping":
      return rpcResult(id, {});
    case "tools/list":
      return rpcResult(id, { tools: TOOLS });
    case "tools/call": {
      if (isNotification) return null;
      try {
        const result = await callTool(params?.name, params?.arguments || {}, env, origin);
        return rpcResult(id, result);
      } catch (e) {
        return rpcResult(id, {
          isError: true,
          content: [{ type: "text", text: "Tool error: " + (e?.message || String(e)) }],
        });
      }
    }
    default:
      if (isNotification) return null;
      return rpcError(id, -32601, "Method not found: " + method);
  }
}

export async function handleMcp(request, env, origin) {
  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: corsHeaders() });
  }
  if (request.method !== "POST") {
    return new Response("Method Not Allowed. Use POST for MCP JSON-RPC.", {
      status: 405,
      headers: { Allow: "POST, OPTIONS", ...corsHeaders() },
    });
  }
  let payload;
  try {
    payload = await request.json();
  } catch {
    return jsonResponse(rpcError(null, -32700, "Parse error"), 400, corsHeaders());
  }

  const isBatch = Array.isArray(payload);
  const messages = isBatch ? payload : [payload];
  const responses = [];
  for (const m of messages) {
    const r = await handleMessage(m, env, origin);
    if (r) responses.push(r);
  }
  if (responses.length === 0) {
    return new Response(null, { status: 202, headers: corsHeaders() });
  }
  const body = isBatch ? responses : responses[0];
  return jsonResponse(body, 200, {
    ...corsHeaders(),
    "MCP-Protocol-Version": PROTOCOL_VERSION,
  });
}

export function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept, Mcp-Session-Id, MCP-Protocol-Version",
    "Access-Control-Expose-Headers": "MCP-Protocol-Version, Mcp-Session-Id",
  };
}
