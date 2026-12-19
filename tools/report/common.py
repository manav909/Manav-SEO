"""Shared paths, desk access and metrics for the daily leadership report (tools/report/README.md).
Lead data is fetched at run time into the work folder and never committed: this repository is public."""
import json, os, re, subprocess, time, urllib.request, urllib.parse
from collections import Counter
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get('REPORT_WORK', '/tmp/report')
TOKEN = os.environ.get('DESK_TOKEN', '')
API = 'https://seoseason.com/api/control'
for d in ('', 'mat', 'shots', 'rec', 'vid', 'pdf', 'out'):
    os.makedirs(os.path.join(W, d), exist_ok=True)

def wpath(*p): return os.path.join(W, *p)
def jload(*p, default=None):
    f = wpath(*p)
    return json.load(open(f)) if os.path.exists(f) else default
def jsave(obj, *p): json.dump(obj, open(wpath(*p), 'w'), indent=1, ensure_ascii=False)

def get(url, rng=None, tries=3):
    for i in range(tries):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': 'IndiIT-report/1.0', **({'Range': rng} if rng else {})})
            with urllib.request.urlopen(rq, timeout=120) as r:
                return r.read(), r.headers
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(4)

def desk_report(days=31):
    b, _ = get(f'{API}?action=desk_report&days={days}&t={TOKEN}')
    j = json.loads(b)
    if 'leads' not in j: raise SystemExit('desk_report failed: ' + b[:200].decode('utf8', 'replace'))
    return j

def media(url):
    """Downloads a /m/ file into mat/ (files over 3.5 MB come in slices: ask again from the next byte)."""
    m = re.search(r'/m/([0-9a-f]{24}\.(png|jpg|pdf|mp4))', url or '')
    if not m: return None
    f = wpath('mat', m.group(1))
    if os.path.exists(f) and os.path.getsize(f) > 0: return f
    data = b''
    while True:
        b, h = get(url, rng=f'bytes={len(data)}-')
        data += b
        cr = h.get('Content-Range') or ''
        tot = int(cr.split('/')[-1]) if '/' in cr and cr.split('/')[-1].isdigit() else len(data)
        if len(data) >= tot or not b: break
    open(f, 'wb').write(data)
    return f

def ts(s):
    try: return datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp()
    except Exception: return 0

STATES = {'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia'}
FIPS = {'AL': '01', 'AK': '02', 'AZ': '04', 'AR': '05', 'CA': '06', 'CO': '08', 'CT': '09', 'DE': '10', 'DC': '11', 'FL': '12', 'GA': '13', 'HI': '15', 'ID': '16', 'IL': '17', 'IN': '18', 'IA': '19', 'KS': '20', 'KY': '21', 'LA': '22', 'ME': '23', 'MD': '24', 'MA': '25', 'MI': '26', 'MN': '27', 'MS': '28', 'MO': '29', 'MT': '30', 'NE': '31', 'NV': '32', 'NH': '33', 'NJ': '34', 'NM': '35', 'NY': '36', 'NC': '37', 'ND': '38', 'OH': '39', 'OK': '40', 'OR': '41', 'PA': '42', 'RI': '44', 'SC': '45', 'SD': '46', 'TN': '47', 'TX': '48', 'UT': '49', 'VT': '50', 'VA': '51', 'WA': '53', 'WV': '54', 'WI': '55', 'WY': '56'}

def state_of(place):
    p = str(place or '')
    m = re.search(r',\s*([A-Z]{2})\b', p)
    if m and m.group(1) in STATES: return m.group(1)
    for ab, nm in STATES.items():
        if nm.lower() in p.lower(): return ab
    return ''

def chat_of(l): return [m for m in (l.get('chat') or []) if m.get('t')]

def lead_name(l):
    b = str(l.get('biz') or '').split('(')[0].split(':')[0].strip()
    return b if b and not re.match(r'(shopper|job seeker|accidental|vendor|no business|unclear|nothing)', b, re.I) else ''

def person(email):
    s = re.sub(r'[\d._-]+', ' ', email.split('@')[0]); s = re.sub(r'indiit|indi it', '', s, flags=re.I).strip()
    return (s.split()[0] if s else email.split('@')[0]).title()

DESK_LAUNCH = '2026-12-16'

def metrics(rep, quality=None):
    leads = rep['leads']
    M = {'at': rep.get('at'), 'total': len(leads)}
    firsts = sorted(l.get('firstAt') or l.get('createdAt') or '' for l in leads)
    M['since'] = firsts[0][:10] if firsts else ''
    days = Counter((l.get('firstAt') or l.get('createdAt') or '')[:10] for l in leads)
    M['days'] = [[datetime.strptime(d, '%Y-%m-%d').strftime('%d %b').lstrip('0'), n] for d, n in sorted(days.items()) if d][-14:]
    sts = [state_of(l.get('place')) for l in leads]
    M['states'] = [STATES[s] for s, _ in Counter(x for x in sts if x).most_common()]
    M['stateCodes'] = sorted(set(x for x in sts if x))
    M['es'] = sum(1 for l in leads if l.get('lang') == 'ES'); M['en'] = M['total'] - M['es']
    ans, frt = 0, []
    es_ans, es_tr, us_msgs = 0, 0, 0
    for l in leads:
        ch = chat_of(l)
        us = [m for m in ch if m.get('f') == 'us']; them = [m for m in ch if m.get('f') == 'them']
        us_msgs += len(us)
        if us or any('call' in str(x.get('what', '')).lower() for x in (l.get('log') or [])): ans += 1
        if them and us:
            t0, t1 = ts(them[0].get('at')), min(ts(m.get('at')) for m in us)
            if t0 and t1 and t1 >= t0: frt.append((t1 - t0) / 60)
        if l.get('lang') == 'ES':
            if us: es_ans += 1
            es_tr += sum(1 for m in them if m.get('e'))
    frt.sort()
    M['answered'] = ans; M['answeredPct'] = round(100 * ans / max(1, len(leads)))
    M['frtMedian'] = round(frt[len(frt) // 2]) if frt else 0
    M['frt5'] = sum(1 for x in frt if x <= 5); M['frtN'] = len(frt)
    M['esAnswered'] = es_ans; M['esTranslated'] = es_tr; M['usMsgs'] = us_msgs
    st = Counter(l.get('stage') or 'new' for l in leads); M['stages'] = dict(st)
    M['offers'] = st['offer'] + st['invoice'] + st['won']; M['invoices'] = st['invoice'] + st['won']; M['won'] = st['won']
    M['offerValue'] = 350 * M['offers']
    docs = [d for l in leads for d in (l.get('docs') or []) if not re.search(r'invoice', str(d.get('title', '')), re.I)]
    M['pieces'] = len(docs) + sum(1 for l in leads for d in (l.get('docs') or []) if re.search(r'invoice', str(d.get('title', '')), re.I))
    M['checks'] = sum(len(l.get('gchecks') or []) for l in leads)
    M['videos'] = sum(1 for d in docs if str(d.get('url', '')).endswith('.mp4'))
    M['audits'] = sum(1 for d in docs if re.search(r'free check pdf|audit', str(d.get('title', '')), re.I))
    # team on the desk since launch
    tm = {}
    for r in rep.get('activity') or []:
        em = r.get('email') or ''
        for it in r.get('items') or [r]:
            if (it.get('at') or '')[:10] < DESK_LAUNCH: continue
            c = tm.setdefault(em, Counter()); c[it.get('kind')] += 1
    team = sorted(({'email': e, 'name': person(e), **dict(c)} for e, c in tm.items()), key=lambda x: -(x.get('sent', 0) * 3 + x.get('open', 0)))
    M['team'] = [{k: v for k, v in t.items() if k != 'email'} for t in team]
    M['top'] = next((t for t in M['team'] if not t['name'].lower().startswith('manav')), M['team'][0] if M['team'] else None)
    if quality:
        q = Counter(x['cat'] for x in quality); M['cats'] = dict(q)
        M['real'] = M['total'] - q.get('not', 0)
        M['callsHeld'] = sum(1 for x in quality if x['cat'] == 'voice' and 'called us' not in x['why'].lower())
        M['calledUs'] = sum(1 for x in quality if x['cat'] == 'voice' and 'called us' in x['why'].lower())
    return M

def brief(rep):
    """What the morning session reads to write quality.json and stories.json."""
    out = []
    for l in sorted(rep['leads'], key=lambda x: x.get('firstAt') or ''):
        ai = l.get('ai') or {}
        out.append({'id': l['id'], 'id4': l['id'][-4:], 'firstAt': l.get('firstAt'), 'name': l.get('name') or '', 'biz': l.get('biz') or '', 'place': l.get('place') or '',
                    'lang': l.get('lang'), 'stage': l.get('stage'), 'why': ai.get('why', ''), 'wants': ai.get('wants', ''), 'terms': l.get('terms'),
                    'docs': [{'title': d.get('title'), 'url': d.get('url'), 'at': d.get('at')} for d in (l.get('docs') or [])],
                    'log': [x.get('what') for x in (l.get('log') or [])][:12],
                    'chat': [{'f': m.get('f'), 't': m.get('t'), 'en': m.get('e') or '', 'at': m.get('at'), 'w': m.get('w')} for m in chat_of(l)]})
    return out

def no_dash(s): return str(s).replace('\u2014', ',').replace('\u2013', ',')
