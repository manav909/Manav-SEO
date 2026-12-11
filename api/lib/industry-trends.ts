/* Industry trends for the free offer audit.
   One live web search (Perplexity sonar, or Claude web search when no Perplexity key) per deep audit: what business this is,
   where it sells, and the 3 current trends in its industry that change how
   customers search for, compare or choose it. Every trend must carry a source
   link from the search itself, or it is dropped. Never throws: on any problem
   the report simply has no trends section. */

export type Trend = { title: string; why: string; source: string; host: string };
export type BusySeason = { busy: string; start: number; end: number; why: string; source: string; host: string };
export type IndustryTrends = { industry: string; market: string; items: Trend[]; at: string; season?: BusySeason | null };
/* why the last call returned what it did, for diagnosis (never shown to visitors) */
export let lastTrendsStatus = "";
function baseDomain(h: string): string { const p = h.split("."); const two = p.slice(-2).join("."); return /^(co|com|org|net|gov|ac|edu)\.[a-z]{2}$/.test(two) && p.length > 2 ? p.slice(-3).join(".") : two; }

const TIMEOUT_MS = 22000;

function tidy(s: any, max: number): string {
  return String(s || "")
    .replace(/\s*[—–]\s*/g, ", ")   // no em or en dashes
    .replace(/\[\d+\]/g, "")                  // citation markers like [1]
    .replace(/\*\*/g, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, max);
}

function hostOf(u: string): string {
  try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return ""; }
}

export async function industryTrends(url: string, brand: string): Promise<IndustryTrends | null> {
  const key = process.env.PERPLEXITY_API_KEY;
  const akey = process.env.ANTHROPIC_API_KEY;
  if (!key && !akey) { lastTrendsStatus = "no_key"; return null; }
  const now = new Date();
  const month = now.toLocaleString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
  const prompt =
    `Look up the website ${url}${brand ? ` (${brand})` : ""}.\n` +
    `1. Name the type of business in 2 to 5 plain words, and its main market (a country, or a city and country).\n` +
    `2. Give the 3 most important trends from the last 12 months (it is now ${month}) in that industry and market that change how customers search for, compare or choose a business like this one. Prefer trends about search, AI answers, reviews, local discovery, pricing or buying behaviour.\n` +
    `3. Name the busy season for this industry in this market: the months when customer demand is highest. Give the first and last month as numbers (1 to 12), the months in words, one plain sentence on why, and the URL of the source you found it in. Only include it if you can back it with a source URL from your search.\n` +
    `For each trend: a title of at most 8 words, one plain-English sentence (at most 30 words) on what it means for this business, and the URL of the source you found it in. Only include a trend you can back with a source URL from your search. Do not mention the website by name in the trends.\n` +
    `Reply with JSON only, no other text: {"industry":"","market":"","trends":[{"title":"","why":"","source":""}],"season":{"busy":"","start":0,"end":0,"why":"","source":""}}`;
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), key ? TIMEOUT_MS : 75000);
  const sys = "You are a careful market researcher. You only state what your sources support, and you answer in valid JSON.";
  try {
    let text = "";
    let citedUrls: string[] = [];
    if (key) {
      /* Perplexity sonar: one search, sources in citations */
      const r = await fetch("https://api.perplexity.ai/chat/completions", {
        method: "POST",
        signal: ctl.signal,
        headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
        body: JSON.stringify({
          model: process.env.PERPLEXITY_TRENDS_MODEL || "sonar",
          max_tokens: 900,
          temperature: 0.2,
          messages: [{ role: "system", content: sys }, { role: "user", content: prompt }],
        }),
      });
      if (!r.ok) { lastTrendsStatus = "http_" + r.status; return null; }
      const j: any = await r.json();
      text = String(j?.choices?.[0]?.message?.content || "");
      citedUrls = [
        ...(Array.isArray(j?.citations) ? j.citations : []),
        ...(Array.isArray(j?.search_results) ? j.search_results.map((x: any) => x?.url) : []),
      ];
    } else {
      /* Claude with live web search: sources are the pages the search tool actually returned */
      const r = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        signal: ctl.signal,
        headers: { "Content-Type": "application/json", "x-api-key": akey || "", "anthropic-version": "2023-06-01" },
        body: JSON.stringify({
          model: process.env.TRENDS_MODEL || "claude-sonnet-4-6",
          max_tokens: 1400,
          system: sys,
          tools: [{ type: "web_search_20250305", name: "web_search", max_uses: 4 }],
          messages: [{ role: "user", content: prompt }],
        }),
      });
      if (!r.ok) { lastTrendsStatus = "a_http_" + r.status; return null; }
      const j: any = await r.json();
      const blocks: any[] = Array.isArray(j?.content) ? j.content : [];
      for (const bl of blocks) {
        if (bl?.type === "text") {
          text += String(bl.text || "");
          for (const c of (Array.isArray(bl.citations) ? bl.citations : [])) if (c?.url) citedUrls.push(c.url);
        } else if (bl?.type === "web_search_tool_result" && Array.isArray(bl.content)) {
          for (const x of bl.content) if (x?.url) citedUrls.push(x.url);
        }
      }
    }
    const m = text.match(/\{[\s\S]*\}/);
    if (!m) { lastTrendsStatus = "no_json"; return null; }
    let p: any;
    try { p = JSON.parse(m[0]); } catch { lastTrendsStatus = "bad_json"; return null; }
    const cited = new Set<string>(citedUrls.filter((u: any) => typeof u === "string").map((u: string) => baseDomain(hostOf(u))).filter(Boolean));
    const site = hostOf(url);
    const items: Trend[] = (Array.isArray(p?.trends) ? p.trends : [])
      .map((t: any) => {
        const source = String(t?.source || "").trim();
        const host = hostOf(source);
        return { title: tidy(t?.title, 70), why: tidy(t?.why, 240), source, host };
      })
      /* keep only trends with a real http source that the search itself returned, never the audited site */
      .filter((t: Trend) => t.title && t.why && /^https?:\/\//.test(t.source) && t.host && baseDomain(t.host) !== baseDomain(site) && cited.size > 0 && cited.has(baseDomain(t.host)))
      .slice(0, 3);
    /* busy season: kept only with a real source the search returned */
    let season: BusySeason | null = null;
    const ps = p?.season;
    if (ps && typeof ps === "object") {
      const src = String(ps.source || "").trim(), h = hostOf(src);
      const st = Math.round(Number(ps.start)), en = Math.round(Number(ps.end));
      if (/^https?:\/\//.test(src) && h && baseDomain(h) !== baseDomain(site) && cited.size > 0 && cited.has(baseDomain(h)) && st >= 1 && st <= 12 && en >= 1 && en <= 12) {
        season = { busy: tidy(ps.busy, 40), start: st, end: en, why: tidy(ps.why, 220), source: src, host: h };
      }
    }
    if (!items.length && season) { lastTrendsStatus = "season_only"; return { industry: tidy(p?.industry, 60), market: tidy(p?.market, 60), items: [], at: now.toISOString(), season }; }
    if (!items.length) { lastTrendsStatus = "no_sourced_trends:" + (Array.isArray(p?.trends) ? p.trends.length : 0) + "/" + cited.size; return null; }
    lastTrendsStatus = "ok";
    return { industry: tidy(p?.industry, 60), market: tidy(p?.market, 60), items, at: now.toISOString(), season };
  } catch (e: any) {
    lastTrendsStatus = e?.name === "AbortError" ? "timeout" : "error";
    return null;
  } finally {
    clearTimeout(timer);
  }
}
