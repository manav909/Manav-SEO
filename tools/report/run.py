"""Daily leadership report for the Indi IT WhatsApp ad leads: PDF + cinematic video, rebuilt every morning from the live desk.
    python3 run.py prepare   # fetch the desk, write brief.json for the morning session
    python3 run.py check     # validate quality.json and stories.json written by the session
    python3 run.py build     # media, map, voice, footage, PDF, video (about 25 to 35 minutes on 2 cores)
    python3 run.py sheet     # contact sheets of the PDF and video to look at before publishing
    python3 run.py publish   # upload and put the report on the desk Dashboard (owner), with a phone alert
See README.md in this folder for the standard."""
import asyncio, json, os, re, subprocess, sys, base64, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import W, wpath, jload, jsave, desk_report, metrics, brief, media, ts, state_of, FIPS, STATES, chat_of, TOKEN, API, HERE, DESK_LAUNCH, no_dash

def sh(cmd, **kw):
    print('$', cmd if isinstance(cmd, str) else ' '.join(cmd), flush=True)
    return subprocess.run(cmd, shell=isinstance(cmd, str), check=True, **kw)

def edition_ctx(rep):
    """Edition number, theme, the last editions and Manav's open asks (on-demand chapters)."""
    from themes import pick
    L = rep.get('leader') or {}; eds = L.get('editions') or []
    today = ist_now().strftime('%Y-%m-%d')
    past = [x for x in eds if x.get('date') != today]
    same = next((x for x in eds if x.get('date') == today), None)
    first = datetime(2026, 12, 18).date()  # the first report, approved 18 Dec 2026
    no = same['no'] if same and same.get('no') else ((past[-1].get('no') or 0) + 1 if past else (ist_now().date() - first).days + 1)
    theme = same['theme'] if same and same.get('theme') else pick(past or [{'theme': 'midnight'}])  # the reports before editions used the midnight look
    return {'no': no, 'date': today, 'theme': theme, 'editions': past[-8:], 'asks': L.get('asks') or [], 'prevAt': (past[-1].get('at') if past else None)}

def prepare():
    from facts import facts
    rep = desk_report(31); jsave(rep, 'report.json')
    jsave(brief(rep), 'brief.json')
    M = metrics(rep); jsave(M, 'metrics_base.json')
    ctx = edition_ctx(rep); jsave(ctx, 'edition_ctx.json')
    F = facts(rep, [], ctx['prevAt']); jsave(F, 'facts.json')
    print(f"leads {M['total']}, offers {M['offers']}, answered {M['answered']}. Edition {ctx['no']}, theme {ctx['theme']}, "
          f"{len(F['insights'])} patterns, {len(F['spots'])} fresh pieces, {len(ctx['asks'])} open asks from Manav.")
    print(f"Now write {wpath('quality.json')}, {wpath('stories.json')} and {wpath('edition.json')} (README). Start from: python3 run.py plan")

def plan():
    """Prints a starting edition.json from today's facts (fresh patterns, a new spotlight, every open ask)."""
    from facts import facts
    from edition import auto_plan
    rep = jload('report.json'); ctx = jload('edition_ctx.json'); S = jload('stories.json', default={'stories': []})
    F = facts(rep, jload('quality.json', default=[]), ctx['prevAt'])
    print(json.dumps(auto_plan(F, S, ctx['asks'], ctx['editions']), indent=1, ensure_ascii=False))

def check():
    from check import check as chk
    from facts import facts
    from edition import check_plan
    rep = jload('report.json'); ctx = jload('edition_ctx.json'); Q = jload('quality.json', default=[]); S = jload('stories.json', default={})
    errs = chk(rep, Q, S)
    P = jload('edition.json')
    if not P: errs.append('edition.json missing: write it (README "The edition"); python3 run.py plan prints a starting point')
    else:
        F = facts(rep, Q, ctx['prevAt']); jsave(F, 'facts.json')
        M = metrics(rep, Q)
        errs += check_plan(P, F, S, ctx['asks'], ctx['editions'], rep, M)
        if any(sg.get('type') == 'topic' and sg.get('id') == 'spanish' for sg in P.get('segments') or []) and not S.get('spanish'):
            errs.append('stories.json: the Spanish chapter was asked for, so add "spanish"')
    print('\n'.join(errs) if errs else 'OK: quality.json, stories.json and edition.json pass')
    if errs: sys.exit(1)

def ist_now(): return datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)

def tts(N):
    import numpy as np, soundfile as sf
    if not os.path.exists('/tmp/tts/kokoro-v1.0.onnx'):
        os.makedirs('/tmp/tts', exist_ok=True)
        for f in ('voices-v1.0.bin', 'kokoro-v1.0.onnx'):
            sh(['curl', '-sL', '-o', f'/tmp/tts/{f}', f'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}'])
    from kokoro_onnx import Kokoro
    k = Kokoro('/tmp/tts/kokoro-v1.0.onnx', '/tmp/tts/voices-v1.0.bin')
    T = {}; old = jload('vid', 'narr_done.json', default={})
    for key, t in N.items():
        wav = wpath('vid', f'{key}.wav')
        if old.get(key) != t or not os.path.exists(wav):
            a, sr = k.create(t, voice='af_heart', speed=1.0, lang='en-us'); sf.write(wav, a.astype(np.float32), sr)
        a, sr = sf.read(wav)
        sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
        win = int(.02 * sr); e = np.array([np.sqrt(np.mean(a[i:i + win] ** 2)) for i in range(0, len(a) - win, win)])
        sil = e < max(e) * 0.04; gaps = []; i = 0
        while i < len(sil):
            if sil[i]:
                j = i
                while j < len(sil) and sil[j]: j += 1
                if (j - i) * .02 >= 0.16 and i > 0 and j < len(sil): gaps.append((i + j) / 2 * .02)
                i = j
            else: i += 1
        dur = len(a) / sr; L = [len(s) for s in sents]; prop = list(np.cumsum([0] + L)[:-1] / sum(L) * dur)
        starts = [0]; pool = list(gaps)
        for p in prop[1:]:
            cand = [g for g in pool if g > starts[-1] + 0.3]
            if cand:
                g = min(cand, key=lambda g: abs(g - p))
                if abs(g - p) < 2.5: starts.append(g); pool.remove(g); continue
            starts.append(max(p, starts[-1] + 0.5))
        T[key] = {'dur': round(dur, 2), 'sents': sents, 'starts': [round(x, 2) for x in starts]}
    jsave(T, 'vid', 'timing.json'); jsave(N, 'vid', 'narr_done.json')

def make_map(Q, rep):
    nd = wpath('node')
    if not os.path.exists(os.path.join(nd, 'node_modules', 'us-atlas')):
        os.makedirs(nd, exist_ok=True)
        sh(f'cd {nd} && npm init -y >/dev/null && npm i -s us-atlas@3 d3-geo@3 topojson-client@3 >/dev/null 2>&1')
    sh(f'cd {nd} && cp {HERE}/map.mjs . && node map.mjs {wpath("map.json")}')
    MAP = jload('map.json')
    by4 = {l['id'][-4:]: l for l in rep['leads']}
    dots = []
    for x in Q:
        s = state_of((by4.get(x['id4']) or {}).get('place'))
        if s in FIPS: dots.append([FIPS[s], x['cat']])
    MAP['dots'] = dots; MAP['active'] = sorted(set(d[0] for d in dots))
    return MAP

def first_page(pdf, out):
    if not os.path.exists(out): sh(['pdftoppm', '-png', '-r', '60', '-f', '1', '-l', '1', '-singlefile', pdf, out[:-4]])
    return out

def video_info(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])

def assets(rep, M, Q, S):
    leads = {l['id']: l for l in rep['leads']}
    A = {'wall': [], 'vid': [], 'stills': [], 'alerts': []}
    # the materials wall: pictures and first pages of PDFs, newest first, never an invoice (bank details)
    docs = sorted(((d, l) for l in rep['leads'] for d in (l.get('docs') or [])), key=lambda x: x[0].get('at') or '', reverse=True)
    seen = set()
    for d, l in docs:
        u = d.get('url') or ''; t = d.get('title') or ''
        if re.search(r'invoice', t, re.I) or not re.search(r'\.(png|pdf)$', u): continue
        kind = 'Google Maps picture' if 'Maps' in t else 'Proposal' if t.startswith('Proposal') else 'Free audit' if re.search('free check pdf', t, re.I) else 'Personal plan' if re.search('plan', t, re.I) else 'Local search picture' if u.endswith('.png') else 'Made for the lead'
        if (kind, l['id']) in seen: continue
        f = media(u)
        if not f: continue
        if f.endswith('.pdf'): f = first_page(f, f[:-4] + '_p1.png')
        A['wall'].append([f, kind + (', Spanish' if l.get('lang') == 'ES' else '')]); seen.add((kind, l['id']))
        if len(A['wall']) >= 6: break
    # Spanish example
    sp = S.get('spanish') or {}
    if sp.get('lead') in leads:
        ch = chat_of(leads[sp['lead']])
        th = min(ch, key=lambda m: abs(ts(m.get('at')) - ts(sp.get('them'))) + (0 if m.get('f') == 'them' else 1e9))
        us = min(ch, key=lambda m: abs(ts(m.get('at')) - ts(sp.get('us'))) + (0 if m.get('f') == 'us' else 1e9))
        cut = lambda s, n: s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '...'
        A['spanish'] = {'them': cut(th['t'], 120), 'themEn': cut(th.get('e') or sp.get('themEn') or '', 120), 'us': cut(us['t'], 150), 'usEn': cut(us.get('e') or sp.get('usEn') or '', 150)}
        if sp.get('picture'): A['es_pic'] = media(sp['picture'])
    # story videos: overlay box sized to the video's shape, a still for the PDF
    from render import CLIPS
    for i, s in enumerate(S.get('stories', [])[:2]):
        v = media(s.get('video') or '')
        src = leads.get(s['lead']) or {}
        for x in s['events']: x['from'] = s.get('source') or ''
        if v:
            w, h, d = video_info(v)
            box = (520, 650) if h > w else (800, 450)
            A['vid'].append({'bw': box[0], 'bh': box[1]}); CLIPS[f'story{i+1}why'] = (v, round(d * 0.2, 1), w, h)
            st = wpath('mat', f'story{i+1}_still.jpg')
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(round(d * 0.3, 1)), '-i', v, '-frames:v', '1', '-vf', 'scale=960:-2', st]); A['stills'].append(st)
        else:
            A['vid'].append(None); A['stills'].append('')
    # alerts on the lock screen and in the bell: the desk's real alert types, with today's leads
    for s in S.get('stories', [])[:2]:
        l = leads.get(s['lead']) or {}
        nm = l.get('name') or s.get('source', '').split(',')[0]
        latest = next((d for d in l.get('docs') or [] if not re.search('invoice', d.get('title', ''), re.I)), None)
        if latest: A['alerts'].append([f'Ready to send to {nm}', no_dash(latest['title'])[:80] + '. Tap to see it on their card.'])
        A['alerts'].append([f'{nm} wrote to us', 'Tap for the exact reply.'])
    A['alerts'].append(['New terms from a client', 'The proposal, video and plan are being remade to match.'])
    A['alerts'].append(['What would you reply?', 'The lead says: How much? Think first, then tap to check.'])
    return A

def edition_assets(F, S, plan):
    """Client videos for the story chapters and the spotlight piece (picture, first PDF page or video)."""
    from render import CLIPS
    A = {'evid': {}, 'estills': {}, 'spot': {}}
    for sg in plan['segments']:
        if sg['type'] == 'story':
            n = sg.get('n', 1); st = S['stories'][n - 1]; v = media(st.get('video') or '')
            if v:
                w, h, d = video_info(v)
                box = (500, 625) if h > w else (780, 439)
                A['evid'][n] = {'bw': box[0], 'bh': box[1]}; CLIPS[f'e_story{n}b'] = (v, round(d * 0.2, 1), w, h)
                o = wpath('mat', f'estory{n}.jpg'); sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(round(d * 0.3, 1)), '-i', v, '-frames:v', '1', '-vf', 'scale=960:-2', o]); A['estills'][n] = o
        if sg['type'] == 'spotlight':
            f = media(sg['doc'])
            if not f: continue
            if f.endswith('.pdf'): f = first_page(f, f[:-4] + '_p1.png')
            if f.endswith('.mp4'):
                w, h, d = video_info(f)
                box = (560, 700) if h > w else (900, 506)
                A['spot'] = {'video': True, 'bw': box[0], 'bh': box[1]}; CLIPS['e_spot'] = (f, 0.0, w, h)
                o = wpath('mat', 'spot_still.jpg'); sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(round(d * 0.25, 1)), '-i', f, '-frames:v', '1', '-vf', 'scale=900:-2', o]); A['spot']['still'] = o
            else:
                from PIL import Image
                w, h = Image.open(f).size; r = min(820 / w, 820 / h)
                A['spot'] = {'img': f, 'bw': int(w * r), 'bh': int(min(h * r, 820))}
    return A

def build():
    from narr import narration
    import edition
    from facts import facts
    rep = jload('report.json'); Q = jload('quality.json'); S = jload('stories.json'); P = jload('edition.json'); ctx = jload('edition_ctx.json')
    by4 = {l['id'][-4:]: l for l in rep['leads']}
    for x in Q:
        l = by4.get(x['id4']) or {}; x['firstAt'] = l.get('firstAt') or l.get('createdAt') or ''; x['place'] = l.get('place') or ''; x['lang'] = l.get('lang')
    Q.sort(key=lambda x: x['firstAt'])
    M = metrics(rep, Q)
    now = ist_now()
    M['dateLong'] = now.strftime('%d %B %Y').lstrip('0'); M['dateShort'] = now.strftime('%d %b %Y').lstrip('0'); M['weekday'] = now.strftime('%A %d %B').replace(' 0', ' ')
    M['sinceLong'] = datetime.strptime(M['since'], '%Y-%m-%d').strftime('%d %B').lstrip('0'); M['sinceShort'] = datetime.strptime(M['since'], '%Y-%m-%d').strftime('%d %b').lstrip('0')
    M['deskDays'] = max(1, (now.date() - datetime.strptime(DESK_LAUNCH, '%Y-%m-%d').date()).days + 1)
    jsave(M, 'metrics.json'); jsave(Q, 'quality_full.json')
    F = facts(rep, Q, ctx['prevAt']); jsave(F, 'facts.json')
    keys = edition.keys_of(P)
    topics = [sg['id'] for sg in P['segments'] if sg['type'] == 'topic']
    old_keys = [k for k in keys if not k.startswith('e_')]
    names = {'moves': 'Since yesterday' if F['movesWindow'] == 'day' else 'This week', 'pipeline': 'The pipeline today', 'ahead': 'What is ahead', 'spotlight': 'Fresh from the desk'}
    contents = []
    for sg in P['segments']:
        t = sg['type']
        if t == 'insight': contents.append('Pattern: ' + next(x['kicker'] for x in F['insights'] if x['id'] == sg['id']).lower())
        elif t == 'story': contents.append('Story: ' + S['stories'][sg.get('n', 1) - 1].get('source', '').split(',')[0])
        elif t == 'topic': contents.append(edition.TOPIC_NAME[sg['id']] + ' (on request)')
        elif t == 'custom': contents.append(sg['kicker'] + ' (on request)')
        else: contents.append(names[t])
    ed = {'no': ctx['no'], 'theme': ctx['theme'], 'dateShort': M['dateShort'], 'weekday': M['weekday'], 'contents': contents}
    MAP = make_map(Q, rep) if 'quality' in topics else {'states': [], 'borders': '', 'centroid': {}, 'dots': [], 'active': []}
    A = assets(rep, M, Q, S) if old_keys else {'wall': [], 'vid': [], 'stills': [], 'alerts': []}
    A.update(edition_assets(F, S, P)); jsave({k: v for k, v in A.items()}, 'assets.json')
    import look; look.DATE[0] = M['dateShort'].upper()
    N = edition.narration(P, F, S, M, ed)
    if old_keys:
        NO = narration(M, Q, S); N.update({k: NO[k] for k in old_keys})
    N = {k: N[k] for k in keys}
    tts(N); look.load_timing()
    if set(old_keys) & {'desk', 'playbook', 'alerts'}:
        first = ({l['id']: l for l in rep['leads']}.get((S.get('stories') or [{}])[0].get('lead'), {}).get('name')) or ''
        env = dict(os.environ, REPORT_SEARCH=first or 'a')
        sh([sys.executable, os.path.join(HERE, 'rec.py'), 'desk', 'book', 'bell'], env=env, cwd=HERE)
        stills = []
        for clip, tt in (('desk', [2, 22]), ('book', [8, 20])):
            for t in tt:
                o = wpath('shots', f'{clip}_{t}.jpg'); sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', wpath('rec', f'{clip}.mp4'), '-frames:v', '1', '-vf', 'scale=1280:-2', o]); stills.append(o)
        A['deskStills'], A['bookStills'] = stills[:2], stills[2:]
    import pdf, scenes, render
    oldp = pdf.old_pages(M, Q, S, MAP, A) if old_keys else {}
    pg = edition.pages(P, F, S, M, A, ed, oldp)
    pages = pdf.write([h for _, h in pg], wpath('out', 'report.pdf'), edition.PDF_CSS)
    E = edition.scenes(P, F, S, M, A, ed)
    O = {k: (h, D) for k, h, D in scenes.scenes(M, Q, S, MAP, A, only=set(old_keys))} if old_keys else {}
    L = [(k, *(E.get(k) or O[k])) for k in keys]
    asyncio.run(render.render_all(L))
    # music bed, join, mix
    music = wpath('vid', 'music.wav')
    total = sum(D for _, _, D in L)
    sh([sys.executable, os.path.join(HERE, 'music.py'), music, str(int(total) + 10)])
    lst = wpath('vid', 'list.txt'); open(lst, 'w').write(''.join(f"file '{wpath('vid', 'out', k + '.mp4')}'\n" for k, _, _ in L))
    joined = wpath('vid', 'joined.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    fc = (f"[1:a]atrim=0:{total},volume=0.22,afade=t=in:d=2,afade=t=out:st={total-4}:d=4[m];[0:a]asplit=2[v][sc];"
          f"[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[v][md]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5[a]")
    final = wpath('out', 'report_video.mp4'); wa = wpath('out', 'report_video_whatsapp.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', joined, '-i', music, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', final + '.tmp.mp4'])
    os.replace(final + '.tmp.mp4', final)
    kbps = int((15.0 * 8 * 1024) / total) - 96
    sh(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps*1.4)}k', '-bufsize', f'{kbps*2}k', '-c:a', 'aac', '-b:a', '80k', '-movflags', '+faststart', wa + '.tmp.mp4'])
    os.replace(wa + '.tmp.mp4', wa)
    res = {'pages': pages, 'seconds': round(total, 1), 'minutes': f'{int(total // 60)}:{int(total % 60):02d}', 'mb': round(os.path.getsize(final) / 1e6, 1), 'mbWa': round(os.path.getsize(wa) / 1e6, 1), 'dataAt': rep.get('at')}
    rec = {'no': ed['no'], 'date': ctx['date'], 'theme': ed['theme'], 'headline': re.sub(r'<[^>]+>', '', P['headline']),
           'segs': [sg['type'] + (':' + str(sg.get('id') or sg.get('n') or '') if sg.get('id') or sg.get('n') else '') for sg in P['segments']],
           'stories': [S['stories'][sg.get('n', 1) - 1]['lead'][-4:] for sg in P['segments'] if sg['type'] == 'story'],
           'insights': [sg['id'] for sg in P['segments'] if sg['type'] == 'insight'], 'spot': next((sg['doc'] for sg in P['segments'] if sg['type'] == 'spotlight'), ''),
           'asks': sorted({sg['ask'] for sg in P['segments'] if sg.get('ask')})}
    res['edition'] = rec
    jsave(res, 'out', 'result.json'); print(json.dumps(res))

def sheet():
    from PIL import Image
    sh(f"rm -f {wpath('out','pg')}-*.png; pdftoppm -r 30 -png {wpath('out','report.pdf')} {wpath('out','pg')}")
    import glob
    fs = sorted(glob.glob(wpath('out', 'pg-*.png'))); ims = [Image.open(f) for f in fs]; w, h = ims[0].size
    s = Image.new('RGB', (w * 4, h * ((len(ims) + 3) // 4)), 'white')
    for i, im in enumerate(ims): s.paste(im, ((i % 4) * w, (i // 4) * h))
    s.save(wpath('out', 'sheet_pdf.jpg'), quality=80)
    T = jload('vid', 'timing.json'); keys = list(T.keys()); t0 = 0; shots = []
    for k in keys:
        f = wpath('vid', 'out', k + '.mp4')
        if not os.path.exists(f): continue
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 1)
        o = wpath('out', f'v_{k}.jpg'); sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, d - 1.5)), '-i', f, '-frames:v', '1', '-vf', 'scale=480:-2', o]); shots.append(o)
    ims = [Image.open(f) for f in shots]; w, h = ims[0].size
    s = Image.new('RGB', (w * 4, h * ((len(ims) + 3) // 4)), 'black')
    for i, im in enumerate(ims): s.paste(im, ((i % 4) * w, (i // 4) * h))
    s.save(wpath('out', 'sheet_video.jpg'), quality=80)
    print(wpath('out', 'sheet_pdf.jpg'), wpath('out', 'sheet_video.jpg'))

def upload(path, ext, title):
    size = os.path.getsize(path); name = ''; off = 0; CH = 4200000; url = ''
    with open(path, 'rb') as f:
        while off < size:
            chunk = f.read(CH)
            q = {'action': 'desk_media_put', 't': TOKEN, 'ext': ext, 'lead': '', 'title': title}
            if size > 4300000: q.update({'total': str(size), 'off': str(off)}); q.update({'name': name} if name else {})
            rq = urllib.request.Request(API + '?' + urllib.parse.urlencode(q), data=chunk, headers={'content-type': 'application/octet-stream'}, method='POST')
            j = json.loads(urllib.request.urlopen(rq, timeout=180).read())
            if j.get('error'): raise SystemExit('upload: ' + str(j))
            name = j.get('name') or name; url = j.get('url') or url; off += len(chunk)
    return url

def publish():
    S = jload('stories.json'); res = jload('out', 'result.json')
    d = ist_now().strftime('%d %b %Y').lstrip('0')
    pdf = upload(wpath('out', 'report.pdf'), 'pdf', f'Leadership report {d} (PDF)')
    wa = upload(wpath('out', 'report_video_whatsapp.mp4'), 'mp4', f'Leadership report {d} (WhatsApp video)')
    hd = upload(wpath('out', 'report_video.mp4'), 'mp4', f'Leadership report {d} (full HD video)')
    M = jload('metrics.json')
    nums = [f"{M['total']} leads since {M['sinceShort']}, {M['answered']} answered, {M['frtMedian']} minute typical first reply",
            f"{M['offers']} owner{'s' if M['offers'] != 1 else ''} at offer or invoice, ${M['offerValue']:,} out"]
    ed = res.get('edition') or {}
    if ed.get('headline'): nums = [f"Edition {ed['no']}: {ed['headline']}"] + nums
    rep = {'edition': ed, 'dataAt': res.get('dataAt'), 'pdf': pdf, 'video': hd, 'videoWa': wa, 'minutes': res.get('minutes'), 'pages': res.get('pages'), 'summary': nums + [x for x in (S.get('summary') or []) if not re.match(r'\d+ (leads|owners?)\b', x)][:3], 'msg': S.get('msg') or ''}
    data = base64.urlsafe_b64encode(json.dumps({'meta': {'leaderReport': rep}}, separators=(',', ':'), ensure_ascii=False).encode()).decode().rstrip('=')
    j = json.loads(urllib.request.urlopen(API + '?action=desk_push&t=' + TOKEN + '&d=' + data, timeout=60).read())
    print(json.dumps({'pushed': j, **rep}))
    jsave(rep, 'out', 'published.json')

if __name__ == '__main__':
    {'prepare': prepare, 'plan': plan, 'check': check, 'build': build, 'sheet': sheet, 'publish': publish}[sys.argv[1]]()
