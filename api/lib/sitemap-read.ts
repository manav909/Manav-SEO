/* Sitemap reader for the instant audit.
   Finds the site's XML sitemap (robots.txt "Sitemap:" lines first, then the usual paths),
   follows a sitemap index into its child sitemaps, and returns every page URL with its
   lastmod date. Bounded: a few seconds and a fixed number of files, so the audit stays fast.
   Never throws: when anything fails, found is false and the audit carries on. */

export type SitemapUrl = { loc: string; lastmod: string };
export type SitemapRead = {
  found: boolean;
  source: string;      /* the sitemap file we read first */
  total: number;       /* page URLs found */
  complete: boolean;   /* false when some child sitemaps were not read (very large sites) */
  urls: SitemapUrl[];  /* capped list, enough for picking pages and matching */
};

const EMPTY: SitemapRead = { found: false, source: "", total: 0, complete: false, urls: [] };
const PER_FETCH_MS = 6000;
const BUDGET_MS = 9000;
const MAX_CHILDREN = 12;
const KEEP = 5000;

async function getText(url: string): Promise<string> {
  try {
    const r = await fetch(url, {
      signal: AbortSignal.timeout(PER_FETCH_MS),
      headers: { "User-Agent": "Mozilla/5.0 (compatible; SEOSeasonAudit/1.0; +https://seoseason.com/offer)" },
      redirect: "follow",
    });
    if (!r.ok) return "";
    const ct = r.headers.get("content-type") || "";
    const t = await r.text();
    if (/html/i.test(ct) && !/<urlset|<sitemapindex/i.test(t)) return ""; /* a page, not a sitemap */
    return t;
  } catch {
    return "";
  }
}

function decode(s: string): string {
  return s.replace(/<!\[CDATA\[|\]\]>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").trim();
}

function parseUrls(xml: string): SitemapUrl[] {
  const out: SitemapUrl[] = [];
  for (const m of xml.matchAll(/<url>([\s\S]*?)<\/url>/gi)) {
    const loc = (m[1].match(/<loc>([\s\S]*?)<\/loc>/i) || [])[1];
    if (!loc) continue;
    const lm = (m[1].match(/<lastmod>([\s\S]*?)<\/lastmod>/i) || [])[1] || "";
    out.push({ loc: decode(loc), lastmod: decode(lm) });
  }
  return out;
}

function parseIndex(xml: string): string[] {
  if (!/<sitemapindex/i.test(xml)) return [];
  return [...xml.matchAll(/<sitemap>[\s\S]*?<loc>([\s\S]*?)<\/loc>[\s\S]*?<\/sitemap>/gi)].map((m) => decode(m[1])).filter(Boolean);
}

async function read(origin: string): Promise<SitemapRead> {
  const tries: string[] = [];
  const robots = await getText(origin + "/robots.txt");
  for (const m of robots.matchAll(/^\s*sitemap:\s*(\S+)/gim)) tries.push(m[1].trim());
  for (const p of ["/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml", "/sitemap/sitemap.xml"]) tries.push(origin + p);
  const seen = new Set<string>();
  for (const src of tries) {
    if (seen.has(src)) continue;
    seen.add(src);
    const xml = await getText(src);
    if (!xml) continue;
    const children = parseIndex(xml);
    if (children.length) {
      /* page sitemaps first; image or video sitemaps hold no extra pages */
      const pick = children.filter((c) => !/image|video/i.test(c)).slice(0, MAX_CHILDREN);
      const texts = await Promise.all(pick.map((c) => getText(c)));
      const urls = texts.flatMap((t) => parseUrls(t));
      if (urls.length) {
        const complete = children.filter((c) => !/image|video/i.test(c)).length <= MAX_CHILDREN && texts.every((t) => !!t);
        return { found: true, source: src, total: urls.length, complete, urls: urls.slice(0, KEEP) };
      }
      continue;
    }
    const urls = parseUrls(xml);
    if (urls.length) return { found: true, source: src, total: urls.length, complete: true, urls: urls.slice(0, KEEP) };
  }
  return EMPTY;
}

export async function readSitemap(origin: string): Promise<SitemapRead> {
  let timer: any;
  const limit = new Promise<SitemapRead>((res) => { timer = setTimeout(() => res(EMPTY), BUDGET_MS); });
  try {
    return await Promise.race([read(origin), limit]);
  } catch {
    return EMPTY;
  } finally {
    clearTimeout(timer);
  }
}

/* host without www + path without trailing slash, for matching sitemap URLs to crawled pages */
export function normUrl(u: string): string {
  try {
    const x = new URL(u);
    return x.hostname.replace(/^www\./, "").toLowerCase() + (x.pathname.replace(/\/+$/, "") || "/").toLowerCase();
  } catch {
    return String(u || "").toLowerCase();
  }
}
