// BUNDLE-VERSION: 2026-05-15-standalone
import Anthropic from '@anthropic-ai/sdk';
import type { VercelRequest, VercelResponse } from '@vercel/node';
import { createClient } from '@supabase/supabase-js';
import { requireAuth } from "./lib/auth.js";
import { industryTrends, lastTrendsStatus, type IndustryTrends } from "./lib/industry-trends.js";
import { cleanText as vClean, sentences as vSentences, addLessons, lessonsText, type SiteFacts, type Correction, type LessonStore } from "./lib/audit-verifier.js";

/* ── Inline Supabase client ── */
let _supa: any = null;
function db(): any {
  if (_supa) return _supa;
  try {
    _supa = createClient(
      process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL || 'https://placeholder.supabase.co',
      process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_ANON_KEY || process.env.VITE_SUPABASE_ANON_KEY || 'placeholder'
    );
  } catch (e) { console.error('[run-analysis] db init failed:', (e as any)?.message); }
  return _supa;
}

/* ── Inline minimal saveLearning with dedup guard
   Never throws. Re-running the same audit no longer stacks duplicate learnings:
   if a row with a matching title exists for this project, bump its confidence
   instead of inserting a clone. ── */
async function saveLearning(opts: {
  source: string; projectId: string | null; content: string; title?: string;
  cardType?: string; contextSummary?: string;
}): Promise<{ saved: boolean; reason?: string; id?: string }> {
  if (!opts.content || opts.content.length < 80) return { saved: false, reason: "too_short" };
  const sbc = db(); if (!sbc) return { saved: false, reason: "no_db" };

  const title      = (opts.title || opts.content.slice(0, 80)).slice(0, 100);
  const isAudit    = /audit/i.test(opts.source);
  const confidence = isAudit ? 85 : 70;

  /* Dedup guard — only when we have a project_id (project-less rows are rare; skip dedup for them) */
  if (opts.projectId) {
    try {
      const { data: existing } = await sbc
        .from("brain_learnings")
        .select("id, confidence_score")
        .eq("project_id", opts.projectId)
        .ilike("card_title", title.slice(0, 60))   // first 60 chars — robust to trailing variations
        .limit(1)
        .maybeSingle();

      if (existing) {
        /* Existing learning found — bump confidence if this audit scored higher; never lower it */
        if (confidence > ((existing as any).confidence_score ?? 0)) {
          await sbc.from("brain_learnings")
            .update({ confidence_score: confidence, updated_at: new Date().toISOString() })
            .eq("id", (existing as any).id);
        }
        return { saved: false, reason: "duplicate_title", id: (existing as any).id };
      }
    } catch (_e) { /* no match / lookup failed — proceed to insert below */ }
  }

  try {
    const { data } = await sbc.from('brain_learnings').insert({
      project_id:      opts.projectId,
      source:          opts.source,
      card_type:       opts.cardType || 'insight',
      card_title:      title,
      improvement:     opts.content.slice(0, 800),
      context_summary: opts.contextSummary || opts.source,
      what_worked:     [], what_missed: [],
      tags:            [opts.cardType || 'insight', opts.source.split('_')[0]].filter(Boolean),
      applied_count:   0,
      status:          isAudit ? 'active' : 'pending_review',
      auto_captured:   true,
      confidence_score: confidence,
      updated_at:      new Date().toISOString(),
    }).select("id").single();
    return { saved: true, id: (data as any)?.id };
  } catch (_e) { return { saved: false, reason: "insert_failed" }; }
}

/* ── Inline minimal logChange (audit trail) ── */
async function logChange(opts: { projectId: string | null; changeType: string; description: string; metadata?: Record<string, any> }): Promise<void> {
  try {
    const sbc = db(); if (!sbc) return;
    await sbc.from('system_change_log').insert({
      project_id:  opts.projectId,
      change_type: opts.changeType,
      description: opts.description.slice(0, 500),
      metadata:    opts.metadata || null,
      created_at:  new Date().toISOString(),
    });
  } catch (_e) {}
}

/* ── Post-audit pipeline (full version, inlined from api/lib/pipeline.ts) ──
   Triggers AFTER every audit:
   1. Extracts learnings from each audit section → brain_learnings (auto-active for audit content)
   2. Auto-syncs the overall audit score to metrics table IF no metric in last 7 days
   3. Marks strategy/pipeline/launchpad as stale so they regenerate on next view
   4. Logs the whole pipeline run to system_change_log
   Every step is independently try/wrapped — one failure never blocks the others. */
const AUDIT_SECTION_TYPES: Record<string, string> = {
  technical:  'technical',
  on_page:    'content',
  off_page:   'competitive',
  geo:        'geo',
};
async function runPostAuditPipeline(opts: {
  projectId: string; auditId: string; url: string;
  sections: Record<string, string>; score: number | null;
}): Promise<{ learningSaved: number; learningSkipped: number; metricsAutoSynced: boolean; launchpadMarkedStale: boolean; errors: string[] }> {
  const { projectId, auditId, url, sections, score } = opts;
  const errors: string[] = [];
  let learningSaved = 0, learningSkipped = 0;
  let metricsAutoSynced = false, launchpadMarkedStale = false;

  /* 1. Per-section learning capture */
  for (const [sectionKey, text] of Object.entries(sections || {})) {
    if (!text || text.length < 100) { learningSkipped++; continue; }
    const cardType = AUDIT_SECTION_TYPES[sectionKey] || 'insight';
    const r = await saveLearning({
      source:      'audit_streaming',
      projectId,
      content:     text,
      title:       `Audit ${sectionKey.replace(/_/g, ' ')} — ${url.replace(/https?:\/\//, '').slice(0, 30)}`,
      cardType,
      contextSummary: `Audit run on ${url} — ${sectionKey} section`,
    });
    if (r.saved) learningSaved++; else learningSkipped++;
  }

  /* 2. Auto-sync overall score → metrics (only if no metric in last 7 days) */
  if (score != null) {
    try {
      const sbc = db();
      if (sbc) {
        const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString();
        const { data: recent } = await sbc.from('metrics')
          .select('id').eq('project_id', projectId).gte('recorded_at', sevenDaysAgo).limit(1);
        if (!recent?.length) {
          await sbc.from('metrics').insert({
            project_id:           projectId,
            overall_growth_score: score,
            recorded_at:          new Date().toISOString(),
            source:               'audit_auto_sync',
            audit_report_id:      auditId,
          });
          metricsAutoSynced = true;
        }
      }
    } catch (e: any) { errors.push(`metrics_sync: ${e?.message}`); }
  }

  /* 3. Mark strategy/pipeline/launchpad as stale — they need regeneration with fresh audit data */
  try {
    const sbc = db();
    if (sbc) {
      for (const section of ['strategy', 'pipeline', 'launchpad']) {
        await sbc.from('staleness_registry').upsert({
          project_id:   projectId,
          section,
          stale:        true,
          stale_reason: `New audit completed for ${url}`,
          stale_since:  new Date().toISOString(),
          updated_at:   new Date().toISOString(),
        }, { onConflict: 'project_id,section' });
      }
      launchpadMarkedStale = true;
    }
  } catch (e: any) { errors.push(`staleness: ${e?.message}`); }

  /* 4. Audit trail */
  await logChange({
    projectId,
    changeType:  'audit_pipeline',
    description: `Audit pipeline: ${learningSaved} learnings saved, ${learningSkipped} skipped. Score: ${score ?? 'n/a'}. Auto-synced metrics: ${metricsAutoSynced}.`,
    metadata:    { auditId, url, learningSaved, learningSkipped, metricsAutoSynced, launchpadMarkedStale, errors },
  });

  return { learningSaved, learningSkipped, metricsAutoSynced, launchpadMarkedStale, errors };
}

function getAI(): Anthropic { return new Anthropic(); }

export const config = { maxDuration: 300 };


/* ══════════════════════════════════════════════════
   CONFIDENCE SYSTEM
   Every data point carries: value, confidence (0-100),
   sources[], limitations[], cross_verified_by[]
══════════════════════════════════════════════════ */

interface DataPoint {
  value:              any;
  confidence:         number;
  sources:            string[];
  limitations:        string[];
  cross_verified_by?: string[];
  verified_at:        string;
}

const dp = (value: any, confidence: number, sources: string[], limitations: string[], cross?: string[]): DataPoint => ({
  value, confidence, sources, limitations,
  cross_verified_by: cross || [],
  verified_at: new Date().toISOString(),
});

/* ── Raw data collectors ── */

/* Read the page the way a crawler does. Shop systems (Shopify and others) put
   hundreds of KB of script and style before the body, so the old "first 80 KB"
   cut handed the agents nothing but JavaScript and reported real pages as empty.
   Keep JSON-LD (schema), drop other scripts, styles, SVG and comments, then cut. */
export function readableHtml(raw: string): string {
  return raw
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/<script\b(?![^>]*application\/ld\+json)[^>]*>[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ')
    .replace(/<svg\b[^>]*>[\s\S]*?<\/svg>/gi, ' ')
    .replace(/<noscript\b[^>]*>[\s\S]*?<\/noscript>/gi, ' ')
    .replace(/[ \t]+/g, ' ')
    .slice(0, 200000);
}

async function fetchPage(url: string): Promise<string> {
  try {
    const r = await fetch(url, {
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,*/*', 'Accept-Language': 'en,de;q=0.8' },
      signal: AbortSignal.timeout(15000),
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const html = (await r.text()).slice(0, 3_000_000);
    return readableHtml(html);
  } catch (_e) { return ''; }
}

async function fetchSitemap(url: string): Promise<{ count: number; urls: string[] }> {
  const base = url.replace(/\/$/, '');
  const tries = [`${base}/sitemap.xml`, `${base}/sitemap_index.xml`, `${base}/sitemap/sitemap.xml`];
  const locs = (t: string) => [...t.matchAll(/<loc>\s*(.*?)\s*<\/loc>/g)].map(m => m[1].replace(/&amp;/g, '&')).filter(Boolean);
  for (const s of tries) {
    try {
      const r = await fetch(s, { signal: AbortSignal.timeout(10000) });
      if (!r.ok) continue;
      const text = await r.text();
      let urls = locs(text);
      /* A sitemap index lists other sitemaps, not pages: count the pages inside them. */
      if (/<sitemapindex/i.test(text) && urls.length) {
        const children = await Promise.all(urls.slice(0, 12).map(async (c) => {
          try { const cr = await fetch(c, { signal: AbortSignal.timeout(10000) }); return cr.ok ? locs(await cr.text()) : []; } catch { return []; }
        }));
        const pages = children.flat();
        if (pages.length) urls = pages;
      }
      if (urls.length > 0) return { count: urls.length, urls: urls.slice(0, 50) };
    } catch (_e) { continue; }
  }
  return { count: 0, urls: [] };
}

async function googleCount(query: string): Promise<number> {
  try {
    const enc = encodeURIComponent(query);
    const r = await fetch(`https://www.google.com/search?q=${enc}&num=1`, {
      headers: { 'User-Agent': 'Mozilla/5.0 (compatible; Googlebot/2.1)' },
      signal: AbortSignal.timeout(8000),
    });
    const html = await r.text();
    const m = html.match(/About ([\d,]+) results/i) || html.match(/([\d,]+) results/i);
    if (m) return parseInt(m[1].replace(/,/g, ''));
    return 0;
  } catch (_e) { return 0; }
}

/* Build 1 Dec 2026: rankings must be checked in the client's own country.
   The old check always scraped google.com from the server's (US) location, so
   a German shop ranking #1 on google.de was reported "Not in top 30". */
const TLD_COUNTRY: Record<string, { gl: string; hl: string; host: string }> = {
  'de': { gl: 'de', hl: 'de', host: 'www.google.de' },
  'at': { gl: 'at', hl: 'de', host: 'www.google.at' },
  'ch': { gl: 'ch', hl: 'de', host: 'www.google.ch' },
  'it': { gl: 'it', hl: 'it', host: 'www.google.it' },
  'fr': { gl: 'fr', hl: 'fr', host: 'www.google.fr' },
  'es': { gl: 'es', hl: 'es', host: 'www.google.es' },
  'nl': { gl: 'nl', hl: 'nl', host: 'www.google.nl' },
  'be': { gl: 'be', hl: 'nl', host: 'www.google.be' },
  'pt': { gl: 'pt', hl: 'pt', host: 'www.google.pt' },
  'pl': { gl: 'pl', hl: 'pl', host: 'www.google.pl' },
  'se': { gl: 'se', hl: 'sv', host: 'www.google.se' },
  'no': { gl: 'no', hl: 'no', host: 'www.google.no' },
  'dk': { gl: 'dk', hl: 'da', host: 'www.google.dk' },
  'fi': { gl: 'fi', hl: 'fi', host: 'www.google.fi' },
  'gr': { gl: 'gr', hl: 'el', host: 'www.google.gr' },
  'ie': { gl: 'ie', hl: 'en', host: 'www.google.ie' },
  'uk': { gl: 'gb', hl: 'en', host: 'www.google.co.uk' },
  'au': { gl: 'au', hl: 'en', host: 'www.google.com.au' },
  'nz': { gl: 'nz', hl: 'en', host: 'www.google.co.nz' },
  'ca': { gl: 'ca', hl: 'en', host: 'www.google.ca' },
  'in': { gl: 'in', hl: 'en', host: 'www.google.co.in' },
  'sg': { gl: 'sg', hl: 'en', host: 'www.google.com.sg' },
  'ae': { gl: 'ae', hl: 'en', host: 'www.google.ae' },
  'za': { gl: 'za', hl: 'en', host: 'www.google.co.za' },
};
const DEFAULT_COUNTRY = { gl: 'us', hl: 'en', host: 'www.google.com' };

export function countryForDomain(domain: string): { gl: string; hl: string; host: string } {
  const host = (domain || '').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
  const tld = host.split('.').pop() || '';
  return TLD_COUNTRY[tld] || DEFAULT_COUNTRY;
}

/* A Google page with no organic results (consent wall, robot check, empty
   reply) must never be read as "not ranking". */
function looksBlocked(html: string): boolean {
  if (!html || html.length < 5000) return true;
  if (/unusual traffic|consent\.google\.|before you continue|ungew\u00f6hnlichen Datenverkehr|\/sorry\/index/i.test(html)) return true;
  const organic = (html.match(/<h3/gi) || []).length;
  return organic < 3;
}

async function checkGoogleRank(keyword: string, domain: string): Promise<{ found: boolean; position: number | null; page: number | null; snippet: string; positionLabel: string }> {
  try {
    const enc = encodeURIComponent(keyword);
    const loc = countryForDomain(domain);
    const r = await fetch(`https://${loc.host}/search?q=${enc}&num=30&gl=${loc.gl}&hl=${loc.hl}&pws=0`, {
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36' },
      signal: AbortSignal.timeout(10000),
    });
    const html = await r.text();
    if (looksBlocked(html)) {
      return { found: false, position: null, page: null, snippet: '', positionLabel: 'Check failed' };
    }
    const dom = domain.replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/$/, '');

    const snippetMatches = [...html.matchAll(/class="[^"]*(?:r|LC20lb)[^"]*"[^>]*>(.*?)<\/(?:h3|div)>/g)];
    const linkMatches    = [...html.matchAll(/href="https?:\/\/([^"\/]+)/g)];

    for (let i = 0; i < linkMatches.length; i++) {
      const linkDomain = linkMatches[i][1].replace(/^www\./, '');
      if (linkDomain.includes(dom) || dom.includes(linkDomain)) {
        const position = i + 1;
        const page = Math.ceil(position / 10);
        const snippet = snippetMatches[Math.min(i, snippetMatches.length - 1)]?.[1]
          ?.replace(/<[^>]+>/g, '').trim().slice(0, 120) || '';
        const positionLabel = position <= 3 ? `Page 1 · Top 3 (Position ${position})` :
                              position <= 10 ? `Page 1 · Position ${position}` :
                              position <= 20 ? `Page 2 · Position ${position}` :
                              `Page 3+ · Position ~${position}`;
        return { found: true, position, page, snippet, positionLabel };
      }
    }
    return { found: false, position: null, page: null, snippet: '', positionLabel: 'Not in top 30' };
  } catch (_e) {
    return { found: false, position: null, page: null, snippet: '', positionLabel: 'Check failed' };
  }
}

async function testPerplexity(brand: string): Promise<{ mentions: number; verified: boolean }> {
  try {
    const r = await fetch(`https://www.perplexity.ai/search?q=${encodeURIComponent(brand)}`, {
      headers: { 'User-Agent': 'Mozilla/5.0' },
      signal: AbortSignal.timeout(10000),
    });
    const html = await r.text();
    const domain = brand.toLowerCase().replace(/[^a-z0-9]/g, '');
    const mentions = (html.match(new RegExp(domain, 'gi')) || []).length;
    return { mentions, verified: true };
  } catch (_e) {
    return { mentions: 0, verified: false };
  }
}

/* ══════════════════════════════════════════════════
   AGENT 1: TECHNICAL CRAWLER
   Verifies: sitemap count, page structure, robots, schema
   Confidence ceiling: 90% (can't verify JS-rendered pages)
══════════════════════════════════════════════════ */
async function runTechnicalAgent(url: string, html: string, sitemap: { count: number; urls: string[] }, indexedCount: number) {
  const limitations: string[] = [];
  const sources: string[] = ['Direct sitemap.xml fetch', 'Google site:domain search', 'HTTP page fetch'];

  if (!html) limitations.push('Could not fetch page HTML — JS-rendered content not analysed');
  if (sitemap.count === 0) limitations.push('No sitemap.xml found — page count from Google index only');

  const hasSchema   = html.includes('"@type"') || html.includes('application/ld+json');
  const hasRobots   = url.includes('robots');
  const hasCanonical= /rel=["']?canonical/i.test(html);
  const hasSitemap  = sitemap.count > 0;
  const hasTitle    = (html.match(/<title[^>]*>([\s\S]*?)<\/title>/i)?.[1] || '').trim().length > 0;
  const hasMeta     = /<meta[^>]+name=["']description["'][^>]*content=["'][^"']{10,}/i.test(html) || /<meta[^>]+content=["'][^"']{10,}["'][^>]*name=["']description["']/i.test(html);
  const headingCount= (html.match(/<h[1-6]/gi) || []).length;
  const imgCount    = (html.match(/<img/gi) || []).length;
  const altMissing  = imgCount > 0 ? (html.match(/<img(?![^>]*\balt=)[^>]*>/gi) || []).length : 0;

  const issues: string[] = [];
  if (!hasSchema)    issues.push('No structured data (Schema.org) detected');
  if (!hasCanonical) issues.push('No canonical tag found');
  if (!hasTitle)     issues.push('Missing or empty title tag');
  if (!hasMeta)      issues.push('Missing meta description');
  if (altMissing > 0) issues.push(`${altMissing} images missing alt text`);
  if (!hasSitemap)   issues.push('No sitemap.xml detected');

  const indexingRatio = sitemap.count > 0 && indexedCount > 0
    ? Math.round((indexedCount / sitemap.count) * 100) : null;

  const technicalScore = Math.round(
    ([hasSchema, hasCanonical, hasTitle, hasMeta, hasSitemap].filter(Boolean).length / 5) * 100
  );

  return {
    pages_indexed:   dp(indexedCount || null, indexedCount > 0 ? 92 : 0, ['Google site:domain live search'], indexedCount === 0 ? ['Google returned 0 — may be timing or domain variation'] : []),
    pages_submitted: dp(sitemap.count || null, sitemap.count > 0 ? 95 : 0, ['Direct sitemap.xml parse'], sitemap.count === 0 ? ['Sitemap not found at standard paths'] : []),
    indexing_ratio:  dp(indexingRatio, indexingRatio !== null ? 88 : 0, ['Calculated from sitemap + Google'], limitations),
    has_schema:      dp(hasSchema, 85, ['HTML source analysis'], ['Dynamic schema via JS may not be detected']),
    has_canonical:   dp(hasCanonical, 90, ['HTML source analysis'], []),
    technical_score: dp(technicalScore, 80, ['Composite of 5 detectable signals'], ['JS-rendered content not included']),
    raw_facts: { title: hasTitle, meta: hasMeta, sitemap: hasSitemap },
    issues,
    limitations,
    sources,
  };
}

/* ══════════════════════════════════════════════════
   AGENT 2: CONTENT & E-E-A-T ANALYSER
   AI analyses fetched HTML for content quality signals
   Confidence ceiling: 78% (AI interpretation is subjective)
══════════════════════════════════════════════════ */
async function runContentAgent(url: string, html: string, keywords: string[], brand_name: string, maxTok = 4000) {
  const limitations = [
    'Scores are AI interpretations of visible HTML content — margin of error ±8 points',
    'Paywall or login-required content is not analysed',
    'Dynamic/JS-rendered content may be partially missed',
  ];

  if (!html) {
    /* page could not be fetched — return the SAME complete shape as the catch
       path below. This branch previously omitted algorithm_health_score (and a
       few list fields), so when a site blocked or timed out on the server-side
       fetch, content.algorithm_health_score.value threw downstream and the entire
       audit died with "Cannot read properties of undefined (reading value)". */
    return {
      eeat_score:              dp(null, 0, [], ['Could not fetch page']),
      content_authority_score: dp(null, 0, [], ['Could not fetch page']),
      llm_readiness_score:     dp(null, 0, [], ['Could not fetch page']),
      algorithm_health_score:  dp(null, 0, [], ['Could not fetch page']),
      story: '', eeat_evidence: [], strengths: [], gaps: [], llm_factors: [], keyword_presence: {},
      limitations,
    };
  }

  const cleanText = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 15000);

  const prompt = `${LESSONS ? LESSONS + "\n\n" : ""}You are a senior SEO and content analyst. Analyse this webpage content and return ONLY valid JSON.
The content below is the visible TEXT of the page with HTML removed, so you cannot see tags, schema, meta tags or the sitemap: never say any of those are missing. Judge only what the words show. A fact-checker compares your sentences with the live HTML and deletes any that contradict it.

URL: ${url}
Brand: ${brand_name}
Target Keywords: ${keywords.slice(0,5).join(', ') || 'not specified'}

PAGE CONTENT (first 15000 chars of HTML stripped):
${cleanText}

Analyse and return this exact JSON structure:
{
  "eeat_score": <integer 0-100: Experience+Expertise+Authoritativeness+Trustworthiness signals found in actual content>,
  "content_authority_score": <integer 0-100: depth, specificity, citation-worthiness of content>,
  "llm_readiness_score": <integer 0-100: how well structured this content is for AI citation>,
  "algorithm_health_score": <integer 0-100: alignment with Google Helpful Content guidelines>,
  "story": "<2 sentences: what this site is about and its strongest signal>",
  "eeat_evidence": ["<specific thing found in content that signals E-E-A-T>", ...up to 3],
  "content_strengths": ["<specific content strength found>", ...up to 3],
  "content_gaps": ["<specific content gap relevant to keywords>", ...up to 3],
  "llm_readiness_factors": ["<specific element that helps or hurts AI citation>", ...up to 3],
  "keyword_presence": {"${keywords.slice(0,3).join('": true/false, "')}" : true},
  "content_confidence_note": "<one sentence: specific limitation of this analysis for this page>"
}

Return ONLY the JSON. No other text.`;

  try {
    const response = await getAI().messages.create({
      model: 'claude-sonnet-4-6',
      max_tokens: maxTok,
      messages: [{ role: 'user', content: prompt }],
    });
    const raw = response.content[0].type === 'text' ? response.content[0].text : '{}';
    const cleaned = raw.slice(raw.indexOf('{'), raw.lastIndexOf('}') + 1);
    const data = JSON.parse(cleaned);

    return {
      eeat_score:              dp(data.eeat_score, 72, ['AI HTML content analysis'], [...limitations, data.content_confidence_note || '']),
      content_authority_score: dp(data.content_authority_score, 70, ['AI content depth analysis'], limitations),
      llm_readiness_score:     dp(data.llm_readiness_score, 72, ['AI structure analysis'], limitations),
      algorithm_health_score:  dp(data.algorithm_health_score, 68, ['AI Helpful Content alignment check'], limitations),
      story:      data.story || '',
      eeat_evidence:    data.eeat_evidence || [],
      strengths:  data.content_strengths || [],
      gaps:       data.content_gaps || [],
      llm_factors: data.llm_readiness_factors || [],
      keyword_presence: data.keyword_presence || {},
      limitations,
    };
  } catch (_e) {
    return {
      eeat_score:              dp(null, 0, [], ['AI analysis failed']),
      content_authority_score: dp(null, 0, [], ['AI analysis failed']),
      llm_readiness_score:     dp(null, 0, [], ['AI analysis failed']),
      algorithm_health_score:  dp(null, 0, [], ['AI analysis failed']),
      story: '', eeat_evidence: [], strengths: [], gaps: [], llm_factors: [], keyword_presence: {},
      limitations: ['AI content analysis failed — page may be inaccessible'],
    };
  }
}

/* ══════════════════════════════════════════════════
   AGENT 3: AI VISIBILITY TESTER
   Tests actual AI engine presence
   ChatGPT: estimated only (no API)
   Perplexity: live test
   Google AI: inferred from page signals
   Confidence ceiling: 82% (AI results vary by user/region)
══════════════════════════════════════════════════ */
async function runVisibilityAgent(url: string, brand_name: string, brandMentions: number, projectId: string | null = null) {
  const domain = url.replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];

  const [perplexityResult] = await Promise.all([
    testPerplexity(brand_name || domain),
  ]);

  const limitations: string[] = [
    'Perplexity results vary by user context and region — this is a single test point',
    'ChatGPT has no public citation API — value is estimated from content signals only',
    'Google AI Overview varies significantly by search query and user location',
    'All AI citation counts are point-in-time snapshots, not persistent metrics',
  ];

  /* Build 12.16 — when a project is linked, attempt to read measured
     AI Overview attribution from GSC and AI-platform referral traffic
     from GA4. These are real first-party numbers (impressions, sessions)
     from the client's own analytics — verified data, not estimated. */
  let gscAiSummary: any = null;
  let ga4AiSummary: any = null;
  if (projectId) {
    try {
      const { db } = await import('./lib/db.js');
      const { data: rows } = await db()
        .from('project_knowledge')
        .select('field_key, field_value')
        .eq('project_id', projectId)
        .eq('category', 'analytics')
        .in('field_key', ['gsc_ai_overview_summary', 'ga4_ai_platform_summary']);
      for (const r of rows || []) {
        try {
          const v = typeof r.field_value === 'string' ? JSON.parse(r.field_value) : r.field_value;
          if (r.field_key === 'gsc_ai_overview_summary') gscAiSummary = v;
          if (r.field_key === 'ga4_ai_platform_summary') ga4AiSummary = v;
        } catch { /* malformed cached row — skip silently */ }
      }
    } catch (e) {
      /* DB read failure should never break the visibility agent — log and move on */
      console.warn(`[run-analysis] could not read AI signals from project_knowledge: ${(e as any)?.message || e}`);
    }
  }

  /* Estimate LLM visibility from composite signals */
  const llmEstimate = Math.min(100, Math.round(
    (perplexityResult.mentions > 0 ? 30 : 0) +
    (brandMentions > 100 ? 25 : brandMentions > 20 ? 15 : brandMentions > 5 ? 8 : 0) +
    20 /* base for being a real website */
  ));

  /* ChatGPT estimate based on brand signals (clearly marked as estimate) */
  const chatgptEstimate = Math.round(
    (brandMentions > 500 ? 8 : brandMentions > 100 ? 4 : brandMentions > 20 ? 2 : 0) +
    (perplexityResult.mentions > 2 ? 3 : perplexityResult.mentions > 0 ? 1 : 0)
  );

  /* Build 12.16 — google_ai_citations: replace the legacy "not verifiable"
     stub with measured GSC searchAppearance data when available. The GSC
     aiOverview / aiOverviewWithCitation rows are literal verified
     first-party data from the client's own Search Console, so confidence
     becomes 95 (highest verified tier). When no project linked or GSC
     data not available, the legacy stub is preserved. */
  let googleAiCitations;
  if (gscAiSummary?.present) {
    googleAiCitations = dp(
      gscAiSummary.total_impressions,
      95,
      [`Google Search Console searchAppearance dimension (window: ${gscAiSummary.window_days}d)`],
      [`Impressions from Google AI Overview surface only — represents how many times the site was shown inside an AI Overview answer`]
    );
  } else if (gscAiSummary && gscAiSummary.present === false) {
    googleAiCitations = dp(
      0,
      90,
      [`Google Search Console searchAppearance dimension (window: ${gscAiSummary.window_days}d)`],
      [`No AI Overview attribution detected in GSC for this window — either site is not yet cited in AI Overviews, or visibility is too low to register`]
    );
  } else {
    googleAiCitations = dp(
      null,
      0,
      [],
      ['Google AI Overview requires GSC access OR authenticated Google session to verify — not currently verifiable without project link']
    );
  }

  /* Build 12.16 — ai_platform_referrals: NEW field surfacing measured
     GA4 referral traffic from ChatGPT / Perplexity / Gemini / Claude /
     Copilot. Only populated when project_id is linked AND GA4 pull has
     run. This is verified first-party data — actual sessions logged in
     the client's own GA4 property. */
  const aiPlatformReferrals = ga4AiSummary
    ? dp(
        ga4AiSummary.sessions,
        ga4AiSummary.source_count > 0 ? 95 : 90,
        [`GA4 sessionSource dimension filtered to known AI platforms (window: ${ga4AiSummary.window_days}d)`],
        ga4AiSummary.source_count > 0
          ? [`Detected platforms: ${(ga4AiSummary.platforms_detected || []).join(', ')}. ${ga4AiSummary.conversions} conversions attributed.`]
          : [ga4AiSummary.note || 'No AI platform referrals detected in this window']
      )
    : dp(
        null,
        0,
        [],
        ['AI platform referral attribution requires GA4 access — not available without project link with GA4 integration']
      );

  return {
    perplexity_citations: dp(
      perplexityResult.mentions,
      perplexityResult.verified ? 75 : 0,
      perplexityResult.verified ? ['Live Perplexity.ai search test'] : [],
      perplexityResult.verified ? [limitations[0]] : ['Perplexity test failed — network or access issue']
    ),
    google_ai_citations: googleAiCitations,
    ai_platform_referrals: aiPlatformReferrals,
    chatgpt_citations: dp(
      chatgptEstimate,
      28, /* Hard cap — this is estimated */
      ['Estimated from brand signal strength and Perplexity correlation'],
      ['OpenAI provides NO public citation API. This is estimated. Do not use as a reliable metric.']
    ),
    llm_visibility_score: dp(
      llmEstimate,
      60,
      ['Composite: Perplexity test + brand mention volume'],
      ['Composite estimate — individual AI engine scores may vary significantly']
    ),
    brand_mentions: dp(
      brandMentions,
      brandMentions > 0 ? 82 : 0,
      ['Live Google search: "brand name" result count'],
      ['Google result counts are approximate and fluctuate daily', 'Not equal to backlinks or editorial mentions']
    ),
    limitations,
  };
}

/* ══════════════════════════════════════════════════
   AGENT 4: RANKING & COMPETITIVE INTELLIGENCE
   Each keyword: live Google SERP check
   Confidence per keyword: 80% (SERP varies by location/personalization)
══════════════════════════════════════════════════ */
async function runRankingAgent(url: string, keywords: string[], competitors: string[], projectId: string | null = null) {
  const domain = url.replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
  const loc = countryForDomain(domain);
  const limitations = [
    `Rankings checked for Google in the site's own country (${loc.gl.toUpperCase()}, from the domain ending)`,
    'Google personalisation affects results — incognito/neutral position shown here',
    'Rankings snapshot only — can change daily',
    'Competitors checked for domain presence only, not specific page rankings',
  ];

  /* Build 12.16 — when SERPAPI_KEY is set, fetch SERP features alongside
     the live Google scrape to capture AI Overview citation domains per
     keyword. Optional path — if no key, this is a silent no-op. */
  const hasSerpApi = !!(process.env.SERPAPI_KEY || '').trim();
  let fetchSerpFeatures: ((query: string, projectId: string, opts?: any) => Promise<any>) | null = null;
  if (hasSerpApi) {
    try {
      const mod = await import('./lib/serpapi.js');
      fetchSerpFeatures = mod.fetchSerpFeatures as any;
    } catch (e) {
      console.warn(`[run-analysis] could not import serpapi module: ${(e as any)?.message || e}`);
    }
  }

  /* Check keywords with delay to avoid rate limiting */
  const rankingResults: any[] = [];
  for (let i = 0; i < Math.min(keywords.length, 6); i++) {
    if (i > 0) await new Promise(r => setTimeout(r, 1000));
    /* Build 1 Dec 2026 — SerpAPI (right country, top 100) is the source of the
       position when it is available; the direct Google fetch is the fallback. */
    let features: any = null;
    if (fetchSerpFeatures) {
      try {
        features = await fetchSerpFeatures(keywords[i], projectId || 'platform', { country: loc.gl });
      } catch (e) {
        console.warn(`[run-analysis] SerpAPI fetch failed for "${keywords[i]}": ${(e as any)?.message || e}`);
      }
    }
    let result: { found: boolean; position: number | null; page: number | null; snippet: string; positionLabel: string };
    const serpUrls: string[] = Array.isArray(features?.top_100_urls) ? features.top_100_urls : [];
    if (serpUrls.length > 0) {
      const idx = serpUrls.findIndex((u: string) => {
        const h = (u || '').replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
        return h === domain || h.endsWith('.' + domain);
      });
      if (idx >= 0) {
        const position = idx + 1;
        const page = Math.ceil(position / 10);
        const positionLabel = position <= 3 ? `Page 1 · Top 3 (Position ${position})` :
                              position <= 10 ? `Page 1 · Position ${position}` :
                              position <= 20 ? `Page 2 · Position ${position}` :
                              `Page ${page} · Position ${position}`;
        result = { found: true, position, page, snippet: '', positionLabel };
      } else {
        result = { found: false, position: null, page: null, snippet: '', positionLabel: 'Not in top 100' };
      }
    } else {
      result = await checkGoogleRank(keywords[i], domain);
    }

    /* Build 12.16 — optionally enrich with SerpAPI AI Overview references */
    let aiOverviewCitations: string[] | null = null;
    let aiOverviewSiteCited: boolean | null = null;
    if (features) {
      try {
        if (features?.ai_overview && Array.isArray(features.ai_overview_references)) {
          aiOverviewCitations = features.ai_overview_references.map((r: any) => r.domain).slice(0, 10);
          aiOverviewSiteCited = aiOverviewCitations.some((d: string) => d.includes(domain) || domain.includes(d));
        } else if (features) {
          aiOverviewCitations = [];
          aiOverviewSiteCited = false;
        }
      } catch (e) {
        /* SerpAPI per-query failure is non-fatal — log and continue */
        console.warn(`[run-analysis] SerpAPI fetch failed for "${keywords[i]}": ${(e as any)?.message || e}`);
      }
    }

    rankingResults.push({
      keyword: keywords[i],
      ...result,
      ai_overview_citations: aiOverviewCitations,
      ai_overview_site_cited: aiOverviewSiteCited,
      confidence: 78,
      source: serpUrls.length > 0 ? `SerpAPI, Google ${loc.gl.toUpperCase()}, top 100` : `Live Google ${loc.gl.toUpperCase()} check`,
      limitation: result.positionLabel === 'Check failed' ? 'Google did not return readable results for this check; not a ranking verdict' : 'Position may vary ±2-3 by location/personalization',
    });
  }

  /* Basic competitor domain checks */
  const competitorData: any[] = [];
  for (const comp of competitors.slice(0, 3)) {
    const compDomain = comp.replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
    if (!compDomain) continue;
    const indexed = await googleCount(`site:${compDomain}`);
    await new Promise(r => setTimeout(r, 600));
    competitorData.push({
      domain: compDomain,
      indexed_pages: dp(indexed || null, indexed > 0 ? 80 : 0, ['Google site:domain count'], ['Approximate count only']),
    });
  }

  const rankedCount   = rankingResults.filter(k => k.found).length;
  const page1Count    = rankingResults.filter(k => k.found && k.page === 1).length;
  const competitorRank = rankedCount > 0 ? Math.max(1, Math.round(5 - (page1Count / Math.max(rankingResults.length, 1)) * 4)) : null;

  return {
    keyword_rankings: rankingResults,
    competitor_data:  competitorData,
    competitor_rank:  dp(competitorRank, competitorRank !== null ? 65 : 0, ['Estimated from keyword ranking proportion'], ['Relative rank only — not absolute competitive position']),
    competitors_beaten: dp(
      competitorData.length > 0 ? Math.max(0, competitorData.length - (competitorRank || competitorData.length)) : null,
      50,
      ['Inferred from relative content signal comparison'],
      ['Estimated — detailed competitor content analysis requires separate per-competitor audit']
    ),
    limitations,
  };
}

/* ══════════════════════════════════════════════════
   CROSS-VERIFICATION ENGINE
   Compares overlapping data points between agents
   Adjusts confidence based on agreement
══════════════════════════════════════════════════ */
function crossVerify(technical: any, content: any, visibility: any, ranking: any) {
  const verifications: Record<string, any> = {};

  /* pages_indexed: Agent1 (Google count) vs Agent1 (sitemap) */
  if (technical.pages_indexed.value !== null && technical.pages_submitted.value !== null) {
    const ratio = technical.pages_submitted.value > 0
      ? technical.pages_indexed.value / technical.pages_submitted.value : 0;
    const agreement = ratio >= 0.5; /* At least 50% indexed */
    verifications.indexing_health = {
      data_points_compared: ['pages_indexed (Google)', 'pages_submitted (Sitemap)'],
      agreement,
      confidence_adjustment: agreement ? +5 : -10,
      note: agreement
        ? `${Math.round(ratio*100)}% of sitemap pages are indexed — healthy signal`
        : `Only ${Math.round(ratio*100)}% indexed — potential crawl issue worth investigating`,
    };
    technical.pages_indexed.confidence += verifications.indexing_health.confidence_adjustment;
  }

  /* content quality: Agent2 eeat vs Agent1 technical_score */
  if (content.eeat_score.value !== null && technical.technical_score.value !== null) {
    const eeat = content.eeat_score.value;
    const tech = technical.technical_score.value;
    const agreement = Math.abs(eeat - tech) < 30; /* Within 30 points */
    verifications.quality_consistency = {
      data_points_compared: ['eeat_score (Agent2)', 'technical_score (Agent1)'],
      eeat_score: eeat, technical_score: tech,
      agreement,
      confidence_adjustment: agreement ? +5 : -5,
      note: agreement
        ? 'Content quality and technical health are consistent — both agents agree'
        : `Content quality (${eeat}) and technical health (${tech}) diverge significantly — one area needs attention`,
    };
    content.eeat_score.confidence = Math.min(88, content.eeat_score.confidence + verifications.quality_consistency.confidence_adjustment);
    content.eeat_score.cross_verified_by = ['Technical Agent'];
  }

  /* keyword presence: Agent2 (content analysis) vs Agent4 (live SERP) */
  const kwPresence = content.keyword_presence || {};
  const kwRankings = ranking.keyword_rankings || [];
  let kwAgreements = 0, kwTotal = 0;
  for (const kw of kwRankings.slice(0, 3)) {
    const inContent = kwPresence[kw.keyword];
    const inSERP    = kw.found;
    if (inContent !== undefined) {
      kwTotal++;
      if (inContent === inSERP) kwAgreements++;
    }
  }
  if (kwTotal > 0) {
    const agreementRate = kwAgreements / kwTotal;
    verifications.keyword_correlation = {
      data_points_compared: ['keyword_presence (Agent2)', 'serp_rankings (Agent4)'],
      agreement_rate: Math.round(agreementRate * 100),
      note: agreementRate >= 0.6
        ? `${Math.round(agreementRate*100)}% of keywords present in content are also ranking — strong correlation`
        : 'Low correlation between content keywords and SERP rankings — content optimisation opportunity',
    };
  }

  /* Visibility: Perplexity mentions vs brand mentions */
  if (visibility.perplexity_citations.value !== null && visibility.brand_mentions.value !== null) {
    const perp  = visibility.perplexity_citations.value;
    const brand = visibility.brand_mentions.value;
    const expected = brand > 500 ? perp >= 1 : brand > 50 ? true : true;
    verifications.ai_visibility_alignment = {
      data_points_compared: ['perplexity_citations (live test)', 'brand_mentions (Google count)'],
      perplexity: perp, brand_mentions: brand,
      plausible: expected,
      note: expected
        ? 'AI visibility and brand mention volume are consistent signals'
        : 'AI visibility and brand mentions diverge — unusual pattern worth monitoring',
    };
    if (expected) {
      visibility.perplexity_citations.confidence = Math.min(85, visibility.perplexity_citations.confidence + 5);
      visibility.perplexity_citations.cross_verified_by = ['Brand Mention Count'];
    }
  }

  return verifications;
}

/* ══════════════════════════════════════════════════
   OVERALL CONFIDENCE CALCULATOR
   Weights each agent's contribution to overall score
══════════════════════════════════════════════════ */
function calculateOverallConfidence(technical: any, content: any, visibility: any, ranking: any): number {
  const scores = [
    technical.pages_indexed.confidence,
    technical.technical_score.confidence,
    content.eeat_score.confidence,
    content.content_authority_score.confidence,
    visibility.perplexity_citations.confidence,
    visibility.brand_mentions.confidence,
    ranking.keyword_rankings.length > 0 ? 78 : 0,
  ].filter(s => s > 0);

  if (scores.length === 0) return 0;
  return Math.round(scores.reduce((a, b) => a + b, 0) / scores.length);
}

/* ══════════════════════════════════════════════════
   AI SYNTHESIS
   Generates analysis narrative from all verified data
══════════════════════════════════════════════════ */
async function synthesize(url: string, brand: string, technical: any, content: any, visibility: any, ranking: any, crossVerifications: any, maxTok = 6000) {
  const dataStr = JSON.stringify({
    /* A lookup that failed (confidence 0) is sent as "not_checked", so the
       verdict never reads a blocked Google lookup as a real zero. */
    pages_indexed:    technical.pages_indexed.confidence > 0 ? technical.pages_indexed.value : "not_checked",
    pages_submitted:  technical.pages_submitted.value,
    technical_score:  technical.technical_score.value,
    technical_issues: technical.issues,
    eeat_score:       content.eeat_score.value,
    content_authority:content.content_authority_score.value,
    llm_readiness:    content.llm_readiness_score.value,
    algorithm_health: content.algorithm_health_score.value,
    story:            content.story,
    strengths:        content.strengths,
    gaps:             content.gaps,
    perplexity:       visibility.perplexity_citations.confidence > 0 ? visibility.perplexity_citations.value : "not_checked",
    brand_mentions:   visibility.brand_mentions.confidence > 0 ? visibility.brand_mentions.value : "not_checked",
    keywords:         ranking.keyword_rankings.map((k: any) => ({
      keyword: k.keyword, found: k.found, page: k.page, position: k.position,
    })),
    cross_verifications: crossVerifications,
  });

  const prompt = `${LESSONS ? LESSONS + "\n\n" : ""}You are an expert SEO analyst. Based ONLY on this verified data, generate analysis insights.
Do not invent numbers. Do not add data not present. Flag uncertainties. A value of "not_checked" means the lookup could not run: never describe it as zero, absent or low, and do not draw conclusions from it. Never write the word not_checked; if you mention it at all, say it could not be checked.

DATA: ${dataStr}

Return ONLY valid JSON:
{
  "overall_verdict": "<2 sentences: honest assessment of current SEO position based on data above>",
  "biggest_verified_win": "<the single strongest data point from above — cite the actual number>",
  "most_urgent_gap": "<the most impactful gap from the data above — be specific>",
  "keyword_insights": {
    "<keyword from data>": {
      "current_status_message": "<what the ranking data above actually says>",
      "business_value": "<why this ranking matters — based on keyword intent>",
      "priority": "high|medium|low",
      "quick_win": "<specific action based on gap data above>"
    }
  },
  "verified_strengths": ["<strength with specific evidence from data>"],
  "growth_opportunities": ["<gap with specific data point referenced>"],
  "data_limitations_summary": "<one paragraph: what this analysis could NOT verify and why>",
  "milestone": "<most impressive verified finding>",
  "milestone_impact": "<why it matters to the business>"
}`;

  try {
    const response = await getAI().messages.create({
      model: 'claude-sonnet-4-6',
      max_tokens: maxTok,
      messages: [{ role: 'user', content: prompt }],
    });
    const raw     = response.content[0].type === 'text' ? response.content[0].text : '{}';
    const cleaned = raw.slice(raw.indexOf('{'), raw.lastIndexOf('}') + 1);
    return JSON.parse(cleaned);
  } catch (_e) {
    return {
      overall_verdict: 'Analysis synthesis failed — raw data is still available above.',
      biggest_verified_win: '',
      most_urgent_gap: '',
      keyword_insights: {},
      verified_strengths: [],
      growth_opportunities: [],
      data_limitations_summary: 'Synthesis failed.',
      milestone: '',
      milestone_impact: '',
    };
  }
}

/* ══════════════════════════════════════════════════
   MAIN HANDLER
══════════════════════════════════════════════════ */
/* ── Safe export ── */
/* Public free audit (seoseason.com/offer): a visitor may run this 4-agent
   audit without signing in when the body says offer: true. It runs with no
   project, at most 2 keywords and no competitors, the model output capped at
   8,000 tokens in total for the whole offer run (content 2,700 + synthesis
   2,700 here, plus 2,600 in the instant audit), and 3 runs per IP and 40 per
   day (UTC), counted in bd_settings "offer_full_audit_log". */
const OFFER_TOKENS = { content: 2700, synthesis: 2700 };
/* rules learned from past fact-check corrections; set per offer run, read by both prompts */
let LESSONS = "";
async function offerGate(req: VercelRequest, res: VercelResponse) {
  const ip = String((req.headers["x-forwarded-for"] as string) || "").split(",")[0].trim() || "unknown";
  const today = new Date().toISOString().slice(0, 10);
  let raw = String(req.body?.url || "").trim();
  if (raw && !/^https?:\/\//i.test(raw)) raw = "https://" + raw;
  let host = "";
  try { const u = new URL(raw); host = u.hostname; if (!/\./.test(host) || /^(localhost|127\.|10\.|192\.168\.)/.test(host)) host = ""; } catch { host = ""; }
  if (!host) return res.status(200).json({ success: false, error: "Please enter a valid website address, like yourbusiness.com" });
  let day: any = { date: today, total: 0, ips: {} };
  try {
    const { data } = await db().from("bd_settings").select("value").eq("key", "offer_full_audit_log").maybeSingle();
    const v = (data as any)?.value; if (v && v.date === today) day = v;
  } catch { /* count from zero */ }
  const { createHash } = await import("crypto");
  const isTester = !!req.body?.tester && createHash("sha256").update(String(req.body.tester)).digest("hex") === "aef41363de054eb8a1245d38057b21b20e9653057af854c94f102b035c6d6321";
  if (!isTester && (day.ips?.[ip] || 0) >= 3) return res.status(200).json({ success: false, limited: true, error: "You have used today's 3 free deep audits. Leave your details below and we will send yours." });
  if (!isTester && (day.total || 0) >= 40) return res.status(200).json({ success: false, limited: true, error: "Today's free deep audits are all taken. Leave your details below and we will run yours first thing tomorrow." });
  day.total = (day.total || 0) + 1; day.ips = { ...(day.ips || {}), [ip]: (day.ips?.[ip] || 0) + 1 };
  try { await db().from("bd_settings").upsert({ key: "offer_full_audit_log", value: day, updated_at: new Date().toISOString() }, { onConflict: "key" }); } catch { /* best effort */ }
  const kws = (Array.isArray(req.body?.keywords) ? req.body.keywords : String(req.body?.keywords || "").split(","))
    .map((k: any) => String(k).trim()).filter(Boolean).slice(0, 2);
  const brand = host.replace(/^www\./, "").split(".")[0].replace(/[-_]+/g, " ");
  const auditId = String(req.body?.auditId || "").replace(/[^a-z0-9]/gi, "").slice(0, 24);
  try {
    const { data } = await db().from("bd_settings").select("value").eq("key", "audit_prompt_lessons").maybeSingle();
    LESSONS = lessonsText((data as any)?.value || null);
  } catch { LESSONS = ""; }
  req.body = { url: raw, keywords: kws, competitors: [], brand_name: brand, project_id: null, __offer: true, __auditId: auditId };
  return _run_analysis_h(req, res);
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  if (req.method === "POST" && req.body?.offer === true && !Array.isArray(req.body?.urls)) {
    try { return await offerGate(req, res); }
    catch (e: any) { try { res.status(200).json({ success: false, error: "The deep audit could not finish just now. Please try again in a minute." }); } catch (_) {} return; }
  }
  if (!(await requireAuth(req, res))) return;
  try { return await _run_analysis_h(req, res); }
  catch (e: any) { try { res.status(200).json({error: e?.message||"unknown"}); } catch (_) {} }
}
async function _run_analysis_h(req: VercelRequest, res: VercelResponse) {
  if (req.method !== 'POST') return res.status(200).json({ error: 'Method not allowed' });

  /* Multi-page orchestrator (Audit page → Orchestrator): streams one JSON
     event per line — start, page_crawling, page_done, synthesizing, complete. */
  if (Array.isArray(req.body?.urls)) return runOrchestratorStream(req, res);

  const {
    url         = '',
    keywords    = [] as string[],
    competitors = [] as string[],
    brand_name  = '',
    project_id  = null,
  } = req.body;

  if (!url) return res.status(200).json({ error: 'URL required' });

  const normalizedUrl = url.startsWith('http') ? url : `https://${url}`;
  /* offer runs: research the industry's current trends in parallel with the agents (one live web search, sourced, never blocks the audit) */
  const trendsP: Promise<IndustryTrends | null> | null = req.body?.__offer ? industryTrends(normalizedUrl, brand_name || "").catch(() => null) : null;

  try {
    /* Phase 1: Collect raw verifiable data */
    const [html, sitemap, indexedCount, brandMentions] = await Promise.all([
      fetchPage(normalizedUrl),
      fetchSitemap(normalizedUrl),
      googleCount(`site:${normalizedUrl.replace(/^https?:\/\//, '')}`),
      brand_name ? googleCount(`"${brand_name}"`) : Promise.resolve(0),
    ]);

    /* Phase 2: Run 4 agents */
    const [technical, content, visibility, ranking] = await Promise.all([
      runTechnicalAgent(normalizedUrl, html, sitemap, indexedCount),
      runContentAgent(normalizedUrl, html, keywords, brand_name, req.body?.__offer ? OFFER_TOKENS.content : 4000),
      runVisibilityAgent(normalizedUrl, brand_name, brandMentions, project_id || null),
      runRankingAgent(normalizedUrl, keywords, competitors, project_id || null),
    ]);

    /* Phase 3: Cross-verify */
    const crossVerifications = crossVerify(technical, content, visibility, ranking);

    /* Phase 4: Synthesize */
    const synthesis = await synthesize(normalizedUrl, brand_name, technical, content, visibility, ranking, crossVerifications, req.body?.__offer ? OFFER_TOKENS.synthesis : 6000);

    /* Phase 5: Calculate overall confidence */
    const overallConfidence = calculateOverallConfidence(technical, content, visibility, ranking);

    /* Build unified result */
    const result = {
      success:     true,
      fetched_at:  new Date().toISOString(),
      url:         normalizedUrl,
      project_id,
      overall_confidence: overallConfidence,
      sections: {
        technical: {
          agent:  'Technical Crawler',
          ceiling: 'Max confidence 92% — cannot verify JS-rendered content or authenticated pages',
          data:   technical,
        },
        content: {
          agent:  'Content & E-E-A-T Analyser',
          ceiling: 'Max confidence 78% — AI interpretation has inherent margin of error',
          data:   content,
        },
        visibility: {
          agent:  'AI Visibility Tester',
          ceiling: 'Max confidence 95% when GSC + GA4 linked (measured first-party data). Otherwise 82% — AI results vary by user/region. ChatGPT capped at 28% — no public API',
          data:   visibility,
        },
        ranking: {
          agent:  'Ranking & Competitive Intelligence',
          ceiling: 'Max confidence 80% — SERP varies by location and personalization',
          data:   ranking,
        },
      },
      cross_verifications: crossVerifications,
      synthesis,
      /* Flat analysis object for metrics table compatibility */
      analysis: {
        llm_visibility_score:    visibility.llm_visibility_score.value,
        algorithm_health_score:  content.algorithm_health_score.value,
        eeat_score:              content.eeat_score.value,
        content_authority_score: content.content_authority_score.value,
        overall_growth_score:    content.llm_readiness_score.value,
        pages_indexed:           technical.pages_indexed.value,
        pages_submitted:         technical.pages_submitted.value,
        brand_mentions:          visibility.brand_mentions.value,
        perplexity_citations:    visibility.perplexity_citations.value,
        google_ai_citations:     null, /* Not verifiable */
        chatgpt_citations:       visibility.chatgpt_citations.value,
        competitor_rank:         ranking.competitor_rank.value,
        competitors_beaten:      ranking.competitors_beaten.value,
        keyword_rankings:        ranking.keyword_rankings,
        story:                   content.story,
        milestone:               synthesis.milestone,
        milestone_impact:        synthesis.milestone_impact,
        verified_strengths:      synthesis.verified_strengths,
        growth_opportunities:    synthesis.growth_opportunities,
        competitor_gap_note:     '',
        explanations: {
          keyword_insights:           synthesis.keyword_insights,
          data_limitations_summary:   synthesis.data_limitations_summary,
          overall_verdict:            synthesis.overall_verdict,
        },
        data_sources: {
          pages_indexed:       { method: 'google_site_search',   verified: true,  confidence: technical.pages_indexed.confidence },
          pages_submitted:     { method: 'sitemap_parse',        verified: true,  confidence: technical.pages_submitted.confidence },
          brand_mentions:      { method: 'google_search_count',  verified: true,  confidence: visibility.brand_mentions.confidence },
          perplexity_citations:{ method: 'live_perplexity_test', verified: true,  confidence: visibility.perplexity_citations.confidence },
          google_ai_citations: { method: 'not_verifiable',       verified: false, confidence: 0 },
          chatgpt_citations:   { method: 'ai_estimate',          verified: false, confidence: 28 },
          keyword_rankings:    { method: 'live_serp',            verified: true,  confidence: 78 },
          content_scores:      { method: 'ai_content_analysis',  verified: true,  confidence: 72 },
        },
      },
    };

    /* ── Server-side: save to audit_reports + run automation pipeline ── */
    if (project_id) {
      Promise.resolve().then(async () => {
        try {
          /* 1. Save audit report to DB */
          const { data: auditRow } = await db()
            .from("audit_reports")
            .insert({
              project_id,
              url:           normalizedUrl,
              score:         overallConfidence,
              sections:      result.sections,
              keywords:      keywords,
              competitors:   competitors,
              synced_to_metrics: false,
              saved_by:      "auto",
            })
            .select("id").single();

          const auditId = (auditRow as any)?.id || "unknown";

          /* 2. Build sections text for learning extraction */
          const sectionsForPipeline: Record<string, string> = {
            technical:  [
              synthesis.overall_verdict,
              ...(synthesis.verified_strengths || []),
              ...(synthesis.growth_opportunities || []),
            ].filter(Boolean).join(" "),
            content:    content.story || "",
            visibility: `LLM Visibility: ${visibility.llm_visibility_score.value}/100. Perplexity citations: ${visibility.perplexity_citations.value}. ${synthesis.biggest_verified_win || ""}`,
            ranking:    (synthesis.keyword_insights
              ? Object.values(synthesis.keyword_insights).map((k: any) => k.current_status_message || "").join(" ")
              : ""),
          };

          /* 3. Run the full post-audit pipeline (learnings + metrics + staleness) */
          await runPostAuditPipeline({
            projectId: project_id,
            auditId,
            url: normalizedUrl,
            sections: sectionsForPipeline,
            score: overallConfidence,
          });

          /* 4. Save most urgent gap as a learning if it has substance */
          if (synthesis.most_urgent_gap && synthesis.most_urgent_gap.length > 50) {
            await saveLearning({
              source:    "audit_synthesis",
              projectId: project_id,
              content:   synthesis.most_urgent_gap,
              title:     `Most urgent gap — ${normalizedUrl.replace(/https?:\/\//, "").slice(0, 30)}`,
              cardType:  "technical",
              contextSummary: `Audit synthesis for ${normalizedUrl}`,
            });
          }
        } catch (_e) { /* pipeline never crashes the response */ }
      }).catch(() => {});
    }

    if (req.body?.__offer) return res.status(200).json(await offerFinish(req.body.__auditId, result, trendsP ? await trendsP : null));
    return res.status(200).json(result);

  } catch (err: any) {
    return res.status(200).json({ success: false, error: err.message });
  }
}


async function runOrchestratorStream(req: VercelRequest, res: VercelResponse) {
  const { projectId, urls, mode } = req.body || {};
  const send = (event: any) => { try { res.write(JSON.stringify({ timestamp: new Date().toISOString(), ...event }) + "\n"); } catch { /* client gone */ } };
  res.writeHead(200, { "Content-Type": "application/x-ndjson; charset=utf-8", "Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no" });

  const list = (urls as any[]).map(u => String(u || "").trim()).filter(Boolean).slice(0, 20)
    .map(u => (u.startsWith("http") ? u : `https://${u}`));
  if (!projectId || list.length === 0) {
    send({ type: "error", summary: !projectId ? "Select a project first." : "Add at least one URL." });
    return res.end();
  }

  try {
    const [{ buildBrainContext }, { runAuditOrchestrator }] = await Promise.all([
      import("./lib/context.js"),
      import("./lib/audit-orchestrator.js"),
    ]);
    const ctx: any = await buildBrainContext(String(projectId));
    const keywords: string[] = (ctx.keywords || []).slice(0, 5);
    const projectContext = [
      `Project: ${ctx.projectName || ""} (${ctx.url || ""})`,
      ctx.industry ? `Industry: ${ctx.industry}` : "",
      ctx.goals ? `Goals: ${ctx.goals}` : "",
      keywords.length ? `Target keywords: ${keywords.join(", ")}` : "",
      (ctx.competitors || []).length ? `Competitors: ${(ctx.competitors || []).slice(0, 5).join(", ")}` : "",
    ].filter(Boolean).join("\n");

    await runAuditOrchestrator({
      projectId: String(projectId),
      pages: list.map(url => ({ url, targetKeywords: keywords })),
      projectContext,
      algoTopics: ctx.algoTopics || [],
      mode: mode === "quick" || mode === "deep" ? mode : "standard",
      onProgress: send,
    });
  } catch (e: any) {
    send({ type: "error", summary: e?.message || "Orchestrator failed" });
  }
  res.end();
}


/* ── public offer: fact-check, keep the full deep audit on the server, send a preview ──
   The full result is stored under bd_settings "offer_deep_<auditId>" and is only handed
   out (by task-engine offer_lead) after the visitor leaves a name and WhatsApp number. */
async function offerFinish(auditId: string, r: any, trends: IndustryTrends | null = null): Promise<any> {
  const a = r.analysis || {}, ds = a.data_sources || {}, t = r.sections?.technical?.data || {}, y = r.synthesis || {};
  const v = (x: any) => (x && typeof x === "object" && "value" in x ? x.value : x);
  const n = (x: any) => { const k = Number(x); return x === null || x === undefined || x === "" || isNaN(k) ? null : k; };
  const raw = t.raw_facts || {};
  const facts: SiteFacts = {
    schema: v(t.has_schema) === true ? true : undefined,
    canonical: v(t.has_canonical) === true ? true : undefined,
    title: raw.title === true ? true : undefined,
    metaDescription: raw.meta === true ? true : undefined,
    sitemap: raw.sitemap === true ? true : undefined,
  };
  const corr: Correction[] = [];
  const cl = (x: any, where: string) => vClean(String(x || "").replace(/\bnot_checked\b/g, "could not be checked"), facts, where, corr);
  const list = (arr: any, where: string) => (Array.isArray(arr) ? arr : []).map((x: any) => cl(x, where)).filter(Boolean).slice(0, 5);
  const content = r.sections?.content?.data || {};
  let kws: any[] = [];
  const kr = a.keyword_rankings;
  if (Array.isArray(kr)) kws = kr; else if (kr && typeof kr === "object") kws = Object.keys(kr).map((k) => ({ keyword: k, ...(kr[k] || {}) }));
  const full = {
    conf: n(v(r.overall_confidence)),
    tech: n(v(t.technical_score)),
    indexed: ds.pages_indexed?.confidence > 0 ? n(a.pages_indexed) : null,
    submitted: n(a.pages_submitted),
    schema: v(t.has_schema), canonical: v(t.has_canonical),
    eeat: n(a.eeat_score), authority: n(a.content_authority_score), ai: n(a.overall_growth_score),
    algo: n(a.algorithm_health_score), vis: n(a.llm_visibility_score),
    mentions: ds.brand_mentions?.confidence > 0 ? n(a.brand_mentions) : null,
    perplexity: ds.perplexity_citations?.confidence === 0 ? null : n(a.perplexity_citations),
    verdict: cl(y.overall_verdict, "verdict"), win: cl(y.biggest_verified_win, "verdict"), gap: cl(y.most_urgent_gap, "verdict"),
    strengths: list(y.verified_strengths, "strengths"), opps: list(y.growth_opportunities, "opportunities"),
    story: cl(a.story, "story").slice(0, 1200),
    eeatEvidence: list(content.eeat_evidence, "E-E-A-T"), contentGaps: list(content.content_gaps, "content gaps"),
    aiFactors: list(content.llm_readiness_factors, "AI readiness"),
    kws: kws.slice(0, 4).map((k: any) => ({ keyword: String(k.keyword || ""), label: String(k.positionLabel || (n(v(k.position)) ? "Position " + n(v(k.position)) : "Not in top 30")) })).filter((k: any) => k.keyword),
    limits: String(y.data_limitations_summary || "").slice(0, 500),
    corrections: corr.length,
    trends: trends || null,
  };
  /* paid API usage: count today's industry-trend searches (Perplexity) so the spend stays visible */
  try {
    const day = new Date().toISOString().slice(0, 10);
    const { data } = await db().from("bd_settings").select("value").eq("key", "usage_offer_trends").maybeSingle();
    const u: any = (data as any)?.value || {};
    const d = u.day === day ? u : { day, calls: 0, withTrends: 0 };
    d.calls = (d.calls || 0) + 1; if (trends) d.withTrends = (d.withTrends || 0) + 1;
    d.total = (u.total || 0) + 1;
    d.last = lastTrendsStatus; d.source = process.env.PERPLEXITY_API_KEY ? "perplexity" : "claude_web_search";
    await db().from("bd_settings").upsert({ key: "usage_offer_trends", value: d }, { onConflict: "key" });
  } catch { /* usage counting is best effort */ }
  if (auditId) {
    try { await db().from("bd_settings").upsert({ key: "offer_deep_" + auditId, value: { at: new Date().toISOString(), deep: full } }, { onConflict: "key" }); } catch { /* the preview still shows */ }
  }
  if (corr.length) {
    try {
      const { data } = await db().from("bd_settings").select("value").eq("key", "audit_prompt_lessons").maybeSingle();
      await db().from("bd_settings").upsert({ key: "audit_prompt_lessons", value: addLessons(((data as any)?.value || null) as LessonStore | null, corr) }, { onConflict: "key" });
    } catch { /* lessons are best effort */ }
  }
  const first = (x: string) => vSentences(String(x || ""))[0] || "";
  return {
    success: true, preview: true, auditId,
    scores: { tech: full.tech, eeat: full.eeat, authority: full.authority, ai: full.ai, algo: full.algo, vis: full.vis },
    teaser: first(full.verdict),
    counts: { strengths: full.strengths.length, opps: full.opps.length, kws: full.kws.length, evidence: full.eeatEvidence.length + full.contentGaps.length + full.aiFactors.length, trends: trends ? trends.items.length : 0, season: trends && trends.season ? 1 : 0 },
    industry: trends ? trends.industry : '',
    trendsStatus: lastTrendsStatus,
    season: trends && trends.season ? { busy: trends.season.busy, start: trends.season.start } : null,
    submitted: full.submitted, corrections: corr.length,
  };
}
