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
import { useAuth } from '@/contexts/AuthContext';
import { supabase } from '@/lib/supabase';
import * as C from './salesdesk/content';
import { CSS } from './salesdesk/styles';

type Lead = Record<string, any>;
type Tab = 'today' | 'leads' | 'check' | 'book' | 'team';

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
const nameOf = (l: Lead) => l.name || l.biz || (l.place ? l.place + ' lead' : 'Lead ' + last4(l.id));
const initials = (l: Lead) => {
  const n = (l.name || l.biz || '').replace(/[^A-Za-zÀ-ɏ ]/g, ' ').trim();
  if (!n) return last4(l.id).slice(-2);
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

function urgency(l: Lead): { score: number; why: string; tone: string } {
  const st = l.stage || 'new'; const now = Date.now();
  const p = (Number(l.prob) || 0) / 100;
  if (st === 'won' || st === 'lost') return { score: 0, why: st === 'won' ? 'Won. Look after the client.' : 'Closed.', tone: 'ok' };
  if (l.missedCall) return { score: 100 + p, why: 'They called and nobody answered. Call back now.', tone: 'bad' };
  if (l.waiting === 'us' && st !== 'new') return { score: 82 + Math.min(12, (now - Date.parse(l.lastLeadAt || l.updatedAt || l.createdAt)) / 36e5) + p, why: 'They wrote ' + (ago(l.lastLeadAt) || 'last') + ' and are waiting for you. Answer first.', tone: 'bad' };
  if (st === 'new') return { score: 88 + p, why: 'New lead. Reply within 5 minutes with one question.', tone: 'bad' };
  if (st === 'invoice') return { score: 86 + p, why: 'Invoice sent. Get it paid today.', tone: 'warn' };
  if (l.followAt && Date.parse(l.followAt) <= now) return { score: 70 + p, why: 'Follow-up ' + whenTxt(l.followAt) + '.', tone: 'warn' };
  if (st === 'call') return { score: 66 + p, why: 'A call is due.', tone: 'warn' };
  if (st === 'offer') return { score: 60 + p, why: 'Offer sent. Find out which doubt is holding them.', tone: 'run' };
  if (st === 'check') return { score: 58 + p, why: 'Their free check is due.', tone: 'run' };
  if (l.followAt) return { score: 12 + p, why: 'Next follow-up ' + whenTxt(l.followAt) + '.', tone: 'run' };
  return { score: 30 + p, why: 'Waiting for their reply.', tone: 'run' };
}

function bestMessage(l: Lead): { text: string; en: string; src: string } {
  const ck = l.check; const ai = l.ai;
  const ckNew = ck && (!ai || Date.parse(ck.at) >= Date.parse(ai.at));
  if (ckNew && ck.reply) return { text: ck.reply, en: ck.replyEn || '', src: 'From the chat check ' + ago(ck.at) };
  if (ai && ai.msg) return { text: ai.msg, en: ai.msgEn || '', src: 'From the chat scan ' + ago(ai.at) };
  if (l.stage === 'call') return { text: C.AFTER_CALL, en: '', src: 'After-call script' };
  return l.lang === 'ES' ? { text: C.ES_Q, en: C.EN_Q, src: 'Opening script' } : { text: C.EN_Q, en: '', src: 'Opening script' };
}

async function api(action: string, data: Record<string, any> = {}) {
  const r = await fetch('/api/control', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action, ...data }) });
  let j: any = {}; try { j = await r.json(); } catch { /* keep empty */ }
  if (!r.ok || j.error) throw new Error(j.error || 'Something went wrong (' + r.status + ')');
  return j;
}

function copy(text: string, say: (s: string) => void) {
  try { navigator.clipboard.writeText(text).then(() => say('Copied'), () => say('Copy failed: press and hold to copy')); }
  catch { say('Copy failed: press and hold to copy'); }
}

/* ── avatar ── */
function Av({ l, big }: { l: Lead; big?: boolean }) {
  const h = hue(String(l.id || ''));
  return <div className={'sd-av' + (big ? ' big' : '')} style={{ background: 'hsl(' + h + ' 55% 45%)' }} aria-hidden>{initials(l)}</div>;
}

function StageChip({ k }: { k: string }) {
  const s = STAGE[k] || STAGE.new;
  return <span className={'sd-chip ' + s.tone}>{s.label}</span>;
}

/* ════════════════════════════════════════════════════════════════ */
export default function SalesDesk() {
  const { user, authChecked, loading, isOwner, staffPermissions, accessChecked, signOut } = useAuth() as any;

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
    return () => { document.title = prev; if (meta) { if (hadMeta) meta.content = prevRobots || ''; else meta.remove(); } };
  }, []);

  const allowed = !!user && accessChecked && (isOwner || !!staffPermissions?.sales_desk);
  return (
    <div className="sd">
      <style>{CSS}</style>
      {(!authChecked || (loading && !user)) ? <div className="sd-login"><span className="sd-spin" /></div>
        : !user ? <SignIn />
        : !accessChecked ? <div className="sd-login"><span className="sd-spin" /></div>
        : !allowed ? <NoAccess email={user.email} signOut={signOut} />
        : <Desk email={(user.email || '').toLowerCase()} />}
    </div>
  );
}

function SignIn() {
  const [email, setEmail] = useState('');
  const [state, setState] = useState<'idle' | 'busy' | 'sent' | 'err'>('idle');
  const [err, setErr] = useState('');
  const send = async (e: React.FormEvent) => {
    e.preventDefault(); setState('busy'); setErr('');
    try { localStorage.setItem('sd_return', '1'); } catch { /* ignore */ }
    const { error } = await supabase.auth.signInWithOtp({ email: email.trim(), options: { shouldCreateUser: false, emailRedirectTo: window.location.origin + '/sales-desk' } });
    if (error) { setState('err'); setErr(/not allowed|signups|not found/i.test(error.message) ? 'This email is not on the team yet. Ask Manav to add you.' : error.message); }
    else setState('sent');
  };
  return (
    <div className="sd-login">
      <form className="sd-card" onSubmit={send}>
        <div className="sd-brand" style={{ color: 'var(--ink)', padding: 0 }}>Indi IT <span style={{ color: 'var(--acc)' }}>sales desk</span><small style={{ color: 'var(--muted)' }}>For the team that answers our ad leads on WhatsApp</small></div>
        {state === 'sent' ? (
          <div className="sd-why ok"><span>Check your email on this phone and tap the sign-in link. It opens the desk.</span></div>
        ) : (<>
          <label className="hint" htmlFor="sd-em">Your work email</label>
          <input id="sd-em" type="email" required autoComplete="email" inputMode="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="name@company.com" />
          <button className="acc" disabled={state === 'busy'}>{state === 'busy' ? 'Sending...' : 'Send me a sign-in link'}</button>
          {state === 'err' && <div className="sd-why bad"><span>{err}</span></div>}
          <p className="hint">No password needed. The link works once and signs you in on this device.</p>
        </>)}
      </form>
    </div>
  );
}

function NoAccess({ email, signOut }: { email: string; signOut: () => void }) {
  return (
    <div className="sd-login"><div className="sd-card">
      <h2>No access yet</h2>
      <p>{email} is signed in but is not on the sales team. Ask Manav to add this email in the sales desk.</p>
      <button onClick={() => signOut()}>Sign out</button>
    </div></div>
  );
}

/* ════════════════════════════════════════════════════════════════ */
function Desk({ email }: { email: string }) {
  const [tab, setTab] = useState<Tab>(() => { try { return (sessionStorage.getItem('sd_tab') as Tab) || 'today'; } catch { return 'today'; } });
  const [leads, setLeads] = useState<Lead[]>([]);
  const [meta, setMeta] = useState<any>({});
  const [me, setMe] = useState<{ email: string; owner: boolean }>({ email, owner: false });
  const [team, setTeam] = useState<{ name: string; email: string }[]>([]);
  const [state, setState] = useState<'load' | 'ok' | 'err'>('load');
  const [err, setErr] = useState('');
  const [toast, setToast] = useState('');
  const [open, setOpen] = useState<string | null>(null);
  const [checkFor, setCheckFor] = useState<string>('');
  const tRef = useRef<any>(null);

  useEffect(() => { try { localStorage.removeItem('sd_return'); } catch { /* ignore */ } }, []);
  const say = useCallback((s: string) => { setToast(s); clearTimeout(tRef.current); tRef.current = setTimeout(() => setToast(''), 2600); }, []);
  useEffect(() => { try { sessionStorage.setItem('sd_tab', tab); } catch { /* ignore */ } window.scrollTo(0, 0); }, [tab]);

  const load = useCallback(async (quiet?: boolean) => {
    try {
      const j = await api('desk_list');
      setLeads(j.leads || []); setMeta(j.meta || {}); setMe(j.me || { email, owner: false }); setTeam(j.team || []);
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
    try { const j = await api('desk_save', { id, patch }); putLead(j.lead); if (msg) say(msg); return j.lead; }
    catch (e: any) { say(e.message); return null; }
  }, [putLead, say]);

  const mine = useCallback((l: Lead) => me.owner || !l.owner || l.owner === me.email, [me]);
  const active = useMemo(() => leads.filter(l => l.stage !== 'won' && l.stage !== 'lost'), [leads]);
  const queue = useMemo(() => active.filter(mine).map(l => ({ l, u: urgency(l) })).filter(x => x.u.score >= 40).sort((a, b) => b.u.score - a.u.score), [active, mine]);

  const scanState = meta.lastScanAt ? (Date.now() - Date.parse(meta.lastScanAt) < 14 * 36e5 ? 'on' : 'mid') : 'off';
  const tabs: { k: Tab; label: string; ico: string; cnt?: number; alert?: boolean }[] = [
    { k: 'today', label: 'Today', ico: '☀', cnt: queue.length, alert: queue.some(x => x.u.tone === 'bad') },
    { k: 'leads', label: 'Leads', ico: '☎', cnt: active.length },
    { k: 'check', label: 'Check chat', ico: '✔' },
    { k: 'book', label: 'Playbook', ico: '☰' },
    { k: 'team', label: me.owner ? 'Team' : 'Progress', ico: '⚑' },
  ];
  const openLead = leads.find(l => l.id === open) || null;
  const goCheck = (id: string) => { setCheckFor(id); setOpen(null); setTab('check'); };

  return (
    <div className="sd-shell">
      <aside className="sd-rail">
        <div className="sd-brand">Indi IT <span>sales desk</span><small>Ad leads on WhatsApp</small></div>
        <nav className="sd-nav">
          {tabs.map(t => <button key={t.k} className={tab === t.k ? 'on' : ''} onClick={() => setTab(t.k)}><span className="ico">{t.ico}</span>{t.label}{t.cnt ? <span className={'cnt' + (t.alert ? ' alert' : '')}>{t.cnt}</span> : null}</button>)}
        </nav>
        <div className="sd-railfoot">
          <div><span className={'sd-dot ' + scanState} />Chats read {meta.lastScanAt ? ago(meta.lastScanAt) : 'not yet'}</div>
          <div style={{ wordBreak: 'break-all' }}>{me.email}</div>
        </div>
      </aside>
      <main className="sd-main">
        <div className="sd-top">
          <div className="t">Indi IT <span>sales desk</span></div>
          <div className="meta"><span className={'sd-dot ' + scanState} />{meta.lastScanAt ? 'Read ' + ago(meta.lastScanAt) : 'Not read yet'}</div>
        </div>
        <div className="sd-wrap">
          {state === 'load' && <div className="sd-empty"><span className="sd-spin" /></div>}
          {state === 'err' && <div className="sd-card"><h3>Could not load the desk</h3><p className="hint" style={{ margin: '6px 0 10px' }}>{err}</p><button onClick={() => load()}>Try again</button></div>}
          {state === 'ok' && tab === 'today' && <Today queue={queue} all={active} meta={meta} me={me} team={team} save={save} say={say} onCheck={goCheck} onOpen={setOpen} />}
          {state === 'ok' && tab === 'leads' && <Leads leads={leads} me={me} onOpen={setOpen} onAdded={(l) => { putLead(l); setOpen(l.id); }} say={say} />}
          {state === 'ok' && tab === 'check' && <Check leads={leads} preset={checkFor} onDone={(l) => { if (l) putLead(l); }} say={say} onOpen={(id) => setOpen(id)} />}
          {state === 'ok' && tab === 'book' && <Playbook meta={meta} say={say} />}
          {state === 'ok' && tab === 'team' && <Team leads={leads} meta={meta} me={me} team={team} reload={() => load(true)} say={say} onOpen={setOpen} />}
        </div>
      </main>
      <nav className="sd-tabs" aria-label="Sections">
        {tabs.map(t => <button key={t.k} className={tab === t.k ? 'on' : ''} onClick={() => setTab(t.k)} aria-current={tab === t.k ? 'page' : undefined}><span className="ico">{t.ico}</span>{t.label}{t.k === 'today' && t.cnt ? <span className="badge">{t.cnt}</span> : null}</button>)}
      </nav>
      {openLead && (
        <div className="sd-sheet" onClick={(e) => { if (e.target === e.currentTarget) setOpen(null); }}>
          <div className="in" role="dialog" aria-label={nameOf(openLead)}>
            <div className="x"><button className="small" onClick={() => setOpen(null)}>{'←'} Back</button></div>
            <LeadCard l={openLead} me={me} team={team} save={save} say={say} onCheck={goCheck} />
          </div>
        </div>
      )}
      {toast && <div className="sd-toast" role="status">{toast}</div>}
    </div>
  );
}

/* ── Today: one lead at a time, in the order to work them ── */
function Today({ queue, all, meta, me, team, save, say, onCheck, onOpen }: any) {
  const [i, setI] = useState(0);
  const [doneIds, setDoneIds] = useState<string[]>([]);
  const list = queue as { l: Lead; u: any }[];
  const idx = Math.min(i, Math.max(0, list.length - 1));
  const cur = list[idx];
  const later = (all as Lead[]).length - list.length;
  const next = () => setI(x => Math.min(x + 1, list.length - 1));
  const markSent = async (l: Lead) => {
    setDoneIds(d => d.includes(l.id) ? d : [...d, l.id]);
    const follow = new Date(Date.now() + (l.stage === 'new' ? 4 : 24) * 36e5).toISOString();
    await save(l.id, { sentAt: true, followAt: follow }, 'Saved. Follow-up set ' + whenTxt(follow));
    next();
  };
  return (<>
    <div className="sd-row">
      <div><h1>Today</h1><p className="hint">{list.length ? list.length + ' leads need you now, most urgent first' : 'Nobody is waiting on you right now'}{later > 0 ? '. ' + later + ' more are waiting on the client.' : ''}</p></div>
    </div>
    {meta.ownerNote && <div className="sd-why run"><span>{meta.ownerNote}</span></div>}
    {!list.length ? (
      <div className="sd-card sd-empty"><b>All clear</b>New messages and due follow-ups appear here. Use Check chat after any new message.</div>
    ) : (<>
      <div className="sd-strip" role="list">
        {list.map((x, k) => <button key={x.l.id} role="listitem" className={'sd-qchip' + (k === idx ? ' on' : '') + (doneIds.includes(x.l.id) ? ' done' : '')} onClick={() => setI(k)}><Av l={x.l} /><span>{nameOf(x.l)}</span><i className={x.u.tone} /></button>)}
      </div>
      {cur && <div className="sd-card"><LeadCard key={cur.l.id} l={cur.l} me={me} team={team} save={save} say={say} onCheck={onCheck} onSent={() => markSent(cur.l)} pos={(idx + 1) + ' of ' + list.length} /></div>}
      <div className="sd-nav2">
        <button onClick={() => setI(x => Math.max(0, x - 1))} disabled={idx === 0}>{'←'} Previous</button>
        <button onClick={next} disabled={idx >= list.length - 1}>Next {'→'}</button>
      </div>
    </>)}
  </>);
}

/* ── the lead card: the same on Today and in the lead sheet ── */
function LeadCard({ l, me, team, save, say, onCheck, onSent, pos }: any) {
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
      <div className="sd-lhead">
        <Av l={l} big />
        <div style={{ flex: 1, minWidth: 0 }}>
          <div className="nm">{nameOf(l)}</div>
          <div className="sub">{[l.biz && l.biz !== l.name ? l.biz : '', (l.name || l.biz) ? l.place : ''].filter(Boolean).join(' · ') || 'Business not known yet'}</div>
          <div className="sd-row" style={{ marginTop: 8, gap: 6 }}>
            <span className="sd-tag mono">{'…' + last4(l.id)}</span><StageChip k={l.stage || 'new'} />
            {l.lang === 'ES' && <span className="sd-chip acc">Spanish</span>}
            {pos && <span className="hint">{pos}</span>}
          </div>
        </div>
        {l.prob !== undefined && l.prob !== null && <div className={'sd-ring ' + b} title="Chance to close"><span className="mono">{l.prob}</span><small>{b}</small></div>}
      </div>

      <div className={'sd-why ' + u.tone}><span>{u.why}</span></div>

      <div>
        <div className="sd-lbl">Send this now <span className="hint" style={{ textTransform: 'none', letterSpacing: 0, fontWeight: 500 }}>{m.src}</span></div>
        <div className="sd-msgbox"><div className="sd-msg">{showEn && m.en ? m.en : m.text}</div></div>
        {m.en && <button className="small ghost" style={{ marginTop: 6 }} onClick={() => setShowEn(v => !v)}>{showEn ? 'Show the Spanish to send' : 'What it means in English'}</button>}
      </div>
      <div className="sd-acts">
        <a className="wa" role="button" href={waLink(l.id, m.text)} target="_blank" rel="noopener noreferrer" style={{ textAlign: 'center', textDecoration: 'none', padding: '12px 14px', borderRadius: 12, font: '700 15px var(--body)' }}>Open in WhatsApp</a>
        <button onClick={() => copy(m.text, say)}>Copy message</button>
        <button className="acc" onClick={sent}>I sent it {'✓'}</button>
        <button onClick={() => onCheck(l.id)}>New reply? Check chat</button>
      </div>
      <p className="hint">Open in WhatsApp opens this chat with the message typed in. Read their last message first, then press send.</p>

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

      {docs.length > 0 && (
        <div>
          <div className="sd-lbl">Ready to send to this client</div>
          <div className="sd-list">
            {docs.map((d: any, k: number) => (
              <div key={k} className="sd-box">
                <b>{d.title}</b><p className="hint" style={{ margin: '3px 0 8px' }}>{d.when}</p>
                <div className="sd-quick">
                  {d.url && /^https:\/\//.test(d.url) && <a className="small" href={d.url} target="_blank" rel="noopener noreferrer" style={{ padding: '7px 11px', border: '1px solid var(--line)', borderRadius: 10, textDecoration: 'none', color: 'var(--ink)', fontWeight: 600, fontSize: 13 }}>Open</a>}
                  {d.url && <button className="small" onClick={() => copy(d.url, say)}>Copy link</button>}
                  {d.url && <a className="small wa" href={waLink(l.id, (d.msg ? d.msg + ' ' : '') + d.url)} target="_blank" rel="noopener noreferrer" style={{ padding: '7px 11px', borderRadius: 10, textDecoration: 'none', fontWeight: 700, fontSize: 13 }}>Send on WhatsApp</a>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {l.ai?.research?.length > 0 && (
        <div className="sd-box"><div className="sd-lbl">Research on their business</div><ul className="sd-ol">{l.ai.research.map((r: string, k: number) => <li key={k}>{r}</li>)}</ul></div>
      )}

      <div className="sd-grid2">
        <div>
          <div className="sd-lbl">Stage</div>
          <select value={l.stage || 'new'} onChange={e => save(l.id, { stage: e.target.value }, 'Stage saved')}>{STAGES.map(s => <option key={s.k} value={s.k}>{s.label}</option>)}</select>
        </div>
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
    </div>
  );
}

/* ── Leads: search and filters ── */
function Leads({ leads, me, onOpen, onAdded, say }: any) {
  const [q, setQ] = useState('');
  const [f, setF] = useState('active');
  const [adding, setAdding] = useState(false);
  const norm = (s: any) => String(s || '').toLowerCase();
  const list = useMemo(() => {
    const qq = norm(q).trim(); const qd = qq.replace(/\D/g, '');
    return (leads as Lead[]).filter(l => {
      if (f === 'active' && (l.stage === 'won' || l.stage === 'lost')) return false;
      if (f === 'mine' && l.owner !== me.email) return false;
      if (!['active', 'mine', 'all'].includes(f) && (l.stage || 'new') !== f) return false;
      if (!qq) return true;
      if (qd.length >= 3 && String(l.id).includes(qd)) return true;
      return [l.name, l.biz, l.place, l.niche, l.site, ...(l.notes || []).map((n: any) => n.text)].some(x => norm(x).includes(qq));
    }).map(l => ({ l, u: urgency(l) })).sort((a, b) => b.u.score - a.u.score);
  }, [leads, q, f, me]);
  const count = (k: string) => (leads as Lead[]).filter(l => (l.stage || 'new') === k).length;
  return (<>
    <div className="sd-row"><div><h1>Leads</h1><p className="hint">Search by name, business, city or the last digits of the number</p></div><div className="sd-sp" /><button className="small acc" onClick={() => setAdding(v => !v)}>{adding ? 'Cancel' : '+ Add lead'}</button></div>
    {adding && <AddLead onAdded={(l: Lead) => { setAdding(false); onAdded(l); }} say={say} />}
    <div className="sd-search"><span className="ico">{'⌕'}</span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="e.g. Andy, cabinets, Houston, 8668" aria-label="Search leads" /></div>
    <div className="sd-pills">
      {[['active', 'Active'], ['mine', 'Mine'], ...STAGES.map(s => [s.k, s.label]), ['all', 'All']].map(([k, label]) => (
        <button key={k} className={'sd-pill' + (f === k ? ' on' : '')} onClick={() => setF(k)}>{label}{STAGE[k] ? <b>{count(k)}</b> : null}</button>
      ))}
    </div>
    <div className="sd-list">
      {list.map(({ l, u }) => (
        <button key={l.id} className="sd-li" onClick={() => onOpen(l.id)}>
          <Av l={l} />
          <div className="m">
            <div className="n"><span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{nameOf(l)}</span><span className="sd-tag mono">{'…' + last4(l.id)}</span></div>
            <div className="s">{[STAGE[l.stage || 'new']?.label, l.biz && l.biz !== l.name ? l.biz : ((l.name || l.biz) ? l.place : ''), l.followAt ? 'follow-up ' + whenTxt(l.followAt) : ''].filter(Boolean).join(' · ')}</div>
          </div>
          <div className="r">
            {l.prob !== undefined && l.prob !== null && <span className="p mono">{l.prob}%</span>}
            <span className={'sd-dot ' + (u.tone === 'bad' ? 'off' : u.tone === 'warn' ? 'mid' : u.tone === 'ok' ? 'on' : '')} style={{ margin: 0 }} />
          </div>
        </button>
      ))}
      {!list.length && <div className="sd-empty"><b>No lead found</b>Try fewer letters, or the last 4 digits of the number.</div>}
    </div>
  </>);
}

function AddLead({ onAdded, say }: any) {
  const [v, setV] = useState({ name: '', phone: '', biz: '', lang: 'EN', note: '' });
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
    <div><h1>Check a chat</h1><p className="hint">After any new message: copy the chat (or export it) and get the exact reply, the stage and the chance to close. It is saved to the lead.</p></div>
    <div className="sd-card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <label className="sd-lbl" htmlFor="sd-who">Which lead</label>
      <select id="sd-who" value={id} onChange={e => setId(e.target.value)}>
        <option value="">Choose the lead (or leave it, I will try to match the number)</option>
        {sorted.map(l => <option key={l.id} value={l.id}>{nameOf(l)} {'…' + last4(l.id)}</option>)}
      </select>
      <label className="sd-lbl" htmlFor="sd-chat">The chat</label>
      <textarea id="sd-chat" value={chat} onChange={e => { setChat(e.target.value); if (e.target.value.length > 40) guess(e.target.value.slice(0, 4000)); }} placeholder={'Paste the messages here.\nIn WhatsApp: press and hold a message, select the messages, then Copy. Or use the chat menu, Export chat, without media, and pick the file below.'} rows={8} />
      <div className="sd-row">
        <label className="small" style={{ border: '1px solid var(--line)', borderRadius: 10, padding: '7px 11px', cursor: 'pointer', fontWeight: 600, fontSize: 13, background: 'var(--raise)' }}>
          Pick an exported chat file<input type="file" accept=".txt,.zip,text/plain,application/zip" style={{ display: 'none' }} onChange={e => onFile(e.target.files?.[0])} />
        </label>
        <div className="sd-sp" />
        {chat && <button className="small ghost" onClick={() => { setChat(''); setRes(null); }}>Clear</button>}
      </div>
      <button className="acc" disabled={busy || chat.trim().length < 20} onClick={run}>{busy ? 'Reading the chat...' : 'Check this chat'}</button>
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
          <div className={'sd-ring ' + (r.band || band(r.prob))}><span className="mono">{r.prob}</span><small>{r.band || band(r.prob)}</small></div>
        </div>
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
function Playbook({ meta, say }: any) {
  const [s, setS] = useState('scn');
  const secs: [string, string][] = [['scn', 'What they say'], ['method', 'Method'], ['think', 'How to think'], ['calls', 'Calls'], ['follow', 'Follow-ups'], ['score', 'Close chance'], ['drill', 'Practice'], ['res', 'Resources']];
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
    {s === 'res' && <Resources extra={meta.res || []} say={say} />}
  </>);
}

function Scenarios({ extra, say }: any) {
  const [q, setQ] = useState(''); const [k, setK] = useState('all'); const [es, setEs] = useState(false);
  const all = useMemo(() => [...(extra as any[]).map(x => ({ ...x, fresh: true })), ...C.SCN], [extra]);
  const list = all.filter((x: any) => (k === 'all' || x.k === k) && (!q || (x.t + ' ' + x.mean + ' ' + x.do + ' ' + x.en).toLowerCase().includes(q.toLowerCase())));
  return (<>
    <div className="sd-search"><span className="ico">{'⌕'}</span><input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="What did they say? e.g. price, call me, Spanish" /></div>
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

function Resources({ extra, say }: any) {
  const items = [...(extra as any[]), ...C.RES];
  const groups = Array.from(new Set(items.map((r: any) => r.g)));
  return (<>{groups.map(g => (
    <div key={g} className="sd-card"><h3>{g}</h3><div className="sd-list" style={{ marginTop: 10 }}>
      {items.filter((r: any) => r.g === g).map((r: any, k: number) => (
        <div key={k} className="sd-box">
          <b>{r.t}</b><p className="hint" style={{ margin: '4px 0 8px' }}>{r.w}</p>
          {r.u && /^https:\/\//.test(r.u) ? <div className="sd-quick"><a href={r.u} target="_blank" rel="noopener noreferrer" className="small" style={{ padding: '7px 11px', border: '1px solid var(--line)', borderRadius: 10, textDecoration: 'none', color: 'var(--ink)', fontWeight: 600, fontSize: 13 }}>Open</a><button className="small" onClick={() => copy(r.u, say)}>Copy link</button></div> : <span className="hint">{r.u ? '' : 'File kept in WhatsApp'}</span>}
        </div>
      ))}
    </div></div>
  ))}</>);
}

/* ── Team (Manav) or Progress (salesperson) ── */
function Team({ leads, meta, me, team, reload, say, onOpen }: any) {
  const rep = meta.report || null;
  const [v, setV] = useState({ name: '', email: '' });
  const [busy, setBusy] = useState(false);
  const counts = STAGES.map(s => ({ ...s, n: (leads as Lead[]).filter(l => (l.stage || 'new') === s.k).length }));
  const add = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true);
    try {
      await api('desk_team_add', v);
      const { error } = await supabase.auth.signInWithOtp({ email: v.email.trim(), options: { shouldCreateUser: true, emailRedirectTo: window.location.origin + '/sales-desk' } });
      say(error ? 'Added. The email did not send: ' + error.message : 'Added. A sign-in link went to ' + v.email.trim());
      setV({ name: '', email: '' }); reload();
    } catch (er: any) { say(er.message); }
    setBusy(false);
  };
  const mineWon = (leads as Lead[]).filter(l => l.stage === 'won' && (me.owner || l.owner === me.email));
  return (<>
    <div><h1>{me.owner ? 'Team' : 'Progress'}</h1><p className="hint">{me.owner ? 'Who works the leads, how the pipeline stands, and what the chat scans found' : 'How the pipeline stands and what the chat scans found'}</p></div>
    <div className="sd-stats">{counts.filter(c => c.n).map(c => <div key={c.k} className="sd-stat"><b className="mono">{c.n}</b><span>{c.label}</span></div>)}{mineWon.length === 0 && <div className="sd-stat"><b className="mono">0</b><span>Won so far</span><small>The first payment is the target</small></div>}</div>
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
        <h3>Salespeople</h3>
        {team.length ? team.map((t: any) => {
          const n = (leads as Lead[]).filter(l => l.owner === t.email && l.stage !== 'won' && l.stage !== 'lost').length;
          return <div key={t.email} className="sd-row"><div className="sd-av" style={{ width: 36, height: 36, borderRadius: 11, fontSize: 13, background: 'hsl(' + hue(t.email) + ' 55% 45%)' }}>{String(t.name || '?').split(' ').map((x: string) => x[0]).join('').slice(0, 2).toUpperCase()}</div><div style={{ flex: 1, minWidth: 0 }}><b>{t.name}</b><div className="hint" style={{ wordBreak: 'break-all' }}>{t.email}</div></div><span className="sd-chip run">{n} leads</span></div>;
        }) : <p className="hint">Nobody added yet. Add each salesperson below: they get a sign-in link by email and open the desk on their phone.</p>}
        <form onSubmit={add} className="sd-grid2" style={{ alignItems: 'end' }}>
          <input required value={v.name} onChange={e => setV({ ...v, name: e.target.value })} placeholder="Name" />
          <input required type="email" value={v.email} onChange={e => setV({ ...v, email: e.target.value })} placeholder="Their email" />
          <button className="acc" disabled={busy}>{busy ? 'Adding...' : 'Add and send sign-in link'}</button>
        </form>
        <p className="hint">To give a lead to someone, open the lead and pick the salesperson. Leads with nobody picked show for everyone.</p>
      </div>
    )}
    {mineWon.length > 0 && <div className="sd-card"><h3>Won</h3><div className="sd-list" style={{ marginTop: 8 }}>{mineWon.map(l => <button key={l.id} className="sd-li" onClick={() => onOpen(l.id)}><Av l={l} /><div className="m"><div className="n">{nameOf(l)}</div><div className="s">{l.biz}</div></div></button>)}</div></div>}
  </>);
}
