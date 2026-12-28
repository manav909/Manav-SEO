"""Daily leadership report for the Indi IT WhatsApp ad leads: PDF + cinematic video, rebuilt every morning from the live desk.
    python3 run.py prepare   # fetch the desk, write brief.json for the morning session
    python3 run.py check     # validate quality.json and stories.json written by the session
    python3 run.py build     # media, voice, PDF, video, footage only for asked chapters (about 15 to 20 minutes on 2 cores)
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
    return {'no': no, 'date': today, 'theme': theme, 'editions': past[-20:], 'asks': L.get('asks') or [], 'prevAt': (past[-1].get('at') if past else None)}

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
        errs += check_plan(P, F, S, ctx['asks'], ctx['editions'], rep, M, ctx['date'])
        # each video stays short (about three minutes of voice): count the narration it will speak
        if not errs:
            import edition as E_
            try:
                N = E_.narration(P, F, S, M, {'no': ctx['no'], 'tally': {'skills': 1, 'findings': 3, 'cards': 9, 'from': ctx['no']}}, Q)
                for tr, ks in E_.tracks(P).items():
                    w = sum(len(N.get(k, '').split()) for k in ks)
                    if w > E_.WORDS_MAX: errs.append(f"{E_.VIDEOS[tr][0]} ({E_.VIDEOS[tr][1]}) would speak {w} words, about {round(w / 165, 1)} minutes; keep it to {E_.WORDS_MAX} (fewer chapters, shorter 'say' lines, fewer story events)")
            except Exception as ex: errs.append(f'narration could not be built: {ex}')
        if any(sg.get('type') == 'topic' and sg.get('id') == 'spanish' for sg in P.get('segments') or []) and not S.get('spanish'):
            errs.append('stories.json: the Spanish chapter was asked for, so add "spanish"')
    print('\n'.join(errs) if errs else 'OK: quality.json, stories.json and edition.json pass')
    if errs: sys.exit(1)

def nice(d):
    try: return datetime.strptime(d, '%Y-%m-%d').strftime('%d %b').lstrip('0')
    except Exception: return d

def ist_now(): return datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)

ABBR = re.compile(r'\b(?:Mr|Mrs|Ms|Dr|St|Mt|Jr|Sr|vs|etc|Inc|Co|U\.S|e\.g|i\.e)\.$')


SPEED = 1.08  # a brisker read (Manav, 28 Dec 2026: "not a same beat lazy video")


def sfx(path, cuts, total, sr=48000):
    """A soft whoosh on every cut and a low hit on each title, mixed under the voice for energy."""
    import numpy as np, soundfile as sf
    rng = np.random.default_rng(7); out = np.zeros(int((total + 1) * sr), np.float32)
    n = int(.55 * sr); noise = rng.standard_normal(n).astype(np.float32)
    k = 220; lp = np.convolve(noise, np.ones(k) / k, mode='same'); hp = noise - lp  # airy band
    env = np.sin(np.linspace(0, np.pi, n)) ** 2 * np.linspace(.6, 1, n)
    whoosh = (hp * .55 + lp * 2.2) * env; whoosh /= max(1e-6, np.abs(whoosh).max())
    tt = np.arange(int(.9 * sr)) / sr; hit = (np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 5)).astype(np.float32)
    for t, kind in cuts:
        i = max(0, int((t - .28) * sr)); clip = whoosh * .32 if kind == 'cut' else hit * .55
        j = min(len(out), i + len(clip)); out[i:j] += clip[:j - i]
    sf.write(path, np.stack([out, out], 1), sr)


def sentences(t):
    """Split narration into the sentences that are voiced, timed and captioned one by one (keeps "St. Louis", "4.8", "U.S.")."""
    out = []
    for part in re.split(r'(?<=[.!?])\s+', t.strip()):
        if out and ABBR.search(out[-1]): out[-1] += ' ' + part
        elif part.strip(): out.append(part.strip())
    return out


def tts(N, voice='af_heart', lang='en-us'):
    """Voices every sentence on its own and joins them with short natural pauses, so each sentence's start time is exact
    (Manav, 27 Dec 2026: graphics and speech must be perfectly in sync). Pictures and captions are timed from these starts."""
    import numpy as np, soundfile as sf
    if not os.path.exists('/tmp/tts/kokoro-v1.0.onnx'):
        os.makedirs('/tmp/tts', exist_ok=True)
        for f in ('voices-v1.0.bin', 'kokoro-v1.0.onnx'):
            sh(['curl', '-sL', '-o', f'/tmp/tts/{f}', f'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}'])
    from kokoro_onnx import Kokoro
    k = Kokoro('/tmp/tts/kokoro-v1.0.onnx', '/tmp/tts/voices-v1.0.bin')
    T = jload('vid', 'timing.json', default={}); old = jload('vid', 'narr_done.json', default={})
    GAP = 0.26  # pause between sentences, seconds

    def trim(a, sr):
        win = int(.01 * sr); e = np.array([np.sqrt(np.mean(a[i:i + win] ** 2)) for i in range(0, max(1, len(a) - win), win)])
        on = np.where(e > max(e) * 0.03)[0]
        if not len(on): return a
        return a[max(0, on[0] * win - int(.02 * sr)): min(len(a), (on[-1] + 1) * win + int(.06 * sr))]
    for key, t in N.items():
        wav = wpath('vid', f'{key}.wav'); tag = 'v3|' + voice + '|' + str(SPEED) + '|' + t
        if old.get(key) == tag and os.path.exists(wav) and key in T: continue
        sents = sentences(t); parts = []; starts = []; pos = 0.0; sr = 24000
        for i, sn in enumerate(sents):
            a, sr = k.create(sn, voice=voice, speed=SPEED, lang=lang); a = trim(np.asarray(a, np.float32), sr)
            if i: parts.append(np.zeros(int(GAP * sr), np.float32)); pos += GAP
            starts.append(round(pos, 3)); parts.append(a); pos += len(a) / sr
        a = np.concatenate(parts) if parts else np.zeros(sr, np.float32)
        sf.write(wav, a, sr)
        T[key] = {'dur': round(len(a) / sr, 3), 'sents': sents, 'starts': starts}
        old[key] = tag
    T = {kk: T[kk] for kk in N}
    jsave(T, 'vid', 'timing.json'); jsave({kk: old[kk] for kk in N}, 'vid', 'narr_done.json')

def first_page(pdf, out):
    if not os.path.exists(out): sh(['pdftoppm', '-png', '-r', '60', '-f', '1', '-l', '1', '-singlefile', pdf, out[:-4]])
    return out

def video_info(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])

def assets(rep, S, topics):
    """Pictures for the on-demand chapters that need them: the materials wall (trust, wall) and a Spanish exchange."""
    leads = {l['id']: l for l in rep['leads']}
    A = {'wall': []}
    if topics & {'trust', 'wall', 'team'}:
        # newest first, never an invoice (bank details)
        docs = sorted(((d, l) for l in rep['leads'] for d in (l.get('docs') or [])), key=lambda x: x[0].get('at') or '', reverse=True)
        seen = set()
        for d, l in docs:
            u = d.get('url') or ''; t = d.get('title') or ''
            if re.search(r'invoice', t, re.I) or not re.search(r'\.(png|pdf)$', u): continue
            kind = 'Google Maps picture' if 'Maps' in t else 'Proposal' if t.startswith('Proposal') else 'Free audit' if re.search('free check pdf', t, re.I) else 'Personal plan' if re.search('plan', t, re.I) else 'Local search picture' if u.endswith('.png') else 'Made for the lead'
            if (kind, l['id']) in seen or kind in {k for _, k in A['wall']}: continue
            f = media(u)
            if not f: continue
            if f.endswith('.pdf'): f = first_page(f, f[:-4] + '_p1.png')
            A['wall'].append([f, kind + (', Spanish' if l.get('lang') == 'ES' else '')]); seen.add((kind, l['id']))
            if len(A['wall']) >= 4: break
    sp = S.get('spanish') or {}
    if 'spanish' in topics and sp.get('lead') in leads:
        ch = chat_of(leads[sp['lead']])
        th = min(ch, key=lambda m: abs(ts(m.get('at')) - ts(sp.get('them'))) + (0 if m.get('f') == 'them' else 1e9))
        us = min(ch, key=lambda m: abs(ts(m.get('at')) - ts(sp.get('us'))) + (0 if m.get('f') == 'us' else 1e9))
        cut = lambda s, n: s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '...'
        A['spanish'] = {'them': cut(th['t'], 120), 'themEn': cut(th.get('e') or sp.get('themEn') or '', 120), 'us': cut(us['t'], 150), 'usEn': cut(us.get('e') or sp.get('usEn') or '', 150)}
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
    import edition, look, pdf, render
    from facts import facts
    from themes import MOOD
    rep = jload('report.json'); Q = jload('quality.json', default=[]); S = jload('stories.json'); P = jload('edition.json'); ctx = jload('edition_ctx.json')
    M = metrics(rep, Q)
    now = ist_now()
    M['dateLong'] = now.strftime('%d %B %Y').lstrip('0'); M['dateShort'] = now.strftime('%d %b %Y').lstrip('0'); M['weekday'] = now.strftime('%A %d %B').replace(' 0', ' ')
    M['sinceLong'] = datetime.strptime(M['since'], '%Y-%m-%d').strftime('%d %B').lstrip('0'); M['sinceShort'] = datetime.strptime(M['since'], '%Y-%m-%d').strftime('%d %b').lstrip('0')
    M['deskDays'] = max(1, (now.date() - datetime.strptime(DESK_LAUNCH, '%Y-%m-%d').date()).days + 1)
    jsave(M, 'metrics.json')
    F = facts(rep, Q, ctx['prevAt']); jsave(F, 'facts.json')
    keys = edition.keys_of(P)
    topics = {sg['id'] for sg in P['segments'] if sg['type'] == 'topic'}
    names = {'moves': 'Since yesterday' if F['movesWindow'] == 'day' else 'This week', 'pipeline': 'The pipeline today', 'ahead': 'What is ahead',
             'spotlight': 'Fresh from the desk', 'research': 'The week in AI and search, put to work', 'scorecard': 'The weekly scorecard', 'decisions': 'Where leadership can help', 'upgrades': 'New in our system', 'voices': 'In their own words'}
    contents = []
    for sg in P['segments']:
        t = sg['type']
        if t == 'insight': contents.append('Pattern: ' + next(x['kicker'] for x in F['insights'] if x['id'] == sg['id']).lower())
        elif t == 'story': contents.append('Story: ' + S['stories'][sg.get('n', 1) - 1].get('source', '').split(',')[0])
        elif t == 'market': contents.append('What we know: ' + sg['id'])
        elif t == 'topic': contents.append(edition.TOPIC_NAME[sg['id']] + ' (on request)')
        elif t == 'custom': contents.append(sg['kicker'] + ' (on request)')
        else: contents.append(names[t])
    music_mood, voice, lang, mood_name = MOOD.get(ctx['theme'], MOOD['midnight'])
    ed = {'no': ctx['no'], 'theme': ctx['theme'], 'dateShort': M['dateShort'], 'weekday': M['weekday'], 'contents': contents, 'moodName': mood_name}
    # every scene and page says which part of the report it is (Manav, 28 Dec 2026: his boss "got no idea what this video is about")
    kk = edition.keys_of(P); ed['sections'] = {}; ed['contentsBy'] = {'status': [], 'insights': []}
    segs_by = {tr: [(i, sg) for i, sg in enumerate(P['segments']) if edition.track_of(sg) == tr] for tr in ('status', 'insights')}
    for tr, lst_ in segs_by.items():
        for j, (i, sg) in enumerate(lst_):
            ed['contentsBy'][tr].append(contents[i])
            own = [sg['_key']] + ([sg['_key'] + 'b'] if sg['type'] == 'story' else []) + (['e_apply'] if sg['type'] == 'research' else [])
            for x in own: ed['sections'][x] = (j + 1, len(lst_), contents[i], edition.VIDEOS[tr][1])
    da = datetime.fromtimestamp(ts(rep.get('at')), timezone.utc) + timedelta(hours=5, minutes=30)
    ed['dataAt'] = da.strftime('%I:%M %p, %d %b').lstrip('0').replace('AM', 'am').replace('PM', 'pm').replace(' 0', ' ')
    # research put to work: who it reaches today, the note each lead card gets, and the running tally of what the system has gained
    from facts import who
    byid = {l['id']: l for l in rep['leads']}
    res_items = [x for sg in P['segments'] if sg['type'] == 'research' for x in sg.get('items') or []]
    ed['leadNames'] = {lid: who(byid[lid]) for x in res_items for lid in x.get('leads') or [] if lid in byid}
    notes = {}
    for x in res_items:
        for lid in x.get('leads') or []:
            notes.setdefault(lid, []).append(f"{x['source']}, {nice(x['date'])}: {x['use']}")
    research_notes = [{'id': lid, 'note': no_dash('From this week\'s research (leadership edition ' + str(ctx['no']) + '). ' + ' | '.join(v))[:1100]} for lid, v in notes.items()]
    learned_today = any((sg.get('learned') or {}).get('id') for sg in P['segments'] if sg['type'] == 'upgrades')
    past = [x for x in ctx['editions'] if x.get('learned') or x.get('research') or x.get('findings')]
    ed['tally'] = {'from': (past[0]['no'] if past else ctx['no']), 'skills': sum(1 for x in past if x.get('learned')) + int(learned_today),
                   'findings': sum(max(len(x.get('research') or []), int(x.get('findings') or 0)) for x in past) + len(res_items), 'cards': sum(int(x.get('applied') or 0) for x in past) + len(notes)}
    A = assets(rep, S, topics)
    A.update(edition_assets(F, S, P))
    look.DATE[0] = M['dateShort'].upper()
    N = edition.narration(P, F, S, M, ed, Q)
    N = {k: N[k] for k in keys}
    tts(N, voice, lang); look.load_timing()
    # on-demand footage of the desk itself, recorded fresh only when Manav asked for it
    rec = sorted({edition.FOOTAGE[t] for t in topics if t in edition.FOOTAGE})
    if rec:
        first = ({l['id']: l for l in rep['leads']}.get((S.get('stories') or [{}])[0].get('lead'), {}).get('name')) or ''
        sh([sys.executable, os.path.join(HERE, 'rec.py'), *rec], env=dict(os.environ, REPORT_SEARCH=first or 'a'), cwd=HERE)
        A['topicStill'] = {}
        for t in topics & set(edition.FOOTAGE):
            clip = edition.FOOTAGE[t]; o = wpath('shots', f'topic_{t}.jpg'); os.makedirs(os.path.dirname(o), exist_ok=True)
            sh(['ffmpeg', '-v', 'error', '-y', '-ss', str({'desk': 22, 'book': 20, 'bell': 7.7}[clip]), '-i', wpath('rec', f'{clip}.mp4'), '-frames:v', '1', '-vf', 'scale=1280:-2', o])
            A['topicStill'][t] = o
    jsave(A, 'assets.json')
    pg = edition.pages(P, F, S, M, A, ed)
    pages = pdf.write([h for _, h in pg], wpath('out', 'report.pdf'), edition.PDF_CSS)
    E = edition.scenes(P, F, S, M, A, ed, keys)
    L = [(k, *E[k]) for k in keys]
    asyncio.run(render.render_all(L))
    # two short videos from one edition: Part 1 leads and status, Part 2 insights and research
    TR = edition.tracks(P); Dk = {k: D for k, _, D in L}; vids = {}
    for tr, mood in (('status', 'bright'), ('insights', music_mood if music_mood != 'calm' else 'cinematic')):
        ks = [k for k in TR[tr] if k in Dk]; total = sum(Dk[k] for k in ks)
        music = wpath('vid', f'music_{tr}.wav')
        sh([sys.executable, os.path.join(HERE, 'music.py'), music, str(int(total) + 10), mood])
        cuts, t = [], 0.0
        for k in ks: cuts.append((t, 'hit' if k.startswith('e_title') else 'cut')); t += Dk[k]
        fx = wpath('vid', f'sfx_{tr}.wav'); sfx(fx, cuts, total)
        lst = wpath('vid', f'list_{tr}.txt'); open(lst, 'w').write(''.join(f"file '{wpath('vid', 'out', k + '.mp4')}'\n" for k in ks))
        joined = wpath('vid', f'joined_{tr}.mp4')
        sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
        fc = (f"[1:a]atrim=0:{total},volume=0.27,afade=t=in:d=1,afade=t=out:st={total-3}:d=3[m];[0:a]asplit=2[v][sc];"
              f"[m][sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=300[md];[2:a]atrim=0:{total},volume=0.8[fx];[v][md][fx]amix=inputs=3:normalize=0,loudnorm=I=-15:TP=-1.5[a]")
        final = wpath('out', f'report_{tr}.mp4'); wa = wpath('out', f'report_{tr}_whatsapp.mp4')
        sh(['ffmpeg', '-v', 'error', '-y', '-i', joined, '-i', music, '-i', fx, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', final + '.tmp.mp4'])
        os.replace(final + '.tmp.mp4', final)
        kbps = int((15.0 * 8 * 1024) / total) - 96
        wa_size = '1280:720' if kbps >= 420 else '960:540'
        sh(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', f'scale={wa_size}', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', f'{min(kbps, 2400)}k', '-maxrate', f'{int(min(kbps, 2400)*1.4)}k', '-bufsize', f'{min(kbps, 2400)*2}k', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', wa + '.tmp.mp4'])
        os.replace(wa + '.tmp.mp4', wa)
        vids[tr] = {'seconds': round(total, 1), 'minutes': f'{int(total // 60)}:{int(total % 60):02d}', 'mb': round(os.path.getsize(final) / 1e6, 1), 'mbWa': round(os.path.getsize(wa) / 1e6, 1)}
    total = vids['status']['seconds']
    res = {'pages': pages, 'videos': vids, 'seconds': vids['status']['seconds'], 'minutes': vids['status']['minutes'], 'minutes2': vids['insights']['minutes'],
           'mb': vids['status']['mb'], 'mbWa': vids['status']['mbWa'], 'dataAt': rep.get('at')}
    up = next((sg for sg in P['segments'] if sg['type'] == 'upgrades'), {})
    learned = dict(up.get('learned') or {})
    rec_ = {'no': ed['no'], 'date': ctx['date'], 'theme': ed['theme'], 'mood': mood_name, 'headline': re.sub(r'<[^>]+>', '', P['headline']),
            'segs': [sg['type'] + (':' + str(sg.get('id') or sg.get('n') or '') if sg.get('id') or sg.get('n') else '') for sg in P['segments']],
            'stories': [S['stories'][sg.get('n', 1) - 1]['lead'][-4:] for sg in P['segments'] if sg['type'] == 'story'],
            'insights': [sg['id'] for sg in P['segments'] if sg['type'] == 'insight'], 'spot': next((sg['doc'] for sg in P['segments'] if sg['type'] == 'spotlight'), ''),
            'research': [x['url'] for sg in P['segments'] if sg['type'] == 'research' for x in sg.get('items') or []],
            'learned': learned.get('id', ''), 'applied': len(research_notes), 'findings': len(res_items), 'asks': sorted({sg['ask'] for sg in P['segments'] if sg.get('ask')})}
    res['edition'] = rec_
    res['researchNotes'] = research_notes
    if learned.get('id'): res['learnedScenario'] = {k: learned[k] for k in ('id', 'k', 't', 'mean', 'do', 'en', 'es') if learned.get(k)}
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
    wa = upload(wpath('out', 'report_status_whatsapp.mp4'), 'mp4', f'Leadership report {d}, part 1 leads and status (WhatsApp video)')
    hd = upload(wpath('out', 'report_status.mp4'), 'mp4', f'Leadership report {d}, part 1 leads and status (full HD video)')
    wa2 = upload(wpath('out', 'report_insights_whatsapp.mp4'), 'mp4', f'Leadership report {d}, part 2 insights and research (WhatsApp video)')
    hd2 = upload(wpath('out', 'report_insights.mp4'), 'mp4', f'Leadership report {d}, part 2 insights and research (full HD video)')
    M = jload('metrics.json')
    nums = [f"{M['total']} leads since {M['sinceShort']}, {M['answered']} answered, {M['frtMedian']} minute typical first reply",
            f"{M['offers']} owner{'s' if M['offers'] != 1 else ''} at offer or invoice, ${M['offerValue']:,} out"]
    ed = res.get('edition') or {}
    if ed.get('headline'): nums = [f"Edition {ed['no']}: {ed['headline']}"] + nums
    rep = {'edition': ed, 'dataAt': res.get('dataAt'), 'pdf': pdf, 'video': hd, 'videoWa': wa, 'video2': hd2, 'videoWa2': wa2, 'minutes2': res.get('minutes2'), 'minutes': res.get('minutes'), 'pages': res.get('pages'), 'summary': nums + [x for x in (S.get('summary') or []) if not re.match(r'\d+ (leads|owners?)\b', x)][:3], 'msg': S.get('msg') or ''}
    meta = {'leaderReport': rep}
    if res.get('learnedScenario'): meta['scen'] = [res['learnedScenario']]  # what the desk learned today goes into the team's playbook
    data = base64.urlsafe_b64encode(json.dumps({'meta': meta}, separators=(',', ':'), ensure_ascii=False).encode()).decode().rstrip('=')
    # this week's research reaches the lead cards it applies to (one note per lead), where the team, the coach and the maker read it
    for i in range(0, len(res.get('researchNotes') or []), 4):
        d2 = base64.urlsafe_b64encode(json.dumps({'leads': res['researchNotes'][i:i + 4]}, separators=(',', ':'), ensure_ascii=False).encode()).decode().rstrip('=')
        j2 = json.loads(urllib.request.urlopen(API + '?action=desk_push&t=' + TOKEN + '&d=' + d2, timeout=60).read())
        print('research notes', i, j2.get('ok', j2))
    j = json.loads(urllib.request.urlopen(API + '?action=desk_push&t=' + TOKEN + '&d=' + data, timeout=60).read())
    print(json.dumps({'pushed': j, **rep}))
    jsave(rep, 'out', 'published.json')

if __name__ == '__main__':
    {'prepare': prepare, 'plan': plan, 'check': check, 'build': build, 'sheet': sheet, 'publish': publish}[sys.argv[1]]()
