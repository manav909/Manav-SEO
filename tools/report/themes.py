"""Rotating looks for the daily edition (Manav, 27 Dec 2026: "keep updating the content, style of video making, more advanced,
designs, layouts, effects and it should look fresh"). Each edition takes the theme used longest ago (never yesterday's), and
each chapter alternates its layout by edition number, so two mornings never look alike."""
import subprocess

# v: CSS variables; motif: background art (video); enter: how each scene comes in; fonts: families the theme needs
THEMES = {
    'midnight': {'dark': True, 'fonts': ['Inter Display', 'Inter'], 'enter': 'fadein',
                 'v': {'bg': 'linear-gradient(160deg,#0b1430,#060a1c 70%)', 'ink': '#ffffff', 'soft': '#dfe5ff', 'muted': '#9aa5c8', 'acc': '#5eead4', 'acc2': '#4ade80',
                       'acc3': '#fbbf24', 'acc4': '#a5b4fc', 'card': 'rgba(255,255,255,.065)', 'bd': '1.5px solid rgba(165,180,252,.25)', 'sh': '0 20px 60px rgba(0,0,0,.35)',
                       'r': '32px', 'hf': "'Inter Display',Inter", 'hw': '900', 'hc': 'none', 'hl': '-2px', 'bf': 'Inter', 'kc': '#5eead4', 'line': 'rgba(165,180,252,.25)', 'bar': '#818cf8'},
                 'motif': '<div class="blob" style="width:900px;height:700px;left:1100px;top:-250px;background:#4f46e5;opacity:.5;animation:drift VAR_D linear both"></div>'
                          '<div class="blob" style="width:800px;height:600px;left:-250px;top:650px;background:#0f9f6e;opacity:.32;animation:drift2 VAR_D linear both"></div>'
                          '<div class="gridfloor" style="animation:gridmove VAR_D linear both"></div>'},
    'aurora': {'dark': True, 'fonts': ['DM Sans', 'Inter'], 'enter': 'zoomout',
               'v': {'bg': '#090b1a', 'ink': '#ffffff', 'soft': '#e9e4ff', 'muted': '#a8a2c8', 'acc': '#f0abfc', 'acc2': '#67e8f9', 'acc3': '#fde68a', 'acc4': '#c4b5fd',
                     'card': 'rgba(255,255,255,.07)', 'bd': '1px solid rgba(240,171,252,.28)', 'sh': '0 30px 80px rgba(20,0,60,.45)', 'r': '40px',
                     'hf': "'DM Sans',Inter", 'hw': '800', 'hc': 'none', 'hl': '-2.5px', 'bf': "'DM Sans',Inter", 'kc': '#67e8f9', 'line': 'rgba(240,171,252,.3)', 'bar': '#c084fc'},
               'motif': '<div class="blob" style="width:1100px;height:900px;left:900px;top:-300px;background:#7c3aed;opacity:.55;animation:drift VAR_D linear both"></div>'
                        '<div class="blob" style="width:900px;height:700px;left:-300px;top:500px;background:#0891b2;opacity:.45;animation:drift2 VAR_D linear both"></div>'
                        '<div class="blob" style="width:600px;height:500px;left:700px;top:700px;background:#db2777;opacity:.30;animation:drift VAR_D linear reverse both"></div>'},
    'editorial': {'dark': False, 'fonts': ['Gelasio', 'Inter'], 'enter': 'wipe',
                  'v': {'bg': '#f4efe6', 'ink': '#1b1a17', 'soft': '#2f2c26', 'muted': '#6f685b', 'acc': '#b91c1c', 'acc2': '#0f766e', 'acc3': '#a16207', 'acc4': '#1e3a8a',
                        'card': '#fffdf8', 'bd': '1px solid #d9d0bf', 'sh': '0 14px 40px rgba(60,40,10,.10)', 'r': '6px', 'hf': 'Gelasio,Georgia,serif', 'hw': '700',
                        'hc': 'none', 'hl': '-1px', 'bf': 'Inter', 'kc': '#b91c1c', 'line': '#d9d0bf', 'bar': '#1e3a8a'},
                  'motif': '<div style="position:absolute;left:120px;right:120px;top:88px;height:3px;background:#1b1a17"></div>'
                           '<div style="position:absolute;left:120px;right:120px;top:96px;height:1px;background:#1b1a17"></div>'
                           '<div style="position:absolute;right:-40px;bottom:-120px;font:700 520px/1 Gelasio,serif;color:rgba(27,26,23,.04)">VAR_NO</div>'},
    'signal': {'dark': True, 'fonts': ['Anton', 'Inter'], 'enter': 'slide',
               'v': {'bg': '#0a0a0a', 'ink': '#f5f5f5', 'soft': '#e5e5e5', 'muted': '#a3a3a3', 'acc': '#c6f432', 'acc2': '#22d3ee', 'acc3': '#fb923c', 'acc4': '#e5e5e5',
                     'card': 'transparent', 'bd': '2px solid #3f3f46', 'sh': 'none', 'r': '0', 'hf': 'Anton,Impact,sans-serif', 'hw': '400', 'hc': 'uppercase',
                     'hl': '1px', 'bf': 'Inter', 'kc': '#c6f432', 'line': '#3f3f46', 'bar': '#c6f432'},
               'motif': '<div style="position:absolute;inset:-200px;background:repeating-linear-gradient(-45deg,rgba(198,244,50,.045) 0 22px,transparent 22px 64px);animation:stripes VAR_D linear both"></div>'
                        '<div style="position:absolute;left:0;top:0;bottom:0;width:18px;background:#c6f432"></div>'},
    'sunrise': {'dark': False, 'fonts': ['Fira Sans', 'Inter'], 'enter': 'rise',
                'v': {'bg': 'linear-gradient(135deg,#fff7ed 0%,#fde7d3 40%,#e0f2fe 100%)', 'ink': '#0c1a3a', 'soft': '#1e2b4f', 'muted': '#5b6788', 'acc': '#ea580c', 'acc2': '#0284c7',
                      'acc3': '#16a34a', 'acc4': '#7c3aed', 'card': 'rgba(255,255,255,.82)', 'bd': '1px solid rgba(12,26,58,.08)', 'sh': '0 24px 60px rgba(12,26,58,.12)', 'r': '28px',
                      'hf': "'Fira Sans',Inter", 'hw': '800', 'hc': 'none', 'hl': '-1.5px', 'bf': "'Fira Sans',Inter", 'kc': '#ea580c', 'line': 'rgba(12,26,58,.12)', 'bar': '#0284c7'},
                'motif': '<div class="blob" style="width:900px;height:900px;left:1150px;top:-350px;background:#fdba74;opacity:.55;animation:drift VAR_D linear both"></div>'
                         '<div class="blob" style="width:700px;height:700px;left:-250px;top:600px;background:#7dd3fc;opacity:.5;animation:drift2 VAR_D linear both"></div>'},
    'carbon': {'dark': True, 'fonts': ['Archivo Black', 'Inter'], 'enter': 'wipeup',
               'v': {'bg': '#15171c', 'ink': '#f8fafc', 'soft': '#e2e8f0', 'muted': '#94a3b8', 'acc': '#ff7a1a', 'acc2': '#38bdf8', 'acc3': '#a3e635', 'acc4': '#cbd5e1',
                     'card': '#1e2128', 'bd': '1px solid #2c313b', 'sh': '0 18px 50px rgba(0,0,0,.45)', 'r': '14px', 'hf': "'Archivo Black',Inter", 'hw': '400',
                     'hc': 'none', 'hl': '-1px', 'bf': 'Inter', 'kc': '#ff7a1a', 'line': '#2c313b', 'bar': '#ff7a1a'},
               'motif': '<div style="position:absolute;inset:-100px;background-image:radial-gradient(rgba(255,255,255,.09) 2px,transparent 2px);background-size:36px 36px;animation:gridmove VAR_D linear both"></div>'
                        '<div class="blob" style="width:800px;height:600px;left:1200px;top:-250px;background:#ff7a1a;opacity:.18;animation:drift VAR_D linear both"></div>'},
}


# Each look carries its own mood: the music bed (music.py) and the narrator's voice (Kokoro), so editions feel different to the ear too.
MOOD = {'midnight': ('calm', 'af_heart', 'en-us', 'Calm'), 'aurora': ('lofi', 'af_bella', 'en-us', 'Easy'),
        'editorial': ('warm', 'af_nicole', 'en-us', 'Warm'), 'signal': ('bright', 'am_michael', 'en-us', 'Upbeat'),
        'sunrise': ('warm', 'bf_emma', 'en-gb', 'Fresh'), 'carbon': ('cinematic', 'am_fenrir', 'en-us', 'Cinematic')}


def fonts_ok(name):
    try:
        have = subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout
    except Exception:
        return name == 'midnight'
    return all(f in have for f in THEMES[name]['fonts'])


def pick(editions):
    """The theme used longest ago, never yesterday's, with its fonts installed."""
    last = {}
    for i, e in enumerate(editions or []):
        if e.get('theme') in THEMES: last[e['theme']] = i
    prev = (editions or [{}])[-1].get('theme') if editions else None
    cands = [t for t in THEMES if t != prev and fonts_ok(t)] or ['midnight']
    return min(cands, key=lambda t: (last.get(t, -1), list(THEMES).index(t)))


def css_vars(name):
    v = THEMES[name]['v']
    return ';'.join(f'--{k}:{x}' for k, x in v.items())
