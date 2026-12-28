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
SEG_TYPES = ('moves', 'scorecard', 'decisions', 'insight', 'market', 'story', 'voices', 'spotlight', 'research', 'upgrades', 'pipeline', 'ahead', 'custom', 'topic')
SCK = ('open', 'qualify', 'diagnose', 'price', 'trust', 'close', 'calls', 'follow', 'lang', 'other')
STAGE_LBL = {'new': 'New', 'talking': 'Talking', 'follow': 'Follow-up plan', 'check': 'Free check', 'call': 'Call', 'offer': 'Offer out', 'invoice': 'Invoice, ready to start', 'won': 'Won'}
KEY_OF = {'scorecard': 'e_score', 'decisions': 'e_decide', 'moves': 'e_moves', 'market': 'e_market', 'voices': 'e_voices', 'spotlight': 'e_spot', 'research': 'e_research', 'upgrades': 'e_upgrades', 'pipeline': 'e_pipe', 'ahead': 'e_ahead'}


def S(k, i):
    st = (T.get(k) or {}).get('starts') or [0]
    if i < len(st): return LEAD + st[i]
    return LEAD + st[-1] + 1.5 * (i - len(st) + 1)


def last(k): return len((T.get(k) or {}).get('starts') or [0]) - 1


def dur(k, hold=1.1):
    """Scene length: the voice, then a calm hold so the last thing said can be read before the cut."""
    return round(LEAD + T[k]['dur'] + hold, 2)


STOP = set("""the and that this with from their they them have were what when your about into than then there which more most just been will
would could each also only over after before other some such these those ours yours for are was has its it's here owners owner""".split())


def toks(x):
    x = strip(x).lower().replace(',', '')
    return set(re.findall(r'\d+(?:\.\d+)?', x)), {w for w in re.findall(r"[a-z']{4,}", x) if w not in STOP}


def align(k, items, early=0.3, stagger=0.18):
    """When each picture should appear: the moment the voice starts the sentence that talks about it, a beat early.
    Items are matched to the narration's sentences in order (shared numbers count most, then shared words); items the voice
    does not name are spread evenly between their neighbours. Sentence start times are exact (each sentence is voiced alone)."""
    sents = (T.get(k) or {}).get('sents') or ['']; st = (T.get(k) or {}).get('starts') or [0]
    n, m = len(sents), len(items)
    if not m: return []
    S_ = [toks(x) for x in sents]; I_ = [toks(x) for x in items]
    sc = [[3 * len(I_[i][0] & S_[j][0]) + len(I_[i][1] & S_[j][1]) - 0.02 * abs(j - i * n / m) for j in range(n)] for i in range(m)]
    best = [[0.0] * n for _ in range(m)]; arg = [[0] * n for _ in range(m)]
    for i in range(m):
        run, ra = -1e9, 0
        for j in range(n):
            prev = 0.0 if i == 0 else best[i - 1][j]
            if i and prev > run: run, ra = prev, j
            best[i][j] = sc[i][j] + (run if i else 0.0); arg[i][j] = ra
    j = max(range(n), key=lambda x: best[m - 1][x]); pick = [0] * m
    for i in range(m - 1, -1, -1):
        pick[i] = j; j = arg[i][j] if i else j
    out, seen = [], {}
    for i, j in enumerate(pick):
        c = seen.get(j, 0); seen[j] = c + 1
        out.append(max(0.35, LEAD + st[j] - early + c * stagger))
    return out


def at(k, i, early=0.3):
    """A beat before sentence i is heard."""
    return max(0.35, S(k, i) - early)


def strip(s): return re.sub(r'<[^>]+>', '', str(s or ''))


def kin(htm, at, step=0.045):
    """Kinetic headline: each word rises in turn; <em> stays intact."""
    out, i = [], 0
    for tok in re.findall(r'<[^>]+>|[^<\s]+|\s+', htm):
        if tok.startswith('<') or tok.isspace(): out.append(tok); continue
        out.append(f'<span style="display:inline-block;{an("wordup", at + i * step, .55)}">{tok}</span>'); i += 1
    return ''.join(out)


def fmtn(v):
    return f'{v:,}' if isinstance(v, int) else (str(int(v)) if float(v).is_integer() else f'{v}')


def better(x):
    """True when this week beats last week (a lower first reply time is better)."""
    if x.get('prev') is None or x['now'] == x['prev']: return False
    return x['now'] < x['prev'] if x.get('unit') else x['now'] > x['prev']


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

# Manav, 28 Dec 2026: "leads and everything status can be done in different video and the research and advance information use
# and pattern can be in different, as right now length is increasing ... We need engaging video with little excitement not a
# same beat lazy video". Part 1 (status) and Part 2 (insights) are two short videos from one edition; the PDF holds both.
TRACK_B = {'insight', 'market', 'voices', 'research', 'upgrades'}
VIDEOS = {'status': ('Part 1', 'Leads and status'), 'insights': ('Part 2', 'Insights and research')}
WORDS_MAX = 420  # about three minutes of voice per video


def track_of(sg): return 'insights' if sg['type'] in TRACK_B else 'status'


def tracks(plan):
    """{'status': [keys], 'insights': [keys]} in plan order, each with its own title and close."""
    keys_of(plan); out = {'status': ['e_title', 'e_open'], 'insights': ['e_title2']}
    for sg in plan['segments']:
        k = sg['_key']; own = [k] + ([k + 'b'] if sg['type'] == 'story' else []) + (['e_apply'] if sg['type'] == 'research' else [])
        out[track_of(sg)] += own
    out['status'].append('e_close'); out['insights'].append('e_close2')
    return out


def keys_of(plan):
    """Scene keys in order (open and close frame every edition). Sets _key on each segment."""
    out = ['e_title', 'e_open']; ni = nc = 0
    for sg in plan['segments']:
        t = sg['type']
        if t == 'insight': ni += 1; sg['_key'] = f'e_ins{ni}'; out.append(sg['_key'])
        elif t == 'custom': nc += 1; sg['_key'] = f'e_custom{nc}'; out.append(sg['_key'])
        elif t == 'story': n = sg.get('n', 1); sg['_key'] = f'e_story{n}'; out += [f'e_story{n}', f'e_story{n}b']
        elif t == 'topic': sg['_key'] = f"e_topic_{sg.get('id')}"; out.append(sg['_key'])
        elif t == 'research': sg['_key'] = 'e_research'; out += ['e_research', 'e_apply']
        else: sg['_key'] = KEY_OF[t]; out.append(sg['_key'])
    out += ['e_close', 'e_title2', 'e_close2']
    return out


def auto_plan(F, stories, asks, editions):
    """A starting edition.json. The research items and the learned scenario must still be written by the session."""
    used = [i for ed in (editions or [])[-4:] for i in ed.get('insights', [])]
    fresh = [x['id'] for x in F['insights'] if x['id'] not in used] or [x['id'] for x in F['insights']]
    last_mk = [s.split(':', 1)[1] for ed in (editions or [])[-3:] for s in ed.get('segs', []) if s.startswith('market:')]
    mk = next((m['trade'] for m in F['markets'] if m['trade'] not in last_mk), None)
    last_spots = [ed.get('spot') for ed in (editions or [])[-6:]]
    sp = next((s for s in F['spots'] if s['url'] not in last_spots), None)
    segs = [{'type': 'scorecard'}, {'type': 'moves'}] + ([{'type': 'insight', 'id': fresh[0]}] if fresh else [])
    if stories.get('stories'): segs.append({'type': 'story', 'n': 1})
    if mk: segs.append({'type': 'market', 'id': mk})
    segs.append({'type': 'research', 'items': [{'title': '', 'source': '', 'url': '', 'date': '', 'finding': '', 'soWhat': '', 'use': '', 'leads': []}]})
    if sp: segs.append({'type': 'spotlight', 'doc': sp['url']})
    segs.append({'type': 'upgrades', 'items': [{'ref': u['hash'], 'text': ''} for u in F.get('upgrades', [])[:2]],
                 'learned': {'id': '', 'k': 'diagnose', 't': '', 'mean': '', 'do': '', 'en': ''}})
    segs.append({'type': 'ahead'})
    segs.append({'type': 'decisions', 'items': [{'title': '', 'why': '', 'impact': ''}]})
    for a in asks or []:
        for t in a.get('topics') or []: segs.append({'type': 'topic', 'id': t, 'ask': a['id']})
        if a.get('text'): segs.append({'type': 'custom', 'ask': a['id'], 'kicker': '', 'headline': '', 'points': [], 'say': ''})
    return {'headline': '', 'summary': ['', '', ''], 'closing': '', 'segments': segs}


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
        if not any(x.get('leads') for x in it): errs.append('research: put at least one finding to work on current leads (leads list), so it reaches their cards today')
        for j, x in enumerate(it):
            tag = f'research item {j + 1}'
            for k in ('title', 'source', 'url', 'date', 'finding', 'soWhat', 'use'):
                if not str(x.get(k) or '').strip(): errs.append(f'{tag}: {k} missing' + (' (how we use it with current and upcoming leads)' if k == 'use' else ''))
            if len(str(x.get('use', ''))) > 150: errs.append(f'{tag}: use 150 characters or less (it is spoken)')
            ls = x.get('leads') or []
            if not isinstance(ls, list) or len(ls) > 15: errs.append(f'{tag}: leads is a list of up to 15 lead ids it applies to now')
            for lid in ls if isinstance(ls, list) else []:
                if lid not in leads: errs.append(f'{tag}: lead {lid} not found')
                elif leads[lid].get('stage') == 'lost': errs.append(f'{tag}: lead {lid} is closed; apply findings to live leads only')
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
    # where leadership can help: decisions only leadership can make, each grounded in today's numbers
    for s in segs:
        if s.get('type') != 'decisions': continue
        it = s.get('items') or []
        if not 1 <= len(it) <= 3: errs.append('decisions: 1 to 3 items')
        for j, x in enumerate(it):
            for k2, n in (('title', 70), ('why', 200), ('impact', 90)):
                if not str(x.get(k2) or '').strip(): errs.append(f'decisions item {j + 1}: {k2} missing')
                elif len(x[k2]) > n: errs.append(f'decisions item {j + 1}: {k2} {n} characters or less')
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
    sm = plan.get('summary') or []
    if not isinstance(sm, list) or not 2 <= len(sm) <= 4: errs.append('edition: summary needs 2 to 4 takeaways (what leadership should know today, one plain sentence each)')
    for j, x in enumerate(sm if isinstance(sm, list) else []):
        if not str(x).strip() or len(str(x)) > 150: errs.append(f'summary {j + 1}: one plain sentence, 150 characters or less')
    if len(strip(plan.get('headline', ''))) > 80: errs.append('edition: headline 80 characters or less')
    if re.search(r'\b\d+(?:\.\d+)?x\b', strip(plan.get('headline', '')), re.I): errs.append('edition: headline in plain words, no shorthand like "2x" (say "twice as many owners moved forward")')
    texts = [('headline', plan.get('headline', ''), False, True), ('closing', plan.get('closing', ''), False, True)] + [(f'summary {j + 1}', str(x), False, True) for j, x in enumerate(plan.get('summary') or [])]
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
        if s.get('type') == 'decisions':
            for x in s.get('items') or []:
                for k2 in ('title', 'why', 'impact'):
                    if x.get(k2): texts.append((f'decisions {k2}', x[k2], False, True))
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
    keys_of(plan); N = {}
    W = F[F['movesWindow']]
    wk = F['week']; far = sum(x['n'] for x in F['pipeline'] if x['stage'] in ('check', 'call', 'offer', 'invoice', 'won'))
    hl = strip(plan['headline']).rstrip('.!?') + '.'
    tiles = [f"We have {M['total']} leads so far" + (f", {len(wk['newLeads'])} of them this week." if wk['newLeads'] else '.'),
             f"{far} owners are at a free check or beyond." if far else '',
             f"And the desk made {len(wk['pieces'])} personal pieces this week." if wk['pieces'] else '']
    mins = ed.get('minutes') or 'five'
    N['e_title'] = ("Good morning. This is the daily leadership report on the leads from our WhatsApp ads: business owners in the United States "
                    "asking about our SEO and AI search services. Part one: where every lead stands, in under three minutes.")
    N['e_title2'] = ("Part two of today's leadership report: insights. Patterns in how owners buy, the week's AI and search news, "
                     "and how our system got stronger.")
    N['e_close2'] = plan.get('sayClose') or (strip(plan.get('closing')) if plan.get('closing') else "That is today's edition. A new one comes tomorrow morning.")
    N['e_open'] = plan.get('sayOpen') or ' '.join(x for x in ["Today, in short.", hl] + [str(t).rstrip('.') + '.' for t in plan.get('summary') or []] if x)
    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'moves':
            when = 'Since yesterday' if F['movesWindow'] == 'day' else 'This week'
            bits = [f"{x['who']} is now {x['txt']}." for x in W['stages'][:3]]
            if W['newLeads']: bits.append(f"{len(W['newLeads'])} new {'lead' if len(W['newLeads']) == 1 else 'leads'} wrote in.")
            if W['them']: bits.append(f"Owners sent us {W['them']} messages, and the team replied with {W['us']}.")
            if W['pieces']: bits.append(f"The desk made {len(W['pieces'])} personal pieces for them.")
            N[k] = s.get('say') or (f"Here is what moved {when.lower()}. " + ' '.join(bits) if bits else f"{when}, the team kept every conversation warm.")
        elif t == 'insight': N[k] = s.get('say') or next(x for x in F['insights'] if x['id'] == s['id'])['say']
        elif t == 'scorecard':
            def said(x):
                v = 'under a minute' if x['unit'] and x['now'] < 1 else f"{fmtn(x['now'])}{' minutes' if x['unit'] else ''}"
                p = 'under a minute' if x['unit'] and (x['prev'] or 0) < 1 else f"{fmtn(x['prev'])}"
                return f"{x['label']}: {v}, against {p} the week before."
            key4 = [x for x in F['scorecard'] if x['label'] in ('New leads', 'Owners who wrote to us', 'Moved to a free check or beyond', 'Typical first reply')] or F['scorecard'][:4]
            N[k] = s.get('say') or 'This week against the week before. ' + ' '.join(said(x) for x in key4 if x['prev'] is not None)
        elif t == 'decisions':
            N[k] = s.get('say') or 'Where leadership can help. ' + ' '.join(f"{x['title'].rstrip('.')}. {x['why'].rstrip('.')}." for x in s['items'])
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
            N[k] = s.get('say') or ('The news this week. ' + ' '.join(f"{x['source']}: {x['title'].rstrip('.')}." for x in s['items']))  # the finding and what it means stay on screen
            nl = len({lid for x in s['items'] for lid in x.get('leads') or []})
            N['e_apply'] = s.get('sayUse') or ('How we put it to work. ' + ' '.join(x['use'].rstrip('.') + '.' for x in s['items'])
                                               + (f" Today {nl} current {'lead gets' if nl == 1 else 'leads get'} this guidance on {'its card' if nl == 1 else 'their cards'}, so every reply and every piece we make uses it." if nl else ''))
        elif t == 'upgrades':
            lr = s['learned']; it = s.get('items') or []
            N[k] = s.get('say') or ((('New in our system this week. ' + ' '.join(x['text'].rstrip('.') + '.' for x in it[:2]) + ' ') if it else '')
                                    + f"And today the team learned a new reply, for when an owner says: {lr['t'].rstrip('.?')}."
                + (lambda g: f" So far: {g['skills']} new {'reply' if g['skills'] == 1 else 'replies'} learned, {g['findings']} findings used, {g['cards']} lead cards guided." if g else '')(ed.get('tally')))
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
    N['e_close'] = "That is the status for today. Part two, insights and research, is the next video."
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
@keyframes push{from{transform:scale(1)}to{transform:scale(1.025)}}
@keyframes sweep{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
"""

GRAIN = ('<svg id=grain xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><filter id=n><feTurbulence type=fractalNoise baseFrequency=".9" numOctaves="2" stitchTiles=stitch/>'
         '<feColorMatrix type=saturate values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>')

FIT = r"""<script>
/* Nothing may spill past the frame or under the captions: shrink the scene evenly if its content is taller or wider than the room. */
(function(){const f=document.getElementById('fit');if(!f)return;const roomH=1080-120-170,roomW=1920-240;
 let z=Math.min(1,roomH/Math.max(1,f.scrollHeight),roomW/Math.max(1,f.scrollWidth));
 for(const a of f.querySelectorAll('.abs')){const b=a.offsetTop+a.offsetHeight;if(b>1080-170)z=Math.min(z,(1080-170)/b);}
 if(z<0.999){f.style.zoom=z;}})();
</script>"""
SEEK = r"""<script>
window.__seek=function(t){
 for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}
 for(const e of document.querySelectorAll('.cnt')){const t0=+e.dataset.t0,d=+e.dataset.d,to=+e.dataset.to;let p=Math.min(1,Math.max(0,(t-t0)/d));p=1-Math.pow(1-p,3);const v=to*p;e.textContent=e.dataset.pre+(+e.dataset.dec?v.toFixed(+e.dataset.dec):Math.round(v)).toLocaleString('en-US')+e.dataset.suf}
 for(const e of document.querySelectorAll('#cap span')){e.style.display=(t>=+e.dataset.a&&t<+e.dataset.b)?'inline-block':'none'}
};
</script>"""


ENTERS = ['rise', 'slide', 'zoomout', 'blur', 'wipe', 'left', 'wipeup', 'up']


def vbase(key, body, D, ed, idx=0, tot=1):
    th = THEMES[ed['theme']]
    enter = ENTERS[sum(map(ord, key)) % len(ENTERS)] if key not in ('e_title', 'e_title2') else th['enter']
    caps = ''
    st = T[key]['starts']; ss = T[key]['sents']
    for i, s in enumerate(ss):
        t0 = LEAD + st[i]; t1 = (LEAD + st[i + 1]) if i + 1 < len(st) else D - 0.5  # the last line stays up through the hold
        caps += f'<span data-a="{t0:.2f}" data-b="{t1:.2f}" style="display:none">{e(s)}</span>'
    motif = th['motif'].replace('VAR_D', f'{D}s').replace('VAR_NO', str(ed['no']))
    bgc = th['v']['bg'] if th['v']['bg'].startswith('#') else ('#0a0f1f' if th['dark'] else '#fbf6ee')
    si = (ed.get('sections') or {}).get(key)
    sec = (f'<div class=prog style="align-items:center;gap:14px"><span style="font:700 19px var(--bf),Inter;letter-spacing:2px;color:var(--muted);text-transform:uppercase;max-width:860px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'
           + f'{si[0]} of {si[1]} &middot; {e(si[2])}</span></div>') if si else ''
    return f'''<!doctype html><html><head><meta charset=utf-8><style>:root{{{css_vars(ed['theme'])}}}{BASE_CSS}</style></head><body class="{'dark' if th['dark'] else 'light'}">
<div id=bg>{motif}</div>{GRAIN}
<div class=brand>Indi IT Solutions &middot; <b>Daily leadership report</b></div>{sec}
<div id=stage style="animation:{enter} .6s cubic-bezier(.2,.8,.2,1) 0s both"><div id=fit style="transform-origin:50% 40%;animation:push {D:.2f}s linear both">{body}</div></div>
<div style="position:absolute;top:0;bottom:0;left:0;width:100%;background:linear-gradient(90deg,transparent,var(--acc),transparent);opacity:.55;pointer-events:none;animation:sweep .55s cubic-bezier(.6,0,.2,1) 0s both"></div>
<div id=cap>{caps}</div>
<div style="position:absolute;inset:0;background:{bgc};pointer-events:none;animation:out .45s linear 0s both"></div>
<div style="position:absolute;inset:0;background:{bgc};pointer-events:none;animation:fade .4s linear {D - 0.4:.2f}s both"></div>
{FIT}{SEEK}</body></html>'''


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
                fs = 20 if n > 6 else 24; per = max(6, int(gap / (fs * 0.56)))  # labels wrap to two lines inside their own column
                words, lines = str(lab[i]).split(), ['']
                for wd in words:
                    if len(lines[-1]) + len(wd) + 1 > per and lines[-1]: lines.append(wd)
                    else: lines[-1] = (lines[-1] + ' ' + wd).strip()
                lines = lines[:2]; lines[-1] = lines[-1][:per]
                out.append(f'<text x="{x + bw / 2:.1f}" y="{base + 32:.1f}" text-anchor="middle" style="font:700 {fs}px var(--bf),Inter;fill:var(--soft)">'
                           + ''.join(f'<tspan x="{x + bw / 2:.1f}" dy="{0 if j == 0 else fs * 1.15:.0f}">{e(t)}</tspan>' for j, t in enumerate(lines)) + '</text>')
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
        if anim: return f'<div style="position:relative;width:{bw}px;height:{bh}px;flex:none;{an("zoomin", at, .6)}"><div id=ov data-t0="{at + .5:.2f}" style="position:absolute;inset:0;border-radius:18px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div></div>'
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

    wk = F['week']
    for k, tr in (('e_title', 'status'), ('e_title2', 'insights')):
        D = dur(k, 1.4); part, name = VIDEOS[tr]
        ti = align(k, ['leadership report whatsapp ads', 'business owners united states seo ai search', 'part where every lead stands minutes'] if tr == 'status' else ['part two leadership report insights', 'patterns owners buy news', 'system stronger'])
        items = (ed.get('contentsBy') or {}).get(tr) or ed['contents']
        agenda = ''.join(f'<div style="display:flex;gap:16px;align-items:baseline;margin-bottom:12px;{an("left", ti[2] + i * .08, .35)}"><span style="flex:none;width:38px;font:800 22px Inter;color:var(--acc)">{i + 1:02d}</span>'
                         f'<span style="font:600 27px/1.25 var(--bf),Inter;color:var(--soft)">{e(c)}</span></div>' for i, c in enumerate(items))
        b = f'''<div class=abs style="left:120px;top:150px;width:1060px">
<div style="font:800 24px var(--bf),Inter;letter-spacing:8px;color:var(--muted);{an('fade', .15, .4)}">INDI IT SOLUTIONS &middot; DAILY LEADERSHIP REPORT</div>
<div style="display:inline-block;margin-top:26px;padding:10px 22px;border-radius:999px;background:var(--acc);color:var(--bg);font:900 26px var(--bf),Inter;letter-spacing:3px;{an('pop', .2, .45)}">{part.upper()}</div>
<h1 style="font-size:{140 if tr == 'status' else 124}px;margin-top:18px">{kin(name.replace(' and ', ' and <em>', 1) + '</em>', .3, .06)}</h1>
<div class=lbl style="font-size:32px;line-height:1.35;margin-top:24px;max-width:1000px;{an('up', ti[1], .5)}">Leads from our WhatsApp ads: business owners in the United States who asked about our SEO and AI search services.</div>
<div class=row style="margin-top:38px;gap:14px;flex-wrap:wrap;{an('fade', ti[1] + .4, .4)}"><span class=chip>Edition {ed['no']}</span><span class=chip>{e(ed['weekday'])}</span><span class=chip>Data as of {e(ed.get('dataAt') or '')} India time</span><span class=chip>Prepared by the inside sales team</span></div></div>
<div class="abs card" style="right:120px;top:150px;width:560px;padding:30px 34px;{an('right', ti[2] - .3, .5)}"><div class=k style="font-size:19px">In this video</div>{agenda}</div>'''
        out[k] = (b, D)

    k = 'e_open'; D = dur(k, 1.8)
    sm = plan.get('summary') or []
    to = align(k, ['today short', strip(plan['headline'])] + [str(x) for x in sm])
    tiles = [(M['total'], 'leads from our WhatsApp ads', f"+{len(wk['newLeads'])} this week" if wk['newLeads'] else 'US business owners', 'c1'),
             (far, 'owners at a free check or beyond', f"{sum(x['week'] for x in F['pipeline'])} moved there this week", 'c2'),
             (M['answered'], f"of {M['total']} answered", 'first reply ' + ('under 1 minute' if M['frtMedian'] < 1 else f"about {M['frtMedian']} minutes"), 'c3')]
    cards = ''.join(f'<div class=card style="padding:22px 30px;{an("pop", to[1] + .4 + i * .15, .5)}"><div class="num {c}" style="font-size:76px">{cnt(n, to[1] + .5 + i * .15, .8)}</div>'
                    f'<div class=lbl style="font-size:23px">{l}</div><div class=note style="font-size:19px;margin-top:2px">{sub}</div></div>' for i, (n, l, sub, c) in enumerate(tiles))
    pts = ''.join(f'<div class=li style="font-size:31px;{an("left", to[2 + i], .5)}"><i>{i + 1}</i>{e(str(x))}</div>' for i, x in enumerate(sm))
    b = f'''<div class=k style="{an('fade', .3)}">Today, in short</div><h2 style="font-size:66px">{kin(plan['headline'], max(.4, to[1] - .1))}</h2>
<div class=row style="margin-top:40px;gap:56px;align-items:flex-start"><div style="flex:1">{pts}</div><div style="width:470px;display:grid;gap:18px">{cards}</div></div>'''
    out[k] = (b, D)

    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'scorecard':
            D = dur(k, 1.6); SCd = F['scorecard']; tsc = align(k, [x['label'] for x in SCd])
            tiles = ''
            for i, x in enumerate(SCd):
                low = x['unit'] and x['now'] < 1
                big = 'Under 1' if low else cnt(x['now'], tsc[i] + .1, .9, dec=1 if isinstance(x['now'], float) and not float(x['now']).is_integer() else 0)
                up = better(x)
                tiles += (f'<div class=card style="padding:24px 30px;{an("pop", tsc[i], .5)}"><div class=lbl style="margin:0 0 6px;font-size:23px">{e(x["label"])}</div>'
                          f'<div style="display:flex;align-items:baseline;gap:14px"><div class="num c{i % 4 + 1}" style="font-size:84px">{big}</div><div class=lbl style="margin:0;font-size:26px">{e(x["unit"].strip())}</div>'
                          + (f'<div style="margin-left:auto;font:900 34px Inter;color:#22c55e">&#9650;</div>' if up else '') + '</div>'
                          f'<div class=note style="font-size:21px">The week before: {"under 1" if x["unit"] and (x["prev"] or 0) < 1 else fmtn(x["prev"])}{e(x["unit"])}</div></div>')
            b = f'''<div class=k style="{an('fade', .3)}">The weekly scorecard</div><h2>{kin('This week, <em>against the week before</em>.', .4)}</h2>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:44px">{tiles}</div>'''
            out[k] = (b, D)
        elif t == 'decisions':
            D = dur(k, 1.8); it = s['items']; td = align(k, [x['title'] + ' ' + x['why'] for x in it])
            cards = ''.join(f'''<div class=card style="display:flex;flex-direction:column;{an('up', td[i], .55)}"><div class="num c{i + 1}" style="font-size:54px">{i + 1}</div>
<div style="font-family:var(--hf);font-weight:var(--hw);font-size:38px;line-height:1.15;text-transform:var(--hc);color:var(--ink);margin:12px 0 14px">{e(x['title'])}</div>
<div class=lbl style="font-size:25px;font-weight:600">{e(x['why'])}</div><div style="margin-top:auto;padding-top:18px"><span class=chip style="background:var(--acc);color:var(--bg);border:none;margin:0">{e(x['impact'])}</span></div></div>''' for i, x in enumerate(it))
            b = f'''<div class=k style="{an('fade', .3)}">Where leadership can help</div><h2>{kin(s.get('headline') or 'Decisions that would <em>move us faster</em>.', .4)}</h2>
<div style="display:grid;grid-template-columns:repeat({len(it)},1fr);gap:28px;margin-top:44px;align-items:stretch;min-height:480px">{cards}</div>'''
            out[k] = (b, D)
        elif t == 'moves':
            D = dur(k); when = 'Since yesterday' if F['movesWindow'] == 'day' else 'This week'
            mv = W['stages'][:5]
            cnts = [(n, l) for n, l in [(len(W['newLeads']), 'new leads'), (W['them'], 'messages from owners'), (W['us'], 'replies from the team'), (len(W['pieces']), 'personal pieces made')] if n]
            tm = align(k, [f"{x['who']} {x['txt']}" for x in mv] + [f"{n} {l}" for n, l in cnts])
            tr, tc = tm[:len(mv)], tm[len(mv):]
            rows = ''.join(f'<div class=card style="padding:20px 28px;margin-bottom:16px;display:flex;gap:20px;align-items:center;{an("left", tr[i], .5)}">'
                           f'<div style="flex:none;width:16px;height:16px;border-radius:50%;background:var(--acc{"" if i == 0 else "2"})"></div>'
                           f'<div style="font:800 32px/1.2 var(--bf),Inter">{e(x["who"])}</div><div class=note style="font-size:24px;margin-left:auto">{e(x["txt"])}</div></div>' for i, x in enumerate(mv))
            if not mv: rows = f'<div class=card style="{an("left", at(k, 0), .5)}"><div class=lbl>Every conversation kept warm, every quiet lead on a plan</div></div>'
            cc = ''.join(f'<div class=card style="padding:20px 26px;{an("pop", tc[i], .5)}"><div class="num c{i % 3 + 1}" style="font-size:78px">{cnt(n, tc[i] + .1, .9)}</div><div class=lbl style="font-size:23px">{l}</div></div>' for i, (n, l) in enumerate(cnts))
            chips = ''.join(f'<span class=chip style="{an("fade", (tc[-1] if tc else at(k, 0)) + .3 + i * .1, .4)}">{e(kd)} &times; {n}</span>' for i, (kd, n) in enumerate(list(W['pieceKinds'].items())[:6]))
            left = f'<div style="flex:1.15">{rows}</div>'; right = f'<div style="flex:1"><div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">{cc}</div><div style="margin-top:24px">{chips}</div></div>'
            b = f'''<div class=k style="{an('fade', .3)}">{when}</div><h2>{kin('Owners <em>moving forward</em>.' if mv else 'The team kept <em>every lead warm</em>.', .4)}</h2>
<div class=row style="margin-top:44px;gap:50px">{left + right if v else right + left}</div>'''
            out[k] = (b, D)
        elif t == 'insight':
            D = dur(k); x = next(i for i in F['insights'] if i['id'] == s['id']); vv = (v + int(k[-1])) % 2
            ti = align(k, [f"{x['big']} {x['bigLbl']}"] + x['lines'])
            big = f'''<div style="flex:.8"><div class="num c1" style="font-size:190px;{an('pop', ti[0], .6)}">{cnt(x['big'], ti[0] + .1, 1.0, suf=x['unit'], dec=1 if isinstance(x['big'], float) else 0)}</div>
<div class=lbl style="font-size:30px;max-width:620px;{an('up', ti[0] + .2, .5)}">{e(x['bigLbl'])}</div>
<div style="margin-top:36px">{''.join(f'<div class=li style="font-size:27px;{an("left", ti[j + 1], .5)}"><i>{j + 1}</i>{e(l)}</div>' for j, l in enumerate(x['lines']))}</div></div>'''
            chart = f'<div class=card style="flex:1.2;padding:40px 44px 30px;{an("zoomin", max(.4, ti[0] - .5), .6)}">{chart_svg(x["chart"], 900, 470, ti[0])}</div>'
            b = f'''<div class=k style="{an('fade', .3)}">Pattern &middot; {e(x['kicker'])}</div><h2>{kin(e(s.get('headline') or x['title']), .4)}</h2>
<div class=row style="margin-top:46px;gap:60px;align-items:center">{big + chart if vv else chart + big}</div>'''
            out[k] = (b, D)
        elif t == 'market':
            D = dur(k); m = next(x for x in F['markets'] if x['trade'] == s['id'])
            tk = align(k, [f"{m['medianReviews']} reviews", f"{m['medianRating']} star rating", f"{m['checks']} checks {m['owners']} owners", 'areas cities'])
            stats = [(m['medianReviews'], 'reviews, typical top 3 business', 'c1'), (m['medianRating'], 'star rating, typical top 3', 'c2'), (m['checks'], f"Maps checks for {m['owners']} owners", 'c3')]
            sc = ''.join(f'<div class=card style="padding:22px 30px;{an("pop", tk[i], .5)}"><div class="num {c}" style="font-size:86px">{cnt(n, tk[i] + .1, .9, dec=1 if isinstance(n, float) else 0)}</div><div class=lbl style="font-size:23px">{l}</div></div>' for i, (n, l, c) in enumerate(stats))
            cities = ''.join(f'<span class=chip style="{an("fade", tk[3] + .1 * i, .4)}">{e(c)}</span>' for i, c in enumerate(m['cities'][:6]))
            ch = f'<div class=card style="flex:1;padding:36px 40px 28px;{an("zoomin", max(.4, tk[0] - .4), .6)}"><div class=note style="margin-bottom:6px">Reviews of the top 3 on Google Maps, "{e(m["query"])}"</div>{chart_svg(m["reviewsChart"], 760, 380, tk[0])}</div>'
            info = f'<div style="flex:.95"><div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{sc}</div><div style="margin-top:22px">{cities}</div></div>'
            hd = s.get('headline') or f"In {e(m['trade'])}, the Maps bar is <em>{m['medianReviews']:,} reviews</em>."
            b = f'''<div class=k style="{an('fade', .3)}">What the desk now knows &middot; {e(m['trade'])}</div><h2>{kin(hd, .4)}</h2>
<div class=row style="margin-top:40px;gap:50px;align-items:flex-start">{info + ch if v else ch + info}</div>'''
            out[k] = (b, D)
        elif t == 'story':
            n = s.get('n', 1); st = S_['stories'][n - 1]
            k = f'e_story{n}'; D = dur(k); ev = st['events']; nS = len(T[k]['starts'])
            times = align(k, [x['text'] for x in ev], stagger=.35)
            gaps = ''
            for gi, (a, bb, lab) in enumerate((st.get('gaps') or [])[:3]):
                gv, suf = gap_txt(ts(ev[bb]['at']) - ts(ev[a]['at'])); tg = times[bb] + .15
                gaps += f'<div class=card style="padding:22px 30px;{an("right", tg, .5)}"><div class="num c{gi + 1}" style="font-size:84px">{cnt(gv, tg + .1, .8, suf=suf, dec=1 if isinstance(gv, float) else 0)}</div><div class=lbl style="font-size:24px">{e(lab)}</div></div>'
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
<div class=row style="margin-top:30px;gap:54px">{left}<div style="width:520px;display:grid;gap:22px;align-content:start">{gaps}<div class=note style="{an('fade', at(k, 0) + .6)}">Real messages from the chat, India time.</div></div></div>'''
            out[k] = (b, D)
            k = f'e_story{n}b'; D = dur(k)
            tw = align(k, list(st['why']) + list(st.get('badges') or []) + ['video'])
            wl = ''.join(f'<div class=li style="font-size:33px;{an("left", tw[i], .5)}"><i>&#10003;</i>{e(tx)}</div>' for i, tx in enumerate(st['why']))
            badges = ''.join(f'<span class=chip style="background:var(--acc{"" if i == 0 else i + 1});color:var(--bg);border:none;font-size:24px;{an("pop", tw[len(st['why']) + i], .5)}">{e(x)}</span>' for i, x in enumerate(st.get('badges') or []))
            vid = A.get('evid', {}).get(n)
            box = (f'<div style="position:relative;width:{vid["bw"]}px;height:{vid["bh"]}px;flex:none;{an("zoomin", min(tw[-1], at(k, 1)), .6)}"><div id=ov data-t0="{min(tw[-1], at(k, 1)) + .5:.2f}" style="position:absolute;inset:0;border-radius:24px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div>'
                   f'<span class=chip style="position:absolute;left:-20px;top:-24px;background:#ef4444;color:#fff;border:none;z-index:3">&#9654; {e(st.get("videoLabel") or "THEIR VIDEO")}</span></div>') if vid else ''
            b = f'''<div class=k style="{an('fade', .3)}">{e(st.get('whyKicker') or 'Why they moved')}</div><h2>{kin(st.get('whyHeadline') or 'They saw <em>their own business</em>, not a brochure.', .4)}</h2>
<div class=row style="margin-top:50px;gap:70px;align-items:flex-start"><div style="flex:1">{wl}<div style="margin-top:24px">{badges}</div></div>{box}</div>'''
            out[k] = (b, D)
        elif t == 'voices':
            D = dur(k, 1.8); q = s['quotes']; tq = align(k, [x['text'] for x in q])
            qs = ''.join(f'''<div style="{an('up', tq[i], .6)};margin-bottom:60px"><div class=quote style="font-size:{76 if len(q) == 1 else 58 if len(q) == 2 else 44}px">{e(x['text'])}</div>
<div class=src style="margin-top:14px">{e(x.get('context') or 'An owner')} &middot; {ist(x['at']).split(',')[0]}</div></div>''' for i, x in enumerate(q))
            b = f'''<div class=k style="{an('fade', .3)}">In their own words</div><div style="margin-top:70px;max-width:1560px">{qs}</div>
<div class=note style="{an('fade', tq[0] + .6)}">Exact words from owners' WhatsApp messages.</div>'''
            out[k] = (b, D)
        elif t == 'spotlight':
            D = dur(k); sp = next(x for x in F['spots'] if x['url'] == s['doc']); im = A.get('spot') or {}
            if im.get('video'):
                vis = f'<div style="position:relative;width:{im["bw"]}px;height:{im["bh"]}px;flex:none;{an("zoomin", at(k, 0) + .3, .6)}"><div id=ov data-t0="{at(k, 0) + .8:.2f}" style="position:absolute;inset:0;border-radius:22px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.5)"></div></div>'
            elif im.get('img'):
                vis = f'<div style="flex:none;width:{im["bw"]}px;height:{im["bh"]}px;overflow:hidden;border-radius:18px;box-shadow:0 40px 100px rgba(0,0,0,.45);{an("zoomin", at(k, 0) + .3, .6)}"><img src="{im["img"]}" style="width:100%;display:block;animation:kb {D}s linear both"></div>'
            else: vis = ''
            when = ist(sp['at']).split(',')[0]
            txt = f'''<div style="flex:1"><div class=k style="{an('fade', .3)}">Fresh from the desk &middot; {e(sp['kind'])}</div>
<h2 style="font-size:64px">{kin(f"Made for <em>{e(sp['who'])}</em>", .5)}</h2>
<div class=lbl style="font-size:30px;margin-top:24px;{an('up', at(k, 0) + .8, .5)}">{e(s.get('label') or re.sub(r'\s*\(.*?\)\s*$', '', sp['title']))}</div>
<div style="margin-top:30px">{''.join(f'<span class=chip style="{an("pop", at(k, 0) + 1.2 + i * .25, .5)}">{e(c)}</span>' for i, c in enumerate([f'Made {when}', 'From live checks of their business', 'Spanish' if sp.get('lang') == 'ES' else 'Personal, one owner']))}</div></div>'''
            b = f'<div class=row style="gap:70px;align-items:center;height:100%">{txt + vis if v else vis + txt}</div>'
            out[k] = (b, D)
        elif t == 'research':
            D = dur(k, 3.0); it = s['items']; tr = align(k, [f"{x['source']} {x['title']} {x['finding']}" for x in it])
            cards = ''.join(f'''<div class=card style="padding:30px 34px;display:flex;flex-direction:column;{an('up', tr[i], .6)}">
<div class=src>{e(x['source'])} &middot; {nice_date(x['date'])}</div><div style="font-family:var(--hf);font-weight:var(--hw);font-size:34px;line-height:1.18;letter-spacing:var(--hl);text-transform:var(--hc);margin:14px 0;color:var(--ink)">{e(x['title'])}</div>
<div class=lbl style="font-size:24px;font-weight:600">{e(x['finding'])}</div><div style="margin-top:auto;padding-top:18px;border-top:2px solid var(--line);font:700 23px/1.3 var(--bf),Inter;color:var(--acc)">For our owners: {e(x['soWhat'])}</div></div>''' for i, x in enumerate(it))
            b = f'''<div class=k style="{an('fade', .3)}">The week in AI and search &middot; independent sources</div><h2>{kin(s.get('headline') or 'What changed out there, <em>and what it means</em>.', .4)}</h2>
<div style="display:grid;grid-template-columns:repeat({len(it)},1fr);gap:28px;margin-top:40px;align-items:stretch;height:560px">{cards}</div>'''
            out[k] = (b, D)
            k = 'e_apply'; D = dur(k, 1.8); names = ed.get('leadNames') or {}
            ta = align(k, [x['use'] for x in it])
            def chips(x, t0):
                ls = [names.get(l, 'An owner') for l in x.get('leads') or []]
                more = f'<span class=chip style="{an("fade", t0 + .5, .4)}">+{len(ls) - 4} more</span>' if len(ls) > 4 else ''
                return (''.join(f'<span class=chip style="font-size:19px;{an("pop", t0 + .35 + j * .12, .4)}">{e(n)}</span>' for j, n in enumerate(ls[:4])) + more) if ls else                     f'<span class=note style="{an("fade", t0 + .35, .4)}">For every new lead from today</span>'
            rows = ''.join(f'''<div class=card style="display:grid;grid-template-columns:360px 1fr 560px;gap:34px;align-items:center;padding:24px 32px;margin-bottom:18px;{an('left', ta[i], .5)}">
<div><div class=src>{e(x['source'])}</div><div style="font:800 24px/1.25 var(--hf);text-transform:var(--hc);color:var(--ink);margin-top:8px">{e(x['title'])}</div></div>
<div style="font:700 25px/1.32 var(--bf),Inter;color:var(--soft)"><span style="color:var(--acc)">&#10140;&nbsp;</span>{e(x['use'])}</div>
<div>{chips(x, ta[i])}</div></div>''' for i, x in enumerate(it))
            nl = len({lid for x in it for lid in x.get('leads') or []})
            badge = (f'<div class=card style="position:absolute;right:120px;top:118px;padding:16px 26px;text-align:right;{an("pop", LEAD + T[k]["starts"][-1] - .3, .5)}">'
                     f'<div class="num c1" style="font-size:64px">{cnt(nl, LEAD + T[k]["starts"][-1] - .2, .8)}</div><div class=lbl style="margin:0;font-size:20px">lead cards guided from today</div></div>') if nl else ''
            b = f'''<div class=k style="{an('fade', .3)}">Research, put to work</div><h2>{kin('From news to <em>our next reply</em>.', .4)}</h2>{badge}
<div style="margin-top:38px">{rows}</div>'''
            out[k] = (b, D)
        elif t == 'upgrades':
            D = dur(k, 1.8); it = s.get('items') or []; lr = s['learned']; g = ed.get('tally') or {}
            tu = align(k, [x['text'] for x in it] + [lr['t'], lr['do']] + (['since editions began learned replies findings cards'] if g else []))
            tally = (f'<div class=k style="font-size:18px;margin-top:34px;{an("fade", tu[-1], .4)}">Getting stronger, since edition {g['from']}</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">'
                     + ''.join(f'<div class=card style="padding:16px 20px;{an("pop", tu[-1] + .15 * j, .5)}"><div class="num c{j + 1}" style="font-size:56px">{cnt(n, tu[-1] + .15 * j + .1, .8)}</div><div class=lbl style="font-size:19px">{l}</div></div>'
                               for j, (n, l) in enumerate([(g['skills'], 'new replies learned'), (g['findings'], 'research findings used'), (g['cards'], 'lead cards guided')])) + '</div>') if g else ''
            ups = ''.join(f'<div class=li style="font-size:29px;{an("left", tu[i], .5)}"><i>&#43;</i>{e(x["text"])}</div>' for i, x in enumerate(it))
            learn = f'''<div class=card style="flex:1;{an('zoomin', tu[-2], .6)}"><div class=k style="font-size:20px">Learned today &middot; new in the playbook</div>
<div style="font-family:var(--hf);font-weight:var(--hw);font-size:36px;line-height:1.2;text-transform:var(--hc);color:var(--ink);margin-bottom:14px">&ldquo;{e(lr['t'])}&rdquo;</div><div class=note style="font-size:22px;margin-bottom:12px">{e(lr['mean'])}</div>
<div class=lbl style="font-size:24px">{e(lr['do'])}</div><div class="bub us" style="margin:18px 0 0;max-width:100%;font-size:22px">{e(lr['en'])}</div></div>'''
            b = f'''<div class=k style="{an('fade', .3)}">Our system, getting stronger</div><h2>{kin(s.get('headline') or 'New this week, and <em>learned today</em>.', .4)}</h2>
<div class=row style="margin-top:44px;gap:56px;align-items:flex-start"><div style="flex:1">{ups or '<div class=lbl>Every lead worked on the desk</div>'}{tally}</div>{learn}</div>'''
            out[k] = (b, D)
        elif t == 'pipeline':
            D = dur(k); P = F['pipeline']; mx = max([x['n'] for x in P] or [1]); rows = ''
            tp = align(k, [STAGE_LBL.get(x['stage'], x['stage']) + ' ' + str(x['n']) for x in P], stagger=.15)
            for i, x in enumerate(P):
                tx = tp[i]
                col = 'var(--acc)' if x['stage'] in ('invoice', 'won') else 'var(--acc2)' if x['stage'] in ('offer', 'call', 'check') else 'var(--bar)'
                rows += (f'<div style="display:flex;align-items:center;gap:24px;margin-bottom:18px;{an("left", tx, .5)}"><div style="width:330px;text-align:right;font:800 28px var(--bf),Inter;color:var(--soft)">{STAGE_LBL.get(x["stage"], x["stage"])}</div>'
                         f'<div style="height:44px;border-radius:22px;background:{col};width:{max(44, int(900 * x["n"] / mx))}px;transform-origin:left;{an("growx", tx + .1, .6)}"></div>'
                         f'<div class=num style="font-size:48px">{x["n"]}</div>' + (f'<span class=chip style="margin:0;background:var(--acc);color:var(--bg);border:none">+{x["week"]} this week</span>' if x['week'] else '') + '</div>')
            b = f'''<div class=k style="{an('fade', .3)}">The pipeline today</div><h2>{kin('Where every owner <em>stands</em>.', .4)}</h2><div class=card style="margin-top:44px;padding:40px 50px">{rows}</div>'''
            out[k] = (b, D)
        elif t == 'ahead':
            D = dur(k); A2 = F['ahead']
            nl = lambda names: ''.join(f'<div class=li style="font-size:26px;margin-bottom:12px"><i>&#10003;</i>{e(nm)}</div>' for nm in names[:4])
            cols = [('Ready to start', 'Invoice sent', A2['invoices'], 'c1'), ('Looking at our offer', 'One clear price', A2['offers'], 'c2'), ('Free check', 'Proof before price', A2['checks'], 'c3')]
            ta = align(k, [' '.join(nm[:3]) + ' ' + tt for tt, _, nm, _ in cols if nm] + ['live conversation quiet leads planned'])
            ci = {tt: ta[j] for j, (tt, _, nm, _) in enumerate([c for c in cols if c[2]])}
            cc = ''.join(f'<div class=card style="flex:1;{an("up", ci[tt], .5)}"><div class=k style="font-size:20px">{tt}</div><div class="num {c}" style="font-size:96px">{cnt(len(names), ci[tt] + .1, .8)}</div>'
                         f'<div class=note style="margin:4px 0 16px">{sub}</div>{nl(names)}</div>' for i, (tt, sub, names, c) in enumerate(cols) if names)
            extra = f'<div class=card style="margin-top:28px;text-align:center;{an("pop", ta[-1], .5)}"><div class=lbl style="margin:0;font-size:30px"><b class=c1>{A2["talking"]}</b> in a live conversation &middot; <b class=c2>{A2["plans"]}</b> quiet leads with their next touch planned</div></div>'
            b = f'''<div class=k style="{an('fade', .3)}">What is ahead</div><h2>{kin('Next moves, <em>owner by owner</em>.', .4)}</h2><div class=row style="margin-top:44px">{cc}</div>{extra}'''
            out[k] = (b, D)
        elif t == 'custom':
            D = dur(k)
            tq = align(k, s['points'])
            pts = ''.join(f'<div class=li style="font-size:34px;{an("left", tq[i], .5)}"><i>{i + 1}</i>{e(p)}</div>' for i, p in enumerate(s['points']))
            ch = ''
            if s.get('chart'):
                x = next((i for i in F['insights'] if i['id'] == s['chart']), None)
                if x: ch = f'<div class=card style="flex:1;padding:36px 40px 26px;{an("zoomin", tq[0], .6)}">{chart_svg(x["chart"], 760, 430, tq[0] + .2)}</div>'
            b = f'''<div class=k style="{an('fade', .3)}">On request &middot; {e(s['kicker'])}</div><h2>{kin(s['headline'], .4)}</h2>
<div class=row style="margin-top:50px;gap:60px;align-items:center"><div style="flex:1">{pts}</div>{ch}</div>'''
            out[k] = (b, D)
        elif t == 'topic':
            D = dur(k); kick, headl, pts, kind = topic_parts(s['id'], M)
            tq = align(k, pts)
            li = ''.join(f'<div class=li style="font-size:29px;{an("left", tq[i], .5)}"><i>&#10003;</i>{e(p)}</div>' for i, p in enumerate(pts))
            vis = topic_visual(s['id'], kind, A, 900, 560, max(.4, tq[0] - .3) if tq else at(k, 0))
            b = f'''<div class=k style="{an('fade', .3)}">{kick}</div><h2>{kin(headl, .4)}</h2>
<div class=row style="margin-top:44px;gap:56px;align-items:flex-start"><div style="flex:1">{li}</div>{vis}</div>'''
            out[k] = (b, D)

    for k, line in (('e_close', 'Next: <em>Part 2, insights and research</em>'), ('e_close2', plan.get('closing') or plan['headline'])):
        D = dur(k, 2.6)
        b = f'''<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 160px">
<div class=k style="{an('fade', .2)}">Edition {ed['no']} &middot; {e(ed['weekday'])}</div>
<h1 style="font-size:96px">{kin(line, .25, .05)}</h1>
<div style="font:800 30px var(--bf),Inter;letter-spacing:10px;color:var(--muted);margin-top:60px;{an('fade', LEAD + T[k]['dur'] + .1, .6)}">INDI IT SOLUTIONS &middot; INSIDE SALES</div>
<div class=note style="font-size:26px;margin-top:10px;{an('fade', LEAD + T[k]['dur'] + .3, .6)}">A new edition every morning</div></div>'''
        out[k] = (b, D)
    return {kk: (vbase(kk, b, D, ed), D) for kk, (b, D) in out.items() if kk in keys}


# ---------------------------------------------------------------- PDF pages

PDF_CSS = r"""
@page{size:1600px 900px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ep{width:1600px;height:900px;position:relative;overflow:hidden;padding:84px 96px 70px;page-break-after:always;background:var(--bg);color:var(--ink);font-family:var(--bf),Inter,sans-serif}
.ep .top{position:absolute;top:34px;left:96px;right:96px;display:flex;justify-content:space-between;font:700 15px var(--bf),Inter;letter-spacing:3px;text-transform:uppercase;color:var(--muted)}
.ep .top b{color:var(--acc)}
.ep .fit{transform-origin:top left}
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
        return (f'<section class=ep style="{css_vars(th)}"><div class=top><span>Indi IT Solutions &middot; <b>Daily leadership report</b> &middot; {e(ed["dateShort"])}</span><span>@@SEC@@</span></div>'
                f'<div class=fit>{inner}</div><div class=foot><span>From Manav\'s office, Indi IT Solutions &middot; a new edition every morning</span><span>@@PN@@</span></div></section>')
    wk = F['week']; far = sum(x['n'] for x in F['pipeline'] if x['stage'] in ('check', 'call', 'offer', 'invoice', 'won'))
    tiles = [(M['total'], 'leads from our WhatsApp ads', f"+{len(wk['newLeads'])} this week" if wk['newLeads'] else f"since {M['sinceShort']}", 'c1'),
             (far, 'owners at free check or beyond', f"{sum(x['week'] for x in F['pipeline'])} moved this week", 'c2'),
             (len(wk['pieces']), 'personal pieces this week', 'each made for one owner', 'c3'),
             (f"{M['frtMedian']} min" if M['frtMedian'] >= 1 else 'Under 1 min', 'typical first reply', f"{M['answered']} of {M['total']} answered", 'c4')]
    tl = ''.join(f'<div class=card style="padding:32px 30px"><div class="num {c}">{n}</div><div class=lbl>{l}</div><div class=note>{s}</div></div>' for n, l, s, c in tiles)
    contents = ''.join(f'<span class=chip>{e(x)}</span>' for x in ed['contents'])
    agenda = ''.join(f'<div style="display:flex;gap:14px;align-items:baseline;margin-bottom:9px"><span style="flex:none;width:34px;font:800 18px Inter;color:var(--acc)">{i + 1:02d}</span><span style="font:600 20px/1.25 var(--bf),Inter;color:var(--soft)">{e(c)}</span></div>' for i, c in enumerate(ed['contents']))
    P.append(('e_title', page(f'''<div class=row style="gap:60px;align-items:flex-start;margin-top:20px"><div style="flex:1">
<div style="font:800 18px var(--bf),Inter;letter-spacing:7px;color:var(--muted)">INDI IT SOLUTIONS &middot; INSIDE SALES</div>
<h1 style="font-size:96px;margin-top:18px">Daily <em>Leadership Report</em></h1>
<div class=lbl style="font-size:26px;line-height:1.4;margin-top:22px;max-width:820px">Leads from our WhatsApp ads: business owners in the United States who asked about our SEO and AI search services. Where they stand, what we learned, and where leadership can help.</div>
<div style="margin-top:34px"><span class=chip>Edition {ed['no']}</span><span class=chip>{e(ed['weekday'])}</span><span class=chip>Data as of {e(ed.get('dataAt') or '')} India time</span><span class=chip>Prepared by the inside sales team</span></div></div>
<div class=card style="width:520px;padding:26px 30px"><div class=k style="font-size:15px">Inside today</div>{agenda}</div></div>''')))
    sm = plan.get('summary') or []
    pts = ''.join(f'<div class=li style="font-size:24px"><i>{i + 1}</i>{e(str(x))}</div>' for i, x in enumerate(sm))
    P.append(('e_open', page(f'''<div class=k>Today, in short</div><h2>{plan['headline']}</h2>
<div class=row style="margin-top:30px;gap:40px;align-items:flex-start"><div style="flex:1.2">{pts}</div><div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:16px">{tl}</div></div>
<div class=card style="margin-top:26px;padding:18px 24px"><div class=k style="font-size:14px;margin-bottom:8px">Words we use</div><div class=note style="margin:0;font-size:17px;line-height:1.5"><b>Lead</b>: a business owner who messaged us from a WhatsApp ad. <b>Free check</b>: a free review of their Google presence that we make and send. <b>Pieces</b>: pictures, PDFs and videos made for one owner. <b>Stages</b>: new, talking, free check, call, offer, invoice, won.</div></div>''')))
    for s in plan['segments']:
        t = s['type']; k = s.get('_key')
        if t == 'scorecard':
            tl = ''.join(f'<div class=card><div class=lbl style="margin:0 0 6px">{e(x["label"])}</div><div class="num c{i % 4 + 1}" style="font-size:64px">{"Under 1" if x["unit"] and x["now"] < 1 else fmtn(x["now"])}{e(x["unit"])}'
                         + ('<span style="color:#22c55e;font-size:30px;margin-left:12px">&#9650;</span>' if better(x) else '') + f'</div><div class=note>The week before: {"under 1" if x["unit"] and (x["prev"] or 0) < 1 else fmtn(x["prev"])}{e(x["unit"])}</div></div>' for i, x in enumerate(F['scorecard']))
            P.append((k, page(f'<div class=k>The weekly scorecard</div><h2>This week, <em>against the week before</em>.</h2><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:36px">{tl}</div>')))
        elif t == 'decisions':
            it = s['items']
            cc = ''.join(f'<div class=card style="display:flex;flex-direction:column"><div class="num c{i + 1}" style="font-size:44px">{i + 1}</div><div style="font:800 30px/1.2 var(--hf);text-transform:var(--hc);color:var(--ink);margin:10px 0">{e(x["title"])}</div><div class=lbl style="font-weight:600">{e(x["why"])}</div><div style="margin-top:auto;padding-top:14px"><span class=chip>{e(x["impact"])}</span></div></div>' for i, x in enumerate(it))
            P.append((k, page(f'<div class=k>Where leadership can help</div><h2>{s.get("headline") or "Decisions that would <em>move us faster</em>."}</h2><div style="display:grid;grid-template-columns:repeat({len(it)},1fr);gap:24px;margin-top:36px;min-height:440px">{cc}</div>')))
        elif t == 'moves':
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
            names = ed.get('leadNames') or {}
            rows = ''.join(f'''<div class=card style="display:grid;grid-template-columns:300px 1fr 460px;gap:28px;align-items:center;padding:20px 26px;margin-bottom:14px">
<div><div class=src>{e(x['source'])}</div><div style="font:800 20px/1.25 var(--hf);text-transform:var(--hc);color:var(--ink);margin-top:6px">{e(x['title'])}</div></div>
<div style="font:700 20px/1.35 var(--bf),Inter;color:var(--soft)">{e(x['use'])}</div>
<div>{''.join(f'<span class=chip>{e(names.get(l, "An owner"))}</span>' for l in (x.get('leads') or [])[:6]) or '<span class=note>For every new lead from today</span>'}</div></div>''' for x in it)
            nl = len({lid for x in it for lid in x.get('leads') or []})
            P.append(('e_apply', page(f'''<div class=k>Research, put to work</div><h2>From news to <em>our next reply</em>.</h2><div style="margin-top:30px">{rows}</div>
{f'<div class=lbl><b class=c1>{nl}</b> lead cards carry this guidance from today: the team, the coach and the material maker all read it.</div>' if nl else ''}''')))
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
    secs = ed.get('sections') or {}
    lab = lambda k: ((e(secs[k][3]) + ' &middot; ' if len(secs[k]) > 3 else '') + f'{secs[k][0]} of {secs[k][1]} &middot; {e(secs[k][2])}' if k in secs else f'Edition {ed["no"]}')
    return [(k, h.replace('@@SEC@@', lab(k))) for k, h in P]
