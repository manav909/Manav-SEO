"""Renders every scene: HTML frames (deterministic clock) -> base mp4, then real footage overlays, then voice. Cached per scene."""
import asyncio, json, os, subprocess, sys, hashlib, base64
import numpy as np, cv2, soundfile as sf
import look as SC
from common import wpath
from playwright.async_api import async_playwright

V = wpath('vid'); OUT = wpath('vid', 'out'); os.makedirs(OUT, exist_ok=True)
REC = wpath('rec')
FPS = 30
CLIPS = {}  # client video overlays: key -> (src, start seconds, width, height), set by build
# desk footage for on-demand chapters: key -> (rec clip, start second, crop x, y, width); the box keeps the crop's shape
TOPIC_REC = {'e_topic_desk': ('desk', 1.2, (0, 0, 1920)), 'e_topic_playbook': ('book', 2.2, (420, 80, 1280)), 'e_topic_alerts': ('bell', 0.0, (0, 0, 780))}
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30']

def interp(pts, t):
    xs = [p[0] for p in pts]; i = np.searchsorted(xs, t)
    if i <= 0: return list(pts[0][1:])
    if i >= len(pts): return list(pts[-1][1:])
    a, b = pts[i - 1], pts[i]; p = (t - a[0]) / (b[0] - a[0]); p = p * p * (3 - 2 * p)
    return [a[j] + (b[j] - a[j]) * p for j in range(1, len(a))]

def lin(pts, t):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return float(np.interp(t, xs, ys))

def prep(src, out, W, H, t0, t1, tmap, crop):
    """Writes a clip of length t1-t0 (scene time) at WxH. tmap: [(scene_t, src_t)], crop: [(scene_t, x, y, w)] (h = w*H/W)."""
    cap = cv2.VideoCapture(src); sfps = cap.get(cv2.CAP_PROP_FPS); nsrc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = {}; cur = -1; img = None
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', *ENC, out + '.tmp.mp4'], stdin=subprocess.PIPE)
    n = int(round((t1 - t0) * FPS))
    for i in range(n):
        t = t0 + i / FPS; st = lin(tmap, t); fi = min(nsrc - 1, max(0, int(round(st * sfps))))
        if fi < cur or fi > cur + 60:
            cap.set(cv2.CAP_PROP_POS_FRAMES, fi); cur = fi - 1
        while cur < fi:
            ok, im = cap.read(); cur += 1
            if not ok: break
            img = im
        x, y, w = interp(crop, t); h = w * H / W
        sub = img[int(y):int(y + h), int(x):int(x + w)]
        fr = cv2.resize(sub, (W, H), interpolation=cv2.INTER_AREA)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out)

def ovl_specs(k, D, rects):
    S = SC.S
    if k in TOPIC_REC and 'ov' in rects:  # on-demand chapters: the real desk, the playbook, the alerts, filmed this morning
        name, st, (cx, cy, cw) = TOPIC_REC[k]
        r = rects['ov']; x, y, w, h = r['x'] + 6, r['y'] + 6, r['w'] - 12, r['h'] - 12
        w -= w % 2; h -= h % 2
        t0 = r.get('t0') or S(k, 1) + 0.4  # footage starts as its box finishes opening
        return [dict(src=f'{REC}/{name}.mp4', x=x, y=y, w=w, h=h, t0=t0, t1=D - 0.4, tmap=[(t0, st), (D, st + D - t0)], crop=[(0, cx, cy, cw)])]
    if k in CLIPS and 'ov' in rects:
        src, start, sw, sh = CLIPS[k]
        r = rects['ov']; x, y, w, h = r['x'] + 6, r['y'] + 6, r['w'] - 12, r['h'] - 12
        w -= w % 2; h -= h % 2
        cw = min(sw, sh * w / h)  # crop width that fills the box (same aspect)
        t0 = r.get('t0') or S(k, 1) + 0.6
        return [dict(src=src, x=x, y=y, w=w, h=h, t0=t0, t1=D - 0.4, tmap=[(t0, start), (D, start + D - t0)], crop=[(0, (sw - cw) / 2, (sh - cw * h / w) / 2, cw)])]
    return []

async def render_base(pg, k, html, D, path):
    hp = f'{OUT}/{k}.html'; open(hp, 'w').write(html)
    await pg.goto('file://' + hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(600)
    await pg.evaluate(f'window.__seek({D - 1.0})')
    rects = await pg.evaluate("(()=>{const o={};const e=document.getElementById('ov');if(e){const r=e.getBoundingClientRect();o.ov={x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),t0:e.dataset.t0?+e.dataset.t0:null}}return o})()")
    cdp = await pg.context.new_cdp_session(pg)
    n = int(round(D * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', *ENC, path + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        await pg.evaluate(f'window.__seek({i / FPS})')
        r = await cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 90, 'optimizeForSpeed': True})
        p.stdin.write(base64.b64decode(r['data']))
    p.stdin.close(); assert p.wait() == 0; os.replace(path + '.tmp.mp4', path)
    await cdp.detach()
    return rects

def compose(k, base, ovs, D, path):
    wav = f'{V}/{k}.wav'; a, sr = sf.read(wav)
    a = np.concatenate([np.zeros(int(SC.LEAD * sr)), a]); a = np.concatenate([a, np.zeros(max(0, int(D * sr) - len(a)))])[:int(D * sr)]
    pw = f'{OUT}/{k}_v.wav'; sf.write(pw, a.astype(np.float32), sr)
    if not ovs:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-i', pw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-t', f'{D}', path], check=True); return
    ins = ['-i', base]; fl = []; last = '0:v'
    for j, o in enumerate(ovs):
        cp = f'{OUT}/{k}_ov{j}.mp4'; prep(o['src'], cp, o['w'], o['h'], o['t0'], o['t1'], o['tmap'], o['crop'])
        ins += ['-itsoffset', f"{o['t0']}", '-i', cp]
        fl.append(f"[{last}][{j+1}:v]overlay={o['x']}:{o['y']}:eof_action=pass:enable='between(t,{o['t0']},{o['t1']-0.02})'[v{j}]"); last = f'v{j}'
    # re-apply the scene's own closing fade over the overlay
    fl.append(f"[{last}]fade=t=out:st={D-0.4}:d=0.4[vo]")
    ins += ['-i', pw]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', '[vo]', '-map', f'{len(ovs)+1}:a', *ENC, '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-t', f'{D}', path], check=True)

async def render_all(L, only=None):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--force-color-profile=srgb'])
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        for k, html, D in L:
            if only and k not in only: continue
            h = hashlib.sha1(html.encode()).hexdigest()[:10]
            base = f'{OUT}/{k}_base_{h}.mp4'
            if not os.path.exists(base):
                for f in os.listdir(OUT):
                    if f.startswith(k + '_base_'): os.remove(f'{OUT}/{f}')
                rects = await render_base(pg, k, html, D, base)
            else:
                hp = f'{OUT}/{k}.html'; open(hp, 'w').write(html); await pg.goto('file://' + hp); await pg.wait_for_timeout(400)
                await pg.evaluate(f'window.__seek({D - 1.0})')
                rects = await pg.evaluate("(()=>{const o={};const e=document.getElementById('ov');if(e){const r=e.getBoundingClientRect();o.ov={x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),t0:e.dataset.t0?+e.dataset.t0:null}}return o})()")
            compose(k, base, ovl_specs(k, D, rects), D, f'{OUT}/{k}.mp4')
            print('scene', k, D, flush=True)
        await b.close()
