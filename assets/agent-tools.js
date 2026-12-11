/*
 * VPS Cost Lens — WebMCP browser tools.
 * Registers real, read-only site tools when the browser implements the
 * WebMCP API (document.modelContext, older builds: navigator.modelContext).
 * No-op in unsupported browsers; the ordinary page is unaffected.
 * The callbacks reuse the same public JSON API as server-side agents.
 */
(function () {
  "use strict";

  var modelContext =
    (typeof document !== "undefined" && document.modelContext) ||
    (typeof navigator !== "undefined" && navigator.modelContext);

  if (!modelContext || typeof modelContext.registerTool !== "function") {
    return;
  }

  var ORIGIN = window.location.origin;

  function buildExcerpt(item) {
    return (item.title || "") + "\n" + (item.url || "") + "\n" + (item.excerpt || item.description || "");
  }

  var tools = [
    {
      name: "search_vps_cost_content",
      description:
        "Search VPS Cost Lens pages for verified VPS list prices, total-cost comparisons, bandwidth/IPv4/backup billing rules and methodology. Returns title, URL and excerpt for each match.",
      inputSchema: {
        type: "object",
        properties: {
          query: {
            type: "string",
            description: "Keywords or a natural-language question, e.g. 'cheapest 1GB VPS over 12 months'.",
          },
          limit: { type: "integer", minimum: 1, maximum: 20, default: 8 },
        },
        required: ["query"],
      },
      execute: async function (input) {
        var query = input && input.query ? String(input.query) : "";
        var limit = input && input.limit ? Number(input.limit) : 8;
        var url = ORIGIN + "/api/search?q=" + encodeURIComponent(query) + "&limit=" + limit;
        var res = await fetch(url, { headers: { Accept: "application/json" } });
        if (!res.ok) {
          return { content: [{ type: "text", text: "Search failed with HTTP " + res.status }], isError: true };
        }
        var data = await res.json();
        var text = (data.results || [])
          .map(function (r, i) {
            return i + 1 + ". " + r.title + " — " + r.url + "\n   " + (r.excerpt || r.description || "");
          })
          .join("\n\n");
        return {
          content: [{ type: "text", text: text || "No matching pages found." }],
          structuredContent: data,
        };
      },
    },
    {
      name: "open_vps_page_markdown",
      description:
        "Read one same-origin VPS Cost Lens page (for example /guides/...) as Markdown by path. Use after search to obtain full figures, dates and source links.",
      inputSchema: {
        type: "object",
        properties: {
          path: {
            type: "string",
            description: "Same-origin path beginning with '/', e.g. '/guides/example/'.",
          },
        },
        required: ["path"],
      },
      execute: async function (input) {
        var path = input && input.path ? String(input.path) : "/";
        if (!path.startsWith("/") || path.startsWith("//") || path.includes("..")) {
          return { content: [{ type: "text", text: "Only same-origin absolute paths are allowed." }], isError: true };
        }
        var res = await fetch(ORIGIN + path, { headers: { Accept: "text/markdown" } });
        var body = await res.text();
        if (!res.ok) {
          return { content: [{ type: "text", text: "Page fetch failed with HTTP " + res.status }], isError: true };
        }
        return { content: [{ type: "text", text: body.slice(0, 60000) }] };
      },
    },
  ];

  var controller =
    typeof AbortController !== "undefined" ? new AbortController() : null;
  var options = controller ? { signal: controller.signal } : undefined;

  tools.forEach(function (tool) {
    try {
      var maybe = modelContext.registerTool(tool, options);
      if (maybe && typeof maybe.catch === "function") {
        maybe.catch(function () { /* registration unsupported/denied: stay silent */ });
      }
    } catch (e) {
      /* Feature-detected API changed; never break the host page. */
    }
  });

  if (controller && typeof window.addEventListener === "function") {
    window.addEventListener("pagehide", function () {
      try { controller.abort(); } catch (e) {}
    });
  }
})();
