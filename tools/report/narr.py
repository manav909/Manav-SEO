"""The spoken words of the report video, scene by scene, from today's numbers and the morning's stories.json.
Never speaks Manav's name or the company name (Manav, 18 Dec 2026: the voice mispronounced both); they stay as text on screen."""
import re
from common import no_dash

def words(n):
    return str(n)

def plural(n, one, many): return f'{n} {one if n == 1 else many}'

def narration(M, Q, S):
    cats = M.get('cats', {})
    peak = max(M['days'], key=lambda d: d[1]) if M['days'] else ['', 0]
    st = M['states']
    states_line = ', '.join(st[:4]) + (f', and {len(st) - 4} more states' if len(st) > 4 else '')
    top = M.get('top') or {}
    N = {}
    N['title'] = 'This is how our team turns WhatsApp ad leads into real conversations, real offers, and a system that is ready for much more.'
    N['numbers'] = (f"Since the {day_words(M['since'])}, our Click to WhatsApp ads have brought in {M['total']} business owners from {len(st)} US states. "
                    f"{M['answered']} of them got a reply. The typical first reply took just {M['frtMedian']} minutes, and {M['frt5']} leads were answered within five.")
    N['days'] = (f"Leads came in on {len(M['days'])} different days, with a peak of {peak[1]} on the {day_words(peak[0])}. "
                 f"{states_line}. {M['en']} wrote in English, and {M['es']} in Spanish.")
    parts = []
    if cats.get('ready'): parts.append(f"Green: {plural(cats['ready'], 'owner', 'owners')} ready to buy.")
    if cats.get('voice'): parts.append(f"Yellow: {cats['voice']} we reached by voice.")
    if cats.get('talking'): parts.append(f"Blue: {cats['talking']} in conversation right now.")
    if cats.get('quiet'): parts.append(f"Grey: {cats['quiet']} who sent only the ad's more info line, then went quiet.")
    if cats.get('not'): parts.append(f"Red: {cats['not']} who were not buyers at all.")
    N['quality'] = ('Here is every lead as one tile, so the ads team can see the quality. ' + ' '.join(parts) +
                    f" So out of {M['total']} leads, only a handful are real buyers to work on.")
    N['adsfix'] = ('On the map, the picture is the same in every region. Better leads start in the ad. Say it is for business owners. '
                   'Ask their business and city in the first message. Give every ad its own first line, so we know which ad worked. And run Spanish ads as their own set.')
    N['spanish'] = (f"Our team doesn't speak Spanish. Yet every Spanish lead was answered in Spanish, with the English meaning shown to the team. "
                    "Even the pictures we send are made in Spanish.")
    N['process'] = ('Our process is clear. A fast first reply. Learn the business. A free check from live Google results, delivered within hours. '
                    'A clear offer at three hundred and fifty dollars. Then the invoice, and the work goes live in three to five days.')
    N['trust'] = ('US business owners buy on trust, so our process is built around it. Proof before price: every owner sees a free check of their own site and Google, before we talk money. '
                  'One clear price, the same everywhere, with the scope on a professional invoice. Honest promises: we guarantee the work, never page one. '
                  'Replies in their hours and in their language, a meeting link, and a one page plan they can forward to a partner. '
                  'And when their terms change, the proposal and its video are remade the same day.')
    for i, s in enumerate(S.get('stories', [])[:2]):
        N[f'story{i+1}'] = no_dash(s['say']); N[f'story{i+1}why'] = no_dash(s['sayWhy'])
    N['wall'] = (f"Every piece is made for one lead. Google Maps pictures. Local search pictures, in English and in Spanish. "
                 f"Audits, proposals, plans, and professional invoices. {M['pieces']} personal pieces, and {M['checks']} live Google checks, so far.")
    N['desk'] = ('Behind it all is our own lead desk, built for this work. Every lead ever received sits in one table: stage, close chance, place and language. '
                 'Type a name, and the lead opens. Each card shows the close chance, how to win this lead, and how to think about it. '
                 'Then the steps, and the material made for this lead, ready to show, download, or send on WhatsApp. '
                 'Need something new? Ask the desk for a video, a PDF or a picture, or let it read the chat and suggest the reply.')
    N['alerts'] = ("And the desk never sleeps. When a lead writes or calls, the team's phones get an alert with the lead's words and the exact reply. "
                   'When an audit, video, plan or invoice is ready, they know at once. When a client changes the terms, the proposal is remade and the team is told. '
                   'Nothing gets missed, at any hour.')
    N['playbook'] = ('The desk also trains the team. Its playbook teaches how to think: talk about their business, never ours. Diagnose before you prescribe. Proof beats promises. '
                     'It holds a six step method from first reply to paid, twenty six real situations with the exact reply in English and Spanish, follow up timings, a ten minute call guide, and ten practice drills. '
                     'And every lead card carries its own how to think note, so the whole team answers the same proven way.')
    N['team'] = ('Before the desk existed, the team handled every lead by hand, late nights included. '
                 + (f"Since the desk went live on the sixteenth, {top.get('name', 'the team')} has worked {top.get('open', 0)} lead cards and sent {top.get('sent', 0)} pieces from it. " if top else '')
                 + "The same team can now handle several times today's lead volume, because the desk does the reading, the follow ups and the material, and people do the talking.")
    n_days = M.get('deskDays', 1)
    N['next'] = (f"We are only {plural(n_days, 'day', 'days')} into this system, and it gets sharper every day. It is too early to judge by closed deals. "
                 f"What we control is already in place: {M['answered']} of {M['total']} leads answered, a {M['frtMedian']} minute first reply, audits in hours, "
                 f"and {plural(M['offers'], 'owner', 'owners')} at offer or invoice. Next, we close them, call every owner who reached us by phone, follow up every quiet lead, and work with the ads team on better leads.")
    N['close'] = 'Every lead answered. Every lead followed.'
    for k in N: N[k] = no_dash(N[k])
    return N

def day_words(lbl):
    """'10 Dec' or '2026-12-10' -> 'tenth of December'."""
    import datetime as dt
    try:
        d = dt.datetime.strptime(lbl, '%Y-%m-%d') if '-' in lbl else dt.datetime.strptime(lbl + ' 2026', '%d %b %Y')
    except Exception:
        return lbl
    n = d.day
    ords = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 9: 'ninth', 10: 'tenth', 11: 'eleventh', 12: 'twelfth', 13: 'thirteenth', 14: 'fourteenth',
            15: 'fifteenth', 16: 'sixteenth', 17: 'seventeenth', 18: 'eighteenth', 19: 'nineteenth', 20: 'twentieth', 21: 'twenty first', 22: 'twenty second', 23: 'twenty third', 24: 'twenty fourth',
            25: 'twenty fifth', 26: 'twenty sixth', 27: 'twenty seventh', 28: 'twenty eighth', 29: 'twenty ninth', 30: 'thirtieth', 31: 'thirty first'}
    return f"{ords[n]} of {d.strftime('%B')}"
