"""The daily edition of the leadership report.

Manav, 27 Dec 2026: "We seem repetitive in our video and document as now they know how our system work, so no need to be
repetitive on that but use the time and resources to make always an updated video like, any pattern, leads oriented, client
stories and success stories. Leadership can be interested in many things, so keep updating the content, style of video making,
more advanced, designs, layouts, effects and it should look fresh", "portal work or something can be on demand creation as not
everytime is required but on demand", and "video and document can be more recent kind of look and feel and something what our
system now know about the type of business or some relevant independent research of the week from current AI release, research
and my system should actually do and include every day something new which makes our system more capable. More human oriented
moods, emotions, or anything or AI latest news or research or something Everytime new video created".

So every edition (edition.json, written by the morning session) carries, besides what moved and a client story:
- research: two or three pieces of AI and search news or research from the last three weeks, read by the session that morning,
  with the source and date on screen and what it means for US owners;
- upgrades: what is new in the system this week (from the repository's own history) and one thing the desk learns today,
  which publish writes into the desk's playbook as a new scenario, so the system really gains something every day;
- market: what the desk now knows about a kind of business, from its own Google Maps checks;
- voices: owners in their own words (exact quotes), for the human side;
- patterns, a spotlight piece, the pipeline and what is ahead.
The look (themes.py), the music mood and the narrator's voice rotate with every edition. System chapters (desk, alerts,
playbook, trust, process, Spanish, team, material wall, lead quality, all numbers) appear only when Manav asks for them on the
Dashboard, and they are built fresh in the day's look from the day's numbers.
"""
import ast, html as H, re
from datetime import datetime, timedelta, timezone
from look import T, LEAD, an, cnt
from themes import THEMES, css_vars
from common import ts, no_dash, chat_of
from facts import numbers_in

e = H.escape
TOPIC_NAME = {'desk': 'Lead desk walkthrough', 'alerts': "Alerts on the team's phones", 'playbook': 'How the team is trained', 'process': 'Our process, stage by stage',
              'trust': "How we earn a US owner's trust", 'spanish': 'Spanish-speaking leads', 'team': 'Team effort and capacity', 'wall': 'What we send to owners',
              'quality': 'Lead quality for the ads team', 'numbers': 'All numbers since the start'}
TOPICS = set(TOPIC_NAME)
FOOTAGE = {'desk': 'desk', 'playbook': 'book', 'alerts': 'bell'}
SEG_TYPES = ('moves', 'insight', 'market', 'story', 'voices', 'spotlight', 'research', 'upgrades', 'pipeline', 'ahead', 'custom', 'topic')
SCK = ('open', 'qualify', 'diagnose', 'price', 'trust', 'close', 'calls', 'follow', 'lang', 'other')
STAGE_LBL = {'new': 'New', 'talking': 'Talking', 'follow': 'Follow-up plan', 'check': 'Free check', 'call': 'Call', 'offer': 'Offer out', 'invoice': 'Invoice, ready to start', 'won': 'Won'}
KEY_OF = {'moves': 'e_moves', 'market': 'e_market', 'voices': 'e_voices', 'spotlight': 'e_spot', 'research': 'e_research', 'upgrades': 'e_upgrades', 'pipeline': 'e_pipe', 'ahead': 'e_ahead'}


def S(k, i):
    st = (T.get(k) or {}).get('starts') or [0]
    if i < len(st): return LEAD + st[i]
    return LEAD + st[-1] + 1.5 * (i - len(st) + 1)


def last(k): return len((T.get(k) or {}).get('starts') or [0]) - 1


def dur(k): return round(LEAD + T[k]['dur'] + 0.9, 2)


def strip(s): return re.sub(r'<[^>]+>', '', str(s or ''))


def kin(htm, at, step=0.07):
    """Kinetic headline: each word rises in turn; <em> stays intact."""
    out, i = [], 0
    for tok in re.findall(r'<[^>]+>|[^<\s]+|\s+', htm):
        if tok.startswith('<') or tok.isspace(): out.append(tok); continue
        out.append(f'<span style="display:inline-block;{an("wordup", at + i * step, .55)}">{tok}</span>'); i += 1
    return ''.join(out)


def ist(at):
    d = datetime.fromtimestamp(ts(at), timezone.utc) + timedelta(hours=5, minutes=30)
    return d.strftime('%d %b, %I:%M %p').lstrip('0').replace(' 0', ' ').replace('AM', 'am').replace('PM', 'pm')


def gap_txt(sec):
    m = round(sec / 60)
    if m < 60: return m, ' min'
    if sec < 172800: h = round(sec / 3600, 1); return (int(h) if h == int(h) else h), ' h'
    d = round(sec / 86400, 1); return (int(d) if d == int(d) else d), ' days'


def nice_date(d):
    try: return datetime.strptime(d, '%Y-%m-%d').strftime('%d %b %Y').lstrip('0')
    except Exception: return d


# ---------------------------------------------------------------- the plan

def keys_of(plan):
    """Scene keys in order (open and close frame every edition). Sets _key on each segment."""
    out = ['e_open']; ni = nc = 0
    for sg in plan['segments']:
        t = sg['type']
        if t == 'insight': ni += 1; sg['_key'] = f'e_ins{ni}'; out.append(sg['_key'])
        elif t == 'custom': nc += 1; sg['_key'] = f'e_custom{nc}'; out.append(sg['_key'])
        elif t == 'story': n = sg.get('n', 1); sg['_key'] = f'e_story{n}'; out += [f'e_story{n}', f'e_story{n}b']
        elif t == 'topic': sg['_key'] = f"e_topic_{sg.get('id')}"; out.append(sg['_key'])
        else: sg['_key'] = KEY_OF[t]; out.append(sg['_key'])
    out.append('e_close')
    return out


def auto_plan(F, stories, asks, editions):
    """A starting edition.json. The research items and the learned scenario must still be written by the session."""
    used = [i for ed in (editions or [])[-4:] for i in ed.get('insights', [])]
    fresh = [x['id'] for x in F['insights'] if x['id'] not in used] or [x['id'] for x in F['insights']]
    last_mk = [s.split(':', 1)[1] for ed in (editions or [])[-3:] for s in ed.get('segs', []) if s.startswith('market:')]
    mk = next((m['trade'] for m in F['markets'] if m['trade'] not in last_mk), None)
    last_spots = [ed.get('spot') for ed in (editions or [])[-6:]]
    sp = next((s for s in F['spots'] if s['url'] not in last_spots), None)
    segs = [{'type': 'moves'}] + ([{'type': 'insight', 'id': fresh[0]}] if fresh else [])
    if stories.get('stories'): segs.append({'type': 'story', 'n': 1})
    if mk: segs.append({'type': 'market', 'id': mk})
    segs.append({'type': 'research', 'items': [{'title': '', 'source': '', 'url': '', 'date': '', 'finding': '', 'soWhat': ''}]})
    if sp: segs.append({'type': 'spotlight', 'doc': sp['url']})
    segs.append({'type': 'upgrades', 'items': [{'ref': u['hash'], 'text': ''} for u in F.get('upgrades', [])[:2]],
                 'learned': {'id': '', 'k': 'diagnose', 't': '', 'mean': '', 'do': '', 'en': ''}})
    segs.append({'type': 'ahead'})
    for a in asks or []:
        for t in a.get('topics') or []: segs.append({'type': 'topic', 'id': t, 'ask': a['id']})
        if a.get('text'): segs.append({'type': 'custom', 'ask': a['id'], 'kicker': '', 'headline': '', 'points': [], 'say': ''})
    return {'headline': '', 'closing': '', 'segments': segs}


def check_plan(plan, F, stories, asks, editions, rep, M, today):
    """Rules for edition.json. Returns a list of problems (empty when it passes)."""
    from check import NEG, NAMES
    errs = []
    segs = plan.get('segments') or []
    types = [s.get('type') for s in segs]
    norm = lambda v: re.sub(r'\s+', ' ', str(v or '')).strip()
    if not 6 <= len(segs) <= 14: errs.append('edition: 6 to 14 segments')
    for t in types:
        if t not in SEG_TYPES: errs.append(f'edition: unknown segment type {t}')
    for need in ('moves', 'insight', 'story', 'research', 'upgrades'):
        if need not in types: errs.append(f'edition: needs a {need} segment (every edition brings news and a new capability)')
    for t in set(types):
        if t in KEY_OF and types.count(t) > 1: errs.append(f'edition: one {t} segment only')
    ins_ids = {x['id'] for x in F['insights']}
    used = [i for ed in (editions or [])[-4:] for i in ed.get('insights', [])]
    unused = [i for i in ins_ids if i not in used]
    chosen = [s.get('id') for s in segs if s.get('type') == 'insight']
    if len(chosen) > 2: errs.append('edition: at most 2 insight segments')
    for i in chosen:
        if i not in ins_ids: errs.append(f'insight {i}: not in facts.json insights (choose from {sorted(ins_ids)})')
        elif i in used and len(unused) >= len(chosen): errs.append(f'insight {i}: shown in the last 4 editions; pick a fresh one ({sorted(unused)})')
    trades = {m['trade'] for m in F['markets']}
    last_mk = [x.split(':', 1)[1] for ed in (editions or [])[-3:] for x in ed.get('segs', []) if x.startswith('market:')]
    for s in segs:
        if s.get('type') == 'market':
            if s.get('id') not in trades: errs.append(f"market {s.get('id')}: choose a trade from facts.json markets ({sorted(trades)})")
            elif s['id'] in last_mk and trades - set(last_mk): errs.append(f"market {s['id']}: shown in the last 3 editions; pick another trade ({sorted(trades - set(last_mk))})")
    nst = len(stories.get('stories', []))
    for s in segs:
        if s.get('type') == 'story' and not 1 <= int(s.get('n') or 0) <= nst: errs.append('story segment: n must point to stories.json')
    prev = (editions or [{}])[-1] if editions else {}
    leads = {l['id']: l for l in rep['leads']}
    for st in stories.get('stories', []):
        l = leads.get(st.get('lead')) or {}
        if l and l['id'][-4:] in (prev.get('stories') or []) and ts(l.get('stageAt')) <= ts(prev.get('at')) and not any(ts(m.get('at')) > ts(prev.get('at')) for m in l.get('chat') or []):
            errs.append(f"story {st.get('source', '')}: was in yesterday's edition and nothing new happened since; tell another owner's story")
    spot_urls = {x['url'] for x in F['spots']}
    for s in segs:
        if s.get('type') == 'spotlight':
            if s.get('doc') not in spot_urls: errs.append('spotlight: doc must be one of facts.json spots (url)')
            if s.get('doc') in [ed.get('spot') for ed in (editions or [])[-6:]]: errs.append('spotlight: shown in the last 6 editions; pick another piece')
    # research of the week: read this morning, recent, sourced, in our own words
    tday = datetime.strptime(today, '%Y-%m-%d')
    seen_urls = [u for ed in (editions or [])[-7:] for u in ed.get('research', [])]
    for s in segs:
        if s.get('type') != 'research': continue
        it = s.get('items') or []
        if not 2 <= len(it) <= 3: errs.append('research: 2 or 3 items')
        for j, x in enumerate(it):
            tag = f'research item {j + 1}'
            for k in ('title', 'source', 'url', 'date', 'finding', 'soWhat'):
                if not str(x.get(k) or '').strip(): errs.append(f'{tag}: {k} missing')
            if x.get('url') and not re.match(r'https://\S+$', x['url']): errs.append(f'{tag}: url must be the https page you read')
            if x.get('url') in seen_urls: errs.append(f'{tag}: this source was in an edition this week; find newer news')
            try:
                d = datetime.strptime(str(x.get('date')), '%Y-%m-%d')
                if not timedelta(0) <= tday - d <= timedelta(days=21): errs.append(f'{tag}: date must be within the last 21 days (the published date on the page)')
            except Exception: errs.append(f'{tag}: date as YYYY-MM-DD, the date the page was published')
            if len(str(x.get('finding', ''))) > 230: errs.append(f'{tag}: finding 230 characters or less, in your own words')
            if len(str(x.get('soWhat', ''))) > 170: errs.append(f'{tag}: soWhat 170 characters or less')
            if len(str(x.get('title', ''))) > 90: errs.append(f'{tag}: title 90 characters or less, your own short title')
    # upgrades: real changes from this week's history, and one thing the desk learns today
    hashes = {u['hash'] for u in F.get('upgrades', [])}
    learned_before = [ed.get('learned') for ed in (editions or []) if ed.get('learned')]
    for s in segs:
        if s.get('type') != 'upgrades': continue
        for j, x in enumerate(s.get('items') or []):
            ref = str(x.get('ref') or '')
            if len(ref) < 7 or not any(h.startswith(ref) or ref.startswith(h) for h in hashes): errs.append(f'upgrades item {j + 1}: ref must be a hash from facts.json upgrades')
            if not x.get('text') or len(x['text']) > 110: errs.append(f'upgrades item {j + 1}: text 1 to 110 characters, plain words for leadership')
        if len(s.get('items') or []) > 3: errs.append('upgrades: at most 3 items')
        L_ = s.get('learned') or {}
        for k in ('id', 'k', 't', 'mean', 'do', 'en'):
            if not str(L_.get(k) or '').strip(): errs.append(f'upgrades learned: {k} missing (one new playbook scenario the desk learns today)')
        if L_.get('k') and L_['k'] not in SCK: errs.append(f'upgrades learned: k must be one of {SCK}')
        if L_.get('id') and not re.fullmatch(r'[a-z0-9-]{6,60}', L_['id']): errs.append('upgrades learned: id lowercase letters, digits and hyphens, 6 to 60')
        if L_.get('id') in learned_before: errs.append('upgrades learned: this scenario was already learned; teach something new')
        for k, n in (('t', 120), ('mean', 220), ('do', 220), ('en', 400), ('es', 400)):
            if len(str(L_.get(k) or '')) > n: errs.append(f'upgrades learned: {k} {n} characters or less')
    # owners in their own words
    for s in segs:
        if s.get('type') != 'voices': continue
        q = s.get('quotes') or []
        if not 1 <= len(q) <= 3: errs.append('voices: 1 to 3 quotes')
        for j, x in enumerate(q):
            l = leads.get(x.get('lead'))
            if not l: errs.append(f'voices quote {j + 1}: lead id not found'); continue
            if not any(m.get('f') == 'them' and norm(x.get('text')) and norm(x.get('text')) in norm(m.get('t')) and abs(ts(m.get('at')) - ts(x.get('at'))) <= 180 for m in chat_of(l)):
                errs.append(f"voices quote {j + 1}: copy their words exactly from one of their messages, with that message's at")
            if re.search(r'\d{3}[\s.-]?\d{3}[\s.-]?\d{4}|\S+@\S+\.\w+', str(x.get('text'))): errs.append(f'voices quote {j + 1}: no phone numbers or emails')
            if len(str(x.get('text', ''))) > 160: errs.append(f'voices quote {j + 1}: 160 characters or less')
    # on-demand chapters
    open_ids = {a['id']: a for a in asks or []}
    covered = set()
    for s in segs:
        if s.get('type') == 'topic':
            if s.get('id') not in TOPICS: errs.append(f"topic {s.get('id')}: unknown (one of {sorted(TOPICS)})")
            if s.get('ask') not in open_ids or s.get('id') not in (open_ids.get(s.get('ask'), {}).get('topics') or []):
                errs.append(f"topic {s.get('id')}: system chapters only when Manav asked for them on the Dashboard (ask id and topic must match an open ask)")
            covered.add((s.get('ask'), s.get('id')))
        if s.get('type') == 'custom':
            if s.get('ask') not in open_ids or not open_ids[s['ask']].get('text'): errs.append('custom: must answer an open written ask (ask id)')
            covered.add((s.get('ask'), 'text'))
            if not 2 <= len(s.get('points') or []) <= 4: errs.append('custom: 2 to 4 points')
            for k in ('kicker', 'headline', 'say'):
                if not s.get(k): errs.append(f'custom: {k} missing')
    for a in asks or []:
        for t in a.get('topics') or []:
            if (a['id'], t) not in covered: errs.append(f"ask {a['id']}: topic {t} is not in the edition")
        if a.get('text') and (a['id'], 'text') not in covered: errs.append(f"ask {a['id']}: the written request \"{a['text'][:60]}\" needs a custom segment")
    # words: positive, no dashes, no spoken names; numbers from the data (research carries its sources' numbers)
    nums = numbers_in(F) | numbers_in(M) | {str(x) for x in range(0, 13)}
    if not plan.get('headline'): errs.append('edition: headline missing')
    if len(strip(plan.get('headline', ''))) > 80: errs.append('edition: headline 80 characters or less')
    texts = [('headline', plan.get('headline', ''), False, True), ('closing', plan.get('closing', ''), False, True)]
    for s in segs:
        own = s.get('type') != 'research'
        for k in ('say', 'label', 'headline', 'kicker'):
            if s.get(k): texts.append((f"{s['type']} {k}", s[k], k == 'say', own))
        for p in s.get('points') or []: texts.append((f"{s['type']} point", p, False, True))
        for x in s.get('items') or []:
            for k in ('text', 'title', 'finding', 'soWhat'):
                if x.get(k): texts.append((f"{s['type']} {k}", x[k], False, own))
        for x in s.get('quotes') or []:
            if x.get('context'): texts.append(('voices context', x['context'], False, True))
        if s.get('learned'):
            for k in ('t', 'mean', 'do', 'en', 'es'):
                if s['learned'].get(k): texts.append((f'learned {k}', s['learned'][k], False, False))
    for name, v, spoken, check_nums in texts:
        if re.search('[\u2013\u2014]', v): errs.append(f'{name}: no dashes')
        if NEG.search(v) and not name.startswith('learned'): errs.append(f'{name}: keep it positive')
        if spoken and NAMES.search(v): errs.append(f'{name}: never say Manav or the company name (they stay as text on screen)')
        if check_nums:
            for n in re.findall(r'\d+(?:\.\d+)?', strip(v).replace(',', '')):
                if n not in nums and n.rstrip('0').rstrip('.') not in nums: errs.append(f'{name}: the number {n} is not in facts.json or the metrics; use only numbers from the data')
    return errs


# ---------------------------------------------------------------- narration

def narration(plan, F, S_, M, ed, Q):
    N = {}
    W = F[F['movesWindow']]
    N['e_open'] = plan.get('sayOpen') or f"Good morning. This is edition {ed['no']} of our WhatsApp leads report. {strip(plan['headline'])}"
    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'moves':
            when = 'Since yesterday' if F['movesWindow'] == 'day' else 'This week'
            bits = []
            if W['stages']: bits.append(', '.join(f"{x['who']} is now {x['txt']}" for x in W['stages'][:3]) + '.')
            if W['newLeads']: bits.append(f"{len(W['newLeads'])} new {'lead' if len(W['newLeads']) == 1 else 'leads'} wrote in.")
            if W['them']: bits.append(f"Owners sent us {W['them']} messages, and the team replied with {W['us']}.")
            if W['pieces']: bits.append(f"The desk made {len(W['pieces'])} personal pieces for them.")
            N[k] = s.get('say') or (f"{when}: " + ' '.join(bits) if bits else f"{when}, the team kept every conversation warm.")
        elif t == 'insight': N[k] = s.get('say') or next(x for x in F['insights'] if x['id'] == s['id'])['say']
        elif t == 'market': N[k] = s.get('say') or next(m for m in F['markets'] if m['trade'] == s['id'])['say']
        elif t == 'story':
            n = s.get('n', 1); st = S_['stories'][n - 1]
            N[f'e_story{n}'] = no_dash(st['say']); N[f'e_story{n}b'] = no_dash(st['sayWhy'])
        elif t == 'voices':
            N[k] = s.get('say') or ('In their own words. ' + ' '.join(f"{x.get('context') or 'An owner'} wrote: {x['text'].rstrip()}{'' if x['text'].rstrip()[-1:] in '.!?' else '.'}" for x in s['quotes']))
        elif t == 'spotlight':
            sp = next(x for x in F['spots'] if x['url'] == s['doc'])
            N[k] = s.get('say') or f"Fresh from the desk: a {sp['kind'].lower()} made for {sp['who']}, from live checks of their own business."
        elif t == 'research':
            N[k] = s.get('say') or ('The news this week. ' + ' '.join(f"{x['source']}: {x['finding'].rstrip('.')}. {x['soWhat']}" for x in s['items']))
        elif t == 'upgrades':
            lr = s['learned']; it = s.get('items') or []
            N[k] = s.get('say') or ((('New in our system this week. ' + ' '.join(x['text'].rstrip('.') + '.' for x in it) + ' ') if it else '')
                                    + f"And today the desk learns something new for the team: {lr['t'].rstrip('.?')}. {lr['do']}")
        elif t == 'pipeline':
            P = {x['stage']: x for x in F['pipeline']}
            far = sum(x['n'] for x in F['pipeline'] if x['stage'] in ('check', 'call', 'offer', 'invoice', 'won'))
            wk = sum(x['week'] for x in F['pipeline'])
            N[k] = s.get('say') or (f"Here is the pipeline today. {far} owners are at a free check or beyond" + (f", and {wk} of them moved there this week. " if wk else ". ")
                                    + (f"{P['talking']['n']} are in a live conversation, and " if P.get('talking') else '') + f"{F['ahead']['plans']} quiet leads each have their next touch planned.")
        elif t == 'ahead':
            A = F['ahead']; parts = []
            if A['invoices']: parts.append(f"{', '.join(A['invoices'][:3])} {'has' if len(A['invoices']) == 1 else 'have'} the invoice and {'is' if len(A['invoices']) == 1 else 'are'} ready to start.")
            if A['offers']: parts.append(f"{', '.join(A['offers'][:3])} {'is' if len(A['offers']) == 1 else 'are'} looking at our offer.")
            if A['checks']: parts.append(f"{', '.join(A['checks'][:3])} {'is' if len(A['checks']) == 1 else 'are'} getting a free check.")
            N[k] = s.get('say') or ('What is ahead. ' + ' '.join(parts) + ' The team follows each one at the right hour, in their time zone.')
        elif t == 'custom': N[k] = s['say']
        elif t == 'topic': N[k] = s.get('say') or topic_say(s['id'], M)
    N['e_close'] = plan.get('sayClose') or (strip(plan.get('closing')) if plan.get('closing') else "That is today's edition. A new one comes tomorrow morning.")
    for kk in N: N[kk] = no_dash(N[kk])
    return N


def topic_say(t, M):
    cats = M.get('cats', {})
    return {
        'desk': "On request, a look at the lead desk, live with today's data. Every lead in one table, a card for each owner with the close chance and how to win them, and the material made for them, ready to send.",
        'alerts': "On request, the alerts. When an owner writes or calls, the team's phones get the owner's words and the exact reply. When material is ready or terms change, they know at once, at any hour.",
        'playbook': "On request, how the team is trained. The desk's playbook teaches how to think, real situations with the exact reply in English and Spanish, and practice drills. It learns one new scenario every day.",
        'process': f"On request, our process. A fast first reply, learn the business, a free check from live Google results, one clear offer, then the work goes live in three to five days.",
        'trust': f"On request, how we earn an owner's trust. Proof before price, with {M['audits']} free audits so far. One clear price. Honest promises. Their hours, and their language.",
        'spanish': f"On request, the Spanish speaking leads. {M['es']} owners wrote in Spanish, and {M['esAnswered']} got a Spanish reply, with {M['esTranslated']} of their messages translated for the team.",
        'team': f"On request, team effort. The team works every lead from one place, and {M['pieces']} personal pieces have been made for owners so far.",
        'wall': f"On request, what we send to owners. {M['pieces']} personal pieces so far: Maps pictures, audits, videos, proposals and plans, each made for one owner.",
        'quality': f"On request, lead quality for the ads team. Of {M['total']} leads, {cats.get('ready', 0) + cats.get('voice', 0) + cats.get('talking', 0)} became real conversations. Four ideas would bring better leads.",
        'numbers': f"On request, all the numbers since the start. {M['total']} leads from {len(M['states'])} states, {M['answered']} answered, and {M['offers']} owners at offer or invoice.",
    }.get(t, '')


# ---------------------------------------------------------------- shared look (video)

BASE_CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden}
body{background:var(--bg);color:var(--ink);font-family:var(--bf),Inter,Arial,sans-serif}
#bg{position:absolute;inset:0;overflow:hidden;background:var(--bg)}
#grain{position:absolute;left:0;top:0;pointer-events:none;opacity:.08;mix-blend-mode:overlay}
.blob{position:absolute;border-radius:50%;filter:blur(100px)}
.gridfloor{position:absolute;left:-200px;right:-200px;bottom:-200px;height:700px;background-image:linear-gradient(rgba(165,180,252,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(165,180,252,.08) 2px,transparent 2px);background-size:90px 90px;transform:perspective(600px) rotateX(60deg)}
#stage{position:absolute;inset:0;padding:120px 120px 150px}
.brand{position:absolute;left:120px;top:50px;font:800 20px var(--bf),Inter;letter-spacing:6px;color:var(--muted);text-transform:uppercase}
.brand b{color:var(--acc)}
.prog{position:absolute;right:120px;top:56px;display:flex;gap:6px}
.prog i{display:block;width:26px;height:6px;border-radius:3px;background:var(--line)}
.prog i.on{background:var(--acc)}
.k{font:800 24px var(--bf),Inter;letter-spacing:5px;text-transform:uppercase;color:var(--kc);margin-bottom:18px}
h1{font-family:var(--hf);font-weight:var(--hw);font-size:112px;line-height:1.02;letter-spacing:var(--hl);text-transform:var(--hc)}
h2{font-family:var(--hf);font-weight:var(--hw);font-size:70px;line-height:1.06;letter-spacing:var(--hl);text-transform:var(--hc);max-width:1680px}
em{font-style:normal;color:var(--acc)}
.dark em{background:linear-gradient(90deg,var(--acc),var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.dark em span{background:inherit;-webkit-background-clip:text;background-clip:text;color:transparent}
.card{background:var(--card);border:var(--bd);border-radius:var(--r);box-shadow:var(--sh);padding:30px 36px}
.dark .card{backdrop-filter:blur(14px)}
.num{font-family:var(--hf);font-weight:var(--hw);font-size:120px;line-height:1;letter-spacing:var(--hl)}
.lbl{font:700 28px/1.25 var(--bf),Inter;color:var(--soft);margin-top:8px}
.note{font:500 23px/1.35 var(--bf),Inter;color:var(--muted)}
.c1{color:var(--acc)}.c2{color:var(--acc2)}.c3{color:var(--acc3)}.c4{color:var(--acc4)}
.row{display:flex;gap:30px}
.abs{position:absolute}
.chip{display:inline-block;border-radius:999px;padding:10px 20px;font:700 22px var(--bf),Inter;background:var(--card);border:var(--bd);color:var(--soft);margin:0 10px 12px 0}
.li{display:flex;gap:18px;align-items:flex-start;font:700 31px/1.3 var(--bf),Inter;margin:0 0 20px;color:var(--soft)}
.li i{flex:none;width:44px;height:44px;border-radius:50%;background:var(--acc);color:var(--bg);font:900 24px/44px Inter;text-align:center;font-style:normal}
.bub{border-radius:24px;padding:16px 24px;font:600 27px/1.3 Inter;max-width:760px;box-shadow:0 10px 26px rgba(0,0,0,.18)}
.them{background:#fff;color:#0d1636;border-top-left-radius:6px;border:1px solid rgba(0,0,0,.06)}
.us{background:#d9fdd3;color:#0a2a12;border-top-right-radius:6px;margin-left:auto}
.bub small{display:block;font:700 18px Inter;color:#6b7695;margin-top:6px}
.quote{font-family:var(--hf);font-weight:var(--hw);line-height:1.18;letter-spacing:var(--hl);color:var(--ink)}
.quote:before{content:'\201C';color:var(--acc)}.quote:after{content:'\201D';color:var(--acc)}
.src{font:800 18px var(--bf),Inter;letter-spacing:3px;text-transform:uppercase;color:var(--acc2)}
#cap{position:absolute;left:0;right:0;bottom:38px;text-align:center}
#cap span{display:inline-block;max-width:1500px;background:rgba(3,6,18,.76);border-radius:16px;padding:12px 26px;font:600 30px/1.35 Inter;color:#fff}
@keyframes up{from{opacity:0;transform:translateY(60px)}to{opacity:1;transform:none}}
@keyframes wordup{from{opacity:0;transform:translateY(.55em) rotate(2deg);filter:blur(6px)}to{opacity:1;transform:none;filter:blur(0)}}
@keyframes down{from{opacity:0;transform:translateY(-50px)}to{opacity:1;transform:none}}
@keyframes left{from{opacity:0;transform:translateX(-120px)}to{opacity:1;transform:none}}
@keyframes right{from{opacity:0;transform:translateX(140px)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.55)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:scale(1)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes out{from{opacity:1}to{opacity:0}}
@keyframes blur{from{opacity:0;filter:blur(24px);transform:scale(1.08)}to{opacity:1;filter:blur(0);transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(-120px,60px) scale(1.12)}}
@keyframes drift2{from{transform:translate(0,0)}to{transform:translate(160px,-80px)}}
@keyframes gridmove{from{background-position:0 0}to{background-position:0 360px}}
@keyframes stripes{from{transform:translateX(0)}to{transform:translateX(86px)}}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.06)}}
@keyframes zoomin{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@keyframes zoomout{from{opacity:0;transform:scale(1.06)}to{opacity:1;transform:none}}
@keyframes wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes wipeup{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes slide{from{opacity:0;transform:translateX(220px)}to{opacity:1;transform:none}}
@keyframes rise{from{opacity:0;transform:translateY(90px)}to{opacity:1;transform:none}}
@keyframes ticker{from{transform:translateX(0)}to{transform:translateX(-50%)}}
"""

GRAIN = ('<svg id=grain xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><filter id=n><feTurbulence type=fractalNoise baseFrequency=".9" numOctaves="2" stitchTiles=stitch/>'
         '<feColorMatrix type=saturate values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>')

SEEK = r"""<script>
window.__seek=function(t){
 for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}
 for(const e of document.querySelectorAll('.cnt')){const t0=+e.dataset.t0,d=+e.dataset.d,to=+e.dataset.to;let p=Math.min(1,Math.max(0,(t-t0)/d));p=1-Math.pow(1-p,3);const v=to*p;e.textContent=e.dataset.pre+(+e.dataset.dec?v.toFixed(+e.dataset.dec):Math.round(v)).toLocaleString('en-US')+e.dataset.suf}
 for(const e of document.querySelectorAll('#cap span')){e.style.display=(t>=+e.dataset.a&&t<+e.dataset.b)?'inline-block':'none'}
};
</script>"""


def vbase(key, body, D, ed, idx=0, tot=1):
    th = THEMES[ed['theme']]
    caps = ''
    st = T[key]['starts']; ss = T[key]['sents']
    for i, s in enumerate(ss):
        t0 = LEAD + st[i]; t1 = LEAD + (st[i + 1] if i + 1 < len(st) else T[key]['dur'] + 0.4)
        caps += f'<span data-a="{t0:.2f}" data-b="{t1:.2f}" style="display:none">{e(s)}</span>'
    motif = th['motif'].replace('VAR_D', f'{D}s').replace('VAR_NO', str(ed['no']))
    bgc = th['v']['bg'] if th['v']['bg'].startswith('#') else ('#0a0f1f' if th['dark'] else '#fbf6ee')
    prog = ''.join(f'<i class="{"on" if j <= idx else ""}"></i>' for j in range(tot))
    return f'''<!doctype html><html><head><meta charset=utf-8><style>:root{{{css_vars(ed['theme'])}}}{BASE_CSS}</style></head><body class="{'dark' if th['dark'] else 'light'}">
<div id=bg>{motif}</div>{GRAIN}
<div class=brand>Indi IT Solutions &middot; <b>WhatsApp ad leads</b> &middot; edition {ed['no']} &middot; {e(ed['dateShort'])}</div><div class=prog>{prog}</div>
<div id=stage style="animation:{th['enter']} .75s cubic-bezier(.2,.8,.2,1) 0s both">{body}</div>
<div id=cap>{caps}</div>
<div style="position:absolute;inset:0;background:{bgc};pointer-events:none;animation:out .45s linear 0s both"></div>
<div style="position:absolute;inset:0;background:{bgc};pointer-events:none;animation:fade .4s linear {D - 0.4:.2f}s both"></div>
{SEEK}</body></html>'''


# ---------------------------------------------------------------- charts (shared by video and PDF)

def chart_svg(ch, w, h, at=0.0, anim=True):
    """An SVG chart in the theme's colours. Video: bars grow one after another from `at`."""
    data = ch.get('data') or []; n = max(1, len(data)); mx = max(data or [1]) or 1
    lab = ch.get('labels') or ([f'{x}' for x in range(24)] if ch['type'] == 'hours' else [''] * n)
    unit = ch.get('unit', '')
    fmt = lambda v: f'{v:,}' if isinstance(v, int) else f'{v}'
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible">']
    if ch['type'] == 'compare':
        bw = w * 0.30; gap = w * 0.12; base = h - 70
        for i, v in enumerate(data[:2]):
            bh = (base - 60) * v / mx; x = gap + i * (bw + gap); y = base - bh
            col = 'var(--acc)' if i == 0 else 'var(--muted)'
            st = f'transform-box:fill-box;transform-origin:bottom;{an("grow", at + i * 0.5, .8)}' if anim else ''
            out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="14" fill="{col}" style="{st}"/>')
            out.append(f'<text x="{x + bw / 2:.0f}" y="{y - 18:.0f}" text-anchor="middle" style="font:900 {int(h * .14)}px var(--hf);fill:var(--ink)">{fmt(v)}{e(unit)}</text>')
            out.append(f'<text x="{x + bw / 2:.0f}" y="{base + 44:.0f}" text-anchor="middle" style="font:700 {int(h * .065)}px var(--bf),Inter;fill:var(--soft)">{e(lab[i])}</text>')
    else:
        gap = w / n; bw = gap * (0.62 if n > 12 else 0.68); base = h - (40 if ch['type'] == 'hours' else 64)
        for i, v in enumerate(data):
            bh = max(4, (base - 46) * v / mx); x = i * gap + (gap - bw) / 2; y = base - bh
            night = ch['type'] == 'hours' and (i < 9 or i >= 17)
            col = 'var(--acc)' if (v == mx) else ('var(--acc2)' if night else 'var(--bar)')
            st = f'transform-box:fill-box;transform-origin:bottom;{an("grow", at + i * min(0.12, 2.0 / n), .6)}' if anim else ''
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{min(10, bw / 3):.1f}" fill="{col}" style="{st}"/>')
            if v and (ch['type'] != 'hours' or v == mx or n <= 12):
                out.append(f'<text x="{x + bw / 2:.1f}" y="{y - 10:.1f}" text-anchor="middle" style="font:800 {22 if n > 12 else 28}px var(--bf),Inter;fill:var(--ink)">{fmt(v)}{e(unit)}</text>')
            if ch['type'] == 'hours':
                if i % 3 == 0: out.append(f'<text x="{x + bw / 2:.1f}" y="{base + 30:.1f}" text-anchor="middle" style="font:700 20px Inter;fill:var(--muted)">{(i % 12) or 12}{"am" if i < 12 else "pm"}</text>')
            else:
                out.append(f'<text x="{x + bw / 2:.1f}" y="{base + 36:.1f}" text-anchor="middle" style="font:700 {20 if n > 6 else 24}px var(--bf),Inter;fill:var(--soft)">{e(lab[i][:18])}</text>')
        if ch['type'] == 'hours':
            out.append(f'<text x="0" y="{h + 34}" style="font:600 19px Inter;fill:var(--muted)">Coloured bars: before 9 am or after 5 pm, their time</text>')
    out.append('</svg>')
    return ''.join(out)


# ---------------------------------------------------------------- on-demand system chapters, built fresh in the day's look

def topic_parts(t, M):
    """(kicker, headline, points, visual kind). Visual kinds: footage, chart:<python literal>, wall, bubbles."""
    cats = M.get('cats', {})
    if t == 'desk': return ('On request &middot; the lead desk', 'One place runs <em>every lead</em>.', ['Every lead in one table: stage, close chance, place, language', 'A card per owner: how to win them, how to think', 'Material made for each owner, ready to send', 'Ask the desk for a video, PDF or picture'], 'footage')
    if t == 'alerts': return ('On request &middot; alerts', 'The phones ring for <em>what matters</em>.', ['An owner writes or calls: their words and the exact reply', 'Material ready: audit, video, plan, invoice', 'New terms from a client: the proposal is remade', 'Follow-ups due and practice questions'], 'footage')
    if t == 'playbook': return ('On request &middot; the playbook', 'It teaches <em>how to think</em>, not only what to say.', ['How to think rules for every chat', 'A method from first reply to paid', 'Real situations with the exact reply, English and Spanish', 'One new scenario learned every day'], 'footage')
    if t == 'process':
        return ('On request &middot; our process', 'A clear path from <em>"more info"</em> to a live project.',
                ['A fast first reply, at any hour', 'Learn the business in the same chat', f"Free check from live Google results: {M['audits']} audits so far", 'One clear offer, live in 3 to 5 days'],
                'chart:' + repr({'type': 'bars', 'labels': ['Leads', 'Answered', 'Offer or invoice'], 'data': [M['total'], M['answered'], M['offers']]}))
    if t == 'trust':
        return ('On request &middot; trust', 'Built around <em>how US owners buy</em>.',
                [f"Proof before price: {M['audits']} free audits made", 'One clear price, the same everywhere', 'Honest promises: the work, never "page 1"', f"Their language: {M['esAnswered']} of {M['es']} Spanish leads answered in Spanish"], 'wall')
    if t == 'spanish':
        return ('On request &middot; Spanish speaking leads', 'Every Spanish lead got <em>a Spanish reply</em>.',
                [f"{M['es']} owners wrote in Spanish", f"{M['esAnswered']} of {M['es']} answered in Spanish", f"{M['esTranslated']} of their messages translated for the team", 'Pictures and PDFs made in Spanish too'], 'bubbles')
    if t == 'team':
        tm = [x for x in M.get('team') or [] if not str(x.get('name', '')).lower().startswith('manav')][:4]
        return ('On request &middot; team effort', 'The same team, <em>many times the reach</em>.',
                [f"{x['name']}: {x.get('open', 0)} lead cards worked, {x.get('sent', 0)} pieces sent" for x in tm] or ['Every lead worked from one place'],
                'chart:' + repr({'type': 'bars', 'labels': [x['name'] for x in tm], 'data': [x.get('open', 0) for x in tm]}) if tm else 'wall')
    if t == 'wall':
        return ('On request &middot; what we send', 'Every piece is <em>made for one owner</em>.',
                [f"{M['pieces']} personal pieces so far", f"{M['videos']} personal videos", f"{M['audits']} free audits", f"{M['checks']} live Google checks"], 'wall')
    if t == 'quality':
        order = [('ready', 'Ready to buy'), ('voice', 'Voice contact'), ('talking', 'Talking'), ('quiet', 'Quiet'), ('not', 'Not a buyer')]
        return ('On request &middot; for the ads team', 'Better leads <em>start in the ad</em>.',
                ['Say "for business owners" in the ad', 'Ask their business and city in the first message', 'Give every ad its own first line', 'Run Spanish ads as their own set'],
                'chart:' + repr({'type': 'bars', 'labels': [b for a, b in order if cats.get(a)], 'data': [cats[a] for a, b in order if cats.get(a)]}))
    if t == 'numbers':
        return ('On request &middot; all numbers', f"{M['total']} leads from <em>{len(M['states'])} US states</em>.",
                [f"{M['answered']} of {M['total']} answered", f"{M['en']} in English, {M['es']} in Spanish", f"{M['offers']} owners at offer or invoice", f"{M['pieces']} personal pieces made"],
                'chart:' + repr({'type': 'bars', 'labels': [d for d, _ in M['days']], 'data': [n for _, n in M['days']]}))
    return ('On request', '', [], '')


def topic_visual(t, kind, A, w, h, at, anim=True):
    if kind == 'footage':
        bw, bh = (270, 584) if t == 'alerts' else (w, int(w * 9 / 16))  # the alerts film is a phone
        if anim: return f'<div style="position:relative;width:{bw}px;height:{bh}px;flex:none;{an("zoomin", at, .9)}"><div id=ov style="position:absolute;inset:0;border-radius:18px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div></div>'
        st = (A.get('topicStill') or {}).get(t)
        return f'<img class=sh src="{st}" style="width:{w}px;max-height:{h + 40}px;object-fit:cover;object-position:top">' if st else ''
    if kind.startswith('chart:'):
        return f'<div class=card style="flex:none;padding:34px 36px 26px">{chart_svg(ast.literal_eval(kind[6:]), w - 72, h - 60, at, anim)}</div>'
    if kind == 'wall':
        ims = (A.get('wall') or [])[:4]
        if not ims: return ''
        cw = (w - 20) // 2
        cells = ''.join(f'<div style="{an("pop", at + i * .3, .6) if anim else ""}"><img src="{f}" style="width:{cw}px;height:{int(h / 2) - 50}px;object-fit:cover;object-position:top;border-radius:14px;display:block;box-shadow:0 20px 50px rgba(0,0,0,.35)"><div class=note style="font-size:18px;margin-top:6px">{e(lbl)}</div></div>' for i, (f, lbl) in enumerate(ims))
        return f'<div style="flex:none;width:{w}px;display:grid;grid-template-columns:1fr 1fr;gap:20px">{cells}</div>'
    if kind == 'bubbles':
        es = A.get('spanish') or {}
        if not es.get('them'): return ''
        return (f'<div style="flex:none;width:{w}px"><div class="bub them" style="{an("left", at, .6) if anim else ""}">{e(es["them"])}<small>English on the desk: "{e(es["themEn"])}"</small></div>'
                f'<div class="bub us" style="margin-top:22px;{an("right", at + 1.2, .6) if anim else ""}">{e(es["us"])}<small>English: "{e(es["usEn"])}"</small></div></div>')
    return ''


# ---------------------------------------------------------------- video scenes

def scenes(plan, F, S_, M, A, ed, keys):
    """Returns {key: (html, D)} for every scene of the edition."""
    out = {}
    v = ed['no'] % 2  # layout variant
    W = F[F['movesWindow']]
    far = sum(x['n'] for x in F['pipeline'] if x['stage'] in ('check', 'call', 'offer', 'invoice', 'won'))

    k = 'e_open'; D = dur(k); wk = F['week']
    tiles = [(M['total'], f"+{len(wk['newLeads'])} this week" if wk['newLeads'] else 'US business owners', 'leads from our WhatsApp ads', 'c1'),
             (far, f"{sum(x['week'] for x in F['pipeline'])} moved this week", 'owners at free check or beyond', 'c2'),
             (len(wk['pieces']), 'made for one owner each', 'personal pieces this week', 'c3')]
    cards = ''.join(f'<div class=card style="padding:26px 36px;{an("right" if v else "up", 1.2 + i * .45, .7)}"><div class="num {c}" style="font-size:104px">{cnt(n, 1.4 + i * .45)}</div>'
                    f'<div class=lbl style="font-size:25px">{l}</div><div class=note style="font-size:20px;margin-top:4px">{s}</div></div>' for i, (n, s, l, c) in enumerate(tiles))
    head = f'''<div class=k style="{an('fade', .3, .8)}">Edition {ed['no']} &middot; {e(ed['weekday'])} &middot; {e(ed['moodName'])}</div>
<h1 style="font-size:{112 if len(strip(plan['headline'])) < 48 else 96}px">{kin(plan['headline'], .5)}</h1>'''
    toc = ''.join(f'<span class=chip style="font-size:21px;{an("fade", 2.6 + i * .18, .5)}">{e(c)}</span>' for i, c in enumerate(ed['contents']))
    toc = f'<div style="margin-top:34px;{an("fade", 2.4, .5)}"><div class=k style="font-size:18px;margin-bottom:12px">In this edition</div>{toc}</div>'
    if v: b = f'''<div class=abs style="left:120px;top:190px;width:1150px">{head}{toc}</div><div class=abs style="right:120px;top:190px;width:470px;display:grid;gap:20px">{cards}</div>'''
    else: b = f'''<div style="max-width:1650px;margin-top:20px">{head}</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:56px">{cards}</div>{toc}'''
    out[k] = (b, D)

    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'moves':
            D = dur(k); when = 'Since yesterday' if F['movesWindow'] == 'day' else 'This week'
            mv = W['stages'][:5]
            rows = ''.join(f'<div class=card style="padding:20px 28px;margin-bottom:16px;display:flex;gap:20px;align-items:center;{an("left", S(k, min(i, 2)) + .3 + i * .35, .6)}">'
                           f'<div style="flex:none;width:16px;height:16px;border-radius:50%;background:var(--acc{"" if i == 0 else "2"})"></div>'
                           f'<div style="font:800 32px/1.2 var(--bf),Inter">{e(x["who"])}</div><div class=note style="font-size:24px;margin-left:auto">{e(x["txt"])}</div></div>' for i, x in enumerate(mv))
            if not mv: rows = f'<div class=card style="{an("left", 1, .6)}"><div class=lbl>Every conversation kept warm, every quiet lead on a plan</div></div>'
            cnts = [(n, l) for n, l in [(len(W['newLeads']), 'new leads'), (W['them'], 'messages from owners'), (W['us'], 'replies from the team'), (len(W['pieces']), 'personal pieces made')] if n]
            cc = ''.join(f'<div class=card style="padding:20px 26px;{an("pop", S(k, 1) + i * .3, .6)}"><div class="num c{i % 3 + 1}" style="font-size:78px">{cnt(n, S(k, 1) + .1 + i * .3)}</div><div class=lbl style="font-size:23px">{l}</div></div>' for i, (n, l) in enumerate(cnts))
            chips = ''.join(f'<span class=chip style="{an("fade", S(k, 2) + i * .15, .4)}">{e(kd)} &times; {n}</span>' for i, (kd, n) in enumerate(list(W['pieceKinds'].items())[:6]))
            left = f'<div style="flex:1.15">{rows}</div>'; right = f'<div style="flex:1"><div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">{cc}</div><div style="margin-top:24px">{chips}</div></div>'
            b = f'''<div class=k style="{an('fade', .3)}">{when}</div><h2>{kin('Owners <em>moving forward</em>.' if mv else 'The team kept <em>every lead warm</em>.', .4)}</h2>
<div class=row style="margin-top:44px;gap:50px">{left + right if v else right + left}</div>'''
            out[k] = (b, D)
        elif t == 'insight':
            D = dur(k); x = next(i for i in F['insights'] if i['id'] == s['id']); vv = (v + int(k[-1])) % 2
            big = f'''<div style="flex:.8"><div class="num c1" style="font-size:190px;{an('pop', S(k, 0) + .8, .8)}">{cnt(x['big'], S(k, 0) + 1, 1.2, suf=x['unit'], dec=1 if isinstance(x['big'], float) else 0)}</div>
<div class=lbl style="font-size:30px;max-width:620px;{an('up', S(k, 0) + 1.4)}">{e(x['bigLbl'])}</div>
<div style="margin-top:36px">{''.join(f'<div class=li style="font-size:27px;{an("left", S(k, min(j + 1, 2)) + .2 * j, .6)}"><i>{j + 1}</i>{e(l)}</div>' for j, l in enumerate(x['lines']))}</div></div>'''
            chart = f'<div class=card style="flex:1.2;padding:40px 44px 30px;{an("zoomin", .9, .9)}">{chart_svg(x["chart"], 900, 470, S(k, 1))}</div>'
            b = f'''<div class=k style="{an('fade', .3)}">Pattern &middot; {e(x['kicker'])}</div><h2>{kin(e(s.get('headline') or x['title']), .4)}</h2>
<div class=row style="margin-top:46px;gap:60px;align-items:center">{big + chart if vv else chart + big}</div>'''
            out[k] = (b, D)
        elif t == 'market':
            D = dur(k); m = next(x for x in F['markets'] if x['trade'] == s['id'])
            stats = [(m['medianReviews'], 'reviews, typical top 3 business', 'c1'), (m['medianRating'], 'star rating, typical top 3', 'c2'), (m['checks'], f"Maps checks for {m['owners']} owners", 'c3')]
            sc = ''.join(f'<div class=card style="padding:22px 30px;{an("pop", S(k, min(i, 2)) + .5, .6)}"><div class="num {c}" style="font-size:86px">{cnt(n, S(k, min(i, 2)) + .7, 1, dec=1 if isinstance(n, float) else 0)}</div><div class=lbl style="font-size:23px">{l}</div></div>' for i, (n, l, c) in enumerate(stats))
            cities = ''.join(f'<span class=chip style="{an("fade", S(k, 1) + .2 * i, .4)}">{e(c)}</span>' for i, c in enumerate(m['cities'][:6]))
            ch = f'<div class=card style="flex:1;padding:36px 40px 28px;{an("zoomin", .9, .9)}"><div class=note style="margin-bottom:6px">Reviews of the top 3 on Google Maps, "{e(m["query"])}"</div>{chart_svg(m["reviewsChart"], 760, 380, S(k, 1))}</div>'
            info = f'<div style="flex:.95"><div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{sc}</div><div style="margin-top:22px">{cities}</div></div>'
            hd = s.get('headline') or f"In {e(m['trade'])}, the Maps bar is <em>{m['medianReviews']:,} reviews</em>."
            b = f'''<div class=k style="{an('fade', .3)}">What the desk now knows &middot; {e(m['trade'])}</div><h2>{kin(hd, .4)}</h2>
<div class=row style="margin-top:40px;gap:50px;align-items:flex-start">{info + ch if v else ch + info}</div>'''
            out[k] = (b, D)
        elif t == 'story':
            n = s.get('n', 1); st = S_['stories'][n - 1]
            k = f'e_story{n}'; D = dur(k); ev = st['events']; nS = len(T[k]['starts'])
            times = [S(k, min(nS - 1, 1 + int(j * (nS - 1) / max(1, len(ev))))) + (0.3 if j % 2 else 0) for j in range(len(ev))]
            gaps = ''
            for gi, (a, bb, lab) in enumerate((st.get('gaps') or [])[:3]):
                gv, suf = gap_txt(ts(ev[bb]['at']) - ts(ev[a]['at'])); at = times[bb] + .2
                gaps += f'<div class=card style="padding:22px 30px;{an("right", at)}"><div class="num c{gi + 1}" style="font-size:84px">{cnt(gv, at + .2, .8, suf=suf, dec=1 if isinstance(gv, float) else 0)}</div><div class=lbl style="font-size:24px">{e(lab)}</div></div>'
            if v:
                fs = 26 if len(ev) <= 6 else 22
                ch = ''.join(f'<div class="bub {"them" if x["who"] == "them" else "us"}" style="margin-bottom:12px;font-size:{fs}px;max-width:720px;{an("left" if x["who"] == "them" else "right", times[j], .5)}">'
                             f'{("<b>&ldquo;" + e(x["text"]) + "&rdquo;</b>") if x["who"] == "them" else e(x["text"])}<small>{ist(x["at"])}</small></div>' for j, x in enumerate(ev))
                left = f'<div style="flex:1;background:linear-gradient(180deg,rgba(37,211,102,.14),rgba(37,211,102,.03));border-radius:28px;padding:26px 30px;height:720px;overflow:hidden">{ch}</div>'
            else:
                rows = ''.join(f'<div style="display:flex;gap:22px;align-items:flex-start;margin-bottom:16px;{an("left", times[j], .5)}"><div style="flex:none;width:200px;text-align:right;font:800 21px/1.3 Inter;color:var(--muted);padding-top:4px">{ist(x["at"])}</div>'
                               f'<div style="flex:none;width:20px;height:20px;border-radius:50%;margin-top:8px;background:{"#25d366" if x["who"] == "them" else "var(--acc)"}"></div>'
                               f'<div style="font:{"700" if x["who"] == "them" else "600"} {26 if len(ev) <= 6 else 22}px/1.3 var(--bf),Inter;color:{"var(--ink)" if x["who"] == "them" else "var(--soft)"}">{("&ldquo;" + e(x["text"]) + "&rdquo;") if x["who"] == "them" else e(x["text"])}</div></div>' for j, x in enumerate(ev))
                left = f'<div style="flex:1;position:relative;height:720px;overflow:hidden"><div style="position:absolute;left:231px;top:10px;bottom:10px;width:3px;background:var(--line)"></div>{rows}</div>'
            b = f'''<div class=k style="{an('fade', .3)}">{e(st['kicker'])}</div><h2 style="font-size:62px">{kin(st['headline'], .4)}</h2>
<div class=row style="margin-top:30px;gap:54px">{left}<div style="width:520px;display:grid;gap:22px;align-content:start">{gaps}<div class=note style="{an('fade', S(k, 1))}">Real messages from the chat, India time.</div></div></div>'''
            out[k] = (b, D)
            k = f'e_story{n}b'; D = dur(k)
            wl = ''.join(f'<div class=li style="font-size:33px;{an("left", S(k, min(i + 1, last(k))) + .2 * i, .6)}"><i>&#10003;</i>{e(tx)}</div>' for i, tx in enumerate(st['why']))
            badges = ''.join(f'<span class=chip style="background:var(--acc{"" if i == 0 else i + 1});color:var(--bg);border:none;font-size:24px;{an("pop", S(k, 1) + .4 * i, .5)}">{e(x)}</span>' for i, x in enumerate(st.get('badges') or []))
            vid = A.get('evid', {}).get(n)
            box = (f'<div style="position:relative;width:{vid["bw"]}px;height:{vid["bh"]}px;flex:none;{an("zoomin", S(k, 1), .9)}"><div id=ov style="position:absolute;inset:0;border-radius:24px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div>'
                   f'<span class=chip style="position:absolute;left:-20px;top:-24px;background:#ef4444;color:#fff;border:none;z-index:3">&#9654; {e(st.get("videoLabel") or "THEIR VIDEO")}</span></div>') if vid else ''
            b = f'''<div class=k style="{an('fade', .3)}">{e(st.get('whyKicker') or 'Why they moved')}</div><h2>{kin(st.get('whyHeadline') or 'They saw <em>their own business</em>, not a brochure.', .4)}</h2>
<div class=row style="margin-top:50px;gap:70px;align-items:flex-start"><div style="flex:1">{wl}<div style="margin-top:24px">{badges}</div></div>{box}</div>'''
            out[k] = (b, D)
        elif t == 'voices':
            D = dur(k); q = s['quotes']; nS = last(k)
            qs = ''.join(f'''<div style="{an('up', max(.6, S(k, min(nS, 1 + i)) - .2), .8)};margin-bottom:60px"><div class=quote style="font-size:{76 if len(q) == 1 else 58 if len(q) == 2 else 44}px">{e(x['text'])}</div>
<div class=src style="margin-top:14px">{e(x.get('context') or 'An owner')} &middot; {ist(x['at']).split(',')[0]}</div></div>''' for i, x in enumerate(q))
            b = f'''<div class=k style="{an('fade', .3)}">In their own words</div><div style="margin-top:70px;max-width:1560px">{qs}</div>
<div class=note style="{an('fade', 1.2)}">Exact words from owners' WhatsApp messages.</div>'''
            out[k] = (b, D)
        elif t == 'spotlight':
            D = dur(k); sp = next(x for x in F['spots'] if x['url'] == s['doc']); im = A.get('spot') or {}
            if im.get('video'):
                vis = f'<div style="position:relative;width:{im["bw"]}px;height:{im["bh"]}px;flex:none;{an("zoomin", .8, .9)}"><div id=ov style="position:absolute;inset:0;border-radius:22px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div></div>'
            elif im.get('img'):
                vis = f'<div style="flex:none;width:{im["bw"]}px;height:{im["bh"]}px;overflow:hidden;border-radius:18px;box-shadow:0 40px 100px rgba(0,0,0,.45);{an("zoomin", .8, .9)}"><img src="{im["img"]}" style="width:100%;display:block;animation:kb {D}s linear both"></div>'
            else: vis = ''
            when = ist(sp['at']).split(',')[0]
            txt = f'''<div style="flex:1"><div class=k style="{an('fade', .3)}">Fresh from the desk &middot; {e(sp['kind'])}</div>
<h2 style="font-size:64px">{kin(f"Made for <em>{e(sp['who'])}</em>", .5)}</h2>
<div class=lbl style="font-size:30px;margin-top:24px;{an('up', S(k, 1))}">{e(s.get('label') or re.sub(r'\s*\(.*?\)\s*$', '', sp['title']))}</div>
<div style="margin-top:30px">{''.join(f'<span class=chip style="{an("pop", S(k, 1) + .5 + i * .3, .5)}">{e(c)}</span>' for i, c in enumerate([f'Made {when}', 'From live checks of their business', 'Spanish' if sp.get('lang') == 'ES' else 'Personal, one owner']))}</div></div>'''
            b = f'<div class=row style="gap:70px;align-items:center;height:100%">{txt + vis if v else vis + txt}</div>'
            out[k] = (b, D)
        elif t == 'research':
            D = dur(k); it = s['items']; nS = last(k)
            cards = ''.join(f'''<div class=card style="padding:30px 34px;display:flex;flex-direction:column;{an('up', max(.8, S(k, min(nS, 1 + i * max(1, nS // max(1, len(it))))) - .3), .7)}">
<div class=src>{e(x['source'])} &middot; {nice_date(x['date'])}</div><div style="font-family:var(--hf);font-weight:var(--hw);font-size:34px;line-height:1.18;letter-spacing:var(--hl);text-transform:var(--hc);margin:14px 0;color:var(--ink)">{e(x['title'])}</div>
<div class=lbl style="font-size:24px;font-weight:600">{e(x['finding'])}</div><div style="margin-top:auto;padding-top:18px;border-top:2px solid var(--line);font:700 23px/1.3 var(--bf),Inter;color:var(--acc)">For our owners: {e(x['soWhat'])}</div></div>''' for i, x in enumerate(it))
            tick = ' &nbsp;&middot;&nbsp; '.join(f"{e(x['source'])}: {e(x['title'])}" for x in it)
            b = f'''<div class=k style="{an('fade', .3)}">The week in AI and search &middot; independent sources</div><h2>{kin(s.get('headline') or 'What changed out there, <em>and what it means</em>.', .4)}</h2>
<div style="display:grid;grid-template-columns:repeat({len(it)},1fr);gap:28px;margin-top:40px;align-items:stretch;height:560px">{cards}</div>
<div style="position:absolute;left:0;right:0;bottom:110px;height:46px;overflow:hidden;background:var(--acc);{an('fade', 1.0, .6)}"><div style="white-space:nowrap;font:800 22px/46px var(--bf),Inter;color:var(--bg);animation:ticker {D * 1.6:.1f}s linear both">{(tick + ' &nbsp;&middot;&nbsp; ') * 4}</div></div>'''
            out[k] = (b, D)
        elif t == 'upgrades':
            D = dur(k); it = s.get('items') or []; lr = s['learned']
            ups = ''.join(f'<div class=li style="font-size:29px;{an("left", max(.8, S(k, min(i + 1, last(k))) - .2), .6)}"><i>&#43;</i>{e(x["text"])}</div>' for i, x in enumerate(it))
            learn = f'''<div class=card style="flex:1;{an('zoomin', max(1.0, S(k, max(1, last(k) - 1)) - .4), .8)}"><div class=k style="font-size:20px">Learned today &middot; new in the playbook</div>
<div style="font-family:var(--hf);font-weight:var(--hw);font-size:36px;line-height:1.2;text-transform:var(--hc);color:var(--ink);margin-bottom:14px">&ldquo;{e(lr['t'])}&rdquo;</div><div class=note style="font-size:22px;margin-bottom:12px">{e(lr['mean'])}</div>
<div class=lbl style="font-size:24px">{e(lr['do'])}</div><div class="bub us" style="margin:18px 0 0;max-width:100%;font-size:22px">{e(lr['en'])}</div></div>'''
            b = f'''<div class=k style="{an('fade', .3)}">Our system, getting stronger</div><h2>{kin(s.get('headline') or 'New this week, and <em>learned today</em>.', .4)}</h2>
<div class=row style="margin-top:44px;gap:56px;align-items:flex-start"><div style="flex:1">{ups or '<div class=lbl>Every lead worked on the desk</div>'}</div>{learn}</div>'''
            out[k] = (b, D)
        elif t == 'pipeline':
            D = dur(k); P = F['pipeline']; mx = max([x['n'] for x in P] or [1]); rows = ''
            for i, x in enumerate(P):
                at = S(k, min(1 + i // 3, last(k))) + .2 * (i % 3)
                col = 'var(--acc)' if x['stage'] in ('invoice', 'won') else 'var(--acc2)' if x['stage'] in ('offer', 'call', 'check') else 'var(--bar)'
                rows += (f'<div style="display:flex;align-items:center;gap:24px;margin-bottom:18px;{an("left", at, .6)}"><div style="width:330px;text-align:right;font:800 28px var(--bf),Inter;color:var(--soft)">{STAGE_LBL.get(x["stage"], x["stage"])}</div>'
                         f'<div style="height:44px;border-radius:22px;background:{col};width:{max(44, int(900 * x["n"] / mx))}px;transform-origin:left;{an("growx", at + .1, .8)}"></div>'
                         f'<div class=num style="font-size:48px">{x["n"]}</div>' + (f'<span class=chip style="margin:0;background:var(--acc);color:var(--bg);border:none">+{x["week"]} this week</span>' if x['week'] else '') + '</div>')
            b = f'''<div class=k style="{an('fade', .3)}">The pipeline today</div><h2>{kin('Where every owner <em>stands</em>.', .4)}</h2><div class=card style="margin-top:44px;padding:40px 50px">{rows}</div>'''
            out[k] = (b, D)
        elif t == 'ahead':
            D = dur(k); A2 = F['ahead']
            nl = lambda names: ''.join(f'<div class=li style="font-size:26px;margin-bottom:12px"><i>&#10003;</i>{e(nm)}</div>' for nm in names[:4])
            cols = [('Ready to start', 'Invoice sent', A2['invoices'], 'c1'), ('Looking at our offer', 'One clear price', A2['offers'], 'c2'), ('Free check', 'Proof before price', A2['checks'], 'c3')]
            cc = ''.join(f'<div class=card style="flex:1;{an("up", S(k, min(i, 2)) + .3, .7)}"><div class=k style="font-size:20px">{tt}</div><div class="num {c}" style="font-size:96px">{cnt(len(names), S(k, min(i, 2)) + .5)}</div>'
                         f'<div class=note style="margin:4px 0 16px">{sub}</div>{nl(names)}</div>' for i, (tt, sub, names, c) in enumerate(cols) if names)
            extra = f'<div class=card style="margin-top:28px;text-align:center;{an("pop", S(k, 2) + .8, .6)}"><div class=lbl style="margin:0;font-size:30px"><b class=c1>{A2["talking"]}</b> in a live conversation &middot; <b class=c2>{A2["plans"]}</b> quiet leads with their next touch planned</div></div>'
            b = f'''<div class=k style="{an('fade', .3)}">What is ahead</div><h2>{kin('Next moves, <em>owner by owner</em>.', .4)}</h2><div class=row style="margin-top:44px">{cc}</div>{extra}'''
            out[k] = (b, D)
        elif t == 'custom':
            D = dur(k)
            pts = ''.join(f'<div class=li style="font-size:34px;{an("left", S(k, min(i + 1, last(k))) + .2 * i, .6)}"><i>{i + 1}</i>{e(p)}</div>' for i, p in enumerate(s['points']))
            ch = ''
            if s.get('chart'):
                x = next((i for i in F['insights'] if i['id'] == s['chart']), None)
                if x: ch = f'<div class=card style="flex:1;padding:36px 40px 26px;{an("zoomin", .9, .9)}">{chart_svg(x["chart"], 760, 430, S(k, 1))}</div>'
            b = f'''<div class=k style="{an('fade', .3)}">On request &middot; {e(s['kicker'])}</div><h2>{kin(s['headline'], .4)}</h2>
<div class=row style="margin-top:50px;gap:60px;align-items:center"><div style="flex:1">{pts}</div>{ch}</div>'''
            out[k] = (b, D)
        elif t == 'topic':
            D = dur(k); kick, headl, pts, kind = topic_parts(s['id'], M)
            li = ''.join(f'<div class=li style="font-size:29px;{an("left", max(.8, S(k, min(i + 1, last(k))) - .2) + .15 * i, .6)}"><i>&#10003;</i>{e(p)}</div>' for i, p in enumerate(pts))
            vis = topic_visual(s['id'], kind, A, 900, 560, S(k, 1))
            b = f'''<div class=k style="{an('fade', .3)}">{kick}</div><h2>{kin(headl, .4)}</h2>
<div class=row style="margin-top:44px;gap:56px;align-items:flex-start"><div style="flex:1">{li}</div>{vis}</div>'''
            out[k] = (b, D)

    k = 'e_close'; D = dur(k) + 2.5
    line = plan.get('closing') or plan['headline']
    b = f'''<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 160px">
<div class=k style="{an('fade', .3)}">Edition {ed['no']} &middot; {e(ed['weekday'])}</div>
<h1 style="font-size:96px">{kin(line, .5, .09)}</h1>
<div style="font:800 30px var(--bf),Inter;letter-spacing:10px;color:var(--muted);margin-top:60px;{an('fade', 1.8, 1)}">INDI IT SOLUTIONS</div>
<div class=note style="font-size:26px;margin-top:10px;{an('fade', 2.2, 1)}">From Manav's office &middot; a new edition every morning</div></div>'''
    out[k] = (b, D)
    tot = len(keys)
    return {kk: (vbase(kk, b, D, ed, keys.index(kk), tot), D) for kk, (b, D) in out.items()}


# ---------------------------------------------------------------- PDF pages

PDF_CSS = r"""
@page{size:1600px 900px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ep{width:1600px;height:900px;position:relative;overflow:hidden;padding:84px 96px 70px;page-break-after:always;background:var(--bg);color:var(--ink);font-family:var(--bf),Inter,sans-serif}
.ep .top{position:absolute;top:34px;left:96px;right:96px;display:flex;justify-content:space-between;font:700 15px var(--bf),Inter;letter-spacing:3px;text-transform:uppercase;color:var(--muted)}
.ep .top b{color:var(--acc)}
.ep .foot{position:absolute;bottom:26px;left:96px;right:96px;display:flex;justify-content:space-between;font:600 15px var(--bf),Inter;color:var(--muted)}
.ep .k{font:800 18px var(--bf),Inter;letter-spacing:4px;text-transform:uppercase;color:var(--kc);margin-bottom:14px}
.ep h1{font-family:var(--hf);font-weight:var(--hw);font-size:78px;line-height:1.04;letter-spacing:var(--hl);text-transform:var(--hc);color:var(--ink)}
.ep h2{font-family:var(--hf);font-weight:var(--hw);font-size:54px;line-height:1.08;letter-spacing:var(--hl);text-transform:var(--hc);max-width:1320px;color:var(--ink)}
.ep em{font-style:normal;color:var(--acc)}
.ep .card{background:var(--card);border:var(--bd);border-radius:var(--r);box-shadow:var(--sh);padding:26px 30px}
.ep .num{font-family:var(--hf);font-weight:var(--hw);font-size:84px;line-height:1;letter-spacing:var(--hl);color:var(--ink)}
.ep .lbl{font:700 22px/1.3 var(--bf),Inter;color:var(--soft);margin-top:8px}
.ep .note{font:500 18px/1.4 var(--bf),Inter;color:var(--muted);margin-top:6px}
.ep .c1{color:var(--acc)}.ep .c2{color:var(--acc2)}.ep .c3{color:var(--acc3)}.ep .c4{color:var(--acc4)}
.ep .row{display:flex;gap:26px}
.ep .chip{display:inline-block;border-radius:999px;padding:7px 16px;font:700 17px var(--bf),Inter;background:var(--card);border:var(--bd);color:var(--soft);margin:0 8px 10px 0}
.ep .li{display:flex;gap:14px;align-items:flex-start;font:600 22px/1.35 var(--bf),Inter;margin:0 0 14px;color:var(--soft)}
.ep .li i{flex:none;width:34px;height:34px;border-radius:50%;background:var(--acc);color:var(--bg);font:900 19px/34px Inter;text-align:center;font-style:normal}
.ep .ev{display:flex;gap:18px;align-items:flex-start;margin:0 0 12px}
.ep .ev .tm{flex:none;width:190px;font:800 17px/1.3 Inter;color:var(--muted);text-align:right;padding-top:4px}
.ep .ev .dot{flex:none;width:16px;height:16px;border-radius:50%;background:var(--acc);margin-top:7px}
.ep .ev.they .dot{background:#25d366}
.ep .ev .tx{font:600 20px/1.35 var(--bf),Inter;color:var(--soft)}
.ep .ev.they .tx{color:var(--ink);font-weight:700}
.ep img.sh{border-radius:16px;box-shadow:0 26px 70px rgba(0,0,0,.35);display:block}
.ep .quote{font-family:var(--hf);font-weight:var(--hw);line-height:1.2;letter-spacing:var(--hl);color:var(--ink)}
.ep .quote:before{content:'\201C';color:var(--acc)}.ep .quote:after{content:'\201D';color:var(--acc)}
.ep .src{font:800 15px var(--bf),Inter;letter-spacing:3px;text-transform:uppercase;color:var(--acc2)}
.ep .bub{border-radius:18px;padding:14px 20px;font:600 20px/1.35 Inter;max-width:640px}
.ep .bub.them{background:#fff;color:#0d1636;border:1px solid rgba(0,0,0,.08)}
.ep .bub.us{background:#d9fdd3;color:#0a2a12;margin-left:auto}
.ep .bub small{display:block;font:600 15px/1.3 Inter;color:#4f5b7d;margin-top:6px}
"""


def pages(plan, F, S_, M, A, ed):
    """[(key, html)] in plan order, every page in the day's look."""
    th = ed['theme']; P = []; v = ed['no'] % 2; W = F[F['movesWindow']]

    def page(inner):
        return (f'<section class=ep style="{css_vars(th)}"><div class=top><span>Indi IT Solutions &middot; <b>WhatsApp ad leads</b></span><span>Edition {ed["no"]} &middot; {e(ed["dateShort"])}</span></div>'
                f'{inner}<div class=foot><span>From Manav\'s office, Indi IT Solutions &middot; a new edition every morning</span><span>@@PN@@</span></div></section>')
    wk = F['week']; far = sum(x['n'] for x in F['pipeline'] if x['stage'] in ('check', 'call', 'offer', 'invoice', 'won'))
    tiles = [(M['total'], 'leads from our WhatsApp ads', f"+{len(wk['newLeads'])} this week" if wk['newLeads'] else f"since {M['sinceShort']}", 'c1'),
             (far, 'owners at free check or beyond', f"{sum(x['week'] for x in F['pipeline'])} moved this week", 'c2'),
             (len(wk['pieces']), 'personal pieces this week', 'each made for one owner', 'c3'),
             (f"{M['frtMedian']} min" if M['frtMedian'] >= 1 else 'Under 1 min', 'typical first reply', f"{M['answered']} of {M['total']} answered", 'c4')]
    tl = ''.join(f'<div class=card style="padding:32px 30px"><div class="num {c}">{n}</div><div class=lbl>{l}</div><div class=note>{s}</div></div>' for n, l, s, c in tiles)
    contents = ''.join(f'<span class=chip>{e(x)}</span>' for x in ed['contents'])
    P.append(('e_open', page(f'''<div class=k style="margin-top:30px">Edition {ed['no']} &middot; {e(ed['weekday'])}</div><h1 style="max-width:1380px;font-size:{92 if len(strip(plan['headline'])) < 60 else 80}px">{plan['headline']}</h1>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:60px">{tl}</div>
<div style="margin-top:46px"><div class=k style="font-size:15px">In this edition</div>{contents}</div>''')))
    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'moves':
            when = 'Since yesterday' if F['movesWindow'] == 'day' else 'This week'
            mv = ''.join(f'<div class=card style="display:flex;gap:16px;align-items:center;padding:16px 24px;margin-bottom:12px"><b style="font:800 24px var(--bf),Inter">{e(x["who"])}</b><span class=note style="margin:0 0 0 auto">{e(x["txt"])}</span></div>' for x in W['stages'][:6]) \
                or '<div class=card><div class=lbl>Every conversation kept warm, every quiet lead on a plan</div></div>'
            cn = [(n, l) for n, l in [(len(W['newLeads']), 'new leads'), (W['them'], 'messages from owners'), (W['us'], 'replies from the team'), (len(W['pieces']), 'personal pieces made')] if n]
            cc = ''.join(f'<div class=card><div class="num c{i % 3 + 1}" style="font-size:64px">{n}</div><div class=lbl>{l}</div></div>' for i, (n, l) in enumerate(cn))
            chips = ''.join(f'<span class=chip>{e(kk)} &times; {n}</span>' for kk, n in list(W['pieceKinds'].items())[:8])
            P.append((k, page(f'''<div class=k>{when}</div><h2>{'Owners <em>moving forward</em>.' if W['stages'] else 'The team kept <em>every lead warm</em>.'}</h2>
<div class=row style="margin-top:34px;gap:40px"><div style="flex:1.1">{mv}</div><div style="flex:1"><div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{cc}</div><div style="margin-top:20px">{chips}</div></div></div>''')))
        elif t == 'insight':
            x = next(i for i in F['insights'] if i['id'] == s['id'])
            big = f'''<div style="flex:.8"><div class="num c1" style="font-size:140px">{x['big']}{e(x['unit'])}</div><div class=lbl style="font-size:25px">{e(x['bigLbl'])}</div>
<div style="margin-top:26px">{''.join(f'<div class=li><i>{j + 1}</i>{e(l)}</div>' for j, l in enumerate(x['lines']))}</div></div>'''
            chart = f'<div class=card style="flex:1.15;padding:34px 36px 26px">{chart_svg(x["chart"], 720, 380, anim=False)}</div>'
            P.append((k, page(f'''<div class=k>Pattern &middot; {e(x['kicker'])}</div><h2>{e(s.get('headline') or x['title'])}</h2><div class=row style="margin-top:36px;gap:46px;align-items:center">{big + chart if v else chart + big}</div>''')))
        elif t == 'market':
            m = next(x for x in F['markets'] if x['trade'] == s['id'])
            stats = ''.join(f'<div class=card><div class="num {c}" style="font-size:66px">{n:,}</div><div class=lbl>{l}</div></div>' for n, l, c in [(m['medianReviews'], 'reviews, typical top 3 business', 'c1'), (m['medianRating'], 'star rating, typical top 3', 'c2'), (m['checks'], f"Maps checks, {m['owners']} owners", 'c3')])
            hd = s.get('headline') or f"In {e(m['trade'])}, the Maps bar is <em>{m['medianReviews']:,} reviews</em>."
            P.append((k, page(f'''<div class=k>What the desk now knows &middot; {e(m['trade'])}</div><h2>{hd}</h2>
<div class=row style="margin-top:34px;gap:40px;align-items:flex-start"><div style="flex:.9;display:grid;gap:16px">{stats}<div>{''.join(f'<span class=chip>{e(c)}</span>' for c in m['cities'][:6])}</div></div>
<div class=card style="flex:1.1;padding:30px 34px 24px"><div class=note style="margin:0 0 6px">Reviews of the top 3 on Google Maps, "{e(m['query'])}"</div>{chart_svg(m['reviewsChart'], 660, 340, anim=False)}</div></div>''')))
        elif t == 'story':
            n = s.get('n', 1); st = S_['stories'][n - 1]; ev = st['events']
            evs = ''.join(f'<div class="ev {"they" if x["who"] == "them" else ""}"><div class=tm>{ist(x["at"])}</div><div class=dot></div><div class=tx>{("&ldquo;" + e(x["text"]) + "&rdquo;") if x["who"] == "them" else e(x["text"])}</div></div>' for x in ev)
            gaps = ''.join(f'<div class=card style="padding:18px 22px"><div class="num c{i + 1}" style="font-size:54px">{"".join(str(z) for z in gap_txt(ts(ev[b_]["at"]) - ts(ev[a]["at"])))}</div><div class=lbl style="font-size:19px">{e(lab)}</div></div>' for i, (a, b_, lab) in enumerate((st.get('gaps') or [])[:3]))
            why = ''.join(f'<div class=li><i>&#10003;</i>{e(w)}</div>' for w in st['why'])
            still = (A.get('estills') or {}).get(n)
            P.append((f'e_story{n}', page(f'''<div class=k>{e(st['kicker'])}</div><h2>{st['headline']}</h2>
<div class=row style="margin-top:28px;gap:40px"><div style="flex:1.3">{evs}</div><div style="flex:.85;display:grid;gap:16px;align-content:start">{gaps}<div class=card style="padding:20px 24px"><div class=k style="font-size:15px">{e(st.get('whyKicker') or 'Why they moved')}</div>{why}</div>
{f'<img class=sh src="{still}" style="width:100%;max-height:170px;object-fit:cover;object-position:top">' if still else ''}</div></div>''')))
        elif t == 'voices':
            q = s['quotes']
            qs = ''.join(f'<div style="margin-bottom:38px"><div class=quote style="font-size:{50 if len(q) == 1 else 38 if len(q) == 2 else 32}px">{e(x["text"])}</div><div class=src style="margin-top:12px">{e(x.get("context") or "An owner")} &middot; {ist(x["at"]).split(",")[0]}</div></div>' for x in q)
            P.append((k, page(f'<div class=k>In their own words</div><div style="margin-top:40px;max-width:1300px">{qs}</div><div class=note>Exact words from owners\' WhatsApp messages.</div>')))
        elif t == 'spotlight':
            sp = next(x for x in F['spots'] if x['url'] == s['doc']); im = A.get('spot') or {}
            pic = im.get('img') or im.get('still') or ''
            vis = f'<img class=sh src="{pic}" style="max-width:680px;max-height:640px;object-fit:contain">' if pic else ''
            P.append((k, page(f'''<div class=row style="gap:56px;align-items:center;height:100%"><div style="flex:1"><div class=k>Fresh from the desk &middot; {e(sp['kind'])}</div><h2>Made for <em>{e(sp['who'])}</em></h2>
<div class=lbl style="margin-top:20px;font-size:25px">{e(s.get('label') or re.sub(r'\s*\(.*?\)\s*$', '', sp['title']))}</div><div style="margin-top:22px"><span class=chip>Made {ist(sp['at']).split(',')[0]}</span><span class=chip>From live checks of their business</span>{'<span class=chip>Video, open it on the desk</span>' if im.get('video') else ''}</div></div>{vis}</div>''')))
        elif t == 'research':
            it = s['items']
            cards = ''.join(f'''<div class=card style="display:flex;flex-direction:column"><div class=src>{e(x['source'])} &middot; {nice_date(x['date'])}</div>
<div style="font-family:var(--hf);font-weight:var(--hw);font-size:28px;line-height:1.2;text-transform:var(--hc);color:var(--ink);margin:12px 0">{e(x['title'])}</div><div class=lbl style="font-weight:600;font-size:20px">{e(x['finding'])}</div>
<div style="margin-top:auto;padding-top:14px;border-top:2px solid var(--line);font:700 19px/1.3 var(--bf),Inter;color:var(--acc)">For our owners: {e(x['soWhat'])}</div><div class=note style="font-size:14px;word-break:break-all">{e(x['url'])}</div></div>''' for x in it)
            P.append((k, page(f'''<div class=k>The week in AI and search &middot; independent sources</div><h2>{s.get('headline') or 'What changed out there, <em>and what it means</em>.'}</h2>
<div style="display:grid;grid-template-columns:repeat({len(it)},1fr);gap:24px;margin-top:34px;align-items:stretch;height:560px">{cards}</div>''')))
        elif t == 'upgrades':
            it = s.get('items') or []; lr = s['learned']
            ups = ''.join(f'<div class=li><i>+</i>{e(x["text"])}</div>' for x in it)
            P.append((k, page(f'''<div class=k>Our system, getting stronger</div><h2>{s.get('headline') or 'New this week, and <em>learned today</em>.'}</h2>
<div class=row style="margin-top:34px;gap:46px;align-items:flex-start"><div style="flex:1">{ups}</div><div class=card style="flex:1"><div class=k style="font-size:15px">Learned today &middot; new in the playbook</div>
<div style="font-family:var(--hf);font-weight:var(--hw);font-size:28px;line-height:1.25;text-transform:var(--hc);color:var(--ink);margin-bottom:10px">&ldquo;{e(lr['t'])}&rdquo;</div><div class=note>{e(lr['mean'])}</div><div class=lbl style="font-size:20px">{e(lr['do'])}</div><div class="bub us" style="margin-top:14px;max-width:100%">{e(lr['en'])}</div></div></div>''')))
        elif t == 'pipeline':
            Pp = F['pipeline']; mx = max([x['n'] for x in Pp] or [1])
            wtag = lambda x: f'<span class=chip style="margin:0">+{x["week"]} this week</span>' if x['week'] else ''
            rows = ''.join(f'<div style="display:flex;align-items:center;gap:20px;margin-bottom:14px"><div style="width:300px;text-align:right;font:800 23px var(--bf),Inter;color:var(--soft)">{STAGE_LBL.get(x["stage"], x["stage"])}</div>'
                           f'<div style="height:34px;border-radius:17px;background:{"var(--acc)" if x["stage"] in ("invoice", "won") else "var(--acc2)" if x["stage"] in ("offer", "call", "check") else "var(--bar)"};width:{max(34, int(760 * x["n"] / mx))}px"></div>'
                           f'<b style="font:900 34px var(--hf)">{x["n"]}</b>{wtag(x)}</div>' for x in Pp)
            P.append((k, page(f'<div class=k>The pipeline today</div><h2>Where every owner <em>stands</em>.</h2><div class=card style="margin-top:34px;padding:34px 40px">{rows}</div>')))
        elif t == 'ahead':
            A2 = F['ahead']
            cols = [('Ready to start', 'Invoice sent', A2['invoices']), ('Looking at our offer', 'One clear price', A2['offers']), ('Free check', 'Proof before price', A2['checks'])]
            cc = ''.join(f'<div class=card style="flex:1"><div class=k style="font-size:15px">{a}</div><div class="num c{i + 1}">{len(nm)}</div><div class=note style="margin-bottom:12px">{b_}</div>{"".join(f"<div class=li>&#10003; {e(x)}</div>" for x in nm[:5])}</div>' for i, (a, b_, nm) in enumerate(cols) if nm)
            P.append((k, page(f'''<div class=k>What is ahead</div><h2>Next moves, <em>owner by owner</em>.</h2><div class=row style="margin-top:34px">{cc}</div>
<div class=card style="margin-top:22px;text-align:center"><div class=lbl style="margin:0"><b class=c1>{A2['talking']}</b> in a live conversation &middot; <b class=c2>{A2['plans']}</b> quiet leads with their next touch planned</div></div>''')))
        elif t == 'custom':
            ch = ''
            if s.get('chart'):
                x = next((i for i in F['insights'] if i['id'] == s['chart']), None)
                if x: ch = f'<div class=card style="flex:1;padding:30px 32px 22px">{chart_svg(x["chart"], 640, 360, anim=False)}</div>'
            P.append((k, page(f'''<div class=k>On request &middot; {e(s['kicker'])}</div><h2>{s['headline']}</h2><div class=row style="margin-top:40px;gap:46px;align-items:center"><div style="flex:1">{''.join(f'<div class=li style="font-size:26px"><i>{i + 1}</i>{e(p)}</div>' for i, p in enumerate(s['points']))}</div>{ch}</div>''')))
        elif t == 'topic':
            kick, headl, pts, kind = topic_parts(s['id'], M)
            vis = topic_visual(s['id'], kind, A, 700, 460, 0, anim=False)
            P.append((k, page(f'''<div class=k>{kick}</div><h2>{headl}</h2><div class=row style="margin-top:36px;gap:46px;align-items:flex-start"><div style="flex:1">{''.join(f'<div class=li><i>&#10003;</i>{e(p)}</div>' for p in pts)}</div>{vis}</div>''')))
    return P
