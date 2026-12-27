"""The leadership report PDF (1600 x 900 landscape pages), from today's desk data. Same story as the video, page by page."""
import json, os, re, html as H, random
from pdf_css import CSS
from common import wpath
from scenes import QC, ist, gap_txt
from common import ts
e = H.escape

def old_pages(M, Q, S_, MAP, A):
    """The system chapters as PDF pages, by topic key: shown only when Manav asks for them (edition.py)."""
    PN = [0]
    def page(inner):
        PN[0] += 1
        return (f'<section class=pg><div class=top>Indi IT Solutions <span>WhatsApp ad leads, status {e(M["dateShort"])}</span></div>{inner}'
                f'<div class=foot><span>From Manav\'s office, Indi IT Solutions</span><span>@@PN@@</span></div></section>')
    P = []; CUR = ['']; KEYS = []
    stories = S_.get('stories', [])[:2]
    # cover
    CUR[0] = 'cover'
    KEYS.append(CUR[0]); P.append(f'''<section class=pg style="padding:0">
<div style="position:absolute;inset:0;background:radial-gradient(900px 600px at 78% 30%,rgba(99,102,241,.55),transparent 60%),radial-gradient(800px 500px at 10% 100%,rgba(37,211,102,.25),transparent 60%),linear-gradient(160deg,#0b1430,#050918)"></div>
<div style="position:absolute;left:96px;top:90px;font:800 22px Inter;letter-spacing:6px;color:#a5b4fc">INDI IT SOLUTIONS</div>
<div style="position:absolute;left:96px;top:200px;width:960px"><div class=k style="color:#4ade80">Status report, {e(M['dateLong'])}</div>
 <h1 style="font-size:86px">WhatsApp ad leads:<br><em>every lead answered,</em><br>every lead followed.</h1>
 <div class=sub style="font-size:28px;margin-top:28px">What came in, how the team handled it, what we send to US business owners, and the system now running behind it.</div></div>
<div style="position:absolute;right:96px;top:220px;display:grid;gap:22px;width:420px">
 <div class=card style="background:rgba(10,16,40,.55)"><div class=num>{M['total']}</div><div class=lbl>US leads since {e(M['sinceShort'])}</div></div>
 <div class=card style="background:rgba(10,16,40,.55)"><div class="num g">{M['frtMedian']} min</div><div class=lbl>typical first reply</div></div>
 <div class=card style="background:rgba(10,16,40,.55)"><div class="num t">${M['offerValue']:,}</div><div class=lbl>in offers and invoices out</div></div></div>
<div style="position:absolute;left:96px;bottom:60px;font:600 20px Inter;color:#a5b4fc">From Manav's office &middot; Prepared for leadership and the ads team &middot; Rebuilt every morning from the live desk</div></section>''')
    # at a glance
    CUR[0] = 'numbers'
    tiles = [(M['total'], 'leads from our WhatsApp ads', f"since {M['sinceShort']}, {len(M['states'])} US states", ''), (f"{M['answeredPct']}%", 'answered', f"{M['answered']} of {M['total']} got a reply", 'g'),
             (f"{M['frtMedian']} min", 'typical first reply', f"{M['frt5']} answered within 5 minutes", 'g'), (M.get('real', 0), 'real buyer conversations', 'non-buyers screened out fast', 'b'),
             (M['offers'], 'owners at offer or invoice', f"${M['offerValue']:,} out", 'a'), (M['pieces'], 'personal pieces made', 'audits, videos, proposals, Maps pictures', 't')]
    KEYS.append(CUR[0]); P.append(page('<div class=k>At a glance</div><h2>The team turns clicks into <em>real conversations</em>.</h2><div class=grid style="grid-template-columns:repeat(3,1fr);margin-top:46px">' +
                  ''.join(f'<div class=card><div class="num {c}">{n}</div><div class=lbl>{l}</div><div class=note>{s}</div></div>' for n, l, s, c in tiles) + '</div>'))
    # where from
    CUR[0] = 'numbers'
    mx = max([v for _, v in M['days']] or [1]); n = max(1, len(M['days'])); w = 640; bw = w / n * .62; gap = w / n
    svg = [f'<svg width="{w}" height="370" viewBox="0 0 {w} 370">']
    for i, (lab, v) in enumerate(M['days']):
        bh = 260 * v / mx; x = i * gap + (gap - bw) / 2; y = 300 - bh
        svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="8" fill="{"#4ade80" if v == mx else "#818cf8"}"/><text x="{x+bw/2:.1f}" y="{y-10:.1f}" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="{30 if n < 10 else 20}" fill="#fff">{v}</text><text x="{x+bw/2:.1f}" y="335" text-anchor="middle" font-family="Inter" font-weight="700" font-size="{18 if n < 10 else 12}" fill="#c7cfe8">{lab}</text>')
    svg.append('</svg>')
    chips = ''.join(f'<span class=pill style="background:rgba(99,102,241,.22);color:#e0e7ff;margin:0 10px 12px 0">{s}</span>' for s in M['states'][:18])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Where the leads came from</div><h2>Business owners from <em>{len(M['states'])} US states</em> wrote to us on WhatsApp.</h2>
<div class=row style="margin-top:40px"><div class=card style="flex:1.1"><div class=lbl style="margin:0 0 6px">Leads per day</div><div class=note style="margin:0 0 14px">Our Click-to-WhatsApp ads, latest {len(M['days'])} days with leads</div>{''.join(svg)}</div>
<div class=card style="flex:1"><div class=lbl style="margin:0 0 18px">States</div>{chips}<div class=row style="margin-top:22px;gap:30px;align-items:center"><div><div class=num style="font-size:64px">{M['en']} <span style="font-size:28px;color:#c7cfe8">English</span></div><div class="num s" style="font-size:64px;margin-top:10px">{M['es']} <span style="font-size:28px;color:#c7cfe8">Spanish</span></div></div></div></div></div>'''))
    # quality grid
    CUR[0] = 'quality'
    days = sorted(set((x['firstAt'] or '')[:10] for x in Q if x.get('firstAt')))[-8:]
    cols = ''
    for d in days:
        from datetime import datetime
        tl = ''.join(f'<div style="background:{QC[r["cat"]][0]};border-radius:12px;padding:7px 10px;margin-bottom:7px;color:#0a1022"><div style="font:800 15px/1.15 Inter">{e(r.get("name") or r.get("place") or "")}</div><div style="font:600 13px/1.2 Inter;opacity:.85;margin-top:2px">{e(r["why"])}{" &middot; ES" if r.get("lang") == "ES" else ""}</div></div>' for r in Q if (r['firstAt'] or '')[:10] == d)
        cols += f'<div style="flex:1;min-width:0"><div style="font:800 17px Inter;color:#c7cfe8;text-align:center;margin-bottom:10px">{datetime.strptime(d, "%Y-%m-%d").strftime("%d %b").lstrip("0")}</div>{tl}</div>'
    leg = ''.join(f'<div style="display:flex;gap:16px;align-items:center;margin-bottom:16px"><div style="width:72px;height:72px;border-radius:18px;background:{QC[c][0]};color:#0a1022;font:900 40px/72px Inter Display;text-align:center;flex:none">{M["cats"][c]}</div><div class=lbl style="margin:0;font-size:22px">{QC[c][1]}</div></div>' for c in QC if M.get('cats', {}).get(c))
    KEYS.append(CUR[0]); P.append(page(f'<div class=k>Lead quality, for the ads team</div><h2>Every lead, one tile: <em>a handful are real buyers</em>.</h2><div class=row style="margin-top:22px;gap:30px;align-items:flex-start"><div class=card style="flex:2.4;padding:18px 20px;display:flex;gap:8px">{cols}</div><div style="flex:.8">{leg}</div></div>'))
    # map + ideas
    CUR[0] = 'quality'
    act = set(MAP.get('active', [])); rnd = random.Random(3)
    sp = ''.join(f'<path d="{p["d"]}" fill="{"#2a3876" if p["id"] in act else "#151f45"}"/>' for p in MAP['states'])
    dots = ''.join(f'<circle cx="{MAP["centroid"][f][0] + rnd.uniform(-16, 16):.1f}" cy="{MAP["centroid"][f][1] + rnd.uniform(-12, 12):.1f}" r="11" fill="{QC[c][0]}" stroke="#0b1430" stroke-width="3"/>' for f, c in MAP.get('dots', []) if f in MAP['centroid'])
    notb = M.get('cats', {}).get('not', 0); quiet = M.get('cats', {}).get('quiet', 0); tot = max(1, M['total'])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Lead quality, for the ads team</div><h2>Where they came from, and <em>what would bring better leads</em>.</h2>
<div class=row style="margin-top:26px;gap:34px;align-items:flex-start"><div class=card style="flex:1.15;padding:18px 20px"><svg viewBox="0 0 975 610" width="100%"><g>{sp}</g><path d="{MAP['borders']}" fill="none" stroke="#0b1430" stroke-width="1.2"/>{dots}</svg><div class=note style="font-size:17px;margin-top:4px">Each dot is one lead in its state, coloured by quality.</div></div>
<div style="flex:1" class=grid><div class=card style="padding:20px 26px"><div class=row style="gap:26px"><div><div class=num style="font-size:62px;color:#f87171">{round(100*notb/tot)}%</div><div class=lbl style="font-size:19px">were not business owners</div></div><div><div class=num style="font-size:62px;color:#7c8db5">{round(100*quiet/tot)}%</div><div class=lbl style="font-size:19px">sent "more info", then went quiet</div></div><div><div class="num g" style="font-size:62px">{M.get('cats',{}).get('ready',0)}</div><div class=lbl style="font-size:19px">ready to buy</div></div></div></div>
<div class=card style="padding:22px 28px"><div class=k style="margin-bottom:10px">Ideas for the ads</div>
<div class=chk style="font-size:21px;margin-bottom:12px"><i>1</i>Say "for business owners" in the ad, to keep shoppers and job seekers out</div>
<div class=chk style="font-size:21px;margin-bottom:12px"><i>2</i>A pre-filled message that asks their business and city, not just "more info"</div>
<div class=chk style="font-size:21px;margin-bottom:12px"><i>3</i>One unique first line per ad, so the desk knows which ad brought each lead</div>
<div class=chk style="font-size:21px;margin-bottom:0"><i>4</i>Spanish ads as their own ad set</div></div></div></div>'''))
    # process
    CUR[0] = 'process'
    steps = [('Lead writes', 'any hour', 'b'), ('First reply', f"{M['frtMedian']} min typical", 'g'), ('Learn the business', 'same chat', 'b'), ('Free check', 'within hours', 't'), ('Offer, $350', 'one clear price', 'a'), ('Invoice', 'after the yes', 'a'), ('Work live', '3 to 5 days', 'g')]
    st = ''.join(f'<div style="flex:1;text-align:center"><div style="width:64px;height:64px;border-radius:50%;margin:0 auto 18px;background:linear-gradient(135deg,#6366f1,#22c55e);font:900 30px/64px Inter Display">{i+1}</div><div class=lbl style="font-size:25px;margin:0">{a}</div><div class="note {c}" style="font:800 22px Inter;margin-top:8px">{b}</div></div>' for i, (a, b, c) in enumerate(steps))
    fun = [('Leads', M['total']), ('Answered', M['answered']), ('Real buyers', M.get('real', 0)), ('Offer out', M['offers']), ('Invoice out', M['invoices'])] + ([('Won', M['won'])] if M['won'] else [])
    fb = ''.join(f'<div style="display:flex;align-items:center;gap:20px;margin-bottom:12px"><div style="width:250px;text-align:right;font:700 22px Inter;color:#dfe5ff">{a}</div><div class=bar style="width:{max(40, v / tot * 820):.0f}px"></div><div class=num style="font-size:40px">{v}</div></div>' for a, v in fun)
    KEYS.append(CUR[0]); P.append(page(f'<div class=k>Our process, stage by stage</div><h2>A clear path from <em>"more info"</em> to a paid project.</h2><div class=row style="margin-top:40px">{st}</div><div class=card style="margin-top:40px;padding:28px 34px">{fb}</div>'))
    # trust
    CUR[0] = 'trust'
    TR = [('&#128269;', 'Proof before price', 'A free check of their own site and Google, before any money talk'), ('&#36;', 'One clear price', '$350 everywhere, with the scope on a professional invoice'),
          ('&#9878;', 'Honest promises', 'We guarantee the work, never "page 1 on Google"'), ('&#9200;', 'Their hours', "Replies in US daytime; the desk shows each lead's local time"),
          ('&#127758;', 'Their language', 'Spanish-speaking owners answered in Spanish'), ('&#128260;', 'A living proposal', 'When their terms change, the proposal and its video are remade the same day')]
    trc = ''.join(f'<div class=card style="padding:24px 28px"><div style="display:flex;gap:16px;align-items:center"><div style="flex:none;width:56px;height:56px;border-radius:16px;background:linear-gradient(135deg,#6366f1,#22c55e);font:900 28px/56px Inter;text-align:center">{ic}</div><div class=lbl style="margin:0;font-size:27px">{t}</div></div><div class=note style="font-size:20px;margin-top:10px">{d}</div></div>' for ic, t, d in TR)
    quotes = [x for s in stories for x in s['events'] if x['who'] == 'them'][-2:]
    qb = ''.join(f'<div class="bub them"><b>{e(q["text"])}</b><small>{e(q.get("from", ""))}</small></div>' for q in quotes)
    KEYS.append(CUR[0]); P.append(page(f'<div class=k>How we earn a US owner\'s trust</div><h2>Built around <em>how US owners buy</em>.</h2><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:34px">{trc}</div>' +
                  (f'<div class=row style="margin-top:28px;gap:26px;align-items:center"><div class=k style="margin:0;color:#4ade80">What owners wrote back</div>{qb}</div>' if qb else '')))
    # spanish
    CUR[0] = 'spanish'
    es = A.get('spanish') or {}
    if es.get('them'):
        pic = f'<img class=sh src="{A["es_pic"]}" style="width:330px;height:412px;object-fit:cover;object-position:top">' if A.get('es_pic') else ''
        KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Spanish speaking leads</div><h2>Our team doesn't speak Spanish. <em>Every Spanish lead still got a Spanish reply.</em></h2>
<div class=row style="margin-top:38px;gap:40px"><div style="flex:1.15"><div class=bub style="background:#fff;color:#0d1636">{e(es['them'])}<small>English meaning on the desk: "{e(es['themEn'])}"</small></div>
<div class="bub us" style="margin-top:18px">{e(es['us'])}<small>English meaning: "{e(es['usEn'])}"</small></div></div>
<div style="flex:.9" class=grid><div class=card><div class="num s">{M['esAnswered']} of {M['es']}</div><div class=lbl>Spanish leads answered in Spanish</div></div><div class=card><div class="num s">{M['esTranslated']}</div><div class=lbl>Spanish messages turned into English for the team</div></div></div>{pic}</div>'''))
    # stories
    CUR[0] = 'stories'
    for si, s in enumerate(stories):
        ev = ''.join(f'<div class="ev {"they" if x["who"] == "them" else "us"}"><div class=tm>{ist(x["at"])}</div><div class=dot></div><div class=tx>{"<b>&ldquo;" + e(x["text"]) + "&rdquo;</b>" if x["who"] == "them" else e(x["text"])}</div></div>' for x in s['events'])
        gaps = ''.join(f'<div><div class="num {["g","t","a"][i]}" style="font-size:52px;white-space:nowrap">{gap_txt(ts(s["events"][b]["at"]) - ts(s["events"][a]["at"]))[0]}{gap_txt(ts(s["events"][b]["at"]) - ts(s["events"][a]["at"]))[1]}</div><div class=lbl style="font-size:19px">{e(lab)}</div></div>' for i, (a, b, lab) in enumerate((s.get('gaps') or [])[:3]))
        still = A['stills'][si] if si < len(A.get('stills', [])) else ''
        KEYS.append(CUR[0]); P.append(page(f'''<div class=k>{e(s['kicker'])}</div><h2>{s['headline']}</h2>
<div class=row style="gap:40px"><div class=tl style="flex:1.3">{ev}</div>
<div style="flex:.85;padding-top:26px" class=grid><div class=card style="background:rgba(37,211,102,.12);border-color:rgba(74,222,128,.5)"><div class=k style="color:#4ade80;margin-bottom:8px">Why they were ready</div>{''.join(f'<div class=chk style="font-size:21px;margin-bottom:10px"><i>✓</i>{e(w)}</div>' for w in s['why'])}</div>
<div class=row style="gap:20px">{gaps}</div>{f'<img class=sh src="{still}" style="width:100%;max-height:150px;object-fit:cover;object-position:top">' if still else ''}</div></div>'''))
    # materials wall
    CUR[0] = 'wall'
    mw = ''.join(f'<div><img class=sh src="{f}" style="width:100%;height:330px;object-fit:cover;object-position:top"><div class=lbl style="font-size:19px;text-align:center">{e(t)}</div></div>' for f, t in A['wall'][:6])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>What we send to US business owners</div><h2>Every piece is <em>made for that one lead</em>, from live Google checks.</h2><div class=grid style="grid-template-columns:repeat({max(1, min(6, len(A['wall'])))},1fr);gap:20px;margin-top:36px">{mw}</div>
<div class=row style="margin-top:30px;gap:24px"><div class=card style="flex:1;padding:22px 30px"><span class="num t" style="font-size:60px">{M['pieces']}</span><span class=lbl style="font-size:24px">&nbsp; personal pieces</span></div><div class=card style="flex:1;padding:22px 30px"><span class="num b" style="font-size:60px">{M['checks']}</span><span class=lbl style="font-size:24px">&nbsp; live Google and Maps checks</span></div><div class=card style="flex:1;padding:22px 30px"><span class="num g" style="font-size:60px">{M['usMsgs']}</span><span class=lbl style="font-size:24px">&nbsp; messages from the team</span></div></div>'''))
    # desk
    CUR[0] = 'desk'
    sh = A.get('deskStills', [])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Our system: the Indi IT lead desk</div><h2>One app runs every lead, <em>so nothing is missed</em> and nobody guesses.</h2>
<div class=row style="margin-top:30px;gap:24px"><div style="flex:1.6;display:grid;gap:18px">{''.join(f'<img class=sh src="{x}" style="width:100%;height:265px;object-fit:cover;object-position:top left">' for x in sh[:2])}</div>
<div style="flex:1"><div class=chk><i>✓</i>WhatsApp chats read twice a day, every lead updated</div><div class=chk><i>✓</i>Next step and a ready message for each lead, in English and Spanish</div>
<div class=chk><i>✓</i>Free checks, audits, videos, proposals and invoices made every 2 hours</div><div class=chk><i>✓</i>A living proposal: remade when the client's terms change</div><div class=chk><i>✓</i>Phone alerts, call helper, follow-up plan, dashboard</div></div></div>'''))
    # playbook
    CUR[0] = 'playbook'
    bk = A.get('bookStills', [])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>How the team is trained: the desk's playbook</div><h2>Not just a tracker: it teaches <em>how to think</em> and what to say, in every situation.</h2>
<div class=row style="margin-top:30px;gap:24px"><div style="flex:1.6;display:grid;gap:18px">{''.join(f'<img class=sh src="{x}" style="width:100%;height:265px;object-fit:cover;object-position:top left">' for x in bk[:2])}</div>
<div style="flex:1" class=grid><div class=card style="padding:20px 24px"><div class="num t" style="font-size:64px">10</div><div class=lbl style="font-size:20px">"How to think" rules</div></div><div class=card style="padding:20px 24px"><div class="num g" style="font-size:64px">26</div><div class=lbl style="font-size:20px">real situations, exact replies, English and Spanish</div></div><div class=card style="padding:20px 24px"><div class="num a" style="font-size:64px">10</div><div class=lbl style="font-size:20px">practice drills</div></div></div></div>'''))
    # alerts
    CUR[0] = 'alerts'
    cards = ''.join(f'<div style="background:rgba(255,255,255,.88);border-radius:22px;padding:14px 16px;margin-bottom:10px;color:#0d1636;display:flex;gap:12px"><div style="flex:none;width:38px;height:38px;border-radius:10px;background:#4f46e5;color:#fff;font:900 15px/38px Inter;text-align:center">IT</div><div><div style="display:flex;justify-content:space-between;font:700 13px Inter;color:#5b6688"><span>INDI IT SALES DESK</span><span>now</span></div><div style="font:800 17px/1.25 Inter;margin-top:2px">{e(t)}</div><div style="font:500 15px/1.3 Inter;color:#3b4566;margin-top:2px">{e(b)}</div></div></div>' for t, b in A['alerts'][:5])
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Alerts at work, any hour</div><h2>The team's phones ring for <em>what matters</em>, so nothing is missed.</h2>
<div class=row style="margin-top:28px;gap:50px;align-items:flex-start"><div style="flex:none;width:380px;height:560px;border-radius:52px;border:12px solid #0e1630;overflow:hidden;background:radial-gradient(500px 500px at 30% 10%,#6d5dfc,transparent 60%),linear-gradient(170deg,#1b2a6b,#0b1430);padding:26px 14px"><div style="text-align:center;font:600 17px Inter;color:#dfe5ff">{e(M['weekday'])}</div><div style="text-align:center;font:800 66px/1 Inter Display;margin:4px 0 18px">2:07</div>{cards}</div>
<div style="flex:1"><div class=chk><i>✓</i>A lead writes or calls: an instant alert with their words and the exact reply</div><div class=chk><i>✓</i>Material is ready: audit, video, proposal or invoice, waiting on the lead's card</div>
<div class=chk><i>✓</i>A client changes the terms: the proposal is remade and the team is told</div><div class=chk><i>✓</i>Follow-ups that are due, and practice questions when it is quiet</div>
<div class=note style="font-size:19px;margin-top:6px">Examples with our real leads. Alerts go to each person's phone; the bell inside the desk keeps the full list.</div></div></div>'''))
    # team
    CUR[0] = 'team'
    top = M.get('top') or {}
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Team effort and capacity</div><h2>The team handled every lead <em>before the desk existed</em>. Now the desk multiplies them.</h2>
<div class=row style="margin-top:40px;gap:30px"><div class=card style="flex:1"><div class=k>Before the desk, by hand</div><div class=chk><i>✓</i>Every lead answered, late nights included</div><div class=chk><i>✓</i>Calls with owners</div><div class=chk><i>✓</i>Spanish leads answered in Spanish</div></div>
<div class=card style="flex:1"><div class=k>Since 16 Dec, on the desk</div>{f'<div class=note style="margin:0 0 8px;font-size:19px">{e(top.get("name",""))}, from the desk activity log</div><div class=row style="gap:30px"><div><div class="num g" style="font-size:80px">{top.get("open",0)}</div><div class=lbl style="font-size:20px">lead cards worked</div></div><div><div class="num t" style="font-size:80px">{top.get("sent",0)}</div><div class=lbl style="font-size:20px">pieces sent</div></div><div><div class="num b" style="font-size:80px">{top.get("download",0)}</div><div class=lbl style="font-size:20px">files saved</div></div></div>' if top else ''}</div>
<div class=card style="flex:.9;background:rgba(99,102,241,.18)"><div class=k>Ready for more</div><div class=lbl style="font-size:28px;margin:0">The same team can run <span class=g>several times today's lead volume</span>: reading, follow-ups and material are done by the desk, people do the talking.</div></div></div>'''))
    # next
    CUR[0] = 'next'
    KEYS.append(CUR[0]); P.append(page(f'''<div class=k>Where we stand: day {M['deskDays']} of a new system</div><h2>This is the start. <em>Every day it gets sharper.</em></h2>
<div class=row style="margin-top:36px;gap:30px"><div class=card style="flex:1"><div class=k>Built so far</div><div class=chk><i>✓</i>The lead desk, live since 16 Dec</div><div class=chk><i>✓</i>Playbook, alerts and Spanish support</div><div class=chk><i>✓</i>Living proposals and videos</div><div class=chk><i>✓</i>This report, rebuilt every morning</div></div>
<div class=card style="flex:1"><div class=k>Already working</div><div class=chk><i>✓</i>{M['answered']} of {M['total']} leads answered</div><div class=chk><i>✓</i>A {M['frtMedian']} minute typical first reply</div><div class=chk><i>✓</i>A full audit in hours, not days</div><div class=chk><i>✓</i>{M['offers']} owner{'s' if M['offers'] != 1 else ''} at offer or invoice</div></div>
<div class=card style="flex:1"><div class=k>Next</div><div class=chk><i>✓</i>Close the offers out</div><div class=chk><i>✓</i>Call every owner who reached us by phone</div><div class=chk><i>✓</i>Follow up every quiet lead</div><div class=chk><i>✓</i>Better leads with the ads team</div></div></div>
<div class=card style="margin-top:28px;background:linear-gradient(90deg,rgba(99,102,241,.25),rgba(37,211,102,.2));text-align:center"><div style="font:800 30px/1.35 Inter">Too early to judge by closed deals. <span class=g>The speed, the follow-up and the system are what we control, and they are in place.</span></div></div>'''))
    D = {}
    for k, h in zip(KEYS, P): D.setdefault(k, []).append(h)
    return D


def write(pages, out, extra_css=''):
    """pages: [html] in order. Numbers the pages, renders the PDF and returns the page count."""
    n = [0]
    def num(m): n[0] += 1; return f'{n[0]:02d}'
    body = re.sub('@@PN@@', num, ''.join(pages))
    html = f'<!doctype html><html><head><meta charset=utf-8><style>{CSS}{extra_css}</style></head><body>{body}</body></html>'
    hp = wpath('pdf', 'report.html'); open(hp, 'w').write(html)
    import asyncio
    from playwright.async_api import async_playwright
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 900})
            await pg.goto('file://' + hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(1500)
            await pg.pdf(path=out, width='1600px', height='900px', print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
            await b.close()
    asyncio.run(go())
    return len(pages)
