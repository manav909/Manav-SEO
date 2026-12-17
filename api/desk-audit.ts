/* ════════════════════════════════════════════════════════════════
   api/desk-audit.ts  (Manav, 17 Dec 2026)
   "Any audit to be sent from our company can't be so small or brief."

   The data behind a lead's full SEO and GEO audit, measured on their live site
   by our server (it can reach any site): a crawl of their key pages, technical
   checks, broken links, Google PageSpeed (lab and real-user data), and what AI
   assistants answer when a buyer asks for what they sell. Google rankings come
   from desk_serp (same SerpAPI budget as the desk). The material maker turns
   this into the written report; nothing here is guessed.

   GET /api/desk-audit?t=<desk task token>&url=<site>&max=30&psi=1&ai=1
       &brand=<business name>&aq=<question 1>|<question 2>|<question 3>
═══════════════════════════════════════════════════════════════ */
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { createHash } from "crypto";
import { enabledEngines, brandTerms, detect, ask } from "./lib/ai-visibility.js";

export const config = { maxDuration: 300 };

const DESK_TASK_SHA = "35fbf49eddf4879b9b06e9a4d6f24a27a960daf21a07e4687294ce6f5b04c0e6";
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36";
const AI_BOTS = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot", "Bytespider"];

type J = Record<string, any>;
const clip = (v: any, n: number) => String(v ?? "").slice(0, n);
const strip = (x: string) => x.replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#0?39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\s+/g, " ").trim();

async function get(url: string, ms = 12000, method = "GET"): Promise<{ ok: boolean; status: number; url: string; html: string; ms: number; bytes: number; redirected: boolean; type: string; err?: string }> {
  const t0 = Date.now();
  try {
    const r = await fetch(url, { method, redirect: "follow", headers: { "user-agent": UA, accept: "text/html,application/xhtml+xml,*/*" }, signal: AbortSignal.timeout(ms) });
    const type = r.headers.get("content-type") || "";
    const html = method === "HEAD" ? "" : (await r.text()).slice(0, 2_500_000);
    return { ok: r.ok, status: r.status, url: r.url || url, html, ms: Date.now() - t0, bytes: html.length, redirected: r.redirected, type };
  } catch (e: any) { return { ok: false, status: 0, url, html: "", ms: Date.now() - t0, bytes: 0, redirected: false, type: "", err: clip(e?.message || "error", 120) }; }
}

async function pool<T, R>(items: T[], n: number, fn: (x: T) => Promise<R>): Promise<R[]> {
  const out: R[] = new Array(items.length); let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, async () => { while (i < items.length) { const k = i++; out[k] = await fn(items[k]); } }));
  return out;
}

function meta(html: string, name: string): string {
  const a = html.match(new RegExp('<meta[^>]+(?:name|property)=["\']' + name + '["\'][^>]*content=["\']([^"\']*)', "i"));
  const b = html.match(new RegExp('<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:name|property)=["\']' + name + '["\']', "i"));
  return strip((a || b || [])[1] || "");
}

function pageFacts(url: string, r: Awaited<ReturnType<typeof get>>, host: string): J {
  const html = r.html;
  const all = (re: RegExp) => [...html.matchAll(re)].map((m) => strip(m[1] || "")).filter(Boolean);
  const ld: string[] = []; let ldBad = 0; const ldItems: J[] = [];
  for (const m of html.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const j = JSON.parse(m[1]);
      const walk = (x: any) => { if (!x || typeof x !== "object") return; if (Array.isArray(x)) return x.forEach(walk); if (x["@type"]) { ([] as any[]).concat(x["@type"]).forEach((t: any) => ld.push(String(t))); if (ldItems.length < 6) ldItems.push({ type: x["@type"], name: clip(x.name, 80), keys: Object.keys(x).slice(0, 14) }); } if (x["@graph"]) walk(x["@graph"]); };
      walk(j);
    } catch { ldBad++; }
  }
  const imgs = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
  const noAlt = imgs.filter((t) => !/\balt=["\'][^"\']+["\']/i.test(t));
  const body = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<noscript[\s\S]*?<\/noscript>/gi, " ");
  const text = strip(body);
  const links: string[] = []; let ext = 0;
  for (const m of html.matchAll(/<a\b[^>]*href=["\']([^"\'#]+)[^"\']*["\']/gi)) {
    try { const u = new URL(m[1], r.url || url); if (!/^https?:$/.test(u.protocol)) continue; if (u.hostname.replace(/^www\./, "") === host) { u.hash = ""; links.push(u.toString()); } else ext++; } catch { /* bad href */ }
  }
  const robots = meta(html, "robots").toLowerCase();
  const canonical = (html.match(/<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)/i) || html.match(/<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical["\']/i) || [])[1] || "";
  const title = strip((html.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || "");
  const desc = meta(html, "description");
  return {
    url, final: r.url, status: r.status, ms: r.ms, kb: Math.round(r.bytes / 1024), err: r.err || undefined,
    title, titleLen: title.length, desc, descLen: desc.length,
    h1: all(/<h1[^>]*>([\s\S]*?)<\/h1>/gi).slice(0, 4), h2: all(/<h2[^>]*>([\s\S]*?)<\/h2>/gi).slice(0, 12), h2n: (html.match(/<h2\b/gi) || []).length, h3n: (html.match(/<h3\b/gi) || []).length,
    canonical, canonicalSelf: canonical ? canonical.replace(/\/$/, "") === (r.url || url).replace(/\/$/, "") : null,
    noindex: robots.includes("noindex"), robots,
    hreflang: (html.match(/<link[^>]+hreflang=/gi) || []).length, lang: (html.match(/<html[^>]+lang=["\']([^"\']+)/i) || [])[1] || "",
    og: { title: meta(html, "og:title"), desc: meta(html, "og:description"), image: meta(html, "og:image") }, twitter: meta(html, "twitter:card"),
    schema: [...new Set(ld)], schemaBad: ldBad, schemaItems: ldItems,
    images: imgs.length, imagesNoAlt: noAlt.length, noAltSamples: noAlt.slice(0, 4).map((t) => clip((t.match(/src=["\']([^"\']+)/i) || [])[1] || "", 160)),
    lazy: (html.match(/loading=["\']lazy/gi) || []).length,
    words: text ? text.split(" ").length : 0, linksIn: [...new Set(links)].length, linksOut: ext, _links: [...new Set(links)].slice(0, 300),
    viewport: /<meta[^>]+name=["\']viewport/i.test(html),
    faq: /faq|frequently asked/i.test(text) ? true : false,
    phone: (text.match(/\+?1?[ .-]?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}/) || [])[0] || "",
    sample: text.slice(0, 600),
  };
}

function locsFromSitemap(xml: string): { urls: string[]; maps: string[]; lastmods: string[] } {
  const locs = [...xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map((m) => m[1].replace(/&amp;/g, "&"));
  const isIndex = /<sitemapindex/i.test(xml);
  const lastmods = [...xml.matchAll(/<lastmod>\s*([^<\s]+)\s*<\/lastmod>/gi)].map((m) => m[1]).slice(0, 2000);
  return isIndex ? { urls: [], maps: locs, lastmods } : { urls: locs, maps: [], lastmods };
}

async function psi(url: string, strategy: "mobile" | "desktop"): Promise<J> {
  const key = (process.env.PAGESPEED_API_KEY || "").trim();
  if (!key) return { error: "PageSpeed key not set on the server" };
  const q = new URL("https://www.googleapis.com/pagespeedonline/v5/runPagespeed");
  q.searchParams.set("url", url); q.searchParams.set("strategy", strategy); q.searchParams.set("key", key);
  for (const c of ["performance", "seo", "accessibility", "best-practices"]) q.searchParams.append("category", c);
  try {
    const r = await fetch(q.toString(), { signal: AbortSignal.timeout(90000) });
    const j: any = await r.json();
    if (j?.error) return { error: clip(j.error.message, 200) };
    const lh = j.lighthouseResult || {}; const A = lh.audits || {}; const C = lh.categories || {};
    const sc = (k: string) => (typeof C[k]?.score === "number" ? Math.round(C[k].score * 100) : null);
    const num = (k: string) => ({ v: A[k]?.numericValue ?? null, d: A[k]?.displayValue || "" });
    const opps = Object.values(A).filter((a: any) => a?.details?.type === "opportunity" && (a.details.overallSavingsMs || 0) > 100)
      .sort((a: any, b: any) => (b.details.overallSavingsMs || 0) - (a.details.overallSavingsMs || 0)).slice(0, 6)
      .map((a: any) => ({ id: a.id, title: a.title, saveMs: Math.round(a.details.overallSavingsMs || 0), saveKb: Math.round((a.details.overallSavingsBytes || 0) / 1024) }));
    const failedSeo = (C.seo?.auditRefs || []).map((x: any) => A[x.id]).filter((a: any) => a && a.score !== null && a.score < 1 && a.scoreDisplayMode !== "notApplicable" && a.scoreDisplayMode !== "manual").map((a: any) => ({ id: a.id, title: a.title }));
    const failedA11y = (C.accessibility?.auditRefs || []).map((x: any) => A[x.id]).filter((a: any) => a && a.score === 0).slice(0, 8).map((a: any) => ({ id: a.id, title: a.title }));
    const field = j.loadingExperience?.metrics ? Object.fromEntries(Object.entries(j.loadingExperience.metrics).map(([k, v]: any) => [k, { p75: v.percentile, cat: v.category }])) : null;
    const origin = j.originLoadingExperience?.metrics ? Object.fromEntries(Object.entries(j.originLoadingExperience.metrics).map(([k, v]: any) => [k, { p75: v.percentile, cat: v.category }])) : null;
    return {
      url, strategy, perf: sc("performance"), seo: sc("seo"), a11y: sc("accessibility"), bp: sc("best-practices"),
      lcp: num("largest-contentful-paint"), cls: num("cumulative-layout-shift"), tbt: num("total-blocking-time"), fcp: num("first-contentful-paint"), si: num("speed-index"), ttfb: num("server-response-time"),
      weightKb: Math.round((A["total-byte-weight"]?.numericValue || 0) / 1024), requests: A["network-requests"]?.details?.items?.length || null,
      opps, failedSeo, failedA11y, field, origin,
      shot: strategy === "mobile" ? (A["final-screenshot"]?.details?.data || "") : "",
      /* the whole page as Google's test browser saw it (desktop only): the video scrolls it, the report crops it */
      fullShot: strategy === "desktop" ? (A["full-page-screenshot"]?.details?.screenshot?.data || "") : "",
      fullShotSize: strategy === "desktop" ? { w: A["full-page-screenshot"]?.details?.screenshot?.width || 0, h: A["full-page-screenshot"]?.details?.screenshot?.height || 0 } : null,
    };
  } catch (e: any) { return { error: clip(e?.message || "PageSpeed did not answer", 160) }; }
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  const q = req.query as Record<string, any>;
  const tok = String(q.t || "");
  if (!tok || createHash("sha256").update(tok).digest("hex") !== DESK_TASK_SHA) return res.status(401).json({ error: "Unauthorized" });
  let site = String(q.url || "").trim(); if (!site) return res.status(200).json({ error: "Give url=<their website>" });
  if (!/^https?:\/\//.test(site)) site = "https://" + site;
  const max = Math.max(5, Math.min(40, Number(q.max) || 30));
  const t0 = Date.now(); const deadline = t0 + 250_000; const left = () => deadline - Date.now();

  /* 1. Home page and how the domain answers */
  const home = await get(site, 20000);
  if (!home.html) return res.status(200).json({ error: "Could not open " + site + (home.err ? ": " + home.err : " (status " + home.status + ")") });
  const base = new URL(home.url || site); const host = base.hostname.replace(/^www\./, ""); const origin = base.origin;
  const variants = await Promise.all([
    get("http://" + host + "/", 10000, "GET"), get("http://www." + host + "/", 10000, "GET"),
    get("https://" + host + "/", 10000, "GET"), get("https://www." + host + "/", 10000, "GET"),
    get(origin + "/this-page-should-not-exist-" + Date.now().toString(36), 10000),
    get(origin + "/robots.txt", 8000), get(origin + "/llms.txt", 8000),
  ]);
  const [vHttp, vHttpWww, vHttps, vHttpsWww, notFound, robotsR, llmsR] = variants;
  const domain = {
    final: home.url, https: home.url.startsWith("https:"),
    variants: [["http://" + host, vHttp], ["http://www." + host, vHttpWww], ["https://" + host, vHttps], ["https://www." + host, vHttpsWww]].map(([u, r]: any) => ({ from: u, to: r.url, status: r.status, err: r.err })),
    oneHome: new Set([vHttp, vHttpWww, vHttps, vHttpsWww].filter((r) => r.status === 200).map((r) => r.url.replace(/\/$/, ""))).size <= 1,
    notFoundStatus: notFound.status, soft404: notFound.status === 200,
  };
  const robotsTxt = robotsR.status === 200 && !/<html/i.test(robotsR.html) ? robotsR.html.slice(0, 20000) : "";
  const blockedBots: string[] = [];
  if (robotsTxt) {
    const groups = robotsTxt.split(/\n(?=\s*user-agent:)/i);
    for (const bot of AI_BOTS.concat(["*"])) {
      const g = groups.find((x) => new RegExp("user-agent:\\s*" + bot.replace("*", "\\*") + "\\s*$", "im").test(x));
      if (g && /^\s*disallow:\s*\/\s*$/im.test(g)) blockedBots.push(bot);
    }
  }
  const robots = {
    found: !!robotsTxt, sitemaps: [...robotsTxt.matchAll(/^\s*sitemap:\s*(\S+)/gim)].map((m) => m[1]).slice(0, 5),
    disallow: [...robotsTxt.matchAll(/^\s*disallow:\s*(\S+)/gim)].map((m) => m[1]).slice(0, 25), blockedBots,
    aiBotsNamed: AI_BOTS.filter((b) => new RegExp("user-agent:\\s*" + b, "i").test(robotsTxt)),
  };
  const llms = { found: llmsR.status === 200 && !/<html/i.test(llmsR.html) && llmsR.html.trim().length > 20, bytes: llmsR.bytes };

  /* 2. Sitemap */
  const smTry = robots.sitemaps.length ? robots.sitemaps : [origin + "/sitemap.xml", origin + "/sitemap_index.xml"];
  const smUrls: string[] = []; const smFiles: J[] = []; const lastmods: string[] = [];
  const queue = [...smTry]; const seenSm = new Set<string>();
  while (queue.length && smFiles.length < 8 && left() > 200_000) {
    const u = queue.shift()!; if (seenSm.has(u)) continue; seenSm.add(u);
    const r = await get(u, 12000);
    const ok = r.status === 200 && /<(urlset|sitemapindex)/i.test(r.html);
    smFiles.push({ url: u, status: r.status, ok });
    if (!ok) continue;
    const p = locsFromSitemap(r.html); smUrls.push(...p.urls); lastmods.push(...p.lastmods); queue.push(...p.maps.slice(0, 10));
  }
  const sitemap = { files: smFiles, urls: new Set(smUrls).size, newest: lastmods.sort().slice(-1)[0] || "", oldest: lastmods.sort()[0] || "" };

  /* 3. Pages to crawl: the home page, its menu and links, then the sitemap */
  const homeFacts = pageFacts(home.url, home, host);
  const isPage = (u: string) => !/\.(jpe?g|png|gif|webp|svg|pdf|zip|mp4|css|js|xml|ico)(\?|$)/i.test(u) && !/\/(cart|checkout|account|login|my-account|wp-admin|search)\b/i.test(u) && !/[?&](add-to-cart|sort|filter|page)=/i.test(u);
  const cands = [...new Set([...homeFacts._links, ...smUrls].map((u) => u.replace(/\/$/, "") || u))].filter((u) => isPage(u) && u.replace(/\/$/, "") !== home.url.replace(/\/$/, ""));
  const low = (u: string) => /\/(info|privacy|terms|legal|dashboard|login|account|cart)(\/|$|\?)/i.test(u.replace(/^https?:\/\/[^/]+/, "") + "/");
  const pick = [...cands.filter((u) => !low(u)), ...cands.filter(low)].slice(0, max - 1);
  const crawled = await pool(pick, 6, async (u) => { if (left() < 120_000) return { url: u, skipped: true } as J; const r = await get(u, 12000); return r.html ? pageFacts(u, r, host) : { url: u, status: r.status, err: r.err } as J; });
  const pages: J[] = [homeFacts, ...crawled.filter((p) => !p.skipped)];

  /* 4. Broken links across everything crawled */
  const linkFrom = new Map<string, string>();
  for (const p of pages) for (const l of (p._links || [])) if (!linkFrom.has(l)) linkFrom.set(l, p.url);
  const crawledSet = new Set(pages.map((p) => String(p.url).replace(/\/$/, "")));
  const toCheck = [...linkFrom.keys()].filter((l) => isPage(l) && !crawledSet.has(l.replace(/\/$/, ""))).slice(0, 180);
  const checked = await pool(toCheck, 10, async (l) => { if (left() < 90_000) return null; const r = await get(l, 8000, "HEAD"); const r2 = (r.status === 405 || r.status === 403 || r.status === 0) ? await get(l, 8000) : r; return { url: l, status: r2.status, from: linkFrom.get(l) }; });
  const broken = [...checked.filter(Boolean) as J[], ...pages.filter((p) => p.status >= 400).map((p) => ({ url: p.url, status: p.status, from: linkFrom.get(p.url) || "" }))].filter((x) => x.status >= 400);
  const links = { internal: linkFrom.size, checked: checked.filter(Boolean).length + pages.length, broken: broken.slice(0, 40), brokenCount: broken.length };

  /* 5. Duplicates and gaps across the crawled pages */
  const dupe = (f: string) => { const m = new Map<string, string[]>(); for (const p of pages) { const v = String(p[f] || "").trim().toLowerCase(); if (!v) continue; m.set(v, [...(m.get(v) || []), p.url]); } return [...m.entries()].filter(([, u]) => u.length > 1).map(([v, u]) => ({ value: v.slice(0, 120), pages: u.slice(0, 8), count: u.length })); };
  const ok = pages.filter((p) => p.status === 200);
  const summary = {
    pagesCrawled: pages.length, pagesOk: ok.length,
    noTitle: ok.filter((p) => !p.title).map((p) => p.url), titleLong: ok.filter((p) => p.titleLen > 60).map((p) => p.url), titleShort: ok.filter((p) => p.title && p.titleLen < 25).map((p) => p.url),
    noDesc: ok.filter((p) => !p.desc).map((p) => p.url), descLong: ok.filter((p) => p.descLen > 160).map((p) => p.url), descShort: ok.filter((p) => p.desc && p.descLen < 70).map((p) => p.url),
    noH1: ok.filter((p) => !(p.h1 || []).length).map((p) => p.url), multiH1: ok.filter((p) => (p.h1 || []).length > 1).map((p) => p.url),
    thin: ok.filter((p) => p.words < 300).map((p) => ({ url: p.url, words: p.words })), noSchema: ok.filter((p) => !(p.schema || []).length).map((p) => p.url),
    noCanonical: ok.filter((p) => !p.canonical).map((p) => p.url), canonicalElsewhere: ok.filter((p) => p.canonical && p.canonicalSelf === false).map((p) => ({ url: p.url, canonical: p.canonical })),
    noindex: ok.filter((p) => p.noindex).map((p) => p.url), slow: ok.filter((p) => p.ms > 2500).map((p) => ({ url: p.url, ms: p.ms })),
    imagesNoAlt: ok.reduce((a, p) => a + (p.imagesNoAlt || 0), 0), images: ok.reduce((a, p) => a + (p.images || 0), 0),
    noOg: ok.filter((p) => !p.og?.title || !p.og?.image).map((p) => p.url),
    dupTitles: dupe("title"), dupDescs: dupe("desc"), dupH1: (() => { const m = new Map<string, string[]>(); for (const p of ok) { const v = String((p.h1 || [])[0] || "").toLowerCase(); if (v) m.set(v, [...(m.get(v) || []), p.url]); } return [...m.entries()].filter(([, u]) => u.length > 1).map(([v, u]) => ({ value: v, pages: u.slice(0, 8), count: u.length })); })(),
    schemaTypes: [...new Set(ok.flatMap((p) => p.schema || []))],
  };

  /* 6. Google PageSpeed: home page and the first two other pages, phone and desktop */
  let speed: J[] = [];
  if (q.psi !== "0") {
    /* the busiest money pages (product or service pages), never legal, account or blog index pages */
    const money = ok.filter((p) => p.url !== homeFacts.url && !/\/(info|privacy|terms|legal|dashboard|login|account|cart|contact|about|blogs?)(\/|$|\?)/i.test(new URL(p.url).pathname + "/") && !/privacy|terms|sign in/i.test(p.title || ""))
      .sort((a, b) => (b.words || 0) - (a.words || 0));
    const targets = [home.url, ...money.slice(0, 2).map((p) => p.url)];
    const jobs: [string, "mobile" | "desktop"][] = targets.flatMap((u, i) => (i === 0 ? [[u, "mobile"], [u, "desktop"]] : [[u, "mobile"]]) as [string, "mobile" | "desktop"][]);
    speed = await Promise.all(jobs.map(([u, s]) => psi(u, s)));
  }

  /* 7. What AI assistants answer when a buyer asks (only engines with a key set; never guessed) */
  let ai: J = { asked: false };
  const aq = String(q.aq || "").split("|").map((x) => x.trim()).filter(Boolean).slice(0, 4);
  if (q.ai === "1" && aq.length && left() > 40_000) {
    try {
      const V: any = { enabledEngines, brandTerms, detect, ask };
      const engines = V.enabledEngines().map((e: any) => e.key);
      const terms = V.brandTerms({ name: String(q.brand || ""), url: home.url });
      const jobs = aq.flatMap((question) => engines.map((engine: string) => ({ question, engine })));
      const answers = await pool(jobs, 6, async (j) => {
        try { const a = await Promise.race([V.ask(j.engine, j.question), new Promise((_, rej) => setTimeout(() => rej(new Error("timeout")), 30000))]) as any; const d = V.detect(a.text, a.sources || [], terms); return { ...j, mentioned: d.mentioned, linked: d.linked, text: clip(a.text, 1600), sources: (a.sources || []).slice(0, 8) }; }
        catch (e: any) { return { ...j, error: clip(e?.message, 80) }; }
      });
      ai = { asked: true, engines, terms, answers };
    } catch (e: any) { ai = { asked: false, error: clip(e?.message, 120) }; }
  }

  for (const p of pages) delete p._links;
  return res.status(200).json({
    ok: true, at: new Date().toISOString(), site: home.url, host, seconds: Math.round((Date.now() - t0) / 1000),
    domain, robots, llms, sitemap, summary, links, pages, speed, ai,
  });
}
