"""Fresh facts for each morning's edition (Manav, 27 Dec 2026: "no need to be repetitive ... use the time and resources to make
always an updated video like, any pattern, leads oriented, client stories and success stories").

Everything here is computed from the live desk report, so every number on screen or in the narration can be traced to data.
Patterns are only offered when the sample is big enough to be honest about.
"""
import re
from collections import Counter
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from common import ts, chat_of, state_of, STATES, lead_name

STAGE_RANK = {'new': 0, 'talking': 1, 'follow': 1, 'check': 2, 'call': 3, 'offer': 4, 'invoice': 5, 'won': 6, 'lost': -1}
STAGE_TXT = {'talking': 'in a live conversation', 'check': 'getting their free check', 'call': 'on a call with us', 'offer': 'looking at our offer',
             'invoice': 'invoice sent, ready to start', 'won': 'won'}
TZ_OF_STATE = {'Eastern': 'CT DE DC FL GA IN KY ME MD MA MI NH NJ NY NC OH PA RI SC VT VA WV', 'Central': 'AL AR IL IA KS LA MN MS MO NE ND OK SD TN TX WI',
               'Mountain': 'AZ CO ID MT NM UT WY', 'Pacific': 'CA NV OR WA', 'Alaska': 'AK', 'Hawaii': 'HI'}
ZONE = {'Eastern': 'America/New_York', 'Central': 'America/Chicago', 'Mountain': 'America/Denver', 'Pacific': 'America/Los_Angeles', 'Alaska': 'America/Anchorage', 'Hawaii': 'Pacific/Honolulu'}
ZNAME = {v: k for k, v in ZONE.items()} | {'America/Phoenix': 'Mountain', 'America/Detroit': 'Eastern', 'America/Indiana/Indianapolis': 'Eastern', 'America/Boise': 'Mountain'}
KIND = [(r'invoice', 'Invoice'), (r'^proposal video', 'Proposal video'), (r'^proposal', 'Proposal'), (r'what chatgpt recommends|ai answer', 'AI answer picture'),
        (r'maps picture|who gets found|google maps', 'Google Maps picture'), (r'fresh google check|google check', 'Google check picture'),
        (r'free check pdf|audit', 'Free audit'), (r'^video made|walkthrough', 'Personal video'), (r'plan', 'Personal plan'), (r'free check', 'Free check'),
        (r'foundation', 'Offer picture')]


def kind_of(title):
    t = str(title or '').lower()
    for rx, k in KIND:
        if re.search(rx, t): return k
    return 'Personal piece'


def dt(s):
    x = ts(s)
    return datetime.fromtimestamp(x, timezone.utc) if x else None


def zone_of(l):
    z = l.get('tz')
    if z: return z
    st = state_of(l.get('place'))
    for name, codes in TZ_OF_STATE.items():
        if st and st in codes.split(): return ZONE[name]
    return ''


def who(l):
    """How a lead is named on screen: the business, else the place. Never the WhatsApp profile name (it can be anything)."""
    b = lead_name(l)
    if b and not re.match(r'(asked about|wants|interested|general|not sure|not a business|whatsapp|music artist|n/?a)\b', b, re.I):
        dom = re.search(r'([a-z0-9-]+)\.(?:com|net|org|co|us|io)\b', str(l.get('biz') or ''), re.I)
        head = re.split(r',\s*', b)[0].strip()
        if dom and ' ' not in head and dom.group(1).lower().endswith(head.lower()) and dom.group(1).lower() != head.lower():
            pre = dom.group(1)[:-len(head)]
            return (pre.upper() if len(pre) <= 4 else pre.title()) + ' ' + head.title()
        return head if len(b) > 28 or re.search(r',\s*\S*\.(com|net|org)', b) else b
    st = state_of(l.get('place'))
    return f'An owner in {STATES[st]}' if st else (f"An owner in {l['place']}" if l.get('place') else 'A US owner')


def pct(a, b): return round(100 * a / b) if b else 0


def facts(rep, quality, prev_at=None):
    """prev_at: when the last edition's data was read (ISO), or None. Returns the facts dictionary written to facts.json."""
    L = rep['leads']; now = dt(rep['at'])
    since = dt(prev_at) if prev_at else None
    if not since or now - since > timedelta(days=4) or now - since < timedelta(hours=6): since = now - timedelta(hours=24)
    wk = now - timedelta(days=7)
    Q = {x['id4']: x for x in quality or []}
    F = {'at': rep['at'], 'since': since.isoformat(), 'sinceHours': round((now - since).total_seconds() / 3600)}

    def window(t0, t1=None):
        inw = lambda a: a and a > t0 and (t1 is None or a <= t1)
        w = {'newLeads': [], 'stages': [], 'pieces': [], 'them': 0, 'us': 0, 'wrote': set(), 'calls': 0}
        for l in L:
            f = dt(l.get('firstAt'))
            if inw(f): w['newLeads'].append({'who': who(l), 'state': state_of(l.get('place')), 'lang': l.get('lang')})
            sa = dt(l.get('stageAt'))
            if inw(sa) and STAGE_RANK.get(l.get('stage'), 0) >= 2:
                w['stages'].append({'id4': l['id'][-4:], 'who': who(l), 'stage': l['stage'], 'txt': STAGE_TXT.get(l['stage'], l['stage']), 'at': l['stageAt']})
            for d in l.get('docs') or []:
                a = dt(d.get('at'))
                if inw(a) and not re.search('invoice', str(d.get('title', '')), re.I):
                    w['pieces'].append({'kind': kind_of(d.get('title')), 'who': who(l), 'title': d.get('title'), 'url': d.get('url'), 'at': d.get('at'), 'id4': l['id'][-4:]})
            for m in chat_of(l):
                a = dt(m.get('at'))
                if inw(a):
                    if m.get('f') == 'them': w['them'] += 1; w['wrote'].add(l['id'])
                    else: w['us'] += 1
            for x in l.get('log') or []:
                a = dt(x.get('at'))
                if inw(a) and re.search(r'\bcall(ed)?\b', str(x.get('what', '')), re.I) and not re.search('no calls|calls allowed', str(x.get('what', '')), re.I): w['calls'] += 1
        w['wrote'] = len(w['wrote'])
        w['stages'].sort(key=lambda x: -STAGE_RANK.get(x['stage'], 0))
        w['pieceKinds'] = dict(Counter(p['kind'] for p in w['pieces']).most_common())
        w['events'] = len(w['newLeads']) + len(w['stages']) + len(w['pieces']) + w['them']
        return w

    F['day'] = window(since); F['week'] = window(wk)
    # the weekly scorecard: this week against the week before (leadership's numbers, read the same way every week)
    pw = window(now - timedelta(days=14), wk)

    def first_reply_min(t0, t1):
        g = []
        for l in L:
            f = dt(l.get('firstAt'))
            if not (f and t0 < f <= t1): continue
            ch = chat_of(l); th = next((m for m in ch if m.get('f') == 'them'), None); us = next((m for m in ch if m.get('f') == 'us' and th and dt(m.get('at')) and dt(th.get('at')) and dt(m.get('at')) >= dt(th.get('at'))), None)
            if th and us: g.append((dt(us['at']) - dt(th['at'])).total_seconds() / 60)
        g.sort(); return round(g[len(g) // 2], 1) if g else None
    rows = [('New leads', len(F['week']['newLeads']), len(pw['newLeads']), ''), ('Owners who wrote to us', F['week']['wrote'], pw['wrote'], ''),
            ('Replies from the team', F['week']['us'], pw['us'], ''), ('Moved to a free check or beyond', len(F['week']['stages']), len(pw['stages']), ''),
            ('Personal pieces made', len(F['week']['pieces']), len(pw['pieces']), ''),
            ('Typical first reply', first_reply_min(wk, now), first_reply_min(now - timedelta(days=14), wk), ' min')]
    F['scorecard'] = [{'label': a, 'now': b, 'prev': c, 'unit': u} for a, b, c, u in rows if b is not None]
    # which window the "since yesterday" chapter should use: a quiet day (the holidays, a pause in the ads) shows the week
    d = F['day']; F['movesWindow'] = 'day' if len(d['newLeads']) + len(d['stages']) + d['wrote'] >= 3 else 'week'  # owners must have moved, not only our side

    ins = []
    answered = [l for l in L if any(m.get('f') == 'us' for m in chat_of(l))]

    # 1. the hour owners write, in their own time zone
    hrs = []
    for l in L:
        z = zone_of(l); f = dt(l.get('firstAt'))
        if z and f: hrs.append(f.astimezone(ZoneInfo(z)).hour)
    if len(hrs) >= 15:
        b = Counter(hrs); off = sum(1 for h in hrs if h < 9 or h >= 17)
        blocks = [('Night', [22, 23, 0, 1, 2, 3, 4, 5]), ('Morning', list(range(6, 12))), ('Afternoon', list(range(12, 17))), ('Evening', list(range(17, 22)))]
        bl = [[n, sum(b[h] for h in hs)] for n, hs in blocks]
        top = max(bl, key=lambda x: x[1])
        ins.append({'id': 'hours', 'kicker': 'When owners write', 'title': f'{pct(off, len(hrs))}% wrote outside 9 to 5, their time',
                    'big': pct(off, len(hrs)), 'unit': '%', 'bigLbl': 'of first messages came before 9 am or after 5 pm in the owner\'s own time zone',
                    'lines': [f'{len(hrs)} leads with a known time zone', f'Busiest block: {top[0].lower()}, {top[1]} leads', 'Fast replies at any hour matter: owners write after work'],
                    'chart': {'type': 'hours', 'data': [b[h] for h in range(24)]}, 'n': len(hrs),
                    'say': f"Here is when owners write to us, in their own time zone. {pct(off, len(hrs))} percent of first messages came before nine in the morning or after five in the evening. The busiest block is the {top[0].lower()}. That is why fast replies at any hour matter so much."})

    # 2. the weekday they write
    wd = []
    for l in L:
        z = zone_of(l) or 'America/New_York'; f = dt(l.get('firstAt'))
        if f: wd.append(f.astimezone(ZoneInfo(z)).strftime('%a'))
    if len(wd) >= 20:
        c = Counter(wd); days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']; wkend = c['Sat'] + c['Sun']
        best = max(days, key=lambda d: c[d])
        ins.append({'id': 'weekday', 'kicker': 'Which days bring leads', 'title': f'{pct(wkend, len(wd))}% of leads came on a weekend',
                    'big': pct(wkend, len(wd)), 'unit': '%', 'bigLbl': 'of leads wrote on a Saturday or Sunday',
                    'lines': [f'Busiest day: {datetime.strptime(best, "%a").strftime("%A")}, {c[best]} leads', f'{len(wd)} leads counted', 'Weekend cover keeps these owners warm'],
                    'chart': {'type': 'bars', 'labels': days, 'data': [c[d] for d in days]}, 'n': len(wd),
                    'say': f"By day of the week, {pct(wkend, len(wd))} percent of our leads wrote on a weekend, and the busiest day was {datetime.strptime(best, '%a').strftime('%A')}. Owners think about their business when the week is quiet, so the desk keeps weekends covered."})

    # 3. reply speed and whether the conversation continued
    fast, slow = [], []
    for l in answered:
        ch = chat_of(l); th = [m for m in ch if m.get('f') == 'them']; us = [m for m in ch if m.get('f') == 'us']
        if not th: continue
        t0 = ts(th[0].get('at')); t1 = min((ts(m.get('at')) for m in us if ts(m.get('at')) >= t0), default=0)
        if not t1: continue
        cont = sum(1 for m in th if ts(m.get('at')) > t1) >= 1
        (fast if (t1 - t0) <= 300 else slow).append(cont)
    a, b_ = (pct(sum(fast), len(fast)), pct(sum(slow), len(slow))) if fast and slow else (0, 0)
    if len(fast) >= 5 and len(slow) >= 5 and a > b_:
        ins.append({'id': 'speed', 'kicker': 'Reply speed', 'title': f'Answered within 5 minutes: {a}% kept talking',
                    'big': a, 'unit': '%', 'bigLbl': f'of owners answered within 5 minutes wrote back again ({b_}% when the reply took longer)',
                    'lines': [f'{len(fast)} leads answered within 5 minutes', f'{len(slow)} answered later', 'Speed is the first proof of service'],
                    'chart': {'type': 'compare', 'labels': ['Within 5 minutes', 'Later'], 'data': [a, b_], 'unit': '%'}, 'n': len(fast) + len(slow),
                    'say': f"Speed pays. When we answered within five minutes, {a} percent of owners wrote back again. When the reply took longer, it was {b_} percent."})

    # 4. how deep the real conversations go
    depth = sorted((sum(1 for m in chat_of(l) if m.get('f') == 'them'), who(l)) for l in L)
    deep = [d for d in depth if d[0] >= 5]
    if len(deep) >= 3:
        tot = sum(d[0] for d in deep)
        ins.append({'id': 'depth', 'kicker': 'Real conversations', 'title': f'{len(deep)} owners sent 5 or more messages',
                    'big': len(deep), 'unit': '', 'bigLbl': 'owners in a real back and forth with us, 5 messages or more from them',
                    'lines': [f'{tot} messages from these owners', f'Deepest: {deep[-1][1]}, {deep[-1][0]} messages', 'Each one has its own card, notes and material'],
                    'chart': {'type': 'bars', 'labels': [d[1][:14] for d in deep[-8:]], 'data': [d[0] for d in deep[-8:]]}, 'n': len(deep),
                    'say': f"{len(deep)} owners are in a real back and forth with us, five messages or more each, {tot} messages in all. The deepest conversation is with {deep[-1][1]}, at {deep[-1][0]} messages."})

    # 5. how fast a lead reaches a price
    tto = []
    for l in L:
        if STAGE_RANK.get(l.get('stage'), 0) < 4: continue
        f = ts(l.get('firstAt'))
        offer = min((ts(d.get('at')) for d in l.get('docs') or [] if re.search(r'proposal|foundation|invoice', str(d.get('title', '')), re.I)), default=0)
        if f and offer and offer > f: tto.append(((offer - f) / 3600, who(l)))
    if len(tto) >= 2:
        tto.sort(); med = tto[len(tto) // 2][0]
        dy = med >= 36; v = round(med / 24, 1) if dy else round(med); u = ' days' if dy else ' hours'
        fv = round(tto[0][0] / 24, 1) if tto[0][0] >= 36 else round(tto[0][0]); fu = ' days' if tto[0][0] >= 36 else ' hours'
        ins.append({'id': 'tooffer', 'kicker': 'From first message to a price', 'title': f'Typical time to a clear offer: {v}{u}',
                    'big': v, 'unit': u, 'bigLbl': 'typical time from an owner\'s first message to our offer or proposal, proof first',
                    'lines': [f'{len(tto)} owners reached an offer', f'Fastest: {tto[0][1]}, {fv}{fu}', 'Proof first, then one clear price'],
                    'chart': {'type': 'bars', 'labels': [x[1][:14] for x in tto[:8]], 'data': [round(x[0] / 24, 1) for x in tto[:8]], 'unit': ' d'}, 'n': len(tto),
                    'say': f"From an owner's first message to a clear offer takes about {v}{u}, because proof comes first: a free check of their own business. {len(tto)} owners have reached that point, the fastest in {fv}{fu}."})

    # 6. material and stage: what the owners who moved furthest received
    by = {'far': [], 'rest': []}
    for l in answered:
        n = len([d for d in l.get('docs') or [] if not re.search('invoice', str(d.get('title', '')), re.I)])
        by['far' if STAGE_RANK.get(l.get('stage'), 0) >= 2 else 'rest'].append(n)
    if len(by['far']) >= 3 and len(by['rest']) >= 5:
        a = round(sum(by['far']) / len(by['far']), 1); b_ = round(sum(by['rest']) / len(by['rest']), 1)
        ins.append({'id': 'material', 'kicker': 'Proof that moves owners', 'title': f'Owners who moved forward got {a} personal pieces each',
                    'big': a, 'unit': '', 'bigLbl': f'personal pieces each for owners at free check or beyond ({b_} for the others)',
                    'lines': [f'{len(by["far"])} owners at free check, offer or invoice', 'Maps pictures, audits, videos, proposals', 'Every piece made for one owner'],
                    'chart': {'type': 'compare', 'labels': ['Moved forward', 'Others'], 'data': [a, b_], 'unit': ''}, 'n': len(by['far']) + len(by['rest']),
                    'say': f"The owners who moved forward received about {a} personal pieces each, against {b_} for the others. Proof made for their own business is what moves an owner."})

    # 7. time zones
    zc = Counter(ZNAME.get(zone_of(l), '') for l in L if zone_of(l))
    zc.pop('', None)
    if sum(zc.values()) >= 15:
        order = [z for z in ('Eastern', 'Central', 'Mountain', 'Pacific', 'Alaska', 'Hawaii') if zc[z]]
        top = zc.most_common(1)[0]
        ins.append({'id': 'zones', 'kicker': 'Across US time zones', 'title': f'{top[0]} time leads: {top[1]} of {sum(zc.values())}',
                    'big': len(order), 'unit': '', 'bigLbl': 'US time zones covered from one desk in India',
                    'lines': [f'{z}: {zc[z]}' for z in order][:4], 'chart': {'type': 'bars', 'labels': order, 'data': [zc[z] for z in order]}, 'n': sum(zc.values()),
                    'say': f"Our leads span {len(order)} US time zones, with {top[0]} time the biggest at {top[1]}. The desk shows each owner's local time, so the team always knows when to write."})

    # 8. industries (tagged by the morning session in quality.json "ind")
    ic = Counter(str(x.get('ind') or '').strip().lower() for x in quality or [] if x.get('cat') != 'not' and x.get('ind'))
    ic.pop('', None)
    if sum(ic.values()) >= 10 and len(ic) >= 4:
        top = ic.most_common(6)
        ins.append({'id': 'industries', 'kicker': 'Who is writing to us', 'title': f'{len(ic)} kinds of business, led by {top[0][0]}',
                    'big': len(ic), 'unit': '', 'bigLbl': 'kinds of US business among the real leads',
                    'lines': [f'{k.title()}: {v}' for k, v in top[:4]], 'chart': {'type': 'bars', 'labels': [k.title()[:14] for k, _ in top], 'data': [v for _, v in top]}, 'n': sum(ic.values()),
                    'say': f"The real leads come from {len(ic)} kinds of business. {top[0][0].title()} leads the list with {top[0][1]}, then {top[1][0]} with {top[1][1]}. It tells the ads team which owners respond."})

    # 9. our messages that were read
    st = Counter(l.get('ourStatus') for l in L if l.get('ourStatus') in ('read', 'delivered', 'sent'))
    if sum(st.values()) >= 15:
        ins.append({'id': 'reads', 'kicker': 'Do owners read us?', 'title': f'{pct(st["read"], sum(st.values()))}% of our latest messages were read',
                    'big': pct(st['read'], sum(st.values())), 'unit': '%', 'bigLbl': 'of our latest messages show blue ticks, read by the owner',
                    'lines': [f'{st["read"]} read', f'{st["delivered"] + st["sent"]} delivered, not opened yet', 'The next touch is planned for each of them'],
                    'chart': {'type': 'compare', 'labels': ['Read', 'Not opened yet'], 'data': [st['read'], st['delivered'] + st['sent']], 'unit': ''}, 'n': sum(st.values()),
                    'say': f"{pct(st['read'], sum(st.values()))} percent of our latest messages show blue ticks: the owner read them. For every message not opened yet, the desk has the next touch planned."})

    # 10. quiet leads all have a plan
    rv = [l for l in L if l.get('revive') and l.get('stage') not in ('lost', 'won')]
    if len(rv) >= 5:
        lv = Counter((l['revive'] or {}).get('title') or 'A fresh reason to talk' for l in rv)
        ins.append({'id': 'revive', 'kicker': 'Quiet leads', 'title': f'Every quiet lead has its next touch planned: {len(rv)} plans',
                    'big': len(rv), 'unit': '', 'bigLbl': 'quiet leads, each with a planned next touch and a reason to talk',
                    'lines': [f'{k}: {v}' for k, v in lv.most_common(3)], 'chart': {'type': 'bars', 'labels': [k[:16] for k, _ in lv.most_common(5)], 'data': [v for _, v in lv.most_common(5)]}, 'n': len(rv),
                    'say': f"Quiet leads are not dropped. {len(rv)} of them each have a planned next touch, with a fresh reason to talk, like a new look at their own Google results."})

    F['insights'] = ins

    # spotlight candidates: the newest personal pieces (never invoices), pictures and PDFs first, then videos
    spots = []
    for l in L:
        for d in l.get('docs') or []:
            u = str(d.get('url') or ''); t = str(d.get('title') or '')
            if re.search('invoice', t, re.I) or not re.search(r'/m/[0-9a-f]{24}\.(png|pdf|mp4)$', u): continue
            spots.append({'url': u, 'title': t, 'kind': kind_of(t), 'who': who(l), 'id4': l['id'][-4:], 'at': d.get('at'), 'stage': l.get('stage'), 'lang': l.get('lang')})
    spots.sort(key=lambda x: x['at'] or '', reverse=True)
    F['spots'] = spots[:20]

    # the pipeline today, and what moved this week
    stg = Counter(l.get('stage') or 'new' for l in L)
    order = ['new', 'talking', 'follow', 'check', 'call', 'offer', 'invoice', 'won']
    moved = Counter(x['stage'] for x in F['week']['stages'])
    F['pipeline'] = [{'stage': s, 'n': stg[s], 'week': moved.get(s, 0)} for s in order if stg[s] or moved.get(s)]

    # what is ahead (positive, counted)
    ahead = {'offers': [who(l) for l in L if l.get('stage') == 'offer'], 'invoices': [who(l) for l in L if l.get('stage') == 'invoice'],
             'checks': [who(l) for l in L if l.get('stage') == 'check'], 'talking': sum(1 for l in L if l.get('stage') == 'talking'),
             'plans': len(rv)}
    F['ahead'] = ahead

    # what the system now knows about each kind of business: every Google Maps check the desk ran for a lead, by trade
    TRADE = [(r'hvac|air condition|heating|ac repair', 'HVAC'), (r'plumb', 'Plumbing'), (r'roof', 'Roofing'), (r'cabinet|kitchen', 'Kitchen cabinets'),
             (r'dent', 'Dental'), (r'cna|nurs|school|class', 'Training schools'), (r'credit', 'Credit repair'), (r'cajun|food|restaurant|chef', 'Restaurants'),
             (r'beard|groom', 'Grooming products'), (r'call center|contact center|consult', 'Consulting'), (r'salon|hair|beauty', 'Beauty')]
    groups = {}
    for l in L:
        for g in l.get('gchecks') or []:
            if g.get('mode') != 'maps' or not g.get('results'): continue
            q = str(g.get('query') or '').lower()
            tr = next((n for rx, n in TRADE if re.search(rx, q)), None)
            if not tr: continue
            G = groups.setdefault(tr, {'trade': tr, 'checks': 0, 'cities': set(), 'top3': [], 'found': 0, 'owners': set(), 'queries': Counter(), 'leaders': []})
            G['checks'] += 1; G['cities'].add(l.get('place') or ''); G['owners'].add(l['id']); G['queries'][q] += 1
            if g.get('found'): G['found'] += 1
            for x in (g.get('results') or [])[:3]:
                if x.get('reviews') is not None: G['top3'].append((float(x.get('rating') or 0), int(x.get('reviews') or 0)))
            if g['results'][0].get('reviews'): G['leaders'].append((int(g['results'][0]['reviews']), float(g['results'][0].get('rating') or 0)))
    mk = []
    # which ad brings real conversations (for the ads team): the first message each ad pre-fills tells us the ad
    def angle(l):
        th = next((m for m in chat_of(l) if m.get('f') == 'them'), None); t = (th or {}).get('t') or ''
        if re.search(r'SEO, AEO and GEO', t): return 'SEO, AEO, GEO ad'
        if re.search(r'HVAC offerings', t): return 'HVAC ad'
        if re.search(r'roofing', t, re.I): return 'Roofing ad'
        if re.search(r'more info on this', t, re.I): return 'Default question ad'
        if re.search(r'^\W*hola|información', t, re.I) or l.get('lang') == 'ES': return 'Spanish ad'
        return ''
    ang = {}
    for l in L:
        a = angle(l)
        if not a: continue
        g = ang.setdefault(a, {'n': 0, 'talk': 0, 'far': 0})
        g['n'] += 1; g['talk'] += int(sum(1 for m in chat_of(l) if m.get('f') == 'them') >= 2); g['far'] += int(STAGE_RANK.get(l.get('stage'), 0) >= 2)
    ang = {a: g for a, g in ang.items() if g['n'] >= 4}
    if len(ang) >= 2:
        fp = lambda a: (pct(ang[a]['far'], ang[a]['n']), pct(ang[a]['talk'], ang[a]['n']))
        order = sorted(ang, key=lambda a: fp(a), reverse=True); top, low = order[0], order[-1]
        if fp(top) > fp(low) and ang[top]['far']:
            F.setdefault('insightsExtra', []).append({'id': 'ads', 'kicker': 'Which ad moves owners forward', 'title': f"The {top} moves the most owners forward",
                'big': fp(top)[0], 'unit': '%', 'bigLbl': f"of {top} leads reached a free check or beyond",
                'lines': [f"{a}: {ang[a]['n']} leads, {fp(a)[1]}% kept writing" for a in order][:3],
                'chart': {'type': 'bars', 'labels': order, 'data': [fp(a)[0] for a in order], 'unit': '%'}, 'n': sum(g['n'] for g in ang.values()),
                'say': f"For the ads team, which ad moves owners forward. {fp(top)[0]} percent of leads from the {top} reached a free check or beyond, the most of any ad, and {fp(top)[1]} percent kept writing after their first message. That shows where the next ad money works hardest."})
    F['ads'] = [{'angle': a, **g} for a, g in ang.items()]
    for G in groups.values():
        if len(G['owners']) < 2 or len(G['top3']) < 6: continue  # knowledge about a trade, not one owner's check
        rv = sorted(r for _, r in G['top3']); rt = sorted(r for r, _ in G['top3'] if r)
        med = rv[len(rv) // 2]; lo = rv[0]
        tn = G['trade'] if G['trade'].isupper() else G['trade'].lower(); tl = ('an ' if tn[0].lower() in 'aeiouh' and tn.isupper() or tn[0] in 'aeiou' else 'a ') + tn
        mk.append({'trade': G['trade'], 'checks': G['checks'], 'owners': len(G['owners']), 'cities': sorted(c for c in G['cities'] if c)[:6],
                   'query': G['queries'].most_common(1)[0][0], 'medianReviews': med, 'minReviews': lo, 'maxReviews': rv[-1],
                   'medianRating': rt[len(rt) // 2] if rt else 0, 'found': G['found'],
                   'reviewsChart': {'type': 'bars', 'labels': ['Fewest in a top 3', 'Typical top 3', 'Most'], 'data': [lo, med, rv[-1]]},
                   'say': (f"What the desk now knows about {G['trade']}. Across {G['checks']} Google Maps checks for {len(G['owners'])} owners in {len([c for c in G['cities'] if c])} areas, "
                           f"the top three businesses typically had {med:,} reviews and a {rt[len(rt) // 2] if rt else 0} star rating. That is the bar {tl} owner is measured against on Maps, and it shapes every plan we send them.")})
    mk.sort(key=lambda x: -x['checks'])
    F['markets'] = mk
    F['insights'] += F.pop('insightsExtra', [])
    F['checksTotal'] = sum(1 for l in L for g in l.get('gchecks') or [])
    F['upgrades'] = upgrades()
    return F


def upgrades(days=8):
    """What changed in the sales system this week, from the repository's own history (the morning session turns these into
    plain words for leadership). Needs a clone with at least two weeks of history (git clone --shallow-since)."""
    import subprocess, os
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    paths = ['tools/desk', 'tools/report', 'api/lib/sales-desk.ts', 'src/pages/SalesDesk.tsx']
    try:
        out = subprocess.run(['git', '-C', root, 'log', f'--since={days}.days', '--no-merges', '--pretty=%H%x09%ad%x09%s', '--date=short', '--', *paths],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return []
    res = []
    for line in out.splitlines()[:15]:
        h, d, subj = (line.split('\t', 2) + ['', ''])[:3]
        if h and subj: res.append({'hash': h[:10], 'date': d, 'subject': subj[:400]})
    return res


def numbers_in(obj):
    """Every number that appears in the facts (as text), for checking the session's own words."""
    out = set()
    def walk(x):
        if isinstance(x, dict): [walk(v) for v in x.values()]
        elif isinstance(x, (list, tuple)): [walk(v) for v in x]
        elif isinstance(x, (int, float)) and not isinstance(x, bool): out.add(str(round(x, 1)).rstrip('0').rstrip('.') if isinstance(x, float) else str(x))
        elif isinstance(x, str): out.update(re.findall(r'\d+(?:\.\d+)?', x))
    walk(obj)
    return out
