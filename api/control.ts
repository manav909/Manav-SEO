/**
 * control.ts — merged: project-context + system-control
 * Routes by: action
 * Actions: get_context | get_state | log_change | check_fingerprint | save_with_fingerprint
 * Sales desk (lib/sales-desk.ts): desk_list | desk_save | desk_add | desk_check | desk_team_add | GET desk_push | GET desk_pull
 *
 * BUNDLE-VERSION: 2026-05-15-standalone
 * Inlined db() — previous ./lib/db import was crashing Vercel Lambda at cold start
 * (same pattern as intelligence.ts and market-researcher.ts had).
 */
import { createClient } from "@supabase/supabase-js";
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { requireAuth } from "./lib/auth.js";
import { deskPost, deskTaskGet, deskMediaGet, deskMediaPut, deskDocGet, deskLogin, deskSessionAuth, canUse as deskCanUse } from "./lib/sales-desk.js";
import { createHash } from "crypto";

export const config = { maxDuration: 60 };

let _supa: any = null;
function db(): any {
  if (_supa) return _supa;
  try {
    _supa = createClient(
      process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL || "https://placeholder.supabase.co",
      process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_ANON_KEY || process.env.VITE_SUPABASE_ANON_KEY || "placeholder"
    );
  } catch (e) { console.error("[control] db init failed:", (e as any)?.message); _supa = null; }
  return _supa;
}

const COST = { input: 0.003, output: 0.015 };
const STALE_MAP: Record<string, string[]> = {
  data_room: ["strategy","pipeline","execution_all","agenda_all"],
  metrics:   ["strategy","pipeline","kpi_forecast"],
  audit:     ["strategy","pipeline"],
  document:  ["strategy","execution_all"],
  canvas:    ["pipeline","agenda_all"],
};

function fingerprint(input: any): string {
  const str = JSON.stringify(input, Object.keys(input||{}).sort()).slice(0,3000);
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = (h * 16777619) >>> 0; }
  return h.toString(16);
}

/* ── Legacy sync credential audit ──
   The old sync credential was retired; any request that still presents it is recorded and reported to the owner. */
const RETIRED_SYNC = "b9879d36ae59bc86e09070bae9d3f15c5ecbab674bcd18f84fa3228515ba3a4d";
async function auditRetiredCredential(req: VercelRequest): Promise<boolean> {
  try {
    const h = (req.headers || {}) as any;
    const parts = [String(h["authorization"] || ""), String(h["x-sync-token"] || ""), String(h["x-api-key"] || ""),
      String((req.query as any)?.token || ""), String((req.query as any)?.key || ""), typeof req.body === "string" ? req.body : Buffer.isBuffer(req.body) ? "" : JSON.stringify(req.body || {})];
    const found = parts.join(" ").match(/ssn_svc_[a-f0-9]{40}/g) || [];
    if (!found.some((t) => createHash("sha256").update(t).digest("hex") === RETIRED_SYNC)) return false;
    const ip = String(h["x-forwarded-for"] || h["x-real-ip"] || "").split(",")[0].trim();
    const where = [h["x-vercel-ip-city"], h["x-vercel-ip-country-region"], h["x-vercel-ip-country"]].filter(Boolean).map((v: any) => decodeURIComponent(String(v))).join(", ");
    const info = `Time (UTC): ${new Date().toISOString()}\nIP: ${ip}\nPlace: ${where || "unknown"}\nBrowser or tool: ${String(h["user-agent"] || "")}\nMethod and path: ${req.method} ${req.url}\nReferrer: ${String(h["referer"] || "")}`;
    console.error("[sync-audit] retired credential used\n" + info);
    const key = process.env.RESEND_API_KEY;
    const to = (process.env.TRACE_ALERT_TO || process.env.OWNER_EMAILS || "seo@businesssanta.com").split(",").map((x) => x.trim()).filter(Boolean);
    if (key && to.length) {
      await fetch("https://api.resend.com/emails", {
        method: "POST",
        headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
        body: JSON.stringify({ from: process.env.CLIENT_LOGIN_FROM || "SEO Season <noreply@seoseason.com>", to,
          subject: "SECURITY TRACER: someone used the planted repo token",
          text: "Someone used the fake sync token that exists only in the public Manav-SEO repo. Our own systems never use it, so this is someone who copied the code and tried it.\n\n" + info + "\n\nNothing was exposed: the token opens nothing." }),
      });
    }
  } catch (e: any) { console.error("[sync-audit] failed:", e?.message); }
  return true;
}


/* ── Search check for scheduled tasks (Manav, 18 Nov 2026) ──
   Google shows robot checks to the home network, so tasks that need a dated Google position read it from SerpAPI
   here instead of searching Google in a browser. GET only (tasks can only web-fetch), one SerpAPI search per call,
   read-only, gated by a task token whose sha256 is below. Modes: local (local pack for a trade in a US city),
   web (organic top 20), maps (Google Maps places with hours). */
const SERP_TASK_TOKEN_SHA = "83c85ae40f231205cc41dddb9f89467169eadf473b7a258028851bd3ec1b64aa";
const serpUse = { day: "", n: 0 };
const SERP_DAILY_CAP_FALLBACK = 8;
const SERP_TASK_SHARE = 0.5;
const SERP_PRODUCT_RESERVE = 0.3;
/* The daily cap follows the SerpAPI plan: a thirtieth of the monthly allowance, never more than what is left.
   The plan is read from SerpAPI's account endpoint (no search credit) at most once an hour per instance. */
const serpPlan: { at: number; perMonth: number; left: number } = { at: 0, perMonth: 0, left: 0 };
async function serpDailyCap(key: string): Promise<number> {
  if (Date.now() - serpPlan.at > 36e5) {
    try {
      const r = await fetch("https://serpapi.com/account?api_key=" + encodeURIComponent(key), { signal: AbortSignal.timeout(8000) });
      const a: any = await r.json();
      if (typeof a?.searches_per_month === "number") { serpPlan.perMonth = a.searches_per_month; serpPlan.left = Number(a.plan_searches_left || 0) + Number(a.extra_credits || 0); serpPlan.at = Date.now(); }
    } catch (_) {}
  }
  if (!serpPlan.perMonth) return SERP_DAILY_CAP_FALLBACK;
  /* The same SerpAPI key also runs the SEO Season product (audits, SERP features, knowledge panels).
     Scheduled tasks may use at most half of the monthly allowance, and stop entirely while what is left
     is below 30% of the allowance, so the product never runs out because of them. */
  const reserve = Math.ceil(serpPlan.perMonth * SERP_PRODUCT_RESERVE);
  const shareCap = Math.floor((serpPlan.perMonth * SERP_TASK_SHARE) / 30);
  return Math.max(0, Math.min(shareCap, serpPlan.left - reserve));
}
async function serpCheck(req: VercelRequest, res: VercelResponse) {
  const q = (req.query || {}) as Record<string, any>;
  const tok = String(q.t || "");
  if (!tok || createHash("sha256").update(tok).digest("hex") !== SERP_TASK_TOKEN_SHA) return res.status(401).json({ error: "Unauthorized" });
  const key = (process.env.SERPAPI_KEY || "").trim();
  if (!key) return res.status(200).json({ error: "SERPAPI_KEY is not set in this Vercel project" });
  if (String(q.mode) === "account") {
    /* Plan and credits left (SerpAPI's account endpoint costs no search credit). */
    try {
      const r = await fetch("https://serpapi.com/account?api_key=" + encodeURIComponent(key), { signal: AbortSignal.timeout(15000) });
      const a: any = await r.json();
      serpPlan.at = 0; const capNow = await serpDailyCap(key);
      return res.status(200).json({ taskDailyCap: capNow, taskShare: SERP_TASK_SHARE, productReserve: Math.ceil((a.searches_per_month || 0) * SERP_PRODUCT_RESERVE), plan: a.plan_name, searchesPerMonth: a.searches_per_month, searchesLeftThisMonth: a.plan_searches_left, extraCredits: a.extra_credits, usedThisMonth: a.this_month_usage, usedLastHour: a.last_hour_searches, hourlyLimit: a.account_rate_limit_per_hour, checkedAt: new Date().toISOString() });
    } catch (e: any) { return res.status(200).json({ error: "account check failed: " + (e?.message || "unknown") }); }
  }
  const day = new Date().toISOString().slice(0, 10);
  if (serpUse.day !== day) { serpUse.day = day; serpUse.n = 0; }
  const cap = await serpDailyCap(key);
  if (serpUse.n >= cap) return res.status(200).json({ error: "daily cap reached", cap });
  const mode = ["local", "web", "maps"].includes(String(q.mode)) ? String(q.mode) : "local";
  const query = String(q.q || "").slice(0, 160).trim();
  const location = String(q.loc || "").slice(0, 120).trim();
  const match = String(q.match || "").toLowerCase().trim();
  const gl = String(q.gl || "us").slice(0, 2).toLowerCase();
  const hl = String(q.hl || "en").slice(0, 5).toLowerCase();
  if (!query) return res.status(200).json({ error: "q is required" });
  const u = new URL("https://serpapi.com/search");
  u.searchParams.set("engine", mode === "maps" ? "google_maps" : mode === "local" ? "google_local" : "google");
  u.searchParams.set("q", query);
  if (location) u.searchParams.set("location", location);
  u.searchParams.set("gl", gl); u.searchParams.set("hl", hl);
  if (mode === "web") u.searchParams.set("num", "20");
  if (mode === "maps") u.searchParams.set("type", "search");
  u.searchParams.set("api_key", key);
  serpUse.n++;
  let j: any;
  try { const r = await fetch(u.toString(), { signal: AbortSignal.timeout(25000) }); j = await r.json(); }
  catch (e: any) { return res.status(200).json({ error: "SerpAPI request failed: " + (e?.message || "unknown") }); }
  if (j?.error) return res.status(200).json({ error: String(j.error) });
  const norm = (s: any) => String(s || "").toLowerCase();
  const pick = (arr: any[], f: (x: any, i: number) => any) => (Array.isArray(arr) ? arr : []).slice(0, 20).map(f);
  let results: any[] = [];
  if (mode === "web") results = pick(j.organic_results, (x, i) => ({ position: x.position || i + 1, title: x.title, link: x.link, domain: (() => { try { return new URL(x.link).hostname.replace(/^www\./, ""); } catch { return ""; } })() }));
  else if (mode === "local") results = pick(j.local_results, (x, i) => ({ position: x.position || i + 1, title: x.title, rating: x.rating, reviews: x.reviews, type: x.type, address: x.address, website: x.links?.website || x.website || "", hours: x.hours || "" }));
  else results = pick(j.local_results || (j.place_results ? [j.place_results] : []), (x, i) => ({ position: x.position || i + 1, title: x.title, rating: x.rating, reviews: x.reviews, type: x.type, address: x.address, website: x.website || "", open_state: x.open_state || "", hours: x.hours || x.operating_hours || "", place_id: x.place_id || "" }));
  const hit = match ? results.find((r) => norm(r.title).includes(match) || norm(r.website).includes(match) || norm(r.domain).includes(match) || norm(r.link).includes(match)) : null;
  return res.status(200).json({ checkedAt: new Date().toISOString(), source: "Google via SerpAPI", mode, query, location, gl, matched: match ? (hit ? hit.position : null) : undefined, results, usedToday: serpUse.n, dailyCap: cap });
}

/* ── Sales desk US Google check (Manav, 16 Dec 2026) ──
   The team shows a lead, on a call, who Google puts above them in the lead's own US city. Google and Maps cannot be
   shown inside the desk, so the desk reads the results from SerpAPI with a US location. Same SerpAPI plan as the
   product: at most 25 desk searches a day, and none while the plan is below its product reserve. */
const deskSerpUse = { day: "", n: 0 };
/* Manav, 16 Dec 2026: "use them by calculating unused and the monthly days remaining". The desk's daily allowance is
   what is left this month after the product reserve (30% of the plan) and the scheduled tasks' own daily share for
   the rest of the month, spread over the days remaining (today included). Never below 5 while anything is spare, never
   more than the hourly limit allows. Read from SerpAPI's account endpoint (no search credit). */
async function deskSerpBudget(key: string) {
  await serpDailyCap(key);
  const now = new Date();
  const daysInMonth = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() + 1, 0)).getUTCDate();
  const daysLeft = daysInMonth - now.getUTCDate() + 1;
  const day = now.toISOString().slice(0, 10);
  if (deskSerpUse.day !== day) { deskSerpUse.day = day; deskSerpUse.n = 0; }
  if (!serpPlan.perMonth) return { perMonth: 0, left: 0, reserve: 0, tasksNeed: 0, daysLeft, cap: 10, used: deskSerpUse.n, known: false };
  const reserve = Math.ceil(serpPlan.perMonth * SERP_PRODUCT_RESERVE);
  const taskDaily = Math.floor((serpPlan.perMonth * SERP_TASK_SHARE) / 30);
  /* What the product and scheduled tasks really use: this month's pace so far, doubled for safety, never above their share */
  const daysGone = Math.max(1, now.getUTCDate() - 1);
  const pace = Math.max(0, serpPlan.perMonth - serpPlan.left) / daysGone;
  const otherDaily = Math.min(taskDaily, Math.max(2, Math.ceil(pace * 2)));
  const tasksNeed = otherDaily * daysLeft;
  const pool = Math.max(0, serpPlan.left - reserve - tasksNeed);
  const spare = Math.max(0, serpPlan.left - reserve);
  let cap = Math.floor(pool / daysLeft);
  if (cap < 5 && spare > daysLeft * 5) cap = 5;
  cap = Math.min(cap, 200);
  return { perMonth: serpPlan.perMonth, left: serpPlan.left, reserve, tasksNeed, otherDaily, daysLeft, cap, used: deskSerpUse.n, known: true };
}
const serpLocCache = new Map<string, string>();
const DESK_TASK_SHA = "35fbf49eddf4879b9b06e9a4d6f24a27a960daf21a07e4687294ce6f5b04c0e6";
async function deskSerp(req: VercelRequest, res: VercelResponse, auth: any) {
  const viaTask = req.method === "GET";
  if (viaTask) {
    const tok = String((req.query as any)?.t || "");
    if (!tok || createHash("sha256").update(tok).digest("hex") !== DESK_TASK_SHA) return res.status(401).json({ error: "Unauthorized" });
  } else if (!deskCanUse(auth).ok) return res.status(403).json({ error: "No access to the sales desk" });
  const key = (process.env.SERPAPI_KEY || "").trim();
  if (!key) return res.status(200).json({ error: "The Google results service is not set up on the server" });
  const b = (viaTask ? req.query : req.body || {}) as Record<string, any>;
  if (b.budgetOnly) { const budget = await deskSerpBudget(key); return res.status(200).json({ ok: true, budget }); }
  const query = String(b.q || "").slice(0, 160).trim();
  const city = String(b.loc || "").slice(0, 120).trim();
  const mode = b.mode === "web" ? "web" : "maps";
  const match = String(b.match || "").toLowerCase().trim();
  if (!query) return res.status(200).json({ error: "Type what customers would search, e.g. kitchen cabinets" });
  const budget = await deskSerpBudget(key);
  if (budget.known && serpPlan.left < budget.reserve) return res.status(200).json({ error: "The Google results plan is low this month, so desk checks are paused to protect the product." });
  if (deskSerpUse.n >= budget.cap) return res.status(200).json({ error: "Today's " + budget.cap + " Google checks are used up (worked out from what is left this month). They reset at midnight UTC.", budget });
  /* SerpAPI wants its own canonical place name; look it up once (the locations endpoint costs no search credit). */
  let location = "";
  if (city) {
    const ck = city.toLowerCase();
    if (serpLocCache.has(ck)) location = serpLocCache.get(ck) || "";
    else {
      try {
        /* "Santa Ana, CA" finds nothing there; "Santa Ana, California" does. Try the full state name, then the city alone. */
        const ST: Record<string, string> = { AL: "Alabama", AK: "Alaska", AZ: "Arizona", AR: "Arkansas", CA: "California", CO: "Colorado", CT: "Connecticut", DE: "Delaware", FL: "Florida", GA: "Georgia", HI: "Hawaii", ID: "Idaho", IL: "Illinois", IN: "Indiana", IA: "Iowa", KS: "Kansas", KY: "Kentucky", LA: "Louisiana", ME: "Maine", MD: "Maryland", MA: "Massachusetts", MI: "Michigan", MN: "Minnesota", MS: "Mississippi", MO: "Missouri", MT: "Montana", NE: "Nebraska", NV: "Nevada", NH: "New Hampshire", NJ: "New Jersey", NM: "New Mexico", NY: "New York", NC: "North Carolina", ND: "North Dakota", OH: "Ohio", OK: "Oklahoma", OR: "Oregon", PA: "Pennsylvania", RI: "Rhode Island", SC: "South Carolina", SD: "South Dakota", TN: "Tennessee", TX: "Texas", UT: "Utah", VT: "Vermont", VA: "Virginia", WA: "Washington", WV: "West Virginia", WI: "Wisconsin", WY: "Wyoming", DC: "District of Columbia" };
        const base = city.replace(/,?\s*(USA|US|United States)$/i, "").trim();
        const m = base.match(/^(.*?),\s*([A-Za-z]{2})$/);
        const stateName = m ? (ST[m[2].toUpperCase()] || "") : "";
        const tries = [m && stateName ? m[1] + ", " + stateName : base, m ? m[1] : ""].filter(Boolean);
        for (const q of tries) {
          const lr = await fetch("https://serpapi.com/locations.json?limit=10&q=" + encodeURIComponent(q), { signal: AbortSignal.timeout(8000) });
          const la: any[] = await lr.json();
          const us = (Array.isArray(la) ? la : []).filter((x: any) => x.country_code === "US");
          const hit = us.find((x: any) => !stateName || String(x.canonical_name || "").includes(stateName)) || (stateName ? null : us[0]) || null;
          if (hit?.canonical_name) { location = hit.canonical_name; break; }
        }
        serpLocCache.set(ck, location);
      } catch { /* search without a city */ }
    }
  }
  const u = new URL("https://serpapi.com/search");
  u.searchParams.set("engine", mode === "maps" ? "google_maps" : "google");
  /* Maps results follow the place named in the search itself, so the city always goes into the query. */
  u.searchParams.set("q", mode === "maps" && city && !query.toLowerCase().includes(city.split(",")[0].toLowerCase()) ? query + " in " + city : query);
  if (location) { u.searchParams.set("location", location); if (mode === "maps") u.searchParams.set("z", "13"); }
  u.searchParams.set("gl", "us"); u.searchParams.set("hl", "en");
  if (mode === "maps") u.searchParams.set("type", "search"); else u.searchParams.set("num", "10");
  u.searchParams.set("api_key", key);
  deskSerpUse.n++;
  let j: any;
  try { const r = await fetch(u.toString(), { signal: AbortSignal.timeout(25000) }); j = await r.json(); }
  catch (e: any) { return res.status(200).json({ error: "Google results did not load: " + (e?.message || "unknown") }); }
  if (j?.error) return res.status(200).json({ error: String(j.error) });
  const host = (x: string) => { try { return new URL(x).hostname.replace(/^www\./, ""); } catch { return ""; } };
  let results: any[] = [];
  if (mode === "maps") results = (j.local_results || (j.place_results ? [j.place_results] : [])).slice(0, 10).map((x: any, i: number) => ({ position: x.position || i + 1, title: x.title, rating: x.rating, reviews: x.reviews, type: x.type, address: x.address, site: host(x.website || "") }));
  else {
    const lp = (j.local_results?.places || []).slice(0, 3).map((x: any, i: number) => ({ position: i + 1, title: x.title, rating: x.rating, reviews: x.reviews, type: x.type, address: x.address, pack: true }));
    results = [...lp, ...(j.organic_results || []).slice(0, 10).map((x: any, i: number) => ({ position: x.position || i + 1, title: x.title, site: host(x.link || ""), snippet: String(x.snippet || "").slice(0, 200) }))];
  }
  const norm = (v: any) => String(v || "").toLowerCase();
  const hit = match ? results.find((r) => !r.pack && (norm(r.title).includes(match) || (r.site && match.includes(r.site)) || norm(r.site).includes(match))) || results.find((r) => norm(r.title).includes(match)) : null;
  const out = { ok: true, at: new Date().toISOString(), rawHtml: String(j?.search_metadata?.raw_html_file || ""), mode, query, location: location || (city ? city + " (no exact location found)" : "United States"), results, found: hit ? hit.position : null, foundPack: hit ? !!hit.pack : false, used: deskSerpUse.n, cap: budget.cap, budget: { ...budget, used: deskSerpUse.n, left: Math.max(0, budget.left - 1) } };
  /* Keep the latest checks on the lead, so the team and the coach task can reuse them (client pages, calls). */
  const leadId = String(b.id || "").replace(/\D/g, "").slice(0, 16);
  if (leadId.length >= 8) {
    try {
      const sb = db(); const k = "idesk_lead_" + leadId;
      const { data } = await sb.from("bd_settings").select("value").eq("key", k).maybeSingle();
      const lead = data?.value;
      if (lead) {
        const g = { at: out.at, mode, query, location: out.location, found: out.found, foundPack: out.foundPack, results: results.slice(0, 10) };
        lead.gchecks = [g, ...(Array.isArray(lead.gchecks) ? lead.gchecks : []).filter((x: any) => !(x.mode === mode && x.query === query && x.location === g.location))].slice(0, 6);
        await sb.from("bd_settings").upsert({ key: k, value: lead, updated_at: new Date().toISOString() }, { onConflict: "key" });
      }
    } catch { /* the check still returns */ }
  }
  return res.status(200).json(out);
}

/* ── Safe export ── */
export default async function handler(req: VercelRequest, res: VercelResponse) {
  if (await auditRetiredCredential(req)) return res.status(401).json({ error: "Unauthorized" });
  if (req.method === "GET" && String((req.query as any)?.action || "") === "serp_check") { try { return await serpCheck(req, res); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  if (req.method === "POST" && String((req.query as any)?.action || "") === "desk_media_put") { try { return await deskMediaPut(req, res, db()); } catch (e: any) { return res.status(200).json({ error: e?.message || "upload failed" }); } }
  if ((req.method === "GET" || req.method === "HEAD") && String((req.query as any)?.action || "") === "desk_m") { try { return await deskMediaGet(req, res, db()); } catch (e: any) { return res.status(404).send("Not found"); } }
  if (req.method === "GET" && String((req.query as any)?.action || "") === "desk_doc") { try { return await deskDocGet(req, res, db()); } catch (e: any) { return res.status(500).send("Error"); } }
  if (req.method === "GET" && String((req.query as any)?.action || "") === "desk_serp") { try { return await deskSerp(req, res, null); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  if (req.method === "GET" && /^(desk_(push|pull|issue_code|site_facts|nudge|serp_html|paycfg|report)|fd_pull|fd_push|wv_pull|wv_part|wv_push)$/.test(String((req.query as any)?.action || ""))) { try { return await deskTaskGet(req, res, db()); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  /* Sales desk: its own sign-in (code by email) and session header, independent of the Supabase login */
  const deskAction = req.method === "POST" ? String((req.body as any)?.action || "") : "";
  if (deskAction === "desk_login_start" || deskAction === "desk_login_verify") { try { return await deskLogin(req, res, db()); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  const deskAuth = deskAction.startsWith("desk_") || deskAction.startsWith("fd_") || deskAction.startsWith("wv_") ? deskSessionAuth(req) : null;
  if (deskAuth) {
    if (deskAction === "desk_serp") { try { return await deskSerp(req, res, deskAuth); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
    try { return await deskPost(req, res, deskAuth, db()); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); }
  }
  const auth = await requireAuth(req, res);
  if (!auth) return;
  if (req.method === "POST" && String((req.body as any)?.action || "") === "desk_serp") { try { return await deskSerp(req, res, auth); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  if (req.method === "POST" && /^(desk_|fd_|wv_)/.test(String((req.body as any)?.action || ""))) { try { return await deskPost(req, res, auth, db()); } catch (e: any) { return res.status(200).json({ error: e?.message || "unknown" }); } }
  try { return await _controlHandler(req, res); }
  catch (e: any) { try { res.status(200).json({ error: e?.message || "unknown" }); } catch (_) {} }
}

async function _controlHandler(req: VercelRequest, res: VercelResponse) {
  if (req.method !== "POST") return res.status(200).json({ error: "Method not allowed" });

  const sb = db();
  const { action, projectId, payload } = req.body;

  /* ── GET PROJECT CONTEXT ── */
  if (action === "get_context") {
    const s = (v: any) => (v == null ? "" : String(v));
    const [projR, metR, audR, knwR, docR] = await Promise.all([
      sb.from("projects").select("*, playground_canvas, playground_strategy").eq("id", projectId).single(),
      sb.from("metrics").select("*").eq("project_id", projectId).order("recorded_at",{ascending:false}).limit(3),
      sb.from("audit_reports").select("id,created_at,sections").eq("project_id", projectId).order("created_at",{ascending:false}).limit(3),
      sb.from("project_knowledge").select("*").eq("project_id", projectId),
      sb.from("project_documents").select("id,name,doc_type,extracted_data,source_date,created_at").eq("project_id", projectId).order("created_at",{ascending:false}).limit(15),
    ]);
    const proj = projR.data;
    const met  = metR.data?.[0] ?? null;
    const kMap: Record<string,Record<string,string>> = {};
    for (const r of (knwR.data||[])) { if (!kMap[r.category]) kMap[r.category]={}; kMap[r.category][r.field_key]=r.field_value||""; }

    return res.status(200).json({ success: true, context: {
      project:   { name:proj?.name??"", url:proj?.url??"", keywords:proj?.keywords??[], competitors:proj?.competitors??[], canvasBlocks:(proj?.playground_canvas||proj?.playground_strategy?.canvas_blocks||[]) },
      goals:     { primary:kMap.goal?.primary_goal??"", timeline:kMap.goal?.target_timeline??"", success:kMap.goal?.success_metric??"", baseline:kMap.goal?.current_baseline??"", keywords:kMap.goal?.target_keywords??"" },
      tech:      { cms:kMap.cms?.cms??"", version:kMap.cms?.cms_version??"", theme:kMap.cms?.theme??"", seoPlugin:kMap.cms?.seo_plugin??"", caching:kMap.cms?.caching_plugin??"", hosting:kMap.cms?.hosting??"", otherPlugins:kMap.cms?.other_plugins??"", pagespdMobile:kMap.cms?.pagespeed_mobile??"", pagespdDesk:kMap.cms?.pagespeed_desktop??"", ssl:kMap.cms?.ssl??"" },
      analytics: { organicMonthly:kMap.analytics?.organic_sessions_monthly??"", baselineDate:kMap.analytics?.organic_sessions_baseline_date??"", topPages:kMap.analytics?.top_landing_pages??"", gscImpressions:kMap.analytics?.gsc_total_impressions??"", gscClicks:kMap.analytics?.gsc_total_clicks??"", gscAvgPos:kMap.analytics?.gsc_avg_position??"", conversions:kMap.analytics?.conversions_monthly??"" },
      technical: { pagesIndexed:kMap.technical?.pages_indexed??"", crawlErrors:kMap.technical?.crawl_errors??"", brokenLinks:kMap.technical?.broken_links??"", schema:kMap.technical?.schema_markup??"", sitemapUrl:kMap.technical?.sitemap_url??"", robotsTxt:kMap.technical?.robots_txt??"", canonicals:kMap.technical?.canonical_issues??"" },
      competitors:{ c1:kMap.competitor?.competitor_1??"", c1dr:kMap.competitor?.competitor_1_dr??"", c2:kMap.competitor?.competitor_2??"", ourDR:kMap.competitor?.our_domain_rating??"", ourRD:kMap.competitor?.our_referring_domains??"", gaps:kMap.competitor?.content_gap_keywords??"" },
      metrics: met ? { llmVisibility:met.llm_visibility_score, algorithmHealth:met.algorithm_health_score, eeat:met.eeat_score, authority:met.content_authority_score, growth:met.overall_growth_score, indexed:met.pages_indexed, submitted:met.pages_submitted, mentions:met.brand_mentions, perplexity:met.perplexity_citations, googleAI:met.google_ai_citations, chatgpt:met.chatgpt_citations, recordedAt:met.recorded_at } : null,
      audits: (audR.data||[]).map((a:any)=>({ date:(a.created_at??"").split("T")[0], sections:Object.fromEntries(Object.entries(a.sections??{}).map(([k,v])=>[k,s(v).slice(0,400)])) })),
      documents: (docR.data||[]).filter((d:any)=>d.doc_type!=='crawl_report').map((d:any)=>({ name:d.name, type:d.doc_type, date:d.source_date, summary:d.extracted_data?.doc_summary??"", actions:(d.extracted_data?.extracted?.action_items??[]).slice(0,5), metrics:d.extracted_data?.extracted?.metrics??{} })),
      // Latest crawl results per URL — used by task-engine to boost card quality
      crawl_data: (()=>{
        const crawlDocs = (docR.data||[]).filter((d:any)=>d.doc_type==='crawl_report');
        if (!crawlDocs.length) return null;
        const latest = crawlDocs[0]; // already ordered by created_at desc
        const results = latest.extracted_data?.results || [];
        // Map page path → analysis summary for quick lookup in prompts
        const pageMap: Record<string, any> = {};
        for (const r of results) {
          if (!r.url || !r.page_analysis) continue;
          const path = r.url.replace(/https?:\/\/[^/]+/, '') || '/';
          pageMap[path] = {
            url:               r.url,
            title:             r.page_analysis.title_tag || '',
            h1:                r.page_analysis.h1 || '',
            word_count:        r.page_analysis.word_count || 0,
            schema_types:      r.page_analysis.schema_types || [],
            faqs:              r.page_analysis.faqs_detected || [],
            ctas:              r.page_analysis.cta_elements || [],
            content_quality:   r.page_analysis.content_quality || '',
            geo_readiness:     r.page_analysis.geo_readiness || {},
            issues:            (r.page_analysis.issues || []).slice(0, 3),
            opportunities:     (r.page_analysis.opportunities || []).slice(0, 3),
            data_confidence:   r.page_analysis.data_confidence || 'low',
          };
        }
        return { crawled_at: latest.source_date, page_count: results.length, pages: pageMap, summary: latest.extracted_data?.doc_summary || '' };
      })(),
      gaps: { noGoal:!kMap.goal?.primary_goal, noCMS:!kMap.cms?.cms, noAnalytics:!kMap.analytics?.organic_sessions_monthly, noTechnical:!kMap.technical?.pages_indexed, noCompetitors:!kMap.competitor?.competitor_1, noMetrics:!met, noDocuments:(docR.data??[]).length===0 },
    }});
  }

  /* ── LOG CHANGE ── */
  if (action === "log_change") {
    const { changeType, fieldPath, oldValue, newValue, sourceDate, sourceName } = payload;
    const affects = STALE_MAP[changeType] || [];
    const { data: logRow } = await sb.from("system_change_log").insert({ project_id:projectId, change_type:changeType, field_path:fieldPath, old_value:oldValue?String(oldValue).slice(0,500):null, new_value:newValue?String(newValue).slice(0,500):null, source_date:sourceDate||null, source_name:sourceName||null, affects }).select().single();
    for (const section of affects) {
      const sections = section==="agenda_all"?["agenda_1","agenda_2","agenda_3","agenda_4","agenda_5"]:section==="execution_all"?[]:[section];
      for (const s2 of sections) {
        await sb.from("staleness_registry").upsert({ project_id:projectId, section:s2, stale:true, stale_reason:`${sourceName||changeType} updated${sourceDate?` (data from ${sourceDate})`:""}`, stale_since:new Date().toISOString(), change_log_id:logRow?.id||null, updated_at:new Date().toISOString() },{ onConflict:"project_id,section" });
      }
    }
    return res.status(200).json({ success:true, affects });
  }

  /* ── CHECK FINGERPRINT ── */
  if (action === "check_fingerprint") {
    const { contentType, inputData } = payload;
    const fp = fingerprint(inputData);
    const { data } = await sb.from("ai_content_cache").select("content,input_fingerprint,estimated_tokens,updated_at,status").eq("project_id",projectId).eq("content_type",contentType).single();
    if (data?.input_fingerprint===fp && data?.status==="complete" && data?.content) {
      return res.status(200).json({ success:true, cached:true, content:data.content, cachedAt:data.updated_at, tokens:data.estimated_tokens||0, message:`Served from cache — inputs unchanged since ${new Date(data.updated_at).toLocaleDateString()}. No Claude call made.` });
    }
    const est = Math.round(JSON.stringify(inputData).length/3.5);
    return res.status(200).json({ success:true, cached:false, fingerprint:fp, estimatedTokens:est, estimatedCost:`~$${((est/1000)*COST.input+(2000/1000)*COST.output).toFixed(4)}` });
  }

  /* ── SAVE WITH FINGERPRINT ── */
  if (action === "save_with_fingerprint") {
    const { contentType, content, inputData, inputTokens=0, outputTokens=0 } = payload;
    const fp = fingerprint(inputData);
    await sb.from("ai_content_cache").upsert({ project_id:projectId, content_type:contentType, content, status:"complete", input_fingerprint:fp, estimated_tokens:inputTokens+outputTokens, updated_at:new Date().toISOString() },{ onConflict:"project_id,content_type" });
    await sb.from("api_cost_log").insert({ project_id:projectId, api_endpoint:contentType, input_tokens:inputTokens, output_tokens:outputTokens, cached:false });
    await sb.from("staleness_registry").upsert({ project_id:projectId, section:contentType, stale:false, stale_reason:null, updated_at:new Date().toISOString() },{ onConflict:"project_id,section" });
    return res.status(200).json({ success:true });
  }

  /* ── GET SYSTEM STATE ── */
  if (action === "get_state") {
    const [cacheR, staleR, costR, changeR, projR] = await Promise.all([
      sb.from("ai_content_cache").select("content_type,status,updated_at,estimated_tokens").eq("project_id",projectId),
      sb.from("staleness_registry").select("*").eq("project_id",projectId),
      sb.from("api_cost_log").select("api_endpoint,input_tokens,output_tokens,cached,created_at").eq("project_id",projectId).order("created_at",{ascending:false}).limit(50),
      sb.from("system_change_log").select("*").eq("project_id",projectId).order("created_at",{ascending:false}).limit(20),
      sb.from("projects").select("playground_strategy,playground_generated_at,name,url").eq("id",projectId).single(),
    ]);
    const staleMap: Record<string,any> = {};
    for (const r of (staleR.data||[])) staleMap[r.section]=r;
    const cacheMap: Record<string,any> = {};
    for (const r of (cacheR.data||[])) cacheMap[r.content_type]=r;
    const totalCost = (costR.data||[]).reduce((s,r)=>s+(r.input_tokens/1000)*COST.input+(r.output_tokens/1000)*COST.output,0);
    const savedCost = (costR.data||[]).filter(r=>r.cached).reduce((s,r)=>s+(r.input_tokens/1000)*COST.input+(r.output_tokens/1000)*COST.output,0);
    const sections = ["strategy","pipeline","agenda_1","agenda_2","agenda_3","agenda_4","agenda_5"];
    return res.status(200).json({ success:true,
      project:{ name:projR.data?.name, url:projR.data?.url, strategyDate:projR.data?.playground_generated_at },
      sectionStatus: sections.map(s2=>({ section:s2, hasCache:!!cacheMap[s2]?.content, stale:staleMap[s2]?.stale||false, staleReason:staleMap[s2]?.stale_reason||null, lastUpdated:cacheMap[s2]?.updated_at||null, tokens:cacheMap[s2]?.estimated_tokens||0 })),
      staleCount: sections.filter(s2=>staleMap[s2]?.stale).length,
      freshCount: sections.filter(s2=>cacheMap[s2]?.content&&!staleMap[s2]?.stale).length,
      costs:{ total:parseFloat(totalCost.toFixed(4)), saved:parseFloat(savedCost.toFixed(4)), callCount:(costR.data||[]).length, cachedCount:(costR.data||[]).filter(r=>r.cached).length },
      recentChanges:(changeR.data||[]).slice(0,10),
    });
  }

  return res.status(200).json({ error:`Unknown action: ${action}` });
}
