/* ─────────────────────────── audit verifier ───────────────────────────
   Every sentence an AI model writes about a website is checked here against
   what our crawler actually read in that site's HTML. A sentence that says an
   element is missing when the page has it, or that the page cannot be indexed
   when it can, is removed before anyone sees it. Each removal is returned so
   it can be shown honestly ("N statements removed") and logged as a lesson
   that is fed back into the prompts (see lessonsText).

   Facts are tri-state: true = present, false = absent, undefined = we did not
   check, so nothing is judged. Only claims of ABSENCE or of NOT BEING
   INDEXABLE are judged: those are the claims models get wrong most often, and
   the ones that hurt trust when a client opens their own page and sees the
   element sitting there. */

export interface SiteFacts {
  title?: boolean;
  metaDescription?: boolean;
  canonical?: boolean;
  h1?: boolean;
  schema?: boolean;
  sitemap?: boolean;
  robotsTxt?: boolean;
  viewport?: boolean;
  https?: boolean;
  openGraph?: boolean;
  altMostly?: boolean; /* 90%+ of images carry alt text */
  favicon?: boolean;
  lang?: boolean;
  indexable?: boolean;
  /* measured numbers: any figure the AI writes about these must match */
  nums?: { titleLen?: number; metaLen?: number; imgTotal?: number; imgNoAlt?: number; altPct?: number; h1Count?: number; homeWords?: number };
}

export interface Correction {
  field: keyof SiteFacts | "numbers";
  claim: string;
  truth: string;
  where: string;
}

const NEG = "(?:no|missing|lacks?|lacking|without|absent|empty|doesn't have|does not have|has no|have no|not (?:have|include|use|set)|fails? to (?:include|use|set))";

/* For each fact: words that name the element, and the truth we state when a claim is wrong. */
const RULES: { field: keyof SiteFacts; names: string; truth: string; typed?: boolean }[] = [
  { field: "title", names: "(?:title tags?|page titles?|meta titles?|<title>)", truth: "The page has a title tag." },
  { field: "metaDescription", names: "(?:meta descriptions?|description tags?|meta description tags?)", truth: "The page has a meta description." },
  { field: "canonical", names: "(?:canonical(?: tags?| links?| urls?)?)", truth: "The page has a canonical tag." },
  { field: "h1", names: "(?:h1(?: tags?| headings?)?|main headings?)", truth: "The page has an H1 heading." },
  { field: "schema", names: "(?:structured data|schema(?:\\.org)?(?: markup)?|json-ld)", truth: "The page has structured data (JSON-LD).", typed: true },
  { field: "sitemap", names: "(?:xml sitemaps?|sitemap(?:\\.xml)?s?)", truth: "The site has a sitemap." },
  { field: "robotsTxt", names: "(?:robots\\.txt(?: file)?)", truth: "The site has a robots.txt file." },
  { field: "viewport", names: "(?:viewport(?: meta)?(?: tags?)?|mobile viewport)", truth: "The page sets a mobile viewport." },
  { field: "https", names: "(?:https|ssl(?: certificate)?|secure connection)", truth: "The site is served over HTTPS." },
  { field: "openGraph", names: "(?:open graph(?: tags?)?|og tags?|social (?:share|sharing) tags?)", truth: "The page has Open Graph tags." },
  { field: "altMostly", names: "(?:alt (?:text|attributes?|tags?)|image descriptions?)", truth: "Most images on the page have alt text." },
  { field: "favicon", names: "(?:favicons?)", truth: "The site has a favicon." },
  { field: "lang", names: "(?:lang(?:uage)? attributes?|html lang)", truth: "The page declares its language." },
];

/* Schema types: "no Product schema" is a fair claim even when other schema exists. */
const SCHEMA_TYPE_WORDS = /^(?:\s*(?:for|of|type|types)\b)?\s*(?:product|offer|organization|organisation|localbusiness|local business|faq|faqpage|review|aggregaterating|article|breadcrumb|breadcrumblist|service|event|howto|person|website|webpage|video|recipe|course|job|medical|restaurant|store)/i;

function claimsAbsent(sentence: string, names: string, typed?: boolean): boolean {
  const before = new RegExp(`\\b${NEG}\\s+(?:any\\s+|a\\s+|an\\s+|the\\s+|proper\\s+|valid\\s+)?${names}`, "i");
  const after = new RegExp(`${names}\\s+(?:is|are|was|were)\\s+(?:completely\\s+|entirely\\s+)?(?:missing|absent|empty|not (?:present|set|found|implemented))`, "i");
  const m = sentence.match(before);
  if (m) {
    if (!typed) return true;
    /* "no schema for Product" or "no Product schema": a typed claim, not a generic one */
    const rest = sentence.slice((m.index || 0) + m[0].length);
    if (SCHEMA_TYPE_WORDS.test(rest)) return false;
    const pre = sentence.slice(0, m.index || 0);
    if (/(product|offer|organization|localbusiness|local business|faq|review|article|breadcrumb|service|event)\s*$/i.test(pre)) return false;
    return true;
  }
  if (after.test(sentence)) {
    if (!typed) return true;
    const i = sentence.search(after);
    const pre = sentence.slice(Math.max(0, i - 30), i);
    if (/(product|offer|organization|localbusiness|local business|faq|review|article|breadcrumb|service|event)\s*$/i.test(pre)) return false;
    return true;
  }
  return false;
}

function claimsNotIndexable(sentence: string): boolean {
  return /\b(?:is|are|set to|marked)\s+(?:currently\s+)?(?:noindex|not indexable|blocked from (?:google|search|indexing)|hidden from (?:google|search))\b/i.test(sentence) ||
    /\b(?:google|search engines?)\s+(?:cannot|can't|can not|are unable to)\s+(?:index|crawl)\b/i.test(sentence);
}

const WORDNUM: Record<string, number> = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, zero: 0, no: 0 };
const toNum = (x: string) => (x in WORDNUM ? WORDNUM[x] : Number(String(x).replace(/,/g, "")));

/** A figure in the sentence that disagrees with what we measured, or null. */
function numberClash(sentence: string, n: NonNullable<SiteFacts["nums"]>): string | null {
  const t = sentence.toLowerCase();
  let m: RegExpMatchArray | null;
  if (n.titleLen != null && (m = t.match(/title(?: tag)?[^.]{0,40}?\b(\d{1,3})\s*(?:characters|chars)/)) && Math.abs(toNum(m[1]) - n.titleLen) > 2)
    return `The title tag is ${n.titleLen} characters.`;
  if (n.metaLen != null && (m = t.match(/meta description[^.]{0,40}?\b(\d{1,3})\s*(?:characters|chars)/)) && Math.abs(toNum(m[1]) - n.metaLen) > 2)
    return `The meta description is ${n.metaLen} characters.`;
  if (n.altPct != null && (m = t.match(/\b(\d{1,3})\s*%\s*(?:of (?:the |your )?images|alt|image alt|coverage)/)) && Math.abs(toNum(m[1]) - n.altPct) > 2)
    return `Alt text coverage is ${n.altPct}%.`;
  if (n.imgTotal != null && (m = t.match(/\b(\d{1,4}|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:of (?:the |your )?\d+\s+)?images?\b/))) {
    const k = toNum(m[1]);
    const aboutMissing = /(without|no|missing|lack|lacking|empty)\s+(?:any\s+)?alt|alt[^.]{0,20}(missing|absent|empty)|have no alt|lack alt/.test(t);
    const ok = aboutMissing ? k === n.imgNoAlt : (k === n.imgTotal || k === n.imgNoAlt);
    if (!ok) return aboutMissing ? `${n.imgNoAlt} of ${n.imgTotal} images have no alt text.` : `The page has ${n.imgTotal} images.`;
  }
  if (n.h1Count != null && (m = t.match(/\b(\d{1,2}|one|two|three|four|five|six|multiple|several|no)\s+(?:separate\s+|different\s+)?h1/))) {
    const w = m[1];
    const bad = w === "multiple" || w === "several" ? n.h1Count < 2 : toNum(w) !== n.h1Count;
    if (bad) return `The page has ${n.h1Count} H1 heading${n.h1Count === 1 ? "" : "s"}.`;
  }
  if (n.homeWords != null && /home ?page/.test(t) && (m = t.match(/\b(\d[\d,]{1,6})\s+words/))) {
    const k = toNum(m[1]);
    if (n.homeWords > 0 && Math.abs(k - n.homeWords) / n.homeWords > 0.15) return `The homepage has about ${n.homeWords} words.`;
  }
  return null;
}

/** The first fact this sentence contradicts, or null. */
export function contradiction(sentence: string, f: SiteFacts): { field: keyof SiteFacts | "numbers"; truth: string } | null {
  if (!sentence) return null;
  if (f.nums) { const c = numberClash(sentence, f.nums); if (c) return { field: "numbers", truth: c }; }
  for (const r of RULES) {
    if (f[r.field] !== true) continue;
    /* "3 images have no alt text" is a counted claim, judged by the numbers check, not a blanket one */
    if (r.field === "altMostly" && /\b\d+\b|\b(?:some|a few|few|one|several|a couple)\b/i.test(sentence)) continue;
    if (claimsAbsent(sentence, r.names, r.typed)) return { field: r.field, truth: r.truth };
  }
  if (f.indexable === true && claimsNotIndexable(sentence)) return { field: "indexable", truth: "The page is indexable." };
  return null;
}

/* Splits only at a full stop followed by a space and a new sentence, so
   "manuvishranti.com" or "v2.5" never break a sentence in two. */
export function sentences(text: string): string[] {
  return String(text || "").split(/(?<=[.!?])\s+(?=[A-Z0-9"'(\u0900-\u097F])/).map((x) => x.trim()).filter(Boolean);
}

/** Removes contradicted sentences from a block of prose. */
export function cleanText(text: string, f: SiteFacts, where: string, out: Correction[]): string {
  const keep: string[] = [];
  for (const s of sentences(text)) {
    const c = contradiction(s, f);
    if (c) out.push({ field: c.field, claim: s.slice(0, 220), truth: c.truth, where });
    else keep.push(s);
  }
  return keep.join(" ");
}

/** True when an issue (title, explanation or fix) contradicts the facts; logs it. */
export function issueContradicts(it: { issue?: string; explanation?: string; fix?: string }, f: SiteFacts, where: string, out: Correction[]): boolean {
  for (const part of [it.issue, it.explanation]) {
    const c = contradiction(String(part || ""), f);
    if (c) { out.push({ field: c.field, claim: String(part).slice(0, 220), truth: c.truth, where }); return true; }
  }
  return false;
}

/** Number of facts the page was actually checked against. */
export function factCount(f: SiteFacts): number {
  const nums = f.nums ? Object.values(f.nums).filter((v) => typeof v === "number").length : 0;
  return Object.entries(f).filter(([k, v]) => k !== "nums" && (v === true || v === false)).length + nums;
}

/* ───────────────────────────── lessons ─────────────────────────────
   Corrections are counted per field. The fields the models get wrong most
   often are turned into plain rules and put at the top of every audit prompt,
   so the same mistake becomes less likely each time. */

export interface LessonStore { updated: string; total: number; fields: Record<string, { count: number; truth: string; example: string; last: string }> }

export function addLessons(store: LessonStore | null, list: Correction[]): LessonStore {
  const s: LessonStore = store && store.fields ? store : { updated: "", total: 0, fields: {} };
  const now = new Date().toISOString();
  for (const c of list) {
    const k = String(c.field);
    const cur = s.fields[k] || { count: 0, truth: c.truth, example: "", last: "" };
    cur.count += 1; cur.example = c.claim.slice(0, 160); cur.last = now; cur.truth = c.truth;
    s.fields[k] = cur;
    s.total += 1;
  }
  s.updated = now;
  return s;
}

const LESSON_RULE: Record<string, string> = {
  title: "Never say the title tag is missing unless VERIFIED SIGNALS say NONE.",
  metaDescription: "Never say the meta description is missing unless VERIFIED SIGNALS say NONE.",
  canonical: "Never say the canonical tag is missing unless VERIFIED SIGNALS say NONE.",
  h1: "Never say there is no H1 unless VERIFIED SIGNALS show 0 H1s.",
  schema: "Never say the site has no structured data when JSON-LD types are listed; name the specific missing type instead (for example Product or LocalBusiness).",
  sitemap: "Never say the sitemap is missing when sitemap.xml is present.",
  robotsTxt: "Never say robots.txt is missing when it is present.",
  viewport: "Never say the page is not mobile-ready or lacks a viewport when the viewport is set.",
  https: "Never say the site lacks HTTPS when it is served over HTTPS.",
  openGraph: "Never say Open Graph tags are missing when they are present; say which ones are incomplete instead.",
  altMostly: "Never say images lack alt text when coverage is 90% or more; give the real coverage figure.",
  favicon: "Never say the favicon is missing when it is present.",
  lang: "Never say the language attribute is missing when it is set.",
  indexable: "Never say the page is noindex or blocked from Google when it is indexable.",
  numbers: "Only quote numbers (title length, image counts, alt coverage, H1 count, word count) exactly as VERIFIED SIGNALS give them; never estimate or round them.",
};

/** Plain rules from past corrections, most frequent first, for prompt injection. */
export function lessonsText(store: LessonStore | null, max = 6): string {
  if (!store || !store.fields) return "";
  const rows = Object.entries(store.fields).sort((a, b) => b[1].count - a[1].count).slice(0, max);
  if (!rows.length) return "";
  return "LESSONS FROM PAST AUDITS (these mistakes were caught by our fact-checker; do not repeat them):\n" +
    rows.map(([k, v]) => `- ${LESSON_RULE[k] || v.truth} (caught ${v.count} time${v.count === 1 ? "" : "s"})`).join("\n");
}

/** Best guess at the business's own name, from the page itself. */
export function guessBrand(opts: { siteName?: string; title?: string; schemaName?: string; host: string }): string {
  const clean = (x: string) => String(x || "").replace(/\s+/g, " ").trim();
  if (clean(opts.schemaName || "").length >= 2 && clean(opts.schemaName || "").length <= 40) return clean(opts.schemaName || "");
  if (clean(opts.siteName || "").length >= 2 && clean(opts.siteName || "").length <= 40) return clean(opts.siteName || "");
  const t = clean(opts.title || "");
  if (t) {
    const parts = t.split(/\s[|\-–—:·]\s/).map(clean).filter(Boolean);
    if (parts.length > 1) {
      const short = parts.slice().sort((a, b) => a.length - b.length)[0];
      if (short.length >= 2 && short.length <= 32) return short;
    }
  }
  const h = opts.host.replace(/^www\./, "").split(".")[0].replace(/[-_]+/g, " ");
  return h.replace(/\b\w/g, (c) => c.toUpperCase());
}
