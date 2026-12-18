# -*- coding: utf-8 -*-
"""Lead audit walkthrough video (Manav, 17 Dec 2026): "video never show anything live: scrolling, checking Google or AI
platforms, showing live results and marking competitors ... video needs to be something more in depth".

A screen-recording style video (1920x1080, 30 fps, H.264 + AAC) built from REAL screenshots of the lead's site, Google
results pages, PageSpeed and AI answers: the camera scrolls and zooms over each screenshot, marks what matters with
animated boxes, a caption says what we see, and a US English voice (Kokoro) walks the owner through it.

spec = {"out": "/path/video.mp4", "label": "SincPromo · live audit · 17 Dec 2026", "lang": "en",
  "scenes": [
    {"img": "a.jpg" | "imgs": ["a.jpg","b.jpg"] (stacked top to bottom, for scrolling) | "split": ["a.jpg","b.jpg"] | "card": {...},
     "src": "Google search · Newburgh, NY"   (small tag top right: where this was seen),
     "cap": "What the caption says",  "say": "What the voice says",
     "cam": [[x, y, w], ...]   crop windows in image pixels (16:9), visited in order across the scene (default: whole image),
     "boxes": [[x0, y0, x1, y1, at], ...]   marks in image pixels; at = 0..1, when in the scene the box appears,
     "hold": 0.6}  extra seconds after the voice
  ]}
card = {"kicker": "...", "title": "...", "lines": ["...", ...], "big": "..."} drawn full screen.
Run: python3 make_walkthrough.py spec.json   (needs kokoro-onnx + /tmp/tts model files, opencv-python, Pillow, ffmpeg)"""
import json, os, subprocess, sys, tempfile
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
NAVY = (19, 32, 61); INDIGO = (79, 70, 229); LAV = (165, 180, 252)
FD = '/usr/share/fonts/opentype/inter/'
def font(w, s): return ImageFont.truetype(FD + {'b': 'Inter-Bold.otf', 'x': 'Inter-ExtraBold.otf', 's': 'Inter-SemiBold.otf', 'm': 'Inter-Medium.otf', 'r': 'Inter-Regular.otf'}[w], s)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def card_img(c):
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    y = 250
    if c.get('kicker'): d.text((160, y), c['kicker'].upper(), font=font('b', 30), fill=LAV); y += 70
    for ln in wrap(d, c.get('title', ''), font('x', 76), 1600): d.text((160, y), ln, font=font('x', 76), fill='white'); y += 92
    y += 20
    for ln in c.get('lines', []):
        for i, l2 in enumerate(wrap(d, ln, font('m', 40), 1560)):
            if i == 0: d.ellipse((160, y + 16, 176, y + 32), fill=LAV)
            d.text((200, y), l2, font=font('m', 40), fill=(220, 226, 240)); y += 54
        y += 12
    if c.get('big'):
        d.rounded_rectangle((160, y + 10, 160 + d.textlength(c['big'], font=font('x', 46)) + 70, y + 100), radius=24, fill=(37, 211, 102))
        d.text((195, y + 28), c['big'], font=font('x', 46), fill=(4, 34, 15))
    return np.array(im)[:, :, ::-1].copy()

def load(sc):
    if 'card' in sc: return card_img(sc['card'])
    if 'split' in sc:
        a, b = [cv2.imread(p) for p in sc['split']]
        h = max(a.shape[0], b.shape[0])
        pad = lambda m: cv2.copyMakeBorder(m, 0, h - m.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        gap = np.full((h, 24, 3), 255, np.uint8)
        m = np.hstack([pad(a), gap, pad(b)])
        th = int(m.shape[1] * H / W); top = max(0, (th - h) // 2)   # letterbox to 16:9 so both pages show in full
        return cv2.copyMakeBorder(m, top, max(0, th - h - top), 0, 0, cv2.BORDER_CONSTANT, value=(241, 245, 249))
    if 'imgs' in sc: return np.vstack([cv2.imread(p) for p in sc['imgs']])
    return cv2.imread(sc['img'])

TOP_BAND = 104   # the label and source tag live here; page content never goes under them (18 Dec 2026: the label covered
                 # the start of chart titles in two delivered videos)

def caption_top(cap):
    """Top edge (px) of the caption panel for this caption, or the bottom margin when there is none."""
    if not cap: return H - 36
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    return H - 60 - (34 + 50 * len(wrap(d, cap, font('s', 38), 1640)[:3]))

def overlay_rgba(label, src, cap):
    """Caption panel (bottom), label (top left) and source tag (top right), drawn once per scene."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((36, 30, 36 + d.textlength(label, font=font('b', 26)) + 44, 82), radius=26, fill=(19, 32, 61, 225))
    d.text((58, 41), label, font=font('b', 26), fill=(255, 255, 255, 255))
    if src:
        tw = d.textlength(src, font=font('s', 24))
        d.rounded_rectangle((W - 36 - tw - 40, 32, W - 36, 80), radius=24, fill=(79, 70, 229, 235))
        d.text((W - 36 - tw - 20, 43), src, font=font('s', 24), fill=(255, 255, 255, 255))
    if cap:
        lines = wrap(d, cap, font('s', 38), 1640)[:3]
        hh = 34 + 50 * len(lines)
        d.rounded_rectangle((90, H - 60 - hh, W - 90, H - 60), radius=22, fill=(19, 32, 61, 232))
        for i, ln in enumerate(lines): d.text((130, H - 60 - hh + 18 + i * 50), ln, font=font('s', 38), fill=(255, 255, 255, 255))
    a = np.array(im)
    return a[:, :, :3][:, :, ::-1].copy(), (a[:, :, 3:4].astype(np.float32) / 255.0)

def ease(t): return t * t * (3 - 2 * t)

def cam_at(cams, t):
    if len(cams) == 1: return cams[0]
    seg = t * (len(cams) - 1); i = min(int(seg), len(cams) - 2); f = ease(seg - i)
    return [cams[i][k] + (cams[i + 1][k] - cams[i][k]) * f for k in range(3)]

def render_scene(sc, img, dur, label, pipe):
    """Title cards fill the frame (they leave room for the label themselves). Every other scene (pages, results, charts) is
    drawn into the safe area between the top band and the caption panel, so the label, the source tag and the caption can
    never cover what the scene shows. The camera keeps the safe area's shape, so zooms and boxes stay exact."""
    ih, iw = img.shape[:2]
    cams = sc.get('cam') or [[0, 0, iw]]
    ov, al = overlay_rgba(label, sc.get('src', ''), sc.get('cap', ''))
    full = 'card' in sc
    oy = 0 if full else TOP_BAND
    CH = H if full else max(360, caption_top(sc.get('cap', '')) - 16 - TOP_BAND)
    rows = np.where(al[:, :, 0].max(axis=1) > 0)[0]; bands = []
    for r in rows:
        if bands and r == bands[-1][1]: bands[-1][1] = r + 1
        else: bands.append([r, r + 1])
    n = int(round(dur * FPS))
    for fi in range(n):
        t = fi / max(1, n - 1)
        x, y, w = cam_at(cams, min(1.0, t * 1.08))
        h = w * CH / W
        if h > ih: h = ih; w = h * W / CH
        x = max(0, min(x, iw - w)) if w <= iw else (iw - w) / 2; y = max(0, min(y, ih - h))
        s = W / w
        M = np.float32([[s, 0, -x * s], [0, s, -y * s + oy]])
        fr = np.full((H, W, 3), 255 if full else 248, np.uint8)
        cv2.warpAffine(img, M, (W, H), dst=fr, flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        if not full:   # keep the page inside the safe area: clear anything drawn above or below it
            fr[:oy] = 248; fr[oy + CH:] = 248
        for bx in sc.get('boxes', []):
            x0, y0, x1, y1, at = bx
            if t < at: continue
            k = min(1.0, (t - at) / 0.06)
            p0 = (int((x0 - x) * s), int((y0 - y) * s) + oy); p1 = (int((x1 - x) * s), int((y1 - y) * s) + oy)
            grow = int((1 - k) * 18)
            cv2.rectangle(fr, (p0[0] - grow, p0[1] - grow), (p1[0] + grow, p1[1] + grow), (38, 38, 220), 7, cv2.LINE_AA)
        for (r0, r1) in bands:
            a = al[r0:r1]
            fr[r0:r1] = (fr[r0:r1].astype(np.float32) * (1 - a) + ov[r0:r1].astype(np.float32) * a).astype(np.uint8)
        fade = min(1.0, fi / 6, (n - 1 - fi) / 6)
        if fade < 1: fr = cv2.convertScaleAbs(fr, alpha=0.35 + 0.65 * fade)
        pipe.stdin.write(fr.tobytes())

def main(path):
    """Each scene is voiced and encoded on its own and cached by a hash of its content, so changing one scene
    re-renders only that scene; the scenes are then joined with the concat demuxer (-c copy)."""
    import hashlib
    spec = json.load(open(path))
    cache = os.path.join(os.path.dirname(os.path.abspath(spec['out'])), '.walk_cache'); os.makedirs(cache, exist_ok=True)
    voice, lang = ('af_heart', 'en-us') if spec.get('lang', 'en') == 'en' else ('ef_dora', 'es')
    speed = float(spec.get('speed', 1.0)); k = None; sr = 24000; parts = []; total = 0.0; rendered = 0
    for sc in spec['scenes']:
        vkey = hashlib.sha1(json.dumps([sc['say'], voice, lang, speed, sc.get('hold', 0.6)]).encode()).hexdigest()[:16]
        wav = f'{cache}/{vkey}.wav'
        if not os.path.exists(wav):
            if k is None:
                from kokoro_onnx import Kokoro
                k = Kokoro('/tmp/tts/kokoro-v1.0.onnx', '/tmp/tts/voices-v1.0.bin')
            a, sr = k.create(sc['say'], voice=voice, speed=speed, lang=lang)
            a = np.concatenate([np.zeros(int(0.25 * sr)), a, np.zeros(int(float(sc.get('hold', 0.6)) * sr))]).astype(np.float32)
            sf.write(wav + '.tmp.wav', a, sr); os.replace(wav + '.tmp.wav', wav)
        dur = sf.info(wav).duration
        imgs = [sc.get('img')] + list(sc.get('imgs') or []) + list(sc.get('split') or [])
        stamp = [os.path.getmtime(p) for p in imgs if p]
        skey = hashlib.sha1(json.dumps([sc, spec.get('label', ''), round(dur, 4), stamp, 3]).encode()).hexdigest()[:16]
        seg = f'{cache}/{skey}.mp4'
        if not os.path.exists(seg):
            tmp = seg + '.tmp.mp4'
            pipe = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                     '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                                     '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '1', '-shortest', tmp], stdin=subprocess.PIPE)
            render_scene(sc, load(sc), dur, spec.get('label', ''), pipe)
            pipe.stdin.close()
            if pipe.wait() != 0: sys.exit('ffmpeg failed on scene: ' + sc.get('cap', '')[:60])
            os.replace(tmp, seg); rendered += 1
        parts.append(seg); total += dur
    lst = f'{cache}/list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    out = spec['out']
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'copy',
                    '-af', 'loudnorm=I=-16:TP=-1.5', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    os.replace(out + '.tmp.mp4', out)
    mb = shrink_for_whatsapp(out, total)
    print(json.dumps({'out': out, 'seconds': round(total, 1), 'scenes': len(parts), 'rendered': rendered, 'mb': mb}))

WA_MAX = 15_500_000   # WhatsApp sends videos up to 16 MB as ordinary videos; keep a margin

def shrink_for_whatsapp(out, seconds):
    """Final file for WhatsApp (Manav, 17 Dec 2026: "take care of the size ... but don't lose detail or any time").
    Same frames, length and 1080p: x264 slow, CRF 30 tuned for still images (screenshots), voice in AAC 64k mono.
    Side by side checks on text-heavy frames showed no visible loss. If it is still over WA_MAX, a two-pass encode
    fits it to the budget exactly."""
    tmp = out + '.wa.mp4'
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-c:v', 'libx264', '-preset', 'slow', '-tune', 'stillimage', '-pix_fmt', 'yuv420p']
    aud = ['-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-movflags', '+faststart']
    subprocess.run(base + ['-crf', '30'] + aud + [tmp], check=True)
    if os.path.getsize(tmp) > WA_MAX:
        kbps = int((WA_MAX * 8 / seconds - 64_000) * 0.97 / 1000)
        log = tmp + '.log'
        subprocess.run(base + ['-b:v', f'{kbps}k', '-pass', '1', '-passlogfile', log, '-an', '-f', 'mp4', '/dev/null'], check=True)
        subprocess.run(base + ['-b:v', f'{kbps}k', '-pass', '2', '-passlogfile', log] + aud + [tmp], check=True)
    os.replace(tmp, out)
    return round(os.path.getsize(out) / 1e6, 1)

if __name__ == '__main__':
    main(sys.argv[1])
