/* ════════════════════════════════════════════════════════════════
   api/lib/sales-desk.ts
   Indi IT sales desk (Manav, 16 Dec 2026). Leads from the Meta ads that
   arrive on the dedicated WhatsApp Business number, worked by the sales
   team from their phones at seoseason.com/sales-desk.

   Storage: bd_settings, one row per lead (key "idesk_lead_<phone digits>")
   plus "idesk_meta" (team report, extra scenarios, scan times). No new
   table and no new serverless function: control.ts routes "desk_*".

   Who may call:
     • staff with the sales_desk permission, and owners (POST actions);
     • the WhatsApp coach scheduled task, with the task token whose
       sha256 is below (GET desk_push / desk_pull, since tasks can only
       web-fetch). Lead phone numbers never go into this public repo.
═══════════════════════════════════════════════════════════════ */

import { invoicePdf } from "./invoice-pdf.js";
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { createClient } from "@supabase/supabase-js";
import { createHash, createHmac, randomInt, timingSafeEqual } from "crypto";
import type { AuthResult } from "./auth.js";
import webpush from "web-push";
import { jobView, jobClaim, jobBeat, jobFinish, jobSweep, isStale, nextRun, runsAfter, istTime, MAX_ATTEMPTS, type Worker } from "./desk-jobs.js";

const DESK_TASK_TOKEN_SHA = "35fbf49eddf4879b9b06e9a4d6f24a27a960daf21a07e4687294ce6f5b04c0e6";
const LEAD_PREFIX = "idesk_lead_";
const META_KEY = "idesk_meta";
const STAGES = ["new", "talking", "check", "offer", "invoice", "won", "follow", "call", "lost"];

type Db = any;
type Json = Record<string, any>;

const nowIso = () => new Date().toISOString();
const clip = (v: any, n: number) => String(v ?? "").slice(0, n);
const digits = (v: any) => String(v ?? "").replace(/\D/g, "").slice(0, 16);

async function readKey(db: Db, key: string): Promise<any> {
  const { data } = await db.from("bd_settings").select("value").eq("key", key).maybeSingle();
  return data?.value ?? null;
}
async function writeKey(db: Db, key: string, value: any): Promise<void> {
  const { error } = await db.from("bd_settings").upsert({ key, value, updated_at: nowIso() }, { onConflict: "key" });
  if (error) throw new Error(error.message);
}
/* ── The material ladder ──
   What each lead should have, from where they are in the funnel and what we know about them. The desk
   shows it on the lead, the maker task (twice a day) makes what is missing, and the sent log stops the
   team from sending the same thing twice. Doc titles start with these words, so a made item is found. */
const MADE = {
  maps: "Google Maps picture for",
  audit: "Free check PDF for",
  video: "Video made for",
  planpdf: "as a PDF (1 page",
  kickoff: "Kick-off checklist for",
  recheck: "Fresh Google check for",
  aipick: "What ChatGPT recommends, for",
  city3: "Who gets found in",
  proposal: "Proposal for",
  pvideo: "Proposal video for",
};
const STALE_DAYS = 14;
function cityOf(l: Json): string { return String(l.place || "").split(/[,(]/)[0].trim(); }
function bizName(l: Json): string { return String(l.biz || "").split(/[,(.]/)[0].trim().slice(0, 60); }
export function needsFor(l: Json): Json[] {
  const st = String(l.stage || "new");
  if (st === "lost") return [];
  if (/shopper|job seeker|accidental|vendor|no business need|seller/i.test(String(l.biz || ""))) return [];
  const docs: Json[] = Array.isArray(l.docs) ? l.docs : [];
  const chat: Json[] = Array.isArray(l.chat) ? l.chat : [];
  const firstUs = chat.findIndex((m) => m.f === "us");
  const replied = chat.length ? (firstUs >= 0 && chat.slice(firstUs + 1).some((m) => m.f === "them")) : !["new", "follow"].includes(st) || !!l.biz || !!l.site;
  const has = (pre: string) => docs.filter((d) => String(d.title || "").includes(pre));
  const newest = (ds: Json[]) => ds.map((d) => Date.parse(d.at || "") || 0).sort((a, b) => b - a)[0] || 0;
  const old = (ds: Json[]) => { const t = newest(ds); return t > 0 && Date.now() - t > STALE_DAYS * 864e5; };
  const biz = bizName(l) || String(l.name || ""), city = cityOf(l), site = /^https?:\/\//.test(String(l.site || "")) ? String(l.site) : "";
  const lang = l.lang === "ES" ? "ES" : "EN";
  const out: Json[] = [];
  const add = (k: string, fmt: string, why: string, upd = false) => out.push({ k, fmt, lang, why, title: (k === "planpdf" ? "Your plan for " + biz + " as a PDF (1 page" + (upd ? ", updated" : "") + ")" : (MADE as any)[k] + " " + biz + (upd ? " (updated)" : "")) });
  const open = st !== "won";
  if (st === "won") { if (!has(MADE.kickoff).length) add("kickoff", "pdf", "Won: what we need from them and what happens each day, so the work starts smoothly."); }
  if (open && replied && biz && city && st !== "invoice") {
    const m = has(MADE.maps);
    if (!m.length) add("maps", "png", "We know their business and city: a picture of who Google Maps shows in " + city + " today, so they see the gap.");
    else if (old(m)) add("maps", "png", "Their Maps picture is over " + STALE_DAYS + " days old: a fresh one gives a new reason to reply.", true);
  }
  if (open && site) {
    const v = has(MADE.video), a = has(MADE.audit);
    if (!v.length) add("video", "mp4", "They shared their website: a 1-minute spoken video about their own site.");
    else if (old(v) && ["follow", "talking", "check", "call", "offer"].includes(st)) add("video", "mp4", "Their video is over " + STALE_DAYS + " days old and they are still deciding.", true);
    if (!a.length && st !== "invoice") add("audit", "pdf", "A 2-page free check of their site to keep or forward.");
  }
  const plan = docs.find((d) => /seoseason\.com\/for\//.test(String(d.url || "")));
  if (plan) {
    const pdfs = docs.filter((x) => String(x.title || "").includes(MADE.planpdf));
    if (!pdfs.length || (Date.parse(plan.at || "") || 0) > newest(pdfs)) add("planpdf", "pdf", "Their plan page as a one-page PDF, to keep with the invoice or forward.", pdfs.length > 0);
  }
  /* The living proposal (Manav, 19 Dec 2026): "As chat develops and new terms or scope or anything changes, you need to recreate
     video and everything updated and ready to send ... research ... scope, budget, timelines and complementary study ... value
     addition how US client wants to see and understand". Two steps: any new message from them is read for terms (scope, budget,
     timeline, new asks); when the terms change, the proposal, its video and the plan are remade to match, ready to send. */
  const deal = open && !["new", "follow"].includes(st) && replied;
  if (deal) {
    const t: Json = l.terms || {};
    const lastThem = chat.filter((m) => m.f === "them").map((m) => Date.parse(m.at || "") || 0).sort((x, y) => y - x)[0] || 0;
    if (lastThem > (Date.parse(t.seenTo || "") || 0)) out.push({ k: "terms", fmt: "check", lang, why: "New messages from them since the last terms check: read them for scope, budget, timeline or new asks.", title: "Terms check for " + biz });
    const tAt = Date.parse(t.at || "") || 0;
    if (t.ver && tAt) {
      const v = " (v" + t.ver + ")";
      if (newest(has(MADE.proposal)) < tAt) add("proposal", "pdf", "Their terms changed" + (t.change ? ": " + clip(t.change, 160) : "") + ". The proposal is remade to match, with scope, budget, timeline and a free extra study.", has(MADE.proposal).length > 0);
      if (newest(has(MADE.pvideo)) < tAt) add("pvideo", "mp4", "A short spoken walkthrough of the updated proposal, so they see the new plan in a minute.", has(MADE.pvideo).length > 0);
      for (const n of out) if ((n.k === "proposal" || n.k === "pvideo") && !n.title.includes(v)) n.title = n.title.replace(/( \(updated\))?$/, v);
    }
  }
  /* Reviving a quiet lead: the material for the next touch, made a day ahead (see reviveFor) */
  const rv = reviveFor(l);
  if (rv && rv.need && Date.parse(rv.dueAt || "") - Date.now() < 36 * 36e5 && !out.some((n) => n.k === rv.need)) {
    const k = rv.need as keyof typeof MADE; const ds = k === "city3" ? docs.filter((d) => String(d.title || "").startsWith(MADE.city3)) : has(MADE[k]);
    const fresh = ds.length && Date.now() - newest(ds) < REVIVE_FRESH_DAYS * 864e5;
    if (!fresh) {
      const why = "Revive touch " + rv.touch + " (" + rv.title + "): " + rv.makeWhy;
      if (k === "city3") out.push({ k, fmt: "png", lang, why, title: MADE.city3 + " " + (city || "their area") + ": 3 local searches" });
      else add(k, k === "video" ? "mp4" : "png", why, ds.length > 0);
    }
  }
  return out.map((n) => ({ ...n, url: n.k === "planpdf" ? (docs.find((d) => /seoseason\.com\/for\//.test(String(d.url || ""))) || {}).url : undefined, site: site || undefined, biz, city, place: l.place || "" }));
}
/* ── Reviving quiet leads ──
   Two things decide the next touch. What we know: level 4 their website, 3 their trade and city, 2 their city only (from the
   profile or area code), 1 nothing. How they react on WhatsApp: not delivered, delivered but not opened, read with no reply,
   or replied before and went quiet. Every touch takes a new angle (something real about them, what ChatGPT tells their
   customers, a reason that fits this week, a polite close), then one check-in a month with a new finding. Pictures and videos
   go only to leads who have written back (Manav, 16 Dec): the others get the same finding in words, picture offered. */
const REVIVE_GAP = [2, 3, 5, 7, 30];
const REVIVE_FRESH_DAYS = 10;
const NOT_FIT = /shopper|job seeker|accidental|vendor|no business need|seller/i;
const US_QUIET_DAYS = ["12-24", "12-25", "12-31", "01-01", "07-04", "11-26"];
function tzOffsetMin(tz: string, at: number): number {
  try {
    const p = new Intl.DateTimeFormat("en-US", { timeZone: tz, timeZoneName: "longOffset" }).formatToParts(new Date(at)).find((x) => x.type === "timeZoneName");
    const m = /GMT([+-])(\d{2}):?(\d{2})?/.exec(String(p?.value || "")); if (!m) return 0;
    return (m[1] === "-" ? -1 : 1) * (Number(m[2]) * 60 + Number(m[3] || 0));
  } catch { return -300; }
}
/* 10:30 am their time on the first good day (Mon to Sat, no US holiday) on or after the given moment */
function goodLocalMorning(from: number, tz: string): number {
  for (let i = 0; i < 10; i++) {
    const off = tzOffsetMin(tz, from + i * 864e5);
    const local = new Date(from + i * 864e5 + off * 6e4);
    const md = String(local.getUTCMonth() + 1).padStart(2, "0") + "-" + String(local.getUTCDate()).padStart(2, "0");
    if (local.getUTCDay() === 0 || US_QUIET_DAYS.includes(md)) continue;
    const t = Date.UTC(local.getUTCFullYear(), local.getUTCMonth(), local.getUTCDate(), 10, 30) - off * 6e4;
    if (t >= from) return t;
  }
  return from;
}
const STATE_TZ: Record<string, string> = { AL: 'America/Chicago', AK: 'America/Anchorage', AZ: 'America/Phoenix', AR: 'America/Chicago', CA: 'America/Los_Angeles', CO: 'America/Denver', CT: 'America/New_York', DE: 'America/New_York', FL: 'America/New_York', GA: 'America/New_York', HI: 'Pacific/Honolulu', ID: 'America/Boise', IL: 'America/Chicago', IN: 'America/Indiana/Indianapolis', IA: 'America/Chicago', KS: 'America/Chicago', KY: 'America/New_York', LA: 'America/Chicago', ME: 'America/New_York', MD: 'America/New_York', MA: 'America/New_York', MI: 'America/Detroit', MN: 'America/Chicago', MS: 'America/Chicago', MO: 'America/Chicago', MT: 'America/Denver', NE: 'America/Chicago', NV: 'America/Los_Angeles', NH: 'America/New_York', NJ: 'America/New_York', NM: 'America/Denver', NY: 'America/New_York', NC: 'America/New_York', ND: 'America/Chicago', OH: 'America/New_York', OK: 'America/Chicago', OR: 'America/Los_Angeles', PA: 'America/New_York', RI: 'America/New_York', SC: 'America/New_York', SD: 'America/Chicago', TN: 'America/Chicago', TX: 'America/Chicago', UT: 'America/Denver', VT: 'America/New_York', VA: 'America/New_York', WA: 'America/Los_Angeles', WV: 'America/New_York', WI: 'America/Chicago', WY: 'America/Denver', DC: 'America/New_York' };
const REGION_TZ: [RegExp, string][] = [[/virginia/i, 'America/New_York'], [/california/i, 'America/Los_Angeles'], [/florida panhandle/i, 'America/Chicago'], [/florida/i, 'America/New_York'], [/texas/i, 'America/Chicago'], [/new york/i, 'America/New_York']];
function leadTzOf(l: Json): string {
  if (/^[A-Za-z_]+\/[A-Za-z_\/]+$/.test(String(l.tz || ""))) return String(l.tz);
  const p = String(l.place || "") + " " + String(l.biz || "");
  const m = p.match(/,\s*([A-Z]{2})\b/); if (m && STATE_TZ[m[1]]) return STATE_TZ[m[1]];
  for (const [re, tz] of REGION_TZ) if (re.test(p)) return tz;
  return "America/New_York";
}
export function reviveFor(l: Json): Json | null {
  const st = String(l.stage || "new");
  if (["lost", "won", "invoice", "new"].includes(st) || NOT_FIT.test(String(l.biz || "")) || l.reviveStopped) return null;
  if (l.waiting === "us") return null;
  const lastUs = Date.parse(l.lastUsAt || "") || 0, lastThem = Date.parse(l.lastLeadAt || "") || 0;
  if (!lastUs || lastThem > lastUs) return null;
  const chat: Json[] = Array.isArray(l.chat) ? l.chat : [];
  const realThem = (m: Json) => m.f === "them" && !/^\[(missed )?(voice|video) call/i.test(String(m.t || ""));
  const firstUs = chat.findIndex((m) => m.f === "us");
  const replied = chat.length ? firstUs >= 0 && chat.slice(firstUs + 1).some(realThem) : !!(l.biz || l.site);
  let lastThemIdx = -1; chat.forEach((m, i) => { if (realThem(m)) lastThemIdx = i; });
  const dayOf = (m: Json) => { const t = Date.parse(m.at || ""); return t ? new Date(t).toISOString().slice(0, 10) : String(m.w || "").replace(/,.*$/, ""); };
  const days = new Set(chat.slice(lastThemIdx + 1).filter((m) => m.f === "us").map(dayOf).filter(Boolean));
  /* the first day after their last message is our answer (or our opener), not a revival touch */
  const logged = (Array.isArray(l.revLog) ? l.revLog : []).filter((x: Json) => (Date.parse(x.at || "") || 0) > lastThem);
  for (const x of logged) days.add(new Date(Date.parse(x.at)).toISOString().slice(0, 10));
  const touches = Math.max(0, days.size - 1, logged.length);
  const sentNow = logged.slice(-1)[0];
  const site = /^https?:\/\//.test(String(l.site || ""));
  const trade = bizName(l) || String(l.niche || "").slice(0, 60), city = cityOf(l);
  const level = site ? 4 : trade && city ? 3 : city ? 2 : 1;
  const know = level === 4 ? "Their website" + (trade ? " and business (" + trade + ")" : "") + (city ? ", " + city : "")
    : level === 3 ? trade + " in " + city : level === 2 ? "Only their area: " + city : "Nothing yet (no business, city or website)";
  const os = String(l.ourStatus || "");
  const reach = os === "sent" ? "notdelivered" : os === "delivered" ? "unopened" : replied ? "quiet" : os === "read" ? "readnoreply" : "unknown";
  const reachTxt = { notdelivered: "Our last message has one grey tick: it has not reached their phone.", unopened: "Delivered but not opened: they see only the first line in their chat list.", readnoreply: "They read us" + (l.readAt ? " (" + new Date(l.readAt).toUTCString().slice(5, 11) + ")" : "") + " but never wrote back: they did not see it was about them.", quiet: "They talked to us before, then went quiet: a new reason brings them back.", unknown: "We have not seen whether they read us yet." }[reach];
  const step = Math.min(touches, 4);
  const tz = leadTzOf(l);
  let due = goodLocalMorning(lastUs + REVIVE_GAP[step] * 864e5, tz);
  const media = replied;
  const words = media ? "Send the picture or video with the words below." : "Words only: they have not written back, so no picture, link or file. Put the finding in the first line (that is what shows in their chat list) and offer the picture.";
  const angles = [
    level === 4 ? { k: "finding", title: "A fresh look at their own Google results", how: "Search Google today for their main service in their market. Tell them who is on top, by name, and where they are. One question at the end.", need: "recheck", makeWhy: "today's Google results for their main service, competitors marked, and the finding in words" }
      : level === 3 ? { k: "finding", title: "Who Google Maps shows first in " + city, how: "Search Google Maps for " + trade + " in " + city + ". Name the top 3 and say whether they are there. Ask if they want the picture.", need: "maps", makeWhy: "the Google Maps top results for their trade and city today, with the finding in words" }
      : level === 2 ? { k: "finding", title: "Who gets found in " + city, how: "Show who Google puts first in " + city + " for three common local trades, then ask one easy question: which one is closest to their business?", need: "city3", makeWhy: "three local Google searches in their city, so they tell us their trade" }
      : { k: "finding", title: "One easy question", how: "We know nothing about them yet. Ask one easy question they can answer in two words: what is your business and which city? Promise the free check in return.", need: "", makeWhy: "" },
    level >= 3 ? { k: "ai", title: "What ChatGPT tells their customers", how: "Ask ChatGPT for the best " + (trade || "business like theirs") + " in " + (city || "their area") + ". Tell them who it named and whether they were in it. AI answers are new to most owners, so this gets read.", need: "aipick", makeWhy: "ChatGPT's answer for the best business of their kind in their city, with the finding in words" }
      : { k: "proof", title: "A short story of a similar business", how: "Share how we helped a local business like the ones in their area (the Experience collection). Words first; offer the PDF.", need: "", makeWhy: "" },
    { k: "season", title: "A reason that fits this week", how: "Use something true about this week for US local businesses (holiday hours, January bookings, a Google change). One line, one yes or no question.", need: "", makeWhy: "" },
    { k: "close", title: "Polite close", how: "Ask if they want you to close their file or check back in January. Owners often answer this one. If they say later, set the date they give.", need: "", makeWhy: "" },
    { k: "monthly", title: "Monthly check-in with something new", how: "Once a month only, and only with a new real finding about them (refresh the first angle). Stop if they say no or ask us to stop.", need: level === 4 ? "recheck" : level === 3 ? "maps" : level === 2 ? "city3" : "", makeWhy: "a fresh version of their first finding" },
  ];
  const a = angles[step];
  let wait = "";
  if (reach === "notdelivered") {
    if (Date.now() - lastUs < 7 * 864e5) { wait = "Send nothing new until our last message shows two ticks (their phone may be off or the number new)."; due = goodLocalMorning(lastUs + 7 * 864e5, tz); }
    else wait = "One grey tick for a week: send one short text. If it is still one tick by day 14, close them as unreachable.";
  }
  const blocker = (l.notes || []).some((n: any) => /no notes were written/i.test(String(n.text || n))) ? "A call happened with no notes. Write what was said first, or the next message may repeat or contradict the call." : "";
  return { level, know, reach, reachTxt, replied, touch: step + 1, of: 4, angle: a.k, title: a.title, how: a.how, words: reach === "unopened" ? "Words only. They do not open us yet, so the first line must carry their city or business name in under 12 words." : words, media, need: wait && Date.now() - lastUs < 7 * 864e5 ? "" : a.need, makeWhy: a.makeWhy, dueAt: new Date(due).toISOString(), wait, blocker, tz, trade, city, place: String(l.place || ""), site: site ? String(l.site) : "", log: logged.map((x: Json) => ({ touch: x.touch, angle: x.angle, at: x.at, by: x.by })), lastSent: sentNow ? sentNow.at : "" };
}
/* One line per thing sent: from a Send tap on the desk, or seen in the chat by the scan. */
function addSent(lead: Json, items: any[], by: string, via: string) {
  const list: Json[] = Array.isArray(lead.sent) ? lead.sent : [];
  for (const x of items) {
    const u = /^https:\/\//.test(String(x.u || "")) ? clip(x.u, 400) : ""; const t = clip(x.t, 160);
    if (!u && !t) continue;
    const at = x.at && !isNaN(Date.parse(x.at)) ? new Date(x.at).toISOString() : nowIso();
    const dup = list.find((s) => (u ? s.u === u : s.t === t) && Math.abs(Date.parse(s.at) - Date.parse(at)) < 6 * 36e5);
    if (dup) { if (via === "chat") dup.seen = true; continue; }
    list.push({ u, t, at, by, via, text: !!x.text });
  }
  lead.sent = list.sort((a, b) => Date.parse(a.at) - Date.parse(b.at)).slice(-60);
}

/* ── Phone notifications (Web Push) ──
   Everyone who added the desk to their home screen and turned notifications on gets:
   events right away (a lead is waiting for a reply, something they asked for is ready), and every
   2 hours (called by the cloud maker) one nudge: the most useful thing to do now, or a practice
   question when the desk is quiet. Only inside each person's working hours, in their own time zone.
   The key pair is made once and kept in the database, never in the public code. */
const SUBS_KEY = "idesk_subs", VAPID_KEY = "idesk_vapid";
async function vapid(db: Db): Promise<{ pub: string; priv: string }> {
  let v = await readKey(db, VAPID_KEY);
  if (!v || !v.pub || !v.priv) { const k = webpush.generateVAPIDKeys(); v = { pub: k.publicKey, priv: k.privateKey, at: nowIso() }; await writeKey(db, VAPID_KEY, v); }
  return v;
}
function hourIn(tz: string): number { try { return Number(new Date().toLocaleString("en-US", { timeZone: tz || "Asia/Kolkata", hour: "numeric", hour12: false })) % 24; } catch { return Number(new Date().toLocaleString("en-US", { timeZone: "Asia/Kolkata", hour: "numeric", hour12: false })) % 24; } }
function inHours(s: Json): boolean { const h = hourIn(s.tz); const a = Number(s.from ?? 9), b = Number(s.to ?? 23); return a === b ? true : a < b ? h >= a && h < b : h >= a || h < b; }
type Note = { title: string; body: string; url: string; tag: string; kind: "event" | "nudge" | "practice" | "test" };
/* ── Notification inbox (Manav, 17 Dec 2026: "the notification tab doesn't contain any notification but to set the notification
   time ... when opening the panel, can see what is happening when and sorted notifications"). Every notification is kept in
   the inbox of each person it is meant for, whether or not their phone has push on, whether it went out now or waits for their
   working hours. The bell shows them newest first with unread marked. ── */
const INBOX_PREFIX = "idesk_inbox_", PEOPLE_KEY = "idesk_people", INBOX_MAX = 150, BEATS_KEY = "idesk_beats";
async function beat(db: Db, w: "maker" | "coach") { const b = (await readKey(db, BEATS_KEY)) || {}; b[w] = nowIso(); await writeKey(db, BEATS_KEY, b); }
const inboxKey = (email: string) => INBOX_PREFIX + createHash("sha256").update(String(email).toLowerCase()).digest("hex").slice(0, 20);
async function deskPeople(db: Db): Promise<string[]> {
  const set = new Set<string>();
  for (const s of ((await readKey(db, SUBS_KEY)) || []) as Json[]) if (s.email) set.add(String(s.email).toLowerCase());
  for (const e of (((await readKey(db, PEOPLE_KEY)) || {}).emails || []) as string[]) set.add(String(e).toLowerCase());
  try {
    const { data } = await db.from("staff_members").select("email,permissions,role,is_active").limit(300);
    for (const r of (data || []) as any[]) if (r.email && r.is_active !== false && (r.permissions?.sales_desk || String(r.role) === "sales")) set.add(String(r.email).toLowerCase());
  } catch { /* staff list is optional */ }
  return [...set];
}
async function rememberPerson(db: Db, email: string) {
  const em = String(email || "").toLowerCase(); if (!em.includes("@")) return;
  const cur = (await readKey(db, PEOPLE_KEY)) || { emails: [] };
  if (!(cur.emails || []).includes(em)) await writeKey(db, PEOPLE_KEY, { emails: [...(cur.emails || []), em].slice(-200) });
}
async function inboxAdd(db: Db, email: string, note: Note) {
  const key = inboxKey(email); const box = (await readKey(db, key)) || { items: [] }; const now = nowIso();
  let items: Json[] = (box.items || []).filter((x: Json) => Date.now() - (Date.parse(x.at) || 0) < 30 * 864e5);
  /* A nudge or practice prompt replaces the previous unread one of its kind; an event replaces an unread one with the same tag
     (the same request finishing twice), so the list stays a record of real changes, not repeats */
  const same = (x: Json) => !x.read && (note.kind === "event" ? x.tag === note.tag : x.kind === note.kind);
  items = items.filter((x) => !same(x));
  items.push({ id: createHash("sha256").update(email + note.tag + now + Math.random()).digest("hex").slice(0, 12), at: now, title: clip(note.title, 100), body: clip(note.body, 240), url: note.url, tag: note.tag, kind: note.kind, read: false });
  await writeKey(db, key, { items: items.slice(-INBOX_MAX) });
}
async function notify(db: Db, who: (s: Json) => boolean, note: Note): Promise<number> {
  if (note.kind !== "test") {
    try { for (const em of await deskPeople(db)) if (who({ email: em })) await inboxAdd(db, em, note); } catch { /* the inbox never blocks a push */ }
  }
  const subs: Json[] = (await readKey(db, SUBS_KEY)) || [];
  if (!subs.length) return 0;
  const v = await vapid(db);
  const day = new Date().toISOString().slice(0, 10); let sent = 0; let changed = false;
  for (const s of subs) {
    if (s.off || !who(s)) continue;
    /* Out of their hours, events wait in a small queue and go out with the next in-hours notification (17 Dec 2026:
       material finished at 6 am was never announced) */
    if (note.kind !== "test" && !inHours(s)) { if (note.kind === "event") { s.queue = [...((s.queue || []) as Json[]).filter((q: Json) => q.tag !== note.tag), { ...note, at: nowIso() }].slice(-5); changed = true; } continue; }
    const last: Json = s.last || {}; const now = Date.now();
    if (note.kind !== "test" && Array.isArray(s.queue) && s.queue.length) {
      for (const q of (s.queue as Json[]).filter((q: Json) => q.tag !== note.tag && Date.now() - (Date.parse(q.at || "") || 0) < 20 * 36e5).slice(-3)) {
        try { await webpush.sendNotification(s.sub, JSON.stringify({ title: clip(q.title, 80), body: clip(q.body, 180), url: q.url, tag: q.tag }), { TTL: 3 * 3600, urgency: "high", vapidDetails: { subject: "https://seoseason.com/sales-desk", publicKey: v.pub, privateKey: v.priv } }); sent++; s.cnt = (s.cnt || 0) + 1; }
        catch (e: any) { if (e && (e.statusCode === 404 || e.statusCode === 410)) s.gone = true; }
      }
      s.queue = []; changed = true;
      if (s.gone) continue;
    }
    if (s.day !== day) { s.day = day; s.cnt = 0; s.pcnt = 0; }
    if (note.kind === "nudge" && now - (Date.parse(last.nudge || "") || 0) < 100 * 60e3) continue;
    if (note.kind === "practice" && (now - (Date.parse(last.practice || "") || 0) < 230 * 60e3 || (s.pcnt || 0) >= 3)) continue;
    if ((s.cnt || 0) >= 14 && note.kind !== "test") continue;
    try {
      await webpush.sendNotification(s.sub, JSON.stringify({ title: clip(note.title, 80), body: clip(note.body, 180), url: note.url, tag: note.tag }), { TTL: 3 * 3600, urgency: note.kind === "event" ? "high" : "normal", vapidDetails: { subject: "https://seoseason.com/sales-desk", publicKey: v.pub, privateKey: v.priv } });
      sent++; s.cnt = (s.cnt || 0) + 1; s.last = { ...last, [note.kind]: nowIso(), any: nowIso() }; if (note.kind === "practice") s.pcnt = (s.pcnt || 0) + 1; changed = true;
    } catch (e: any) { if (e && (e.statusCode === 404 || e.statusCode === 410)) { s.gone = true; changed = true; } }
  }
  if (changed) await writeKey(db, SUBS_KEY, subs.filter((s) => !s.gone));
  return sent;
}
const forLead = (l: Json) => (s: Json) => !l.owner || s.email === l.owner || isOwnerEmail(s.email);
function leadName(l: Json): string { return String(l.name || bizName(l) || l.place || "A lead").slice(0, 40); }
async function practicePool(meta: Json): Promise<Note[]> {
  const out: Note[] = [];
  for (const t of (Array.isArray(meta.tips) ? meta.tips : []).slice(-12)) if (t && t.t) out.push({ title: clip(t.t, 80), body: clip(t.body || "", 180), url: "/sales-desk?tab=book" + (t.s ? "&s=" + encodeURIComponent(t.s) : ""), tag: "practice", kind: "practice" });
  for (const x of (Array.isArray(meta.scen) ? meta.scen : []).slice(-10)) if (x && x.t) out.push({ title: "New this week: what would you reply?", body: "The lead says: " + clip(x.t, 120) + ". Think of your reply, then tap to see the best one.", url: "/sales-desk?tab=book&s=scn", tag: "practice", kind: "practice" });
  try {
    const C: any = await import("../../src/pages/salesdesk/content.js");
    for (const x of (C.SCN || [])) out.push({ title: "What would you reply?", body: "The lead says: " + clip(String(x.t).replace(/^"|"$/g, ""), 110) + ". Think first, then tap to check.", url: "/sales-desk?tab=book&s=scn", tag: "practice", kind: "practice" });
    for (const d of (C.DRILLS || [])) out.push({ title: "Quick practice", body: clip(d.q, 170), url: "/sales-desk?tab=book&s=drill", tag: "practice", kind: "practice" });
    for (const t of (C.THINK || [])) out.push({ title: "How to think: " + clip(t[0], 60), body: clip(t[1], 170), url: "/sales-desk?tab=book&s=think", tag: "practice", kind: "practice" });
  } catch { /* the built-in playbook is optional here */ }
  return out;
}
/* The one most useful thing for this person now. */
function nudgeFor(email: string, leads: Json[]): Note | null {
  const mine = (l: Json) => !l.owner || l.owner === email || isOwnerEmail(email);
  const open = leads.filter((l) => l.stage !== "lost" && l.stage !== "won" && mine(l));
  const now = Date.now();
  const waiting = open.filter((l) => l.waiting === "us" || (l.missedCall && !l.noCall)).sort((a, b) => (Date.parse(a.lastLeadAt || "") || 0) - (Date.parse(b.lastLeadAt || "") || 0));
  if (waiting.length) { const l = waiting[0]; return { title: waiting.length === 1 ? leadName(l) + " is waiting for your reply" : waiting.length + " leads are waiting for a reply", body: (l.missedCall && !l.noCall ? leadName(l) + " called and nobody called back. " : "Oldest: " + leadName(l) + ". ") + "Open the desk for the exact message to send.", url: "/sales-desk?lead=" + l.id, tag: "waiting", kind: "nudge" }; }
  const ready = open.map((l) => ({ l, d: (l.docs || []).find((d: Json) => d.at && now - Date.parse(d.at) < 3 * 864e5 && !(l.sent || []).some((x: Json) => x.u === d.url)) })).filter((x) => x.d);
  if (ready.length) { const { l, d } = ready[0]; return { title: "Ready to send to " + leadName(l), body: clip(d.title, 120) + ". It is on their card with Show, Download and Send.", url: "/sales-desk?lead=" + l.id, tag: "ready-" + l.id, kind: "nudge" }; }
  const due = open.filter((l) => l.followAt && Date.parse(l.followAt) <= now);
  if (due.length) { const l = due[0]; return { title: due.length === 1 ? "Follow-up due: " + leadName(l) : due.length + " follow-ups are due", body: "A short, friendly nudge with one question. The desk has the words ready.", url: "/sales-desk?lead=" + l.id, tag: "follow", kind: "nudge" }; }
  return null;
}
export async function deskNudge(db: Db): Promise<Json> {
  const subs: Json[] = (await readKey(db, SUBS_KEY)) || [];
  if (!subs.length) return { people: 0, sent: 0 };
  const [leads, meta] = await Promise.all([allLeads(db), readKey(db, META_KEY)]);
  const pool = await practicePool(meta || {});
  const emails = Array.from(new Set(subs.filter((s) => !s.off).map((s) => s.email)));
  let sent = 0; const what: string[] = [];
  const slot = Math.floor(Date.now() / (2 * 36e5));
  for (const [i, em] of emails.entries()) {
    const n = nudgeFor(em, leads);
    if (n) { const c = await notify(db, (s) => s.email === em, n); sent += c; if (c) what.push(em.split("@")[0] + ": " + n.title); continue; }
    if (pool.length) { const p0 = pool[(slot + i * 7) % pool.length]; const c = await notify(db, (s) => s.email === em, p0); sent += c; if (c) what.push(em.split("@")[0] + ": practice"); }
  }
  return { people: emails.length, sent, what };
}

/* ── Activity log: which salesperson did what, when ──
   One record per person per India day (idesk_act_<YYYYMMDD>_<id>), so two people never overwrite each
   other. Server actions (stage, sends, notes, requests, checks) are added here; taps the server cannot see
   (opening WhatsApp to reply or call, opening a lead, copying, downloading) come from the desk. */
const ACT_PREFIX = "idesk_act_";
const ACT_KINDS = ["stage", "sent", "note", "follow", "owner", "ask", "check", "add", "edit", "undo", "call", "open", "wa", "copy", "download", "interp", "signin", "update"];
function istDay(d = new Date()): string { return new Date(d.getTime() + 330 * 60e3).toISOString().slice(0, 10).replace(/-/g, ""); }
function kindOfLog(what: string): string {
  if (/^Stage:/.test(what)) return "stage"; if (/^Sent/.test(what)) return "sent"; if (/^Follow-up/.test(what)) return "follow";
  if (/^(Given to|Unassigned)/.test(what)) return "owner"; if (/^(Asked for|Cancelled a request)/.test(what)) return "ask";
  if (/^Undone/.test(what)) return "undo"; if (/^Saved a translated call/.test(what)) return "call"; if (/^Checked the chat/.test(what)) return "check";
  if (/^Added to the desk/.test(what)) return "add"; return "update";
}
async function actLog(db: Db, email: string, items: { kind: string; lead?: string; what: string; src?: string; url?: string }[]) {
  if (!email || !items.length) return;
  const key = ACT_PREFIX + istDay() + "_" + createHash("sha256").update(email.toLowerCase()).digest("hex").slice(0, 10);
  const cur = (await readKey(db, key)) || { email: email.toLowerCase(), items: [] };
  for (const it of items) {
    const row: Json = { at: nowIso(), kind: ACT_KINDS.includes(it.kind) ? it.kind : "update", lead: digits(it.lead || "") || "", what: clip(it.what, 240) };
    /* Manav, 28 Dec 2026: a download in the log must lead back to the file and to where it was made, in one click */
    if (/^(lead|fiverr|wv):[a-z0-9_.@-]{1,60}$/i.test(String(it.src || ""))) row.src = String(it.src);
    if (/^https:\/\/(www\.)?seoseason\.com\/(m|desk-media)\/[^?#\s]{1,120}$/.test(String(it.url || ""))) row.url = String(it.url);
    cur.items.push(row);
  }
  cur.items = cur.items.slice(-2000);
  await writeKey(db, key, cur);
}

/* ── Nothing made on the desk is ever lost (Manav, 28 Dec 2026: "if someone deleted, than to recover or make not deleted
   completely or keep somewhere for only me to look at ... or keeping that record as well"). Removing a Fiverr buyer or a
   work video moves it to the recycle bin (owner only, restorable); its files stay. Every uploaded file keeps its own record
   (idesk_m_<name>), so the owner's "Every file" list finds any file by its name, with where it was made, even after a delete. ── */
const TRASH_PREFIX = "idesk_trash_";
async function toTrash(db: Db, kind: "fiverr" | "wv", id: string, origKey: string, data: Json, label: string, by: string) {
  const files = kind === "fiverr" ? ((data.docs || []) as Json[]).map((d) => ({ title: d.title, url: d.url })).filter((d) => d.url) : (data.out?.url ? [{ title: data.title, url: data.out.url }] : []);
  await writeKey(db, TRASH_PREFIX + kind + "_" + id + "_" + Date.now().toString(36), { kind, id, origKey, data, label: clip(label, 160), at: nowIso(), by, files });
  await actLog(db, by, [{ kind: "edit", what: "Deleted " + (kind === "fiverr" ? "Fiverr buyer " : "work video ") + clip(label, 80) + " (kept in the recycle bin)" }]);
}
async function allFiles(db: Db): Promise<{ files: Json[] }> {
  /* the file records, without the file bytes (parts are separate keys ending in _<n>) */
  const keys: string[] = [];
  for (let from = 0; from < 20000; from += 1000) {
    const { data, error } = await db.from("bd_settings").select("key").like("key", "idesk_m_%").range(from, from + 999);
    if (error) throw new Error(error.message);
    for (const r of data || []) if (/^idesk_m_[a-f0-9]{24}\.[a-z0-9]+$/.test(r.key)) keys.push(r.key);
    if (!data || data.length < 1000) break;
  }
  const metas: Json[] = [];
  for (let i = 0; i < keys.length; i += 200) {
    const { data } = await db.from("bd_settings").select("key,value").in("key", keys.slice(i, i + 200));
    for (const r of data || []) metas.push({ name: r.key.slice(8), ...(r.value || {}) });
  }
  /* where each file belongs: a lead card, a Fiverr buyer, a work video, or something in the recycle bin */
  const src = new Map<string, Json>();
  const tag = (u: any, v: Json) => { const m = String(u || "").match(/\/m\/([a-f0-9]{24}\.[a-z0-9]+)/); if (m && !src.has(m[1])) src.set(m[1], v); };
  for (const l of await allLeads(db)) for (const d of (l.docs || [])) tag(d.url, { src: "lead:" + l.id, label: l.biz || l.name || "Lead " + String(l.id).slice(-4), docTitle: d.title });
  for (const b of await fdAll(db)) for (const d of (b.docs || [])) tag(d.url, { src: "fiverr:" + b.id, label: "Fiverr: " + (b.biz || b.name || b.id), docTitle: d.title });
  for (const j of await wvAll(db)) { tag(j.out?.url, { src: "wv:" + j.id, label: "Work video: " + (j.title || j.id) }); for (const x of (j.out?.extras || [])) tag(x.url, { src: "wv:" + j.id, label: "Work video: " + (j.title || j.id) }); }
  const { data: tr } = await db.from("bd_settings").select("key,value").like("key", TRASH_PREFIX + "%").limit(500);
  for (const r of tr || []) for (const f of (r.value?.files || [])) tag(f.url, { src: "", label: (r.value.kind === "fiverr" ? "Fiverr: " : "Work video: ") + (r.value.label || r.value.id), deleted: true, trashKey: r.key });
  const fname = (t: string) => String(t || "").replace(/\([^)]*\)/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60);
  const files = metas.map((m) => {
    const where = src.get(m.name) || (m.lead ? { src: "lead:" + m.lead, label: "Lead " + String(m.lead).slice(-4) } : { src: "", label: "Not attached to a card" });
    const title = where.docTitle || m.title || m.name;
    return { url: "https://seoseason.com/m/" + m.name, name: m.name, title, file: fname(title) + "." + m.name.split(".").pop(), type: m.type, size: m.size, at: m.at, ...where, docTitle: undefined };
  }).sort((a, b) => String(b.at || "").localeCompare(String(a.at || "")));
  return { files };
}

async function allLeads(db: Db): Promise<Json[]> {
  const { data, error } = await db.from("bd_settings").select("key,value").like("key", LEAD_PREFIX + "%").limit(2000);
  if (error) throw new Error(error.message);
  return (data || []).map((r: any) => r.value).filter((v: any) => v && v.id);
}

function pushLog(lead: Json, by: string, what: string) {
  const log = Array.isArray(lead.log) ? lead.log : [];
  log.unshift({ at: nowIso(), by: clip(by, 80), what: clip(what, 240) });
  lead.log = log.slice(0, 40);
}

/* The coach (or a check) suggests a stage. A person's stage choice wins for
   24 hours, so a scan never undoes what the salesperson just did.
   Decisions that stay (Manav, 21 Dec 2026: a lead the team chose not to call kept its "call" alert from the day it was made,
   because the coach set the stage back after 24 hours): a lead a person closed or won stays so until a person reopens it, and
   a lead marked "no calls" is never moved to the Call stage. "force" is the coach's own correction or first seed: it may undo
   the coach's earlier stage, never a person's decision. */
/* For a lead marked "no calls", a call from them with no written message after our last one is not "waiting for our
   reply" (Manav, 21 Dec 2026: the missed call had turned into a standing "Reply now" alert once the call alert stopped). */
const CALL_MARK = /^\[(missed )?(voice|video) call/i;
function onlyCalledUs(l: Json): boolean {
  const chat: Json[] = Array.isArray(l.chat) ? l.chat : [];
  let lastUs = -1; chat.forEach((m, i) => { if (m.f === "us") lastUs = i; });
  const after = chat.slice(lastUs + 1).filter((m) => m.f === "them");
  return after.length > 0 && after.every((m) => CALL_MARK.test(String(m.t || "")));
}
function quietNoCall(l: Json) { if (l.noCall && l.waiting === "us" && onlyCalledUs(l)) l.waiting = "lead"; }
const byPerson = (l: Json) => !!l.stageBy && !["coach", "check", "system"].includes(String(l.stageBy));
function applyAiStage(lead: Json, aiStage: string, force = false) {
  if (!STAGES.includes(aiStage)) return;
  const personal = byPerson(lead);
  if (personal && (lead.stage === "lost" || lead.stage === "won")) return;
  if (lead.noCall && aiStage === "call") { if (lead.stage !== "call") return; aiStage = "follow"; }
  const fresh = lead.stageAt && Date.now() - Date.parse(lead.stageAt) < 24 * 36e5;
  if (!force && personal && fresh) return;
  if (lead.stage !== aiStage) { lead.stage = aiStage; lead.stageAt = nowIso(); lead.stageBy = "coach"; }
}

export function canUse(r: AuthResult): { ok: boolean; owner: boolean; email: string } {
  if (!r.ok) return { ok: false, owner: false, email: "" };
  if (r.kind === "cron" || r.kind === "internal") return { ok: true, owner: true, email: "system" };
  if (r.kind !== "user") return { ok: false, owner: false, email: "" };
  const a = r.access;
  const owner = !!a.isOwner;
  return { ok: owner || !!a.permissions?.sales_desk, owner, email: (r.email || "").toLowerCase() };
}

/* ── The desk's own sign-in (Manav, 16 Dec 2026) ─────────────────────
   Supabase email links went to localhost and are clumsy on phones. The desk now signs people in with a 6-digit code
   sent by email, only to emails on the team list (owners, and staff with the sales desk permission). A signed session
   token (30 days) is kept on the phone and sent as x-desk-session. Nobody else can get a code. */
const OWNER_SHA = "fe03bce7b899367f1978c370810a0fe4ebb81e4cec055e2dff87d2083884cb2f";
const SESSION_DAYS = 30;
const sha = (v: string) => createHash("sha256").update(v).digest("hex");
function sessionSecret(): string { return process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_SERVICE_ROLE_KEY || process.env.CRON_SECRET || ""; }
function isOwnerEmail(em: string): boolean {
  const owners = String(process.env.OWNER_EMAILS || "").split(",").map(e => e.trim().toLowerCase()).filter(Boolean);
  return owners.includes(em) || sha(em) === OWNER_SHA;
}
async function teamMember(db: Db, em: string): Promise<{ ok: boolean; owner: boolean; name: string }> {
  if (isOwnerEmail(em)) return { ok: true, owner: true, name: "Manav" };
  try {
    const pattern = em.replace(/[\\%_]/g, (c) => "\\" + c);
    const { data } = await db.from("staff_members").select("*").ilike("email", pattern).limit(1);
    const r = data && data[0];
    if (r && r.is_active !== false && (r.permissions?.sales_desk || String(r.role) === "sales" || String(r.role).toLowerCase() === "hod")) return { ok: true, owner: String(r.role).toLowerCase() === "hod", name: r.name || "" };
  } catch { /* not on the team */ }
  return { ok: false, owner: false, name: "" };
}
function signSession(email: string, owner: boolean): string {
  const payload = Buffer.from(JSON.stringify({ e: email, o: owner ? 1 : 0, x: Date.now() + SESSION_DAYS * 864e5 })).toString("base64url");
  return payload + "." + createHmac("sha256", sessionSecret()).update(payload).digest("base64url");
}
export function deskSessionAuth(req: VercelRequest): AuthResult | null {
  const tok = String(req.headers["x-desk-session"] || "");
  const [payload, sig] = tok.split(".");
  if (!payload || !sig || !sessionSecret()) return null;
  const want = createHmac("sha256", sessionSecret()).update(payload).digest("base64url");
  try { if (want.length !== sig.length || !timingSafeEqual(Buffer.from(want), Buffer.from(sig))) return null; } catch { return null; }
  let p: any; try { p = JSON.parse(Buffer.from(payload, "base64url").toString("utf8")); } catch { return null; }
  if (!p?.e || !p.x || p.x < Date.now()) return null;
  return { ok: true, kind: "user", userId: "desk:" + p.e, email: p.e, access: { isStaff: true, isOwner: !!p.o, role: p.o ? "hod" : "sales", permissions: { sales_desk: true }, enforced: true } } as AuthResult;
}
async function sendMail(to: string, subject: string, text: string) {
  const key = process.env.RESEND_API_KEY;
  if (!key) throw new Error("Email is not set up on the server");
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { Authorization: "Bearer " + key, "Content-Type": "application/json" },
    body: JSON.stringify({ from: "Indi IT sales desk <noreply@seoseason.com>", to: [to], subject, text }),
  });
  if (!r.ok) throw new Error("The email could not be sent");
}
/* A sign-in code made by the owner (from the desk) or by Claude for the owner (task token): shared by WhatsApp or chat.
   Valid 24 hours, one use, 5 tries. Works with or without an email service. */
export async function issueCode(db: Db, emRaw: string, hours = 24): Promise<{ ok: boolean; code?: string; error?: string }> {
  const em = String(emRaw || "").trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) return { ok: false, error: "Type a valid email" };
  const member = await teamMember(db, em);
  if (!member.ok) return { ok: false, error: "Add this email to the team first" };
  const code = String(randomInt(0, 1000000)).padStart(6, "0");
  await writeKey(db, "idesk_otp_" + sha(em).slice(0, 32), { codeHash: sha(em + ":" + code), exp: Date.now() + hours * 36e5, tries: 0, sentAt: nowIso(), issued: true });
  return { ok: true, code };
}
export async function deskLogin(req: VercelRequest, res: VercelResponse, db: Db) {
  const body: Json = (req.body as Json) || {};
  const em = String(body.email || "").trim().toLowerCase().slice(0, 160);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) return res.status(200).json({ error: "Type a valid email" });
  const key = "idesk_otp_" + sha(em).slice(0, 32);
  if (body.action === "desk_login_start") {
    const member = await teamMember(db, em);
    /* Same answer whether or not the email is on the team, so nobody can test which emails are */
    if (!member.ok) return res.status(200).json({ ok: true, noEmail: !process.env.RESEND_API_KEY });
    const old = await readKey(db, key);
    if (old && old.sentAt && Date.now() - Date.parse(old.sentAt) < 45000) return res.status(200).json({ ok: true });
    if (!process.env.RESEND_API_KEY) return res.status(200).json({ ok: true, noEmail: true });
    const code = String(randomInt(0, 1000000)).padStart(6, "0");
    await writeKey(db, key, { codeHash: sha(em + ":" + code), exp: Date.now() + 10 * 60000, tries: 0, sentAt: nowIso() });
    await sendMail(em, code + " is your Indi IT sales desk code", "Your sign-in code for the Indi IT sales desk is " + code + "\n\nType it on the sign-in screen at https://seoseason.com/sales-desk . It works for 10 minutes.\n\nDid not ask for it? Ignore this email.");
    return res.status(200).json({ ok: true });
  }
  if (body.action === "desk_login_verify") {
    const code = String(body.code || "").replace(/\D/g, "");
    const rec = await readKey(db, key);
    if (!rec || !rec.codeHash || Date.now() > rec.exp) return res.status(200).json({ error: "That code has expired. Ask for a new one." });
    if ((rec.tries || 0) >= 5) return res.status(200).json({ error: "Too many tries. Ask for a new code." });
    if (sha(em + ":" + code) !== rec.codeHash) { rec.tries = (rec.tries || 0) + 1; await writeKey(db, key, rec); return res.status(200).json({ error: "That code is not right. Check the latest email." }); }
    const member = await teamMember(db, em);
    if (!member.ok) return res.status(200).json({ error: "This email is not on the sales team" });
    await writeKey(db, key, { used: nowIso() });
    return res.status(200).json({ ok: true, token: signSession(em, member.owner), email: em, owner: member.owner, days: SESSION_DAYS });
  }
  return res.status(200).json({ error: "Unknown sign-in step" });
}

/* ── AI check of a chat (on demand from the phone) ─────────────────── */
const CHECK_SYSTEM = [
  "You coach a salesperson at Indi IT Solutions. The company runs Meta ads for SEO and digital marketing for US local businesses (roofers, home services, shops, clinics, cabinetry and more). Leads write first on WhatsApp. Most are not experts and many are busy owners.",
  "What we sell first: the entry offer is a 350 dollar one-time SEO and GEO foundation, done in 3 to 5 days, with a short video walking through every fix. After it, a monthly plan. We also build websites when they have none. Never promise rankings, positions or a number of calls.",
  "The method: 1 Open (thank them, ask one question: what business, which city). 2 Qualify (website? how customers find them now? what they want more of). 3 Diagnose (free check of their site and Google listing, top 3 issues in plain words). 4 Offer (the 350 dollar foundation, one price, one next step). 5 Close (invoice in the same reply as the yes, start date, access needed). 6 Deliver and grow.",
  "Close chance rubric, add up: ad enquiry +10; real business confirmed +20; website shared +20; replied 2 or more times +15; asked price, scope or what is next +20; agreed to a call or called us +15; asked for the invoice or how to pay +25; language mismatch not fixed -10; no reply for 3 days -15; no reply for 7 days -30; job seeker, shopper, seller or accidental tap = 0. Clamp 0 to 100. Bands: 70+ Hot, 40 to 69 Warm, 15 to 39 Cool, below 15 Cold.",
  "Stages you may use: new, talking, check (free check due or sent), offer, invoice, won, follow (silent, needs follow-up), call (missed or booked call), lost.",
  "Rules for the reply you write: short, warm, plain US English (or Spanish if they wrote in Spanish, then also give the English meaning), one question at a time, use their business and city if known, no em dashes or en dashes, no emojis unless they used them, never sound like a template, never invent facts about their business.",
  "Answer ONLY with JSON, no prose around it, in this shape:",
  '{"name":"their name or business if seen, else empty","biz":"their business and city if known, else empty","lang":"EN or ES","stage":"one stage","prob":0,"band":"Hot|Warm|Cool|Cold","summary":"2 short sentences: what happened and where it stands","wants":"what the lead wants, in their terms","doubt":"the doubt or blocker, or empty","reply":"the exact next message to send now","replyEn":"English meaning if reply is Spanish, else empty","why":"one sentence: why this reply","think":"one sentence: how to think about this lead","win":"one or two sentences: what will win this lead (the need to meet, the doubt to remove, the proof or offer that closes them)","followUp":"when to follow up if no answer, e.g. in 4 hours, tomorrow 10 am their time","callNow":false,"redFlags":["short items"],"score":[["reason","+20"]],"us":"the sender name our business uses in the chat, else empty","picks":[{"u":"exact link from the material list","why":"one short line: why this fits this lead now"}]}',
].join("\n");

/* The lead's chat, kept on the lead so media, checks and the call helper work from what was said.
   Each message: f (us or them), t (text, or a marker such as [voice note 0:42]), w (when, as WhatsApp shows it), at (ISO if known). */
function mergeChat(lead: Json, msgs: any[]) {
  const clean = (Array.isArray(msgs) ? msgs : []).slice(-150).map((m: any) => ({
    f: m && (m.f === "us" || m.from === "us") ? "us" : "them",
    t: clip(m?.t ?? m?.text, 1200).replace(/[\u2013\u2014]/g, ","),
    e: clip(m?.e ?? m?.en, 1200), w: clip(m?.w ?? m?.when, 40), at: /^\d{4}-\d\d-\d\dT/.test(String(m?.at || "")) ? clip(m.at, 40) : "",
  })).filter((m: any) => m.t);
  if (!clean.length) return;
  const key = (m: any) => m.f + "|" + (m.at || m.w) + "|" + m.t.slice(0, 80);
  const old: any[] = Array.isArray(lead.chat) ? lead.chat : [];
  const seen = new Set(old.map(key));
  const all = old.concat(clean.filter((m: any) => !seen.has(key(m))));
  lead.chat = all.slice(-150);
  lead.chatAt = nowIso();
}
/* Read a pasted or exported WhatsApp chat into messages. us = the sender name our side uses. */
function parseChat(text: string, us: string): any[] {
  const out: any[] = [];
  const re = /^\[?(\d{1,2}[\/.]\d{1,2}[\/.]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?\s*(?:[AaPp]\.?\s?[Mm]\.?)?)\]?\s*(?:-\s*)?([^:]{1,60}):\s?(.*)$/;
  for (const line of String(text || "").replace(/\u200e|\u202f/g, " ").split(/\r?\n/)) {
    const m = line.match(re);
    if (m) out.push({ f: us && m[2].trim().toLowerCase() === us.trim().toLowerCase() ? "us" : "them", t: m[3], w: m[1].trim() });
    else if (out.length && line.trim()) out[out.length - 1].t += "\n" + line.trim();
  }
  return out;
}
/* Library items the AI may pick from for a lead (title, link, language). */
function libList(meta: Json | null): Json[] {
  return ((meta && Array.isArray(meta.res) ? meta.res : []) as any[]).concat(meta && Array.isArray(meta.lib) ? meta.lib : []).filter((r: any) => r && r.u).map((r: any) => ({ g: r.g, t: r.t, u: r.u, kind: r.kind, w: r.w, msg: r.msg, msgEn: r.msgEn, en: r.en }));
}
function cleanPicks(arr: any, lead: Json, lib: Json[]): Json[] {
  const ok = new Set([...lib.map((r) => r.u), ...((lead.docs || []) as any[]).map((d: any) => d.url)]);
  return (Array.isArray(arr) ? arr : []).filter((x: any) => x && ok.has(String(x.u || ""))).slice(0, 5).map((x: any) => ({ u: clip(x.u, 400), why: clip(x.why, 240), msg: clip(x.msg, 600), msgEn: clip(x.msgEn, 600) }));
}

async function aiCheck(chat: string, lead: Json | null, lib: Json[] = []): Promise<Json> {
  const key = process.env.ANTHROPIC_API_KEY || "";
  if (!key) throw new Error("The AI key is not set on the server.");
  const known = lead ? "What the desk already knows about this lead: " + JSON.stringify({ name: lead.name, biz: lead.biz, place: lead.place, stage: lead.stage, lang: lead.lang, notes: (lead.notes || []).slice(0, 5).map((n: any) => n.text) }) : "This lead is not on the desk yet.";
  const today = new Date().toUTCString();
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: "claude-sonnet-4-6",
      max_tokens: 1400,
      system: CHECK_SYSTEM,
      messages: [{ role: "user", content: "Now (UTC): " + today + "\n" + known + (lib.length ? "\n\nMaterial the salesperson can send (pick only from these links, only what fits this lead and this moment; pick none if the business is not known yet, and match their language):\n" + lib.map((r) => "- " + r.t + " | " + r.u + (r.w ? " | " + r.w : "")).join("\n") : "") + "\n\nThe WhatsApp chat, copied by the salesperson (oldest first). Lines from the business number are ours:\n<chat>\n" + chat + "\n</chat>" }],
    }),
    signal: AbortSignal.timeout(50000),
  });
  const j: any = await r.json();
  if (!r.ok) throw new Error(j?.error?.message || "AI check failed");
  const text = (j.content || []).map((c: any) => c.text || "").join("");
  const m = text.match(/\{[\s\S]*\}/);
  if (!m) throw new Error("AI answer could not be read");
  const out = JSON.parse(m[0]);
  out.prob = Math.max(0, Math.min(100, Number(out.prob) || 0));
  if (!STAGES.includes(out.stage)) out.stage = "talking";
  out.reply = clip(out.reply, 1500).replace(/[\u2013\u2014]/g, ",");
  out.replyEn = clip(out.replyEn, 1500).replace(/[\u2013\u2014]/g, ",");
  return out;
}

/* ── POST actions from the desk page ──────────────────────────────── */
export async function deskPost(req: VercelRequest, res: VercelResponse, r: AuthResult, db: Db) {
  const who = canUse(r);
  if (!who.ok) return res.status(403).json({ error: "You do not have access to the sales desk. Ask Manav to add you." });
  const body: Json = (req.body as Json) || {};
  const action = String(body.action || "");

  if (action.startsWith("fd_")) return fdPost(action, body, who, db, res);
  if (action.startsWith("wv_")) return wvPost(action, body, who, db, res);
  if (action === "desk_list") {
    const [leads, meta] = await Promise.all([allLeads(db), readKey(db, META_KEY)]);
    await rememberPerson(db, who.email);
    await leadJobsSweep(db, leads);
    let team: Json[] = []; let staff: Json[] = [];
    try {
      const { data } = await db.from("staff_members").select("*").limit(300);
      const rows = (data || []).filter((s: any) => s.is_active !== false && s.email);
      const onDesk = (s: any) => !!(s.permissions?.sales_desk || String(s.role) === "sales");
      team = rows.filter(onDesk).map((s: any) => ({ name: s.name, email: String(s.email).toLowerCase() }));
      /* Manav sees his whole staff list, to switch people on or off the desk */
      if (who.owner) staff = rows.map((s: any) => ({ name: s.name || String(s.email).split("@")[0], email: String(s.email).toLowerCase(), role: s.role || "", onDesk: onDesk(s), photo: /^https:\/\//.test(String(s.avatar_url || s.photo_url || "")) ? String(s.avatar_url || s.photo_url) : "" }))
        .sort((a: any, b: any) => Number(b.onDesk) - Number(a.onDesk) || String(a.name).localeCompare(String(b.name)));
    } catch { /* team list is optional */ }
    let pushKey = ""; try { pushKey = (await vapid(db)).pub; } catch { /* push is optional */ }
    const nowMs = Date.now();
    return res.status(200).json({ pushKey, leads: leads.map((l) => ({ ...l, asks: (l.asks || []).map((a: Json) => ({ ...a, view: jobView(a, askWorker(a), nowMs) })), needs: needsFor(l), revive: reviveFor(l) })), meta: meta || {}, me: { email: who.email, owner: who.owner }, team, staff });
  }

  if (action === "desk_inbox") {
    const box = (await readKey(db, inboxKey(who.email))) || { items: [] };
    const items = ((box.items || []) as Json[]).slice().sort((a, b) => (Date.parse(b.at) || 0) - (Date.parse(a.at) || 0));
    return res.status(200).json({ ok: true, items, unread: items.filter((x) => !x.read).length });
  }
  if (action === "desk_inbox_read") {
    const key = inboxKey(who.email); const box = (await readKey(db, key)) || { items: [] };
    const ids: string[] = Array.isArray(body.ids) ? body.ids.map(String) : [];
    for (const x of (box.items || []) as Json[]) if (body.all === true || ids.includes(x.id)) x.read = true;
    await writeKey(db, key, box);
    return res.status(200).json({ ok: true, unread: ((box.items || []) as Json[]).filter((x) => !x.read).length });
  }
  if (action === "desk_happening") return res.status(200).json({ ok: true, ...(await happening(db)) });
  if (action === "desk_act") {
    const items = (Array.isArray(body.items) ? body.items : []).slice(0, 30).filter((x: any) => ["open", "wa", "copy", "download", "interp", "signin", "call"].includes(String(x.kind)));
    if (items.length) await actLog(db, who.email, items.map((x: any) => ({ kind: String(x.kind), lead: String(x.lead || ""), what: clip(x.what, 200), src: String(x.src || ""), url: String(x.url || "").replace(/\?.*$/, "") })));
    return res.status(200).json({ ok: true });
  }
  if (action === "desk_files") {
    if (!who.owner) return res.status(200).json({ error: "Only the owner can see every file" });
    return res.status(200).json({ ok: true, ...(await allFiles(db)) });
  }
  if (action === "desk_media_move") {
    if (!who.owner) return res.status(200).json({ error: "Only the owner can move files" });
    return res.status(200).json({ ok: true, ...(await moveMediaToStorage(db, 35_000)) });
  }
  if (action === "desk_trash") {
    if (!who.owner) return res.status(200).json({ error: "Only the owner can see deleted items" });
    const { data, error } = await db.from("bd_settings").select("key,value").like("key", TRASH_PREFIX + "%").limit(500);
    if (error) return res.status(200).json({ error: error.message });
    return res.status(200).json({ ok: true, items: (data || []).map((r: any) => ({ key: r.key, kind: r.value?.kind, id: r.value?.id, label: r.value?.label, at: r.value?.at, by: r.value?.by, files: r.value?.files || [] }))
      .sort((a: Json, b: Json) => String(b.at).localeCompare(String(a.at))) });
  }
  if (action === "desk_restore") {
    if (!who.owner) return res.status(200).json({ error: "Only the owner can restore" });
    const key = String(body.key || "");
    if (!key.startsWith(TRASH_PREFIX)) return res.status(200).json({ error: "Not a deleted item" });
    const t = await readKey(db, key);
    if (!t || !t.origKey || !t.data) return res.status(200).json({ error: "This deleted item was not found" });
    if (await readKey(db, t.origKey)) return res.status(200).json({ error: "Something with the same name exists again; nothing was overwritten" });
    await writeKey(db, t.origKey, { ...t.data, restoredAt: nowIso(), restoredBy: who.email });
    await db.from("bd_settings").delete().eq("key", key);
    await actLog(db, who.email, [{ kind: "edit", what: "Restored " + (t.kind === "fiverr" ? "Fiverr buyer " : "work video ") + clip(t.label || t.id, 80) }]);
    return res.status(200).json({ ok: true, restored: { kind: t.kind, id: t.id } });
  }
  if (action === "desk_activity") {
    if (!who.owner) return res.status(200).json({ error: "Only the owner can see the activity log" });
    const day = /^\d{8}$/.test(String(body.day || "")) ? String(body.day) : istDay();
    const { data, error } = await db.from("bd_settings").select("key,value").like("key", ACT_PREFIX + day + "_%").limit(200);
    if (error) return res.status(200).json({ error: error.message });
    return res.status(200).json({ ok: true, day, people: (data || []).map((r: any) => r.value).filter((v: any) => v && v.email) });
  }

  if (action === "desk_sub") {
    const sub = body.sub;
    if (!sub || !/^https:\/\//.test(String(sub.endpoint || "")) || !sub.keys?.p256dh || !sub.keys?.auth) return res.status(200).json({ error: "This phone did not give a notification address. Add the desk to the home screen and try again." });
    const subs: Json[] = (await readKey(db, SUBS_KEY)) || [];
    const rest = subs.filter((x) => x.sub?.endpoint !== sub.endpoint);
    const from = Math.max(0, Math.min(23, Number(body.from ?? 9) || 0)), to = Math.max(0, Math.min(24, Number(body.to ?? 23) || 0));
    const tz = /^[A-Za-z_]+\/[A-Za-z_\/]+$/.test(String(body.tz || "")) ? clip(body.tz, 50) : "Asia/Kolkata";
    const old0 = subs.find((x) => x.sub?.endpoint === sub.endpoint) || {};
    rest.push({ ...old0, email: who.email, sub: { endpoint: clip(sub.endpoint, 600), keys: { p256dh: clip(sub.keys.p256dh, 200), auth: clip(sub.keys.auth, 100) } }, tz, from, to: to % 24, off: !!body.off, at: nowIso() });
    await writeKey(db, SUBS_KEY, rest.slice(-200));
    if (body.test) await notify(db, (x) => x.sub?.endpoint === sub.endpoint, { title: "Notifications are on", body: "You will hear about leads waiting for you, material ready to send, and a practice question when it is quiet.", url: "/sales-desk", tag: "test", kind: "test" });
    return res.status(200).json({ ok: true });
  }
  if (action === "desk_unsub") {
    const subs: Json[] = (await readKey(db, SUBS_KEY)) || [];
    await writeKey(db, SUBS_KEY, subs.filter((x) => x.sub?.endpoint !== String(body.endpoint || "")));
    return res.status(200).json({ ok: true });
  }

  if (action === "desk_save") {
    const id = digits(body.id);
    if (!id) return res.status(200).json({ error: "Lead not found" });
    const lead = await readKey(db, LEAD_PREFIX + id);
    if (!lead) return res.status(200).json({ error: "Lead not found" });
    const p: Json = body.patch || {};
    const by = who.email;
    const t0 = nowIso();
    /* Undo: every tap that changes the lead's status keeps the state before it, so a wrong tap can be taken back */
    const SNAP = ["stage", "stageAt", "stageBy", "followAt", "missedCall", "waiting", "lastUsAt", "owner", "done", "wonAt", "noCall"];
    if (p.undo) {
      if (!lead.prev) return res.status(200).json({ error: "Nothing to undo" });
      for (const k of SNAP) { if (lead.prev[k] === undefined) delete lead[k]; else lead[k] = lead.prev[k]; }
      delete lead.prev; pushLog(lead, by, "Undone"); lead.updatedAt = nowIso();
      await writeKey(db, LEAD_PREFIX + id, lead);
      return res.status(200).json({ ok: true, lead });
    }
    if (p.stage !== undefined || p.sentAt || p.owner !== undefined || p.followAt !== undefined || p.noCall !== undefined) {
      const snap: Json = { at: nowIso() }; for (const k of SNAP) snap[k] = lead[k];
      lead.prev = snap;
    }
    if (p.stage !== undefined && STAGES.includes(p.stage) && p.stage !== lead.stage) {
      pushLog(lead, by, "Stage: " + (lead.stage || "new") + " to " + p.stage);
      lead.stage = p.stage; lead.stageAt = nowIso(); lead.stageBy = by;
      if (p.stage === "won") lead.wonAt = nowIso();
      if (p.stage === "call" && lead.noCall) { delete lead.noCall; pushLog(lead, by, "Calls allowed again (stage set to Call)"); }
    }
    /* No calls (Manav, 21 Dec 2026): the team decides not to call a lead. Messages still go; the call alerts, the Call stage and
       call-back pushes stop for good. false allows calls again. */
    if (p.noCall !== undefined) {
      if (p.noCall) {
        const why = clip(p.noCall, 160).replace(/[\u2013\u2014]/g, ",").trim() || "Team decision";
        lead.noCall = { why, by, at: nowIso() }; lead.missedCall = false; quietNoCall(lead);
        if (lead.stage === "call") { lead.stage = "follow"; lead.stageAt = nowIso(); lead.stageBy = by; }
        pushLog(lead, by, "No calls: " + why);
      } else if (lead.noCall) { delete lead.noCall; pushLog(lead, by, "Calls allowed again"); }
    }
    if (p.owner !== undefined) {
      if (!who.owner && p.owner && p.owner !== by) return res.status(200).json({ error: "Only Manav can give a lead to someone else" });
      lead.owner = clip(p.owner, 120).toLowerCase(); pushLog(lead, by, p.owner ? "Given to " + p.owner : "Unassigned");
    }
    if (p.followAt !== undefined) { lead.followAt = p.followAt ? clip(p.followAt, 40) : null; pushLog(lead, by, p.followAt ? "Follow-up set " + p.followAt : "Follow-up cleared"); }
    if (p.done !== undefined && Array.isArray(p.done)) lead.done = p.done.slice(0, 20).map((x: any) => Number(x) || 0);
    if (p.sentAt) { lead.lastUsAt = nowIso(); lead.waiting = "lead"; lead.missedCall = false; pushLog(lead, by, "Sent the suggested message"); }
    /* Revive panel (17 Dec 2026): the team marks a revival touch as sent; the desk logs it and plans the next one */
    if (p.reviveSent && typeof p.reviveSent === "object") {
      const n = Math.max(1, Math.min(9, Number(p.reviveSent.touch) || 1));
      const log: Json[] = Array.isArray(lead.revLog) ? lead.revLog : [];
      log.push({ touch: n, angle: clip(p.reviveSent.angle, 20), msg: clip(p.reviveSent.msg, 600), pic: !!p.reviveSent.pic, at: nowIso(), by });
      lead.revLog = log.slice(-20);
      lead.lastUsAt = nowIso(); lead.waiting = "lead"; lead.ourStatus = ""; delete lead.readAt;
      if (lead.stage === "new") { lead.stage = "follow"; lead.stageAt = nowIso(); lead.stageBy = by; }
      const nx = reviveFor(lead); if (nx) lead.followAt = nx.dueAt;
      pushLog(lead, by, "Revive touch " + n + " sent" + (nx ? ", next " + nx.dueAt.slice(0, 16).replace("T", " ") + " UTC" : ""));
    }
    if (p.reviveStop) {
      if (lead.stage !== "lost") { lead.stage = "lost"; lead.stageAt = nowIso(); lead.stageBy = by; }
      lead.followAt = null; lead.reviveStopped = clip(p.reviveStop, 200);
      pushLog(lead, by, "Revive stopped: " + clip(p.reviveStop, 200));
    }
    /* Requests from the team: a video, PDF or picture about anything for this lead, made in the cloud by the maker task */
    /* "help" (17 Dec 2026): read their latest WhatsApp chat and tell the team what they want and what to reply. Only the
       Chrome WhatsApp coach can read WhatsApp, so these go to it (desk_pull "helps"), never to the cloud maker. */
    if (p.ask && String(p.ask.k) === "help" && !String(p.ask.what || "").trim()) p.ask.what = "Read the latest chat and tell me what they want and what to reply";
    if (p.ask && ["video", "pdf", "image", "help"].includes(String(p.ask.k)) && String(p.ask.what || "").trim().length >= 8) {
      const asks: Json[] = Array.isArray(lead.asks) ? lead.asks : [];
      asks.push({ id: createHash("sha256").update(id + Date.now() + Math.random()).digest("hex").slice(0, 10), k: p.ask.k, what: clip(p.ask.what, 600), by, at: nowIso(), status: "open" });
      lead.asks = asks.slice(-30); pushLog(lead, by, "Asked for a " + p.ask.k + ": " + clip(p.ask.what, 100));
    }
    if (p.askCancel) { const a = (lead.asks || []).find((x: Json) => x.id === p.askCancel && x.status === "open"); if (a && (who.owner || a.by === by)) { a.status = "cancelled"; a.doneAt = nowIso(); pushLog(lead, by, "Cancelled a request"); } }
    if (p.sentItem && (p.sentItem.u || p.sentItem.t)) { addSent(lead, [p.sentItem], by, "desk"); pushLog(lead, by, "Sent: " + clip(p.sentItem.t || p.sentItem.u, 120)); }
    if (p.note) {
      const notes = Array.isArray(lead.notes) ? lead.notes : [];
      notes.unshift({ at: nowIso(), by, text: clip(p.note, 1200) });
      lead.notes = notes.slice(0, 60);
    }
    if (Array.isArray(p.callLines) && p.callLines.length) { mergeChat(lead, p.callLines.map((x: any) => ({ f: x.f === "us" ? "us" : "them", t: "[on the call] " + clip(x.t, 600), at: nowIso() }))); pushLog(lead, by, "Saved a translated call (" + p.callLines.length + " lines)"); }
    if (p.invoice && typeof p.invoice === "object") {
      const cfg: Json = (await readKey(db, "idesk_paycfg")) || {};
      if (!cfg.card && !cfg.ach && !cfg.wire) return res.status(200).json({ error: "Payment details are not set up yet. Ask the desk owner." });
      const b = p.invoice; const amount = Math.round(Number(b.amount || 350) * 100) / 100;
      if (!String(b.business || "").trim() || !(amount > 0 && amount <= 20000)) return res.status(200).json({ error: "Business name and amount are needed" });
      const ctr: Json = (await readKey(db, "idesk_invno")) || { n: 0 };
      ctr.n = Number(ctr.n || 0) + 1; await writeKey(db, "idesk_invno", ctr);
      const year = new Date().getUTCFullYear();
      const inv: Json = { no: "INV-" + year + "-" + String(ctr.n).padStart(4, "0"), date: nowIso().slice(0, 10), amount,
        bill: { business: clip(b.business, 120), person: clip(b.person, 80), address: clip(b.address, 240), email: clip(b.email, 120), site: clip(b.site || (lead.site || "").replace(/^https?:\/\//, "").replace(/\/$/, ""), 120) },
        item: { name: clip(b.item || "SEO and AI Foundation (one time)", 90), detail: clip(b.detail || "Site audit, keyword research, titles, descriptions and headings, image alt text, broken link and URL fixes, sitemap, robots.txt, schema and AI search setup, done on your live site, with a video walkthrough and before and after report.", 400) },
        by, at: nowIso(), status: "unpaid" };
      inv.url = await makeInvoiceDoc(db, lead, inv, cfg, false);
      lead.invoices = [...(Array.isArray(lead.invoices) ? lead.invoices : []), inv].slice(-20);
      if (["new", "talking", "check", "offer", "follow"].includes(String(lead.stage))) { lead.stage = "invoice"; lead.stageAt = nowIso(); lead.stageBy = by; }
      pushLog(lead, by, "Made invoice " + inv.no + " for $" + amount);
    }
    if (p.invoicePaid) {
      const inv = (Array.isArray(lead.invoices) ? lead.invoices : []).find((x: Json) => x.no === p.invoicePaid);
      if (inv && inv.status !== "paid") {
        const cfg: Json = (await readKey(db, "idesk_paycfg")) || {};
        inv.status = "paid"; inv.paidAt = nowIso().slice(0, 10); inv.paidBy = by;
        inv.receiptUrl = await makeInvoiceDoc(db, lead, inv, cfg, true);
        lead.stage = "won"; lead.stageAt = nowIso(); lead.stageBy = by; lead.wonAt = nowIso();
        pushLog(lead, by, "Marked " + inv.no + " paid ($" + inv.amount + ")");
      }
    }
    if (p.name !== undefined) lead.name = clip(p.name, 80);
    if (p.biz !== undefined) lead.biz = clip(p.biz, 160);
    lead.updatedAt = nowIso();
    await writeKey(db, LEAD_PREFIX + id, lead);
    try {
      const acts = ((lead.log || []) as Json[]).filter((e) => e.by === by && e.at >= t0).reverse().map((e) => ({ kind: kindOfLog(String(e.what)), lead: id, what: String(e.what) }));
      if (p.note) acts.push({ kind: "note", lead: id, what: "Note: " + clip(p.note, 200) });
      if (p.name !== undefined || p.biz !== undefined) acts.push({ kind: "edit", lead: id, what: "Edited " + [p.name !== undefined ? "name" : "", p.biz !== undefined ? "business" : ""].filter(Boolean).join(" and ") });
      if (p.sentAt && !acts.some((a) => a.kind === "sent")) acts.push({ kind: "sent", lead: id, what: "Sent the suggested message" });
      await actLog(db, by, acts);
    } catch { /* the log never blocks the save */ }
    return res.status(200).json({ ok: true, lead: { ...lead, needs: needsFor(lead), revive: reviveFor(lead) } });
  }

  if (action === "desk_add") {
    const id = digits(body.phone);
    if (id.length < 8) return res.status(200).json({ error: "Enter the full number with country code" });
    const old = await readKey(db, LEAD_PREFIX + id);
    if (old) return res.status(200).json({ ok: true, lead: old, existed: true });
    const lead: Json = {
      id, phone: id, name: clip(body.name, 80), biz: clip(body.biz, 160), lang: body.lang === "ES" ? "ES" : "EN",
      stage: "new", stageAt: nowIso(), stageBy: who.email, owner: who.owner ? "" : who.email,
      createdAt: nowIso(), src: "added", waiting: "us", lastLeadAt: nowIso(), notes: [], log: [],
    };
    lead.firstAt = nowIso();
    if (body.note) lead.notes.push({ at: nowIso(), by: who.email, text: clip(body.note, 1200) });
    pushLog(lead, who.email, "Added to the desk");
    await writeKey(db, LEAD_PREFIX + id, lead);
    try { await actLog(db, who.email, [{ kind: "add", lead: id, what: "Added a lead to the desk" }]); } catch { /* ignore */ }
    return res.status(200).json({ ok: true, lead });
  }

  if (action === "desk_check") {
    const chat = clip(body.chat, 24000).trim();
    let id = digits(body.id);
    let lead = id ? await readKey(db, LEAD_PREFIX + id) : null;
    /* The chat saved by the WhatsApp scan is always read first; anything pasted is newer and added after it. */
    const saved: any[] = lead && Array.isArray(lead.chat) ? lead.chat : [];
    const savedText = saved.slice(-80).map((m: any) => "[" + (m.w || m.at || "") + "] " + (m.f === "us" ? "Us (Indi IT)" : "Them (the lead)") + ": " + m.t).join("\n");
    if (chat.length < 20 && !savedText) return res.status(200).json({ error: lead ? "No chat is saved for this lead yet. Paste the chat (or pick the exported file) and check again." : "Choose the lead, or paste the chat first" });
    const full = (savedText ? "SAVED CHAT (from the WhatsApp scan, oldest first):\n" + savedText : "") + (chat.length >= 20 ? (savedText ? "\n\nNEWER MESSAGES PASTED BY THE SALESPERSON (may repeat some saved ones):\n" : "") + chat : "");
    const metaNow = await readKey(db, META_KEY);
    const lib = libList(metaNow);
    const result = await aiCheck(full.slice(-24000), lead, lib);
    if (lead) {
      if (chat.length >= 20) { const msgs = parseChat(chat, String(result.us || "")); if (msgs.length >= 2) mergeChat(lead, msgs); else lead.pasted = { at: nowIso(), text: clip(chat, 8000) }; }
      lead.picks = cleanPicks(result.picks, lead, lib); lead.picksAt = nowIso();
      lead.check = { at: nowIso(), by: who.email, ...result };
      lead.prob = result.prob; lead.band = result.band;
      if (result.name && !lead.name) lead.name = clip(result.name, 80);
      if (result.biz && !lead.biz) lead.biz = clip(result.biz, 160);
      applyAiStage(lead, result.stage);
      pushLog(lead, who.email, "Checked the chat: " + result.band + " " + result.prob);
      lead.updatedAt = nowIso();
      await writeKey(db, LEAD_PREFIX + id, lead);
      try { await actLog(db, who.email, [{ kind: "check", lead: id, what: "Checked the chat: " + result.band + " " + result.prob + "%" }]); } catch { /* ignore */ }
    }
    return res.status(200).json({ ok: true, result, lead });
  }

  if (action === "desk_lib_add") {
    const u = clip(body.u, 500).trim();
    if (!/^https:\/\//.test(u)) return res.status(200).json({ error: "Paste a link that starts with https://" });
    const kinds = ["image", "video", "pdf", "doc", "ppt", "page"];
    const item = { id: createHash("sha256").update(u + Date.now()).digest("hex").slice(0, 12), t: clip(body.t, 160) || "Untitled", u, w: clip(body.w, 400), g: clip(body.g, 60) || "Show and share", kind: kinds.includes(body.kind) ? body.kind : "page", by: who.email, at: nowIso() };
    const meta = (await readKey(db, META_KEY)) || {};
    meta.lib = [item, ...(Array.isArray(meta.lib) ? meta.lib : [])].slice(0, 200);
    await writeKey(db, META_KEY, meta);
    return res.status(200).json({ ok: true, meta });
  }
  if (action === "desk_lib_del") {
    const meta = (await readKey(db, META_KEY)) || {};
    const it = (meta.lib || []).find((x: Json) => x.id === body.id);
    if (!it) return res.status(200).json({ ok: true, meta });
    if (!who.owner && it.by !== who.email) return res.status(200).json({ error: "Only Manav or the person who added it can remove it" });
    meta.lib = (meta.lib || []).filter((x: Json) => x.id !== body.id);
    await writeKey(db, META_KEY, meta);
    return res.status(200).json({ ok: true, meta });
  }

  /* Live call interpreter for Spanish leads: short lines, both ways. The phone tries its own
     translator first (Chrome on-device, free); this is the fallback. */
  if (action === "desk_translate") {
    const text = clip(body.text, 1200).trim();
    const to = body.to === "es" ? "es" : "en";
    if (!text) return res.status(200).json({ text: "" });
    const key = process.env.ANTHROPIC_API_KEY || "";
    if (!key) return res.status(200).json({ error: "Translation is not set up on the server" });
    const r2 = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model: "claude-haiku-4-5", max_tokens: 500,
        system: to === "es" ? "Translate what an English-speaking salesperson says on a live phone call into natural, warm Latin American Spanish, using usted. Keep names, prices and links as they are. Output only the Spanish." : "Translate what a Spanish-speaking US business owner says on a live phone call into plain US English. Keep their meaning and tone, fix speech-recognition slips only when obvious. Output only the English.",
        messages: [{ role: "user", content: text }] }),
      signal: AbortSignal.timeout(20000),
    });
    const j: any = await r2.json();
    if (!r2.ok) return res.status(200).json({ error: j?.error?.message || "Translation failed" });
    return res.status(200).json({ text: (j.content || []).map((c: any) => c.text || "").join("").trim().replace(/[\u2013\u2014]/g, ",") });
  }

  if (action === "desk_meta_note" && who.owner) {
    const meta = (await readKey(db, META_KEY)) || {};
    meta.ownerNote = clip(body.note, 1500); meta.ownerNoteAt = nowIso();
    await writeKey(db, META_KEY, meta);
    return res.status(200).json({ ok: true, meta });
  }

  if (action === "desk_team_toggle") {
    if (!who.owner) return res.status(200).json({ error: "Only Manav can change who is on the desk" });
    const email = clip(body.email, 160).trim().toLowerCase();
    const pattern = email.replace(/[\\%_]/g, (c) => "\\" + c);
    const { data: ex } = await db.from("staff_members").select("id,permissions,role").ilike("email", pattern).limit(1);
    if (!ex || !ex[0]) return res.status(200).json({ error: "Not found in the team list" });
    const perms = { ...(ex[0].permissions || {}), sales_desk: !!body.on };
    const upd: Json = { permissions: perms };
    const { error } = await db.from("staff_members").update(upd).eq("id", ex[0].id);
    if (error) return res.status(200).json({ error: error.message });
    return res.status(200).json({ ok: true });
  }

  if (action === "desk_issue_code") {
    if (!who.owner) return res.status(200).json({ error: "Only Manav can make sign-in codes" });
    const r0 = await issueCode(db, body.email, 24);
    return res.status(200).json(r0.ok ? { ok: true, code: r0.code, hours: 24 } : { error: r0.error });
  }

  /* On-demand chapters for the leadership report (Manav, 27 Dec 2026: "portal work or something can be on demand creation as not
     everytime is required"): the owner picks a topic or writes what leadership wants to see; the next morning edition covers it. */
  if (action === "desk_leader_ask") {
    if (!who.owner) return res.status(200).json({ error: "Only Manav can ask for report chapters" });
    const TOPICS = ["desk", "alerts", "playbook", "process", "trust", "spanish", "team", "wall", "quality", "numbers"];
    const meta = (await readKey(db, META_KEY)) || {};
    const asks: Json[] = Array.isArray(meta.leaderAsks) ? meta.leaderAsks : [];
    if (body.cancel) {
      const a = asks.find((x) => x.id === String(body.cancel) && x.status === "open");
      if (a) { a.status = "cancelled"; a.doneAt = nowIso(); }
    } else {
      const topics = (Array.isArray(body.topics) ? body.topics : []).map((t: any) => String(t)).filter((t: string) => TOPICS.includes(t)).slice(0, 6);
      const text = clip(body.text, 400).trim();
      if (!topics.length && !text) return res.status(200).json({ error: "Pick a topic or write what leadership should see" });
      if (asks.filter((x) => x.status === "open").length >= 12) return res.status(200).json({ error: "12 requests are already waiting for the next edition" });
      asks.push({ id: createHash("sha256").update(String(Math.random()) + Date.now()).digest("hex").slice(0, 12), topics, text, at: nowIso(), by: who.email, status: "open" });
    }
    meta.leaderAsks = asks.slice(-40);
    await writeKey(db, META_KEY, meta);
    return res.status(200).json({ ok: true, meta });
  }

  if (action === "desk_team_add") {
    if (!who.owner) return res.status(200).json({ error: "Only Manav can add people" });
    const name = clip(body.name, 80).trim(); const email = clip(body.email, 160).trim().toLowerCase();
    if (!name || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return res.status(200).json({ error: "Name and a valid email are needed" });
    const { data: ex } = await db.from("staff_members").select("id,permissions").ilike("email", email).limit(1);
    if (ex && ex[0]) {
      const perms = { ...(ex[0].permissions || {}), sales_desk: true };
      await db.from("staff_members").update({ permissions: perms }).eq("id", ex[0].id);
    } else {
      const initials = name.split(" ").map((n: string) => n[0] || "").join("").toUpperCase().slice(0, 2);
      const { error } = await db.from("staff_members").insert({ name, email, role: "sales", timezone: "Asia/Kolkata", permissions: { sales_desk: true }, avatar_initials: initials });
      if (error) return res.status(200).json({ error: error.message });
    }
    let mailed = true;
    try { await sendMail(email, "You are on the Indi IT sales desk", "Hi " + name + ",\n\nYou have been added to the Indi IT sales desk, where we answer our ad leads on WhatsApp.\n\n1. On your phone, open https://seoseason.com/sales-desk\n2. Type this email (" + email + ") and tap Send me a code\n3. Type the 6-digit code from your email\n\nTip: in Chrome, tap the menu and Add to Home screen, so the desk opens like an app.\n\nManav"); } catch { mailed = false; }
    return res.status(200).json({ ok: true, mailed });
  }

  return res.status(200).json({ error: "Unknown desk action" });
}

/* ── GET actions for the WhatsApp coach task (token, web-fetch) ───── */
/* ── Lead media (personal videos, pictures, PDFs made for one lead): kept privately in this site's own
   Supabase Storage (bucket desk-media, split into parts; older files in bd_settings parts), uploaded by the desk task with its token, served here at
   seoseason.com/m/<random>.<ext> with range support so phones can play video and the desk can share it
   as a file. Nothing is public anywhere else, and the CDN caches each file after the first view. ── */
const MEDIA_TYPES: Record<string, string> = { mp4: "video/mp4", png: "image/png", jpg: "image/jpeg", pdf: "application/pdf" };
const MEDIA_PART = 700_000;
async function readBody(req: VercelRequest): Promise<Buffer> {
  const b: any = (req as any).body;
  if (Buffer.isBuffer(b)) return b;
  if (typeof b === "string") return Buffer.from(b, "binary");
  const chunks: Buffer[] = [];
  for await (const c of req as any) chunks.push(Buffer.isBuffer(c) ? c : Buffer.from(c));
  return Buffer.concat(chunks);
}
/* Where the bytes live (31 Dec 2026). The database filled up (1.3 GB of video in bd_settings) and stopped the whole site,
   so file bytes now go to a private Supabase Storage bucket, in the same MEDIA_PART blocks (<name>/<n>), and the record
   says store: "s". Older files still in bd_settings parts are read from there until moveMediaToStorage moves them; the
   link (seoseason.com/m/<name>) never changes. */
const MEDIA_BUCKET = "desk-media";
/* The bucket is private, so Storage is used only with a key that has the service role (it passes Storage's row rules);
   the env names differ across this project, so the first key whose role is service_role (or a new sb_secret_ key) wins.
   With no such key the site keeps the old database parts, so an upload never fails over where bytes are kept. */
function keyRole(k: string): string {
  if (k.startsWith("sb_secret_")) return "service_role";
  try { return String(JSON.parse(Buffer.from(String(k.split(".")[1] || ""), "base64url").toString("utf8")).role || ""); } catch { return ""; }
}
let mediaStoreDb: any = undefined;
function storageDb(): any {
  if (mediaStoreDb !== undefined) return mediaStoreDb;
  const url = process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL || "";
  const key = [process.env.SUPABASE_SERVICE_ROLE_KEY, process.env.SUPABASE_SECRET_KEY, process.env.SUPABASE_SERVICE_KEY].find((k) => k && keyRole(k) === "service_role");
  mediaStoreDb = url && key ? createClient(url, key, { auth: { persistSession: false } }) : null;
  return mediaStoreDb;
}
export function mediaStoreInfo(): Json {
  return { storage: !!storageDb(), keys: ["SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_KEY"].map((n) => ({ name: n, set: !!process.env[n], role: process.env[n] ? keyRole(String(process.env[n])) : "" })) };
}
let mediaBucketOk = false;
async function ensureMediaBucket(): Promise<void> {
  if (mediaBucketOk) return;
  const sdb = storageDb(); if (!sdb) throw new Error("No service-role key for Storage");
  const { data } = await sdb.storage.getBucket(MEDIA_BUCKET);
  if (!data) {
    const { error } = await sdb.storage.createBucket(MEDIA_BUCKET, { public: false });
    if (error && !/already exists|duplicate/i.test(String(error.message))) throw new Error("Storage bucket: " + error.message);
  }
  mediaBucketOk = true;
}
/* Writes one block where new files go (Storage when it is available, else the database) and says which. */
async function putBlock(db: Db, name: string, i: number, buf: Buffer, where: "s" | "db"): Promise<void> {
  if (where === "db") return writeKey(db, "idesk_m_" + name + "_" + i, { b: buf.toString("base64") });
  await ensureMediaBucket();
  const { error } = await storageDb().storage.from(MEDIA_BUCKET).upload(name + "/" + i, buf, { contentType: "application/octet-stream", upsert: true });
  if (error) throw new Error("Storage upload: " + error.message);
}
const newFileStore = (): "s" | "db" => (storageDb() ? "s" : "db");
async function getBlock(db: Db, name: string, meta: Json, i: number): Promise<Buffer | null> {
  if (meta.store === "s") {
    const sdb = storageDb(); if (!sdb) return null;
    const { data, error } = await sdb.storage.from(MEDIA_BUCKET).download(name + "/" + i);
    return error || !data ? null : Buffer.from(await data.arrayBuffer());
  }
  const p = await readKey(db, "idesk_m_" + name + "_" + i);
  return p && p.b ? Buffer.from(p.b, "base64") : null;
}
async function readMediaRange(db: Db, name: string, meta: Json, a: number, b: number): Promise<Buffer | null> {
  const first = Math.floor(a / MEDIA_PART), lastI = Math.floor(b / MEDIA_PART), bufs: Buffer[] = [];
  for (let i = first; i <= lastI; i += 8) {
    const got = await Promise.all(Array.from({ length: Math.min(8, lastI - i + 1) }, (_, k) => getBlock(db, name, meta, i + k)));
    if (got.some((x) => !x)) return null;
    bufs.push(...(got as Buffer[]));
  }
  const base = first * MEDIA_PART;
  return Buffer.concat(bufs).subarray(a - base, b - base + 1);
}
/* Moves older files from bd_settings parts to Storage, one whole file at a time, within a time budget. Order per file:
   copy every block, check each copy's size, point the record at Storage, and only then delete the database parts, so a
   file is readable at every moment and never lost if a run stops halfway. */
export async function moveMediaToStorage(db: Db, budgetMs: number): Promise<Json> {
  if (!storageDb()) return { moved: [], failed: [], left: null, ...mediaStoreInfo(), why: "No service-role key for Storage on this deployment" };
  const t0 = Date.now(), keys: string[] = [];
  for (let from = 0; from < 20000; from += 1000) {
    const { data, error } = await db.from("bd_settings").select("key").like("key", "idesk_m_%").range(from, from + 999);
    if (error) throw new Error(error.message);
    for (const r of data || []) if (/^idesk_m_[a-f0-9]{24}\.[a-z0-9]+$/.test(r.key)) keys.push(r.key);
    if (!data || data.length < 1000) break;
  }
  const todo: Json[] = [];
  for (let i = 0; i < keys.length; i += 200) {
    const { data } = await db.from("bd_settings").select("key,value").in("key", keys.slice(i, i + 200));
    for (const r of data || []) if (r.value && r.value.parts > 0 && r.value.store !== "s" && !r.value.removedAt) todo.push({ key: r.key, name: r.key.slice(8), meta: r.value });
  }
  const moved: string[] = [], failed: Json[] = [];
  for (const f of todo) {
    if (Date.now() - t0 > budgetMs) break;
    try {
      const partKeys = Array.from({ length: f.meta.parts }, (_, i) => "idesk_m_" + f.name + "_" + i);
      for (let i = 0; i < f.meta.parts; i += 6) {
        await Promise.all(partKeys.slice(i, i + 6).map(async (k, j) => {
          const p = await readKey(db, k);
          if (!p || !p.b) throw new Error("part " + (i + j) + " missing in the database");
          const buf = Buffer.from(p.b, "base64");
          await putBlock(db, f.name, i + j, buf, "s");
          const back = await getBlock(db, f.name, { store: "s" }, i + j);
          if (!back || back.length !== buf.length) throw new Error("Storage copy of part " + (i + j) + " did not match");
        }));
      }
      await writeKey(db, f.key, { ...f.meta, store: "s", movedAt: nowIso() });
      for (let i = 0; i < partKeys.length; i += 100) {
        const { error } = await db.from("bd_settings").delete().in("key", partKeys.slice(i, i + 100));
        if (error) throw new Error("deleting database parts: " + error.message);
      }
      moved.push(f.name);
    } catch (e: any) { failed.push({ name: f.name, why: String(e?.message || e) }); }
  }
  return { moved, failed, left: todo.length - moved.length, ...mediaStoreInfo() };
}
/* Upload: one request for files under 4.3 MB. Larger files (long walkthrough videos) come in chunks, because Vercel caps a
   request at 4.5 MB: ?total=<bytes>&off=<byte offset>[&name=<from the first chunk>]; every chunk but the last is a whole
   number of MEDIA_PART blocks, chunks arrive in order, and the meta record is written when the last chunk lands. */
const MEDIA_MAX = 80_000_000;
export async function deskMediaPut(req: VercelRequest, res: VercelResponse, db: Db) {
  const q = (req.query || {}) as Json;
  const tok = String(q.t || "");
  if (!tok || createHash("sha256").update(tok).digest("hex") !== DESK_TASK_TOKEN_SHA) return res.status(401).json({ error: "Unauthorized" });
  const ext = String(q.ext || "");
  if (!MEDIA_TYPES[ext]) return res.status(200).json({ error: "ext must be mp4, png, jpg or pdf" });
  const body = await readBody(req);
  if (body.length < 1 || body.length > 4_300_000) return res.status(200).json({ error: "Each request must be under 4.3 MB" });
  const total = q.total != null ? parseInt(String(q.total), 10) : body.length;
  const off = q.off != null ? parseInt(String(q.off), 10) : 0;
  if (!(total >= 100 && total <= MEDIA_MAX) || !(off >= 0) || off % MEDIA_PART || off + body.length > total) return res.status(200).json({ error: "Bad total or off" });
  const last = off + body.length === total;
  if (!last && body.length % MEDIA_PART) return res.status(200).json({ error: "A chunk before the last must be a multiple of " + MEDIA_PART + " bytes" });
  let name = String(q.name || "");
  if (off === 0) name = createHash("sha256").update(tok + Date.now() + Math.random() + total).digest("hex").slice(0, 24) + "." + ext;
  else if (!new RegExp("^[a-f0-9]{24}\\." + ext + "$").test(name)) return res.status(200).json({ error: "name from the first chunk is needed" });
  const first = off / MEDIA_PART, n = Math.ceil(body.length / MEDIA_PART);
  /* every chunk of one file goes to the same place: a later chunk follows where block 0 went */
  const where: "s" | "db" = off === 0 ? newFileStore() : ((await readKey(db, "idesk_m_" + name + "_0")) ? "db" : "s");
  await Promise.all(Array.from({ length: n }, (_, i) => putBlock(db, name, first + i, body.subarray(i * MEDIA_PART, (i + 1) * MEDIA_PART), where)));
  if (!last) return res.status(200).json({ ok: true, name, next: off + body.length });
  const parts = Math.ceil(total / MEDIA_PART);
  await writeKey(db, "idesk_m_" + name, { type: MEDIA_TYPES[ext], size: total, parts, ...(where === "s" ? { store: "s" } : {}), at: nowIso(), lead: String(q.lead || "").replace(/\D/g, "").slice(0, 20), title: clip(q.title, 160) });
  return res.status(200).json({ ok: true, name, url: "https://seoseason.com/m/" + name, bytes: total, parts });
}
/* Vercel also caps a response at 4.5 MB, so a large file is only ever sent in byte ranges of up to MEDIA_SLICE (video
   players ask for ranges anyway). A plain request for a large file gets a small page instead: a player, or with ?dl=1 a
   page that fetches the ranges and saves the whole file. */
const MEDIA_SLICE = 3_500_000;
function mediaPage(n: string, meta: Json, dl: boolean): string {
  const t = String(meta.title || "Indi IT Solutions").replace(/[<>&"]/g, "");
  const fname = String(meta.title || "indi-it-file").replace(/\([^)]*\)/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "indi-it-file";
  const ext = n.split(".").pop();
  const head = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>' + t + '</title><meta property="og:title" content="' + t + '"><style>body{margin:0;background:#0f172a;color:#e2e8f0;font:16px/1.5 system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:100vh;gap:14px;padding:16px;box-sizing:border-box}video{width:100%;max-width:1100px;border-radius:12px;background:#000}a,button{color:#fff;background:#4f46e5;border:0;border-radius:10px;padding:10px 18px;font:inherit;text-decoration:none;cursor:pointer}h1{font-size:18px;font-weight:600;margin:0;text-align:center}</style></head><body>';
  if (!dl) return head + '<h1>' + t + '</h1><video src="/m/' + n + '" controls playsinline preload="metadata"></video><a href="/m/' + n + '?dl=1">Download</a></body></html>';
  return head + '<h1>' + t + '</h1><p id="s">Preparing your download...</p><script>(async()=>{const u="/m/' + n + '",s=document.getElementById("s");try{let a=0,tot=0,bufs=[];do{const r=await fetch(u,{cache:"no-store",headers:{Range:"bytes="+a+"-"}});if(r.status!==206&&r.status!==200||/html/.test(r.headers.get("Content-Type")||""))throw 0;const b=await r.arrayBuffer();bufs.push(b);const cr=r.headers.get("Content-Range")||"";tot=r.status===200?b.byteLength:parseInt(cr.split("/")[1],10);a+=b.byteLength;s.textContent="Downloading "+Math.round(100*a/tot)+"%"}while(a<tot);const url=URL.createObjectURL(new Blob(bufs,{type:"' + MEDIA_TYPES[ext as string] + '"}));const l=document.createElement("a");l.href=url;l.download="' + fname + '.' + ext + '";document.body.appendChild(l);l.click();s.textContent="Done. Check your downloads."}catch(e){s.textContent="The download did not finish. Please try again."}})()</script></body></html>';
}
export async function deskMediaGet(req: VercelRequest, res: VercelResponse, db: Db) {
  const n = String((req.query as any)?.n || "");
  const m = n.match(/^([a-f0-9]{24})\.(mp4|png|jpg|pdf)$/);
  if (!m) return res.status(404).send("Not found");
  const meta = await readKey(db, "idesk_m_" + n);
  if (!meta || !meta.parts) return res.status(404).send("Not found");
  const size = Number(meta.size) || 0;
  const readRange = (a: number, b: number) => readMediaRange(db, n, meta, a, b);
  res.setHeader("Accept-Ranges", "bytes");
  res.setHeader("X-Robots-Tag", "noindex, nofollow");
  const dl = !!(req.query as any)?.dl;
  const range = String(req.headers.range || "");
  const rm = range.match(/^bytes=(\d*)-(\d*)$/);
  if (rm && (rm[1] || rm[2])) {
    let a = rm[1] ? parseInt(rm[1], 10) : size - parseInt(rm[2], 10);
    let b = rm[1] && rm[2] ? parseInt(rm[2], 10) : size - 1;
    a = Math.max(0, a); b = Math.min(size - 1, b, a + MEDIA_SLICE - 1);
    if (a > b) { res.setHeader("Content-Range", "bytes */" + size); return res.status(416).end(); }
    const body = await readRange(a, b);
    if (!body) return res.status(404).send("Not found");
    res.setHeader("Content-Type", MEDIA_TYPES[m[2]]);
    res.setHeader("Cache-Control", "public, max-age=86400, s-maxage=31536000, immutable");
    res.setHeader("Content-Range", "bytes " + a + "-" + b + "/" + size);
    res.setHeader("Content-Length", String(b - a + 1));
    return res.status(206).send(body);
  }
  if (size > MEDIA_SLICE) {
    /* The file's own address never answers with a page (a cache would then hand that page out for the video): a plain
       request is sent to ?p=1 (player) or ?dl=1 (download page), and those pages are never cached. */
    const view = String((req.query as any)?.p || "") === "1";
    if (!view && !dl) { res.setHeader("Cache-Control", "no-store"); res.setHeader("Location", "/m/" + n + "?p=1"); return res.status(302).end(); }
    res.setHeader("Content-Type", "text/html; charset=utf-8");
    res.setHeader("Cache-Control", "no-store");
    return res.status(200).send(mediaPage(n, meta, dl));
  }
  const body = await readRange(0, size - 1);
  if (!body) return res.status(404).send("Not found");
  res.setHeader("Content-Type", MEDIA_TYPES[m[2]]);
  res.setHeader("Cache-Control", "public, max-age=86400, s-maxage=31536000, immutable");
  if (dl) {
    const base = String(meta.title || "indi-it-file").replace(/\([^)]*\)/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "indi-it-file";
    res.setHeader("Content-Disposition", 'attachment; filename="' + base + "." + m[2] + '"');
  }
  res.setHeader("Content-Length", String(body.length));
  return res.status(200).send(body);
}

/* The free audit standard (Manav, 17 Dec 2026: "Any audit to be sent from our company can't be so small or brief"): a
   "Free check PDF" of ours under AUDIT_MIN_PAGES pages is refused, so a thin check can never reach a lead's card. */
const AUDIT_MIN_PAGES = 8;
async function ourPdfPages(db: Db, url: string): Promise<number | null> {
  const m = String(url).match(/^https:\/\/(?:www\.)?seoseason\.com\/m\/([a-f0-9]{24}\.pdf)$/);
  if (!m) return null;
  const meta = await readKey(db, "idesk_m_" + m[1]); if (!meta || !meta.parts) return null;
  const whole = await readMediaRange(db, m[1], meta, 0, (Number(meta.size) || 1) - 1); if (!whole) return null;
  const txt = whole.toString("latin1");
  const counts = [...txt.matchAll(/\/Type\s*\/Pages\b[^]*?\/Count\s+(\d+)/g)].map((x) => parseInt(x[1], 10));
  return counts.length ? Math.max(...counts) : (txt.match(/\/Type\s*\/Page\b(?!s)/g) || []).length;
}
/* Invoices (17 Dec 2026). The company's payment details live in idesk_paycfg (set with the task token, never in code);
   numbers count up in idesk_invno. A PDF is stored like any desk media and put first on the lead's material. */
async function storeMediaBuf(db: Db, buf: Buffer, ext: string, title: string, leadId: string): Promise<string> {
  const name = createHash("sha256").update(title + Date.now() + Math.random()).digest("hex").slice(0, 24) + "." + ext;
  const parts = Math.ceil(buf.length / MEDIA_PART);
  const where = newFileStore();
  await Promise.all(Array.from({ length: parts }, (_, i) => putBlock(db, name, i, buf.subarray(i * MEDIA_PART, (i + 1) * MEDIA_PART), where)));
  await writeKey(db, "idesk_m_" + name, { type: MEDIA_TYPES[ext], size: buf.length, parts, ...(where === "s" ? { store: "s" } : {}), at: nowIso(), lead: leadId, title: clip(title, 160) });
  return "https://seoseason.com/m/" + name;
}
function payLine(cfg: Json): string {
  if (cfg.card && cfg.ach) return "You can pay by card from the link on the invoice, or by bank transfer from your US bank.";
  if (cfg.card) return "You can pay by card from the link on the invoice, it takes a minute.";
  if (cfg.ach) return "You can pay by bank transfer from your US bank, the details are on the invoice.";
  if (cfg.wire) return "Please send it by international wire in US dollars, the details are on the invoice.";
  return "";
}
async function makeInvoiceDoc(db: Db, lead: Json, inv: Json, cfg: Json, receipt: boolean): Promise<string> {
  const buf = invoicePdf(inv, cfg);
  const title = (receipt ? "Receipt " : "Invoice ") + inv.no + " for " + inv.bill.business + ": " + "$" + inv.amount;
  const url = await storeMediaBuf(db, buf, "pdf", title, lead.id);
  const first = String(lead.name || inv.bill.person || "").split(" ")[0] || "there";
  const msg = receipt
    ? "Payment received, thank you " + first + "! Here's your receipt (" + inv.no + "). We're starting now and you'll get an update every working day until it's done."
    : "Hi " + first + ", here's your invoice " + inv.no + " for $" + inv.amount + ", with the full scope on page 2. " + payLine(cfg) + " As soon as it arrives we start, and your site is updated within 5 days.";
  const docs: Json[] = Array.isArray(lead.docs) ? lead.docs : [];
  docs.unshift({ title, url, at: nowIso(), when: receipt ? "Send as soon as the payment shows in our account" : "Send right after they say yes, with the scope on page 2", msg });
  lead.docs = docs.slice(0, 40);
  return url;
}
export async function deskTaskGet(req: VercelRequest, res: VercelResponse, db: Db) {
  const q = (req.query || {}) as Json;
  const tok = String(q.t || "");
  if (!tok || createHash("sha256").update(tok).digest("hex") !== DESK_TASK_TOKEN_SHA) return res.status(401).json({ error: "Unauthorized" });
  const action = String(q.action || "");
  if (action === "fd_pull" || action === "fd_push") return fdTask(action, q, db, res);
  if (action === "wv_pull" || action === "wv_part" || action === "wv_push") return wvTask(action, q, db, res);

  /* Facts about a lead's website for their personal video and pages: read here (the server can reach
     any site), plus a desktop screenshot from Google PageSpeed when its key is set. */
  /* The real Google results page behind a desk_serp answer (its rawHtml), passed through because cloud sessions cannot
     reach serpapi.com; the maker renders it with Playwright for an honest screenshot of what Google showed. */
  /* Payment details for invoices, set by the desk owner's tasks with the task token (never stored in code) */
  if (action === "desk_paycfg") {
    let cfg: Json;
    try { cfg = JSON.parse(Buffer.from(String(q.d || ""), "base64url").toString("utf8")); } catch { return res.status(200).json({ error: "d must be base64url JSON" }); }
    const keep: Json = {};
    if (cfg.from) keep.from = { name: clip(cfg.from.name, 80), lines: (cfg.from.lines || []).slice(0, 3).map((x: any) => clip(x, 120)), web: clip(cfg.from.web, 80), email: clip(cfg.from.email, 120) };
    if (cfg.card && /^https:\/\//.test(String(cfg.card))) keep.card = clip(cfg.card, 300);
    if (cfg.ach) keep.ach = cfg.ach; if (cfg.wire) keep.wire = cfg.wire;
    if (q.merge) Object.assign(keep, { ...((await readKey(db, "idesk_paycfg")) || {}), ...keep });
    await writeKey(db, "idesk_paycfg", keep);
    return res.status(200).json({ ok: true, has: { card: !!keep.card, ach: !!keep.ach, wire: !!keep.wire, email: !!keep.from?.email } });
  }
  /* Read-only report of every lead with its full chat, log, stages and material, plus the team's daily activity:
     for Manav's status reports. No worker beat, no sweep, no write of any kind. */
  if (action === "desk_report") {
    const leads = await allLeads(db);
    const days = Math.max(1, Math.min(31, Number(q.days || 14) || 14));
    const { data } = await db.from("bd_settings").select("key,value").like("key", ACT_PREFIX + "%").limit(1000);
    const cutoff = new Date(Date.now() - days * 86400000).toISOString().slice(0, 10).replace(/-/g, "");
    const activity = (data || []).filter((r: any) => String(r.key).slice(ACT_PREFIX.length, ACT_PREFIX.length + 8) >= cutoff).map((r: any) => ({ key: r.key, ...r.value }));
    const m0 = (await readKey(db, META_KEY)) || {};
    /* Edition memory for the leadership report (Manav, 27 Dec 2026: fresh every day, system explainers only on demand) */
    const leader = { editions: Array.isArray(m0.leaderEditions) ? m0.leaderEditions : [], asks: (Array.isArray(m0.leaderAsks) ? m0.leaderAsks : []).filter((a: Json) => a.status === "open") };
    return res.status(200).json({ at: nowIso(), leads: leads.map((l) => ({ ...l, needs: needsFor(l), revive: reviveFor(l) })), activity, beats: (await readKey(db, BEATS_KEY)) || {}, leader });
  }
  if (action === "desk_serp_html") {
    const u = String(q.u || "");
    if (!/^https:\/\/serpapi\.com\/searches\/[A-Za-z0-9_\/.-]+\.html$/.test(u)) return res.status(200).json({ error: "u must be a serpapi.com raw_html_file link from desk_serp" });
    const r = await fetch(u, { signal: AbortSignal.timeout(20000) });
    if (!r.ok) return res.status(200).json({ error: "serpapi answered " + r.status });
    res.setHeader("Content-Type", "text/html; charset=utf-8");
    return res.status(200).send((await r.text()).slice(0, 4_000_000));
  }
  if (action === "desk_site_facts") {
    let u = String(q.url || "").trim();
    if (!/^https?:\/\//.test(u)) u = "https://" + u;
    let html = "", finalUrl = u, status = 0;
    try { const r = await fetch(u, { redirect: "follow", headers: { "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36" }, signal: AbortSignal.timeout(15000) }); status = r.status; finalUrl = r.url || u; html = (await r.text()).slice(0, 1_500_000); }
    catch (e: any) { return res.status(200).json({ error: "Could not open the site: " + (e?.message || "error") }); }
    const strip = (x: string) => x.replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#039;|&#39;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, " ").trim();
    const all = (re: RegExp) => [...html.matchAll(re)].map((m) => strip(m[1] || "")).filter(Boolean);
    const meta = (name: string) => (html.match(new RegExp('<meta[^>]+(?:name|property)=["\']' + name + '["\'][^>]*content=["\']([^"\']*)', "i")) || html.match(new RegExp('<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:name|property)=["\']' + name + '["\']', "i")) || [])[1] || "";
    const ldTypes: string[] = [];
    for (const m of html.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) { try { const j = JSON.parse(m[1]); const walk = (x: any) => { if (!x || typeof x !== "object") return; if (Array.isArray(x)) return x.forEach(walk); if (x["@type"]) ([] as any[]).concat(x["@type"]).forEach((t: any) => ldTypes.push(String(t))); if (x["@graph"]) walk(x["@graph"]); }; walk(j); } catch { ldTypes.push("unreadable"); } }
    const imgs = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
    const noAlt = imgs.filter((t) => !/\balt=["\'][^"\']+["\']/i.test(t)).length;
    const text = strip(html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " "));
    const out: Json = {
      ok: true, url: finalUrl, status, title: strip((html.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || ""),
      description: meta("description"), h1: all(/<h1[^>]*>([\s\S]*?)<\/h1>/gi).slice(0, 3), h2: all(/<h2[^>]*>([\s\S]*?)<\/h2>/gi).slice(0, 10),
      schema: [...new Set(ldTypes)], images: imgs.length, imagesNoAlt: noAlt, https: /^https:/.test(finalUrl),
      viewport: /<meta[^>]+name=["\']viewport/i.test(html), canonical: (html.match(/<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)/i) || [])[1] || "",
      phones: [...new Set(text.match(/\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}/g) || [])].slice(0, 3),
      words: text.split(" ").length, sample: text.slice(0, 1200),
    };
    if (q.shot && process.env.PAGESPEED_API_KEY) {
      try {
        const ps = await fetch("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?strategy=desktop&category=performance&url=" + encodeURIComponent(finalUrl) + "&key=" + process.env.PAGESPEED_API_KEY, { signal: AbortSignal.timeout(45000) });
        const pj: any = await ps.json();
        const shot = pj?.lighthouseResult?.audits?.["final-screenshot"]?.details?.data || "";
        if (shot) out.screenshot = shot;
        const perf = pj?.lighthouseResult?.categories?.performance?.score;
        if (typeof perf === "number") out.speedDesktop = Math.round(perf * 100);
      } catch { /* no screenshot */ }
    }
    return res.status(200).json(out);
  }

  if (action === "desk_issue_code") {
    const r0 = await issueCode(db, String(q.email || ""), 1);
    return res.status(200).json(r0.ok ? { ok: true, code: r0.code, hours: 1 } : { error: r0.error });
  }

  if (action === "desk_nudge") { await beat(db, "maker"); return res.status(200).json({ ok: true, ...(await deskNudge(db)) }); }

  if (action === "desk_pull") {
    /* Two callers only: the cloud maker always adds by=maker; the WhatsApp coach (whose saved instructions need Manav's laptop
       to change) calls without it, so an untagged pull is the coach */
    await beat(db, q.by === "maker" ? "maker" : "coach");
    const leads = await allLeads(db);
    await leadJobsSweep(db, leads);
    return res.status(200).json({
      at: nowIso(),
      leads: leads.map((l) => ({ id: l.id, name: l.name, biz: l.biz, place: l.place, lang: l.lang, site: l.site, stage: l.stage, stageBy: l.stageBy, noCall: l.noCall ? "No calls (" + l.noCall.why + "): message only, never suggest or plan a call" : undefined, decided: byPerson(l) && (l.stage === "lost" || l.stage === "won") ? "A person set this stage: it stays until a person changes it" : undefined, owner: l.owner, followAt: l.followAt, lastUsAt: l.lastUsAt, lastLeadAt: l.lastLeadAt, aiAt: l.ai?.at, notes: (l.notes || []).slice(0, 3).map((n: any) => n.text), chatSaved: (l.chat || []).length, chatLast: (l.chat || []).slice(-1)[0] || null, docs: (l.docs || []).map((d: any) => ({ title: d.title, url: d.url, at: d.at || "", when: d.when || "", msg: d.msg || "", en: d.en || "", msgEn: d.msgEn || "" })), picks: (l.picks || []).map((x: any) => x.u), sent: (l.sent || []).map((x: any) => ({ u: x.u, t: x.t, at: x.at, via: x.via })), needs: needsFor(l), revive: reviveFor(l), terms: l.terms || null, termsLog: (l.termsLog || []).slice(0, 3), chatNew: (l.chat || []).filter((m: any) => (Date.parse(m.at || "") || 0) > (Date.parse((l.terms || {}).seenTo || "") || 0)).slice(-40).map((m: any) => ({ f: m.f, t: m.t, en: m.e || m.en || "", at: m.at || "", w: m.w || "" })), chatTail: (l.chat || []).slice(-12).map((m: any) => ({ f: m.f, t: clip(m.t, 600), at: m.at || "" })), ourStatus: l.ourStatus || "", readAt: l.readAt || "", asks: (l.asks || []).filter((a: any) => (a.status === "open" || isStale(a)) && a.k !== "help").map((a: any) => ({ id: a.id, k: a.k, attempt: a.attempt || 0, what: a.what, by: a.by, at: a.at })), helps: (l.asks || []).filter((a: any) => (a.status === "open" || isStale(a)) && a.k === "help").map((a: any) => ({ id: a.id, attempt: a.attempt || 0, what: a.what, by: a.by, at: a.at })) })),
      lib: libList(await readKey(db, META_KEY)),
    });
  }

  if (action === "desk_push") {
    let data: Json;
    try { data = JSON.parse(Buffer.from(String(q.d || ""), "base64url").toString("utf8")); }
    catch { return res.status(200).json({ error: "d must be base64url JSON" }); }
    const saved: string[] = [];
    let newReport = false;
    const termEvents: Json[] = []; const priceAsks: { l: Json; what: string }[] = [];
    const events: { l: Json; missed: boolean }[] = []; const readyAsks: { l: Json; a: Json }[] = []; const readyDocs: { l: Json; d: Json[] }[] = [];
    let pushLib: Json[] | null = null;
    const rejected: Json[] = [];
    for (const raw of (Array.isArray(data.leads) ? data.leads : []).slice(0, 12)) {
      for (const key of ["addDocs", "docs"]) if (raw && Array.isArray(raw[key])) {
        const keep: Json[] = [];
        for (const d of raw[key]) {
          if (d && /^free check pdf/i.test(String(d.title || ""))) {
            const n = await ourPdfPages(db, String(d.url || ""));
            if (n !== null && n < AUDIT_MIN_PAGES) { rejected.push({ lead: String(raw.id || "").slice(-4), title: clip(d.title, 100), pages: n, why: "A free audit must be at least " + AUDIT_MIN_PAGES + " pages: follow the audit standard in tools/desk/README.md" }); continue; }
          }
          keep.push(d);
        }
        raw[key] = keep;
      }
      const id = digits(raw.id || raw.phone);
      if (id.length < 8) continue;
      const lead: Json = (await readKey(db, LEAD_PREFIX + id)) || { id, phone: id, createdAt: nowIso(), src: "ad", notes: [], log: [], stage: "new", stageAt: nowIso(), stageBy: "coach" };
      for (const f of ["name", "biz", "place", "lang", "niche", "site"]) if (raw[f]) lead[f] = clip(raw[f], 200);
      if (raw.lastLeadAt) lead.lastLeadAt = clip(raw.lastLeadAt, 40);
      if (raw.firstAt) lead.firstAt = clip(raw.firstAt, 40);
      if (raw.firstExact !== undefined) lead.firstExact = !!raw.firstExact;
      /* What WhatsApp shows about them: last seen (only if their privacy allows), and our last message's ticks */
      if (raw.seenText !== undefined) { lead.seenText = clip(raw.seenText, 80); lead.seenAt = raw.seenAt ? clip(raw.seenAt, 40) : null; lead.seenRead = nowIso(); }
      if (raw.ourStatus) { lead.ourStatus = ["sent", "delivered", "read"].includes(raw.ourStatus) ? raw.ourStatus : ""; lead.ourStatusAt = nowIso(); if (raw.readAt) lead.readAt = clip(raw.readAt, 40); }
      if (raw.tz && /^[A-Za-z_]+\/[A-Za-z_]+$/.test(String(raw.tz))) lead.tz = clip(raw.tz, 40);
      if (raw.lastUsAt) lead.lastUsAt = clip(raw.lastUsAt, 40);
      const missedNow = raw.missedCall === true && !lead.noCall;
      if ((raw.waiting === "us" && lead.waiting !== "us") || (missedNow && !lead.missedCall)) events.push({ l: lead, missed: missedNow });
      if (raw.waiting === "us" || raw.waiting === "lead") lead.waiting = raw.waiting;
      if (raw.missedCall !== undefined) lead.missedCall = missedNow;
      if (Array.isArray(raw.clear)) for (const k of raw.clear) if (["lastUsAt", "followAt", "readAt", "ourStatus", "prev", "waiting"].includes(k)) delete lead[k];
      if (raw.log) pushLog(lead, "coach", clip(raw.log, 240));
      if (raw.followAt && (raw.seed || !lead.followAt || lead.stageBy === "coach")) lead.followAt = clip(raw.followAt, 40);
      /* Terms read from the chat by the maker: seenTo = the newest message considered; change = what changed ("" = nothing new) */
      if (raw.terms && typeof raw.terms === "object") {
        const t = raw.terms, prev: Json = lead.terms || {};
        const seenTo = t.seenTo && !isNaN(Date.parse(t.seenTo)) ? clip(t.seenTo, 40) : nowIso();
        const change = clip(t.change, 400).replace(/[\u2013\u2014]/g, ",");
        const fields = { scope: clip(t.scope, 600), budget: clip(t.budget, 200), timeline: clip(t.timeline, 300), asks: (Array.isArray(t.asks) ? t.asks : []).slice(0, 8).map((x: any) => clip(x, 240)).filter(Boolean), quote: clip(t.quote, 300), priceAsk: clip(t.priceAsk, 300) };
        /* Something they asked for beyond the $350 foundation needs Manav's price: shown on the card, and Manav is told once */
        if (fields.priceAsk && fields.priceAsk !== prev.priceAsk) priceAsks.push({ l: lead, what: fields.priceAsk });
        if (change) {
          if (prev.ver) lead.termsLog = [prev, ...(lead.termsLog || [])].slice(0, 6);
          lead.terms = { ...fields, change, seenTo, at: nowIso(), ver: (Number(prev.ver) || 0) + 1 };
          pushLog(lead, "maker", "New terms from the chat: " + change);
          termEvents.push(lead);
        } else lead.terms = { ...prev, ...(prev.ver ? {} : fields), seenTo };
      }
      if (raw.ai && typeof raw.ai === "object") {
        const a = raw.ai;
        lead.ai = {
          at: nowIso(), why: clip(a.why, 900), next: clip(a.next, 500), msg: clip(a.msg, 1500), msgEn: clip(a.msgEn, 1500),
          coach: clip(a.coach, 600), win: clip(a.win, 600), wants: clip(a.wants, 300), doubt: clip(a.doubt, 300), steps: (Array.isArray(a.steps) ? a.steps : []).slice(0, 8).map((s: any) => clip(s, 300)),
          research: (Array.isArray(a.research) ? a.research : []).slice(0, 6).map((s: any) => clip(s, 500)),
        };
        if (a.prob !== undefined) { lead.prob = Math.max(0, Math.min(100, Number(a.prob) || 0)); lead.band = clip(a.band, 10); }
        if (a.stage) applyAiStage(lead, String(a.stage), !!raw.correct);
      }
      /* addDocs puts new items first (or last, with end: true) and keeps the existing ones (same link replaced) */
      if (Array.isArray(raw.addDocs)) { const had = new Set(((lead.docs || []) as any[]).map((d: any) => d.url)); const fresh = raw.addDocs.filter((d: any) => d && d.title && /^https:\/\//.test(String(d.url || "")) && !had.has(String(d.url))); if (fresh.length) readyDocs.push({ l: lead, d: fresh }); }
      if (Array.isArray(raw.addDocs)) { const all = raw.addDocs.slice(0, 6).map((d: any) => ({ title: clip(d.title, 140), when: clip(d.when, 300), url: /^https:\/\//.test(String(d.url || "")) ? clip(d.url, 400) : "", msg: clip(d.msg, 400), en: clip(d.en, 400), msgEn: clip(d.msgEn, 400), at: nowIso(), end: !!d.end })).filter((d: any) => d.title && d.url); const strip = (d: any) => { const { end, ...rest } = d; return rest; }; const front = all.filter((d: any) => !d.end).map(strip), back = all.filter((d: any) => d.end).map(strip); lead.docs = [...front, ...((lead.docs || []) as any[]).filter((d: any) => !all.some((x: any) => x.url === d.url)), ...back].slice(0, 20); }
      if (Array.isArray(raw.docs)) lead.docs = raw.docs.slice(0, 20).map((d: any) => ({ title: clip(d.title, 140), when: clip(d.when, 300), url: /^https:\/\//.test(String(d.url || "")) ? clip(d.url, 400) : "", msg: clip(d.msg, 400), en: clip(d.en, 400), msgEn: clip(d.msgEn, 400), at: d.at && !isNaN(Date.parse(d.at)) ? clip(d.at, 40) : nowIso() })).filter((d: any) => d.title);
      if (raw.seed && raw.stage && STAGES.includes(raw.stage)) applyAiStage(lead, String(raw.stage), true);
      if (raw.note) { lead.notes = [{ at: nowIso(), by: "coach", text: clip(raw.note, 1200) }, ...(lead.notes || [])].slice(0, 60); }
      if (Array.isArray(raw.chat)) mergeChat(lead, raw.chat);
      if (Array.isArray(raw.sent)) addSent(lead, raw.sent.slice(0, 20), "coach", "chat");
      if (Array.isArray(raw.askStart)) for (const d of raw.askStart) { const a = (lead.asks || []).find((x: Json) => x.id === d.id); if (a) jobClaim(a, String(d.run || "")); }
      if (Array.isArray(raw.askBeat)) for (const d of raw.askBeat) { const a = (lead.asks || []).find((x: Json) => x.id === d.id); if (a) jobBeat(a, String(d.run || ""), clip(d.step, 120)); }
      if (Array.isArray(raw.askDone)) for (const d of raw.askDone) { const a = (lead.asks || []).find((x: Json) => x.id === d.id); if (a && !jobFinish(a, String(d.run || ""), true)) { readyAsks.push({ l: lead, a }); a.doneAt = nowIso(); a.url = /^https:\/\//.test(String(d.url || "")) ? clip(d.url, 400) : ""; a.note = clip(d.note, a.k === "help" ? 900 : 300); } }
      if (Array.isArray(raw.askFail)) for (const d of raw.askFail) { const a = (lead.asks || []).find((x: Json) => x.id === d.id); if (a && !jobFinish(a, String(d.run || ""), false)) { a.note = clip(d.why, 300); await notify(db, (s) => s.email === a.by || isOwnerEmail(s.email), { title: "Could not make it: " + leadName(lead), body: clip(a.note, 160), url: "/sales-desk?lead=" + lead.id, tag: "ask-" + a.id, kind: "event" }); } }
      if (Array.isArray(raw.picks)) { if (!pushLib) pushLib = libList(await readKey(db, META_KEY)); lead.picks = cleanPicks(raw.picks, lead, pushLib); lead.picksAt = nowIso(); }
      quietNoCall(lead);
      lead.updatedAt = nowIso();
      await writeKey(db, LEAD_PREFIX + id, lead);
      saved.push(id.slice(-4));
    }
    /* Client-ready pages (research, plan, audit summary) shown at seoseason.com/for/<id> */
    const pages: Json[] = [];
    for (const pg of (Array.isArray(data.pages) ? data.pages : []).slice(0, 3)) {
      if (!pg || !pg.title) continue;
      const pid = /^[a-z0-9]{16,40}$/.test(String(pg.id || "")) ? String(pg.id) : createHash("sha256").update(String(Math.random()) + Date.now() + JSON.stringify(pg).slice(0, 200)).digest("hex").slice(0, 22);
      const page = {
        id: pid, lead: digits(pg.lead), title: clip(pg.title, 160), for: clip(pg.for, 160), intro: clip(pg.intro, 1500), lang: pg.lang === "ES" ? "ES" : "EN",
        sections: (Array.isArray(pg.sections) ? pg.sections : []).slice(0, 12).map((x: any) => ({
          h: clip(x.h, 160), p: clip(x.p, 2000), items: (Array.isArray(x.items) ? x.items : []).slice(0, 12).map((i: any) => clip(i, 400)),
          img: /^https:\/\//.test(String(x.img || "")) ? clip(x.img, 400) : "", alt: clip(x.alt, 200),
        })),
        cta: clip(pg.cta, 300), at: nowIso(),
      };
      await writeKey(db, "idesk_doc_" + pid, page);
      pages.push({ id: pid, url: "https://seoseason.com/for/" + pid });
    }
    if (data.meta && typeof data.meta === "object") {
      const meta = (await readKey(db, META_KEY)) || {};
      if (data.meta.report) meta.report = data.meta.report;
      /* The daily report for leadership (Manav, 19 Dec 2026: "make it happen for my boss video as well. Daily once atleast in the morning") */
      if (data.meta.leaderReport && typeof data.meta.leaderReport === "object") {
        const r = data.meta.leaderReport, url = (u: any) => (/^https:\/\/seoseason\.com\/m\//.test(String(u || "")) ? clip(u, 300) : "");
        meta.leaderReport = { at: nowIso(), dataAt: clip(r.dataAt, 40), pdf: url(r.pdf), video: url(r.video), videoWa: url(r.videoWa), minutes: clip(r.minutes, 10), video2: url(r.video2), videoWa2: url(r.videoWa2), minutes2: clip(r.minutes2, 10), pages: Number(r.pages) || 0, summary: (Array.isArray(r.summary) ? r.summary : []).slice(0, 8).map((x: any) => clip(x, 200)), msg: clip(r.msg, 600) };
        const ed = r.edition && typeof r.edition === "object" ? r.edition : null;
        if (ed) {
          const list = (x: any, n: number, w: number) => (Array.isArray(x) ? x : []).slice(0, n).map((v: any) => clip(v, w));
          const rec = { no: Number(ed.no) || 0, date: clip(ed.date, 12), at: nowIso(), theme: clip(ed.theme, 24), segs: list(ed.segs, 24, 48), stories: list(ed.stories, 3, 12),
            insights: list(ed.insights, 8, 32), spot: url(ed.spot), asks: list(ed.asks, 12, 32), headline: clip(ed.headline, 160),
            /* what the edition brought in and put to work, so the next ones never repeat a source or a learned reply and the running tally stays true */
            mood: clip(ed.mood, 24), research: list(ed.research, 3, 300), learned: clip(ed.learned, 64), applied: Math.max(0, Number(ed.applied) || 0),
            findings: Math.max(0, Number(ed.findings) || (Array.isArray(ed.research) ? Math.min(3, ed.research.length) : 0)) };
          meta.leaderReport.edition = { no: rec.no, theme: rec.theme, segs: rec.segs, headline: rec.headline };
          meta.leaderEditions = [...(Array.isArray(meta.leaderEditions) ? meta.leaderEditions : []).filter((x: Json) => x.date !== rec.date), rec].slice(-20);
          for (const a of (Array.isArray(meta.leaderAsks) ? meta.leaderAsks : [])) if (a.status === "open" && rec.asks.includes(a.id)) { a.status = "done"; a.doneAt = nowIso(); a.edition = rec.no; a.date = rec.date; }
        }
        newReport = true;
      }
      if (Array.isArray(data.meta.res)) meta.res = data.meta.res.slice(0, 40).map((r: any) => ({ g: clip(r.g, 60), t: clip(r.t, 160), kind: clip(r.kind, 10), msg: clip(r.msg, 300), en: clip(r.en, 400), msgEn: clip(r.msgEn, 300), u: /^https:\/\//.test(String(r.u || "")) ? clip(r.u, 400) : "", w: clip(r.w, 400) }));
      /* fill in fields of a saved edition that an older build did not send (same date; only empty fields are filled) */
      if (data.meta.leaderEditionPatch && typeof data.meta.leaderEditionPatch === "object") {
        const pt = data.meta.leaderEditionPatch, recs = Array.isArray(meta.leaderEditions) ? meta.leaderEditions : [];
        const rec = recs.find((x: Json) => x.date === clip(pt.date, 12));
        if (rec) {
          if (!rec.mood && pt.mood) rec.mood = clip(pt.mood, 24);
          if (!rec.learned && pt.learned) rec.learned = clip(pt.learned, 64);
          if (!rec.applied && pt.applied) rec.applied = Math.max(0, Number(pt.applied) || 0);
          if (!rec.findings && pt.findings) rec.findings = Math.max(0, Number(pt.findings) || 0);
          if (!(rec.research || []).length && Array.isArray(pt.research)) rec.research = pt.research.slice(0, 3).map((v: any) => clip(v, 300));
          meta.leaderEditions = recs;
        }
      }
      if (Array.isArray(data.meta.scen)) {
        const byK = new Map<string, Json>((meta.scen || []).map((s: Json) => [s.id, s]));
        for (const s of data.meta.scen.slice(0, 20)) if (s && s.id) byK.set(clip(s.id, 60), { ...s, at: nowIso() });
        meta.scen = Array.from(byK.values()).slice(-80);
      }
      /* Fresh practice prompts from real chats (the scan writes 3 to 6 each run); sent as phone notifications when the desk is quiet */
      if (Array.isArray(data.meta.tips)) meta.tips = [...(Array.isArray(meta.tips) ? meta.tips : []), ...data.meta.tips.slice(0, 8).map((t: any) => ({ t: clip(t.t, 80), body: clip(t.body, 180), s: ["scn", "think", "drill", "method", "calls", "follow", "score"].includes(String(t.s)) ? String(t.s) : "scn", at: nowIso() })).filter((t: any) => t.t && t.body)].slice(-30);
      if (data.meta.scanAt) { meta.lastScanAt = clip(data.meta.scanAt, 40); meta.scans = (Number(meta.scans) || 0) + 1; }
      if (data.meta.scanNote !== undefined) meta.scanNote = clip(data.meta.scanNote, 600);
      await writeKey(db, META_KEY, meta);
      saved.push("meta");
    }
    let pushed = 0;
    try {
      for (const ev of events.slice(0, 8)) {
        const l = ev.l;
        if (l.stage === "lost" && byPerson(l) && !ev.missed) { pushed += await notify(db, forLead(l), { title: leadName(l) + " wrote again", body: "This lead is closed. Open it if they want to talk; it stays closed otherwise.", url: "/sales-desk?lead=" + l.id, tag: "lead-" + l.id, kind: "event" }); continue; }
        if (l.stage === "lost" || l.stage === "won") continue;
        if (l.noCall && !ev.missed && l.waiting !== "us") continue;
        const lastThem = ((l.chat || []) as Json[]).filter((m) => m.f === "them").slice(-1)[0];
        pushed += await notify(db, forLead(l), { title: ev.missed ? leadName(l) + " called: call back now" : leadName(l) + " wrote to us", body: ev.missed ? "Nobody called back yet. Open the desk for what to say." : (lastThem ? "\u201C" + clip(lastThem.e || lastThem.t, 110) + "\u201D " : "") + "Tap for the exact reply.", url: "/sales-desk?lead=" + l.id, tag: "lead-" + l.id, kind: "event" });
      }
      /* Material the maker just finished for a lead (Manav, 17 Dec 2026: "I got no notification when the material was ready") */
      for (const r1 of readyDocs.slice(0, 8)) {
        const l = r1.l; if (l.stage === "lost" || l.stage === "won") continue;
        const n = r1.d.length;
        pushed += await notify(db, forLead(l), { title: "Ready to send to " + leadName(l), body: (n === 1 ? clip(r1.d[0].title, 120) : n + " new items: " + clip(r1.d.map((d: any) => d.title).join("; "), 120)) + ". Tap to see it on their card.", url: "/sales-desk?lead=" + l.id, tag: "ready-" + l.id, kind: "event" });
      }
      if (newReport) pushed += await notify(db, (x) => isOwnerEmail(x.email), { title: "Leadership report ready", body: "Today's WhatsApp leads report: the PDF and the video, updated with the latest leads. Open Dashboard to send it.", url: "/sales-desk?tab=team", tag: "leader-report", kind: "event" });
      for (const pa of priceAsks.slice(0, 8)) pushed += await notify(db, (x) => isOwnerEmail(x.email), { title: "Price needed: " + leadName(pa.l), body: clip(pa.what, 120) + ". Set the price on their card; the proposal says it is quoted after a short call until then.", url: "/sales-desk?lead=" + pa.l.id, tag: "price-" + pa.l.id, kind: "event" });
      for (const l of termEvents.slice(0, 8)) {
        if (l.stage === "lost") continue;
        pushed += await notify(db, forLead(l), { title: "New terms from " + leadName(l), body: clip((l.terms || {}).change, 120) + ". The proposal, video and plan are being remade to match.", url: "/sales-desk?lead=" + l.id, tag: "terms-" + l.id, kind: "event" });
      }
      for (const r0 of readyAsks.slice(0, 8)) pushed += await notify(db, (x) => x.email === r0.a.by, { title: (r0.a.k === "help" ? "Chat read: " : "Ready: what you asked for ") + leadName(r0.l), body: clip(r0.a.k === "help" ? (r0.a.note || r0.a.what) : r0.a.what, 140), url: "/sales-desk?lead=" + r0.l.id, tag: "ask-" + r0.a.id, kind: "event" });
    } catch { /* a failed notification never blocks saving */ }
    return res.status(200).json({ ok: true, saved, pages, pushed, rejected, at: nowIso() });
  }

  return res.status(200).json({ error: "Unknown desk task action" });
}

/* ── Public client-ready page: seoseason.com/for/<id> (random id, noindex) ── */
const esc = (v: any) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" } as any)[c]);
export async function deskDocGet(req: VercelRequest, res: VercelResponse, db: Db) {
  const id = String((req.query as Json)?.id || "");
  const page = /^[a-z0-9]{16,40}$/.test(id) ? await readKey(db, "idesk_doc_" + id) : null;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("X-Robots-Tag", "noindex, nofollow");
  res.setHeader("Cache-Control", "public, max-age=300");
  if (!page) return res.status(404).send("<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><title>Not found</title><p style='font-family:sans-serif;padding:24px'>This page is not available.</p>");
  const secs = (page.sections || []).map((x: Json) =>
    "<section>" + (x.h ? "<h2>" + esc(x.h) + "</h2>" : "") + (x.p ? x.p.split(/\n+/).map((t: string) => "<p>" + esc(t) + "</p>").join("") : "") +
    (x.items && x.items.length ? "<ul>" + x.items.map((i: string) => "<li>" + esc(i) + "</li>").join("") + "</ul>" : "") +
    (x.img ? "<img src=\"" + esc(x.img) + "\" alt=\"" + esc(x.alt) + "\" loading=lazy>" : "") + "</section>").join("");
  const date = new Date(page.at || Date.now()).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
  const html = "<!doctype html><html lang=\"" + (page.lang === "ES" ? "es" : "en") + "\"><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\"><meta name=robots content=\"noindex,nofollow\">" +
    "<title>" + esc(page.title) + "</title><meta property=\"og:title\" content=\"" + esc(page.title) + "\"><meta property=\"og:description\" content=\"" + esc((page.intro || "").slice(0, 180)) + "\">" +
    "<link rel=preconnect href=https://fonts.googleapis.com><link rel=stylesheet href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap\">" +
    "<style>:root{--ink:#111a2e;--muted:#5a6479;--line:#d9dee8;--acc:#4f46e5;--bg:#f6f8fb}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.6 Inter,system-ui,sans-serif}" +
    "header{background:#13203d;color:#fff;padding:28px 20px}header .w,main{max-width:760px;margin:0 auto}header small{color:#c9d2e6;font-weight:600;letter-spacing:.5px;text-transform:uppercase;font-size:12px}" +
    "h1{font:700 28px/1.2 'Space Grotesk',sans-serif;margin:8px 0 6px}header p{color:#c9d2e6;margin:0}main{padding:20px}section{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin:0 0 14px}" +
    "h2{font:700 19px/1.3 'Space Grotesk',sans-serif;margin:0 0 8px}p{margin:0 0 10px}ul{margin:0;padding-left:20px}li{margin:4px 0}img{max-width:100%;border-radius:10px;margin-top:10px;border:1px solid var(--line)}" +
    ".intro{font-size:17px;margin:0 0 16px}.cta{background:var(--acc);color:#fff;border-radius:16px;padding:18px 20px;font-weight:600}footer{color:var(--muted);font-size:13px;text-align:center;padding:10px 20px 40px}</style></head><body>" +
    "<header><div class=w><small>Indi IT Solutions</small><h1>" + esc(page.title) + "</h1><p>" + (page.for ? "Prepared for " + esc(page.for) + ", " : "") + esc(date) + "</p></div></header><main>" +
    (page.intro ? "<p class=intro>" + esc(page.intro) + "</p>" : "") + secs + (page.cta ? "<div class=cta>" + esc(page.cta) + "</div>" : "") +
    "</main><footer>Indi IT Solutions. Reply on WhatsApp with any question.</footer></body></html>";
  return res.status(200).send(html);
}

/* ══ Fiverr desk: Manav S (Manav, 17 Dec 2026) ══
   "a panel of video creation like we are creating now by analysing chat if I paste it from fiverr here ... generate same type
   Audit, Video and image as required or related case study with the same quality and depth ... there the brand needs to be
   Manav S not Indi IT Solutions." A separate store from the Indi IT leads. Manav pastes a buyer's Fiverr chat; the AI reads it
   (Fiverr-safe reply, what to make); he taps what to make; the cloud maker makes it branded Manav S (fd_pull / fd_push).
   Everything made is a file to upload in the Fiverr chat: no links, phone numbers, emails or payment outside Fiverr. */
const FD_PREFIX = "fdesk_b_";
const FD_CASES = "fdesk_cases";
const FD_KINDS = ["pack", "audit", "video", "image", "case"];
const FD_STAGES = ["new", "talking", "scoping", "offer", "order", "delivered", "review", "repeat", "lost"];
const fdSlug = (s: any) => String(s || "").toLowerCase().replace(/^@/, "").replace(/[^a-z0-9_.-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40);
const FD_SYSTEM = [
  "You help Manav S, a top-rated Fiverr seller (SEO, GEO and AI search, technical SEO, Search Console, Shopify and ecommerce SEO, Google Business Profile and local SEO, law firm, dental and HVAC SEO), read a buyer's Fiverr chat that he pasted, and decide the next step. Most buyers are in the US, UK and Australia. He writes himself, in first person, warm, expert, plain English (or the buyer's language: he also works in Spanish and French).",
  "FIVERR RULES (never break): the reply must never share or ask for a phone number, email, WhatsApp, Skype, Telegram or any contact outside Fiverr, never include a link to any website, never mention payment outside Fiverr, and never ask the buyer to leave Fiverr. Offers go through a Fiverr custom offer. Files (audit, video, pictures) are uploaded in the Fiverr chat. If the buyer asks to move off Fiverr, the reply keeps it on Fiverr politely. Put any such risk in risks.",
  "Never invent prices: if a price is needed and Manav has not stated one in the chat, write [price] for him to fill. Never promise rankings, positions or traffic numbers. No em dashes or en dashes. No emojis unless the buyer used them. Never state a fact you have not seen: nothing about Google updates, their site, their rankings or their competitors, since nobody has checked yet; say what you will check instead. Refer to their website as your site or by their business name, never by its web address. Keep the reply under 90 words, one question at the end.",
  "What can be made for the buyer, branded Manav S, same standard as his best work: pack (the full pack for a serious buyer with a website: the audit PDF, the walkthrough video and supporting charts, all from one round of live research), audit (a full SEO and AI search audit PDF of their site, 10 to 14 pages, with screenshots of their Google results and competitors), video (a 3 to 5 minute spoken walkthrough of their site, their Google results with competitors marked and what AI tools say), image (one picture, for example their Google results with competitors marked, or the top issues), case (a case study PDF from Manav's own verified past projects that match their industry or service). Recommend only what fits this buyer at this moment (a buyer who only asked a price question may need a short audit picture, a serious buyer with a website gets the pack). Pack, audit and video need their website.",
  "Answer ONLY with JSON, no prose around it, in this shape:",
  '{"buyer":"their Fiverr username if seen, else empty","name":"their first name if seen","biz":"their business","site":"https URL of their website if given, else empty","market":"country and city or region of their customers if known","lang":"EN, ES or FR","service":"which of Manav\'s services they need, short","stage":"new|talking|scoping|offer|order|delivered|review|repeat|lost","prob":0,"summary":"2 short sentences: what happened and where it stands","wants":"what they want, in their words","budget":"budget or price discussed, or empty","deadline":"deadline if any, or empty","doubt":"their doubt or blocker, or empty","reply":"the exact next Fiverr message from Manav","replyEn":"English meaning if the reply is not in English, else empty","next":"one line: Manav\'s next action (send the reply, make X, send a custom offer, wait)","make":[{"k":"audit|video|image|case","what":"exactly what to make for this buyer, one or two sentences","why":"one line"}],"risks":["Fiverr rule risks seen in the chat, e.g. buyer asked for WhatsApp; empty list if none"]}',
].join("\n");
async function fdAi(chat: string, b: Json | null): Promise<Json> {
  const key = process.env.ANTHROPIC_API_KEY || "";
  if (!key) throw new Error("The AI key is not set on the server.");
  const known = b ? "What the desk already knows about this buyer: " + JSON.stringify({ buyer: b.id, name: b.name, biz: b.biz, site: b.site, market: b.market, service: b.service, stage: b.stage, notes: (b.notes || []).slice(0, 5).map((n: any) => n.text), made: (b.docs || []).map((d: any) => d.title) }) : "This buyer is new on the desk.";
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST", headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model: "claude-sonnet-4-6", max_tokens: 1800, system: FD_SYSTEM, messages: [{ role: "user", content: "Now (UTC): " + new Date().toUTCString() + "\n" + known + "\n\nThe Fiverr chat, pasted by Manav (his own messages are from Manav S or manavsharma909):\n\n" + chat.slice(-24000) }] }),
    signal: AbortSignal.timeout(55000),
  });
  const j: any = await r.json();
  if (!r.ok) throw new Error(j?.error?.message || "AI read failed");
  const text = (j.content || []).map((c: any) => c.text || "").join("");
  const m = text.match(/\{[\s\S]*\}/); if (!m) throw new Error("The AI answer could not be read");
  const o = JSON.parse(m[0]);
  const nd = (s: any) => clip(s, 2000).replace(/[\u2013\u2014]/g, ",");
  return {
    buyer: fdSlug(o.buyer), name: clip(o.name, 60), biz: clip(o.biz, 160), site: /^https?:\/\//.test(String(o.site || "")) ? clip(o.site, 200) : "", market: clip(o.market, 120),
    lang: ["EN", "ES", "FR"].includes(o.lang) ? o.lang : "EN", service: clip(o.service, 120), stage: FD_STAGES.includes(o.stage) ? o.stage : "talking",
    prob: Math.max(0, Math.min(100, Number(o.prob) || 0)), summary: nd(o.summary), wants: nd(o.wants), budget: clip(o.budget, 120), deadline: clip(o.deadline, 120), doubt: nd(o.doubt),
    reply: nd(o.reply), replyEn: nd(o.replyEn), next: nd(o.next),
    make: (Array.isArray(o.make) ? o.make : []).filter((x: any) => x && FD_KINDS.includes(x.k)).slice(0, 4).map((x: any) => ({ k: x.k, what: nd(x.what), why: clip(x.why, 240) })),
    risks: (Array.isArray(o.risks) ? o.risks : []).slice(0, 4).map((x: any) => clip(x, 200)).filter(Boolean),
  };
}
/* A reply that slipped a contact detail or a link past the AI is caught here, before Manav copies it. */
function fdUnsafe(t: string): string {
  const s = String(t || "");
  if (/https?:\/\/|www\.|\.com\b|\.net\b|\.org\b|\.io\b/i.test(s)) return "It has a link or web address. Fiverr flags links in messages.";
  if (/@[a-z0-9-]+\.[a-z]/i.test(s)) return "It has an email address.";
  if (/\+?\d[\d\s().-]{8,}\d/.test(s)) return "It has a phone number.";
  if (/whats\s?app|telegram|skype|zoom|google meet|paypal|wise\b|payoneer|bank transfer|wire transfer/i.test(s)) return "It mentions an outside app or payment.";
  return "";
}
async function fdAll(db: Db): Promise<Json[]> {
  const { data, error } = await db.from("bd_settings").select("key,value").like("key", FD_PREFIX + "%").limit(1000);
  if (error) throw new Error(error.message);
  return (data || []).map((r: any) => r.value).filter(Boolean).sort((a: Json, b: Json) => (Date.parse(b.updatedAt || "") || 0) - (Date.parse(a.updatedAt || "") || 0));
}
export async function fdPost(action: string, body: Json, who: { owner: boolean; email: string }, db: Db, res: VercelResponse) {
  if (action === "fd_list") {
    const buyers = await fdAll(db); await fdSweep(db, buyers); const nowMs = Date.now();
    return res.status(200).json({ ok: true, buyers: buyers.map((b) => ({ ...b, asks: (b.asks || []).map((a: Json) => ({ ...a, view: jobView(a, "maker", nowMs) })) })), cases: ((await readKey(db, FD_CASES)) || { list: [] }).list });
  }
  if (action === "fd_check") {
    const chat = String(body.chat || "").trim();
    if (chat.length < 40) return res.status(200).json({ error: "Paste more of the Fiverr chat (at least a few messages)" });
    let id = fdSlug(body.id);
    let b: Json | null = id ? await readKey(db, FD_PREFIX + id) : null;
    const a = await fdAi(chat, b);
    if (!id) { id = a.buyer || fdSlug(a.name || a.biz) || "buyer-" + Date.now().toString(36); b = await readKey(db, FD_PREFIX + id); }
    const now = nowIso();
    const nb: Json = b || { id, createdAt: now, notes: [], docs: [], asks: [], log: [] };
    for (const f of ["name", "biz", "site", "market", "lang", "service", "budget", "deadline"]) if (a[f]) nb[f] = a[f];
    nb.stage = a.stage; nb.prob = a.prob;
    const warn = fdUnsafe(a.reply);
    nb.ai = { at: now, summary: a.summary, wants: a.wants, doubt: a.doubt, reply: a.reply, replyEn: a.replyEn, next: a.next, make: a.make, risks: a.risks, warn };
    nb.chatRaw = (String(nb.chatRaw || "").length > chat.length && !chat.includes(String(nb.chatRaw || "").slice(-200)) ? String(nb.chatRaw) + "\n\n--- pasted " + now.slice(0, 16) + " ---\n" : "") + chat;
    nb.chatRaw = String(nb.chatRaw).slice(-40000); nb.chatAt = now; nb.updatedAt = now;
    nb.log = [...(nb.log || []), { at: now, by: who.email, what: "Chat read" }].slice(-60);
    await writeKey(db, FD_PREFIX + id, nb);
    return res.status(200).json({ ok: true, buyer: nb });
  }
  if (action === "fd_save") {
    const id = fdSlug(body.id); const b = id ? await readKey(db, FD_PREFIX + id) : null;
    if (!b) return res.status(200).json({ error: "Buyer not found" });
    const p: Json = body.patch || {}; const now = nowIso();
    if (p.remove === true && !who.owner) return res.status(200).json({ error: "Only Manav can remove a buyer" });
    if (p.remove === true) {
      const cur = await readKey(db, FD_PREFIX + id);
      if (cur) await toTrash(db, "fiverr", id, FD_PREFIX + id, cur, cur.biz || cur.name || id, who.email);
      await db.from("bd_settings").delete().eq("key", FD_PREFIX + id);
      return res.status(200).json({ ok: true, removed: id, trashed: !!cur });
    }
    if (p.ask && FD_KINDS.includes(String(p.ask.k)) && String(p.ask.what || "").trim().length >= 8) {
      if (["pack", "audit", "video"].includes(p.ask.k) && !b.site && !/^https?:\/\//.test(String(p.ask.site || ""))) return res.status(200).json({ error: "A pack, audit or video needs their website. Add it first." });
      b.asks = [...(b.asks || []), { id: createHash("sha256").update(id + Date.now() + Math.random()).digest("hex").slice(0, 10), k: p.ask.k, what: clip(p.ask.what, 800), by: who.email, at: now, status: "open" }].slice(-30);
      b.log = [...(b.log || []), { at: now, by: who.email, what: "Asked for " + p.ask.k }].slice(-60);
    }
    if (p.askCancel) { const x = (b.asks || []).find((y: Json) => y.id === p.askCancel && y.status === "open"); if (x) { x.status = "cancelled"; x.doneAt = now; } }
    if (p.note) b.notes = [{ at: now, by: who.email, text: clip(p.note, 1200) }, ...(b.notes || [])].slice(0, 60);
    if (p.stage && FD_STAGES.includes(p.stage)) b.stage = p.stage;
    for (const f of ["name", "biz", "market", "service"]) if (p[f] !== undefined) b[f] = clip(p[f], 160);
    if (p.site !== undefined) b.site = /^https?:\/\//.test(String(p.site)) ? clip(p.site, 200) : "";
    if (p.sentDoc) { const d = (b.docs || []).find((x: Json) => x.url === p.sentDoc); if (d) d.sentAt = now; }
    b.updatedAt = now; await writeKey(db, FD_PREFIX + id, b);
    return res.status(200).json({ ok: true, buyer: b });
  }
  if (action === "fd_case") {
    if (!who.owner) return res.status(200).json({ error: "Only Manav can change the case study library" });
    const lib: Json = (await readKey(db, FD_CASES)) || { list: [] };
    if (body.remove) lib.list = (lib.list || []).filter((c: Json) => c.id !== body.remove);
    else {
      const c = body.case || {};
      if (!String(c.label || "").trim() || !String(c.did || "").trim()) return res.status(200).json({ error: "Give the project a label and what you did" });
      const item = { id: c.id || createHash("sha256").update(String(Date.now()) + Math.random()).digest("hex").slice(0, 8), label: clip(c.label, 120), named: !!c.named, client: clip(c.client, 120), industry: clip(c.industry, 120), market: clip(c.market, 120), service: clip(c.service, 160), period: clip(c.period, 80), did: clip(c.did, 1500), results: clip(c.results, 1500), proof: clip(c.proof, 600), at: nowIso() };
      lib.list = [item, ...(lib.list || []).filter((x: Json) => x.id !== item.id)].slice(0, 60);
    }
    await writeKey(db, FD_CASES, lib);
    return res.status(200).json({ ok: true, cases: lib.list });
  }
  return res.status(200).json({ error: "Unknown Fiverr desk action" });
}
/* The cloud maker's side: open requests (pull) and finished files (push) */
export async function fdTask(action: string, q: Json, db: Db, res: VercelResponse) {
  if (action === "fd_pull") {
    await beat(db, "maker");
    const all = await fdAll(db);
    await fdSweep(db, all);
    const claimable = (a: Json) => a.status === "open" || isStale(a);
    const open = all.filter((b) => (b.asks || []).some(claimable));
    return res.status(200).json({ ok: true, brand: "Manav S", buyers: open.map((b) => ({ id: b.id, name: b.name, biz: b.biz, site: b.site, market: b.market, lang: b.lang, service: b.service, stage: b.stage, summary: b.ai?.summary, wants: b.ai?.wants, budget: b.budget, deadline: b.deadline, notes: (b.notes || []).slice(0, 5).map((n: Json) => n.text), chatTail: String(b.chatRaw || "").slice(-5000), docs: (b.docs || []).map((d: Json) => ({ title: d.title, url: d.url, at: d.at })), asks: (b.asks || []).filter(claimable).map((a: Json) => ({ id: a.id, k: a.k, what: a.what, by: a.by, at: a.at, attempt: a.attempt || 0 })) })), cases: ((await readKey(db, FD_CASES)) || { list: [] }).list });
  }
  if (action === "fd_push") {
    let data: Json;
    try { data = JSON.parse(Buffer.from(String(q.d || ""), "base64url").toString("utf8")); } catch { return res.status(200).json({ error: "d must be base64url JSON" }); }
    const saved: string[] = [], refused: string[] = []; let pushed = 0;
    for (const raw of (Array.isArray(data.buyers) ? data.buyers : []).slice(0, 6)) {
      const id = fdSlug(raw.id); const b = id ? await readKey(db, FD_PREFIX + id) : null; if (!b) continue;
      const now = nowIso();
      if (Array.isArray(raw.addDocs)) {
        const add = raw.addDocs.slice(0, 6).filter((d: any) => d && d.title && /^https:\/\//.test(String(d.url || ""))).map((d: any) => ({ title: clip(d.title, 160), kind: clip(d.kind, 10), url: clip(d.url, 400), msg: clip(d.msg, 900).replace(/[\u2013\u2014]/g, ","), msgEn: clip(d.msgEn, 900), note: clip(d.note, 300), at: now, warn: fdUnsafe(d.msg) }));
        b.docs = [...add, ...((b.docs || []) as Json[]).filter((x: Json) => !add.some((y: Json) => y.url === x.url))].slice(0, 30);
      }
      for (const d of (Array.isArray(raw.askStart) ? raw.askStart : [])) { const a = (b.asks || []).find((x: Json) => x.id === d.id); if (a) { const why = jobClaim(a, String(d.run || "")); if (why) refused.push(a.id + ": " + why); } }
      for (const d of (Array.isArray(raw.askBeat) ? raw.askBeat : [])) { const a = (b.asks || []).find((x: Json) => x.id === d.id); if (a) { const why = jobBeat(a, String(d.run || ""), clip(d.step, 120)); if (why) refused.push(a.id + ": " + why); } }
      for (const d of (Array.isArray(raw.askDone) ? raw.askDone : [])) { const a = (b.asks || []).find((x: Json) => x.id === d.id); if (a) { const why = jobFinish(a, String(d.run || ""), true); if (why) { refused.push(a.id + ": " + why); continue; } a.url = /^https:\/\//.test(String(d.url || "")) ? clip(d.url, 400) : ""; a.note = clip(d.note, 300); pushed += await notify(db, (s) => s.email === a.by, { title: "Fiverr: ready for " + (b.name || b.id), body: clip(a.what, 140), url: "/sales-desk?fiverr=" + b.id, tag: "fd-" + a.id, kind: "event" }); } }
      for (const d of (Array.isArray(raw.askFail) ? raw.askFail : [])) { const a = (b.asks || []).find((x: Json) => x.id === d.id); if (a) { const why = jobFinish(a, String(d.run || ""), false); if (why) { refused.push(a.id + ": " + why); continue; } a.note = clip(d.why, 300); a.why = a.note; pushed += await notify(db, (s) => s.email === a.by || isOwnerEmail(s.email), { title: "Fiverr: could not make it for " + (b.name || b.id), body: clip(a.note, 160), url: "/sales-desk?fiverr=" + b.id, tag: "fd-" + a.id, kind: "event" }); } }
      b.updatedAt = now; await writeKey(db, FD_PREFIX + id, b); saved.push(id);
    }
    return res.status(200).json({ ok: true, saved, refused, notified: pushed });
  }
  return res.status(200).json({ error: "Unknown action" });
}

/* ── Work videos (Manav, 17 Dec 2026): "a panel to create such videos by having information about what I have done ... a
   walkthrough of the work done. I can provide you reports, spreadsheets or any media, multiple files; you read them, understand
   them and then create the video." Anyone on the desk opens a job, uploads the files (kept private here, never at /m/), says who
   the video is for and what it must prove, and taps Make. The cloud maker pulls open jobs (wv_pull), downloads the files with the
   task token (wv_file), builds the video by the standard in tools/desk/README.md and attaches it (wv_push). ── */
const WV_JOB = "wvjob_";
const WV_FILE = "wvfile_";
const WV_PART = 700_000;                 // stored part size (same as lead media)
const WV_CHUNK = 2_800_000;               // raw bytes per upload request (base64 in JSON stays under Vercel's 4.5 MB)
const WV_FILE_MAX = 60_000_000, WV_JOB_MAX = 200_000_000, WV_FILES_MAX = 30;
const WV_BRANDS = ["Manav S", "Indi IT Solutions", "Business Santa"];
const WV_FOR = ["client", "prospect", "team"];
const WV_EXT: Record<string, string> = { pdf: "application/pdf", xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", xls: "application/vnd.ms-excel", csv: "text/csv", tsv: "text/tab-separated-values", docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document", pptx: "application/vnd.openxmlformats-officedocument.presentationml.presentation", txt: "text/plain", md: "text/markdown", json: "application/json", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", gif: "image/gif", mp4: "video/mp4", mov: "video/quicktime", webm: "video/webm", mp3: "audio/mpeg", m4a: "audio/mp4", wav: "audio/wav", zip: "application/zip" };
async function wvAll(db: Db): Promise<Json[]> {
  const { data, error } = await db.from("bd_settings").select("key,value").like("key", WV_JOB + "%").limit(500);
  if (error) throw new Error(error.message);
  return (data || []).map((r: any) => r.value).filter(Boolean).sort((a: Json, b: Json) => (Date.parse(b.updatedAt || "") || 0) - (Date.parse(a.updatedAt || "") || 0));
}
async function wvDropFile(db: Db, name: string) {
  const meta = await readKey(db, WV_FILE + name);
  const n = meta?.parts || 0;
  const keys = [WV_FILE + name, ...Array.from({ length: n }, (_, i) => WV_FILE + name + "_" + i)];
  for (let i = 0; i < keys.length; i += 50) await db.from("bd_settings").delete().in("key", keys.slice(i, i + 50));
}
export async function wvPost(action: string, body: Json, who: { owner: boolean; email: string }, db: Db, res: VercelResponse) {
  const now = nowIso();
  if (action === "wv_list") {
    const jobs = await wvAll(db); await wvSweep(db, jobs); const nowMs = Date.now();
    return res.status(200).json({ ok: true, jobs: jobs.map((j) => ({ ...j, view: jobView(j, "maker", nowMs) })), brands: WV_BRANDS });
  }
  const id = String(body.id || "").replace(/[^a-f0-9]/g, "").slice(0, 12);
  if (action === "wv_new") {
    const nid = createHash("sha256").update(who.email + Date.now() + Math.random()).digest("hex").slice(0, 12);
    const job = { id: nid, title: clip(body.title, 140) || "Work walkthrough", brand: WV_BRANDS.includes(body.brand) ? body.brand : "Indi IT Solutions", for: WV_FOR.includes(body.for) ? body.for : "client", client: "", period: "", lang: "EN", length: "3", goal: "", notes: "", files: [], status: "draft", by: who.email, at: now, updatedAt: now, log: [{ at: now, by: who.email, what: "Started" }] };
    await writeKey(db, WV_JOB + nid, job);
    return res.status(200).json({ ok: true, job });
  }
  const job = id ? await readKey(db, WV_JOB + id) : null;
  if (!job) return res.status(200).json({ error: "Video job not found" });
  const mine = who.owner || job.by === who.email;
  if (action === "wv_put") {
    if (!["draft", "failed", "done"].includes(job.status)) return res.status(200).json({ error: "Files can be added before you tap Make" });
    const fname = clip(String(body.fname || "file").replace(/[\\/:*?"<>|]+/g, "-"), 120);
    const ext = (fname.split(".").pop() || "").toLowerCase();
    if (!WV_EXT[ext]) return res.status(200).json({ error: "This file type is not taken: " + ext + ". Use PDF, Excel, CSV, Word, PowerPoint, pictures, video, audio, text or ZIP." });
    const total = parseInt(String(body.total || 0), 10), off = parseInt(String(body.off || 0), 10);
    const buf = Buffer.from(String(body.b64 || ""), "base64");
    if (!(total > 0 && total <= WV_FILE_MAX)) return res.status(200).json({ error: "Each file can be up to 60 MB" });
    if (off === 0) {
      if ((job.files || []).length >= WV_FILES_MAX) return res.status(200).json({ error: "Up to 30 files per video" });
      const used = (job.files || []).reduce((s: number, f: Json) => s + (f.size || 0), 0);
      if (used + total > WV_JOB_MAX) return res.status(200).json({ error: "Up to 200 MB of files per video" });
    }
    if (!buf.length || off % WV_PART || off + buf.length > total || (off + buf.length < total && buf.length % WV_PART)) return res.status(200).json({ error: "Upload chunk out of order, please try again" });
    let name = String(body.name || "");
    if (off === 0) name = createHash("sha256").update(id + fname + Date.now() + Math.random()).digest("hex").slice(0, 24) + "." + ext;
    else if (!/^[a-f0-9]{24}\.[a-z0-9]+$/.test(name)) return res.status(200).json({ error: "Upload name missing" });
    const first = off / WV_PART;
    for (let i = 0; i * WV_PART < buf.length; i++) await writeKey(db, WV_FILE + name + "_" + (first + i), { b: buf.subarray(i * WV_PART, (i + 1) * WV_PART).toString("base64") });
    if (off + buf.length < total) return res.status(200).json({ ok: true, name, next: off + buf.length });
    await writeKey(db, WV_FILE + name, { job: id, fname, type: WV_EXT[ext], size: total, parts: Math.ceil(total / WV_PART), at: now, by: who.email });
    const fresh = (await readKey(db, WV_JOB + id)) || job;
    fresh.files = [...(fresh.files || []), { name, fname, size: total, type: WV_EXT[ext], note: clip(body.note, 300), by: who.email, at: now }];
    fresh.updatedAt = now; await writeKey(db, WV_JOB + id, fresh);
    return res.status(200).json({ ok: true, job: fresh });
  }
  if (action === "wv_save") {
    const p: Json = body.patch || {};
    if (p.remove === true) {
      if (!mine) return res.status(200).json({ error: "Only Manav or the person who started it can delete it" });
      /* kept in the recycle bin with its uploaded files, so it can be restored */
      await toTrash(db, "wv", id, WV_JOB + id, job, job.title || id, who.email);
      await db.from("bd_settings").delete().eq("key", WV_JOB + id);
      return res.status(200).json({ ok: true, removed: id });
    }
    for (const k of ["title", "client", "period", "goal", "notes"]) if (p[k] !== undefined) job[k] = clip(p[k], k === "notes" || k === "goal" ? 2000 : 160);
    if (p.brand !== undefined && WV_BRANDS.includes(p.brand)) job.brand = p.brand;
    if (p.for !== undefined && WV_FOR.includes(p.for)) job.for = p.for;
    if (p.lang !== undefined && ["EN", "ES", "HI"].includes(p.lang)) job.lang = p.lang;
    if (p.length !== undefined && ["2", "3", "5", "8"].includes(String(p.length))) job.length = String(p.length);
    if (p.fileNote) { const f = (job.files || []).find((x: Json) => x.name === p.fileNote.name); if (f) f.note = clip(p.fileNote.note, 300); }
    if (p.dropFile) { if (job.status === "making") return res.status(200).json({ error: "It is being made now" }); job.files = (job.files || []).filter((x: Json) => x.name !== p.dropFile); await wvDropFile(db, String(p.dropFile).replace(/[^a-z0-9.]/g, "")); }
    if (p.make === true) {
      if (!(job.files || []).length) return res.status(200).json({ error: "Add the files first" });
      if (String(job.goal || "").trim().length < 15) return res.status(200).json({ error: "Say in a line what the video must show or prove" });
      job.status = "open"; job.askedAt = now; job.askedBy = who.email; job.why = ""; job.attempt = 0; job.run = ""; job.step = ""; job.lateSent = "";
      job.log = [...(job.log || []), { at: now, by: who.email, what: "Asked for the video" }].slice(-40);
    }
    if (p.cancel === true && (job.status === "open" || isStale(job))) { job.status = "draft"; job.log = [...(job.log || []), { at: now, by: who.email, what: "Cancelled the request" }].slice(-40); }
    if (p.sent === true && job.out) job.out.sentAt = now;
    job.updatedAt = now; await writeKey(db, WV_JOB + id, job);
    return res.status(200).json({ ok: true, job });
  }
  if (action === "wv_file") {
    const f = (job.files || []).find((x: Json) => x.name === body.name);
    const part = parseInt(String(body.part || 0), 10);
    const meta = f ? await readKey(db, WV_FILE + f.name) : null;
    if (!meta || !(part >= 0 && part < meta.parts)) return res.status(200).json({ error: "File not found" });
    const row = await readKey(db, WV_FILE + f.name + "_" + part);
    return res.status(200).json({ ok: true, parts: meta.parts, part, b64: row?.b || "", type: meta.type, fname: meta.fname });
  }
  return res.status(200).json({ error: "Unknown video action" });
}
/* The cloud maker's side, with the desk task token: open jobs, file parts (raw bytes), status and the finished video */
export async function wvTask(action: string, q: Json, db: Db, res: VercelResponse) {
  const now = nowIso();
  if (action === "wv_pull") {
    await beat(db, "maker");
    const all = await wvAll(db); await wvSweep(db, all);
    const open = all.filter((j) => j.status === "open" || isStale(j));
    return res.status(200).json({ ok: true, jobs: open.map((j) => ({ ...j, log: undefined, files: (j.files || []).map((f: Json) => ({ ...f, url: "https://seoseason.com/api/control?action=wv_part&name=" + f.name + "&part=0&t=TOKEN" })) })) });
  }
  if (action === "wv_part") {
    const name = String(q.name || ""); const part = parseInt(String(q.part || 0), 10);
    const meta = /^[a-f0-9]{24}\.[a-z0-9]+$/.test(name) ? await readKey(db, WV_FILE + name) : null;
    if (!meta || !(part >= 0 && part < meta.parts)) return res.status(404).json({ error: "Not found" });
    const row = await readKey(db, WV_FILE + name + "_" + part);
    res.setHeader("Content-Type", "application/octet-stream"); res.setHeader("X-Parts", String(meta.parts)); res.setHeader("X-Size", String(meta.size)); res.setHeader("Cache-Control", "no-store");
    return res.status(200).send(Buffer.from(row?.b || "", "base64"));
  }
  if (action === "wv_push") {
    let data: Json;
    try { data = JSON.parse(Buffer.from(String(q.d || ""), "base64url").toString("utf8")); } catch { return res.status(200).json({ error: "d must be base64url JSON" }); }
    const id = String(data.id || "").replace(/[^a-f0-9]/g, "").slice(0, 12);
    const job = id ? await readKey(db, WV_JOB + id) : null;
    if (!job) return res.status(200).json({ error: "Video job not found" });
    let pushed = 0; const run = String(data.run || "");
    let why = "";
    if (data.status === "making") { why = jobClaim(job, run); if (!why && data.plan) job.plan = clip(data.plan, 2000); }
    else if (data.status === "beat") why = jobBeat(job, run, clip(data.step, 120));
    else if (data.status === "failed") {
      why = jobFinish(job, run, false);
      if (!why) { job.why = clip(data.why, 600); pushed += await notify(db, (s) => s.email === job.askedBy || isOwnerEmail(s.email), { title: "Video could not be made", body: clip(job.title + ": " + job.why, 160), url: "/sales-desk?tab=work&wv=" + id, tag: "wv-" + id, kind: "event" }); }
    } else if (data.status === "done") {
      if (!/^https:\/\//.test(String(data.url || ""))) why = "url must be https";
      else why = jobFinish(job, run, true);
      if (!why) {
        job.out = { url: clip(data.url, 400), minutes: clip(data.minutes, 10), msg: clip(data.msg, 900).replace(/[\u2013\u2014]/g, ","), summary: clip(data.summary, 1500), extras: (Array.isArray(data.extras) ? data.extras : []).slice(0, 6).filter((x: Json) => /^https:\/\//.test(String(x.url || ""))).map((x: Json) => ({ title: clip(x.title, 140), url: clip(x.url, 400) })), at: now };
        pushed += await notify(db, (s) => s.email === job.askedBy || s.email === job.by, { title: "Video ready: " + clip(job.title, 60), body: clip(job.out.summary || job.client || "", 140), url: "/sales-desk?tab=work&wv=" + id, tag: "wv-" + id, kind: "event" });
      }
    } else why = "status must be making, beat, done or failed";
    if (why) return res.status(200).json({ error: "Refused: " + why, status: job.status, run: job.run || "" });
    if (data.status === "beat") { job.updatedAt = now; await writeKey(db, WV_JOB + id, job); return res.status(200).json({ ok: true, status: job.status }); }
    job.log = [...(job.log || []), { at: now, by: "maker", what: data.status === "done" ? "Video ready" : data.status === "failed" ? "Could not make it: " + clip(data.why, 120) : "Started making (attempt " + (job.attempt || 1) + ")" }].slice(-40);
    job.updatedAt = now; await writeKey(db, WV_JOB + id, job);
    return res.status(200).json({ ok: true, status: job.status, notified: pushed });
  }
  return res.status(200).json({ error: "Unknown" });
}


/* ── Request lifecycle helpers (see desk-jobs.ts). Sweeps run on every list and pull: a stalled job out of attempts fails at once,
   and a job that its worker passed twice is flagged late and Manav is told once. ── */
const askWorker = (a: Json): Worker => (a.k === "help" ? "coach" : "maker");
async function lateAlarm(db: Db, j: Json, title: string, url: string, w: Worker): Promise<boolean> {
  const v = jobView(j, w);
  if (!v.late || j.lateSent) return false;
  j.lateSent = nowIso();
  await notify(db, (s) => isOwnerEmail(s.email), { title: "Late: " + clip(title, 60), body: (w === "coach" ? "The WhatsApp coach (your laptop and Chrome)" : "The cloud maker") + " has not started it in two runs. Open the bell, What is happening, for details.", url, tag: "late-" + (j.id || ""), kind: "event" });
  return true;
}
async function sweepOne(db: Db, j: Json, title: string, url: string, w: Worker, who: string): Promise<boolean> {
  let changed = false;
  if (jobSweep(j)) { changed = true; await notify(db, (s) => s.email === who || isOwnerEmail(s.email), { title: "Could not make it: " + clip(title, 60), body: clip(j.why, 160), url, tag: "fail-" + (j.id || ""), kind: "event" }); }
  if (await lateAlarm(db, j, title, url, w)) changed = true;
  return changed;
}
async function leadJobsSweep(db: Db, leads: Json[]) {
  for (const l of leads) {
    let changed = false;
    for (const a of (l.asks || []) as Json[]) if (["open", "making"].includes(a.status) && await sweepOne(db, a, (a.k === "help" ? "Chat help: " : "Request: ") + leadName(l), "/sales-desk?lead=" + l.id, askWorker(a), a.by)) changed = true;
    if (changed) await writeKey(db, LEAD_PREFIX + l.id, l);
  }
}
async function fdSweep(db: Db, buyers: Json[]) {
  for (const b of buyers) {
    let changed = false;
    for (const a of (b.asks || []) as Json[]) if (["open", "making"].includes(a.status) && await sweepOne(db, a, "Fiverr " + a.k + " for " + (b.name || b.id), "/sales-desk?fiverr=" + b.id, "maker", a.by)) changed = true;
    if (changed) await writeKey(db, FD_PREFIX + b.id, b);
  }
}
async function wvSweep(db: Db, jobs: Json[]) {
  for (const j of jobs) if (["open", "making"].includes(j.status) && await sweepOne(db, j, "Work video: " + j.title, "/sales-desk?tab=work&wv=" + j.id, "maker", j.askedBy)) { j.updatedAt = nowIso(); await writeKey(db, WV_JOB + j.id, j); }
}
/* What is happening on the desk, for the bell: when each worker runs next, when it last ran, and every request with its state */
async function happening(db: Db): Promise<Json> {
  const now = Date.now();
  const [leads, buyers, jobs, meta, beats] = await Promise.all([allLeads(db), fdAll(db), wvAll(db), readKey(db, META_KEY), readKey(db, BEATS_KEY)]);
  const coachFull = runsAfter("coach", now, 24).find((t) => { const h = new Date(t + 330 * 60_000).getUTCHours(); return h === 10 || h === 18; })!;
  const schedule = [
    { what: "WhatsApp full read (all chats, every lead updated)", next: new Date(coachFull).toISOString(), last: meta?.lastScanAt || "", needs: "Your laptop on, Chrome open" },
    { what: "WhatsApp help check (the team's \"Read chat and help\" requests)", next: new Date(nextRun("coach", now)).toISOString(), last: beats?.coach || "", needs: "Your laptop on, Chrome open" },
    { what: "Cloud maker (lead material, Fiverr packs, work videos, phone nudges)", next: new Date(nextRun("maker", now)).toISOString(), last: beats?.maker || "", needs: "" },
  ];
  const list: Json[] = [];
  const keep = (j: Json) => ["open", "making"].includes(j.status) || now - (Date.parse(j.doneAt || "") || 0) < 36 * 36e5;
  for (const l of leads) for (const a of (l.asks || []) as Json[]) if (keep(a)) list.push({ kind: a.k === "help" ? "Chat help" : a.k === "image" ? "Picture" : a.k === "pdf" ? "PDF" : "Video", title: leadName(l) + ": " + clip(a.what, 90), by: a.by, at: a.at, url: "/sales-desk?lead=" + l.id, view: jobView(a, askWorker(a), now), doneAt: a.doneAt || "" });
  for (const b of buyers) for (const a of (b.asks || []) as Json[]) if (keep(a)) list.push({ kind: "Fiverr " + a.k, title: (b.name || b.id) + ": " + clip(a.what, 90), by: a.by, at: a.at, url: "/sales-desk?fiverr=" + b.id, view: jobView(a, "maker", now), doneAt: a.doneAt || "" });
  for (const j of jobs) if (j.status !== "draft" && keep(j)) list.push({ kind: "Work video", title: j.title, by: j.askedBy || j.by, at: j.askedAt || j.at, url: "/sales-desk?tab=work&wv=" + j.id, view: jobView(j, "maker", now), doneAt: j.doneAt || "" });
  const rank: Record<string, number> = { late: 0, stalled: 1, making: 2, queued: 3, failed: 4, done: 5 };
  list.sort((a, b) => (rank[a.view.state] ?? 9) - (rank[b.view.state] ?? 9) || (Date.parse(b.doneAt || b.at) || 0) - (Date.parse(a.doneAt || a.at) || 0));
  return { now: new Date(now).toISOString(), schedule, jobs: list.slice(0, 60) };
}
