"""Checks the morning session's quality.json and stories.json against the desk data before anything is built.
Trust rules (Manav, Nov 2026): never show a client quote that cannot be proven from the client's own words; keep it positive."""
import re
from common import ts, chat_of

CATS = ('ready', 'voice', 'talking', 'quiet', 'not')
NEG = re.compile(r'\b(nobody|no one answered|missed|unpaid|not paid|pending|no reply|ignored|failed|lost the|unanswered|never answered|never replied)\b', re.I)
NAMES = re.compile(r'\b(manav|indi ?it)\b', re.I)  # never spoken (pronunciation); they stay as text on screen
norm = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip()

def check(rep, Q, S):
    errs = []
    leads = {l['id']: l for l in rep['leads']}
    by4 = {l['id'][-4:]: l for l in rep['leads']}
    seen = set()
    for x in Q or []:
        if x.get('id4') not in by4: errs.append(f"quality: unknown lead {x.get('id4')}")
        if x.get('cat') not in CATS: errs.append(f"quality {x.get('id4')}: cat must be one of {CATS}")
        if not x.get('why') or len(x['why']) > 40: errs.append(f"quality {x.get('id4')}: why must be 1 to 40 characters")
        if re.search('[\u2013\u2014]', str(x.get('why', '')) + str(x.get('name', ''))): errs.append(f"quality {x.get('id4')}: no dashes")
        seen.add(x.get('id4'))
    miss = set(by4) - seen
    if miss: errs.append('quality: missing leads ' + ', '.join(sorted(miss)))
    st = (S or {}).get('stories') or []
    if not 1 <= len(st) <= 2: errs.append('stories: give 1 or 2 stories')
    for i, s in enumerate(st):
        tag = f'story {i+1}'
        l = leads.get(s.get('lead'))
        if not l: errs.append(f'{tag}: lead id not found'); continue
        ch = chat_of(l)
        ev = s.get('events') or []
        if not 4 <= len(ev) <= 9: errs.append(f'{tag}: 4 to 9 events')
        for j, e in enumerate(ev):
            t = ts(e.get('at'))
            if e.get('who') == 'them':
                ok = [m for m in ch if m.get('f') == 'them' and norm(e.get('text')) and norm(e.get('text')) in norm(m.get('t')) and abs(ts(m.get('at')) - t) <= 180]
                if not ok: errs.append(f"{tag} event {j+1}: their words must be copied exactly from one of their messages, with that message's at")
            elif e.get('who') == 'us':
                if len(norm(e.get('text'))) > 80: errs.append(f'{tag} event {j+1}: keep our step under 80 characters')
                stamps = [ts(m.get('at')) for m in ch if m.get('f') == 'us'] + [ts(d.get('at')) for d in l.get('docs') or []] + [ts(x.get('at')) for x in l.get('log') or []]
                if not any(abs(x - t) <= 600 for x in stamps if x): errs.append(f'{tag} event {j+1}: our step must match the time of one of our messages, a doc or a log entry')
                if NEG.search(e.get('text', '')): errs.append(f'{tag} event {j+1}: keep it positive')
            else: errs.append(f'{tag} event {j+1}: who must be them or us')
        for a, b, lab in s.get('gaps') or []:
            if not (0 <= a < len(ev) and 0 <= b < len(ev)) or ts(ev[b]['at']) < ts(ev[a]['at']): errs.append(f'{tag}: gap {lab} must point from an earlier event to a later one')
        if not 3 <= len(s.get('why') or []) <= 4: errs.append(f'{tag}: 3 or 4 why lines')
        for k in ('say', 'sayWhy', 'headline', 'kicker'):
            v = str(s.get(k) or '')
            if not v: errs.append(f'{tag}: {k} missing')
            if re.search('[\u2013\u2014]', v): errs.append(f'{tag}: {k} has a dash')
            if k.startswith('say') and NAMES.search(v): errs.append(f"{tag}: {k} must not say Manav or the company name")
            if NEG.search(v): errs.append(f'{tag}: {k} must stay positive')
        for w in s.get('why') or []:
            if NEG.search(w) or re.search('[\u2013\u2014]', w): errs.append(f'{tag}: why line "{w}" must be positive, no dashes')
        if s.get('video') and not re.search(r'seoseason\.com/m/[0-9a-f]{24}\.mp4$', s['video']): errs.append(f'{tag}: video must be one of the lead\'s mp4 docs')
        if s.get('video') and s['video'] not in [d.get('url') for d in l.get('docs') or []]: errs.append(f'{tag}: video is not on this lead')
    sp = (S or {}).get('spanish')
    if sp:
        l = leads.get(sp.get('lead'))
        if not l or l.get('lang') != 'ES': errs.append('spanish: lead must be a Spanish lead')
        else:
            ch = chat_of(l)
            if not any(m.get('f') == 'them' and abs(ts(m.get('at')) - ts(sp.get('them'))) <= 60 for m in ch): errs.append('spanish: them must be the at of one of their messages')
            if not any(m.get('f') == 'us' and abs(ts(m.get('at')) - ts(sp.get('us'))) <= 60 for m in ch): errs.append('spanish: us must be the at of one of our messages')
    for k in ('summary',):
        for v in (S or {}).get(k) or []:
            if re.search('[\u2013\u2014]', v) or NEG.search(v): errs.append(f'summary line "{v}": positive, no dashes')
    return errs
