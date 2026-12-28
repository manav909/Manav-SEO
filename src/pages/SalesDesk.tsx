/* ════════════════════════════════════════════════════════════════
   /sales-desk : Indi IT sales desk (Manav, 16 Dec 2026)
   Phone-first desk for the team that answers the Meta ad leads on the
   WhatsApp Business number. Today shows who to answer first, one lead at a
   time, with the message ready and one tap to open that chat in WhatsApp.
   Leads: search by name, business, city or the last digits of the number.
   Check: paste or share a chat and get the stage, the close chance and the
   exact reply, saved to the lead. Playbook: scenarios, method, calls,
   follow-ups, practice. Team (Manav): people, assignments, report.
   Data: api/control.ts desk_* (api/lib/sales-desk.ts).
═══════════════════════════════════════════════════════════════ */
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import * as C from './salesdesk/content';
import { CSS } from './salesdesk/styles';

type Lead = Record<string, any>;
type Tab = 'today' | 'leads' | 'check' | 'book' | 'team' | 'fiverr' | 'work';
/* Phone bottom bar (Manav, 17 Dec 2026): his priority order Today, Leads, Fiverr, Work, Playbook, Progress. Check chat sits in
   the top bar beside the bell. Six short labels fit a 320 px phone; a seventh section would need to go in the top bar too. */
const MAIN_TABS: Tab[] = ['today', 'leads', 'fiverr', 'work', 'book', 'team'];

const STAGES: { k: string; label: string; tone: string }[] = [
  { k: 'new', label: 'New', tone: 'bad' },
  { k: 'talking', label: 'Talking', tone: 'run' },
  { k: 'check', label: 'Free check', tone: 'acc' },
  { k: 'offer', label: 'Offer sent', tone: 'warn' },
  { k: 'invoice', label: 'Invoice sent', tone: 'warn' },
  { k: 'call', label: 'Call', tone: 'bad' },
  { k: 'follow', label: 'Follow-up', tone: '' },
  { k: 'won', label: 'Won', tone: 'ok' },
  { k: 'lost', label: 'Closed', tone: '' },
];
const STAGE = Object.fromEntries(STAGES.map(s => [s.k, s]));

const STEPS: Record<string, string[]> = {
  new: ['Tap Open in WhatsApp and read their profile: business, website, city', 'Send the message (add one line about their business if you can see it)', 'Set the follow-up: in 4 hours'],
  talking: ['Read their last message first', 'Answer it in one line, then ask one question about their business (Playbook, Qualifying)', 'Got their website? Move the stage to Free check'],
  check: ['Do the free check: Google, Maps and their site (Playbook, Resources)', 'Send the top 3 issues in plain words, with one screenshot', 'Offer a 10-minute call or the plan here, then stage Offer sent'],
  offer: ['Send the $350 foundation in one message (Playbook, Price)', 'If they go quiet, ask which doubt it is: price, timing or the plan', 'A yes? Invoice in the same reply, then stage Invoice sent'],
  invoice: ['Check whether they paid or replied', 'Send the message', 'No reply in 12 hours: call them on WhatsApp', 'Paid: stage Won, send the kick-off and ask for access'],
  call: ['Call now on WhatsApp', 'No answer: send the message and offer two call times', 'After the call: write 2 lines of notes, then send the after-call message'],
  follow: ['Send the follow-up (Playbook, Follow-ups has the timing)', 'Set the next follow-up date', 'Day 7 and still silent: close politely, stage Closed'],
  won: ['Send the kick-off message and the access list', 'Daily progress, the video at the end', 'Ask for a Google review and a referral'],
  lost: ['Nothing to do. Reopen if they write again.'],
};

/* ── small helpers ── */
const last4 = (id: string) => String(id || '').slice(-4);
const hue = (s: string) => { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 360; return h; };
const nameOf = (l: Lead) => l.name || l.biz || l.place || ('Lead \u2026' + last4(l.id));
const initials = (l: Lead) => {
  const n = (l.name || l.biz || '').replace(/[^A-Za-zÀ-ɏ ]/g, ' ').trim();
  if (!n) { const pl = String(l.place || '').split(',')[0].replace(/[^A-Za-zÀ-ɏ ]/g, ' ').trim(); if (!pl) return ''; const q = pl.split(/\s+/); return ((q[0] || '')[0] + ((q[1] || '')[0] || '')).toUpperCase(); }
  const p = n.split(/\s+/); return ((p[0] || '')[0] + ((p[1] || '')[0] || '')).toUpperCase();
};
const phoneFmt = (id: string) => {
  const d = String(id || '');
  if (d.length === 11 && d[0] === '1') return '+1 (' + d.slice(1, 4) + ') ' + d.slice(4, 7) + '-' + d.slice(7);
  return '+' + d;
};
const ago = (iso?: string) => {
  if (!iso) return '';
  const m = Math.round((Date.now() - Date.parse(iso)) / 60000);
  if (m < 1) return 'just now'; if (m < 60) return m + ' min ago';
  const h = Math.round(m / 60); if (h < 24) return h + ' h ago';
  const d = Math.round(h / 24); return d + (d === 1 ? ' day ago' : ' days ago');
};
const whenTxt = (iso?: string) => {
  if (!iso) return '';
  const t = Date.parse(iso); const d = new Date(t);
  const diff = t - Date.now();
  const time = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  if (diff < 0) return 'due ' + ago(iso);
  if (diff < 20 * 36e5 && d.getDate() === new Date().getDate()) return 'today ' + time;
  return d.toLocaleDateString([], { weekday: 'short', day: 'numeric', month: 'short' }) + ' ' + time;
};
const waLink = (id: string, text?: string) => 'https://wa.me/' + String(id || '').replace(/\D/g, '') + (text ? '?text=' + encodeURIComponent(text) : '');
const band = (p?: number) => (p === undefined || p === null) ? '' : p >= 70 ? 'Hot' : p >= 40 ? 'Warm' : p >= 15 ? 'Cool' : 'Cold';

/* The lead's own clock: from the time zone the scan saved, else from the state in their place name. */
const STATE_TZ: Record<string, string> = { AL: 'America/Chicago', AK: 'America/Anchorage', AZ: 'America/Phoenix', AR: 'America/Chicago', CA: 'America/Los_Angeles', CO: 'America/Denver', CT: 'America/New_York', DE: 'America/New_York', FL: 'America/New_York', GA: 'America/New_York', HI: 'Pacific/Honolulu', ID: 'America/Boise', IL: 'America/Chicago', IN: 'America/Indiana/Indianapolis', IA: 'America/Chicago', KS: 'America/Chicago', KY: 'America/New_York', LA: 'America/Chicago', ME: 'America/New_York', MD: 'America/New_York', MA: 'America/New_York', MI: 'America/Detroit', MN: 'America/Chicago', MS: 'America/Chicago', MO: 'America/Chicago', MT: 'America/Denver', NE: 'America/Chicago', NV: 'America/Los_Angeles', NH: 'America/New_York', NJ: 'America/New_York', NM: 'America/Denver', NY: 'America/New_York', NC: 'America/New_York', ND: 'America/Chicago', OH: 'America/New_York', OK: 'America/Chicago', OR: 'America/Los_Angeles', PA: 'America/New_York', RI: 'America/New_York', SC: 'America/New_York', SD: 'America/Chicago', TN: 'America/Chicago', TX: 'America/Chicago', UT: 'America/Denver', VT: 'America/New_York', VA: 'America/New_York', WA: 'America/Los_Angeles', WV: 'America/New_York', WI: 'America/Chicago', WY: 'America/Denver', DC: 'America/New_York' };
const REGION_TZ: [RegExp, string][] = [[/virginia/i, 'America/New_York'], [/california/i, 'America/Los_Angeles'], [/florida panhandle/i, 'America/Chicago'], [/florida/i, 'America/New_York'], [/texas/i, 'America/Chicago'], [/new york/i, 'America/New_York']];
function leadTz(l: Lead): string {
  if (l.tz) return l.tz;
  const p = String(l.place || '') + ' ' + String(l.biz || '');
  const m = p.match(/,\s*([A-Z]{2})\b/); if (m && STATE_TZ[m[1]]) return STATE_TZ[m[1]];
  for (const [re, tz] of REGION_TZ) if (re.test(p)) return tz;
  return '';
}
function theirTime(l: Lead): { text: string; tone: string; hint: string } | null {
  const tz = leadTz(l); if (!tz) return null;
  try {
    const now = new Date();
    const text = now.toLocaleTimeString('en-US', { timeZone: tz, hour: 'numeric', minute: '2-digit' }) + ' ' + now.toLocaleDateString('en-US', { timeZone: tz, weekday: 'short' });
    const h = Number(now.toLocaleString('en-US', { timeZone: tz, hour: 'numeric', hour12: false })) % 24;
    if (h >= 9 && h < 18) return { text, tone: 'ok', hint: 'Working hours: good time to call' };
    if (h >= 8 && h < 21) return { text, tone: 'warn', hint: 'Early or evening: message first, call only if they agree' };
    return { text, tone: 'bad', hint: 'Night there: message only, do not call' };
  } catch { return null; }
}

function urgency(l: Lead): { score: number; why: string; tone: string; kind: string } {
  const st = l.stage || 'new'; const now = Date.now();
  const p = (Number(l.prob) || 0) / 100;
  if (st === 'won' || st === 'lost') return { score: 0, why: st === 'won' ? 'Won. Look after the client.' : 'Closed.', tone: 'ok', kind: 'done' };
  if (l.missedCall && !l.noCall) return { score: 100 + p, why: 'They called and nobody answered. Call back now.', tone: 'bad', kind: 'call' };
  if (l.waiting === 'us' && st !== 'new') return { score: 82 + Math.min(12, (now - Date.parse(l.lastLeadAt || l.updatedAt || l.createdAt)) / 36e5) + p, why: 'They wrote ' + (ago(l.lastLeadAt) || 'last') + ' and are waiting for you.', tone: 'bad', kind: 'reply' };
  if (st === 'new') return { score: 88 + p, why: 'New lead. Reply within 5 minutes with one question.', tone: 'bad', kind: 'reply' };
  if (st === 'invoice') return { score: 86 + p, why: 'Invoice sent. Get it paid today.', tone: 'warn', kind: 'pay' };
  if (l.followAt && Date.parse(l.followAt) <= now) return { score: 70 + p, why: 'Follow-up ' + whenTxt(l.followAt) + '.', tone: 'warn', kind: 'follow' };
  if (st === 'call' && !l.noCall) return { score: 66 + p, why: 'A call is due.', tone: 'warn', kind: 'move' };
  if (st === 'offer') return { score: 60 + p, why: 'Offer sent. Find out which doubt is holding them.', tone: 'run', kind: 'move' };
  if (st === 'check') return { score: 58 + p, why: 'Their free check is due.', tone: 'run', kind: 'move' };
  if (l.followAt) return { score: 12 + p, why: 'Next follow-up ' + whenTxt(l.followAt) + '.', tone: 'run', kind: 'wait' };
  return { score: 30 + p, why: 'Waiting for their reply.', tone: 'run', kind: 'wait' };
}

function bestMessage(l: Lead): { text: string; en: string; src: string } {
  const ck = l.check; const ai = l.ai;
  const ckNew = ck && (!ai || Date.parse(ck.at) >= Date.parse(ai.at));
  if (ckNew && ck.reply) return { text: ck.reply, en: ck.replyEn || '', src: 'From the chat check ' + ago(ck.at) };
  if (ai && ai.msg) return { text: ai.msg, en: ai.msgEn || '', src: 'From the chat scan ' + ago(ai.at) };
  if (l.stage === 'call') return { text: C.AFTER_CALL, en: '', src: 'After-call script' };
  return l.lang === 'ES' ? { text: C.ES_Q, en: C.EN_Q, src: 'Opening script' } : { text: C.EN_Q, en: '', src: 'Opening script' };
}

/* The desk's own session (code by email, 30 days), kept on this phone */
type Sess = { token: string; email: string; owner: boolean; exp: number };
function getSess(): Sess | null { try { const s0 = JSON.parse(localStorage.getItem('sd_session') || 'null'); return s0 && s0.token && s0.exp > Date.now() ? s0 : null; } catch { return null; } }
function setSess(s0: Sess | null) { try { if (s0) localStorage.setItem('sd_session', JSON.stringify(s0)); else localStorage.removeItem('sd_session'); } catch { /* private mode */ } }
async function api(action: string, data: Record<string, any> = {}) {
  const h: Record<string, string> = { 'Content-Type': 'application/json' };
  const ss = getSess(); if (ss) h['x-desk-session'] = ss.token;
  const r = await fetch('/api/control', { method: 'POST', headers: h, body: JSON.stringify({ action, ...data }) });
  if ((r.status === 401 || r.status === 403) && !action.startsWith('desk_login')) { setSess(null); window.dispatchEvent(new Event('sd-signout')); }
  let j: any = {}; try { j = await r.json(); } catch { /* keep empty */ }
  if (!r.ok || j.error) throw new Error(j.error || 'Something went wrong (' + r.status + ')');
  return j;
}


/* ── Activity tracker: what each person does on the desk, for the owner's log ──
   Batched every few seconds and sent with keepalive, so a tap that opens WhatsApp is still recorded. */
let ACTQ: any[] = []; let actT: any = null; let CUR_LEAD = '';
/* where the person is on the desk (a lead card, a Fiverr buyer, a work video), so a download in the log leads back there */
let CUR_SRC = '';
const actSeen: Record<string, number> = {};
function act(kind: string, lead = '', what = '', extra?: { src?: string; url?: string }) {
  ACTQ.push({ kind, lead, what: String(what).slice(0, 200), ...(extra || {}) });
  if (!actT) actT = setTimeout(flushAct, 4000);
}
function flushAct() {
  if (actT) { clearTimeout(actT); actT = null; }
  if (!ACTQ.length) return;
  const items = ACTQ.splice(0, 30); const ss = getSess(); if (!ss) return;
  try { fetch('/api/control', { method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json', 'x-desk-session': ss.token }, body: JSON.stringify({ action: 'desk_act', items }) }).catch(() => { /* best effort */ }); } catch { /* ignore */ }
}
function copy(text: string, say: (s: string) => void) {
  act('copy', CUR_LEAD, 'Copied: ' + String(text).slice(0, 80));
  try { navigator.clipboard.writeText(text).then(() => say('Copied'), () => say('Copy failed: press and hold to copy')); }
  catch { say('Copy failed: press and hold to copy'); }
}

/* ── icons (simple line icons, drawn here) ── */
const PATHS: Record<string, string> = {
  today: 'M4 13h4l2 3h4l2-3h4M4 13l2.5-7h11l2.5 7v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z',
  fiverr: 'M15 3h-3a4 4 0 0 0-4 4v2H5v4h3v8h4v-8h3l1-4h-4V7.5a.5.5 0 0 1 .5-.5H15zM19 9v12',
  leads: 'M16 19v-1a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1M9.5 10a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M21 19v-1a4 4 0 0 0-3-3.9M16 3.1a3.5 3.5 0 0 1 0 6.8',
  check: 'M21 12a8 8 0 0 1-11.8 7L4 20l1-4.6A8 8 0 1 1 21 12zM8.5 12l2.3 2.3L15.5 9.6',
  book: 'M4 5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2zM4 20a2 2 0 0 0 2 1h13v-3M8 7h7M8 11h5',
  team: 'M4 20V10M10 20V4M16 20v-8M22 20H2',
  back: 'M15 18l-6-6 6-6',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4',
  copy: 'M9 9h10v11H9zM5 15V4h10',
  done: 'M5 12.5l4.5 4.5L19 7.5',
  send: 'M21 3L3 10.5l7 2.5 2.5 7zM21 3l-11 10',
  plus: 'M12 5v14M5 12h14',
  phone: 'M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2',
  screen: 'M3 5h18v11H3zM8 20h8M12 16v4',
  image: 'M4 5h16v14H4zM4 15l4-4 4 4 3-3 5 5M15 9.5a1 1 0 1 0 0-.1',
  video: 'M4 6h11v12H4zM15 10l5-3v10l-5-3',
  doc: 'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6',
  close: 'M6 6l12 12M18 6L6 18',
  more: 'M5 12h.01M12 12h.01M19 12h.01M4 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0M11 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0M18 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0',
  down: 'M12 4v11M7 10l5 5 5-5M5 20h14',
  bell: 'M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15zM10 20a2 2 0 0 0 4 0',
  chat: 'M21 12a8 8 0 0 1-11.6 7.1L4 20l1.1-4.7A8 8 0 1 1 21 12z',  ext: 'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6',
};
function Ico({ n, s = 22 }: { n: string; s?: number }) {
  return <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={PATHS[n] || ''} /></svg>;
}

/* ── materials: show on screen during a call, or send in the chat ── */
const KIND: Record<string, { label: string; ico: string }> = { image: { label: 'Image', ico: 'image' }, video: { label: 'Video', ico: 'video' }, pdf: { label: 'PDF', ico: 'doc' }, doc: { label: 'Document', ico: 'doc' }, ppt: { label: 'Slides', ico: 'screen' }, page: { label: 'Web page', ico: 'ext' } };
function kindOf(it: any): string {
  const u = String(it.u || it.url || '');
  const byFile = /\.(png|jpe?g|webp|gif|mp4|pdf|pptx?|docx?)(\?|$)/i.test(u);
  if (!byFile && it.kind && KIND[it.kind]) return it.kind;
  if (/\.(png|jpe?g|webp|gif)(\?|$)/i.test(u)) return 'image';
  if (/youtube\.com|youtu\.be|\.mp4(\?|$)/i.test(u)) return 'video';
  if (/\.pdf(\?|$)/i.test(u)) return 'pdf';
  if (/docs\.google\.com\/presentation|\.pptx?(\?|$)/i.test(u)) return 'ppt';
  if (/docs\.google\.com\/document|\.docx?(\?|$)/i.test(u)) return 'doc';
  return 'page';
}
function embedUrl(u: string): string {
  const yt = u.match(/(?:youtube\.com\/(?:watch\?v=|shorts\/)|youtu\.be\/)([\w-]{6,})/);
  if (yt) return 'https://www.youtube.com/embed/' + yt[1];
  if (/drive\.google\.com\/file\/d\//.test(u)) return u.replace(/\/(view|edit)[^]*$/, '/preview');
  if (/docs\.google\.com\/(document|presentation|spreadsheets)\//.test(u)) return u.replace(/\/(edit|view|pub)[^]*$/, '/preview');
  return u;
}
/* Most sites (Google Search, Maps, business sites) refuse to be shown inside another page, so only
   these preview in the viewer; everything else opens in a new tab. */
function canEmbed(it: any): boolean {
  const u = String(it.u || ''); const k = kindOf(it);
  if (/\.(pptx?|docx?)(\?|$)/i.test(u)) return false;
  if (k === 'image' || k === 'video') return true;
  if (/^https:\/\/(www\.)?seoseason\.com\//.test(u)) return true;
  if (/drive\.google\.com\/file\/d\/|docs\.google\.com\/(document|presentation|spreadsheets)\//.test(u)) return true;
  if (/\.pdf(\?|$)/i.test(u)) return true;
  return false;
}
/* A file the team can keep on the phone: our own videos, PDFs, decks and pictures download with a
   readable name (the server names lead videos after their title). Pages and outside links do not. */
function dlUrl(it: any): string {
  const u = String(it.u || '');
  if (!/^https:\/\/(www\.)?seoseason\.com\/(m|desk-media)\/[^?#]+\.(mp4|pdf|png|jpe?g|pptx?)$/i.test(u)) return '';
  return u + '?dl=1';
}
/* Our large files (walkthrough videos) are served in byte ranges of a few MB, so a whole-file fetch asks range by range. */
async function fetchWhole(u: string): Promise<Blob> {
  const bufs: ArrayBuffer[] = []; let a = 0, tot = 0, type = '';
  do {
    const r = await fetch(u, { cache: 'no-store', headers: { Range: 'bytes=' + a + '-' } });
    if (r.status !== 206 && r.status !== 200) throw new Error('fetch ' + r.status);
    if (/text\/html/.test(r.headers.get('Content-Type') || '')) throw new Error('got a page, not the file');
    type = (r.headers.get('Content-Type') || type).split(';')[0];
    const b = await r.arrayBuffer(); bufs.push(b);
    tot = r.status === 200 ? b.byteLength : parseInt((r.headers.get('Content-Range') || '').split('/')[1], 10);
    a += b.byteLength;
  } while (a < tot && bufs.length < 40);
  return new Blob(bufs, { type });
}
async function saveWhole(it: any) {
  act('download', CUR_LEAD, 'Downloaded ' + dlName(it), { src: CUR_SRC, url: String(it.u || '') }); flushAct();
  try {
    const blob = await fetchWhole(String(it.u || ''));
    const url = URL.createObjectURL(blob); const l = document.createElement('a');
    l.href = url; l.download = dlName(it); document.body.appendChild(l); l.click(); l.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  } catch { window.open(dlUrl(it), '_blank', 'noopener'); }
}
function dlName(it: any): string {
  const u = String(it.u || ''); const ext = (u.match(/\.([a-z0-9]+)$/i) || [, 'file'])[1];
  if (/\/desk-media\//.test(u)) return (u.split('/').pop() || 'file');
  const base = String(it.t || 'file').replace(/\([^)]*\)/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'file';
  return base + '.' + ext;
}
function libFor(meta: any, l?: Lead): any[] {
  const out: any[] = [];
  (l?.docs || []).forEach((d: any) => d.url && out.push({ t: d.title, u: d.url, w: d.when, msg: d.msg, msgEn: d.msgEn, en: d.en, kind: 'page', g: 'Made for this lead', mine: true }));
  [...(meta?.lib || []), ...(meta?.res || []), ...C.RES].forEach((r: any) => { if (r.u && /^https:\/\//.test(r.u) && !out.some(o => o.u === r.u)) out.push(r); });
  return out;
}
/* What to show or send THIS lead, from what they said. Order: pages made for them, what the chat check
   or scan picked (with the reason), then rules from their stage, language and doubts. Before we know the
   business, pictures read like a template, so the desk says to ask first instead. */
const NOT_BUYER = /shopper|job seeker|accidental|vendor|no business need|seller/i;
function langOk(it: any, lang: string, lib: any[] = []): boolean {
  const u = String(it.u || '');
  if (lang === 'ES') { if (/-en\./.test(u)) { const es = u.replace(/-en\./, '-es.'); return !lib.some((x: any) => x.u === es); } return true; }
  return !/-es\./.test(u) && !/espa[nñ]ol/i.test(String(it.t || ''));
}
/* Have they written back after our first message? Until then, many people do not open pictures or
   files from a number they have not saved, so the desk sends words first. */
function repliedOf(l: Lead): boolean {
  const c: any[] = Array.isArray(l.chat) ? l.chat : [];
  if (c.length) { const firstUs = c.findIndex(m => m.f === 'us'); return firstUs >= 0 && c.slice(firstUs + 1).some(m => m.f === 'them'); }
  return !['new', 'follow'].includes(l.stage || 'new') || !!l.biz || !!l.site;
}
/* What this lead was already sent (Send taps on the desk, and what the chat scan saw). */
function sentOf(l: Lead | undefined, it: any): any {
  const list: any[] = (l && Array.isArray(l.sent)) ? l.sent : [];
  const u = String(it.u || ''); const t = String(it.t || '').toLowerCase();
  return list.slice().reverse().find((x: any) => (u && x.u === u) || (!x.u && t && x.t && t.includes(String(x.t).toLowerCase().slice(0, 30))));
}
const dayTxt = (iso: string) => new Date(iso).toLocaleDateString([], { day: 'numeric', month: 'short' });
function pickFor(meta: any, l: Lead): { items: any[]; note: string } {
  const r0 = pickFor0(meta, l);
  const marked = r0.items.map((it: any) => ({ ...it, sent: sentOf(l, it) }));
  const fresh = marked.filter((it: any) => !it.sent), done = marked.filter((it: any) => it.sent);
  return { items: fresh, note: r0.note || (done.length && !fresh.length ? 'Everything for this stage was already sent (see Sent so far below). New material is made for this lead in the cloud, or ask for something below.' : '') };
}
function pickFor0(meta: any, l: Lead): { items: any[]; note: string } {
  const full = libFor(meta); const lib = full.filter((it: any) => langOk(it, l.lang, full));
  const byU = (re: RegExp) => { const es = l.lang === 'ES'; const all = lib.filter((it: any) => re.test(String(it.u))); return all.find((it: any) => es ? /-es\./.test(it.u) : true) || all[0]; };
  const out: any[] = []; const add = (it: any, why: string) => { if (it && !out.some(o => o.u === it.u)) out.push({ ...it, why }); };
  (l.docs || []).forEach((d: any) => d.url && add({ t: d.title, u: d.url, msg: d.msg, msgEn: d.msgEn, en: d.en, kind: 'page', g: 'Made for this lead', mine: true }, d.when || 'Made for this lead'));
  if (l.stage === 'lost' || l.stage === 'won' || NOT_BUYER.test(String(l.biz || ''))) return { items: out, note: out.length ? '' : (l.stage === 'won' ? 'Won. Send the delivery video when the work is done.' : 'Closed lead: nothing to send.') };
  const all = [...libFor(meta)];
  (l.picks || []).forEach((p: any) => { const it = all.find((x: any) => x.u === p.u) || (l.docs || []).map((d: any) => ({ t: d.title, u: d.url, msg: d.msg, msgEn: d.msgEn, en: d.en, kind: 'page' })).find((d: any) => d.u === p.u); add(it && p.msg ? { ...it, msg: p.msg, msgEn: p.msgEn || it.msgEn } : it, p.why); });
  if (out.length) return { items: out, note: '' };
  const said = (l.chat || []).filter((m: any) => m.f === 'them').map((m: any) => m.t).join(' ').toLowerCase() + ' ' + String(l.ai?.why || '').toLowerCase();
  const doubt = String(l.check?.doubt || l.ai?.doubt || '').toLowerCase();
  const known = !!(l.biz || l.site);
  const price = /price|cost|how much|cu[aá]nto|precio|\$/.test(said) || /price|cost|expensive|budget/.test(doubt);
  if (/chatgpt|\bai\b|artificial/.test(said + ' ' + doubt)) add(byU(/ai-picks-from-maps/), 'They mentioned AI: shows why Google Maps decides what ChatGPT and Google AI recommend.');
  if (/trust|scam|real|legit|proof|results/.test(doubt)) add(byU(/local-search-statistics/), 'They doubt it works: every fact links to the original study.');
  const replied = repliedOf(l);
  const asked = /service|what do you (do|offer)|how does it work|how it works|info|informaci[oó]n|qu[eé] (hacen|ofrecen)|servicios/.test(said);
  const free = byU(/free-check/);
  switch (l.stage) {
    case 'invoice': add(byU(/foundation-350/), 'Reminds them exactly what the $350 pays for.'); add(byU(/\.pdf$/), 'Something to forward to a partner before paying.'); break;
    case 'offer': add(byU(/foundation-350/), 'The offer in one picture: price and everything included.'); add(byU(/how-it-works/), 'Removes the fear of what happens after they pay.'); break;
    case 'check': if (known) add(byU(/how-it-works/), 'Shows where the free check leads.'); else add(free, 'We still need their website or business: this asks for it.'); break;
    case 'call': add(byU(/call-deck-(en|es)\.pdf$/), 'Share your screen with these 6 slides on the call.'); add(byU(/how-it-works/), 'One picture of the steps, if they prefer it.'); if (!known) add(free, 'Ends the call with a clear next step: send us your website.'); if (price) add(byU(/foundation-350/), 'They asked about price.'); break;
    case 'follow':
      if (known) add(byU(/customers-check-first/), 'A reason to reply: what their customers do before calling.');
      else add(free, 'A no-pressure reason to reply: a free check of their business.');
      if (replied) add(byU(/why-get-found-(en|es)\.mp4$/), 'A fresh reason to reply: a 1-minute spoken video in their language.');
      break;
    default:
      if (!known) add(free, 'The best first picture: it asks for their website or business and city, the one thing we need.');
      if (asked || known) add(byU(/how-it-works/), asked ? 'They asked what we do: this answers it in one look.' : 'They told us their business: show the steps next.');
      if (price) add(byU(/foundation-350/), 'They asked about price.');
      if (known) add(byU(/customers-check-first/), 'Proof that their customers look them up online first.');
      if (replied && (asked || known)) add(byU(/why-get-found-(en|es)\.mp4$/), 'A 1-minute spoken video in their language: why customers must find them, what we fix, the free check.');
  }
  if (!out.length) add(free, 'A free check is always a good next step.');
  return { items: out, note: known ? '' : 'Send it with one question: what business do you run, and in which city?' };
}
/* What the maker task will make for this lead next, and when it runs (11:07 am and 7:07 pm India time). */
const NEED_LBL: Record<string, string> = { recheck: 'Fresh Google check picture', aipick: 'ChatGPT answer picture', city3: 'Who gets found in their city (picture)', maps: 'Google Maps picture', audit: 'Free check PDF', video: 'Personal video', planpdf: 'Plan as a PDF', kickoff: 'Kick-off checklist PDF', terms: 'Reading their new messages for terms', proposal: 'Proposal, remade for their latest terms', pvideo: 'Proposal video, remade for their latest terms' };
/* The daily report for leadership (Manav, 19 Dec 2026): rebuilt every morning from the live desk, ready to send. */
/* On-demand chapters (Manav, 27 Dec 2026): the daily edition is fresh content only; system explainers come when asked */
const LEADER_TOPICS: [string, string][] = [['desk', 'Lead desk walkthrough'], ['alerts', 'Alerts on the team\'s phones'], ['playbook', 'How the team is trained'],
  ['process', 'Our process, stage by stage'], ['trust', 'How we earn a US owner\'s trust'], ['spanish', 'Spanish-speaking leads'], ['team', 'Team effort and capacity'],
  ['wall', 'What we send to owners'], ['quality', 'Lead quality for the ads team'], ['numbers', 'All numbers since the start']];
function LeaderAsks({ asks, say, reload }: { asks: any[]; say: (m: string) => void; reload: () => void }) {
  const [pick, setPick] = useState<string[]>([]); const [text, setText] = useState(''); const [busy, setBusy] = useState(false);
  const open = asks.filter(a => a.status === 'open');
  const done = asks.filter(a => a.status === 'done').slice(-3).reverse();
  const name = (t: string) => (LEADER_TOPICS.find(x => x[0] === t) || [t, t])[1];
  const send = async (data: any, ok: string) => {
    setBusy(true);
    try { await api('desk_leader_ask', data); say(ok); setPick([]); setText(''); reload(); } catch (e: any) { say(e.message); }
    setBusy(false);
  };
  return (
    <div style={{ borderTop: '1px solid var(--line)', marginTop: 8, paddingTop: 10 }}>
      <b>Add to the next edition</b>
      <div className="hint" style={{ margin: '2px 0 8px' }}>Each morning's edition is new content only: what moved, patterns, client stories. Pick a system topic or write what leadership wants to see, and the next edition adds it as its own chapter.</div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
        {LEADER_TOPICS.map(([k, t]) => <button key={k} className={pick.includes(k) ? 'acc' : 'ghost'} onClick={() => setPick(p => p.includes(k) ? p.filter(x => x !== k) : [...p, k])}>{t}</button>)}
      </div>
      <textarea value={text} onChange={e => setText(e.target.value)} rows={2} maxLength={400} placeholder="Or write it: for example, how the Spanish leads did this week" style={{ width: '100%', marginTop: 8 }} />
      <div className="sd-row" style={{ marginTop: 6 }}><div className="sd-sp" /><button className="acc" disabled={busy || (!pick.length && !text.trim())} onClick={() => send({ topics: pick, text }, 'Added: it will be in the next morning edition')}>Add to next edition</button></div>
      {open.length > 0 && <ul className="sd-ol" style={{ margin: '8px 0 0' }}>{open.map(a => <li key={a.id}>{[...(a.topics || []).map(name), a.text].filter(Boolean).join('; ')} <span className="hint">(next edition)</span> <button className="ghost" disabled={busy} onClick={() => send({ cancel: a.id }, 'Removed')}>Remove</button></li>)}</ul>}
      {done.length > 0 && <div className="hint" style={{ marginTop: 6 }}>{done.map(a => <div key={a.id}>Shown in edition {a.edition} ({a.date}): {[...(a.topics || []).map(name), a.text].filter(Boolean).join('; ')}</div>)}</div>}
    </div>
  );
}

function LeaderReport({ r, say, asks, reload }: { r: any; say: (m: string) => void; asks?: any[]; reload?: () => void }) {
  if (!r || !r.pdf) return null;
  const share = async (u: string, t: string) => {
    try { if ((navigator as any).share) { await (navigator as any).share({ title: t, url: u }); return; } } catch { return; }
    try { await navigator.clipboard.writeText(u); say('Link copied'); } catch { window.open(u, '_blank'); }
  };
  const when = new Date(r.at).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' });
  const Row = ({ u, t, s }: { u: string; t: string; s: string }) => !u ? null : (
    <div className="sd-row" style={{ gap: 8, flexWrap: 'wrap', padding: '8px 0', borderTop: '1px solid var(--line)' }}>
      <div style={{ flex: '1 1 180px', minWidth: 0 }}><b>{t}</b><div className="hint">{s}</div></div>
      <a className="ghost" href={u} target="_blank" rel="noreferrer">Open</a>
      <a className="ghost" href={u} download>Download</a>
      <button className="acc" onClick={() => share(u, t)}>Share</button>
    </div>
  );
  return (
    <div className="sd-card">
      <div className="sd-row"><h3 style={{ flex: 1 }}>Report for leadership{r.edition?.no ? ' \u00b7 edition ' + r.edition.no : ''}</h3><span className="hint">Updated {when} India time</span></div>
      <p className="hint" style={{ margin: '4px 0 6px' }}>{r.edition?.headline ? r.edition.headline.replace(/<[^>]+>/g, '') : 'A new edition every morning from the live desk: what moved, patterns, client stories and fresh material.'}</p>
      {Array.isArray(r.summary) && r.summary.length > 0 && <ul className="sd-ol" style={{ margin: '0 0 8px' }}>{r.summary.map((x: string, k: number) => <li key={k}>{x}</li>)}</ul>}
      <Row u={r.pdf} t="Status report (PDF)" s={(r.pages ? r.pages + ' pages, ' : '') + 'landscape'} />
      {r.video2 ? <>
        <Row u={r.videoWa} t="Part 1: Leads and status (WhatsApp video)" s={(r.minutes ? r.minutes + ', ' : '') + 'where every lead stands, the scorecard and what leadership can decide'} />
        <Row u={r.videoWa2} t="Part 2: Insights and research (WhatsApp video)" s={(r.minutes2 ? r.minutes2 + ', ' : '') + 'patterns, the week in AI and search, and how the system got stronger'} />
        <Row u={r.video} t="Part 1, full HD" s="For a laptop, TV or meeting screen" />
        <Row u={r.video2} t="Part 2, full HD" s="For a laptop, TV or meeting screen" />
      </> : <>
        <Row u={r.videoWa} t="Video for WhatsApp" s={(r.minutes ? r.minutes + ', ' : '') + 'under 16 MB, sends as a normal video'} />
        <Row u={r.video} t="Video, full HD" s="For a laptop, TV or meeting screen" />
      </>}
      {r.msg && <p className="hint" style={{ marginTop: 8 }}>Message to send with it: {r.msg}</p>}
      {reload && <LeaderAsks asks={asks || []} say={say} reload={reload} />}
    </div>
  );
}

/* The living proposal (Manav, 19 Dec 2026): the terms read from the chat, and whether the proposal, its video and the plan
   already match them. The maker reads every new message from the lead and remakes the material when scope, budget, timeline
   or their asks change, so the team always has the current version ready to send. */
function DealTerms({ l }: { l: Lead }) {
  const t: any = l.terms || null;
  const needs: any[] = Array.isArray(l.needs) ? l.needs : [];
  const remaking = needs.filter((n: any) => n.k === 'proposal' || n.k === 'pvideo');
  const reading = needs.some((n: any) => n.k === 'terms');
  if (!t?.ver && !reading) return null;
  const docs: any[] = Array.isArray(l.docs) ? l.docs : [];
  const latest = docs.filter((d: any) => /^Proposal for /.test(String(d.title || '')))[0];
  return (
    <div className="sd-box" style={{ borderLeft: '4px solid #0ea5a4' }}>
      <div className="sd-lbl">Deal terms{t?.ver ? ' (version ' + t.ver + ')' : ''}</div>
      {t?.ver ? <>
        {t.change && <p><b>Latest change:</b> {t.change} <span className="hint">({ago(t.at)})</span></p>}
        {t.scope && <p><b>Scope:</b> {t.scope}</p>}
        {t.budget && <p><b>Budget:</b> {t.budget}</p>}
        {t.timeline && <p><b>Timeline:</b> {t.timeline}</p>}
        {Array.isArray(t.asks) && t.asks.length > 0 && <><p style={{ marginBottom: 4 }}><b>They asked for:</b></p><ul style={{ margin: '0 0 8px', paddingLeft: 18 }}>{t.asks.map((x: string, i: number) => <li key={i}>{x}</li>)}</ul></>}
        {t.quote && <p className="hint">In their words: “{t.quote}”</p>}
        {t.priceAsk && <p className="sd-tip"><b>Price needed from Manav:</b> {t.priceAsk}. Until it is set, the proposal says it is quoted after a short call.</p>}
      </> : <p className="hint">Their messages are read for scope, budget, timeline and new asks at the next maker run ({nextMakerRun()}).</p>}
      {t?.ver && (remaking.length
        ? <p className="sd-tip" style={{ marginTop: 8 }}>Being remade for these terms at the {nextMakerRun()} run: {remaking.map((n: any) => NEED_LBL[n.k] || n.k).join(', ')}.</p>
        : latest ? <p className="hint" style={{ marginTop: 8 }}>The proposal, its video and the plan match these terms: {latest.title}, ready below.</p> : null)}
      {reading && t?.ver && <p className="hint">Newer messages are read for changes at the {nextMakerRun()} run.</p>}
    </div>
  );
}

/* The cloud maker runs every 2 hours at 7 minutes past (India time: 12:07 am, 2:07 am ... 10:07 pm). */
function nextMakerRun(): string {
  const ist = new Date(new Date().toLocaleString('en-US', { timeZone: 'Asia/Kolkata' }));
  let h = ist.getHours(); const m = ist.getMinutes();
  if (h % 2 === 1 || m >= 7) h = h + (h % 2 === 1 ? 1 : 2);
  h = h % 24; const ap = h < 12 ? 'am' : 'pm'; const hh = h % 12 || 12;
  return hh + ':07 ' + ap + ' India time';
}
const ASK_K: [string, string, string][] = [['video', 'Video', 'e.g. A 1-minute video showing how their competitors on Google Maps get more reviews'], ['pdf', 'PDF', 'e.g. A one-page PDF with the price and what is included, for his partner'], ['image', 'Picture', 'e.g. A picture comparing their website with the top competitor in their city'], ['help', 'Read chat and help', 'e.g. He asked about the price and a call. What should I reply? (or leave empty)']];
/* "Read chat and help" is done by the WhatsApp coach on Manav's laptop, which checks for these every hour at :17 from 9 am to 2 am India time */
function nextCoachRun(): string {
  const now = new Date(); const ist = new Date(now.getTime() + (330 + now.getTimezoneOffset()) * 60000);
  for (let i = 0; i < 26; i++) { const t = new Date(ist); t.setMinutes(17, 0, 0); t.setHours(ist.getHours() + i); if (t <= ist) continue; const h = t.getHours(); if (h >= 9 || h <= 2) { const local = new Date(t.getTime() - (330 + now.getTimezoneOffset()) * 60000); return local.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }); } }
  return 'next';
}
/* Make invoice (17 Dec 2026): a US-style invoice PDF with the scope on page 2, numbered by the desk, put first in
   "Show or send" with the message to send. Mark paid makes the receipt and marks the lead won. */
/* Reviving a quiet lead (Manav, 17 Dec 2026): its own panel with steps the team follows, a message built from today's
   real Google results, and a tap that logs the touch and plans the next one. The plan comes from the desk (reviveFor). */
const LEVEL_TXT = ['', 'What we know: nothing yet', 'What we know: their area only', 'What we know: their trade and city', 'What we know: their website'];
const TRADES = [{ k: 'roofer', en: 'roofers', biz: 'roofing', es: 'techos', esBiz: 'techos' }, { k: 'HVAC contractor', en: 'HVAC companies', biz: 'HVAC', es: 'aire acondicionado y calefacción', esBiz: 'aire acondicionado y calefacción' }, { k: 'plumber', en: 'plumbers', biz: 'plumbing', es: 'plomeros', esBiz: 'plomería' }];
/* The trade named in a message always comes from the search that was really run, never from a button left selected. */
function tradeOfQuery(qy: string): any { const n = String(qy || '').toLowerCase().trim(); return TRADES.find(t => n === t.k.toLowerCase() || n.startsWith(t.k.toLowerCase() + ' ')) || (n ? { k: n, en: n, biz: n, es: n, esBiz: n } : null); }
const MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const MONTHS_ES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
function reviveDue(r: any) {
  const due = Date.parse(r.dueAt || ''); if (!due) return '';
  const f = (tz: string) => { try { return new Date(due).toLocaleString('en-US', { timeZone: tz, weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }); } catch { return ''; } };
  return due < Date.now() ? 'Due now (planned ' + f(r.tz) + ' their time)' : f(r.tz) + ' their time, ' + f('Asia/Kolkata') + ' India';
}
function names(res: any): string[] { return (res?.results || []).filter((x: any) => !x.pack || res.mode === 'web').slice(0, 3).map((x: any) => String(x.title || '').replace(/\s*[|:].*$/, '').slice(0, 40)); }
function list3(n: string[], and: string) { return n.length > 1 ? n.slice(0, -1).join(', ') + ' ' + and + ' ' + n[n.length - 1] : (n[0] || ''); }
/* The message for this touch, in English, and in Spanish for Spanish leads. Only facts from today's search or the desk library. */
function reviveMsg(l: Lead, r: any, res: any, trade: any, pic: boolean): { text: string; en: string } {
  const first = String(l.name || '').trim().split(/\s+/)[0] || '';
  const hiEn = first && !/[0-9]/.test(first) ? 'Hi ' + first + '! ' : 'Hi! ', hiEs = first && !/[0-9]/.test(first) ? '¡Hola ' + first + '! ' : '¡Hola! ';
  const city = r.city || 'your area';
  const n = names(res); const top = (and: string) => list3(n, and);
  const where = (es: boolean) => res && res.found ? (es ? 'tú apareces en el #' + res.found : 'you show at #' + res.found) : (es ? 'no te vi entre los 10 primeros' : "I didn't see you in the top 10");
  const ask = (es: boolean) => pic ? (es ? 'Te mando la captura. ¿Quieres saber qué te subiría?' : 'Screenshot attached. Want to know what would move you up?') : (es ? '¿Te mando la captura?' : 'Want the screenshot?');
  const month = new Date().getMonth(); const nextM = (month + 1) % 12;
  if (res && res.query) trade = tradeOfQuery(res.query) || trade;
  const tEn = trade?.en || r.trade || 'your service', tEs = trade?.es || r.trade || 'tu servicio';
  let en = '', es = '';
  if (r.angle === 'finding' || r.angle === 'monthly') {
    if (r.level === 1) { en = hiEn + "Quick one so I can help: what's your business, and which city are you in? I'll check how you show up on Google and Maps and send you the top 3 fixes, free."; es = hiEs + 'Una pregunta rápida para poder ayudarte: ¿qué negocio tienes y en qué ciudad estás? Reviso cómo apareces en Google y Maps y te mando los 3 arreglos principales, gratis.'; }
    else if (!n.length) { en = ''; es = ''; }
    else if (r.level === 2) { en = city + ' on Google Maps today, for ' + tEn + ': ' + top('and') + ' come up first. Is your business ' + (trade?.biz || tEn) + ", or something else? Tell me and I'll check where you show up, free."; es = 'Hoy en Google Maps en ' + city + ', para ' + tEs + ': ' + top('y') + ' salen primero. ¿Tu negocio es de ' + (trade?.esBiz || tEs) + ' o de otra cosa? Dime y reviso gratis dónde apareces.'; }
    else if (r.level === 3) { en = 'Checked Google Maps in ' + city + ' today for ' + tEn + ': ' + top('and') + ' are the top 3, and ' + where(false) + '. ' + ask(false); es = 'Revisé hoy Google Maps en ' + city + ' para ' + tEs + ': ' + top('y') + ' son los 3 primeros, y ' + where(true) + '. ' + ask(true); }
    else { const d = String(r.site || '').replace(/^https?:\/\/(www\.)?/, '').split('/')[0]; en = 'I checked Google again today for "' + (res.query || tEn) + '": ' + top('and') + ' are the top 3, and ' + (res.found ? d + ' is at #' + res.found : d + " isn't in the top 10") + '. ' + ask(false); es = 'Revisé otra vez Google hoy para "' + (res.query || tEs) + '": ' + top('y') + ' son los 3 primeros, y ' + (res.found ? d + ' está en el #' + res.found : d + ' no está entre los 10 primeros') + '. ' + ask(true); }
  } else if (r.angle === 'ai') {
    if (!n.length) { en = ''; es = ''; }
    else { en = "Quick fact: 72% of ChatGPT's local picks were in the Google Maps top 20 (Local Falcon, Nov 2026). For " + tEn + ' in ' + city + ', the top 3 there today are ' + top('and') + '. Want me to check where you stand?'; es = 'Dato rápido: el 72% de las recomendaciones locales de ChatGPT estaban en el top 20 de Google Maps (Local Falcon, nov 2026). Para ' + tEs + ' en ' + city + ', hoy los 3 primeros son ' + top('y') + '. ¿Reviso dónde estás tú?'; }
  } else if (r.angle === 'proof') {
    en = "We recently helped a local roofing company and other home service businesses show up on Google, Maps and ChatGPT and get steady calls. What's your business? I'll do a free check for you too."; es = 'Hace poco ayudamos a una empresa local de techos y a otros negocios de servicios a aparecer en Google, Maps y ChatGPT y recibir llamadas constantes. ¿Qué negocio tienes? Te hago una revisión gratis también.';
  } else if (r.angle === 'season') {
    if (month === 11) { en = 'Quick one before the holidays: people check Google for your hours before they call. Are your holiday hours set on your Google listing? I can check it for you, free.'; es = 'Una pregunta rápida antes de las fiestas: la gente revisa tu horario en Google antes de llamar. ¿Tienes tu horario de fiestas puesto en tu perfil de Google? Te lo reviso gratis.'; }
    else { en = (month === 0 ? 'New year, quick check: ' : 'Quick check: ') + 'when someone in ' + city + " searches for what you do, do you show up? I can check it for free and send you the top 3 fixes."; es = (month === 0 ? 'Año nuevo, revisión rápida: ' : 'Revisión rápida: ') + 'cuando alguien en ' + city + ' busca lo que haces, ¿apareces? Te lo reviso gratis y te mando los 3 arreglos principales.'; }
  } else if (r.angle === 'close') {
    en = "I don't want to keep messaging if the timing isn't right. Should I close your file, or check back with you in " + MONTHS_EN[nextM] + '?'; es = 'No quiero seguir escribiéndote si no es buen momento. ¿Cierro tu solicitud o te escribo de nuevo en ' + MONTHS_ES[nextM] + '?';
  }
  return l.lang === 'ES' ? { text: es, en } : { text: en, en: '' };
}
function RStep({ no, t, children }: any) { return <li className="sd-rstep"><span className="no">{no}</span><div><b>{t}</b>{children}</div></li>; }
function ReviveEntry({ l, onOpen }: { l: Lead; onOpen: () => void }) {
  const r = l.revive; if (!r) return null;
  return <button className="sd-callbtn" style={{ borderLeftColor: 'var(--warn)' }} onClick={onOpen}><Ico n="send" s={20} /><span><b>Revive this lead: touch {Math.min(r.touch, 4)} of 4</b><small>{r.wait ? 'On hold: ' + r.wait : r.title + '. ' + reviveDue(r)}</small></span></button>;
}
function RevivePanel({ l, save, say, onCheck, onClose }: any) {
  const r = l.revive;
  const needSearch = r && !r.wait && r.level >= 2 && ['finding', 'monthly', 'ai'].includes(r.angle);
  const today = new Date().toISOString().slice(0, 10);
  const savedFor = (qy: string) => (l.gchecks || []).find((g: any) => String(g.at || '').slice(0, 10) === today && String(g.query || '').trim().toLowerCase() === String(qy || '').trim().toLowerCase()) || null;
  const firstQ = r ? (r.level === 2 ? TRADES[0].k : String(l.niche || r.trade || '')) : '';
  const [trade, setTrade] = useState<any>(r && r.level === 2 ? TRADES[0] : null);
  const [q, setQ] = useState<string>(firstQ);
  const [res, setRes] = useState<any>(savedFor(firstQ));
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const [stopAsk, setStopAsk] = useState(false);
  const [note, setNote] = useState('');
  const built = r ? reviveMsg(l, r, res, trade || (q ? { en: q, es: q } : null), !!r.media) : { text: '', en: '' };
  useEffect(() => { setMsg(built.text); }, [built.text]);
  if (!r) return null;
  const run = async () => {
    if (!q.trim()) { say('Type what their customers search'); return; }
    setBusy(true);
    try {
      const match = r.level === 4 ? String(r.site || '').replace(/^https?:\/\/(www\.)?/, '').split('/')[0] : String(l.name || l.biz || '').split(/[,(]/)[0];
      const j = await api('desk_serp', { q: q.trim(), loc: r.place || r.city, mode: r.level === 4 && r.angle !== 'ai' ? 'web' : 'maps', match, id: l.id });
      setRes(j);
    } catch (e: any) { say(e.message); }
    setBusy(false);
  };
  const sent = async () => {
    if (!msg.trim()) { say('There is no message yet: do the steps above first'); return; }
    await save(l.id, { reviveSent: { touch: r.touch, angle: r.angle, msg: msg.trim(), pic: !!(r.media && res) } }, 'Touch ' + r.touch + ' saved. The next one is planned on the card.');
    onClose();
  };
  let n = 0; const nx = () => ++n;
  return (
    <div className="sd-callview sd-call" role="dialog" aria-label={'Revive ' + nameOf(l)}>
      <div className="vbar">
        <button className="sd-iconbtn" onClick={onClose} aria-label="Close"><Ico n="back" /></button>
        <b>Revive: {nameOf(l)}</b>
        <span className="hint">Touch {Math.min(r.touch, 4)} of 4</span>
      </div>
      <div className="cbody">
        <div className="sd-box sd-revive">
          <p className="w">{r.title}</p>
          <p><b>When:</b> {r.wait ? 'On hold' : reviveDue(r)}</p>
          <div className="sd-revrow"><span>{LEVEL_TXT[r.level]}</span><b>{r.know}</b></div>
          <div className="sd-revrow"><span>How they react</span><b>{r.reachTxt}</b></div>
        </div>
        <ol className="sd-rsteps">
          {r.blocker && <RStep no={nx()} t="Write the call notes first">
            <p className="hint">A call happened and nobody wrote what was said. Write it here so the next message fits the call.</p>
            <textarea rows={3} value={note} onChange={e => setNote(e.target.value)} placeholder="What did they say on the call?" />
            <button className="small acc" onClick={async () => { if (!note.trim()) { say('Write what was said first'); return; } await save(l.id, { note: 'Call notes: ' + note.trim() }, 'Call notes saved'); setNote(''); }}>Save call notes</button>
          </RStep>}
          <RStep no={nx()} t="Read the chat first">
            <p className="hint">Open their chat and read the last messages. If they wrote back, stop here: the desk will plan the reply.</p>
            <div className="sd-quick"><a className="small wa" href={waLink(l.id)} target="_blank" rel="noopener noreferrer"><Ico n="chat" s={16} /> Open their chat</a><button className="small" onClick={() => { onClose(); onCheck(l.id); }}>They wrote back</button></div>
          </RStep>
          {r.wait ? <RStep no={nx()} t="Wait, send nothing new">
            <p className="hint">{r.wait}</p>
            <p className="hint">Check again on {reviveDue(r).replace(/^Due now \(planned /, '').replace(/\)$/, '')}. If our message now shows two ticks, tap They wrote back above so the desk reads the chat again.</p>
          </RStep> : <>
            {needSearch && <RStep no={nx()} t={r.level === 2 ? "Pick a trade and get today's Google Maps results" : "Get today's Google results"}>
              {r.level === 2 && <div className="sd-quick">{TRADES.map(t => <button key={t.k} className={'small' + (trade?.k === t.k ? ' acc' : '')} onClick={() => { setTrade(t); setQ(t.k); setRes(savedFor(t.k)); }}>{t.en.charAt(0).toUpperCase() + t.en.slice(1)}</button>)}</div>}
              {r.level !== 2 && <input value={q} onChange={e => { setQ(e.target.value); setRes(savedFor(e.target.value)); }} placeholder="What their customers search, e.g. kitchen cabinets" />}
              <div className="sd-quick"><button className="small acc" onClick={run} disabled={busy}>{res ? 'Search again' : 'Search now'}</button>{busy && <span className="sd-spin" />}</div>
              {res && <p className="hint"><b>Search: "{res.query}".</b> {res.mode === 'web' ? 'Google' : 'Google Maps'} in {String(res.location || '').replace(/,United States$/, '').replace(/,/g, ', ')}, {new Date(res.at).toLocaleString([], { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })}: {names(res).map((x, i) => (i + 1) + '. ' + x).join('  ')}{res.found ? '. They are #' + res.found : ''}</p>}
            </RStep>}
            <RStep no={nx()} t="Check the message">
              {needSearch && !res ? <p className="sd-wait">Search first: the message uses today's real results.</p> : <>
                <textarea rows={5} value={msg} onChange={e => setMsg(e.target.value)} />
                {built.en && <p className="hint"><b>What it means in English:</b> {built.en}</p>}
                <p className="hint">{r.words}</p>
                <button className="small" onClick={() => copy(msg, say)}>Copy message</button>
              </>}
            </RStep>
            {r.media && res && <RStep no={nx()} t="Send the screenshot after the message">
              <p className="hint">They have talked to us before, so a picture is fine.</p>
              <button className="small wa" onClick={() => shareCheck(res, l, say)}><Ico n="send" s={16} /> Share the screenshot</button>
            </RStep>}
            {!r.media && res && <RStep no={nx()} t="Keep the screenshot for later"><p className="hint">They have not written back yet, so send words only. If they ask for it, share it from here or from the US Google check on the card.</p></RStep>}
            <RStep no={nx()} t="Send it on WhatsApp">
              <a className={'small wa' + (msg.trim() ? '' : ' off')} role="button" href={msg.trim() ? waLink(l.id, msg) : undefined} target="_blank" rel="noopener noreferrer"><Ico n="send" s={16} /> Open WhatsApp with the message</a>
            </RStep>
            <RStep no={nx()} t={'Mark touch ' + r.touch + ' as sent'}>
              <p className="hint">The desk logs it and plans the next touch for you.</p>
              <button className="acc" onClick={sent}>Touch {r.touch} sent {'\u2713'}</button>
            </RStep>
          </>}
        </ol>
        <div className="sd-box">
          <div className="sd-lbl">The plan</div>
          <ol className="sd-rplan">{['Something real about them', r.level >= 3 ? 'What ChatGPT tells their customers' : 'A short story of a similar business', 'A reason that fits this week', 'Polite close: close the file or check back later'].map((t, i) => { const done = (r.log || []).find((x: any) => x.touch === i + 1); return <li key={i} className={done ? 'on' : i + 1 === r.touch ? 'now' : ''}><b>Touch {i + 1}:</b> {t}{done ? ', sent ' + ago(done.at) : i + 1 === r.touch ? ' (now)' : ''}</li>; })}</ol>
          <p className="hint">After touch 4, one message a month, only with a new finding.</p>
        </div>
        <div className="sd-box">
          <div className="sd-lbl">They said no, stop, or not interested?</div>
          {!stopAsk ? <button className="small" onClick={() => setStopAsk(true)}>Close this lead</button> : <div className="sd-quick"><button className="small acc" onClick={async () => { await save(l.id, { reviveStop: 'Said no or asked us to stop' }, 'Lead closed. No more touches.'); onClose(); }}>Yes, close it: no more messages</button><button className="small" onClick={() => setStopAsk(false)}>Cancel</button></div>}
        </div>
      </div>
    </div>
  );
}
function InvoiceBox({ l, save }: { l: Lead; save: any }) {
  const invs: any[] = Array.isArray(l.invoices) ? l.invoices : [];
  const bizName = String(l.biz || '').split(/[(:,]/)[0].trim();
  const [open, setOpen] = useState(false);
  const [f, setF] = useState({ business: bizName, person: String(l.name || ''), address: String(l.place || ''), email: '', amount: '350' });
  const [busy, setBusy] = useState(false);
  const [sure, setSure] = useState('');
  const set = (k: string) => (e: any) => setF({ ...f, [k]: e.target.value });
  const make = async () => { setBusy(true); const r = await save(l.id, { invoice: { ...f, amount: Number(f.amount) } }, 'Invoice made. It is first in Show or send, with the message.'); setBusy(false); if (r) setOpen(false); };
  const paid = async (no: string) => { if (sure !== no) { setSure(no); setTimeout(() => setSure(''), 5000); return; } setSure(''); await save(l.id, { invoicePaid: no }, 'Marked paid. The receipt is first in Show or send.'); };
  const inp = { display: 'block', width: '100%', margin: '4px 0 8px' } as any;
  return (
    <div className="sd-ask">
      <div className="sd-lbl">Invoice</div>
      {invs.length > 0 && <ul className="sd-asks">{invs.slice().reverse().map((x: any) => <li key={x.no} className={x.status === 'paid' ? 'done' : 'open'}>
        <span className={'sd-chip ' + (x.status === 'paid' ? 'ok' : 'run')}>{x.status === 'paid' ? 'Paid' : 'Not paid'}</span>
        <span><b>{x.no}</b>: ${x.amount} for {x.bill?.business}<br /><span className="hint">{String(x.by || '').split('@')[0]}, {ago(x.at)}{x.paidAt ? ', paid ' + x.paidAt : ''}</span><br />
          <a className="small" href={x.receiptUrl || x.url} target="_blank" rel="noopener">Open {x.receiptUrl ? 'receipt' : 'invoice'}</a>
          {x.status !== 'paid' && <button className="small ghost" style={{ marginLeft: 10 }} onClick={() => paid(x.no)}>{sure === x.no ? 'Tap again: the money is in our account' : 'Mark paid'}</button>}</span>
      </li>)}</ul>}
      {!open ? <button className="small acc" onClick={() => setOpen(true)}><Ico n="doc" s={15} /> Make invoice</button> : <>
        <p className="hint">Ask the client for these in the same message as their yes. The PDF has the scope on page 2 and the payment details.</p>
        <label className="hint">Business name (legal, as it should read on the invoice)<input style={inp} value={f.business} onChange={set('business')} /></label>
        <label className="hint">Contact person<input style={inp} value={f.person} onChange={set('person')} /></label>
        <label className="hint">Business address (street, city, state, ZIP)<textarea rows={2} style={inp} value={f.address} onChange={set('address')} /></label>
        <label className="hint">Email for the receipt<input style={inp} type="email" value={f.email} onChange={set('email')} /></label>
        <label className="hint">Amount in US dollars<input style={inp} inputMode="decimal" value={f.amount} onChange={set('amount')} /></label>
        <button className="acc" disabled={busy || f.business.trim().length < 2 || !(Number(f.amount) > 0)} onClick={make}>{busy ? 'Making the invoice...' : 'Make the invoice PDF'}</button>
        <button className="small ghost" style={{ marginLeft: 8 }} onClick={() => setOpen(false)}>Cancel</button>
      </>}
    </div>
  );
}
function AskBox({ l, save, me }: { l: Lead; save: any; me: any }) {
  const [k, setK] = useState('');
  const [what, setWhat] = useState('');
  const [busy, setBusy] = useState(false);
  const [flash, setFlash] = useState('');
  const ai: any = (l as any).ai || {};
  const asks: any[] = (Array.isArray(l.asks) ? l.asks : []).filter((a: any) => a.status !== 'cancelled').slice(-6).reverse();
  const help = k === 'help';
  const send = async () => { setBusy(true); const r = await save(l.id, { ask: { k, what: help && !what.trim() ? '' : what } }, help ? 'Requested. Their chat is read at ' + nextCoachRun() + ' (needs the laptop on)' : 'Requested. Ready after the ' + nextMakerRun() + ' run'); setBusy(false); if (r) { setK(''); setWhat(''); } };
  return (
    <div className="sd-ask">
      <div className="sd-lbl">Ask for something new</div>
      <div className="sd-seg3">{ASK_K.map(([kk, lbl]) => <button key={kk} className={k === kk ? 'on' : ''} onClick={() => setK(k === kk ? '' : kk)}><Ico n={kk === 'image' ? 'image' : kk === 'video' ? 'video' : kk === 'help' ? 'chat' : 'doc'} s={17} /> {lbl}</button>)}</div>
      {k && <>
        <textarea rows={3} value={what} onChange={e => setWhat(e.target.value)} placeholder={'What should it show or explain? ' + (ASK_K.find(x => x[0] === k)?.[2] || '')} />
        {l.lang === 'ES' && <p className="hint">It will be in Spanish, with the English meaning for you.</p>}
        <button className="acc" disabled={busy || (!help && what.trim().length < 8)} onClick={send}>{busy ? 'Sending...' : help ? 'Read their chat and help me' : 'Request this ' + (k === 'image' ? 'picture' : k)}</button>
        <p className="hint">{help ? 'Their WhatsApp chat is read on Manav\'s laptop at ' + nextCoachRun() + ' (checked every hour, 9 am to 2 am India time; the laptop must be on). You get a notification, and what they want plus a reply to send appear here and in the message box.' : 'Made in the cloud from their chat, website and Google, with checked facts only. Ready after the ' + nextMakerRun() + ' run.'}</p>
      </>}
      {asks.length > 0 && <ul className="sd-asks">{asks.map((a: any) => <li key={a.id} className={a.status}>
        <span className={'sd-chip ' + (a.status === 'done' ? 'ok' : a.status === 'failed' || a.view?.late ? 'bad' : 'run')}>{a.status === 'done' ? 'Ready' : a.status === 'failed' ? 'Could not make' : a.view?.state === 'making' ? 'Being made' : a.view?.state === 'late' ? 'Late' : a.view?.state === 'stalled' ? 'Restarting' : 'Queued'}</span>
        <span><b>{a.k === 'image' ? 'Picture' : a.k === 'pdf' ? 'PDF' : a.k === 'help' ? 'Chat help' : 'Video'}:</b> {a.what}{(a.status === 'open' || a.status === 'making') && a.view ? <><br /><small className={'hint sd-jobst ' + a.view.state}>{a.view.label}</small></> : null}{a.status === 'failed' && a.note ? <><br /><small className="hint">{a.note}</small></> : null}{a.k === 'help' && a.status === 'done' && a.note ? <><br /><b>What they want:</b> {a.note}</> : null}
          {a.k === 'help' && a.status === 'done' && ai.msg ? <span className="sd-helpmsg"><b>Reply to send now</b><span style={{ display: 'block', whiteSpace: 'pre-wrap', margin: '6px 0', padding: '10px 12px', borderRadius: 10, background: 'rgba(37,211,102,.08)', border: '1px solid rgba(37,211,102,.35)' }}>{ai.msg}</span>{ai.msgEn ? <span className="hint" style={{ display: 'block', whiteSpace: 'pre-wrap' }}>In English: {ai.msgEn}</span> : null}<button className="small acc" onClick={() => copy(ai.msg, (m: string) => { setFlash(m); setTimeout(() => setFlash(''), 2000); })}><Ico n="copy" s={15} /> Copy the reply</button>{flash ? <span className="hint"> {flash}</span> : null}</span> : null}<br /><span className="hint">{String(a.by || '').split('@')[0]}, {ago(a.at)}{a.status === 'done' ? (a.k === 'help' ? '' : '. It is in Show or send above.') : a.status === 'failed' && a.note ? '. ' + a.note : ''}</span></span>
        {a.status === 'open' && (me?.owner || a.by === me?.email) && <button className="small ghost" onClick={() => save(l.id, { askCancel: a.id }, 'Request cancelled')} aria-label="Cancel"><Ico n="close" s={15} /></button>}
      </li>)}</ul>}
    </div>
  );
}
function Making({ l }: { l: Lead }) {
  const needs: any[] = Array.isArray(l.needs) ? l.needs : [];
  const sentN = Array.isArray(l.sent) ? l.sent.length : 0;
  if (!needs.length && !sentN) return null;
  return (
    <div className="sd-making">
      {needs.length > 0 && <><div className="sd-lbl">Being made for this lead</div>
        <ul>{needs.map((n: any, k: number) => <li key={k}><b>{NEED_LBL[n.k] || n.k}{n.lang === 'ES' ? ' (Spanish, with English meaning)' : ''}</b><span className="hint">{n.why}</span></li>)}</ul>
        <p className="hint">Ready after the {nextMakerRun()} run. It appears above, with Show, Download and Send.</p></>}
      {sentN > 0 && <details><summary className="hint">Sent so far: {sentN}</summary><ul className="sd-ol">{(l.sent as any[]).slice().reverse().map((x: any, k: number) => <li key={k}>{dayTxt(x.at)}: {x.t || x.u}{x.text ? ' (as text)' : ''}{x.via === 'chat' ? ' (seen in the chat)' : ''}</li>)}</ul></details>}
    </div>
  );
}
function ChatView({ l }: { l: Lead }) {
  const [all, setAll] = useState(false);
  const chat: any[] = Array.isArray(l.chat) ? l.chat : [];
  if (!chat.length) return (
    <div className="sd-box"><div className="sd-lbl">Their chat</div>
      {l.pasted ? <details><summary className="hint">Pasted {ago(l.pasted.at)}: tap to read</summary><pre className="sd-pre">{l.pasted.text}</pre></details>
        : <p className="hint">Not saved yet. The next chat scan saves it here, or paste it in Check chat.</p>}</div>);
  const shown = all ? chat : chat.slice(-6);
  return (
    <div>
      <div className="sd-lbl">Their chat <span className="hint" style={{ textTransform: 'none', letterSpacing: 0, fontWeight: 500 }}>{chat.length} messages{l.chatAt ? ', saved ' + ago(l.chatAt) : ''}</span></div>
      <div className="sd-chat">
        {!all && chat.length > 6 && <button className="small ghost" onClick={() => setAll(true)}>Show all {chat.length} messages</button>}
        {shown.map((m: any, k: number) => <div key={k} className={'b ' + (m.f === 'us' ? 'us' : 'them')}><p>{m.t}</p>{m.e && <p className="en">{m.e}</p>}{(m.w || m.at) && <small>{m.w || new Date(m.at).toLocaleString([], { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })}</small>}</div>)}
      </div>
    </div>
  );
}

/* Spanish material carries a plain-English line, so the team knows what they are sharing. */
const isEsItem = (it: any) => /-es\.(png|jpe?g|pdf)$/i.test(String(it.u || '')) || /espa[nñ]ol|\bes\b\)/i.test(String(it.t || '')) || it.lang === 'ES';
function enOf(it: any, all: any[] = []): string {
  if (it.en) return it.en;
  const twin = all.find((x: any) => x.u === String(it.u || '').replace(/-es\./, '-en.'));
  return twin ? 'The Spanish version of "' + String(twin.t).replace(/\s*\((image|imagen)[^)]*\)/i, '') + '". Same content, in Spanish.' : '';
}
/* Logs a Send tap on the lead (the scan later confirms it from the chat). */
function markSent(save: any, l: Lead, it: any, text: boolean) {
  save(l.id, { sentItem: { u: it.u, t: it.t, text } });
}
function Materials({ items, leadId, say, onShow, onDel, textOnly, onSent }: any) {
  if (!items.length) return <p className="hint">Nothing here yet.</p>;
  return (
    <div className="sd-list">
      {items.map((it: any, k: number) => {
        const kd = KIND[kindOf(it)];
        return (
          <div key={k} className={'sd-mat' + (it.sent ? ' was' : '')}>
            <span className="sd-matico"><Ico n={kd.ico} s={20} /></span>
            <div className="m"><b>{it.t}</b>{leadId && it.msg && <span className="sd-matmsg">{it.msg}{isEsItem(it) && it.msgEn ? <i>{it.msgEn}</i> : null}</span>}{isEsItem(it) && <span className="sd-esnote"><b>Spanish.</b> {enOf(it, items) || 'Ask the desk owner what this says before sending.'}{it.msgEn ? ' Sent with: "' + it.msgEn + '"' : ''}</span>}<span className="hint">{kd.label}{it.g ? ' \u00B7 ' + it.g : ''}</span>{it.sent && <span className="sd-sentb">Sent {dayTxt(it.sent.at)}{it.sent.via === 'chat' ? ' (seen in the chat)' : it.sent.by ? ' by ' + String(it.sent.by).split('@')[0] : ''}</span>}{(it.why || it.w) && <span className="w">{it.why || it.w}</span>}</div>
            <div className="sd-matact">
              {canEmbed(it)
                ? <button className="small" onClick={() => { const list = items.filter(canEmbed); onShow({ list, i: Math.max(0, list.indexOf(it)) }); }} title="Show full screen (for screen sharing)"><Ico n="screen" s={17} /> Show</button>
                : <a className="small" href={it.u} target="_blank" rel="noopener noreferrer" title="Opens in a new tab (this site cannot be shown inside the desk)"><Ico n="ext" s={16} /> Open</a>}
              {dlUrl(it) && <a className="small" href={dlUrl(it)} download={dlName(it)} title="Save this file to the phone"><Ico n="down" s={16} /> Download</a>}
              {leadId ? (textOnly && it.msg
                ? <a className="small wa" href={waLink(leadId, it.msg)} target="_blank" rel="noopener noreferrer" title="Sends the words only, no link or file" onClick={() => onSent && onSent(it, true)}><Ico n="send" s={16} /> {it.sent ? 'Again' : 'Send as text'}</a>
                : <a className="small wa" href={waLink(leadId, (it.msg ? it.msg + ' ' : '') + it.u)} target="_blank" rel="noopener noreferrer" onClick={() => onSent && onSent(it, false)}><Ico n="send" s={16} /> {it.sent ? 'Send again' : 'Send'}</a>)
                : <button className="small" onClick={() => copy(it.u, say)}><Ico n="copy" s={16} /> Link</button>}
              {onDel && it.id && <button className="small ghost" onClick={() => onDel(it.id)} aria-label="Remove"><Ico n="close" s={16} /></button>}
            </div>
          </div>
        );
      })}
    </div>
  );
}
/* Full-screen viewer for showing material on a call or before sending it.
   Swipe left or right for the next item, swipe down to close, double-tap a picture to zoom.
   Our own PDFs show as page pictures (iPhone shows only page 1 of a PDF inside a page). */
function pdfPages(u: string): string[] {
  if (!/^https:\/\/seoseason\.com\/desk-media\/.+\.pdf$/.test(u)) return [];
  return [1, 2, 3, 4, 5, 6, 7, 8].map(n => u.replace(/\.pdf$/, '-p-' + n + '.png'));
}
function useLockScroll(on: boolean) {
  useEffect(() => {
    if (!on) return;
    const b = document.body; const prev = b.style.overflow; b.style.overflow = 'hidden';
    return () => { b.style.overflow = prev; };
  }, [on]);
}
/* ── Phone notifications ── */
function isIOS() { return /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1); }
function isStandalone() { return window.matchMedia('(display-mode: standalone)').matches || (navigator as any).standalone === true; }
function pushState(): 'on' | 'off' | 'blocked' | 'na' | 'install' {
  if (typeof window === 'undefined' || !('serviceWorker' in navigator)) return 'na';
  if (isIOS() && !isStandalone()) return 'install';
  if (!('PushManager' in window) || !('Notification' in window)) return 'na';
  if (Notification.permission === 'denied') return 'blocked';
  try { return localStorage.getItem('sd_push') === 'on' && Notification.permission === 'granted' ? 'on' : 'off'; } catch { return 'off'; }
}
function b64u(s: string) { const p = '='.repeat((4 - s.length % 4) % 4); const b = atob((s + p).replace(/-/g, '+').replace(/_/g, '/')); return Uint8Array.from(b, c => c.charCodeAt(0)); }
/* The bell (Manav, 17 Dec 2026): first what came in (every notification, newest first, unread marked), then what is happening
   when (each worker's next and last run, every request with its real state), then the notification hours. */
function NotifySheet({ pushKey, say, onClose, onUnread, go }: any) {
  const [pane, setPane] = useState<'inbox' | 'now' | 'set'>('inbox');
  const [items, setItems] = useState<any[] | null>(null);
  const [hap, setHap] = useState<any>(null);
  useEffect(() => { api('desk_inbox').then(j => { setItems(j.items || []); onUnread?.(j.unread || 0); }).catch((e: any) => { setItems([]); say(e.message); }); }, []);
  useEffect(() => { if (pane === 'now' && !hap) api('desk_happening').then(setHap).catch((e: any) => say(e.message)); }, [pane]);
  const markAll = async () => { try { const j = await api('desk_inbox_read', { all: true }); setItems(xs => (xs || []).map(x => ({ ...x, read: true }))); onUnread?.(j.unread || 0); } catch (e: any) { say(e.message); } };
  const openItem = async (x: any) => { if (!x.read) { try { const j = await api('desk_inbox_read', { ids: [x.id] }); onUnread?.(j.unread || 0); } catch { /* still open it */ } } onClose(); go?.(x.url); };
  const istFmt = (iso: string) => { try { return new Date(iso).toLocaleString('en-US', { timeZone: 'Asia/Kolkata', weekday: 'short', hour: 'numeric', minute: '2-digit' }); } catch { return iso; } };
  const unread = (items || []).filter(x => !x.read).length;
  const [st, setSt] = useState(pushState());
  const [from, setFrom] = useState(() => { try { return Number(localStorage.getItem('sd_push_from') ?? 9); } catch { return 9; } });
  const [to, setTo] = useState(() => { try { return Number(localStorage.getItem('sd_push_to') ?? 23); } catch { return 23; } });
  const [busy, setBusy] = useState(false);
  useLockScroll(true);
  const hours = Array.from({ length: 24 }, (_, h) => h);
  const hl = (h: number) => (h % 12 || 12) + (h < 12 ? ' am' : ' pm');
  const tz = (() => { try { return Intl.DateTimeFormat().resolvedOptions().timeZone; } catch { return 'Asia/Kolkata'; } })();
  const turnOn = async (test: boolean) => {
    setBusy(true);
    try {
      if (!pushKey) throw new Error('Notifications are not ready on the server yet. Try again in a minute.');
      const perm = await Notification.requestPermission();
      if (perm !== 'granted') { setSt(pushState()); throw new Error('Notifications were not allowed on this phone.'); }
      const reg = await navigator.serviceWorker.ready;
      let sub = await reg.pushManager.getSubscription();
      if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64u(pushKey) });
      await api('desk_sub', { sub: sub.toJSON(), tz, from, to, test });
      try { localStorage.setItem('sd_push', 'on'); localStorage.setItem('sd_push_from', String(from)); localStorage.setItem('sd_push_to', String(to)); } catch { /* ignore */ }
      setSt('on'); say(test ? 'On. A test notification is on its way.' : 'Saved');
    } catch (e: any) { say(e.message || 'Could not turn on notifications'); }
    setBusy(false);
  };
  const turnOff = async () => {
    setBusy(true);
    try { const reg = await navigator.serviceWorker.ready; const sub = await reg.pushManager.getSubscription(); if (sub) { await api('desk_unsub', { endpoint: sub.endpoint }); await sub.unsubscribe(); } } catch { /* ignore */ }
    try { localStorage.setItem('sd_push', 'off'); } catch { /* ignore */ }
    setSt(pushState()); setBusy(false); say('Notifications off on this phone');
  };
  const ui = (
    <div className="sd-modal" role="dialog" aria-label="Notifications" onClick={e => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="sd-modalbox">
        <div className="sd-row"><h3 style={{ flex: 1 }}>Notifications</h3><button className="small ghost" onClick={onClose} aria-label="Close"><Ico n="close" s={18} /></button></div>
        <div className="sd-seg" role="tablist">
          <button role="tab" aria-selected={pane === 'inbox'} className={pane === 'inbox' ? 'on' : ''} onClick={() => setPane('inbox')}>Inbox{unread ? ' (' + unread + ')' : ''}</button>
          <button role="tab" aria-selected={pane === 'now'} className={pane === 'now' ? 'on' : ''} onClick={() => setPane('now')}>Happening</button>
          <button role="tab" aria-selected={pane === 'set'} className={pane === 'set' ? 'on' : ''} onClick={() => setPane('set')}>Settings</button>
        </div>
        {pane === 'inbox' && (items === null ? <div className="sd-empty"><span className="sd-spin" /></div> : !items.length ? <div className="sd-empty"><b>Nothing yet</b>Every notification meant for you shows here, newest first, even when your phone did not show it.</div> : <>
          {unread > 0 && <div className="sd-row" style={{ justifyContent: 'flex-end' }}><button className="small" onClick={markAll}>Mark all as read</button></div>}
          <div className="sd-inbox">{items.map(x => <button key={x.id} className={'sd-inb' + (x.read ? '' : ' new')} onClick={() => openItem(x)}>
            <span className="t"><b>{x.title}</b><small>{ago(x.at)}</small></span>
            {x.body && <span className="b">{x.body}</span>}
            <small className="k">{x.kind === 'event' ? 'Update' : x.kind === 'nudge' ? 'To do now' : x.kind === 'practice' ? 'Practice' : x.kind}{' \u00b7 '}{istFmt(x.at)} India time</small>
          </button>)}</div></>)}
        {pane === 'now' && (!hap ? <div className="sd-empty"><span className="sd-spin" /></div> : <>
          <div className="sd-lbl">When things run (India time)</div>
          <div className="sd-inbox">{(hap.schedule || []).map((x: any) => <div key={x.what} className="sd-inb">
            <span className="t"><b>{x.what}</b></span>
            <span className="b">Next: {istFmt(x.next)}{x.last ? ' \u00b7 Last: ' + istFmt(x.last) + ' (' + ago(x.last) + ')' : ''}</span>
            {x.needs && <small className="k">Needs: {x.needs}</small>}
          </div>)}</div>
          <div className="sd-lbl" style={{ marginTop: 12 }}>Requests</div>
          {!(hap.jobs || []).length ? <p className="hint">No requests open or finished in the last day and a half.</p> : <div className="sd-inbox">{hap.jobs.map((j: any, i: number) => <button key={i} className={'sd-inb ' + 'st-' + j.view.state} onClick={() => { onClose(); go?.(j.url); }}>
            <span className="t"><b>{j.kind}: {j.title}</b></span>
            <span className={'b sd-jobst ' + j.view.state}>{j.view.state === 'done' ? 'Ready ' + ago(j.doneAt) : j.view.label}</span>
            <small className="k">Asked {ago(j.at)}{j.by ? ' by ' + String(j.by).split('@')[0] : ''}</small>
          </button>)}</div>}
        </>)}
        {pane === 'set' && st === 'install' && <><p>On iPhone, notifications work only from the desk on your home screen.</p><ol className="sd-ol"><li>Tap the Share button in Safari.</li><li>Tap Add to Home Screen, then Add.</li><li>Open the desk from the new icon and tap the bell again.</li></ol></>}
        {pane === 'set' && st === 'na' && <p>This browser cannot show notifications. Use the desk from your phone's home screen (iPhone 16.4 or newer, or Chrome on Android).</p>}
        {pane === 'set' && st === 'blocked' && <p>Notifications are blocked for this site. Turn them on in your phone's Settings, under Notifications, for Indi Sales, then come back here.</p>}
        {pane === 'set' && (st === 'on' || st === 'off') && <>
          <p className="hint">You get: a lead wrote or called (right away), something you asked for is ready, material ready to send or a follow-up due (every 2 hours at most), and up to 3 practice questions a day when it is quiet. Never outside your hours.</p>
          <div className="sd-grid2">
            <label><span className="sd-lbl">From</span><select value={from} onChange={e => setFrom(Number(e.target.value))}>{hours.map(h => <option key={h} value={h}>{hl(h)}</option>)}</select></label>
            <label><span className="sd-lbl">Until</span><select value={to} onChange={e => setTo(Number(e.target.value))}>{hours.map(h => <option key={h} value={h}>{hl(h)}</option>)}</select></label>
          </div>
          <p className="hint">Your time ({tz.replace(/_/g, ' ')}). Working nights for US leads? Set it to your shift, for example 6 pm until 4 am.</p>
          {st === 'off' ? <button className="acc" disabled={busy} onClick={() => turnOn(true)}>{busy ? 'Turning on...' : 'Turn on notifications'}</button>
            : <div className="sd-row" style={{ gap: 8 }}><button className="acc" style={{ flex: 1 }} disabled={busy} onClick={() => turnOn(true)}>Save and send a test</button><button className="ghost" disabled={busy} onClick={turnOff}>Turn off</button></div>}
        </>}
      </div>
    </div>
  );
  const host = document.querySelector('.sd');
  return host ? createPortal(ui, host) : ui;
}
function Viewer({ list, start, onClose, leadId, onSent }: any) {
  const items: any[] = list && list.length ? list : [];
  const [i, setI] = useState(Math.min(Math.max(0, start || 0), Math.max(0, items.length - 1)));
  const [zoom, setZoom] = useState(false);
  const [bad, setBad] = useState<Record<string, boolean>>({});
  const stage = useRef<HTMLDivElement>(null);
  const g = useRef<{ x: number; y: number; dx: number; dy: number; ax: string; t: number } | null>(null);
  const lastTap = useRef(0);
  useLockScroll(true);
  const it = items[i] || {};
  const u = String(it.u || '');
  const kd = kindOf(it);
  const yt = /youtube|youtu\.be/.test(u);
  const pages = kd === 'pdf' ? pdfPages(u) : [];
  const go = (d: number) => { const n = i + d; if (n < 0 || n >= items.length) return false; setZoom(false); setI(n); return true; };
  useEffect(() => {
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); if (e.key === 'ArrowRight') go(1); if (e.key === 'ArrowLeft') go(-1); };
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k);
  });
  const setT = (x: number, y: number, anim?: boolean) => { const el = stage.current; if (!el) return; el.style.transition = anim ? 'transform .22s ease, opacity .22s ease' : 'none'; el.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)'; el.style.opacity = String(1 - Math.min(0.5, Math.abs(y) / 600)); };
  const ts = (e: React.TouchEvent) => { if (zoom || e.touches.length > 1) { g.current = null; return; } const t = e.touches[0]; g.current = { x: t.clientX, y: t.clientY, dx: 0, dy: 0, ax: '', t: Date.now() }; };
  const tm = (e: React.TouchEvent) => {
    const s0 = g.current; if (!s0) return; const t = e.touches[0];
    s0.dx = t.clientX - s0.x; s0.dy = t.clientY - s0.y;
    if (!s0.ax && Math.hypot(s0.dx, s0.dy) > 10) s0.ax = Math.abs(s0.dx) > Math.abs(s0.dy) ? 'x' : 'y';
    if (s0.ax === 'x') setT(s0.dx * ((i === 0 && s0.dx > 0) || (i === items.length - 1 && s0.dx < 0) ? 0.3 : 1), 0);
    if (s0.ax === 'y' && s0.dy > 0) { const sc = stage.current; if (sc && sc.scrollTop > 0) return; setT(0, s0.dy); }
  };
  const te = () => {
    const s0 = g.current; g.current = null; if (!s0) return;
    const fast = Date.now() - s0.t < 260;
    if (s0.ax === 'x' && (Math.abs(s0.dx) > 90 || (fast && Math.abs(s0.dx) > 40))) { const d = s0.dx < 0 ? 1 : -1; if (go(d)) { setT(-d * 40, 0); requestAnimationFrame(() => setT(0, 0, true)); return; } }
    if (s0.ax === 'y' && (s0.dy > 130 || (fast && s0.dy > 60))) { setT(0, window.innerHeight, true); setTimeout(onClose, 200); return; }
    if (!s0.ax) { const now = Date.now(); if (kd === 'image' && now - lastTap.current < 300) { setZoom(z => !z); lastTap.current = 0; } else lastTap.current = now; }
    setT(0, 0, true);
  };
  const shareFile = async () => {
    try {
      const blob = await fetchWhole(u);
      const name = dlName(it);
      const f = new File([blob], name, { type: blob.type });
      if ((navigator as any).canShare && (navigator as any).canShare({ files: [f] })) { await (navigator as any).share({ files: [f], text: it.msg || '' }); return; }
    } catch (e: any) { if (e && e.name === 'AbortError') return; }
    window.open(u, '_blank', 'noopener');
  };
  const canFile = kd === 'image' || kd === 'pdf' || (kd === 'video' && /\.mp4(\?|$)/i.test(u));
  if (!items.length) return null;
  const host = (typeof document !== 'undefined' && document.querySelector('.sd')) || null;
  const ui = (
    <div className="sd-viewer" role="dialog" aria-label={it.t}>
      <div className="vtop">
        <button className="vclose" onClick={onClose} aria-label="Close"><Ico n="close" s={22} /></button>
        <div className="vt"><b>{it.t}</b>{items.length > 1 && <span className="mono">{(i + 1) + ' of ' + items.length}</span>}</div>
        <a className="vopen" href={u} target="_blank" rel="noopener noreferrer" aria-label="Open in a new tab"><Ico n="ext" s={20} /></a>
      </div>
      <div className={'vstage ' + kd + (zoom ? ' zoom' : '')} ref={stage} onTouchStart={ts} onTouchMove={tm} onTouchEnd={te} onTouchCancel={te}>
        {kd === 'image' ? <img key={u} src={u} alt={it.t} draggable={false} onDoubleClick={() => setZoom(z => !z)} />
          : kd === 'pdf' && pages.length ? <div className="vpages">{pages.filter(pu => !bad[pu]).map((pu, n) => <img key={pu} src={pu} alt={'Page ' + (n + 1)} loading={n ? 'lazy' : 'eager'} onError={() => setBad(b => ({ ...b, [pu]: true }))} />)}</div>
          : kd === 'video' && !yt ? <video key={u} src={u} controls playsInline />
          : <iframe key={u} src={embedUrl(u)} title={it.t} allow="autoplay; fullscreen" />}
      </div>
      {items.length > 1 && <div className="vdots" aria-hidden>{items.map((_: any, n: number) => <i key={n} className={n === i ? 'on' : ''} />)}</div>}
      <div className="vbot">
        {isEsItem(it) ? <p className="vw"><b>In Spanish.</b> {enOf(it, items) || it.w}</p> : it.w && <p className="vw">{it.w}</p>}
        <div className="vacts">
          {dlUrl(it) && (/^https:\/\/(www\.)?seoseason\.com\/m\//.test(u) ? <button className="vsec" onClick={() => saveWhole(it)}><Ico n="down" s={18} /> Download</button> : <a className="vsec" href={dlUrl(it)} download={dlName(it)}><Ico n="down" s={18} /> Download</a>)}
          {canFile && <button className="vsec" onClick={shareFile}><Ico n="send" s={18} /> Share as file</button>}
          {leadId ? <a className="vsend" href={waLink(leadId, (it.msg ? it.msg + ' ' : '') + u)} target="_blank" rel="noopener noreferrer" onClick={() => onSent && onSent(it, false)}><Ico n="check" s={20} /> Send in this chat</a>
            : <button className="vsend" onClick={() => { try { navigator.clipboard.writeText(u); } catch { /* ignore */ } }}><Ico n="copy" s={18} /> Copy link</button>}
        </div>
      </div>
    </div>
  );
  return host ? createPortal(ui, host) : ui;
}

/* A shareable picture of a Google check (1080 x 1350, fits WhatsApp), drawn in the phone itself. */
async function checkImage(res: any, l: Lead): Promise<Blob> {
  const W = 1080, H = 1350; const c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d') as CanvasRenderingContext2D;
  try { await (document as any).fonts?.load?.('700 40px "Space Grotesk"'); } catch { /* system font */ }
  const F = (w: number, px: number, fam = 'Inter') => w + ' ' + px + 'px "' + fam + '", system-ui, sans-serif';
  const wrap = (t: string, mx: number, font: string, max = 2) => { x.font = font; const words = String(t).split(' '); const lines: string[] = []; let cur = ''; for (const w of words) { const n = cur ? cur + ' ' + w : w; if (x.measureText(n).width > mx && cur) { lines.push(cur); cur = w; if (lines.length === max) break; } else cur = n; } if (lines.length < max && cur) lines.push(cur); return lines; };
  x.fillStyle = '#f6f8fb'; x.fillRect(0, 0, W, H);
  x.fillStyle = '#13203d'; x.fillRect(0, 0, W, 300);
  x.fillStyle = '#a5b4fc'; x.font = F(700, 30); x.fillText((res.mode === 'maps' ? 'GOOGLE MAPS' : 'GOOGLE SEARCH') + ', AS CUSTOMERS SEE IT', 70, 92);
  x.fillStyle = '#ffffff'; let y = 160;
  wrap('\u201C' + res.query + '\u201D in ' + String(res.location).replace(/,United States$/, '').replace(/,/g, ', '), W - 140, F(700, 52, 'Space Grotesk'), 2).forEach(t => { x.fillText(t, 70, y); y += 62; });
  x.fillStyle = '#c9d2e6'; x.font = F(500, 26); x.fillText(new Date(res.at).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }), 70, 280);
  y = 350;
  const name = (String(l.site || '').replace(/^https?:\/\/(www\.)?/, '').split('/')[0]) || l.name || 'Your business';
  x.fillStyle = res.found ? '#dcf3e4' : '#fdecd3'; x.beginPath(); (x as any).roundRect(60, y, W - 120, 96, 20); x.fill();
  x.fillStyle = res.found ? '#15803d' : '#b45309'; x.font = F(700, 32);
  wrap(res.found ? name + ' shows at #' + res.found + (res.foundPack ? ' in the Maps 3-pack' : '') : name + ' is not in these results', W - 180, F(700, 32), 1).forEach(t => x.fillText(t, 90, y + 60));
  y += 130;
  (res.results || []).slice(0, 8).forEach((r: any) => {
    const me = res.found && r.position === res.found && (!!r.pack === !!res.foundPack);
    x.fillStyle = me ? '#dcf3e4' : '#ffffff'; x.strokeStyle = me ? '#15803d' : '#d9dee8'; x.lineWidth = me ? 4 : 2;
    x.beginPath(); (x as any).roundRect(60, y, W - 120, 92, 18); x.fill(); x.stroke();
    x.fillStyle = '#5a6479'; x.font = F(700, 28); x.fillText(r.pack ? 'Map ' + r.position : '#' + r.position, 90, y + 56);
    x.fillStyle = '#111a2e'; x.font = F(600, 32); const t1 = wrap(r.title || '', W - 380, F(600, 32), 1)[0] || ''; x.fillText(t1, 230, y + 44);
    x.fillStyle = '#5a6479'; x.font = F(400, 24); const sub = [r.rating ? r.rating + ' \u2605' + (r.reviews ? ' (' + r.reviews + ')' : '') : '', r.site || r.type || ''].filter(Boolean).join('  \u00B7  '); x.fillText(wrap(sub, W - 380, F(400, 24), 1)[0] || '', 230, y + 76);
    y += 104;
  });
  x.fillStyle = '#13203d'; x.fillRect(0, H - 90, W, 90);
  x.fillStyle = '#ffffff'; x.font = F(700, 28); x.fillText('Indi IT Solutions', 70, H - 36);
  x.fillStyle = '#a5b4fc'; x.font = F(500, 24); const ft = 'Results checked live from the US'; x.fillText(ft, W - 70 - x.measureText(ft).width, H - 36);
  return await new Promise<Blob>((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('Could not make the image')), 'image/png'));
}
async function shareCheck(res: any, l: Lead, say: (s: string) => void) {
  try {
    const blob = await checkImage(res, l);
    const file = new File([blob], 'google-check-' + last4(l.id) + '.png', { type: 'image/png' });
    const nav: any = navigator;
    if (nav.canShare && nav.canShare({ files: [file] })) { await nav.share({ files: [file], text: 'Here is what customers in ' + String(res.location).split(',')[0] + ' see on Google right now.' }); return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = file.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    say('Image saved. Send it in the WhatsApp chat.');
  } catch (e: any) { if (e?.name !== 'AbortError') say(e?.message || 'Could not share the image'); }
}

/* ── US Google check: what customers in the lead's city see on Google and Maps (SerpAPI, US location) ── */
function GoogleCheck({ l, say, open: startOpen }: any) {
  const guess = String(l.niche || (l.biz || '').split(/[,(]/)[0] || '').trim();
  const [open, setOpen] = useState(!!startOpen);
  const [q, setQ] = useState(guess);
  const [loc, setLoc] = useState(l.place || '');
  const [mode, setMode] = useState<'maps' | 'web'>('maps');
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<any>((l.gchecks || [])[0] || null);
  const [full, setFull] = useState(false);
  const match = (String(l.site || '').replace(/^https?:\/\/(www\.)?/, '').split('/')[0]) || String(l.name || l.biz || '').split(/[,(]/)[0];
  const run = async (m = mode) => {
    setBusy(true); setRes(null);
    try { const j = await api('desk_serp', { q, loc, mode: m, match, id: l.id }); setRes(j); } catch (e: any) { say(e.message); }
    setBusy(false);
  };
  if (!open) return <button className="sd-callbtn" style={{ borderLeftColor: 'var(--run)' }} onClick={() => setOpen(true)}><Ico n="search" s={20} /><span><b>US Google check</b><small>See Google and Maps as customers in {l.place || 'their city'} see them</small></span></button>;
  return (
    <div className={'sd-gcheck' + (full ? ' full' : '')}>
      <div className="sd-row" style={{ gap: 6 }}>
        <b style={{ flex: 1 }}>US Google check</b>
        <button className="sd-iconbtn" onClick={() => setFull(f => !f)} aria-label={full ? 'Exit full screen' : 'Full screen for screen sharing'}><Ico n={full ? 'close' : 'screen'} s={19} /></button>
        {!full && <button className="sd-iconbtn" onClick={() => setOpen(false)} aria-label="Close"><Ico n="close" s={19} /></button>}
      </div>
      <div className="sd-grid2" style={{ gap: 8 }}>
        <input value={q} onChange={e => setQ(e.target.value)} placeholder="What customers search, e.g. kitchen cabinets" />
        <input value={loc} onChange={e => setLoc(e.target.value)} placeholder="US city, e.g. Houston, TX" />
      </div>
      <div className="sd-quick">
        <button className={'small' + (mode === 'maps' ? ' acc' : '')} onClick={() => { setMode('maps'); run('maps'); }} disabled={busy || !q.trim()}>Maps results</button>
        <button className={'small' + (mode === 'web' ? ' acc' : '')} onClick={() => { setMode('web'); run('web'); }} disabled={busy || !q.trim()}>Google results</button>
        {busy && <span className="sd-spin" />}
      </div>
      {res && (
        <div className="sd-gres">
          <p className="hint">{res.mode === 'maps' ? 'Google Maps' : 'Google'}, as seen in {String(res.location).replace(/,United States$/, '').replace(/,/g, ', ')}, {new Date(res.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}. {res.used ? 'Check ' + res.used + ' of ' + res.cap + ' allowed today (from what is left this month).' : 'Saved check.'}</p>
          <div className={'sd-why ' + (res.found ? 'ok' : 'warn')}><span>{res.found ? nameOf(l) + ' shows at #' + res.found + (res.foundPack ? ' in the Maps 3-pack' : '') + '.' : nameOf(l) + ' is not in these results. These businesses get the calls instead.'}</span></div>
          <div className="sd-quick">
            <button className="small wa" onClick={() => shareCheck(res, l, say)}><Ico n="send" s={16} /> Share as image</button>
            {(l.gchecks || []).length > 1 && <select value="" onChange={e => { const g = (l.gchecks || [])[Number(e.target.value)]; if (g) setRes(g); }} style={{ width: 'auto' }}><option value="">Earlier checks</option>{(l.gchecks || []).map((g: any, k: number) => <option key={k} value={k}>{(g.mode === 'maps' ? 'Maps: ' : 'Google: ') + g.query + ', ' + ago(g.at)}</option>)}</select>}
          </div>
          <ol className="sd-glist">
            {res.results.map((r: any, k: number) => {
              const me = res.found && r.position === res.found && (!!r.pack === !!res.foundPack);
              return (
                <li key={k} className={me ? 'me' : ''}>
                  <span className="pos mono">{r.pack ? 'Map ' + r.position : '#' + r.position}</span>
                  <span className="m"><b>{r.title}</b><span className="hint">{[r.rating ? r.rating + ' \u2605' + (r.reviews ? ' (' + r.reviews + ')' : '') : '', r.type, r.site, r.address].filter(Boolean).join(' \u00B7 ')}</span></span>
                </li>
              );
            })}
          </ol>
        </div>
      )}
    </div>
  );
}

/* ── Spanish call interpreter ──
   The team speaks English; some leads want Spanish. Run this on a second device (a laptop is best)
   next to the phone on speaker: it listens to the lead in Spanish and shows English, and says the
   salesperson's lines out loud in Spanish. Ready phrases cover the call. The whole call is saved
   to the lead's chat, in both languages, for the follow-up and the coach. */
const ES_LINES: [string, string][] = [
  ['Hola, le habla [su nombre] de Indi IT Solutions. Nuestro equipo habla inglés, así que uso un traductor en vivo. Usted puede hablarme en español con toda confianza.', 'Hi, this is [name] from Indi IT Solutions. Our team speaks English, so I use a live translator. Please speak Spanish freely.'],
  ['¿Qué tipo de negocio tiene y en qué ciudad?', 'What kind of business do you have, and in which city?'],
  ['¿Cómo lo encuentran sus clientes hoy? ¿Por Google, Maps, recomendaciones o anuncios?', 'How do customers find you today? Google, Maps, referrals or ads?'],
  ['¿Tiene página web? ¿Me puede enviar el enlace por WhatsApp?', 'Do you have a website? Can you send me the link on WhatsApp?'],
  ['Le voy a enviar por WhatsApp una revisión gratis con los 3 cambios más importantes.', 'I will send you a free check on WhatsApp with the 3 most important changes.'],
  ['La base de SEO y GEO cuesta 350 dólares, un solo pago, sin contrato. La hacemos en su sitio web en 3 a 5 días.', 'The SEO and GEO foundation is $350, one payment, no contract. We do it on your website in 3 to 5 days.'],
  ['Al terminar le mandamos un video corto que le muestra cada cambio.', 'When we finish we send you a short video showing every change.'],
  ['¿Le envío la factura ahora y empezamos mañana?', 'Shall I send the invoice now so we start tomorrow?'],
  ['Disculpe, ¿me lo puede repetir un poco más despacio?', 'Sorry, could you repeat that a little slower?'],
  ['Perfecto. Le escribo por WhatsApp con todo por escrito, en español. ¡Muchas gracias!', 'Perfect. I will write everything to you on WhatsApp, in Spanish. Thank you!'],
];
const trCache: Record<string, any> = {};
async function translate(text: string, to: 'es' | 'en'): Promise<string> {
  const from = to === 'es' ? 'en' : 'es';
  try {
    const T: any = (window as any).Translator;
    if (T) {
      const k = from + to;
      if (!trCache[k]) { const a = await T.availability({ sourceLanguage: from, targetLanguage: to }); if (a !== 'unavailable') trCache[k] = await T.create({ sourceLanguage: from, targetLanguage: to }); }
      if (trCache[k]) return await trCache[k].translate(text);
    }
  } catch { /* fall back to the server */ }
  const j = await api('desk_translate', { text, to });
  if (j.error) throw new Error(j.error);
  return j.text || '';
}
function speakEs(text: string) {
  try {
    const ss = window.speechSynthesis; ss.cancel();
    const u = new SpeechSynthesisUtterance(text.replace(/\[[^\]]*\]/g, ''));
    const vs = ss.getVoices(); const v = vs.find(x => /es-(US|MX)/i.test(x.lang)) || vs.find(x => /^es/i.test(x.lang));
    if (v) u.voice = v; u.lang = v?.lang || 'es-US'; u.rate = 0.95; ss.speak(u);
  } catch { /* no voice */ }
}
function SpanishCall({ l, save, say }: any) {
  const [log, setLog] = useState<{ f: string; es: string; en: string }[]>([]);
  const [listen, setListen] = useState<any>(null);
  const [heard, setHeard] = useState('');
  const [mine, setMine] = useState('');
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);
  const SR: any = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
  useEffect(() => { try { window.speechSynthesis.getVoices(); } catch { /* ignore */ } return () => { try { window.speechSynthesis.cancel(); } catch { /* ignore */ } }; }, []);
  const add = (x: { f: string; es: string; en: string }) => { setLog(g => [...g, x]); setSaved(false); };
  const hearThem = () => {
    if (listen) { listen.stop(); return; }
    if (!SR) { say('This browser cannot listen. Use Chrome on a laptop.'); return; }
    const r = new SR(); r.lang = 'es-US'; r.continuous = true; r.interimResults = true;
    r.onresult = async (e: any) => {
      let interim = '';
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const t = e.results[i][0].transcript.trim();
        if (e.results[i].isFinal && t) { setHeard(''); try { add({ f: 'them', es: t, en: await translate(t, 'en') }); } catch (x: any) { add({ f: 'them', es: t, en: '(could not translate: ' + x.message + ')' }); } }
        else interim += t + ' ';
      }
      setHeard(interim);
    };
    r.onend = () => { setListen(null); setHeard(''); };
    r.onerror = (e: any) => { setListen(null); if (e?.error !== 'no-speech' && e?.error !== 'aborted') say('The microphone stopped (' + (e?.error || 'error') + '). Tap again.'); };
    try { r.start(); setListen(r); act('interp', l.id, 'Used the Spanish interpreter'); } catch { say('Could not start the microphone.'); }
  };
  const sayEs = async (en: string, esReady?: string) => {
    const t = en.trim(); if (!t && !esReady) return;
    if (listen) listen.stop();
    setBusy(true);
    try { const es = esReady || await translate(t, 'es'); speakEs(es); add({ f: 'us', es, en: t }); setMine(''); }
    catch (x: any) { say(x.message); }
    setBusy(false);
  };
  const keep = async () => {
    if (!log.length) return;
    await save(l.id, { callLines: log.map(x => ({ f: x.f, t: x.f === 'us' ? x.es + ' (we said: ' + x.en + ')' : x.es + ' (they said: ' + x.en + ')' })), note: 'Spanish call with the interpreter. They said: ' + log.filter(x => x.f === 'them').map(x => x.en).join(' / ').slice(0, 900) }, 'Call saved to their chat');
    setSaved(true);
  };
  const last = [...log].reverse().find(x => x.f === 'them');
  return (
    <div className="sd-es">
      <div className="sd-lbl">Spanish call interpreter</div>
      <p className="hint">Put the WhatsApp call on speaker. Open this desk on a laptop (Chrome) next to the phone: it hears them in Spanish and speaks your lines in Spanish. Start with the first ready line, so they know a translator is used.</p>
      <button className={'sd-esbig ' + (listen ? 'on' : '')} onClick={hearThem}><Ico n="phone" s={20} /> {listen ? 'Listening to them... tap to pause' : 'Listen to them (Spanish)'}</button>
      {(heard || last) && <div className="sd-esheard">{heard ? <p className="live">{heard}</p> : null}{last && <><p className="en">{last.en}</p><p className="es">{last.es}</p></>}</div>}
      <div className="sd-row" style={{ gap: 8, flexWrap: 'nowrap' }}>
        <input value={mine} onChange={e => setMine(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') sayEs(mine); }} placeholder="Type in English, it speaks Spanish" aria-label="Your line in English" />
        <button className="acc" disabled={busy || !mine.trim()} onClick={() => sayEs(mine)}>{busy ? '...' : 'Say'}</button>
      </div>
      <details className="sd-obj" open><summary>Ready lines (tap to say in Spanish)</summary>
        <div className="sd-eslines">{ES_LINES.map(([es, en], k) => <button key={k} onClick={() => sayEs(en, es)}><b>{en}</b><span>{es}</span></button>)}</div>
      </details>
      {log.length > 0 && <div className="sd-chat" style={{ maxHeight: 260 }}>{log.map((x, k) => <div key={k} className={'b ' + (x.f === 'us' ? 'us' : 'them')}><p>{x.en}</p><small>{x.es}</small></div>)}</div>}
      {log.length > 0 && <button className={saved ? '' : 'acc'} onClick={keep} disabled={saved}>{saved ? 'Saved to their chat' : 'Save this call to their chat (' + log.length + ' lines)'}</button>}
    </div>
  );
}

function CallHelper({ l, meta, save, say, onClose }: any) {
  const [t0, setT0] = useState<number | null>(null);
  const [now, setNow] = useState(Date.now());
  const [note, setNote] = useState('');
  const [show, setShow] = useState<any>(null);
  const [rec, setRec] = useState<any>(null);
  useEffect(() => { const iv = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(iv); }, []);
  /* Speak the call summary: the phone types it (Web Speech, Chrome and Safari) */
  const SR: any = typeof window !== 'undefined' ? ((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition) : null;
  const talk = () => {
    if (rec) { rec.stop(); return; }
    try {
      const r = new SR(); r.lang = 'en-IN'; r.continuous = true; r.interimResults = false;
      r.onresult = (e: any) => { let t = ''; for (let i = e.resultIndex; i < e.results.length; i++) if (e.results[i].isFinal) t += e.results[i][0].transcript + ' '; if (t) setNote(n => (n ? n.trim() + ' ' : '') + t.trim()); };
      r.onend = () => setRec(null); r.onerror = () => { setRec(null); say('The microphone did not work. Type the notes instead.'); };
      r.start(); setRec(r);
    } catch { say('Speaking notes is not available on this phone. Type them instead.'); }
  };
  const secs = t0 ? Math.floor((now - t0) / 1000) : 0;
  const mm = String(Math.floor(secs / 60)).padStart(2, '0') + ':' + String(secs % 60).padStart(2, '0');
  const who = l.name || 'there'; const biz = l.biz || 'your business'; const city = l.place || '';
  const es = l.lang === 'ES';
  const lines: Record<number, string[]> = {
    0: [es ? 'Hola ' + who + ', le habla [su nombre] de Indi IT Solutions. Gracias por escribirnos sobre ' + biz + '.' : 'Hi ' + who + ', this is [your name] from Indi IT Solutions. Thanks for reaching out about ' + biz + '.', es ? '\u00BFC\u00F3mo va el negocio este mes?' : 'How is business this month?'],
    1: ['How do customers find you today: Google, Maps, word of mouth, ads?', 'Roughly how many calls or jobs a week? What is one job worth to you?', 'Who shows up above you on Google' + (city ? ' in ' + city : '') + '?', 'What have you tried so far, and what did not work?'],
    2: ['Share your screen: run the US Google check above (Maps, then Google) to show who gets the calls in their city, then the 3 issues on their own site (use Show below).'],
    3: ['The $350 one-time foundation: fixes titles, pages, schema, Google listing basics and AI search setup, live in 3 to 5 days, with a video walkthrough.', 'One price, one next step. Then stop talking and let them answer.'],
    4: [es ? '\u00BFLe env\u00EDo la factura ahora y empezamos ma\u00F1ana?' : 'Shall I send the invoice now so we can start tomorrow?', 'Not ready? Agree a date and time for the next step before you hang up.'],
  };
  const objections = C.SCN.filter((x: any) => ['price', 'trust', 'close', 'calls'].includes(x.k));
  const mats = (() => { const pk = pickFor(meta, l).items; return [...pk, ...libFor(meta, l).filter((it: any) => langOk(it, l.lang, libFor(meta)) && !pk.some(p => p.u === it.u))]; })();
  const saveNotes = async () => {
    if (!note.trim()) { say('Write what they said first'); return; }
    await save(l.id, { note: 'Call' + (t0 ? ' (' + mm + ')' : '') + ': ' + note.trim(), followAt: new Date(Date.now() + 24 * 36e5).toISOString() }, 'Notes saved. Follow-up set for tomorrow');
    onClose();
  };
  return (
    <div className="sd-callview sd-call" role="dialog" aria-label={'Call helper for ' + nameOf(l)}>
      <div className="vbar">
        <button className="sd-iconbtn" onClick={onClose} aria-label="Close"><Ico n="back" /></button>
        <b>Call: {nameOf(l)}</b>
        <button className={'small ' + (t0 ? '' : 'acc')} onClick={() => setT0(t0 ? null : Date.now())}>{t0 ? mm + ' Stop' : 'Start timer'}</button>
      </div>
      <div className="cbody">
        <div className="sd-quick">
          <a className="small wa" href={waLink(l.id)} target="_blank" rel="noopener noreferrer"><Ico n="phone" s={16} /> Open chat to call</a>
        </div>
        {es ? <SpanishCall l={l} save={save} say={say} /> : <details className="sd-obj"><summary>They speak Spanish? Open the interpreter</summary><SpanishCall l={l} save={save} say={say} /></details>}
        <GoogleCheck l={l} say={say} open={!es} />
        {(l.ai?.win || l.check?.win) && <div className="sd-win"><div className="sd-lbl">How to win them</div><p className="w">{l.check?.win || l.ai?.win}</p></div>}
        <div className="sd-lbl">The 10-minute call</div>
        <ol className="sd-callsteps">
          {C.CALL.map((c: any, k: number) => (
            <li key={k}><div className="h"><span className="sd-chip">{c[0]}</span><b>{c[1]}</b></div><p className="hint">{c[2]}</p>
              <ul>{(lines[k] || []).map((x, j) => <li key={j}>{x}</li>)}</ul></li>
          ))}
        </ol>
        <div className="sd-lbl">Show or send during the call</div>
        <Materials items={mats.map((it: any) => ({ ...it, sent: sentOf(l, it) }))} leadId={l.id} say={say} onShow={setShow} onSent={(it: any, text: boolean) => markSent(save, l, it, text)} />
        <div className="sd-lbl">If they say</div>
        {objections.map((x: any, k: number) => <details key={k} className="sd-obj"><summary>{x.t}</summary><p className="do">{x.do}</p><p className="sd-msg">{es && x.es ? x.es : x.en}</p></details>)}
        <div className="sd-lbl">Notes (save before you leave)</div>
        <textarea rows={4} value={note} onChange={e => setNote(e.target.value)} placeholder="What they said, how interested they sounded, their doubts, what you promised, the next step and date" />
        {SR && <button className={rec ? 'acc' : ''} onClick={talk}><Ico n="phone" s={17} /> {rec ? 'Listening... tap to stop' : 'Speak the summary (30 seconds)'}</button>}
        <button className="acc" onClick={saveNotes}>Save notes</button>
      </div>
      {show && <Viewer list={show.list} start={show.i} leadId={l.id} onClose={() => setShow(null)} onSent={(it: any) => markSent(save, l, it, false)} />}
    </div>
  );
}

/* ── avatar ── */
function Av({ l, big }: { l: Lead; big?: boolean }) {
  const h = hue(String(l.id || ''));
  const t = initials(l);
  return <div className={'sd-av' + (big ? ' big' : '')} style={{ background: 'linear-gradient(140deg,hsl(' + h + ' 62% 52%),hsl(' + ((h + 40) % 360) + ' 58% 40%))' }} aria-hidden>{t || <Ico n="leads" s={big ? 26 : 20} />}</div>;
}

/* Chance to close, drawn as a real arc: 25 fills a quarter of the ring. */
function Gauge({ p, b, small }: { p: number; b: string; small?: boolean }) {
  const v = Math.max(0, Math.min(100, Number(p) || 0));
  return <div className={'sd-gauge ' + (b || '') + (small ? ' sm' : '')} style={{ ['--p' as any]: v }} title={'Chance to close: ' + v + '% (' + (b || '') + ')'} aria-label={'Chance to close ' + v + ' percent'}><b className="mono">{v}<i>%</i></b><small>{b || 'chance'}</small></div>;
}

function StageChip({ k }: { k: string }) {
  const s = STAGE[k] || STAGE.new;
  return <span className={'sd-chip ' + s.tone}>{s.label}</span>;
}

/* ════════════════════════════════════════════════════════════════ */
export default function SalesDesk() {
  const [sess, setS] = useState<Sess | null>(() => getSess());
  useEffect(() => { const f = () => setS(null); window.addEventListener('sd-signout', f); return () => window.removeEventListener('sd-signout', f); }, []);

  /* Pull down to refresh, like an app (Manav, 17 Dec 2026: the desk is saved to his home screen, where there is no browser
     refresh). From the top of the page, pull down past the circle's full turn and let go: the newest desk loads (the
     service worker is asked to update first, so a new deploy arrives too). Not while a viewer or sheet is open. */
  useEffect(() => {
    if (!('ontouchstart' in window)) return;
    const el = document.createElement('div');
    el.setAttribute('aria-hidden', 'true');
    el.style.cssText = 'position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 6px);z-index:120;width:40px;height:40px;margin-left:-20px;border-radius:50%;background:#13203d;color:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.25);font:700 20px/1 system-ui;opacity:0;transform:translateY(-60px);transition:none;pointer-events:none';
    el.textContent = '\u21bb';
    document.body.appendChild(el);
    const LIMIT = 90; let y0 = -1, dy = 0, busy = false;
    const blocked = () => !!document.querySelector('.sd-viewer, .sd-sheet') || window.scrollY > 0;
    const show = (d: number) => { const k = Math.min(1, d / LIMIT); el.style.opacity = String(k); el.style.transform = 'translateY(' + Math.round(Math.min(d, LIMIT) * 0.8 - 30) + 'px) rotate(' + Math.round(k * 300) + 'deg)'; el.style.background = k >= 1 ? '#16a34a' : '#13203d'; };
    const start = (e: TouchEvent) => { if (busy || e.touches.length !== 1 || blocked()) { y0 = -1; return; } y0 = e.touches[0].clientY; dy = 0; el.style.transition = 'none'; };
    const move = (e: TouchEvent) => { if (y0 < 0 || busy) return; if (window.scrollY > 0) { y0 = -1; show(0); return; } dy = e.touches[0].clientY - y0; show(Math.max(0, dy)); };
    const end = async () => {
      if (y0 < 0 || busy) return; y0 = -1;
      if (dy < LIMIT) { el.style.transition = 'transform .2s, opacity .2s'; show(0); return; }
      busy = true; el.style.transition = 'none'; el.style.transform = 'translateY(40px)'; el.animate([{ transform: 'translateY(40px) rotate(0deg)' }, { transform: 'translateY(40px) rotate(360deg)' }], { duration: 700, iterations: Infinity });
      try { const r = await navigator.serviceWorker?.getRegistration(); await Promise.race([r?.update(), new Promise(res => setTimeout(res, 1500))]); } catch { /* reload anyway */ }
      window.location.reload();
    };
    window.addEventListener('touchstart', start, { passive: true });
    window.addEventListener('touchmove', move, { passive: true });
    window.addEventListener('touchend', end);
    window.addEventListener('touchcancel', end);
    return () => { window.removeEventListener('touchstart', start); window.removeEventListener('touchmove', move); window.removeEventListener('touchend', end); window.removeEventListener('touchcancel', end); el.remove(); };
  }, []);

  useEffect(() => {
    const id = 'sd-fonts';
    if (!document.getElementById(id)) {
      const l = document.createElement('link'); l.id = id; l.rel = 'stylesheet';
      l.href = 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap';
      document.head.appendChild(l);
    }
    const prev = document.title; document.title = 'Indi IT sales desk';
    let meta = document.querySelector('meta[name="robots"]') as HTMLMetaElement | null;
    const hadMeta = !!meta; const prevRobots = meta?.content;
    if (!meta) { meta = document.createElement('meta'); meta.name = 'robots'; document.head.appendChild(meta); }
    meta.content = 'noindex,nofollow';
    const added: HTMLElement[] = [];
    const addTag = (tag: string, attrs: Record<string, string>) => { const el = document.createElement(tag); Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v)); document.head.appendChild(el); added.push(el); };
    document.querySelectorAll('link[rel="manifest"]').forEach(el => { (el as HTMLLinkElement).dataset.sdOff = '1'; el.setAttribute('rel', 'manifest-off'); });
    addTag('link', { rel: 'manifest', href: '/sales-desk.webmanifest' });
    addTag('link', { rel: 'apple-touch-icon', href: '/sales-desk-180.png' });
    addTag('meta', { name: 'apple-mobile-web-app-capable', content: 'yes' });
    addTag('meta', { name: 'mobile-web-app-capable', content: 'yes' });
    addTag('meta', { name: 'apple-mobile-web-app-title', content: 'Indi Sales' });
    addTag('meta', { name: 'apple-mobile-web-app-status-bar-style', content: 'black-translucent' });
    addTag('meta', { name: 'theme-color', content: '#13203d' });
    return () => { added.forEach(el => el.remove()); document.querySelectorAll('link[data-sd-off]').forEach(el => { el.setAttribute('rel', 'manifest'); delete (el as HTMLLinkElement).dataset.sdOff; }); document.title = prev; if (meta) { if (hadMeta) meta.content = prevRobots || ''; else meta.remove(); } };
  }, []);

  return (
    <div className="sd">
      <style>{CSS}</style>
      {!sess ? <SignIn onIn={(s0: Sess) => { setSess(s0); setS(s0); }} />
        : <Desk email={sess.email} onSignOut={() => { setSess(null); setS(null); }} />}
    </div>
  );
}

function SignIn({ onIn }: { onIn: (s0: Sess) => void }) {
  const [email, setEmail] = useState(() => { try { return localStorage.getItem('sd_email') || ''; } catch { return ''; } });
  const [code, setCode] = useState('');
  const [step, setStep] = useState<'email' | 'code'>('email');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [noEmail, setNoEmail] = useState(false);
  const start = async (e?: React.FormEvent) => {
    e?.preventDefault(); setBusy(true); setErr('');
    try { const j = await api('desk_login_start', { email }); setNoEmail(!!j.noEmail); try { localStorage.setItem('sd_email', email.trim().toLowerCase()); } catch { /* ignore */ } setStep('code'); setCode(''); }
    catch (er: any) { setErr(er.message); }
    setBusy(false);
  };
  const verify = async (e?: React.FormEvent) => {
    e?.preventDefault(); if (code.replace(/\D/g, '').length !== 6) return; setBusy(true); setErr('');
    try { const j = await api('desk_login_verify', { email, code }); onIn({ token: j.token, email: j.email, owner: !!j.owner, exp: Date.now() + (j.days || 30) * 864e5 }); }
    catch (er: any) { setErr(er.message); }
    setBusy(false);
  };
  return (
    <div className="sd-login">
      <form className="sd-card" onSubmit={step === 'email' ? start : verify}>
        <div className="sd-brand" style={{ color: 'var(--ink)', padding: 0 }}>Indi IT <span style={{ color: 'var(--acc)' }}>sales desk</span><small style={{ color: 'var(--muted)' }}>For the team that answers our ad leads on WhatsApp</small></div>
        {step === 'email' ? (<>
          <label className="hint" htmlFor="sd-em">Your work email</label>
          <input id="sd-em" type="email" required autoComplete="email" inputMode="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="name@company.com" />
          <button className="acc" disabled={busy}>{busy ? 'Please wait...' : 'Next'}</button>
          <button type="button" className="small ghost" onClick={() => { if (email.trim()) { try { localStorage.setItem('sd_email', email.trim().toLowerCase()); } catch { /* ignore */ } setStep('code'); setNoEmail(true); } }}>I already have a code</button>
          <p className="hint">Only people on the sales team can sign in. You stay signed in on this phone for 30 days.</p>
        </>) : (<>
          {noEmail ? <p>Type the 6-digit sign-in code Manav gave you for <b>{email}</b> (he makes it in the desk under Dashboard, Salespeople).</p>
            : <p>If <b>{email}</b> is on the team, a 6-digit code is on its way. It can take a minute; check spam too. Manav can also give you a code.</p>}
          <input type="text" inputMode="numeric" autoComplete="one-time-code" pattern="[0-9]*" maxLength={6} value={code} onChange={e => { const v = e.target.value.replace(/\D/g, '').slice(0, 6); setCode(v); }} placeholder="6-digit code" aria-label="6-digit code" style={{ fontSize: 26, letterSpacing: 8, textAlign: 'center', fontFamily: 'var(--display)' }} autoFocus />
          <button className="acc" disabled={busy || code.length !== 6}>{busy ? 'Checking...' : 'Sign in'}</button>
          <div className="sd-row"><button type="button" className="small ghost" onClick={() => start()} disabled={busy}>Send a new code</button><div className="sd-sp" /><button type="button" className="small ghost" onClick={() => { setStep('email'); setErr(''); }}>Change email</button></div>
        </>)}
        {err && <div className="sd-why bad"><span>{err}</span></div>}
      </form>
    </div>
  );
}

/* ════════════════════════════════════════════════════════════════ */
function Desk({ email, onSignOut }: { email: string; onSignOut: () => void }) {
  const [tab, setTab] = useState<Tab>(() => { try { return (sessionStorage.getItem('sd_tab') as Tab) || 'today'; } catch { return 'today'; } });
  const [leads, setLeads] = useState<Lead[]>([]);
  const [meta, setMeta] = useState<any>({});
  const [me, setMe] = useState<{ email: string; owner: boolean }>({ email, owner: false });
  const [team, setTeam] = useState<{ name: string; email: string }[]>([]);
  const [staff, setStaff] = useState<any[]>([]);
  const [state, setState] = useState<'load' | 'ok' | 'err'>('load');
  const [err, setErr] = useState('');
  const [toast, setToast] = useState('');
  const [undoId, setUndoId] = useState('');
  const [open, setOpen] = useState<string | null>(null);
  /* Today's green button on a lead being revived opens its card straight on the Revive steps (Manav, 21 Dec 2026) */
  const [reviveOpen, setReviveOpen] = useState('');
  const openPlain = useCallback((id: string | null) => { setReviveOpen(''); setOpen(id); }, []);
  /* one click from the log or the file list to where a file was made */
  const goSrc = useCallback((src: string) => {
    const [k, id] = String(src || '').split(':'); if (!id) return;
    if (k === 'lead') { setTab('leads'); openPlain(id); } else if (k === 'fiverr') { setTab('fiverr'); setFdOpen(id + '#' + Date.now()); } else if (k === 'wv') { setTab('work'); setWvOpen(id + '#' + Date.now()); }
  }, [openPlain]);
  const [checkFor, setCheckFor] = useState<string>('');
  const [pushKey, setPushKey] = useState('');
  const [bell, setBell] = useState(false);
  const [unread, setUnread] = useState(0);
  /* Unread count for the bell: on open, every 90 s while the desk is in view, and whenever it comes back to the front */
  useEffect(() => {
    let dead = false;
    const pull = () => { if (document.visibilityState !== 'visible') return; api('desk_inbox').then(j => { if (!dead) setUnread(j.unread || 0); }).catch(() => { /* keep the last count */ }); };
    pull(); const iv = setInterval(pull, 90_000); document.addEventListener('visibilitychange', pull);
    return () => { dead = true; clearInterval(iv); document.removeEventListener('visibilitychange', pull); };
  }, []);
  /* Open a desk address from the bell (same rules as a deep link from a phone notification) */
  const goTo = (url: string) => {
    try {
      const q = new URL(url, location.origin).searchParams;
      const t = q.get('tab'); const ld = q.get('lead'); const fv = q.get('fiverr'); const wv = q.get('wv');
      if (fv) { setTab('fiverr'); setFdOpen(fv); } else if (wv) { setTab('work'); setWvOpen(wv); } else if (t && ['today', 'leads', 'check', 'book', 'team', 'fiverr', 'work'].includes(t)) setTab(t as Tab);
      if (ld) setOpen(ld);
    } catch { /* ignore a bad address */ }
  };
  /* Links from a notification: /sales-desk?lead=<id> opens the lead, ?tab=book&s=drill opens that part of the Playbook */
  const [bookSec, setBookSec] = useState('');
  const [fdOpen, setFdOpen] = useState('');
  const [wvOpen, setWvOpen] = useState('');
  useEffect(() => {
    try {
      const q = new URLSearchParams(window.location.search);
      const t = q.get('tab'); const ld = q.get('lead'); const sec = q.get('s');
      if (t && ['today', 'leads', 'check', 'book', 'team', 'fiverr', 'work'].includes(t)) setTab(t as Tab);
      const fv = q.get('fiverr'); if (fv) { setTab('fiverr'); setFdOpen(fv); }
      const wv = q.get('wv'); if (wv) { setTab('work'); setWvOpen(wv); }
      if (sec) setBookSec(sec);
      if (ld && /^\d{8,16}$/.test(ld)) setOpen(ld);
      if (t || ld || q.get('fiverr') || q.get('wv')) window.history.replaceState(null, '', window.location.pathname);
    } catch { /* ignore */ }
  }, []);
  const tRef = useRef<any>(null);

  useEffect(() => { try { localStorage.removeItem('sd_return'); } catch { /* ignore */ } }, []);
  const say = useCallback((s: string, undo?: string) => { setToast(s); setUndoId(undo || ''); clearTimeout(tRef.current); tRef.current = setTimeout(() => { setToast(''); setUndoId(''); }, undo ? 9000 : 2600); }, []);
  useEffect(() => { try { sessionStorage.setItem('sd_tab', tab); } catch { /* ignore */ } window.scrollTo(0, 0); }, [tab]);
  /* Activity log: opening the desk, opening a lead, and every WhatsApp, call or download tap */
  useEffect(() => {
    let lastOpen = 0;
    const opened = () => { if (Date.now() - lastOpen > 30 * 60e3) { lastOpen = Date.now(); act('signin', '', 'Opened the desk'); } };
    opened();
    const onVis = () => { if (document.visibilityState === 'hidden') flushAct(); else opened(); };
    const onClick = (e: MouseEvent) => {
      const a = (e.target as HTMLElement)?.closest?.('a'); if (!a) return;
      const href = a.getAttribute('href') || '';
      const m = href.match(/wa\.me\/(\d+)(\?text=)?/);
      const label = (a.getAttribute('aria-label') || a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 50);
      if (m) { act('wa', m[1], (m[2] ? 'Opened WhatsApp with a message' : 'Opened the WhatsApp chat') + (label ? ' (' + label + ')' : '')); flushAct(); return; }
      if (href.startsWith('tel:')) { act('call', CUR_LEAD, 'Tapped to call'); flushAct(); return; }
      if (a.hasAttribute('download') && !/^blob:/.test(href)) act('download', CUR_LEAD, 'Downloaded ' + (a.getAttribute('download') || 'a file'), { src: CUR_SRC, url: href });
    };
    document.addEventListener('visibilitychange', onVis);
    document.addEventListener('click', onClick, true);
    return () => { document.removeEventListener('visibilitychange', onVis); document.removeEventListener('click', onClick, true); flushAct(); };
  }, []);
  useEffect(() => {
    CUR_LEAD = open || ''; CUR_SRC = open ? 'lead:' + open : '';
    if (open && Date.now() - (actSeen[open] || 0) > 10 * 60e3) { actSeen[open] = Date.now(); act('open', open, 'Opened the lead'); }
  }, [open]);

  const load = useCallback(async (quiet?: boolean) => {
    try {
      const j = await api('desk_list');
      setLeads(j.leads || []); setMeta(j.meta || {}); setMe(j.me || { email, owner: false }); setTeam(j.team || []); setStaff(j.staff || []); if (j.pushKey) setPushKey(j.pushKey);
      setState('ok');
    } catch (e: any) { if (!quiet) { setState('err'); setErr(e.message); } }
  }, [email]);
  useEffect(() => {
    load();
    const iv = setInterval(() => { if (document.visibilityState === 'visible') load(true); }, 60000);
    const onVis = () => { if (document.visibilityState === 'visible') load(true); };
    document.addEventListener('visibilitychange', onVis);
    return () => { clearInterval(iv); document.removeEventListener('visibilitychange', onVis); };
  }, [load]);

  const putLead = useCallback((l: Lead) => setLeads(ls => { const i = ls.findIndex(x => x.id === l.id); if (i < 0) return [l, ...ls]; const c = ls.slice(); c[i] = l; return c; }), []);
  const save = useCallback(async (id: string, patch: Record<string, any>, msg?: string) => {
    try {
      const j = await api('desk_save', { id, patch }); putLead(j.lead);
      const undoable = patch.stage !== undefined || patch.sentAt || patch.owner !== undefined || patch.followAt !== undefined || patch.noCall !== undefined;
      if (msg) say(msg, undoable ? id : undefined); return j.lead;
    }
    catch (e: any) { say(e.message); return null; }
  }, [putLead, say]);

  const mine = useCallback((l: Lead) => me.owner || !l.owner || l.owner === me.email, [me]);
  const active = useMemo(() => leads.filter(l => l.stage !== 'won' && l.stage !== 'lost'), [leads]);
  const queue = useMemo(() => active.filter(mine).map(l => ({ l, u: urgency(l) })).filter(x => x.u.score >= 40).sort((a, b) => b.u.score - a.u.score), [active, mine]);

  const scanState = meta.lastScanAt ? (Date.now() - Date.parse(meta.lastScanAt) < 14 * 36e5 ? 'on' : 'mid') : 'off';
  const tabs: { k: Tab; label: string; short?: string; ico: string; cnt?: number; alert?: boolean }[] = [
    { k: 'today', label: 'Today', ico: 'today', cnt: queue.length, alert: queue.some(x => x.u.tone === 'bad') },
    { k: 'leads', label: 'Leads', ico: 'leads', cnt: active.length },
    { k: 'fiverr' as Tab, label: 'Fiverr (Manav S)', short: 'Fiverr', ico: 'fiverr' },
    { k: 'work' as Tab, label: 'Work videos', short: 'Work', ico: 'video' },
    { k: 'book', label: 'Playbook', ico: 'book' },
    { k: 'team', label: 'Progress', ico: 'team' },
    { k: 'check', label: 'Check chat', ico: 'check' },
  ];
  const openLead = leads.find(l => l.id === open) || null;
  const [mini, setMini] = useState(false);
  useEffect(() => { setMini(false); }, [open]);
  useLockScroll(!!openLead);
  /* Swipe right anywhere on the lead to go back, like iPhone apps. The sheet follows the finger. */
  const sheetRef = useRef<HTMLDivElement>(null);
  const sw = useRef<{ x: number; y: number; dx: number; ax: string; t: number } | null>(null);
  const swS = (e: React.TouchEvent) => { const t = e.touches[0]; const tag = (e.target as HTMLElement).closest('input,textarea,select,.sd-pills,.sd-strip,.sd-viewer,.sd-call,.sd-gcheck.full,iframe'); sw.current = tag ? null : { x: t.clientX, y: t.clientY, dx: 0, ax: '', t: Date.now() }; };
  const swM = (e: React.TouchEvent) => { const s0 = sw.current; if (!s0) return; const t = e.touches[0]; const dx = t.clientX - s0.x, dy = t.clientY - s0.y; if (!s0.ax && Math.hypot(dx, dy) > 12) s0.ax = Math.abs(dx) > Math.abs(dy) * 1.3 && dx > 0 ? 'x' : 'y'; if (s0.ax !== 'x') return; s0.dx = Math.max(0, dx); const el = sheetRef.current; if (el) { el.style.transition = 'none'; el.style.transform = 'translate3d(' + s0.dx + 'px,0,0)'; } };
  const swE = () => { const s0 = sw.current; sw.current = null; const el = sheetRef.current; if (!s0 || s0.ax !== 'x' || !el) return; const fast = Date.now() - s0.t < 280; el.style.transition = 'transform .22s ease'; if (s0.dx > 110 || (fast && s0.dx > 50)) { el.style.transform = 'translate3d(100%,0,0)'; setTimeout(() => setOpen(null), 200); } else { el.style.transform = 'translate3d(0,0,0)'; setTimeout(() => { if (el) { el.style.transform = ''; el.style.transition = ''; } }, 230); } };
  const goCheck = (id: string) => { setCheckFor(id); setOpen(null); setTab('check'); };

  return (
    <div className="sd-shell">
      <aside className="sd-rail">
        <div className="sd-brand">Indi IT <span>sales desk</span><small>Ad leads on WhatsApp</small></div>
        <nav className="sd-nav">
          {tabs.map(t => <button key={t.k} className={tab === t.k ? 'on' : ''} onClick={() => setTab(t.k)}><span className="ico"><Ico n={t.ico} s={19} /></span>{t.label}{t.cnt ? <span className={'cnt' + (t.alert ? ' alert' : '')}>{t.cnt}</span> : null}</button>)}
        </nav>
        <div className="sd-railfoot">
          <div><span className={'sd-dot ' + scanState} />Chats read {meta.lastScanAt ? ago(meta.lastScanAt) : 'not yet'}</div>
          <div style={{ wordBreak: 'break-all' }}>{me.email}</div>
          <button className="small ghost" style={{ color: 'var(--railink)', alignSelf: 'flex-start', padding: '4px 0' }} onClick={() => { if (window.confirm('Sign out of the sales desk?')) onSignOut(); }}>Sign out</button>
        </div>
      </aside>
      <main className="sd-main">
        <div className="sd-top">
          <div className="t">Indi IT <span>sales desk</span></div>
          <div className="meta"><span className={'sd-dot ' + scanState} />{meta.lastScanAt ? 'Read ' + ago(meta.lastScanAt) : 'Not read yet'}</div>
          <button className={'sd-bell' + (tab === 'check' ? ' on' : '')} aria-label="Check chat" title="Check chat" onClick={() => setTab('check')}><Ico n="check" s={20} /></button>
          <button className="sd-bell" aria-label={'Notifications' + (unread ? ', ' + unread + ' unread' : '')} onClick={() => setBell(true)}><Ico n="bell" s={20} />{unread ? <b className="cnt">{unread > 99 ? '99+' : unread}</b> : pushState() !== 'on' && <i />}</button>
          <button className="me" title={'Signed in as ' + me.email + '. Tap to sign out.'} onClick={() => { if (window.confirm('Sign out of the sales desk on this phone?')) onSignOut(); }}>{(me.email || '?')[0].toUpperCase()}</button>
        </div>
        <div className="sd-wrap">
          {bell && <NotifySheet pushKey={pushKey} say={say} onClose={() => setBell(false)} onUnread={setUnread} go={goTo} />}
          {state === 'ok' && tab === 'today' && pushState() === 'off' && <button className="sd-pushban" onClick={() => setBell(true)}><Ico n="bell" s={20} /><span><b>Turn on notifications</b><br />Hear when a lead writes, when something is ready to send, and get a quick practice question when it is quiet.</span></button>}
          {state === 'load' && <div className="sd-empty"><span className="sd-spin" /></div>}
          {state === 'err' && <div className="sd-card"><h3>Could not load the desk</h3><p className="hint" style={{ margin: '6px 0 10px' }}>{err}</p><button onClick={() => load()}>Try again</button></div>}
          {state === 'ok' && tab === 'today' && <Today queue={queue} all={active} meta={meta} save={save} say={say} onOpen={openPlain} onRevive={(id: string) => { setReviveOpen(id); setOpen(id); }} />}
          {state === 'ok' && tab === 'leads' && <Leads leads={leads} me={me} team={team} meta={meta} save={save} onCheck={goCheck} onOpen={openPlain} onAdded={(l) => { putLead(l); setOpen(l.id); }} say={say} />}
          {state === 'ok' && tab === 'check' && <Check leads={leads} preset={checkFor} onDone={(l) => { if (l) putLead(l); }} say={say} onOpen={openPlain} />}
          {state === 'ok' && tab === 'book' && <Playbook meta={meta} me={me} say={say} setMeta={setMeta} start={bookSec} />}
          {state === 'ok' && tab === 'fiverr' && <FiverrDesk say={say} start={fdOpen} owner={!!me.owner} />}
          {state === 'ok' && tab === 'work' && <WorkVideos say={say} start={wvOpen} me={me} />}
          {state === 'ok' && tab === 'team' && <Team leads={leads} meta={meta} me={me} team={team} staff={staff} reload={() => load(true)} say={say} onOpen={openPlain} onGo={goSrc} />}
        </div>
      </main>
      <nav className="sd-tabs" aria-label="Sections">
        {tabs.filter(t => MAIN_TABS.includes(t.k)).map(t => <button key={t.k} className={tab === t.k ? 'on' : ''} onClick={() => setTab(t.k)} aria-current={tab === t.k ? 'page' : undefined}><span className="ico"><Ico n={t.ico} /></span>{t.short || t.label}{t.k === 'today' && t.cnt ? <span className="badge">{t.cnt}</span> : null}</button>)}
      </nav>
      {openLead && (
        <div className="sd-sheet" onClick={(e) => { if (e.target === e.currentTarget) setOpen(null); }}>
          <div className="in" ref={sheetRef} role="dialog" aria-label={nameOf(openLead)} onScroll={(e) => { const m = e.currentTarget.scrollTop > 110; if (m !== mini) setMini(m); }} onTouchStart={swS} onTouchMove={swM} onTouchEnd={swE} onTouchCancel={swE}>
            <div className={'x' + (mini ? ' mini' : '')}>
              <button className="sd-backbtn" onClick={() => setOpen(null)} aria-label="Back to leads"><Ico n="back" s={20} /><span>Leads</span></button>
              <div className="xt" aria-hidden={!mini}><b>{openLead.name || openLead.biz || openLead.place || phoneFmt(openLead.id)}</b><span>{STAGE[openLead.stage || 'new']?.label}</span></div>
              <a className="sd-wabtn" href={waLink(openLead.id)} target="_blank" rel="noopener noreferrer" aria-label="Open this chat in WhatsApp"><Ico n="check" s={20} /></a>
            </div>
            <LeadCard l={openLead} me={me} team={team} meta={meta} save={save} say={say} onCheck={goCheck} sheet onClose={() => { setOpen(null); setReviveOpen(''); }} startRevive={reviveOpen === openLead.id} />
          </div>
        </div>
      )}
      {toast && <div className="sd-toast" role="status">{toast}{undoId && <button className="sd-undo" onClick={async () => { const id = undoId; setToast(''); setUndoId(''); try { const j = await api('desk_save', { id, patch: { undo: true } }); putLead(j.lead); say('Undone. Back as it was.'); } catch (e: any) { say(e.message); } }}>Undo</button>}</div>}
    </div>
  );
}

/* ── Today: one short list, grouped by what to do, most urgent first ── */
const GROUPS: { k: string; title: string; hint: string; tone: string }[] = [
  { k: 'call', title: 'Call back now', hint: 'They called us and nobody answered', tone: 'bad' },
  { k: 'reply', title: 'Reply now', hint: 'They wrote last and are waiting', tone: 'bad' },
  { k: 'pay', title: 'Get paid', hint: 'Invoice sent, not paid yet', tone: 'warn' },
  { k: 'follow', title: 'Follow-ups due', hint: 'We wrote last; time to nudge', tone: 'warn' },
  { k: 'move', title: 'Keep it moving', hint: 'Free check, offer or call due', tone: 'run' },
];
/* When WhatsApp was last read and when the next full read is, in India time (Manav, 17 Dec 2026: he could not see whether the
   evening read had happened once the header hid "Read ... ago" on phones). Full reads at 10:17 am and 6:17 pm India time. */
function scanLine(at?: string) {
  const ist = (d: Date) => d.toLocaleString('en-US', { timeZone: 'Asia/Kolkata', hour: 'numeric', minute: '2-digit', weekday: 'short' }).replace(',', '');
  const now = new Date();
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Kolkata', hour12: false, hour: '2-digit', minute: '2-digit' }).formatToParts(now).map(x => [x.type, x.value]));
  const mins = (+p.hour % 24) * 60 + +p.minute;
  const nextTxt = mins < 617 ? 'today 10:17 am' : mins < 1097 ? 'today 6:17 pm' : 'tomorrow 10:17 am';
  return (at ? 'WhatsApp chats read ' + ist(new Date(at)) + ' India time (' + ago(at) + ')' : 'WhatsApp chats not read yet') + '. Next full read ' + nextTxt + '.';
}
function Today({ queue, all, meta, save, say, onOpen, onRevive }: any) {
  const [q, setQ] = useState('');
  const [g, setG] = useState('');
  const [pending, setPending] = useState<Record<string, boolean>>({});
  const list = queue as { l: Lead; u: any }[];
  const norm = (x: any) => String(x || '').toLowerCase();
  const qq = norm(q).trim(); const qd = qq.replace(/\D/g, '');
  const shown = list.filter(({ l, u }) => (!g || u.kind === g) && (!qq || (qd.length >= 3 && String(l.id).includes(qd)) || [l.name, l.biz, l.place].some(x => norm(x).includes(qq))));
  const later = (all as Lead[]).length - list.length;
  const count = (k: string) => list.filter(x => x.u.kind === k).length;
  const sent = async (l: Lead) => {
    const follow = new Date(Date.now() + (l.stage === 'new' ? 4 : 24) * 36e5).toISOString();
    setPending(p => { const c = { ...p }; delete c[l.id]; return c; });
    await save(l.id, { sentAt: true, followAt: follow }, 'Saved. Next follow-up ' + whenTxt(follow));
  };
  return (<>
    <div><h1>Today</h1><p className="hint">{list.length ? list.length + ' leads need you, most urgent first' : 'Nobody is waiting on you right now'}{later > 0 ? '. ' + later + ' more are waiting on the client.' : ''}</p>
      <p className="hint sd-readline"><span className={'sd-dot ' + (meta.lastScanAt ? (Date.now() - Date.parse(meta.lastScanAt) < 14 * 36e5 ? 'on' : 'mid') : 'off')} />{scanLine(meta.lastScanAt)}</p></div>
    {meta.ownerNote && <div className="sd-why run"><span>{meta.ownerNote}</span></div>}
    <div className="sd-search"><span className="ico"><Ico n="search" s={18} /></span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Find a lead: name, business, city or last digits" aria-label="Find a lead" /></div>
    <div className="sd-tiles">
      {GROUPS.slice(0, 4).map(x => <button key={x.k} className={'sd-tile ' + x.tone + (g === x.k ? ' on' : '')} onClick={() => setG(g === x.k ? '' : x.k)} aria-pressed={g === x.k}><b className="mono">{count(x.k)}</b><span>{x.title}</span></button>)}
    </div>
    {g && <button className="sd-linkbtn" onClick={() => setG('')}>Showing {GROUPS.find(x => x.k === g)?.title}. Show all {list.length}</button>}
    {!shown.length && <div className="sd-card sd-empty"><b>{list.length ? 'No lead matches' : 'All clear'}</b>{list.length ? 'Try fewer letters or the last 4 digits.' : 'New messages and due follow-ups appear here. Use Check chat after any new message.'}</div>}
    {GROUPS.map(grp => {
      const rows = shown.filter(x => x.u.kind === grp.k);
      if (!rows.length) return null;
      return (
        <section key={grp.k} className="sd-group">
          <div className="sd-ghead"><span className={'sd-gdot ' + grp.tone} /><h3>{grp.title}</h3><span className="sd-gcount">{rows.length}</span><span className="hint sd-ghint">{grp.hint}</span></div>
          <div className="sd-list">
            {rows.map(({ l, u }) => {
              const m = bestMessage(l);
              /* A lead being revived: the next message is the revive touch, built in its panel (often from today's Google
                 search, with a screenshot). The old chat-scan message was already sent, so it is never offered here. */
              const rv = l.revive && l.waiting !== 'us' ? l.revive : null;
              const rvMsg = rv && !rv.wait ? reviveMsg(l, rv, null, null, false).text : '';
              return (
                <div key={l.id} className="sd-trow">
                  <button className="sd-tmain" onClick={() => onOpen(l.id)} aria-label={'Open ' + nameOf(l)}>
                    <Av l={l} />
                    <span className="m">
                      <span className="n"><span className="nm">{nameOf(l)}</span><span className="d4 mono">{'\u2026' + last4(l.id)}</span>{l.lang === 'ES' && <span className="es">ES</span>}<span className="tm">{l.lastLeadAt && l.waiting === 'us' ? ago(l.lastLeadAt).replace(' ago', '') : l.followAt ? whenTxt(l.followAt).replace('due ', '').replace(' ago', '') : ''}</span></span>
                      <span className="s">{u.why}{l.ourStatus === 'read' && l.waiting !== 'us' ? ' Read' + (l.readAt ? ' ' + ago(l.readAt) : '') + ', no reply.' : l.ourStatus === 'sent' ? ' Not delivered yet.' : ''}{(() => { const t = theirTime(l); return t && t.tone === 'bad' ? ' Night there.' : ''; })()}</span>
                      {rv ? <>
                        <span className="s"><b>Revive {Math.min(rv.touch, 4)}/4:</b> {rv.wait ? 'on hold' : rv.title}</span>
                        <span className="s2">{rv.wait ? 'Send nothing new yet: ' + rv.wait : rvMsg ? 'Message ready: ' + rvMsg : "Tap the green button: one Google search for today's results writes this message" + (rv.media ? ', with the screenshot to send' : '') + '.'}</span>
                      </> : <span className="s2">{m.text}</span>}
                    </span>
                  </button>
                  <div className="sd-tact">
                    {rv ? <button className="sd-round wa" onClick={() => onRevive(l.id)} aria-label={'Open the revive steps for ' + nameOf(l)} title="Open the revive steps"><Ico n="send" /></button>
                      : pending[l.id]
                      ? <button className="sd-round acc" onClick={() => sent(l)} aria-label={'Mark sent to ' + nameOf(l)}><Ico n="done" /></button>
                      : <a className="sd-round wa" href={waLink(l.id, m.text)} target="_blank" rel="noopener noreferrer" onClick={() => setPending(p => ({ ...p, [l.id]: true }))} aria-label={'Open WhatsApp with the message for ' + nameOf(l)}><Ico n={grp.k === 'call' ? 'phone' : 'send'} /></a>}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      );
    })}
    <p className="hint">The green button opens that chat in WhatsApp with the message typed in. Read their last message, send, come back and tap the tick. For a lead marked Revive, it opens the Revive steps instead: they give the message and any screenshot to send, then you tap Touch sent. Tap a lead for its full card.</p>
  </>);
}

/* No calls (Manav, 21 Dec 2026: "we dont want to call that person"). The team marks a lead "no calls" with a reason: the call
   alerts, the Call stage and call-back pushes stop for good, messages still go. To stop everything, set the stage to Closed:
   a close made by a person stays until a person opens the lead again. Both can be undone from the toast. */
const NO_CALL_WHY = ['Not a fit (not a US business or not a buyer)', 'They prefer messages', 'They asked us not to call', 'Not worth a call now'];
function NoCallBox({ l, save }: { l: Lead; save: any }) {
  const [ask, setAsk] = useState(false);
  if (l.noCall) return (
    <div>
      <div className="sd-lbl">Calls</div>
      <p className="hint" style={{ margin: '0 0 6px' }}>No calls: {l.noCall.why}{l.noCall.by ? ' (' + String(l.noCall.by).split('@')[0] + ')' : ''}. Messages only.</p>
      <button className="small ghost" onClick={() => save(l.id, { noCall: false }, 'Calls allowed again')}>Allow calls again</button>
    </div>
  );
  return (
    <div>
      <div className="sd-lbl">Calls</div>
      {!ask ? <button className="small" onClick={() => setAsk(true)}>Don't call this lead</button> : (
        <div className="sd-quick" style={{ flexWrap: 'wrap' }}>
          {NO_CALL_WHY.map(w => <button key={w} className="small acc" onClick={async () => { setAsk(false); await save(l.id, { noCall: w }, 'No calls for this lead. Call alerts stopped.'); }}>{w}</button>)}
          <button className="small ghost" onClick={() => setAsk(false)}>Cancel</button>
        </div>
      )}
    </div>
  );
}

/* ── the lead card: the same on Today and in the lead sheet ── */
function LeadCard({ l, me, team, save, say, onCheck, onSent, pos, sheet, meta, startRevive }: any) {
  const [call, setCall] = useState(false);
  const [revive, setRevive] = useState(!!startRevive && !!l.revive);
  useEffect(() => { if (startRevive && l.revive) setRevive(true); }, [startRevive, l.id]);
  const [show, setShow] = useState<any>(null);
  const u = urgency(l);
  const m = bestMessage(l);
  const [showEn, setShowEn] = useState(false);
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const steps: string[] = (l.ai?.steps && l.ai.steps.length) ? l.ai.steps : (STEPS[l.stage] || STEPS.new);
  const done: number[] = l.done || [];
  const ck = l.check;
  const b = l.band || band(l.prob);
  const docs: any[] = l.docs || [];
  const sent = async () => { if (onSent) onSent(); else await save(l.id, { sentAt: true, followAt: new Date(Date.now() + 24 * 36e5).toISOString() }, 'Saved. Follow-up set for tomorrow'); };
  const setFollow = (h: number) => { const t = new Date(Date.now() + h * 36e5); if (h >= 24) t.setHours(10, 0, 0, 0); save(l.id, { followAt: t.toISOString() }, 'Follow-up ' + whenTxt(t.toISOString())); };
  return (
    <div className="sd-lead">
      <div className="sd-hero">
        <div className="top">
          <Av l={l} big />
          <div className="id">
            {!(l.name || l.biz) && <div className="eyebrow">Name not shared yet</div>}
            <div className="nm">{l.name || l.biz || l.place || phoneFmt(l.id)}</div>
            {(l.name || l.biz) && (l.biz && l.biz !== l.name || l.place) ? <div className="sub">{[l.biz && l.biz !== l.name ? l.biz : '', l.place].filter(Boolean).join(' \u00B7 ')}</div> : null}
            <a className="ph mono" href={waLink(l.id)} target="_blank" rel="noopener noreferrer">{phoneFmt(l.id)}</a>
          </div>
          {l.prob !== undefined && l.prob !== null && <Gauge p={l.prob} b={b} />}
        </div>
        <div className="chips">
          <StageChip k={l.stage || 'new'} />
          {l.noCall && <span className="sd-chip" title={'No calls: ' + l.noCall.why}>No calls</span>}
          {l.lang === 'ES' && <span className="sd-chip acc">Spanish</span>}
          {(() => { const t = theirTime(l); return t ? <span className={'sd-chip ' + (t.tone === 'ok' ? 'ok' : t.tone === 'warn' ? 'warn' : 'bad')} title={t.hint}>{t.text.split(' ')[0] + ' ' + t.text.split(' ')[1]} there{l.noCall ? ', message only' : t.tone === 'ok' ? ', good to call' : t.tone === 'warn' ? ', message first' : ', message only'}</span> : null; })()}
          {pos && <span className="hint">{pos}</span>}
        </div>
      </div>

      <div className={'sd-why ' + u.tone}><span>{u.why}</span></div>

      <ReviveEntry l={l} onOpen={() => setRevive(true)} />

      {(ck?.win || l.ai?.win || l.ai?.next) && (
        <div className="sd-win">
          <div className="sd-lbl">How to win them</div>
          <p className="w">{ck?.win || l.ai?.win || l.ai?.next}</p>
          {(ck?.wants || l.ai?.wants) && <p><b>They want:</b> {ck?.wants || l.ai?.wants}</p>}
          {(ck?.doubt || l.ai?.doubt) && <p><b>Their doubt:</b> {ck?.doubt || l.ai?.doubt}</p>}
        </div>
      )}

      <button className="sd-callbtn" onClick={() => setCall(true)}><Ico n="phone" s={20} /><span><b>Call helper</b><small>{l.noCall ? 'Calls are off for this lead (' + l.noCall.why + '). Message only.' : 'Script for this lead, answers to doubts, things to show'}</small></span></button>

      <GoogleCheck l={l} say={say} />

      <div className="sd-facts">
        <div><span>First contact</span><b>{(l.firstAt || l.createdAt) ? new Date(l.firstAt || l.createdAt).toLocaleDateString([], { day: 'numeric', month: 'short' }) : '?'}</b></div>
        <div><span>Last from them</span><b>{l.lastLeadAt ? ago(l.lastLeadAt) : '?'}</b></div>
        <div><span>Last from us</span><b>{l.lastUsAt ? ago(l.lastUsAt) : '?'}</b></div>
        <div><span>Last seen</span><b>{l.seenText ? l.seenText.replace(/^last seen\s*/i, '') : l.seenRead ? 'Hidden by them' : 'Not read yet'}</b></div>
        <div><span>Our last message</span><b className={'tick ' + (l.ourStatus || '')}>{l.ourStatus === 'read' ? '\u2713\u2713 Read' + (l.readAt ? ' ' + ago(l.readAt) : '') : l.ourStatus === 'delivered' ? '\u2713\u2713 Delivered' : l.ourStatus === 'sent' ? '\u2713 Sent, not delivered' : '?'}</b></div>
        <div><span>Language</span><b>{l.lang === 'ES' ? 'Spanish' : l.lang === 'EN' ? 'English' : (l.lang || '?')}</b></div>
        {l.site && /^https:\/\//.test(l.site) && <div className="wide"><span>Website</span><b><a href={l.site} target="_blank" rel="noopener noreferrer">{l.site.replace(/^https:\/\/(www\.)?/, '')}</a></b></div>}
        {l.owner && <div className="wide"><span>Salesperson</span><b>{l.owner}</b></div>}
      </div>

      {l.revive && l.waiting !== 'us' ? (
        <div>
          <div className="sd-lbl">Send this now</div>
          <p className="sd-tip">They have gone quiet, so the next message is touch {Math.min(l.revive.touch, 4)} of the revive plan{l.revive.wait ? ' (on hold for now)' : ''}. Open the Revive panel and follow its steps: it builds the message from today's Google results and plans the next touch.</p>
          <button className="acc" onClick={() => setRevive(true)}>Open the Revive panel</button>
        </div>
      ) : (<>
      <div>
        <div className="sd-lbl">Send this now <span className="hint" style={{ textTransform: 'none', letterSpacing: 0, fontWeight: 500 }}>{m.src}</span></div>
        <div className="sd-msgbox"><div className="sd-msg">{showEn && m.en ? m.en : m.text}</div></div>
        {m.en && <button className="small ghost" style={{ marginTop: 6 }} onClick={() => setShowEn(v => !v)}>{showEn ? 'Show the Spanish to send' : 'What it means in English'}</button>}
      </div>
      {!sheet && <div className="sd-acts">
        <a className="wa" role="button" href={waLink(l.id, m.text)} target="_blank" rel="noopener noreferrer" style={{ textAlign: 'center', textDecoration: 'none', padding: '12px 14px', borderRadius: 12, font: '700 15px var(--body)' }}>Open in WhatsApp</a>
        <button onClick={() => copy(m.text, say)}>Copy message</button>
        <button className="acc" onClick={sent}>I sent it {'\u2713'}</button>
        <button onClick={() => onCheck(l.id)}>New reply? Check chat</button>
      </div>}
      {sheet ? <button className="sd-linkbtn" onClick={() => onCheck(l.id)}><Ico n="check" s={18} /> They replied? Check the chat for the next message</button>
        : <p className="hint">Open in WhatsApp opens this chat with the message typed in. Read their last message first, then press send.</p>}
      </>)}

      {(l.ai?.why || ck?.summary) && (
        <div className="sd-box">
          <div className="sd-lbl">What happened</div>
          <p>{ck && (!l.ai || Date.parse(ck.at) >= Date.parse(l.ai.at)) ? ck.summary : l.ai.why}</p>
          {ck?.wants && <p style={{ marginTop: 6 }}><b>They want:</b> {ck.wants}</p>}
          {ck?.doubt && <p style={{ marginTop: 4 }}><b>Holding them back:</b> {ck.doubt}</p>}
        </div>
      )}
      {(l.ai?.coach || ck?.think) && (
        <div className="sd-box" style={{ borderLeft: '4px solid var(--acc)' }}>
          <div className="sd-lbl">How to think</div>
          <p>{ck?.think || l.ai.coach}</p>
          {ck?.why && <p className="hint" style={{ marginTop: 6 }}>Why this reply: {ck.why}</p>}
        </div>
      )}

      <div>
        <div className="sd-lbl">Steps</div>
        <ul className="sd-steps">
          {steps.map((s, k) => {
            const on = done.includes(k);
            return <li key={k} className={on ? 'on' : ''} onClick={() => save(l.id, { done: on ? done.filter(x => x !== k) : [...done, k] })}><span className="bx">{on ? '✓' : ''}</span><span>{s}</span></li>;
          })}
        </ul>
      </div>

      <DealTerms l={l} />

      {(() => { const pk = pickFor(meta, l); return (
        <div>
          <div className="sd-lbl">Show or send to this lead</div>
          {!repliedOf(l) && pk.items.length > 0 && <p className="sd-tip">They have not written back yet. Many people do not open pictures or files from a number they have not saved, so send the words first (Send as text). Send the picture after they reply.</p>}
          {pk.items.length > 0 && <Materials items={pk.items} leadId={l.id} say={say} onShow={setShow} textOnly={!repliedOf(l)} onSent={(it: any, text: boolean) => markSent(save, l, it, text)} />}
          {pk.note && <p className={pk.items.length ? 'sd-tip' : 'sd-wait'}>{pk.note}</p>}
          <Making l={l} />
          <InvoiceBox l={l} save={save} />
          <AskBox l={l} save={save} me={me} />
        </div>
      ); })()}

      <ChatView l={l} />

      {l.ai?.research?.length > 0 && (
        <div className="sd-box"><div className="sd-lbl">Research on their business</div><ul className="sd-ol">{l.ai.research.map((r: string, k: number) => <li key={k}>{r}</li>)}</ul></div>
      )}

      <div className="sd-grid2">
        <div>
          <div className="sd-lbl">Stage</div>
          <select value={l.stage || 'new'} onChange={e => save(l.id, { stage: e.target.value }, e.target.value === 'lost' ? 'Closed. No more alerts; it stays closed until someone opens it again.' : 'Stage saved')}>{STAGES.map(s => <option key={s.k} value={s.k}>{s.label}</option>)}</select>
        </div>
        <NoCallBox l={l} save={save} />
        <div>
          <div className="sd-lbl">Follow-up {l.followAt ? <span className="hint" style={{ textTransform: 'none', letterSpacing: 0 }}>{whenTxt(l.followAt)}</span> : null}</div>
          <div className="sd-quick">
            <button className="small" onClick={() => setFollow(4)}>In 4 h</button>
            <button className="small" onClick={() => setFollow(24)}>Tomorrow</button>
            <button className="small" onClick={() => setFollow(72)}>3 days</button>
            {l.followAt && <button className="small ghost" onClick={() => save(l.id, { followAt: null }, 'Follow-up cleared')}>Clear</button>}
          </div>
        </div>
        {me.owner && (
          <div>
            <div className="sd-lbl">Salesperson</div>
            <select value={l.owner || ''} onChange={e => save(l.id, { owner: e.target.value }, 'Assigned')}>
              <option value="">Anyone</option>
              {team.map((t: any) => <option key={t.email} value={t.email}>{t.name}</option>)}
            </select>
          </div>
        )}
        {!me.owner && !l.owner && <div><div className="sd-lbl">Salesperson</div><button className="small" onClick={() => save(l.id, { owner: me.email }, 'This lead is yours')}>Take this lead</button></div>}
      </div>

      <div>
        <div className="sd-lbl">Notes</div>
        <form onSubmit={async (e) => { e.preventDefault(); if (!note.trim()) return; setBusy(true); await save(l.id, { note: note.trim() }, 'Note saved'); setNote(''); setBusy(false); }} style={{ display: 'flex', gap: 8 }}>
          <input value={note} onChange={e => setNote(e.target.value)} placeholder="After a call: what they said, what you promised" />
          <button className="small" disabled={busy || !note.trim()}>Save</button>
        </form>
        {(l.notes || []).slice(0, 6).map((n: any, k: number) => <p key={k} style={{ marginTop: 8, fontSize: 14 }}><span className="hint">{ago(n.at)}, {n.by === 'coach' ? 'chat scan' : String(n.by || '').split('@')[0]}: </span>{n.text}</p>)}
      </div>

      <div className="sd-row hint" style={{ gap: 6 }}>
        <span>{phoneFmt(l.id)}</span><span>{'·'}</span><a href={waLink(l.id)} target="_blank" rel="noopener noreferrer">Open chat without a message</a>
      </div>
      {(l.log || []).length > 0 && (
        <details><summary className="hint" style={{ cursor: 'pointer' }}>History</summary>
          <ul className="sd-log" style={{ marginTop: 6 }}>{l.log.slice(0, 15).map((g: any, k: number) => <li key={k}><b>{ago(g.at)}</b> {g.what} <span>({g.by === 'coach' ? 'chat scan' : String(g.by || '').split('@')[0]})</span></li>)}</ul>
        </details>
      )}
      {call && <CallHelper l={l} meta={meta} save={save} say={say} onClose={() => setCall(false)} />}
      {revive && <RevivePanel l={l} save={save} say={say} onCheck={onCheck} onClose={() => setRevive(false)} />}
      {show && <Viewer list={show.list} start={show.i} leadId={l.id} onClose={() => setShow(null)} onSent={(it: any) => markSent(save, l, it, false)} />}
      {sheet && (
        <div className="sd-dock">
          <a className="wa" href={waLink(l.id, m.text)} target="_blank" rel="noopener noreferrer"><Ico n="send" s={19} /> WhatsApp</a>
          <button onClick={() => copy(m.text, say)} aria-label="Copy message"><Ico n="copy" s={19} /></button>
          <button className="acc" onClick={sent}><Ico n="done" s={19} /> Sent</button>
        </div>
      )}
    </div>
  );
}

/* ── Leads: search and filters ── */
/* ── Lead management (Manav, 17 Dec 2026): every lead ever received, sorted and filtered many ways, as a list on the
   phone or a table on a wide screen, and downloadable as a spreadsheet. ── */
const STAGE_ORDER = ['new', 'talking', 'check', 'call', 'offer', 'invoice', 'follow', 'won', 'lost'];
const KNOW_TXT = ['', 'Nothing yet', 'Area only', 'Trade and city', 'Website'];
function leadFacts(l: Lead) {
  const t = (x: any) => Date.parse(x || '') || 0;
  const first = t(l.firstAt || l.createdAt), them = t(l.lastLeadAt), us = t(l.lastUsAt);
  const p = String(l.place || '');
  const st = (p.match(/,\s*([A-Z]{2})\b/) || [])[1] || (/virginia/i.test(p) ? 'VA' : /california/i.test(p) ? 'CA' : /florida/i.test(p) ? 'FL' : /texas/i.test(p) ? 'TX' : /new york/i.test(p) ? 'NY' : '');
  const know = l.revive?.level || (/^https?:\/\//.test(String(l.site || '')) ? 4 : l.biz && p ? 3 : p ? 2 : 1);
  const reach = l.ourStatus === 'read' ? 'Read' : l.ourStatus === 'delivered' ? 'Delivered, not opened' : l.ourStatus === 'sent' ? 'Not delivered' : '';
  const next = t(l.revive && !l.revive.wait ? l.revive.dueAt : '') || t(l.followAt);
  const value = (Array.isArray(l.invoices) ? l.invoices : []).reduce((a: number, i: any) => a + (i.status === 'paid' ? Number(i.amount) || 0 : 0), 0);
  const billed = (Array.isArray(l.invoices) ? l.invoices : []).reduce((a: number, i: any) => a + (Number(i.amount) || 0), 0);
  return { first, them, us, any: Math.max(them, us), st, know, reach, next, value, billed, msgs: Array.isArray(l.chat) ? l.chat.length : 0, stageIx: STAGE_ORDER.indexOf(l.stage || 'new') };
}
const SORTS: [string, string][] = [['urgent', 'Most urgent'], ['newest', 'Newest lead first'], ['oldest', 'Oldest lead first'], ['active', 'Latest activity'], ['them', 'Latest reply from them'], ['quiet', 'Quiet the longest'], ['prob', 'Chance to buy'], ['stage', 'Stage in the funnel'], ['next', 'Next step due soonest'], ['value', 'Billed and paid'], ['state', 'State'], ['name', 'Name or business A to Z'], ['lang', 'Language'], ['owner', 'Salesperson'], ['msgs', 'Most messages'], ['know', 'What we know about them']];
function Leads({ leads, me, team, meta, save, onCheck, onOpen, onAdded, say }: any) {
  const [q, setQ] = useState('');
  const [f, setF] = useState('all');
  const [d, setD] = useState('all');
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [sort, setSort] = useState('newest');
  const [asc, setAsc] = useState(false);
  const [more, setMore] = useState(false);
  const [fx, setFx] = useState<Record<string, string>>({});
  const [view, setView] = useState<'list' | 'table'>(typeof window !== 'undefined' && window.innerWidth >= 900 ? 'table' : 'list');
  const [adding, setAdding] = useState(false);
  const DAY = 864e5;
  const startOf = (n: number) => { const t = new Date(); t.setHours(0, 0, 0, 0); return t.getTime() - n * DAY; };
  const norm = (s: any) => String(s || '').toLowerCase();
  const all = useMemo(() => (leads as Lead[]).map(l => ({ l, x: leadFacts(l), u: urgency(l) })), [leads]);
  const opts = useMemo(() => ({
    states: Array.from(new Set(all.map(a => a.x.st).filter(Boolean))).sort(),
    owners: Array.from(new Set(all.map(a => a.l.owner).filter(Boolean))).sort() as string[],
  }), [all]);
  const list = useMemo(() => {
    const qq = norm(q).trim(); const qd = qq.replace(/\D/g, '');
    const inDate = (t: number) => d === 'today' ? t >= startOf(0) : d === 'yday' ? t >= startOf(1) && t < startOf(0) : d === '7' ? t >= startOf(6) : d === '30' ? t >= startOf(29) : d === '90' ? t >= startOf(89) : d === 'range' ? (!from || t >= Date.parse(from)) && (!to || t < Date.parse(to) + DAY) : true;
    const rows = all.filter(({ l, x }) => {
      if (!inDate(x.first)) return false;
      const stg = l.stage || 'new';
      if (f === 'active' && (stg === 'won' || stg === 'lost')) return false;
      if (f === 'mine' && l.owner !== me.email) return false;
      if (!['active', 'mine', 'all'].includes(f) && stg !== f) return false;
      if (fx.lang && (l.lang || 'EN') !== fx.lang) return false;
      if (fx.st && x.st !== fx.st) return false;
      if (fx.know && String(x.know) !== fx.know) return false;
      if (fx.reach && x.reach !== fx.reach) return false;
      if (fx.owner && (l.owner || '') !== (fx.owner === '-' ? '' : fx.owner)) return false;
      if (fx.flag === 'waiting' && l.waiting !== 'us') return false;
      if (fx.flag === 'missed' && !l.missedCall) return false;
      if (fx.flag === 'site' && x.know !== 4) return false;
      if (fx.flag === 'revive' && !(l.revive && !l.revive.wait && Date.parse(l.revive.dueAt) <= Date.now())) return false;
      if (fx.flag === 'invoice' && !x.billed) return false;
      if (fx.flag === 'nonotes' && !(l.notes || []).some((n: any) => /no notes were written/i.test(String(n.text || n)))) return false;
      if (!qq) return true;
      if (qd.length >= 3 && String(l.id).includes(qd)) return true;
      return [l.name, l.biz, l.place, l.niche, l.site, l.owner, ...(l.notes || []).map((n: any) => n.text)].some(v => norm(v).includes(qq));
    });
    const nm = (l: Lead) => norm(l.name || l.biz || l.place || l.id);
    const key: Record<string, (a: any) => any> = {
      urgent: a => -a.u.score, newest: a => -a.x.first, oldest: a => a.x.first, active: a => -a.x.any, them: a => -a.x.them, quiet: a => a.x.any || 9e15,
      prob: a => -(a.l.prob ?? -1), stage: a => a.x.stageIx, next: a => a.x.next || 9e15, value: a => -(a.x.value * 1e6 + a.x.billed), state: a => a.x.st || 'zz',
      name: a => nm(a.l), lang: a => a.l.lang || 'EN', owner: a => a.l.owner || 'zz', msgs: a => -a.x.msgs, know: a => -a.x.know,
    };
    const k = key[sort] || key.newest; const dir = asc ? -1 : 1;
    return rows.sort((a, b) => { const A = k(a), B = k(b); return (A < B ? -1 : A > B ? 1 : 0) * dir || b.x.first - a.x.first; });
  }, [all, q, f, me, d, from, to, fx, sort, asc]);
  const count = (k: string) => (leads as Lead[]).filter(l => (l.stage || 'new') === k).length;
  const setX = (k: string, v: string) => setFx(o => { const c = { ...o }; if (v) c[k] = v; else delete c[k]; return c; });
  const nFx = Object.keys(fx).length;
  const day = (t: number) => t ? new Date(t).toLocaleDateString([], { day: 'numeric', month: 'short', year: new Date(t).getFullYear() === new Date().getFullYear() ? undefined : '2-digit' }) : '';
  const head = (k: string, label: string) => <th><button className={'sd-th' + (sort === k ? ' on' : '')} onClick={() => { if (sort === k) setAsc(a => !a); else { setSort(k); setAsc(false); } }}>{label}{sort === k ? (asc ? ' \u2191' : ' \u2193') : ''}</button></th>;
  const csv = () => {
    const cols = ['Number', 'Name', 'Business', 'Place', 'State', 'Language', 'Stage', 'Chance %', 'First contact', 'Last from them', 'Last from us', 'Our last message', 'What we know', 'Website', 'Next step', 'Salesperson', 'Billed $', 'Paid $', 'Messages saved'];
    const iso = (t: number) => t ? new Date(t).toISOString().slice(0, 16).replace('T', ' ') : '';
    const rows = list.map(({ l, x }) => ['+' + l.id, l.name || '', l.biz || '', l.place || '', x.st, l.lang || '', STAGE[l.stage || 'new']?.label || l.stage, l.prob ?? '', iso(x.first), iso(x.them), iso(x.us), x.reach, KNOW_TXT[x.know], l.site || '', iso(x.next), l.owner || '', x.billed || '', x.value || '', x.msgs]);
    const esc = (v: any) => { const t = String(v ?? ''); return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
    const blob = new Blob(['\ufeff' + [cols, ...rows].map(r => r.map(esc).join(',')).join('\n')], { type: 'text/csv' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'indi-it-leads-' + new Date().toISOString().slice(0, 10) + '.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    say(list.length + ' leads downloaded');
  };
  const tot = all.length, won = count('won'), lost = count('lost');
  const wk = all.filter(a => a.x.first >= startOf(6)).length;
  return (<>
    <div className="sd-row"><div><h1>Leads</h1><p className="hint">Every lead ever received. Sort, filter, open any of them.</p></div><div className="sd-sp" /><button className="small acc" onClick={() => setAdding(v => !v)}>{adding ? 'Cancel' : '+ Add lead'}</button></div>
    <div className="sd-tiles">
      <button className={'sd-tile' + (f === 'all' ? ' on' : '')} onClick={() => setF('all')}><b className="mono">{tot}</b><span>All leads ever</span></button>
      <button className={'sd-tile run' + (f === 'active' ? ' on' : '')} onClick={() => setF('active')}><b className="mono">{tot - won - lost}</b><span>Still open</span></button>
      <button className={'sd-tile ok' + (f === 'won' ? ' on' : '')} onClick={() => setF('won')}><b className="mono">{won}</b><span>Won</span></button>
      <button className={'sd-tile' + (d === '7' ? ' on' : '')} onClick={() => setD(d === '7' ? 'all' : '7')}><b className="mono">{wk}</b><span>New in 7 days</span></button>
    </div>
    {adding && <AddLead phone={q.replace(/\D/g, '').length >= 7 ? '+' + q.replace(/\D/g, '') : ''} onAdded={(l: Lead) => { setAdding(false); onAdded(l); }} say={say} />}
    <div className="sd-search"><span className="ico"><Ico n="search" s={18} /></span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Name, business, city, note, or type or paste a number" aria-label="Search leads" /></div>
    {(() => {
      const qd = q.replace(/\D/g, '');
      if (qd.length < 7) return null;
      const hits = (leads as Lead[]).filter(l => String(l.id).includes(qd) || qd.endsWith(String(l.id).slice(-10)));
      if (hits.length === 1) return <div className="sd-card sd-found"><div className="sd-lbl">Found by number</div><LeadCard l={hits[0]} me={me} team={team} meta={meta} save={save} say={say} onCheck={onCheck} /></div>;
      if (hits.length === 0) return <div className="sd-card"><b>{'+' + qd} is not on the desk yet.</b><p className="hint" style={{ margin: '4px 0 10px' }}>Add it, or paste the chat in Check chat and it is read and saved.</p><div className="sd-quick"><button className="small acc" onClick={() => setAdding(true)}>Add this lead</button><button className="small" onClick={() => onCheck('')}>Check a chat</button></div></div>;
      return null;
    })()}
    <div className="sd-pills">
      {[['all', 'All'], ['active', 'Open'], ['mine', 'Mine'], ...STAGE_ORDER.map(k => [k, STAGE[k]?.label || k])].map(([k, label]) => (
        <button key={k} className={'sd-pill' + (f === k ? ' on' : '')} onClick={() => setF(k)}>{label}{STAGE[k] ? <b>{count(k)}</b> : null}</button>
      ))}
    </div>
    <div className="sd-lmbar">
      <label className="sd-lmsel"><span>Sort by</span><select value={sort} onChange={e => { setSort(e.target.value); setAsc(false); }}>{SORTS.map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select></label>
      <button className="small" onClick={() => setAsc(a => !a)} aria-label="Reverse the order">{asc ? '\u2191 Reversed' : '\u2193 Normal'}</button>
      <label className="sd-lmsel"><span>First contact</span><select value={d} onChange={e => setD(e.target.value)}>{[['all', 'Any date'], ['today', 'Today'], ['yday', 'Yesterday'], ['7', 'Last 7 days'], ['30', 'Last 30 days'], ['90', 'Last 90 days'], ['range', 'Between dates']].map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select></label>
      <button className={'small' + (nFx ? ' acc' : '')} onClick={() => setMore(m => !m)}>Filters{nFx ? ' (' + nFx + ')' : ''}</button>
      <div className="sd-sp" />
      <button className={'small' + (view === 'list' ? ' acc' : '')} onClick={() => setView('list')}>List</button>
      <button className={'small' + (view === 'table' ? ' acc' : '')} onClick={() => setView('table')}>Table</button>
      <button className="small" onClick={csv}>Download</button>
    </div>
    {d === 'range' && <div className="sd-grid2"><label className="sd-lmsel"><span>From</span><input type="date" value={from} onChange={e => setFrom(e.target.value)} /></label><label className="sd-lmsel"><span>To</span><input type="date" value={to} onChange={e => setTo(e.target.value)} /></label></div>}
    {more && <div className="sd-card sd-lmfil">
      <label className="sd-lmsel"><span>Language</span><select value={fx.lang || ''} onChange={e => setX('lang', e.target.value)}><option value="">Any</option><option value="EN">English</option><option value="ES">Spanish</option></select></label>
      <label className="sd-lmsel"><span>State</span><select value={fx.st || ''} onChange={e => setX('st', e.target.value)}><option value="">Any</option>{opts.states.map(x => <option key={x} value={x}>{x}</option>)}</select></label>
      <label className="sd-lmsel"><span>What we know</span><select value={fx.know || ''} onChange={e => setX('know', e.target.value)}><option value="">Any</option>{[4, 3, 2, 1].map(k => <option key={k} value={String(k)}>{KNOW_TXT[k]}</option>)}</select></label>
      <label className="sd-lmsel"><span>Our last message</span><select value={fx.reach || ''} onChange={e => setX('reach', e.target.value)}><option value="">Any</option>{['Read', 'Delivered, not opened', 'Not delivered'].map(k => <option key={k} value={k}>{k}</option>)}</select></label>
      <label className="sd-lmsel"><span>Salesperson</span><select value={fx.owner || ''} onChange={e => setX('owner', e.target.value)}><option value="">Anyone</option><option value="-">Nobody yet</option>{opts.owners.map(x => <option key={x} value={x}>{x}</option>)}</select></label>
      <label className="sd-lmsel"><span>Only</span><select value={fx.flag || ''} onChange={e => setX('flag', e.target.value)}><option value="">Everyone</option><option value="waiting">Waiting for our reply</option><option value="missed">Missed call not returned</option><option value="revive">Revive touch due now</option><option value="site">Shared a website</option><option value="invoice">Has an invoice</option><option value="nonotes">Call with no notes</option></select></label>
      {nFx > 0 && <button className="small" onClick={() => setFx({})}>Clear filters</button>}
    </div>}
    <p className="hint">{view === 'table' ? 'Click a column name to sort by it, again to reverse. Scroll sideways for more columns. ' : ''}{list.length} of {tot} leads shown{sort !== 'urgent' ? ', ' + (SORTS.find(x => x[0] === sort)?.[1] || '').toLowerCase() + (asc ? ' (reversed)' : '') : ''}.</p>
    {view === 'table' ? (
      <div className="sd-tablewrap"><table className="sd-ltable">
        <thead><tr>{head('name', 'Lead')}{head('stage', 'Stage')}{head('prob', 'Chance')}{head('newest', 'First contact')}{head('them', 'Last from them')}{head('active', 'Last activity')}{head('state', 'Place')}{head('lang', 'Lang')}{head('know', 'We know')}<th>Our last message</th>{head('next', 'Next step')}{head('owner', 'Salesperson')}{head('value', 'Billed / paid')}</tr></thead>
        <tbody>{list.map(({ l, x, u }) => (
          <tr key={l.id} onClick={() => onOpen(l.id)} className={u.tone === 'bad' ? 'hot' : ''}>
            <td><b>{nameOf(l)}</b><small className="mono">{'\u2026' + last4(l.id)}{l.biz && l.biz !== l.name ? ' \u00b7 ' + String(l.biz).split(/[,(]/)[0].slice(0, 40) : ''}</small></td>
            <td><span className={'sd-stg ' + (STAGE[l.stage || 'new']?.tone || '')}>{STAGE[l.stage || 'new']?.label || l.stage}</span></td>
            <td className="mono">{l.prob !== undefined && l.prob !== null ? l.prob + '%' : ''}</td>
            <td>{day(x.first)}</td>
            <td>{x.them ? ago(new Date(x.them).toISOString()) : 'Never'}</td>
            <td>{x.any ? ago(new Date(x.any).toISOString()) : ''}</td>
            <td>{String(l.place || '').slice(0, 26)}</td>
            <td>{l.lang || ''}</td>
            <td>{KNOW_TXT[x.know]}</td>
            <td>{x.reach}</td>
            <td>{x.next ? whenTxt(new Date(x.next).toISOString()) : ''}</td>
            <td>{l.owner ? String(l.owner).split('@')[0] : ''}</td>
            <td className="mono">{x.billed ? '$' + x.billed + (x.value ? ' / $' + x.value : ' / 0') : ''}</td>
          </tr>))}</tbody>
      </table></div>
    ) : (
      <div className="sd-list">
        {list.map(({ l, x, u }) => (
          <button key={l.id} className="sd-li" onClick={() => onOpen(l.id)}>
            <Av l={l} />
            <div className="m">
              <div className="n"><span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{nameOf(l)}</span><span className="sd-tag mono">{'\u2026' + last4(l.id)}</span></div>
              <div className="s">{[STAGE[l.stage || 'new']?.label, l.biz && l.biz !== l.name ? String(l.biz).split(/[,(]/)[0] : ((l.name || l.biz) ? l.place : ''), 'first ' + day(x.first), x.them ? 'replied ' + ago(new Date(x.them).toISOString()) : 'never replied', x.next ? 'next ' + whenTxt(new Date(x.next).toISOString()) : ''].filter(Boolean).join(' \u00b7 ')}</div>
            </div>
            <div className="r">
              {l.prob !== undefined && l.prob !== null && <span className="p mono">{l.prob}%</span>}
              <span className={'sd-dot ' + (u.tone === 'bad' ? 'off' : u.tone === 'warn' ? 'mid' : u.tone === 'ok' ? 'on' : '')} style={{ margin: 0 }} />
            </div>
          </button>
        ))}
      </div>
    )}
    {!list.length && <div className="sd-empty"><b>No lead found</b>Try fewer letters, the last 4 digits of the number, or clear the filters.</div>}
  </>);
}

/* ── Fiverr desk: Manav S (Manav, 17 Dec 2026). Paste a buyer's Fiverr chat; get a Fiverr-safe reply and the material to make
   (audit, video, picture, case study), made in the cloud branded Manav S, downloaded here and uploaded in the Fiverr chat. ── */
const FD_STAGE_TXT: Record<string, string> = { new: 'New', talking: 'Talking', scoping: 'Scoping', offer: 'Offer sent', order: 'Order', delivered: 'Delivered', review: 'Review', repeat: 'Repeat', lost: 'Closed' };
const FD_K: Record<string, string> = { pack: 'Full pack (audit + video + charts)', audit: 'Full audit PDF', video: 'Walkthrough video', image: 'Picture', case: 'Case study PDF' };
/* The owner-value engine (Manav, 17 Dec 2026): what every Fiverr audit and video is built on, shown here so he sees the scope before he asks. */
const FD_SCOPE: [string, string][] = [
  ['Their business first', 'Who buys, which towns or markets they serve, what one job is worth, which service earns most. Every check is chosen from that, not from a checklist.'],
  ['Where they win today', 'Say it first, with proof: searches, maps and AI answers where they already show up. Owners trust an audit that sees their strengths.'],
  ['Live Google, as a buyer sees it', 'Real searches from their customers’ towns: maps and regular results, competitors marked, where they rank. One town over, not only their home town.'],
  ['Reputation', 'Their stars and review count against the leaders in each search, and what AI tools show buyers about them.'],
  ['AI answers', 'ChatGPT and other AI tools asked what a buyer would ask, logged out, with screenshots: named, named last, or missing.'],
  ['The website as a salesperson', 'Phone speed, page names and headings, copied pages, broken links, what Google and AI can read. Each issue told by what it costs them, not by its tech name.'],
  ['The plan', 'What to fix first and why: first 30 days, then 60 to 90 days, then ongoing. What I do and what they do.'],
  ['What results to expect', 'Honest ranges and timing, what depends on them (reviews, photos, replies), and how progress will be shown. Never a promised ranking.'],
  ['One next step', 'Inside Fiverr only: reply here, or a custom offer.'],
];
const FD_VOICE = 'Voice: US English, plain and confident, short sentences, contractions, numbers said the way Americans say them, no jargon without a five-word explanation, no hype, no "kindly" or "do the needful". Each finding said once, then turned into the opportunity. 3 to 5 minutes, sent under 15.5 MB.';
/* a buyer whose username the chat did not show (one letter) is named by the business instead */
const fdName = (x: any) => (String(x.name || '').length > 1 ? x.name : '') || x.biz || (String(x.id || '').length > 1 ? x.id : '') || 'Buyer';
function FiverrDesk({ say, start, owner }: { say: (s: string) => void; start?: string; owner: boolean }) {
  const [buyers, setBuyers] = useState<any[]>([]);
  const [cases, setCases] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [chat, setChat] = useState('');
  const [into, setInto] = useState('');
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState<string>((start || '').split('#')[0]);
  useEffect(() => { if (start) setOpen(start.split('#')[0]); }, [start]);
  useEffect(() => { CUR_SRC = open ? 'fiverr:' + open : ''; return () => { CUR_SRC = ''; }; }, [open]);
  const [q, setQ] = useState('');
  const [showCases, setShowCases] = useState(false);
  const load = async () => { try { const j = await api('fd_list'); setBuyers(j.buyers || []); setCases(j.cases || []); } catch (e: any) { say(e.message); } setLoading(false); };
  useEffect(() => { load(); const iv = setInterval(load, 60000); return () => clearInterval(iv); }, []);
  const put = (b: any) => setBuyers(bs => [b, ...bs.filter(x => x.id !== b.id)]);
  const read = async () => {
    if (chat.trim().length < 40) { say('Paste the Fiverr chat first'); return; }
    setBusy(true);
    try { const j = await api('fd_check', { chat, id: into }); put(j.buyer); setOpen(j.buyer.id); setChat(''); setInto(''); say('Chat read for ' + (j.buyer.name || j.buyer.id)); } catch (e: any) { say(e.message); }
    setBusy(false);
  };
  const save = async (id: string, patch: any, ok?: string) => { try { const j = await api('fd_save', { id, patch }); if (j.removed) { setBuyers(bs => bs.filter(x => x.id !== j.removed)); setOpen(''); } else put(j.buyer); if (ok) say(ok); return j.buyer; } catch (e: any) { say(e.message); } };
  const b = buyers.find(x => x.id === open);
  /* finds a buyer by anything on the card, including the title or file name of anything made for them */
  const slug = (t: string) => String(t || '').replace(/\([^)]*\)/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const shown = buyers.filter(x => { if (!q) return true; const qq = q.toLowerCase().trim(), qs = slug(q).replace(/^-+|-+$/g, '').replace(/-(mp4|pdf|png|jpg)$/, '');
    return [x.id, x.name, x.biz, x.service, x.market, x.summary, x.wants, ...(x.docs || []).map((d: any) => d.title)].some(v => String(v || '').toLowerCase().includes(qq))
      || (qs.length > 2 && (x.docs || []).some((d: any) => slug(d.title).includes(qs))); });
  if (b) return <FdBuyer b={b} owner={owner} save={save} say={say} onBack={() => setOpen('')} onPaste={() => { setInto(b.id); setOpen(''); }} />;
  return (<>
    <div className="sd-row"><div><h1>Fiverr: Manav S</h1><p className="hint">Paste a buyer's Fiverr chat. Everything made here is branded Manav S and Fiverr-safe: no links, phone numbers or emails. Download the files and upload them in the Fiverr chat.</p></div></div>
    <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <b>{into ? 'Paste the newer chat for ' + into : 'Paste a Fiverr chat'}</b>
      <textarea rows={7} value={chat} onChange={e => setChat(e.target.value)} placeholder="Open the buyer's chat on Fiverr, select all the messages, copy, and paste here. Your own messages and theirs, with the dates." />
      <div className="sd-quick">
        <select value={into} onChange={e => setInto(e.target.value)} style={{ width: 'auto' }}><option value="">New buyer (found from the chat)</option>{buyers.map(x => <option key={x.id} value={x.id}>Update: {x.name || x.id}</option>)}</select>
        <button className="acc" onClick={read} disabled={busy}>{busy ? 'Reading the chat...' : 'Read the chat'}</button>{busy && <span className="sd-spin" />}
      </div>
    </div>
    <div className="sd-search"><span className="ico"><Ico n="search" s={18} /></span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Find a buyer: username, name, business, service" /></div>
    {loading ? <div className="sd-empty"><span className="sd-spin" /></div> : !shown.length ? <div className="sd-empty">{q ? <><b>Nothing here matches "{q}"</b>Every file ever made, with where it belongs, is on the Dashboard under Every file. Deleted buyers are in its recycle bin.</> : <><b>No Fiverr buyers yet</b>Paste a chat above to add the first one.</>}</div> : (
      <div className="sd-list">{shown.map(x => {
        const st1 = (k: string) => (x.asks || []).filter((a: any) => a.view?.state === k).length, open1 = st1('queued'), making1 = st1('making') + st1('stalled'), late1 = st1('late'), ready = (x.docs || []).filter((d: any) => !d.sentAt).length;
        return <button key={x.id} className="sd-li" onClick={() => setOpen(x.id)}>
          <span className="sd-av" aria-hidden style={{ background: '#1dbf73' }}>{String(fdName(x) || '?')[0].toUpperCase()}</span>
          <div className="m"><div className="n"><span>{fdName(x)}</span><span className="sd-tag mono">@{x.id}</span></div>
            <div className="s">{[FD_STAGE_TXT[x.stage] || x.stage, x.service, x.biz, late1 ? late1 + ' late' : '', making1 ? making1 + ' being made' : '', open1 ? open1 + ' queued' : '', ready ? ready + ' ready to upload' : '', 'read ' + ago(x.chatAt)].filter(Boolean).join(' \u00b7 ')}</div></div>
          <div className="r">{x.prob !== undefined && <span className="p mono">{x.prob}%</span>}</div>
        </button>;
      })}</div>
    )}
    <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-row"><b style={{ flex: 1 }}>Case study library ({cases.length})</b><button className="small" onClick={() => setShowCases(v => !v)}>{showCases ? 'Hide' : 'Open'}</button></div>
      <p className="hint">Case studies are made only from projects you add here, with results you can prove. A client is named only if you tick it.</p>
      {showCases && <FdCases cases={cases} setCases={setCases} say={say} owner={owner} />}
    </div>
  </>);
}
function FdBuyer({ b, owner, save, say, onBack, onPaste }: any) {
  const [k, setK] = useState('pack');
  const [what, setWhat] = useState('');
  const [site, setSite] = useState(b.site || '');
  const [note, setNote] = useState('');
  const [rm, setRm] = useState(false);
  const ai = b.ai || {};
  const ask = async (kk: string, w: string) => { if (w.trim().length < 8) { say('Say what to make in a few words'); return; } if (['pack', 'audit', 'video'].includes(kk) && !b.site) { say('Add their website first'); return; } await save(b.id, { ask: { k: kk, what: w } }, FD_K[kk] + ' requested. It is made in the cloud within about 2 hours.'); setWhat(''); };
  const asks = (b.asks || []).slice().reverse();
  return (<>
    <button className="sd-linkbtn" onClick={onBack}><Ico n="back" s={18} /> All Fiverr buyers</button>
    <div className="sd-row"><div><h1>{b.name || b.id}</h1><p className="hint">@{b.id}{b.biz ? ' \u00b7 ' + b.biz : ''}{b.market ? ' \u00b7 ' + b.market : ''}{b.service ? ' \u00b7 ' + b.service : ''}</p></div><div className="sd-sp" />
      <select value={b.stage || 'new'} onChange={e => save(b.id, { stage: e.target.value }, 'Stage saved')} style={{ width: 'auto' }}>{Object.entries(FD_STAGE_TXT).map(([k0, t]) => <option key={k0} value={k0}>{t}</option>)}</select>
    </div>
    {(ai.risks || []).length > 0 && <div className="sd-why bad"><span><b>Fiverr rules:</b> {ai.risks.join(' ')}</span></div>}
    {ai.summary && <div className="sd-box"><div className="sd-lbl">Where it stands</div><p>{ai.summary}</p>{ai.wants && <p><b>They want:</b> {ai.wants}</p>}{b.budget && <p><b>Budget:</b> {b.budget}</p>}{b.deadline && <p><b>Deadline:</b> {b.deadline}</p>}{ai.doubt && <p><b>Holding them back:</b> {ai.doubt}</p>}{ai.next && <p><b>Next:</b> {ai.next}</p>}<p className="hint">Read {ago(ai.at)}. <button className="sd-linkbtn" style={{ display: 'inline' }} onClick={onPaste}>Paste the newer chat</button></p></div>}
    {ai.reply && <div>
      <div className="sd-lbl">Reply to send on Fiverr</div>
      {ai.warn && <p className="sd-why bad"><span>Check before sending: {ai.warn}</span></p>}
      <div className="sd-msgbox"><div className="sd-msg">{ai.reply}</div></div>
      {ai.replyEn && <p className="hint"><b>In English:</b> {ai.replyEn}</p>}
      <div className="sd-quick"><button className="small acc" onClick={() => copy(ai.reply, say)}>Copy reply</button></div>
    </div>}
    <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-lbl">Make for this buyer (branded Manav S)</div>
      <div className="sd-grid2"><input value={site} onChange={e => setSite(e.target.value)} placeholder="Their website, https://..." /><button className="small" onClick={() => save(b.id, { site }, 'Website saved')} disabled={site === (b.site || '')}>Save website</button></div>
      {(ai.make || []).map((m: any, i: number) => {
        const done = asks.some((a: any) => a.k === m.k && a.status !== 'cancelled' && a.what === m.what);
        return <div key={i} className="sd-rstep" style={{ padding: 10 }}><div><b>{FD_K[m.k] || m.k}</b><span className="hint">{m.what}{m.why ? ' (' + m.why + ')' : ''}</span>{done ? <span className="hint">Requested</span> : <button className="small acc" onClick={() => ask(m.k, m.what)}>Make it</button>}</div></div>;
      })}
      <div className="sd-quick">{Object.entries(FD_K).map(([k0, t]) => <button key={k0} className={'small' + (k === k0 ? ' acc' : '')} onClick={() => setK(k0)}>{t}</button>)}</div>
      <textarea rows={2} value={what} onChange={e => setWhat(e.target.value)} placeholder={k === 'case' ? 'Which kind of project to show, e.g. a Shopify store we grew in the US' : k === 'image' ? 'What the picture shows, e.g. their Google results for "plumber austin" with competitors marked' : 'What to cover, e.g. their product pages and why Google skips them'} />
      {(k === 'pack' || k === 'audit' || k === 'video') && <details className="sd-box" style={{ padding: 10 }}><summary><b>What every audit and video covers</b> <span className="hint">(adapted to this buyer)</span></summary>
        <ol className="sd-steps" style={{ marginTop: 8 }}>{FD_SCOPE.map(([t, d]) => <li key={t}><span><b>{t}</b><br /><small className="hint">{d}</small></span></li>)}</ol>
        <p className="hint">{FD_VOICE}</p></details>}
      <button className="small" onClick={() => ask(k, what)}>Request {FD_K[k].toLowerCase()}</button>
      {asks.length > 0 && <ul className="sd-steps">{asks.map((a: any) => <li key={a.id} className={a.status === 'done' ? 'on' : ''}><span className="bx">{a.status === 'done' ? '\u2713' : a.status === 'failed' || a.view?.late ? '!' : ''}</span><span><b>{FD_K[a.k] || a.k}</b>: {a.what}<br /><small className={'hint sd-jobst ' + (a.view?.state || '')}>{a.status === 'done' ? 'Ready ' + ago(a.doneAt) + (a.note ? ': ' + a.note : '') : (a.view?.label || a.status) + (a.status === 'open' || a.status === 'making' ? ' (asked ' + ago(a.at) + ')' : '')}</small>{a.status === 'open' && <button className="small" style={{ marginLeft: 8 }} onClick={() => save(b.id, { askCancel: a.id }, 'Request cancelled')}>Cancel</button>}</span></li>)}</ul>}
    </div>
    {(b.docs || []).length > 0 && <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className="sd-lbl">Made for {b.name || b.id}: download and upload in the Fiverr chat</div>
      {(b.docs || []).map((d: any) => <div key={d.url} className="sd-rstep" style={{ padding: 10 }}><div>
        <b>{d.title}</b>
        {d.warn && <p className="sd-why bad"><span>Check the message: {d.warn}</span></p>}
        {d.msg && <><p className="hint" style={{ whiteSpace: 'pre-wrap' }}>{d.msg}</p>{d.msgEn && <p className="hint"><b>In English:</b> {d.msgEn}</p>}</>}
        <div className="sd-quick">
          <button className="small acc" onClick={() => saveWhole({ u: d.url, t: d.title })}>Download</button>
          <a className="small" href={d.url} target="_blank" rel="noopener noreferrer">Open</a>
          {d.msg && <button className="small" onClick={() => copy(d.msg, say)}>Copy message</button>}
          {d.sentAt ? <span className="hint">Sent {ago(d.sentAt)}</span> : <button className="small" onClick={() => save(b.id, { sentDoc: d.url }, 'Marked as sent')}>Mark as sent</button>}
        </div>
      </div></div>)}
    </div>}
    <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-lbl">Notes</div>
      {(b.notes || []).slice(0, 5).map((n: any, i: number) => <p key={i} className="hint">{n.text} ({ago(n.at)})</p>)}
      <textarea rows={2} value={note} onChange={e => setNote(e.target.value)} placeholder="Anything agreed outside the chat, the price you offered, what they liked" />
      <button className="small" onClick={async () => { if (!note.trim()) return; await save(b.id, { note: note.trim() }, 'Note saved'); setNote(''); }}>Save note</button>
    </div>
    {owner && <div className="sd-quick">{!rm ? <button className="small" onClick={() => setRm(true)}>Remove this buyer</button> : <><button className="small acc" onClick={() => save(b.id, { remove: true }, 'Buyer removed')}>Yes, remove {b.name || b.id} and everything made</button><button className="small" onClick={() => setRm(false)}>Cancel</button></>}</div>}
  </>);
}
function FdCases({ cases, setCases, say, owner }: any) {
  const blank = { label: '', named: false, client: '', industry: '', market: '', service: '', period: '', did: '', results: '', proof: '' };
  const [c, setC] = useState<any>(blank);
  const [busy, setBusy] = useState(false);
  const f = (k: string, ph: string, rows = 0) => rows ? <textarea rows={rows} value={c[k]} onChange={e => setC({ ...c, [k]: e.target.value })} placeholder={ph} /> : <input value={c[k]} onChange={e => setC({ ...c, [k]: e.target.value })} placeholder={ph} />;
  const add = async () => { setBusy(true); try { const j = await api('fd_case', { case: c }); setCases(j.cases); setC(blank); say('Project saved to the library'); } catch (e: any) { say(e.message); } setBusy(false); };
  return (<>
    {cases.map((x: any) => <div key={x.id} className="sd-rstep" style={{ padding: 10 }}><div><b>{x.label}{x.named && x.client ? ' (' + x.client + ', named)' : ' (client not named)'}</b><span className="hint">{[x.industry, x.market, x.service, x.period].filter(Boolean).join(' \u00b7 ')}</span><span className="hint"><b>Results:</b> {x.results || 'none given'}</span>{owner && <button className="small" onClick={async () => { const j = await api('fd_case', { remove: x.id }); setCases(j.cases); }}>Remove</button>}</div></div>)}
    {owner ? <>
    <b>Add a past project</b>
    {f('label', 'Short label, e.g. European nativity scene store')}
    <label className="sd-row" style={{ gap: 8 }}><input type="checkbox" checked={c.named} onChange={e => setC({ ...c, named: e.target.checked })} style={{ width: 'auto' }} /> The client agreed to be named</label>
    {c.named && f('client', 'Client name as it may be shown')}
    <div className="sd-grid2">{f('industry', 'Industry')}{f('market', 'Market, e.g. Germany, Italy, Switzerland')}</div>
    <div className="sd-grid2">{f('service', 'What you sold, e.g. SEO and GEO, monthly')}{f('period', 'When, e.g. 2024 to now')}</div>
    {f('did', 'What you did', 3)}
    {f('results', 'Results you can prove (numbers only if you have them in Search Console, Shopify or the client\u2019s own words)', 3)}
    {f('proof', 'Where the proof is, e.g. Search Console screenshot in Drive, repeat orders on Fiverr', 2)}
    <button className="small acc" onClick={add} disabled={busy}>Save project</button>
    </> : <p className="hint">Only Manav adds or removes projects here, so every case study stays provable.</p>}
  </>);
}

/* ── Work videos (Manav, 17 Dec 2026): upload reports, spreadsheets and media about work done; the cloud maker reads them all
   and makes a walkthrough video of the work, by the standard in tools/desk/README.md ("Work videos"). ── */
const WV_FOR: Record<string, string> = { client: 'The client (progress or monthly update)', prospect: 'A new prospect (proof of past work)', team: 'My team (internal review)' };
const WV_LANG: Record<string, string> = { EN: 'English', ES: 'Spanish', HI: 'Hindi' };
const WV_STATUS: Record<string, string> = { draft: 'Draft: add files and tap Make', open: 'Queued for the maker', making: 'Being made', done: 'Ready', failed: 'Could not be made' };
const WV_SCOPE: [string, string][] = [
  ['Where it started', 'The starting point, with proof from the files: the old site, first report, first ranking screenshot or first month\u2019s numbers.'],
  ['What was done', 'The work grouped by what it was for (be found, win trust, get calls), shown on real screenshots and pages. Never a long task list.'],
  ['What changed', 'Results only from the files, each shown on its source (report, chart, screenshot). Every number checked for how it reads at first sight; weak or confusing figures are left out, and a ranking is claimed only from a live screenshot, never from an average position.'],
  ['What it means', 'Calls, leads, bookings or sales when the files have them, in the owner\u2019s words, not marketing words.'],
  ['What comes next', 'The next steps and anything needed from the viewer, with one clear next step.'],
];
function wvSize(n: number) { return n > 1e6 ? (n / 1e6).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1e3)) + ' KB'; }
function b64(blob: Blob): Promise<string> { return new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1] || ''); r.onerror = () => no(r.error); r.readAsDataURL(blob); }); }
function WorkVideos({ say, start, me }: { say: (s: string) => void; start?: string; me: any }) {
  const [jobs, setJobs] = useState<any[]>([]);
  const [brands, setBrands] = useState<string[]>(['Manav S', 'Indi IT Solutions', 'Business Santa']);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState((start || '').split('#')[0]);
  useEffect(() => { if (start) setOpen(start.split('#')[0]); }, [start]);
  useEffect(() => { CUR_SRC = open ? 'wv:' + open : ''; return () => { CUR_SRC = ''; }; }, [open]);
  const [title, setTitle] = useState(''); const [brand, setBrand] = useState('Indi IT Solutions'); const [forw, setForw] = useState('client');
  const load = async () => { try { const j = await api('wv_list'); setJobs(j.jobs || []); if (j.brands) setBrands(j.brands); } catch (e: any) { say(e.message); } setLoading(false); };
  useEffect(() => { load(); const iv = setInterval(load, 45000); return () => clearInterval(iv); }, []);
  const put = (j: any) => setJobs(js => [j, ...js.filter(x => x.id !== j.id)]);
  const job = jobs.find(x => x.id === open);
  if (job) return <WvJob job={job} brands={brands} me={me} say={say} put={put} onBack={() => setOpen('')} onRemoved={(id: string) => { setJobs(js => js.filter(x => x.id !== id)); setOpen(''); }} />;
  const make = async () => { if (title.trim().length < 4) { say('Give the video a short name, e.g. Prestige Dental: Oct to Dec work'); return; } try { const j = await api('wv_new', { title, brand, for: forw }); put(j.job); setOpen(j.job.id); setTitle(''); } catch (e: any) { say(e.message); } };
  return (<>
    <div className="sd-row"><div><h1>Work videos</h1><p className="hint">Upload what you have about the work done: reports, spreadsheets, screenshots, recordings, PDFs, several files at once. The maker reads all of them and makes a walkthrough video of the work, in the brand you pick. Files stay private to the desk.</p></div></div>
    <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <b>Start a new video</b>
      <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Name, e.g. Prestige Dental: SEO work Oct to Dec 2026" />
      <div className="sd-grid2">
        <select value={brand} onChange={e => setBrand(e.target.value)}>{brands.map(b => <option key={b} value={b}>Brand: {b}</option>)}</select>
        <select value={forw} onChange={e => setForw(e.target.value)}>{Object.entries(WV_FOR).map(([k, t]) => <option key={k} value={k}>For: {t}</option>)}</select>
      </div>
      <button className="acc" onClick={make}>Start and add files</button>
    </div>
    {loading ? <div className="sd-empty"><span className="sd-spin" /></div> : !jobs.length ? <div className="sd-empty"><b>No work videos yet</b>Start one above.</div> : (
      <div className="sd-list">{jobs.map(x => <button key={x.id} className="sd-li" onClick={() => setOpen(x.id)}>
        <span className="sd-av" aria-hidden style={{ background: x.status === 'done' ? '#16a34a' : x.status === 'failed' ? '#dc2626' : '#4f46e5' }}><Ico n="video" s={18} /></span>
        <div className="m"><div className="n"><span>{x.title}</span><span className="sd-tag">{x.brand}</span></div>
          <div className="s">{[x.view?.label || WV_STATUS[x.status] || x.status, (x.files || []).length + ' file' + ((x.files || []).length === 1 ? '' : 's'), x.client, 'by ' + String(x.by || '').split('@')[0], ago(x.updatedAt)].filter(Boolean).join(' \u00b7 ')}</div></div>
      </button>)}</div>
    )}
  </>);
}
function WvJob({ job, brands, me, say, put, onBack, onRemoved }: any) {
  const [f, setF] = useState<any>({ title: job.title, client: job.client || '', period: job.period || '', goal: job.goal || '', notes: job.notes || '', brand: job.brand, for: job.for, lang: job.lang || 'EN', length: job.length || '3' });
  const [up, setUp] = useState<{ name: string; pct: number }[]>([]);
  const [rm, setRm] = useState(false);
  const dirty = Object.keys(f).some(k => String(f[k] ?? '') !== String(job[k] ?? (k === 'lang' ? 'EN' : k === 'length' ? '3' : '')));
  const locked = job.status === 'open' || job.status === 'making';
  const save = async (patch: any, ok?: string) => { try { const j = await api('wv_save', { id: job.id, patch }); if (j.removed) { onRemoved(j.removed); return; } put(j.job); if (ok) say(ok); return j.job; } catch (e: any) { say(e.message); } };
  const upload = async (files: FileList | null) => {
    if (!files || !files.length) return;
    for (const file of Array.from(files)) {
      if (file.size > 60e6) { say(file.name + ' is over 60 MB'); continue; }
      setUp(u => [...u, { name: file.name, pct: 0 }]);
      try {
        let off = 0, name = '', last: any = null; const CH = 2_800_000;
        do {
          const part = await b64(file.slice(off, off + CH));
          last = await api('wv_put', { id: job.id, fname: file.name, total: file.size, off, name, b64: part });
          name = last.name || name; off = Math.min(file.size, off + CH);
          setUp(u => u.map(x => x.name === file.name ? { ...x, pct: Math.round(100 * off / file.size) } : x));
        } while (off < file.size);
        if (last?.job) put(last.job);
      } catch (e: any) { say(file.name + ': ' + e.message); }
      setUp(u => u.filter(x => x.name !== file.name));
    }
  };
  const fld = (k: string, ph: string, rows = 0) => rows ? <textarea rows={rows} value={f[k]} disabled={locked} onChange={e => setF({ ...f, [k]: e.target.value })} placeholder={ph} /> : <input value={f[k]} disabled={locked} onChange={e => setF({ ...f, [k]: e.target.value })} placeholder={ph} />;
  const out = job.out;
  return (<>
    <div className="sd-row"><button className="small" onClick={onBack}>Back</button><div style={{ flex: 1 }}><h1 style={{ margin: 0 }}>{job.title}</h1><p className={'hint sd-jobst ' + (job.view?.state || '')}>{job.brand} · {job.view?.label || WV_STATUS[job.status] || job.status}{job.status === 'failed' && job.why && !(job.view?.label || '').includes(job.why) ? ': ' + job.why : ''}</p></div></div>
    {out && <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className="sd-lbl">Your video{out.minutes ? ' (' + out.minutes + ' min)' : ''}</div>
      <video src={out.url} controls playsInline style={{ width: '100%', borderRadius: 12, background: '#000' }} />
      {out.summary && <p className="hint" style={{ whiteSpace: 'pre-wrap' }}>{out.summary}</p>}
      {out.msg && <><p style={{ whiteSpace: 'pre-wrap' }}>{out.msg}</p><div className="sd-quick"><button className="small" onClick={() => copy(out.msg, say)}>Copy message</button></div></>}
      <div className="sd-quick"><a className="sd-btn small acc" href={out.url + '?dl=1'} target="_blank" rel="noreferrer">Download video</a>{(out.extras || []).map((x: any) => <a key={x.url} className="sd-btn small" href={x.url} target="_blank" rel="noreferrer">{x.title}</a>)}{!out.sentAt ? <button className="small" onClick={() => save({ sent: true }, 'Marked as sent')}>Mark as sent</button> : <span className="hint">Sent {ago(out.sentAt)}</span>}</div>
    </div>}
    <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-lbl">1. Files about the work</div>
      <p className="hint">Reports (PDF, Word, PowerPoint), spreadsheets (Excel, CSV), screenshots, screen recordings, voice notes, ZIP. Up to 30 files, 60 MB each. Add a line to each file saying what it is, if the name does not.</p>
      {(job.files || []).map((x: any) => <div key={x.name} className="sd-rstep" style={{ padding: 10 }}><div>
        <b style={{ wordBreak: 'break-all' }}>{x.fname}</b><span className="hint">{wvSize(x.size)} · added by {String(x.by || '').split('@')[0]} {ago(x.at)}</span>
        <input defaultValue={x.note || ''} disabled={locked} placeholder="What is this? e.g. Search Console export, Oct to Dec" onBlur={e => { if (e.target.value !== (x.note || '')) save({ fileNote: { name: x.name, note: e.target.value } }); }} />
        {!locked && <button className="small" onClick={() => save({ dropFile: x.name }, 'File removed')}>Remove</button>}
      </div></div>)}
      {up.map(x => <div key={x.name} className="hint">Uploading {x.name}: {x.pct}%</div>)}
      {!locked && <label className="sd-btn acc" style={{ textAlign: 'center', cursor: 'pointer' }}>Add files<input type="file" multiple hidden onChange={e => { upload(e.target.files); e.target.value = ''; }} /></label>}
    </div>
    <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-lbl">2. What the video is for</div>
      {fld('title', 'Name of the video')}
      <div className="sd-grid2">{fld('client', 'Client or project, e.g. Prestige Dental, Orlando FL')}{fld('period', 'Period, e.g. October to December 2026')}</div>
      <div className="sd-grid2">
        <select value={f.brand} disabled={locked} onChange={e => setF({ ...f, brand: e.target.value })}>{brands.map((b: string) => <option key={b} value={b}>Brand: {b}</option>)}</select>
        <select value={f.for} disabled={locked} onChange={e => setF({ ...f, for: e.target.value })}>{Object.entries(WV_FOR).map(([k, t]) => <option key={k} value={k}>For: {t}</option>)}</select>
      </div>
      <div className="sd-grid2">
        <select value={f.lang} disabled={locked} onChange={e => setF({ ...f, lang: e.target.value })}>{Object.entries(WV_LANG).map(([k, t]) => <option key={k} value={k}>Voice: {t}</option>)}</select>
        <select value={f.length} disabled={locked} onChange={e => setF({ ...f, length: e.target.value })}>{['2', '3', '5', '8'].map(m => <option key={m} value={m}>About {m} minutes</option>)}</select>
      </div>
      {fld('goal', 'What must the viewer see or believe at the end? e.g. "Show Dr. Lee what we did this quarter and that Google calls grew, so he renews"', 3)}
      {fld('notes', 'Anything to highlight or keep out, e.g. "Lead with the new service pages. Do not show revenue. Client is not to be named for prospects."', 3)}
      {dirty && !locked && <button className="small acc" onClick={() => save(f, 'Saved')}>Save</button>}
      <details><summary><b>What every work video covers</b> <span className="hint">(adapted to the files and the viewer)</span></summary>
        <ol className="sd-steps" style={{ marginTop: 8 }}>{WV_SCOPE.map(([t, d]) => <li key={t}><span><b>{t}</b><br /><small className="hint">{d}</small></span></li>)}</ol>
        <p className="hint">Voice: US English for US clients, plain and confident, numbers said naturally, no jargon without a short explanation. For a prospect the client is named only if you say so in the notes. 1080p, small enough to send on WhatsApp.</p></details>
    </div>
    <div className="sd-quick">
      {(job.status === 'draft' || job.status === 'failed' || job.status === 'done') && <button className="acc" onClick={async () => { if (dirty) await save(f); save({ make: true }, 'Asked for the video. The bell shows when the maker starts it, and you get a notification when it is ready.'); }}>{job.status === 'done' ? 'Make it again with these changes' : 'Make the video'}</button>}
      {(job.status === 'open' || job.view?.state === 'stalled') && <button className="small" onClick={() => save({ cancel: true }, 'Request cancelled')}>Cancel the request</button>}
      {(me.owner || job.by === me.email) && !locked && (!rm ? <button className="small" onClick={() => setRm(true)}>Delete</button> : <><button className="small acc" onClick={() => save({ remove: true }, 'Deleted')}>Yes, delete it and its files</button><button className="small" onClick={() => setRm(false)}>Keep</button></>)}
    </div>
  </>);
}

function AddLead({ onAdded, say, phone }: any) {
  const [v, setV] = useState({ name: '', phone: phone || '', biz: '', lang: 'EN', note: '' });
  const [busy, setBusy] = useState(false);
  const go = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true);
    try { const j = await api('desk_add', v); say(j.existed ? 'Already on the desk' : 'Lead added'); onAdded(j.lead); }
    catch (er: any) { say(er.message); }
    setBusy(false);
  };
  return (
    <form className="sd-card" onSubmit={go} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <h3>Add a lead</h3>
      <input required value={v.phone} onChange={e => setV({ ...v, phone: e.target.value })} placeholder="WhatsApp number with country code, e.g. +1 806 555 0101" inputMode="tel" />
      <input value={v.name} onChange={e => setV({ ...v, name: e.target.value })} placeholder="Name (as WhatsApp shows it)" />
      <input value={v.biz} onChange={e => setV({ ...v, biz: e.target.value })} placeholder="Business and city, if known" />
      <select value={v.lang} onChange={e => setV({ ...v, lang: e.target.value })}><option value="EN">English</option><option value="ES">Spanish</option></select>
      <input value={v.note} onChange={e => setV({ ...v, note: e.target.value })} placeholder="Note (optional)" />
      <button className="acc" disabled={busy}>{busy ? 'Adding...' : 'Add lead'}</button>
    </form>
  );
}

/* ── Check chat: paste or share the chat, get the reply ── */
function Check({ leads, preset, onDone, say, onOpen }: any) {
  const [id, setId] = useState<string>(preset || '');
  const [chat, setChat] = useState('');
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<any>(null);
  const [err, setErr] = useState('');
  const [showEn, setShowEn] = useState(false);
  useEffect(() => { if (preset) setId(preset); }, [preset]);
  const sorted = useMemo(() => (leads as Lead[]).slice().sort((a, b) => nameOf(a).localeCompare(nameOf(b))), [leads]);
  const lead = (leads as Lead[]).find(l => l.id === id);
  const savedChat: any[] = lead && Array.isArray(lead.chat) ? lead.chat : [];
  const savedN = savedChat.length;

  const guess = (text: string) => {
    if (id) return;
    const nums = (text.match(/\+?\d[\d\s().-]{8,}\d/g) || []).map(s => s.replace(/\D/g, ''));
    const hit = (leads as Lead[]).find(l => nums.some(n => n.length >= 10 && (l.id.endsWith(n.slice(-10)) || n.endsWith(l.id.slice(-10)))));
    if (hit) { setId(hit.id); say('Matched ' + nameOf(hit)); }
  };
  const onFile = async (f: File | undefined) => {
    if (!f) return;
    try {
      let text = '';
      if (/\.zip$/i.test(f.name) || f.type.includes('zip')) {
        const JSZip = (await import('jszip')).default;
        const z = await JSZip.loadAsync(f);
        const t = Object.values(z.files).find((x: any) => /\.txt$/i.test(x.name)) as any;
        if (!t) throw new Error('No chat text inside that file');
        text = await t.async('string');
      } else text = await f.text();
      const tail = text.slice(-24000);
      setChat(tail); guess(f.name + ' ' + tail.slice(0, 4000));
    } catch (e: any) { say(e.message || 'Could not read that file'); }
  };
  const run = async () => {
    setBusy(true); setErr(''); setRes(null);
    try { const j = await api('desk_check', { id, chat }); setRes(j.result); if (j.lead) onDone(j.lead); }
    catch (e: any) { setErr(e.message); }
    setBusy(false);
  };
  const r = res;
  return (<>
    <div><h1>Check a chat</h1><p className="hint">Choose the lead: the desk reads their saved WhatsApp chat and gives the exact reply, the stage and the chance to close. Paste only messages newer than the saved ones.</p></div>
    <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <label className="sd-lbl" htmlFor="sd-who">Which lead</label>
      <select id="sd-who" value={id} onChange={e => setId(e.target.value)}>
        <option value="">Choose the lead (or leave it, I will try to match the number)</option>
        {sorted.map(l => <option key={l.id} value={l.id}>{nameOf(l)} {'…' + last4(l.id)}</option>)}
      </select>
      {lead && savedN > 0 && <div className="sd-savedchat">
        <div className="sd-row"><b>{savedN} messages saved</b><span className="hint">{lead.chatAt ? 'from the WhatsApp scan, ' + ago(lead.chatAt) : 'from the WhatsApp scan'}</span></div>
        <div className="sd-chat">{savedChat.slice(-3).map((m: any, k: number) => <div key={k} className={'b ' + (m.f === 'us' ? 'us' : 'them')}><p>{m.t}</p>{m.e && <p className="en">{m.e}</p>}{(m.w || m.at) && <small>{m.w || new Date(m.at).toLocaleString([], { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })}</small>}</div>)}</div>
        <p className="hint">The check reads this whole chat. If they wrote after the last message above, paste only the new messages below.</p>
      </div>}
      {lead && savedN === 0 && <p className="hint">No chat saved for {nameOf(lead)} yet. Paste it below, or pick the exported file.</p>}
      <label className="sd-lbl" htmlFor="sd-chat">{lead && savedN > 0 ? 'Newer messages (only if any)' : 'The chat'}</label>
      <textarea id="sd-chat" value={chat} onChange={e => { setChat(e.target.value); if (e.target.value.length > 40) guess(e.target.value.slice(0, 4000)); }} placeholder={lead && savedN > 0 ? 'Leave empty to check the saved chat.\nNew messages since then? Press and hold a message in WhatsApp, select the new ones, Copy, and paste here.' : 'Paste the messages here.\nIn WhatsApp: press and hold a message, select the messages, then Copy. Or use the chat menu, Export chat, without media, and pick the file below.'} rows={lead && savedN > 0 ? 4 : 8} />
      <div className="sd-row">
        <label className="small" style={{ border: '1px solid var(--line)', borderRadius: 10, padding: '7px 11px', cursor: 'pointer', fontWeight: 600, fontSize: 13, background: 'var(--raise)' }}>
          Pick an exported chat file<input type="file" accept=".txt,.zip,text/plain,application/zip" style={{ display: 'none' }} onChange={e => onFile(e.target.files?.[0])} />
        </label>
        <div className="sd-sp" />
        {chat && <button className="small ghost" onClick={() => { setChat(''); setRes(null); }}>Clear</button>}
      </div>
      <button className="acc" disabled={busy || (chat.trim().length < 20 && savedN === 0)} onClick={run}>{busy ? 'Reading the chat...' : savedN > 0 && chat.trim().length < 20 ? 'Check the saved chat' : 'Check this chat'}</button>
      {busy && <p className="hint">Takes about 10 to 20 seconds.</p>}
      {err && <div className="sd-why bad"><span>{err}</span></div>}
    </div>
    {r && (
      <div className="sd-card sd-lead">
        <div className="sd-lhead">
          <div style={{ flex: 1 }}>
            <div className="nm">{r.name || (lead ? nameOf(lead) : 'This lead')}</div>
            <div className="sub">{r.biz || ''}</div>
            <div className="sd-row" style={{ marginTop: 8, gap: 6 }}><StageChip k={r.stage} />{r.callNow && <span className="sd-chip bad">Call now</span>}{r.lang === 'ES' && <span className="sd-chip acc">Spanish</span>}</div>
          </div>
          {r.prob !== undefined && r.prob !== null && <Gauge p={r.prob} b={r.band || band(r.prob)} />}
        </div>
        {r.win && <div className="sd-win"><div className="sd-lbl">How to win them</div><p className="w">{r.win}</p></div>}
        <div className="sd-box"><div className="sd-lbl">Where it stands</div><p>{r.summary}</p>{r.wants && <p style={{ marginTop: 6 }}><b>They want:</b> {r.wants}</p>}{r.doubt && <p style={{ marginTop: 4 }}><b>Holding them back:</b> {r.doubt}</p>}</div>
        <div>
          <div className="sd-lbl">Send this now</div>
          <div className="sd-msgbox"><div className="sd-msg">{showEn && r.replyEn ? r.replyEn : r.reply}</div></div>
          {r.replyEn && <button className="small ghost" style={{ marginTop: 6 }} onClick={() => setShowEn(v => !v)}>{showEn ? 'Show the Spanish to send' : 'What it means in English'}</button>}
        </div>
        <div className="sd-acts">
          {id ? <a className="wa" href={waLink(id, r.reply)} target="_blank" rel="noopener noreferrer" style={{ textAlign: 'center', textDecoration: 'none', padding: '12px 14px', borderRadius: 12, font: '700 15px var(--body)' }}>Open in WhatsApp</a> : <span />}
          <button onClick={() => copy(r.reply, say)}>Copy message</button>
          {lead && <button className="full" onClick={() => onOpen(lead.id)}>Open the lead</button>}
        </div>
        <div className="sd-box" style={{ borderLeft: '4px solid var(--acc)' }}><div className="sd-lbl">How to think</div><p>{r.think}</p>{r.why && <p className="hint" style={{ marginTop: 6 }}>Why this reply: {r.why}</p>}</div>
        {r.followUp && <p><b>No answer?</b> Follow up {r.followUp}.</p>}
        {Array.isArray(r.redFlags) && r.redFlags.length > 0 && <div className="sd-box"><div className="sd-lbl">Watch out</div><ul className="sd-ol">{r.redFlags.map((x: string, k: number) => <li key={k}>{x}</li>)}</ul></div>}
        {Array.isArray(r.score) && r.score.length > 0 && <details><summary className="hint" style={{ cursor: 'pointer' }}>How the chance was worked out</summary><div className="sd-tbl" style={{ marginTop: 6 }}>{r.score.map((s: any, k: number) => <div key={k}><span>{s[0]}</span><b className="mono">{s[1]}</b></div>)}</div></details>}
        {!id && <p className="hint">Not saved: choose the lead above and check again to save it, or add the lead first.</p>}
      </div>
    )}
  </>);
}

/* ── Playbook ── */
function Playbook({ meta, me, say, setMeta, start }: any) {
  const [s, setS] = useState(start || 'res');
  useEffect(() => { if (start) setS(start); }, [start]);
  const secs: [string, string][] = [['res', 'Show & share'], ['scn', 'What they say'], ['method', 'Method'], ['think', 'How to think'], ['calls', 'Calls'], ['follow', 'Follow-ups'], ['score', 'Close chance'], ['drill', 'Practice'], ['res', 'Resources']];
  return (<>
    <div><h1>Playbook</h1><p className="hint">What to say in every situation, how to think, and practice</p></div>
    <div className="sd-pills">{secs.map(([k, l]) => <button key={k} className={'sd-pill' + (s === k ? ' on' : '')} onClick={() => setS(k)}>{l}</button>)}</div>
    {s === 'scn' && <Scenarios extra={meta.scen || []} say={say} />}
    {s === 'method' && <div className="sd-list">{C.METHOD.map((m: any, k: number) => <div key={k} className="sd-card"><div className="sd-row"><h3>{m[0]}</h3><span className="sd-chip run">{m[1]}</span></div><p style={{ marginTop: 6, fontWeight: 600 }}>{m[2]}</p><p style={{ marginTop: 6 }}>{m[3]}</p><p className="hint" style={{ marginTop: 6 }}>Done when: {m[4]}</p></div>)}</div>}
    {s === 'think' && <div className="sd-grid2">{C.THINK.map((t: any, k: number) => <div key={k} className="sd-card"><h3>{t[0]}</h3><p style={{ marginTop: 6 }}>{t[1]}</p></div>)}</div>}
    {s === 'calls' && <div className="sd-card"><h3>The 10-minute call</h3><div className="sd-tbl" style={{ marginTop: 8 }}>{C.CALL.map((c: any, k: number) => <div key={k}><span><b>{c[1]}</b><br /><span className="hint">{c[2]}</span></span><span className="sd-chip">{c[0]}</span></div>)}</div><div className="sd-box" style={{ marginTop: 12 }}><div className="sd-lbl">After every call, send</div><p className="sd-msg">{C.AFTER_CALL}</p><button className="small" style={{ marginTop: 8 }} onClick={() => copy(C.AFTER_CALL, say)}>Copy</button></div></div>}
    {s === 'follow' && <div className="sd-list">{C.FOL.map((f: any, k: number) => <div key={k} className="sd-card"><h3>{f[0]}</h3><div className="sd-tbl" style={{ marginTop: 8 }}>{f[1].map((x: any, j: number) => <div key={j}><span>{x[1]}</span><span className="sd-chip run">{x[0]}</span></div>)}</div></div>)}</div>}
    {s === 'score' && <div className="sd-grid2"><div className="sd-card"><h3>Add up the chance to close</h3><div className="sd-tbl" style={{ marginTop: 8 }}>{C.SCORE.map((x: any, k: number) => <div key={k}><span>{x[0]}</span><b className="mono">{x[1]}</b></div>)}</div></div><div className="sd-card"><h3>What to do at each level</h3><div className="sd-tbl" style={{ marginTop: 8 }}>{C.BANDS.map((x: any, k: number) => <div key={k}><span><b>{x[1]}</b> ({x[0]})<br /><span className="hint">{x[2]}</span></span><span /></div>)}</div></div></div>}
    {s === 'drill' && <Drills />}
    {s === 'res' && <Library meta={meta} me={me} say={say} setMeta={setMeta} />}
  </>);
}

function Scenarios({ extra, say }: any) {
  const [q, setQ] = useState(''); const [k, setK] = useState('all'); const [es, setEs] = useState(false);
  const all = useMemo(() => [...(extra as any[]).map(x => ({ ...x, fresh: true })), ...C.SCN], [extra]);
  const list = all.filter((x: any) => (k === 'all' || x.k === k) && (!q || (x.t + ' ' + x.mean + ' ' + x.do + ' ' + x.en).toLowerCase().includes(q.toLowerCase())));
  return (<>
    <div className="sd-search"><span className="ico"><Ico n="search" s={18} /></span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="What did they say? e.g. price, call me, Spanish" /></div>
    <div className="sd-row"><div className="sd-pills" style={{ flex: 1, minWidth: 0 }}>{Object.entries(C.SCK).map(([kk, l]: any) => <button key={kk} className={'sd-pill' + (k === kk ? ' on' : '')} onClick={() => setK(kk)}>{l}</button>)}</div><button className="small" onClick={() => setEs(v => !v)}>{es ? 'English' : 'Español'}</button></div>
    <div className="sd-list">
      {list.map((x: any, i: number) => (
        <div key={i} className="sd-card sd-scn">
          <div className="sd-row"><span className="q" style={{ flex: 1 }}>{x.t}</span>{x.fresh && <span className="sd-chip ok">New</span>}</div>
          <p className="mean">{x.mean}</p>
          <p className="do">{x.do}</p>
          <div className="sd-msgbox"><div className="sd-msg">{es && x.es ? x.es : x.en}</div></div>
          <div><button className="small" onClick={() => copy(es && x.es ? x.es : x.en, say)}>Copy</button></div>
        </div>
      ))}
      {!list.length && <div className="sd-empty"><b>Nothing matches</b>Try another word.</div>}
    </div>
  </>);
}

function Drills() {
  const [pick, setPick] = useState<Record<number, number>>({});
  const right = Object.entries(pick).filter(([k, v]) => C.DRILLS[Number(k)].a === v).length;
  return (<>
    <div className="sd-card"><div className="sd-row"><h3>Practice</h3><div className="sd-sp" /><b className="mono">{right} of {C.DRILLS.length}</b></div><div className="sd-bar" style={{ marginTop: 8 }}><i style={{ width: (right / C.DRILLS.length * 100) + '%' }} /></div></div>
    <div className="sd-list">
      {C.DRILLS.map((d: any, k: number) => (
        <div key={k} className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <b>{d.q}</b>
          {d.o.map((o: string, j: number) => <button key={j} className={'sd-opt' + (pick[k] !== undefined ? (j === d.a ? ' right' : pick[k] === j ? ' wrong' : '') : '')} onClick={() => setPick(p => ({ ...p, [k]: j }))} disabled={pick[k] !== undefined}>{o}</button>)}
          {pick[k] !== undefined && <p className="hint">{d.w}</p>}
        </div>
      ))}
    </div>
    <button onClick={() => setPick({})}>Start again</button>
  </>);
}

function Library({ meta, me, say, setMeta }: any) {
  const [show, setShow] = useState<any>(null);
  const [v, setV] = useState({ t: '', u: '', kind: 'pdf', w: '' });
  const [busy, setBusy] = useState(false);
  const [adding, setAdding] = useState(false);
  const items = libFor(meta);
  const add = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true);
    try { const j = await api('desk_lib_add', v); setMeta(j.meta); setV({ t: '', u: '', kind: 'pdf', w: '' }); setAdding(false); say('Added'); } catch (er: any) { say(er.message); }
    setBusy(false);
  };
  const del = async (id: string) => { try { const j = await api('desk_lib_del', { id }); setMeta(j.meta); say('Removed'); } catch (er: any) { say(er.message); } };
  return (<>
    <div className="sd-row"><p className="hint" style={{ flex: 1 }}>Show any of these full screen while you share your screen on a call, or send the link in the chat. Open a lead to send straight to them.</p><button className="small acc" onClick={() => setAdding(a => !a)}><Ico n="plus" s={16} /> {adding ? 'Cancel' : 'Add'}</button></div>
    {adding && (
      <form className="sd-card" onSubmit={add} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        <h3>Add something to show</h3>
        <input required value={v.u} onChange={e => setV({ ...v, u: e.target.value })} placeholder="Link (https://): Google Drive, YouTube, a PDF, slides, an image" inputMode="url" />
        <input required value={v.t} onChange={e => setV({ ...v, t: e.target.value })} placeholder="Title, e.g. Roofing case study" />
        <select value={v.kind} onChange={e => setV({ ...v, kind: e.target.value })}>{Object.entries(KIND).map(([k, x]) => <option key={k} value={k}>{x.label}</option>)}</select>
        <input value={v.w} onChange={e => setV({ ...v, w: e.target.value })} placeholder="When to use it, e.g. roofers who doubt SEO works" />
        <button className="acc" disabled={busy}>{busy ? 'Adding...' : 'Add'}</button>
        <p className="hint">Google Drive files must be shared as 'Anyone with the link' so clients can open them.</p>
      </form>
    )}
    <Materials items={items} say={say} onShow={setShow} onDel={del} />
    {show && <Viewer list={show.list} start={show.i} onClose={() => setShow(null)} />}
  </>);
}

/* ── Dashboard (Manav): numbers, charts, team, scans ── */
function Bars({ data, h = 120, tone = 'var(--acc)', label }: { data: { k: string; v: number; hi?: boolean }[]; h?: number; tone?: string; label: string }) {
  const max = Math.max(1, ...data.map(d => d.v));
  const w = 100 / Math.max(1, data.length);
  return (
    <figure className="sd-chart" aria-label={label}>
      <svg viewBox={'0 0 100 ' + (h / 2)} preserveAspectRatio="none" style={{ height: h }}>
        {data.map((d, i) => { const bh = (d.v / max) * (h / 2 - 6); return <rect key={i} x={i * w + w * 0.15} y={h / 2 - bh} width={w * 0.7} height={Math.max(bh, d.v ? 0.8 : 0)} rx={0.8} fill={d.hi ? 'var(--warn)' : tone}><title>{d.k + ': ' + d.v}</title></rect>; })}
      </svg>
      <div className="ax">{data.map((d, i) => <span key={i} style={{ width: w + '%' }}>{(data.length <= 14 || i % 3 === 0) ? d.k : ''}</span>)}</div>
    </figure>
  );
}
/* Which material gets replies: every send (desk tap or seen in the chat), and whether the lead wrote
   back within 48 hours. Personal = made for that lead. */
function matKind(x: any): string {
  const u = String(x.u || ''); const own = /seoseason\.com\/(m|for)\//.test(u);
  if (x.text) return 'Words only (no file)';
  if (/\/for\//.test(u)) return 'Plan page (personal)';
  if (/\.mp4/i.test(u)) return own ? 'Video (personal)' : 'Video (general)';
  if (/\.pdf/i.test(u)) return own ? 'PDF (personal)' : 'PDF (general)';
  if (/\.(png|jpe?g)/i.test(u)) return own ? 'Picture (personal)' : 'Picture (general)';
  if (/\.pptx?/i.test(u)) return 'Slides';
  return u ? 'Link' : 'File seen in the chat';
}
function MaterialResults({ L }: { L: Lead[] }) {
  const rows: Record<string, { n: number; r: number }> = {};
  let total = 0;
  L.forEach(l => {
    const chat: any[] = Array.isArray(l.chat) ? l.chat : [];
    (Array.isArray(l.sent) ? l.sent : []).forEach((x: any) => {
      const t = Date.parse(x.at); if (!t) return;
      const k = matKind(x); rows[k] = rows[k] || { n: 0, r: 0 }; rows[k].n++; total++;
      if (chat.some((m: any) => m.f === 'them' && m.at && Date.parse(m.at) > t && Date.parse(m.at) - t < 48 * 36e5)) rows[k].r++;
    });
  });
  const list = Object.entries(rows).sort((a, b) => b[1].n - a[1].n);
  return (
    <div className="sd-card">
      <div className="sd-row"><h3>Which material gets replies</h3><span className="hint">Every send, and whether the lead wrote back within 48 hours</span></div>
      {list.length ? <div className="sd-tbl" style={{ marginTop: 8 }}>{list.map(([k, v]) => <div key={k}><span>{k}<br /><span className="hint">{v.n} sent, {v.r} replied</span></span><b className="mono">{Math.round(v.r / v.n * 100)}%</b></div>)}</div>
        : <p className="hint">Fills in as the team taps Send on the desk and the chat scan sees what went out.</p>}
      {total > 0 && total < 20 && <p className="hint" style={{ marginTop: 6 }}>Only {total} sends so far: read these as early signs, not results, until each line has 20 or more.</p>}
    </div>
  );
}
function Dashboard({ leads, meta, team }: any) {
  const [tzv, setTzv] = useState<'us' | 'in'>('us');
  const [bud, setBud] = useState<any>(null);
  useEffect(() => { api('desk_serp', { budgetOnly: true }).then(j => setBud(j.budget)).catch(() => setBud(null)); }, []);
  const L = leads as Lead[];
  const now = Date.now(); const DAY = 864e5;
  const active = L.filter(l => l.stage !== 'won' && l.stage !== 'lost');
  const won = L.filter(l => l.stage === 'won');
  const lost = L.filter(l => l.stage === 'lost');
  const waiting = active.filter(l => urgency(l).kind === 'reply').length;
  const missed = active.filter(l => l.missedCall).length;
  const inv = active.filter(l => l.stage === 'invoice').length;
  const due = active.filter(l => l.followAt && Date.parse(l.followAt) <= now).length;
  const pipe = Math.round(active.reduce((a, l) => a + (Number(l.prob) || 0) / 100 * 350, 0));
  const first = (l: Lead) => Date.parse(l.firstAt || l.createdAt || '') || 0;
  const week = L.filter(l => first(l) >= now - 7 * DAY).length;
  const buyers = L.length - lost.filter(l => Number(l.prob || 0) === 0).length;
  const days = Array.from({ length: 14 }, (_, i) => { const d = new Date(now - (13 - i) * DAY); d.setHours(0, 0, 0, 0); return d; });
  const perDay = days.map(d => ({ k: d.toLocaleDateString([], { day: 'numeric' }), v: L.filter(l => { const t = first(l); return t >= d.getTime() && t < d.getTime() + DAY; }).length, hi: d.getDay() === 0 || d.getDay() === 6 }));
  const exact = L.filter(l => l.firstExact && l.firstAt);
  const hourOf = (iso: string) => Number(new Date(iso).toLocaleString('en-US', { timeZone: tzv === 'us' ? 'America/New_York' : 'Asia/Kolkata', hour: 'numeric', hour12: false })) % 24;
  const perHour = Array.from({ length: 24 }, (_, h) => ({ k: String(h), v: exact.filter(l => hourOf(l.firstAt) === h).length }));
  const peak = perHour.reduce((a, b) => (b.v > a.v ? b : a), perHour[0]);
  const funnel = STAGES.map(s0 => ({ ...s0, n: L.filter(l => (l.stage || 'new') === s0.k).length }));
  const bands = ['Hot', 'Warm', 'Cool', 'Cold'].map(b => ({ b, n: active.filter(l => (l.band || band(l.prob)) === b).length }));
  const langs = [['EN', 'English'], ['ES', 'Spanish']].map(([k, n]) => ({ n, v: L.filter(l => l.lang === k).length }));
  const logs = L.flatMap(l => (l.log || []).map((g: any) => ({ ...g, lead: l })));
  const people = Array.from(new Set(logs.map(g => g.by).filter((b: string) => b && b !== 'coach' && b !== 'system'))) as string[];
  const teamRows = [...team.map((t: any) => t.email), ...people.filter(p => !team.some((t: any) => t.email === p))].map((email: string) => {
    const mine = logs.filter(g => g.by === email);
    const today = mine.filter(g => Date.parse(g.at) >= new Date().setHours(0, 0, 0, 0));
    const t = team.find((x: any) => x.email === email);
    return { email, name: t?.name || email.split('@')[0], leads: active.filter(l => l.owner === email).length, sent: mine.filter(g => /Sent the suggested/.test(g.what)).length, today: today.length, last: mine[0]?.at || '', won: won.filter(l => l.owner === email).length };
  });
  const scanAge = meta.lastScanAt ? (now - Date.parse(meta.lastScanAt)) / 36e5 : 99;
  const pages = L.reduce((a, l) => a + (l.docs || []).length, 0);
  const checks = L.reduce((a, l) => a + (l.gchecks || []).length, 0);
  const K = (v: any, label: string, note: string, tone = '') => <div className={'sd-kpi ' + tone}><b className="mono">{v}</b><span>{label}</span><small>{note}</small></div>;
  return (
    <div className="sd-dash">
      <div className="sd-kpis">
        {K(L.length, 'Leads in total', week + ' came in the last 7 days')}
        {K(waiting + missed, 'Waiting on us now', missed + ' missed calls, ' + waiting + ' unanswered', waiting + missed ? 'bad' : 'ok')}
        {K(due, 'Follow-ups due', 'Nudges the team owes today', due ? 'warn' : 'ok')}
        {K(inv, 'Invoices out', 'Sent, not paid yet', inv ? 'warn' : '')}
        {K(won.length, 'Won', '$' + (won.length * 350).toLocaleString() + ' at the $350 foundation', won.length ? 'ok' : '')}
        {K('$' + pipe.toLocaleString(), 'Expected pipeline', 'Each active lead x its close chance x $350')}
      </div>
      <div className="sd-grid2">
        <div className="sd-card"><div className="sd-row"><h3>Leads per day</h3><span className="hint">Last 14 days, by first message. Weekends in amber.</span></div><Bars data={perDay} label="Leads per day" /></div>
        <div className="sd-card">
          <div className="sd-row"><h3>When leads arrive</h3><div className="sd-sp" /><div className="sd-seg"><button className={tzv === 'us' ? 'on' : ''} onClick={() => setTzv('us')}>US Eastern</button><button className={tzv === 'in' ? 'on' : ''} onClick={() => setTzv('in')}>India</button></div></div>
          {exact.length ? <><Bars data={perHour} label="Leads by hour" tone="var(--run)" /><p className="hint">Peak hour: {peak.k}:00 {tzv === 'us' ? 'US Eastern' : 'India time'}, from {exact.length} leads with an exact first-message time. Staff the desk around it.</p></>
            : <p className="hint">Appears once the chat scan has saved exact first-message times.</p>}
        </div>
        <div className="sd-card"><h3>Pipeline by stage</h3>
          <div className="sd-hbars">{funnel.filter(f => f.n).map(f => <div key={f.k}><span>{f.label}</span><i style={{ width: (f.n / Math.max(1, L.length) * 100) + '%' }} className={f.tone} /><b className="mono">{f.n}</b></div>)}</div>
        </div>
        <div className="sd-card"><h3>Chance to close (active leads)</h3>
          <div className="sd-hbars">{bands.map(x => <div key={x.b}><span>{x.b}</span><i style={{ width: (x.n / Math.max(1, active.length) * 100) + '%' }} className={x.b === 'Hot' ? 'bad' : x.b === 'Warm' ? 'warn' : x.b === 'Cool' ? 'run' : ''} /><b className="mono">{x.n}</b></div>)}</div>
          <p className="hint" style={{ marginTop: 8 }}>{langs.map(x => x.v + ' ' + x.n).join(', ')}. {lost.length} closed, of which {lost.filter(l => Number(l.prob || 0) === 0).length} were never buyers (job seekers, shoppers, sellers). Real buyer leads: {buyers}.</p>
        </div>
      </div>
      <div className="sd-card">
        <h3>Team today</h3>
        {teamRows.length ? <div className="sd-tbl" style={{ marginTop: 8 }}>{teamRows.map(r => <div key={r.email}><span className="sd-row" style={{ gap: 10, flexWrap: 'nowrap' }}><span className="sd-av" style={{ width: 34, height: 34, borderRadius: 10, fontSize: 12, background: 'hsl(' + hue(r.email) + ' 55% 45%)' }}>{r.name.split(' ').map((x: string) => x[0]).join('').slice(0, 2).toUpperCase()}</span><span><b>{r.name}</b><br /><span className="hint">{r.leads} leads, {r.sent} messages sent, {r.won} won{r.last ? ', last active ' + ago(r.last) : ''}</span></span></span><b className="mono">{r.today} today</b></div>)}</div>
          : <p className="hint">Activity shows here once your salespeople are added and start working leads.</p>}
      </div>
      <MaterialResults L={L} />
      <div className="sd-card">
        <h3>The engine</h3>
        <div className="sd-tbl" style={{ marginTop: 8 }}>
          <div><span>Chat scans (10:17 am and 6:17 pm India time)</span><span className={'sd-chip ' + (scanAge < 14 ? 'ok' : 'warn')}>{meta.lastScanAt ? 'Last ' + ago(meta.lastScanAt) + ', ' + (meta.scans || 1) + ' so far' : 'First run due'}</span></div>
          <div><span>Made for leads (pictures, PDFs, videos, pages)<br /><span className="hint">The cloud maker runs every 2 hours; team requests go first</span></span><b className="mono">{pages}</b></div>
          <div><span>Requests from the team, open</span><b className="mono">{L.reduce((a, l) => a + (Array.isArray(l.asks) ? l.asks.filter((x: any) => x.status === 'open').length : 0), 0)}</b></div>
          <div><span>Waiting to be made</span><b className="mono">{L.reduce((a, l) => a + (Array.isArray(l.needs) ? l.needs.length : 0), 0)}</b></div>
          <div><span>US Google checks saved</span><b className="mono">{checks}</b></div>
          {bud && <div><span>Google checks allowed today<br /><span className="hint">{bud.known ? bud.left.toLocaleString() + ' searches left this month, ' + bud.daysLeft + ' days to go. ' + bud.reserve.toLocaleString() + ' always kept for the SEO Season product, ' + bud.tasksNeed.toLocaleString() + ' held for the product and scheduled tasks at twice their real pace; the rest is spread over the days left.' : 'Plan not readable right now: a safe 10 a day.'}</span></span><b className="mono">{bud.used} of {bud.cap}</b></div>}
          <div><span>Chats checked by the team</span><b className="mono">{L.filter(l => l.check).length}</b></div>
        </div>
        {meta.scanNote && <p className="hint" style={{ marginTop: 8 }}>{meta.scanNote}</p>}
      </div>
    </div>
  );
}

function TeamRow({ t, n, say, reload }: any) {
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [on, setOn] = useState(t.onDesk !== false);
  const flip = async () => {
    const next = !on; setOn(next);
    try { await api('desk_team_toggle', { email: t.email, on: next }); say(next ? t.name + ' is on the desk. Make them a sign-in code.' : t.name + ' is off the desk.'); reload && reload(); }
    catch (e: any) { setOn(!next); say(e.message); }
  };
  const make = async () => { setBusy(true); try { const j = await api('desk_issue_code', { email: t.email }); setCode(j.code); } catch (e: any) { say(e.message); } setBusy(false); };
  const msg = 'Hi ' + (t.name || '').split(' ')[0] + ', open https://seoseason.com/sales-desk on your phone, type ' + t.email + ', tap Next and enter this code: ' + code + ' (works for 24 hours).';
  return (
    <div className="sd-box" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      <div className="sd-row" style={{ flexWrap: 'nowrap' }}>
        {t.photo ? <img src={t.photo} alt="" style={{ width: 40, height: 40, borderRadius: 12, objectFit: 'cover', flex: 'none' }} />
          : <div className="sd-av" style={{ width: 40, height: 40, borderRadius: 12, fontSize: 14, background: 'hsl(' + hue(t.email) + ' 55% 45%)' }}>{String(t.name || '?').split(' ').map((x: string) => x[0]).join('').slice(0, 2).toUpperCase()}</div>}
        <div style={{ flex: 1, minWidth: 0 }}><b>{t.name}</b><div className="hint" style={{ wordBreak: 'break-all' }}>{[t.role, t.email].filter(Boolean).join(' \u00B7 ')}</div></div>
        {on && <span className="sd-chip run">{n} leads</span>}
        <button className={'sd-switch' + (on ? ' on' : '')} role="switch" aria-checked={on} aria-label={'On the desk: ' + t.name} onClick={flip}><i /></button>
      </div>
      {!on ? null : code ? (<>
        <div className="sd-row"><b className="mono" style={{ fontSize: 26, letterSpacing: 6 }}>{code}</b><span className="hint">Sign-in code, works once, for 24 hours</span></div>
        <div className="sd-quick"><a className="small wa" href={'https://wa.me/?text=' + encodeURIComponent(msg)} target="_blank" rel="noopener noreferrer" style={{ padding: '7px 11px', borderRadius: 10, textDecoration: 'none', fontWeight: 700, fontSize: 13 }}>Send on WhatsApp</a><button className="small" onClick={() => copy(msg, say)}>Copy message</button></div>
      </>) : <button className="small" onClick={make} disabled={busy} style={{ alignSelf: 'flex-start' }}>{busy ? 'Making...' : 'Make a sign-in code'}</button>}
    </div>
  );
}

/* ── Team (Manav) or Progress (salesperson) ── */
/* ── The owner's activity log: which salesperson did what, and when ── */
const ACT_LBL: Record<string, string> = { wa: 'WhatsApp', call: 'Calls', interp: 'Spanish interpreter', sent: 'Sent material', stage: 'Stage changes', note: 'Notes', follow: 'Follow-ups set', owner: 'Assigned', ask: 'Requests', check: 'Chat checks', add: 'Leads added', edit: 'Edits', undo: 'Undo', open: 'Leads opened', copy: 'Copied', download: 'Downloads', signin: 'Opened the desk', update: 'Other' };
const ACT_GROUPS: [string, string, string[]][] = [['all', 'All', []], ['talk', 'Replies and calls', ['wa', 'call', 'interp']], ['sent', 'Sent', ['sent']], ['stage', 'Stages', ['stage', 'owner', 'follow', 'undo']], ['note', 'Notes', ['note', 'edit']], ['ask', 'Requests and checks', ['ask', 'check', 'add']], ['open', 'Opened', ['open', 'signin', 'copy', 'download']]];
function istDayStr(off = 0) { const d = new Date(Date.now() + 330 * 60e3 - off * 864e5); return d.toISOString().slice(0, 10); }
function ActivityLog({ leads, team, me, onOpen, onGo }: any) {
  const [files, setFiles] = useState<any[] | null>(null);
  useEffect(() => { api('desk_files').then(j => setFiles(j.files || [])).catch(() => setFiles([])); }, []);
  /* a download row finds its file: by the address recorded since 28 Dec 2026, or for older rows by the file name */
  const fileOf = (x: any) => { if (x.kind !== 'download' || !files) return null; const u = String(x.url || '').replace(/\?.*$/, '');
    const nm = String(x.what || '').replace(/^Downloaded /, '').trim();
    return files.find(f => u && f.url === u) || files.find(f => f.file === nm) || null; };
  const [day, setDay] = useState(istDayStr(0));
  const [who, setWho] = useState('all');
  const [grp, setGrp] = useState('all');
  const [people, setPeople] = useState<any[] | null>(null);
  const [err, setErr] = useState('');
  const [more, setMore] = useState(60);
  useEffect(() => { let live = true; setPeople(null); setErr(''); api('desk_activity', { day: day.replace(/-/g, '') }).then(j => { if (live) setPeople(j.people || []); }).catch(e => { if (live) setErr(e.message); }); return () => { live = false; }; }, [day]);
  const nameFor = (em: string) => { if (me && em === me.email) return 'You'; const t = (team || []).find((x: any) => x.email === em); return t?.name || em.split('@')[0]; };
  const leadName = (id: string) => { const l = (leads as Lead[]).find(x => x.id === id); return l ? nameOf(l) : id ? '…' + id.slice(-4) : ''; };
  const tm = (iso: string) => new Date(iso).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const all = (people || []).flatMap((p: any) => (p.items || []).map((it: any) => ({ ...it, email: p.email })));
  const kinds = ACT_GROUPS.find(g => g[0] === grp)?.[2] || [];
  const rows = all.filter((x: any) => (who === 'all' || x.email === who) && (!kinds.length || kinds.includes(x.kind))).sort((a: any, b: any) => b.at.localeCompare(a.at));
  const summary = (people || []).map((p: any) => {
    const it: any[] = p.items || []; const c = (ks: string[]) => it.filter(x => ks.includes(x.kind)).length;
    const times = it.map(x => x.at).sort();
    return { email: p.email, first: times[0], last: times[times.length - 1], leads: new Set(it.filter(x => x.lead).map(x => x.lead)).size, wa: c(['wa', 'call', 'interp']), sent: c(['sent']), stage: c(['stage']), notes: c(['note']), asks: c(['ask', 'check']) };
  }).sort((a: any, b: any) => (b.wa + b.sent + b.stage) - (a.wa + a.sent + a.stage));
  const csv = () => {
    const q = (v: any) => '"' + String(v ?? '').replace(/"/g, '""') + '"';
    const body = ['Time,Person,Email,Action,Lead,Phone,Details', ...rows.slice().reverse().map((x: any) => [new Date(x.at).toLocaleString(), nameFor(x.email), x.email, ACT_LBL[x.kind] || x.kind, leadName(x.lead), x.lead, x.what].map(q).join(','))].join('\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([body], { type: 'text/csv' })); a.download = 'sales-desk-activity-' + day + '.csv'; a.click();
  };
  return (
    <div className="sd-card sd-actlog">
      <div className="sd-row"><h3 style={{ flex: 1 }}>Who did what</h3>{rows.length > 0 && <button className="small ghost" onClick={csv}><Ico n="down" s={16} /> CSV</button>}</div>
      <div className="sd-grid2">
        <label><span className="sd-lbl">Day</span><input type="date" value={day} max={istDayStr(0)} onChange={e => e.target.value && setDay(e.target.value)} /></label>
        <label><span className="sd-lbl">Person</span><select value={who} onChange={e => setWho(e.target.value)}><option value="all">Everyone</option>{(people || []).map((p: any) => <option key={p.email} value={p.email}>{nameFor(p.email)}</option>)}</select></label>
      </div>
      <div className="sd-row" style={{ gap: 6, flexWrap: 'wrap' }}><button className={'small' + (day === istDayStr(0) ? '' : ' ghost')} onClick={() => setDay(istDayStr(0))}>Today</button><button className={'small' + (day === istDayStr(1) ? '' : ' ghost')} onClick={() => setDay(istDayStr(1))}>Yesterday</button></div>
      {err && <p className="sd-wait">{err}</p>}
      {!people && !err && <div className="sd-empty"><span className="sd-spin" /></div>}
      {people && people.length === 0 && <p className="hint">Nobody used the desk on this day yet. Actions are recorded from 16 Dec 2026.</p>}
      {summary.length > 0 && <div className="sd-actsum">{summary.map((p: any) => (
        <button key={p.email} className={'sd-actp' + (who === p.email ? ' on' : '')} onClick={() => setWho(who === p.email ? 'all' : p.email)}>
          <div className="sd-row"><b>{nameFor(p.email)}</b><span className="hint">{p.first ? tm(p.first) + ' to ' + tm(p.last) : ''}</span></div>
          <div className="sd-actn"><span><b className="mono">{p.leads}</b>leads touched</span><span><b className="mono">{p.wa}</b>WhatsApp and calls</span><span><b className="mono">{p.sent}</b>sent</span><span><b className="mono">{p.stage}</b>stages</span><span><b className="mono">{p.notes}</b>notes</span><span><b className="mono">{p.asks}</b>requests and checks</span></div>
        </button>))}</div>}
      {people && people.length > 0 && <>
        <div className="sd-seg sd-actg">{ACT_GROUPS.map(g => <button key={g[0]} className={grp === g[0] ? 'on' : ''} onClick={() => setGrp(g[0])}>{g[1]}</button>)}</div>
        <ul className="sd-actfeed">{rows.slice(0, more).map((x: any, k: number) => <li key={k}>
          <span className="t mono">{tm(x.at)}</span>
          <span className="w"><b>{nameFor(x.email)}</b> {x.what}{x.lead && <> {'\u00B7'} <button className="lk" onClick={() => onOpen(x.lead)}>{leadName(x.lead)}</button></>}
            {(() => { const f = fileOf(x); const src = x.src || f?.src || ''; const u = x.url || f?.url || '';
              return (u || src || (f && f.deleted)) ? <span className="sd-actfile">{u && <a className="small" href={u} target="_blank" rel="noopener">Open the file</a>}
                {src && !src.startsWith('lead:') && <button className="small ghost" onClick={() => onGo(src)}>Go to {f?.label || (src.startsWith('fiverr:') ? 'the Fiverr buyer' : 'the work video')}</button>}
                {f?.deleted && <span className="hint"> {f.label}, deleted: restore it under Every file, Recycle bin</span>}</span> : null; })()}</span>
        </li>)}</ul>
        {rows.length > more && <button className="ghost" onClick={() => setMore(more + 100)}>Show more ({rows.length - more})</button>}
        {rows.length === 0 && <p className="hint">Nothing of this kind on this day.</p>}
        <p className="hint">Opening WhatsApp is recorded when the person taps it on the desk; what they then type in WhatsApp shows up in the chat scan. Times are in your phone's time.</p>
      </>}
    </div>
  );
}
/* ── Every file made on the desk, for the owner (Manav, 28 Dec 2026: "find the problem ... how I am going to get that in a
   single click ... if someone deleted, than to recover"). Search by title, file name, client or buyer; open the file, download
   it, or go to the card it was made for. Deleted Fiverr buyers and work videos wait in the recycle bin, with their files. ── */
function AllFiles({ say, onGo }: any) {
  const [files, setFiles] = useState<any[] | null>(null);
  const [trash, setTrash] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [more, setMore] = useState(25);
  const [bin, setBin] = useState(false);
  const load = () => { api('desk_files').then(j => setFiles(j.files || [])).catch((e: any) => { setFiles([]); say(e.message); }); api('desk_trash').then(j => setTrash(j.items || [])).catch(() => {}); };
  useEffect(load, []);
  const restore = async (key: string) => { try { const j = await api('desk_restore', { key }); say('Restored'); load(); if (j.restored) onGo((j.restored.kind === 'fiverr' ? 'fiverr:' : 'wv:') + j.restored.id); } catch (e: any) { say(e.message); } };
  const qq = q.toLowerCase().trim();
  const rows = (files || []).filter(f => !qq || [f.title, f.file, f.label, f.name].some(v => String(v || '').toLowerCase().includes(qq)));
  const kb = (n: number) => n > 1e6 ? (n / 1e6).toFixed(1) + ' MB' : Math.round(n / 1e3) + ' KB';
  return (
    <div className="sd-card">
      <div className="sd-row"><h3 style={{ flex: 1 }}>Every file</h3><span className="hint">{files ? files.length + ' files' : ''}</span></div>
      <p className="hint">Every picture, PDF and video made on the desk, newest first, with where it was made. Nothing is lost when a card is deleted.</p>
      <div className="sd-search"><span className="ico"><Ico n="search" s={18} /></span><input type="search" value={q} onChange={e => { setQ(e.target.value); setMore(25); }} placeholder="Find a file: title, file name, client or buyer" /></div>
      {!files ? <div className="sd-empty"><span className="sd-spin" /></div> : !rows.length ? <p className="hint">No file matches "{q}".</p> : (
        <ul className="sd-files">{rows.slice(0, more).map(f => <li key={f.name}>
          <div className="m"><b>{f.title}</b><span className="hint">{[f.label, f.at ? new Date(f.at).toLocaleString([], { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }) : '', f.size ? kb(f.size) : '', f.file].filter(Boolean).join(' \u00B7 ')}{f.deleted ? ' \u00B7 in the recycle bin' : ''}</span></div>
          <div className="sd-quick">
            <a className="small acc" href={f.url} target="_blank" rel="noopener">Open</a>
            <button className="small" onClick={() => saveWhole({ u: f.url, t: f.title })}>Download</button>
            {f.src && !f.deleted && <button className="small ghost" onClick={() => onGo(f.src)}>Go to the card</button>}
            {f.deleted && f.trashKey && <button className="small ghost" onClick={() => restore(f.trashKey)}>Restore the card</button>}
          </div>
        </li>)}</ul>)}
      {rows.length > more && <button className="ghost" onClick={() => setMore(more + 50)}>Show more ({rows.length - more})</button>}
      <div className="sd-row" style={{ marginTop: 12 }}><b style={{ flex: 1 }}>Recycle bin ({trash.length})</b><button className="small" onClick={() => setBin(v => !v)}>{bin ? 'Hide' : 'Open'}</button></div>
      {bin && (trash.length === 0 ? <p className="hint">Nothing deleted. When a Fiverr buyer or a work video is deleted, it waits here with its files, for you only.</p> : (
        <ul className="sd-files">{trash.map(t => <li key={t.key}>
          <div className="m"><b>{t.kind === 'fiverr' ? 'Fiverr buyer' : 'Work video'}: {t.label || t.id}</b><span className="hint">Deleted {t.at ? new Date(t.at).toLocaleString([], { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }) : ''}{t.by ? ' by ' + t.by.split('@')[0] : ''}{' \u00B7 '}{(t.files || []).length} files</span></div>
          <div className="sd-quick">{(t.files || []).slice(0, 3).map((f: any, i: number) => <a key={i} className="small" href={f.url} target="_blank" rel="noopener">{String(f.title || 'File').slice(0, 30)}</a>)}<button className="small acc" onClick={() => restore(t.key)}>Restore</button></div>
        </li>)}</ul>))}
    </div>
  );
}
function Team({ leads, meta, me, team, staff, reload, say, onOpen, onGo }: any) {
  const rep = meta.report || null;
  const [v, setV] = useState({ name: '', email: '' });
  const [busy, setBusy] = useState(false);
  const counts = STAGES.map(s => ({ ...s, n: (leads as Lead[]).filter(l => (l.stage || 'new') === s.k).length }));
  const add = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true);
    try {
      const j = await api('desk_team_add', v);
      say(j.mailed === false ? 'Added. Now tap Make a sign-in code next to their name and send it to them on WhatsApp.' : 'Added. A welcome email went to ' + v.email.trim() + '. You can also make them a sign-in code here.');
      setV({ name: '', email: '' }); reload();
    } catch (er: any) { say(er.message); }
    setBusy(false);
  };
  const mineWon = (leads as Lead[]).filter(l => l.stage === 'won' && (me.owner || l.owner === me.email));
  return (<>
    <div><h1>{me.owner ? 'Dashboard' : 'Progress'}</h1><p className="hint">{me.owner ? 'Who works the leads, how the pipeline stands, and what the chat scans found' : 'How the pipeline stands and what the chat scans found'}</p></div>
    {me.owner && <LeaderReport r={meta.leaderReport} say={say} asks={meta.leaderAsks || []} reload={reload} />}
    {me.owner && <Dashboard leads={leads} meta={meta} team={team} />}
    {me.owner && <ActivityLog leads={leads} team={team} me={me} onOpen={onOpen} onGo={onGo} />}
    {me.owner && <AllFiles say={say} onGo={onGo} />}
    {!me.owner && <div className="sd-stats">{counts.filter(c => c.n).map(c => <div key={c.k} className="sd-stat"><b className="mono">{c.n}</b><span>{c.label}</span></div>)}{mineWon.length === 0 && <div className="sd-stat"><b className="mono">0</b><span>Won so far</span><small>The first payment is the target</small></div>}</div>}
    {rep && (
      <div className="sd-card">
        <div className="sd-row"><h3>What the chats show</h3><div className="sd-sp" /><span className="hint">{rep.at}</span></div>
        <div className="sd-stats" style={{ marginTop: 10 }}>{(rep.stats || []).map((s: any, k: number) => <div key={k} className="sd-stat"><b>{s[0]}</b><span>{s[1]}</span>{s[2] && <small>{s[2]}</small>}</div>)}</div>
        <div className="sd-grid2" style={{ marginTop: 12 }}>
          {rep.good?.length > 0 && <div className="sd-box"><div className="sd-lbl" style={{ color: 'var(--ok)' }}>Keep doing</div><ul className="sd-ol">{rep.good.map((x: string, k: number) => <li key={k}>{x}</li>)}</ul></div>}
          {rep.fix?.length > 0 && <div className="sd-box"><div className="sd-lbl" style={{ color: 'var(--bad)' }}>Fix this week</div><ul className="sd-ol">{rep.fix.map((x: string, k: number) => <li key={k}>{x}</li>)}</ul></div>}
        </div>
      </div>
    )}
    <div className="sd-card">
      <h3>How leads reach this desk</h3>
      <div className="sd-tbl" style={{ marginTop: 8 }}>
        <div><span><b>Chat scan</b> (Manav's laptop, Chrome)<br /><span className="hint">Reads every chat at 10:17 am and 6:17 pm India time and updates each lead</span></span><span className={'sd-chip ' + (meta.lastScanAt ? 'ok' : 'warn')}>{meta.lastScanAt ? ago(meta.lastScanAt) : 'First run due'}</span></div>
        <div><span><b>Check chat</b> (any phone, any time)<br /><span className="hint">Paste or share a chat: the lead updates in seconds</span></span><span className="sd-chip ok">Ready</span></div>
        <div><span><b>Live WhatsApp link</b><br /><span className="hint">Every message arrives here the moment it is sent, no laptop needed</span></span><span className="sd-chip">Not connected</span></div>
      </div>
      {meta.scanNote && <p className="hint" style={{ marginTop: 8 }}>{meta.scanNote}</p>}
    </div>
    {me.owner && (
      <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        <div className="sd-row"><h3 style={{ flex: 1 }}>Your team</h3><span className="hint">{staff.filter((x: any) => x.onDesk).length} of {staff.length} on the desk</span></div>
        <p className="hint">Everyone on your SEO Season staff list. Switch on the people who answer the ad leads, then make each a sign-in code.</p>
        {staff.length ? staff.map((t: any) => {
          const n = (leads as Lead[]).filter(l => l.owner === t.email && l.stage !== 'won' && l.stage !== 'lost').length;
          return <TeamRow key={t.email} t={t} n={n} say={say} reload={reload} />;
        }) : <p className="hint">No staff found. Add a salesperson below.</p>}
        <form onSubmit={add} className="sd-grid2" style={{ alignItems: 'end' }}>
          <input required value={v.name} onChange={e => setV({ ...v, name: e.target.value })} placeholder="Name" />
          <input required type="email" value={v.email} onChange={e => setV({ ...v, email: e.target.value })} placeholder="Their email" />
          <button className="acc" disabled={busy}>{busy ? 'Adding...' : 'Add to the team'}</button>
        </form>
        <p className="hint">To give a lead to someone, open the lead and pick the salesperson. Leads with nobody picked show for everyone.</p>
      </div>
    )}
    {mineWon.length > 0 && <div className="sd-card"><h3>Won</h3><div className="sd-list" style={{ marginTop: 8 }}>{mineWon.map(l => <button key={l.id} className="sd-li" onClick={() => onOpen(l.id)}><Av l={l} /><div className="m"><div className="n">{nameOf(l)}</div><div className="s">{l.biz}</div></div></button>)}</div></div>}
  </>);
}
