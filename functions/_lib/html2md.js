// Dependency-free HTML -> Markdown for the controlled VPS Cost Lens templates.
// Preserves headings, links, lists, tables (GFM), emphasis and code.

const ENTITIES = {
  amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ",
  "#39": "'", "#x27": "'", "#x2F": "/", "#47": "/",
};

function decodeEntities(s) {
  return s.replace(/&(#x?[0-9a-fA-F]+|[a-zA-Z]+);/g, (m, e) => {
    if (e[0] === "#") {
      const code = e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      return Number.isFinite(code) ? String.fromCodePoint(code) : m;
    }
    return ENTITIES[e.toLowerCase()] || m;
  });
}

function absolute(href, base) {
  if (!href) return "";
  try { return new URL(decodeEntities(href), base).href; } catch { return href; }
}

function inline(html, base) {
  let s = html;
  s = s.replace(/<!--[\s\S]*?-->/g, "");
  s = s.replace(/<(script|style|svg)[^>]*>[\s\S]*?<\/\1>/gi, "");
  // links
  s = s.replace(/<a\b[^>]*?\bhref=["']([^"']*)["'][^>]*>([\s\S]*?)<\/a>/gi, (m, href, text) => {
    const label = inline(text, base).replace(/\s+/g, " ").trim();
    const url = absolute(href, base);
    if (!label) return "";
    return "[" + label + "](" + url + ")";
  });
  // images
  s = s.replace(/<img\b[^>]*?\balt=["']([^"']*)["'][^>]*>/gi, (m, alt) => "![%s]".replace("%s", decodeEntities(alt)));
  s = s.replace(/<img\b[^>]*>/gi, "");
  // emphasis / code
  s = s.replace(/<(strong|b)>([\s\S]*?)<\/\1>/gi, "**$2**");
  s = s.replace(/<(em|i)>([\s\S]*?)<\/\1>/gi, "*$2*");
  s = s.replace(/<(code|kbd|samp)>([\s\S]*?)<\/\1>/gi, (m, t, c) => "`" + c.replace(/`/g, "'") + "`");
  s = s.replace(/<br\s*\/?>/gi, "  \n");
  // drop remaining tags
  s = s.replace(/<[^>]+>/g, "");
  s = decodeEntities(s);
  return s.replace(/[ \t]+/g, " ");
}

function cellText(html, base) {
  return inline(html, base)
    .replace(/\s*\n+\s*/g, " ")
    .replace(/\|/g, "\\|")
    .replace(/\s+/g, " ")
    .trim();
}

function tableToMarkdown(tableHtml, base) {
  const rows = [];
  const rowRe = /<tr[^>]*>([\s\S]*?)<\/tr>/gi;
  let rm;
  while ((rm = rowRe.exec(tableHtml))) {
    const cells = [];
    const cellRe = /<t[hd][^>]*>([\s\S]*?)<\/t[hd]>/gi;
    let cm;
    while ((cm = cellRe.exec(rm[1]))) cells.push(cellText(cm[1], base));
    if (cells.length) rows.push(cells);
  }
  if (!rows.length) return "";
  const width = Math.max(...rows.map((r) => r.length));
  rows.forEach((r) => { while (r.length < width) r.push(""); });
  const head = rows[0];
  const lines = [];
  lines.push("| " + head.join(" | ") + " |");
  lines.push("| " + head.map(() => "---").join(" | ") + " |");
  for (let i = 1; i < rows.length; i++) lines.push("| " + rows[i].join(" | ") + " |");
  return "\n\n" + lines.join("\n") + "\n\n";
}

function listToMarkdown(html, base, ordered) {
  const items = [];
  const liRe = /<li[^>]*>([\s\S]*?)<\/li>/gi;
  let m;
  let n = 1;
  while ((m = liRe.exec(html))) {
    const body = inline(m[1], base).replace(/\s*\n\s*/g, " ").trim();
    items.push((ordered ? n++ + ". " : "- ") + body);
  }
  return "\n" + items.join("\n") + "\n";
}

export function htmlToMarkdown(html, base) {
  let main = html;
  const m = html.match(/<main[^>]*id=["']main["'][^>]*>([\s\S]*?)<\/main>/i);
  const titleMatch = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  const title = titleMatch ? decodeEntities(titleMatch[1]).replace(/\s+/g, " ").trim() : "";
  if (m) main = m[1];

  // tables first (they contain block tags)
  main = main.replace(/<table[^>]*>[\s\S]*?<\/table>/gi, (t) => tableToMarkdown(t, base));
  // lists
  main = main.replace(/<ol[^>]*>([\s\S]*?)<\/ol>/gi, (x, inner) => listToMarkdown(inner, base, true));
  main = main.replace(/<ul[^>]*>([\s\S]*?)<\/ul>/gi, (x, inner) => listToMarkdown(inner, base, false));
  // headings
  main = main.replace(/<h1[^>]*>([\s\S]*?)<\/h1>/gi, (x, t) => "\n\n# " + inline(t, base).trim() + "\n\n");
  main = main.replace(/<h2[^>]*>([\s\S]*?)<\/h2>/gi, (x, t) => "\n\n## " + inline(t, base).trim() + "\n\n");
  main = main.replace(/<h3[^>]*>([\s\S]*?)<\/h3>/gi, (x, t) => "\n\n### " + inline(t, base).trim() + "\n\n");
  main = main.replace(/<h[4-6][^>]*>([\s\S]*?)<\/h[4-6]>/gi, (x, t) => "\n\n#### " + inline(t, base).trim() + "\n\n");
  // block quotes
  main = main.replace(/<blockquote[^>]*>([\s\S]*?)<\/blockquote>/gi, (x, t) =>
    "\n\n" + inline(t, base).split(/\n+/).map((l) => "> " + l.trim()).filter((l) => l !== "> ").join("\n") + "\n\n");
  // code blocks
  main = main.replace(/<pre[^>]*>([\s\S]*?)<\/pre>/gi, (x, t) => {
    const code = t.replace(/<[^>]+>/g, "");
    return "\n\n```\n" + decodeEntities(code).trim() + "\n```\n\n";
  });
  // block separators
  main = main.replace(/<\/(p|div|section|header|footer|tr|article)>/gi, "\n\n");
  main = main.replace(/<hr\s*\/?>/gi, "\n\n---\n\n");

  let text = inline(main, base);
  // normalize whitespace per line, collapse 3+ newlines
  text = text.split("\n").map((l) => l.replace(/[ \t]{2,}/g, " ").trimEnd()).join("\n");
  text = text.replace(/\n{3,}/g, "\n\n").trim();

  if (title && !/^#\s/m.test(text.slice(0, 200))) {
    text = "# " + title + "\n\n" + text;
  }
  return text + "\n";
}
