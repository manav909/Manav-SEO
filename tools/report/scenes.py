"""Every scene of the daily leadership video, built from today's desk data (metrics, quality, stories, map).
Visual language from the 18 Dec 2026 report Manav approved: dark cinematic, big numbers, real footage, real quotes."""
import json, random, html as H
from look import S, dur, an, cnt, base, window, T, LEAD
from common import wpath, ts
from datetime import datetime, timezone, timedelta

QC = {'ready': ('#22c55e', 'Ready to buy'), 'voice': ('#fbbf24', 'Voice contact'), 'talking': ('#38bdf8', 'In conversation'),
      'quiet': ('#7c8db5', 'Quiet after "more info"'), 'not': ('#f87171', 'Not a buyer')}
e = H.escape

def ist(at):
    d = datetime.fromtimestamp(ts(at), timezone.utc) + timedelta(hours=5, minutes=30)
    return d.strftime('%d %b, %I:%M %p').lstrip('0').replace(' 0', ' ').replace('AM', 'am').replace('PM', 'pm')

def gap_txt(sec):
    m = round(sec / 60)
    if m < 60: return m, ' min'
    h = round(sec / 3600, 1)
    return (int(h) if h == int(h) else h), ' h'

def scenes(M, Q, S_, MAP, A, only=None):
    """only: the scene keys to keep (the system chapters Manav asked for); every other scene is built as text and dropped."""
    A.setdefault('es_pic', ''); A.setdefault('alerts', []); A.setdefault('wall', []); A.setdefault('vid', [])
    """A = assets: {'chat_shot': path, 'wall': [(path, label)], 'es_pic': path, 'shots': {...}}"""
    out = []
    stories = S_.get('stories', [])[:2]
    # 1 title
    k = 'title'; D = dur(k)
    b = f'''<div class=abs style="left:120px;top:250px;width:1200px">
<div class=k style="{an('fade',0.3,1)}">Status report &middot; {e(M['dateLong'])}</div>
<h1 style="font-size:150px;{an('blur',0.5,1.3)}">WhatsApp<br>ad leads</h1>
<div style="font:800 60px/1.15 'Inter Display';margin-top:34px;{an('up',1.6,0.9)}"><span class=t>Every lead answered.</span><br>Every lead followed.</div>
<div class=note style="font-size:28px;margin-top:30px;{an('fade',2.8,1)}">From Manav's office &middot; Indi IT Solutions</div></div>
<div class=abs style="right:130px;top:190px;display:grid;gap:20px;width:430px">
<div class=card style="padding:26px 36px;{an('right',1.4)}"><div class=num style="font-size:96px">{cnt(M['total'],1.6)}</div><div class=lbl>US leads so far</div></div>
<div class=card style="padding:26px 36px;{an('right',2.0)}"><div class="num g" style="font-size:96px">{cnt(M['frtMedian'],2.2,suf=' min')}</div><div class=lbl>typical first reply</div></div>
<div class=card style="padding:26px 36px;{an('right',2.6)}"><div class="num t" style="font-size:96px">{cnt(M['offerValue'],2.8,pre='$')}</div><div class=lbl>in offers and invoices out</div></div></div>
<div class=abs style="left:0;top:0;width:300px;height:1080px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.10),transparent);{an('sweep',1.2,2.2,'ease-in-out')}"></div>'''
    out.append((k, b, D))

    # 2 numbers
    k = 'numbers'; D = dur(k)
    tiles = [(M['total'], '', 'leads from our WhatsApp ads', '', 0.9), (len(M['states']), '', 'US states', 'b', 3.0), (M['answeredPct'], '%', f"answered ({M['answered']} of {M['total']})", 'g', S(k, 1)),
             (M['frtMedian'], ' min', 'typical first reply', 'g', S(k, 2)), (M['frt5'], '', 'answered within 5 minutes', 't', S(k, 2) + 2.6)]
    cells = ''.join(f'<div class=card style="{an("pop",at,0.7)}"><div class="num {c}" style="font-size:150px">{cnt(n,at+0.1,1.1,suf=s)}</div><div class=lbl>{l}</div></div>' for n, s, l, c, at in tiles)
    b = f'''<div class=k style="{an('fade',0.3)}">Since {e(M['sinceLong'])}</div><h2 style="{an('up',0.4)}">Every lead counted, <em>every lead answered</em>.</h2>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:30px;margin-top:50px">{cells}</div>'''
    out.append((k, b, D))

    # 3 days, states, language
    k = 'days'; D = dur(k)
    mx = max([v for _, v in M['days']] or [1]); n = len(M['days']); bw = max(40, min(84, int(700 / max(1, n)) - 20))
    bars = ''
    for i, (d, v) in enumerate(M['days']):
        at = 0.8 + i * min(0.35, 2.4 / max(1, n)); h = int(420 * v / mx); col = '#4ade80' if v == mx else '#818cf8'
        bars += f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:520px;width:{bw+20}px"><div class=num style="font-size:{48 if n<10 else 34}px;margin-bottom:12px;{an("fade",at+0.4,0.5)}">{v}</div><div style="width:{bw}px;height:{max(h,6)}px;border-radius:14px;background:{col};transform-origin:bottom;{an("grow",at,0.9)}"></div><div style="font:800 {22 if n<10 else 17}px Inter;color:#c7cfe8;margin-top:14px;white-space:nowrap">{d}</div></div>'
    chips = ''.join(f'<span class=pill style="background:rgba(99,102,241,.25);color:#e0e7ff;margin:0 12px 14px 0;font-size:24px;{an("pop",S(k,1)+0.2+i*0.18,0.5)}">{s}</span>' for i, s in enumerate(M['states'][:16]))
    tot = max(1, M['total']); en_len = 534 * M['en'] / tot
    b = f'''<div class=k style="{an('fade',0.3)}">Where the leads came from</div><h2 style="{an('up',0.4)}">Leads from <em>{len(M['states'])} US states</em>.</h2>
<div class=row style="margin-top:40px;gap:50px;align-items:flex-end"><div class=card style="display:flex;gap:6px;padding:30px 34px">{bars}</div>
<div style="flex:1"><div>{chips}</div>
<div class=row style="margin-top:24px;align-items:center;gap:40px;{an('up',S(k,2))}"><svg width=220 height=220 viewBox="0 0 220 220"><g transform="rotate(-90 110 110)"><circle cx=110 cy=110 r=85 fill=none stroke="#1e2a55" stroke-width=40 /><circle cx=110 cy=110 r=85 fill=none stroke="#818cf8" stroke-width=40 stroke-dasharray="{en_len:.0f} 534" style="animation:fade .8s ease {S(k,2)+.2:.2f}s both"/><circle cx=110 cy=110 r=85 fill=none stroke="#38bdf8" stroke-width=40 stroke-dasharray="{534-en_len-4:.0f} 534" stroke-dashoffset=-{en_len+4:.0f} style="{an('fade',S(k,2)+1.2,.6)}"/></g></svg>
<div><div class=num style="font-size:80px">{cnt(M['en'],S(k,2)+.2)} <span style="font-size:34px;color:#c7cfe8">English</span></div><div class="num s" style="font-size:80px;margin-top:10px">{cnt(M['es'],S(k,2)+1.2)} <span style="font-size:34px;color:#c7cfe8">Spanish</span></div></div></div></div></div>'''
    out.append((k, b, D))

    # 4 quality tiles
    k = 'quality'; D = dur(k)
    order = [c for c in QC if M.get('cats', {}).get(c)]
    cat_at = {c: S(k, i + 1) for i, c in enumerate(order)}
    days = sorted(set((x['firstAt'] or '')[:10] for x in Q if x.get('firstAt')))[-8:]
    ncol = max(1, len(days)); per = max(1, max(sum(1 for x in Q if (x['firstAt'] or '')[:10] == d) for d in days) if days else 1)
    th = max(40, min(66, int(640 / per) - 10)); fs1, fs2 = (18, 15) if th >= 60 else (15, 12)
    cols = ''
    for di, d in enumerate(days):
        tiles = ''
        for r in [x for x in Q if (x['firstAt'] or '')[:10] == d]:
            c = QC[r['cat']][0]; ix = Q.index(r); tc = cat_at.get(r['cat'], 2) + 0.12 * (ix % 6)
            tiles += f'<div style="position:relative;border-radius:12px;margin-bottom:8px;min-height:{th}px;{an("pop",0.9+ix*0.07,.4)}"><div style="position:absolute;inset:0;border-radius:12px;background:#26325f"></div><div style="position:absolute;inset:0;border-radius:12px;background:{c};{an("fade",tc,.5)}"></div><div style="position:relative;padding:7px 10px;color:#0a1022"><div style="font:800 {fs1}px/1.15 Inter;color:#0a1022">{e(r.get("name") or r.get("place") or "")}</div><div style="font:600 {fs2}px/1.2 Inter;opacity:.8;margin-top:2px;{an("fade",tc,.5)}">{e(r["why"])}{" &middot; ES" if r.get("lang")=="ES" else ""}</div></div></div>'
        lbl = datetime.strptime(d, '%Y-%m-%d').strftime('%d %b').lstrip('0')
        cols += f'<div style="flex:1;min-width:0"><div style="font:800 20px Inter;color:#c7cfe8;text-align:center;margin-bottom:10px;{an("fade",0.6+di*.08,.4)}">{lbl}</div>{tiles}</div>'
    leg = ''.join(f'<div style="display:flex;gap:16px;align-items:center;margin-bottom:16px;{an("right",cat_at[c],.6)}"><div style="width:84px;height:84px;border-radius:20px;background:{QC[c][0]};color:#0a1022;font:900 48px/84px Inter Display;text-align:center;flex:none">{M["cats"][c]}</div><div class=lbl style="margin:0;font-size:26px">{QC[c][1]}</div></div>' for c in order)
    b = f'''<div class=k style="{an('fade',0.3)}">Lead quality, for the ads team</div><h2 style="{an('up',0.4)}">Every lead, one tile: <em>a handful are real buyers</em>.</h2>
<div class=row style="margin-top:26px;gap:36px;align-items:flex-start"><div class=card style="flex:2.5;padding:20px 22px;display:flex;gap:10px">{cols}</div><div style="flex:.85;padding-top:20px">{leg}</div></div>'''
    out.append((k, b, D))

    # 5 ads fix with map
    k = 'adsfix'; D = dur(k)
    act = set(MAP.get('active', []))
    sp = ''.join(f'<path d="{p["d"]}" fill="{"#2a3876" if p["id"] in act else "#151f45"}"/>' for p in MAP['states'])
    dots = ''
    rnd = random.Random(3)
    for i, (fips, cat) in enumerate(MAP.get('dots', [])):
        c = MAP['centroid'].get(fips)
        if not c: continue
        x, y = c[0] + rnd.uniform(-16, 16), c[1] + rnd.uniform(-12, 12)
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{QC[cat][0]}" stroke="#0b1430" stroke-width="3" style="transform-box:fill-box;transform-origin:center;{an("pop",0.8+i*0.1,.5)}"/>'
    ideas = ['Say "for business owners" in the ad', 'Ask their business and city in the first message', 'Give every ad its own first line', 'Run Spanish ads as their own set']
    il = ''.join(f'<div class=chk style="font-size:32px;{an("right",S(k,i+2),.6)}"><i>{i+1}</i>{t}</div>' for i, t in enumerate(ideas))
    b = f'''<div class=k style="{an('fade',0.3)}">Lead quality, for the ads team</div><h2 style="{an('up',0.4)}">Better leads <em>start in the ad</em>.</h2>
<div class=row style="margin-top:30px;gap:50px;align-items:flex-start"><div class=card style="flex:1.15;padding:20px;{an('zoomin',0.4,.9)}"><svg viewBox="0 0 975 610" width="100%"><g>{sp}</g><path d="{MAP["borders"]}" fill="none" stroke="#0b1430" stroke-width="1.2"/>{dots}</svg></div>
<div style="flex:1;padding-top:20px"><div class=k style="font-size:20px;{an('fade',S(k,1))}">What would help the ads</div>{il}</div></div>'''
    out.append((k, b, D))

    # 6 spanish
    k = 'spanish'; D = dur(k)
    es = A.get('spanish') or {}
    pic = f'<div style="position:relative;width:420px;{an("zoomin",S(k,2),1)}"><img class=shot src="{A["es_pic"]}" style="width:420px;height:525px;object-fit:cover;object-position:top"><span class=pill style="position:absolute;left:-30px;top:-20px;background:#38bdf8;color:#04121f">EN ESPAÑOL</span></div>' if A.get('es_pic') else ''
    b = f'''<div class=k style="{an('fade',0.3)}">Spanish speaking leads</div><h2 style="{an('up',0.4)}">We don't speak Spanish. <em>Every Spanish lead got a Spanish reply.</em></h2>
<div class=row style="margin-top:44px;gap:50px">
<div style="flex:1.2">
 {f'<div class="bub them" style="{an("left",1.6,.6)}">{e(es["them"])}<small style="{an("fade",2.6,.6)}">ENGLISH ON THE DESK: "{e(es["themEn"])}"</small></div>' if es.get('them') else ''}
 {f'<div class="bub us" style="margin-top:26px;{an("right",S(k,1)+0.6,.6)}">{e(es["us"])}<small style="{an("fade",S(k,1)+1.8,.6)}">ENGLISH: "{e(es["usEn"])}"</small></div>' if es.get('us') else ''}
 <div class=row style="margin-top:34px;gap:26px"><div class=card style="flex:1;{an('up',S(k,1)+2.6)}"><div class="num s" style="font-size:96px">{cnt(M['esAnswered'],S(k,1)+2.8,.8)} of {M['es']}</div><div class=lbl style="font-size:24px">answered in Spanish</div></div>
 <div class=card style="flex:1;{an('up',S(k,1)+3.2)}"><div class="num s" style="font-size:96px">{cnt(M['esTranslated'],S(k,1)+3.4)}</div><div class=lbl style="font-size:24px">messages translated for the team</div></div></div>
</div>{pic}</div>'''
    out.append((k, b, D))

    # 7 process
    k = 'process'; D = dur(k)
    steps = [('Lead writes', 'any hour', 0), ('First reply', f"{M['frtMedian']} min typical", 1), ('Learn the business', 'same chat', 2), ('Free check', 'within hours', 3), ('Offer, $350', 'one clear price', 4), ('Invoice', 'after the yes', 5), ('Work live', '3 to 5 days', 5)]
    st = ''
    for i, (a_, b_, si) in enumerate(steps):
        at = S(k, si) + (0.9 if i == 6 else 0.1) + (0.4 if i == 0 else 0)
        st += f'<div style="flex:1;text-align:center;{an("up",at,.6)}"><div style="width:96px;height:96px;border-radius:50%;margin:0 auto 22px;background:linear-gradient(135deg,#6366f1,#22c55e);font:900 44px/96px Inter Display;position:relative;z-index:2;animation:glow 1.6s ease {at+.3:.2f}s 1 both">{i+1}</div><div class=lbl style="font-size:30px;margin:0">{a_}</div><div class="note t" style="font:800 26px Inter;margin-top:10px;color:#5eead4">{b_}</div></div>'
    fun = [('Leads', M['total']), ('Answered', M['answered']), ('Real buyers', M.get('real', 0)), ('Offer out', M['offers']), ('Invoice out', M['invoices'])] + ([('Won', M['won'])] if M['won'] else [])
    fb = ''.join(f'<div style="display:flex;align-items:center;gap:24px;margin-bottom:12px"><div style="width:300px;text-align:right;font:700 26px Inter;color:#dfe5ff">{a}</div><div style="height:30px;border-radius:15px;background:linear-gradient(90deg,#6366f1,#5eead4);width:{max(50,v/max(1,M["total"])*1000):.0f}px;transform-origin:left;{an("growx",S(k,4)+1+i*.25,.8)}"></div><div class=num style="font-size:46px">{v}</div></div>' for i, (a, v) in enumerate(fun))
    b = f'''<div class=k style="{an('fade',0.3)}">Our process, stage by stage</div><h2 style="{an('up',0.4)}">A clear path from <em>"more info"</em> to a paid project.</h2>
<div style="position:relative;margin-top:60px"><div style="position:absolute;left:7%;right:7%;top:46px;height:6px;border-radius:3px;background:linear-gradient(90deg,#6366f1,#22c55e);transform-origin:left;{an('growx',S(k,1),S(k,5)-S(k,1)+1.5,'linear')}"></div><div class=row style="gap:10px">{st}</div></div>
<div class=card style="margin-top:46px;padding:30px 40px">{fb}</div>'''
    out.append((k, b, D))

    # 8 trust
    k = 'trust'; D = dur(k)
    pr = [('&#128269;', 'Proof before price', 'A free check of their own site and Google, before any money talk', S(k, 1)),
          ('&#36;', 'One clear price', '$350 everywhere, scope on a professional invoice', S(k, 2)),
          ('&#9878;', 'Honest promises', 'We guarantee the work, never "page 1"', S(k, 3)),
          ('&#9200;', 'Their hours', "Replies in US daytime; each lead's local time on the desk", S(k, 4)),
          ('&#127758;', 'Their language', 'Spanish-speaking owners answered in Spanish', S(k, 4) + 1.6),
          ('&#128260;', 'A living proposal', 'When their terms change, the proposal and video are remade', S(k, 5))]
    cards = ''.join(f'<div class=card style="padding:26px 30px;{an("pop",at,.6)}"><div style="display:flex;gap:18px;align-items:center"><div style="flex:none;width:64px;height:64px;border-radius:18px;background:linear-gradient(135deg,#6366f1,#22c55e);font:900 32px/64px Inter;text-align:center">{ic}</div><div class=lbl style="margin:0;font-size:32px">{t}</div></div><div class=note style="font-size:24px;margin-top:12px">{d}</div></div>' for ic, t, d, at in pr)
    quotes = [x for s in stories for x in s['events'] if x['who'] == 'them'][-2:] if stories else []
    qb = ''.join(f'<div class="bub them" style="font-size:28px;{an("pop",S(k,5)+0.8+i*0.8,.5)}"><b>{e(q["text"])}</b><small>{e(q.get("from",""))}</small></div>' for i, q in enumerate(quotes))
    b = f'''<div class=k style="{an('fade',0.3)}">How we earn a US owner's trust</div><h2 style="{an('up',0.4)}">Built around <em>how US owners buy</em>.</h2>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:40px">{cards}</div>
{f'<div class=row style="margin-top:28px;gap:30px;align-items:center;{an("up",S(k,5),.7)}"><div class=k style="margin:0;font-size:22px;color:#4ade80">What owners wrote back</div>{qb}</div>' if qb else ''}'''
    out.append((k, b, D))

    # 9 stories
    for si, s in enumerate(stories if only is None else []):
        k = f'story{si+1}'; D = dur(k)
        ev = s['events']; nS = len(T[k]['starts'])
        times = [S(k, min(nS - 1, 1 + int(j * (nS - 1) / max(1, len(ev))))) + (0.3 if j % 2 else 0) for j in range(len(ev))]
        fsz, mb = (27, 14) if len(ev) <= 6 else (23, 10) if len(ev) <= 8 else (20, 8)
        ch = ''.join(f'<div class="bub {"them" if x["who"]=="them" else "us"}" style="margin-bottom:{mb}px;font-size:{fsz}px;padding:{mb+2}px 18px;max-width:700px;{an("left" if x["who"]=="them" else "right",times[j],.5)}">{"<b>" if x["who"]=="them" else ""}{e(x["text"])}{"</b>" if x["who"]=="them" else ""}<small style="font-size:{19 if len(ev) <= 6 else 15}px;margin-top:3px">{ist(x["at"])}</small></div>' for j, x in enumerate(ev))
        gaps = ''
        for gi, (a, bb, lab) in enumerate((s.get('gaps') or [])[:3]):
            v, suf = gap_txt(ts(ev[bb]['at']) - ts(ev[a]['at'])); at = times[bb] + 0.2
            gaps += f'<div class=card style="padding:24px 34px;{an("right",at)}"><div class="num {["g","t","a"][gi]}" style="font-size:96px">{cnt(v,at+.2,.8,suf=suf,dec=1 if isinstance(v,float) else 0)}</div><div class=lbl>{e(lab)}</div></div>'
        b = f'''<div class=k style="{an('fade',0.3)}">{e(s['kicker'])}</div><h2 style="{an('up',0.4)}">{s['headline']}</h2>
<div class=row style="margin-top:34px;gap:60px">
<div style="flex:1;background:#0b1a12 linear-gradient(180deg,rgba(37,211,102,.10),rgba(37,211,102,.02));border-radius:32px;padding:28px 34px;height:700px;overflow:hidden;position:relative"><div style="position:absolute;left:34px;right:34px;bottom:28px">{ch}</div></div>
<div style="width:560px;display:grid;gap:26px;align-content:start">{gaps}
 <div class=note style="font-size:22px;{an('fade',S(k,1))}">Real messages from the chat. Times are India time.</div></div></div>'''
        out.append((k, b, D))
        k = f'story{si+1}why'; D = dur(k)
        wl = ''.join(f'<div class=chk style="font-size:36px;{an("left",S(k,min(i+1,len(T[k]["starts"])-1))+0.2*i,.6)}"><i>✓</i>{e(t)}</div>' for i, t in enumerate(s['why']))
        badges = ''.join(f'<span class=pill style="background:{["#fbbf24","#4ade80","#38bdf8"][i%3]};color:#111;font-size:26px">{e(x)}</span>' for i, x in enumerate(s.get('badges') or []))
        vid = f'''<div style="position:relative;width:{A['vid'][si]['bw']}px;height:{A['vid'][si]['bh']}px;{an('zoomin',S(k,1),.9)}"><div id=ov style="position:absolute;inset:0;border-radius:28px;background:#000;box-shadow:0 40px 100px rgba(0,0,0,.6);border:6px solid #1d2952"></div>
<span class=pill style="position:absolute;left:-24px;top:-22px;background:#ef4444;color:#fff;z-index:3">&#9654; {e(s.get('videoLabel') or 'THEIR VIDEO')}</span></div>''' if A['vid'][si] else ''
        b = f'''<div class=k style="{an('fade',0.3)}">{e(s.get('whyKicker') or 'Why they were ready')}</div><h2 style="{an('up',0.4)}">{s.get('whyHeadline') or 'They saw <em>their own business</em>, not a brochure.'}</h2>
<div class=row style="margin-top:50px;gap:70px">
<div style="flex:1">{wl}
<div class=row style="margin-top:30px;gap:20px;flex-wrap:wrap;{an('up',S(k,len(T[k]['starts'])-1))}">{badges}</div></div>{vid}</div>'''
        out.append((k, b, D))

    # 10 wall
    k = 'wall'; D = dur(k)
    W_ = A['wall'][:6]
    mw = ''.join(f'<div style="{an("zoomin",S(k,1+min(i//2,2))+0.4*(i%2),.8)}"><img class=shot src="{f}" style="width:100%;height:440px;object-fit:cover;object-position:top"><div class=lbl style="font-size:22px;text-align:center">{e(t)}</div></div>' for i, (f, t) in enumerate(W_))
    b = f'''<div class=k style="{an('fade',0.3)}">What we send to US business owners</div><h2 style="{an('up',0.4)}">Every piece is <em>made for one lead</em>.</h2>
<div style="display:grid;grid-template-columns:repeat({max(1,len(W_))},1fr);gap:24px;margin-top:40px;perspective:1400px">{mw}</div>
<div class=row style="margin-top:26px;gap:30px;{an('up',S(k,4))}"><div class=card style="flex:1;padding:20px 34px"><span class="num t" style="font-size:80px">{cnt(M['pieces'],S(k,4)+.2)}</span><span class=lbl style="font-size:30px">&nbsp; personal pieces</span></div><div class=card style="flex:1;padding:20px 34px"><span class="num b" style="font-size:80px">{cnt(M['checks'],S(k,4)+.5)}</span><span class=lbl style="font-size:30px">&nbsp; live Google and Maps checks</span></div></div>'''
    out.append((k, b, D))

    # 11 desk footage
    k = 'desk'; D = dur(k)
    caps = [('Every lead in one table', S(k, 1)), ('Search: type a name', S(k, 2)), ('Close chance, how to win, how to think', S(k, 3)), ('Material made for this lead', S(k, 4)), ('Ask for a video, PDF or picture', S(k, 5)), ('The desk reads the chat and suggests the reply', S(k, 6))]
    cl = ''.join(f'<div class=card style="padding:18px 22px;margin-bottom:16px;{an("right",at,.6)}"><div style="font:800 26px/1.25 Inter"><span class=t>&#10003;</span> {t}</div></div>' for t, at in caps)
    b = f'''<div class=k style="position:absolute;left:120px;top:96px;{an('fade',0.2)}">Our system &middot; the Indi IT lead desk, live</div>{window('seoseason.com/sales-desk')}
<div style="position:absolute;left:1410px;top:150px;width:440px">{cl}</div>'''
    out.append((k, b, D))

    # 12 alerts
    k = 'alerts'; D = dur(k)
    NT = A['alerts']
    tms = [S(k, 1) + 1.0, S(k, 2), S(k, 2) + 1.4, S(k, 3), S(k, 3) + 1.6]
    nt = ''.join(f'<div style="background:rgba(255,255,255,.9);border-radius:22px;padding:14px 16px;margin-bottom:10px;color:#0d1636;display:flex;gap:12px;{an("down",tms[i % len(tms)],.6)}"><div style="flex:none;width:40px;height:40px;border-radius:10px;background:#4f46e5;color:#fff;font:900 15px/40px Inter;text-align:center">IT</div><div><div style="display:flex;justify-content:space-between;font:700 13px Inter;color:#5b6688"><span>INDI IT SALES DESK</span><span>now</span></div><div style="font:800 18px/1.25 Inter;margin-top:2px">{e(t)}</div><div style="font:500 15px/1.3 Inter;color:#3b4566;margin-top:2px">{e(bb)}</div></div></div>' for i, (t, bb) in enumerate(NT[:5]))
    b = f'''<div class=k style="{an('fade',0.3)}">Alerts at work, any hour</div><h2 style="{an('up',0.4)}">Nothing gets missed, <em>at any hour</em>.</h2>
<div style="position:absolute;left:120px;top:300px;width:440px;height:740px;border-radius:56px;border:12px solid #0e1630;box-shadow:0 40px 100px rgba(0,0,0,.6),0 0 0 2px #2d3a6b;overflow:hidden;background:radial-gradient(500px 500px at 30% 10%,#6d5dfc,transparent 60%),linear-gradient(170deg,#1b2a6b,#0b1430);padding:30px 16px;{an('up',0.6,.8)}"><div style="text-align:center;font:600 18px Inter;color:#dfe5ff">{e(M['weekday'])}</div><div style="text-align:center;font:800 80px/1 Inter Display;margin:4px 0 20px">2:07</div><div style="display:flex;flex-direction:column">{nt}</div></div>
<div style="position:absolute;left:640px;top:330px;width:620px">
 <div class=chk style="{an('right',S(k,1),.6)}"><i>✓</i>A lead writes or calls: their words and the exact reply</div>
 <div class=chk style="{an('right',S(k,2),.6)}"><i>✓</i>Material ready: audit, video, plan, invoice</div>
 <div class=chk style="{an('right',S(k,3),.6)}"><i>✓</i>New terms from a client: the proposal is remade</div>
 <div class=chk style="{an('right',S(k,3)+1.6,.6)}"><i>✓</i>Follow-ups due and practice questions</div></div>
<div class=phone style="left:1400px;top:140px;width:384px;height:803px;{an('up',1.0,.8)}"></div>
<span class=pill style="position:absolute;left:1370px;top:118px;background:#ef4444;color:#fff;z-index:5;{an('pop',1.4,.4)}">&#9679; LIVE SCREEN</span>'''
    out.append((k, b, D))

    # 13 playbook footage
    k = 'playbook'; D = dur(k)
    caps = [('10 "How to think" rules', S(k, 1)), ('6 step method, first reply to paid', S(k, 3)), ('26 situations, exact replies', S(k, 3) + 2.0), ('English and Spanish', S(k, 3) + 4.5), ('10 practice drills', S(k, 3) + 7.5), ('A "How to think" note on every lead', S(k, 5))]
    cl = ''.join(f'<div class=card style="padding:18px 22px;margin-bottom:16px;{an("right",at,.6)}"><div style="font:800 26px/1.25 Inter"><span class=t>&#10003;</span> {t}</div></div>' for t, at in caps)
    b = f'''<div class=k style="position:absolute;left:120px;top:96px;{an('fade',0.2)}">How the team is trained &middot; the desk's Playbook</div>{window('seoseason.com/sales-desk?tab=book')}
<div style="position:absolute;left:1410px;top:150px;width:440px">{cl}</div>'''
    out.append((k, b, D))

    # 14 team + flow
    k = 'team'; D = dur(k)
    top = M.get('top') or {}
    rnd = random.Random(7); cols4 = ['#22c55e', '#fbbf24', '#7c8db5', '#f87171']; lanes = [200, 320, 440, 560]
    fl = ''
    for i_ in range(140):
        lane = rnd.choices([0, 1, 2, 3], [2, 6, 6, 8])[0]; at = 0.6 + i_ * (D - 4) / 140
        fl += f'<div style="position:absolute;left:0;top:0;width:26px;height:18px;border-radius:5px;background:#a5b4fc;--sy:{rnd.randint(120,700)}px;--ly:{lanes[lane]+rnd.randint(-28,28)}px;--c:{cols4[lane]};--lx:{rnd.randint(540,840)}px;animation:flow 2.6s cubic-bezier(.4,0,.2,1) {at:.2f}s both"></div>'
    lab = ''.join(f'<div style="position:absolute;left:900px;top:{y-16}px;font:800 22px Inter;color:{c};white-space:nowrap">{t}</div>' for y, c, t in zip(lanes, cols4, ['Ready to buy', 'Voice contact', 'Nurture', 'Screened out']))
    b = f'''<div class=k style="{an('fade',0.3)}">Team effort and capacity</div><h2 style="{an('up',0.4)}">Ready for <em>big flows</em> of leads.</h2>
<div style="position:absolute;left:100px;top:240px;width:900px;height:760px">{fl}
 <div style="position:absolute;left:330px;top:380px;width:170px;height:170px;margin:-85px 0 0 -85px;border-radius:40px;background:linear-gradient(135deg,#4f46e5,#22c55e);box-shadow:0 0 80px rgba(99,102,241,.6);display:flex;align-items:center;justify-content:center;text-align:center;font:900 26px/1.1 Inter;z-index:3">LEAD<br>DESK</div>{lab}</div>
<div style="position:absolute;left:1180px;top:260px;width:640px;display:grid;gap:22px">
 <div class=card style="{an('right',S(k,0)+.6)}"><div class=k style="font-size:18px">Before the desk &middot; by hand</div><div class=lbl style="margin:0">Every lead answered, late nights included</div></div>
 {f'<div class=card style="{an("right",S(k,1))}"><div class=k style="font-size:18px">Since 16 Dec &middot; {e(top.get("name",""))} on the desk</div><div class=row style="gap:34px"><div><div class="num g" style="font-size:90px">{cnt(top.get("open",0),S(k,1)+1.5)}</div><div class=lbl style="font-size:22px">lead cards worked</div></div><div><div class="num t" style="font-size:90px">{cnt(top.get("sent",0),S(k,1)+2.8,.8)}</div><div class=lbl style="font-size:22px">pieces sent</div></div></div></div>' if top else ''}
 <div class=card style="background:linear-gradient(90deg,rgba(99,102,241,.3),rgba(37,211,102,.22));{an('pop',S(k,2),.8)}"><div style="font:900 40px/1.15 'Inter Display'">Same team.<br><span class=g>Several times today's volume.</span></div></div></div>
<style>@keyframes flow{{0%{{opacity:0;transform:translate(-80px,var(--sy)) scale(.8)}}10%{{opacity:1}}45%{{transform:translate(318px,368px) scale(.5);background:#a5b4fc}}55%{{transform:translate(360px,368px) scale(.6);background:var(--c)}}100%{{opacity:1;transform:translate(var(--lx),var(--ly)) scale(1);background:var(--c)}}}}</style>'''
    out.append((k, b, D))

    # 15 next
    k = 'next'; D = dur(k)
    c1 = ['The lead desk, live since 16 Dec', 'Playbook, alerts, Spanish', 'Living proposals and videos']
    c2 = [f"{M['answered']} of {M['total']} leads answered", f"{M['frtMedian']} minute first reply", f"{M['offers']} owner{'s' if M['offers'] != 1 else ''} at offer or invoice"]
    c3 = ['Close the offers out', 'Call every owner who phoned', 'Better leads with the ads team']
    def col(title, items, at):
        return f'<div class=card style="flex:1;{an("up",at,.7)}"><div class=k style="font-size:20px">{title}</div>' + ''.join(f'<div class=chk style="font-size:29px;{an("left",at+.4+i*.35,.5)}"><i>✓</i>{t}</div>' for i, t in enumerate(items)) + '</div>'
    b = f'''<div class=k style="{an('fade',0.3)}">Where we stand &middot; day {M['deskDays']} of a new system</div><h2 style="{an('up',0.4)}">This is the start. <em>Every day it gets sharper.</em></h2>
<div class=row style="margin-top:44px;gap:30px">{col('Built so far', c1, S(k,0)+.8)}{col('Already working', c2, S(k,2))}{col('Next', c3, S(k,3))}</div>
<div class=card style="margin-top:30px;text-align:center;background:linear-gradient(90deg,rgba(99,102,241,.3),rgba(37,211,102,.22));{an('pop',S(k,1)+.3,.7)}"><div style="font:800 34px/1.3 Inter">Too early to judge by closed deals. <span class=g>Speed, follow-up and the system are in place.</span></div></div>'''
    out.append((k, b, D))

    # 16 close
    k = 'close'; D = dur(k) + 3.0
    b = f'''<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
<div style="font:900 110px/1.1 'Inter Display';{an('blur',S(k,0),1)}">Every lead answered.</div>
<div style="font:900 110px/1.1 'Inter Display';color:#5eead4;{an('blur',S(k,1),1)}">Every lead followed.</div>
<div style="font:800 34px Inter;letter-spacing:10px;color:#a5b4fc;margin-top:60px;{an('fade',S(k,1)+1.3,1)}">INDI IT SOLUTIONS</div>
<div class=note style="font-size:28px;{an('fade',S(k,1)+1.9,1)}">From Manav's office</div></div>'''
    out.append((k, b, D))
    return [(k, base(k, b, D), D) for k, b, D in out if only is None or k in only]
