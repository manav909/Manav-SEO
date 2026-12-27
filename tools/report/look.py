"""Shared look of the report video scenes (CSS, timing helpers, captions, deterministic clock). Scene HTML for the Indi IT lead video. Each scene: (key, html_body, extras). Times in seconds from scene start.
Voice starts at LEAD seconds into each scene. S(key,i) = time sentence i starts (scene time)."""
import json, os
from common import wpath
T = {}  # filled by load_timing()
LEAD = 0.6
def load_timing():
    T.clear(); T.update(json.load(open(wpath('vid', 'timing.json'))))

def S(key, i):
    st = (T.get(key) or {}).get('starts') or [0]  # scenes not in today's edition have no timing; they are dropped before rendering
    if i < len(st): return LEAD + st[i]
    return LEAD + st[-1] + 1.5 * (i - len(st) + 1)  # fewer sentences than planned: keep later beats moving

def dur(key):
    return round(LEAD + (T.get(key) or {'dur': 1})['dur'] + 0.9, 2)

def an(name, at, d=0.8, ease='cubic-bezier(.2,.8,.2,1)'):
    return f'animation:{name} {d}s {ease} {at:.2f}s both'

def cnt(to, at, d=1.2, suf='', pre='', dec=0):
    return f'<span class=cnt data-to="{to}" data-t0="{at}" data-d="{d}" data-dec="{dec}" data-suf="{suf}" data-pre="{pre}">{pre}0{suf}</span>'

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden;background:#050918}
body{font-family:Inter,Arial,sans-serif;color:#fff}
#bg{position:absolute;inset:-80px;background:linear-gradient(160deg,#0b1430,#060a1c 70%)}
.blob{position:absolute;border-radius:50%;filter:blur(90px);opacity:.55}
.b1{width:900px;height:700px;left:1100px;top:-250px;background:#4f46e5}
.b2{width:800px;height:600px;left:-250px;top:650px;background:#0f9f6e;opacity:.35}
.grid{position:absolute;left:-200px;right:-200px;bottom:-200px;height:700px;background-image:linear-gradient(rgba(165,180,252,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(165,180,252,.08) 2px,transparent 2px);background-size:90px 90px;transform:perspective(700px) rotateX(62deg);transform-origin:bottom}
#stage{position:absolute;inset:0;padding:96px 120px 150px}
.brand{position:absolute;left:120px;top:46px;font:800 20px Inter;letter-spacing:6px;color:#a5b4fc}
.brand span{color:#8b95b8;letter-spacing:3px;margin-left:18px;font-weight:700}
.k{font:800 24px Inter;letter-spacing:5px;text-transform:uppercase;color:#5eead4;margin-bottom:18px}
h1{font:900 112px/1.0 'Inter Display',Inter;letter-spacing:-3px}
h2{font:900 72px/1.04 'Inter Display',Inter;letter-spacing:-2px;max-width:1650px}
em{font-style:normal;color:#5eead4}
.num{font:900 120px/1 'Inter Display',Inter;letter-spacing:-4px}
.lbl{font:700 30px/1.25 Inter;color:#dfe5ff;margin-top:10px}
.note{font:500 24px/1.35 Inter;color:#9aa5c8;margin-top:8px}
.card{background:rgba(255,255,255,.065);border:1.5px solid rgba(165,180,252,.25);border-radius:32px;padding:34px 40px;backdrop-filter:blur(6px)}
.g{color:#4ade80}.b{color:#a5b4fc}.a{color:#fbbf24}.s{color:#38bdf8}.t{color:#5eead4}
.row{display:flex;gap:30px}
.abs{position:absolute}
.chk{display:flex;gap:18px;align-items:flex-start;font:700 32px/1.3 Inter;margin:0 0 22px;color:#eef1ff}
.chk i{flex:none;width:44px;height:44px;border-radius:50%;background:#22c55e;color:#04220f;font:900 26px/44px Inter;text-align:center;font-style:normal}
.bub{border-radius:24px;padding:18px 26px;font:600 30px/1.3 Inter;max-width:820px;box-shadow:0 12px 30px rgba(0,0,0,.3)}
.them{background:#fff;color:#0d1636;border-top-left-radius:6px}
.us{background:#d9fdd3;color:#0a2a12;border-top-right-radius:6px;margin-left:auto}
.bub small{display:block;font:700 19px Inter;color:#6b7695;margin-top:6px}
.pill{display:inline-block;border-radius:999px;padding:10px 22px;font:800 22px Inter;letter-spacing:1px}
.phone{position:absolute;width:420px;height:880px;border-radius:56px;border:12px solid #0e1630;box-shadow:0 50px 120px rgba(0,0,0,.6),0 0 0 2px #2d3a6b;overflow:hidden;background:#fff}
.phone .scr{position:absolute;left:0;top:0;width:396px}
.phone .scr img{width:396px;display:block}
.shot{border-radius:22px;box-shadow:0 40px 100px rgba(0,0,0,.55);display:block}
.q{font:900 54px/1.2 'Inter Display',Inter}
.q:before{content:'\201C';color:#4ade80}.q:after{content:'\201D';color:#4ade80}
#cap{position:absolute;left:0;right:0;bottom:38px;text-align:center}
#cap span{display:inline-block;max-width:1500px;background:rgba(3,6,18,.72);border-radius:16px;padding:12px 26px;font:600 30px/1.35 Inter;color:#fff}
#fade{position:absolute;inset:0;background:#050918;pointer-events:none}
@keyframes up{from{opacity:0;transform:translateY(60px)}to{opacity:1;transform:none}}
@keyframes down{from{opacity:0;transform:translateY(-50px)}to{opacity:1;transform:none}}
@keyframes left{from{opacity:0;transform:translateX(-120px)}to{opacity:1;transform:none}}
@keyframes right{from{opacity:0;transform:translateX(140px)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.55)}70%{opacity:1;transform:scale(1.06)}100%{opacity:1;transform:scale(1)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes out{from{opacity:1}to{opacity:0}}
@keyframes blur{from{opacity:0;filter:blur(24px);transform:scale(1.08)}to{opacity:1;filter:blur(0);transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes growx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(-120px,60px) scale(1.12)}}
@keyframes drift2{from{transform:translate(0,0)}to{transform:translate(160px,-80px)}}
@keyframes gridmove{from{background-position:0 0}to{background-position:0 360px}}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.07)}}
@keyframes sweep{from{transform:translateX(-120%) skewX(-20deg)}to{transform:translateX(260%) skewX(-20deg)}}
@keyframes flip{0%{opacity:0;transform:perspective(1200px) rotateY(-80deg) translateX(-200px)}100%{opacity:1;transform:perspective(1200px) rotateY(0)}}
@keyframes spin{from{transform:rotate(0)}to{transform:rotate(1440deg)}}
@keyframes glow{0%,100%{box-shadow:0 0 0 0 rgba(74,222,128,.0)}50%{box-shadow:0 0 0 18px rgba(74,222,128,.25)}}
@keyframes zoomin{from{opacity:0;transform:scale(.3) rotateX(40deg)}to{opacity:1;transform:none}}
"""

DATE = ['']
def base(key, body, D):
    caps = ''
    st = T[key]['starts']; ss = T[key]['sents']
    for i, s in enumerate(ss):
        t0 = LEAD + st[i]; t1 = LEAD + (st[i + 1] if i + 1 < len(st) else T[key]['dur'] + 0.4)
        caps += f'<span data-a="{t0:.2f}" data-b="{t1:.2f}" style="display:none">{s}</span>'
    return f'''<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>
<div id=bg><div class="blob b1" style="animation:drift {D}s linear 0s both"></div><div class="blob b2" style="animation:drift2 {D}s linear 0s both"></div><div class=grid style="animation:gridmove {D}s linear 0s both"></div></div>
<div class=brand>INDI IT SOLUTIONS<span>WHATSAPP AD LEADS &middot; {DATE[0]}</span></div>
<div id=stage>{body}</div>
<div id=cap>{caps}</div>
<div id=fade style="animation:out .45s linear 0s both"></div>
<div id=fade2 style="position:absolute;inset:0;background:#050918;animation:fade .4s linear {D-0.4:.2f}s both"></div>
<script>
window.__seek=function(t){{
 for(const a of document.getAnimations()){{a.pause();a.currentTime=t*1000}}
 for(const e of document.querySelectorAll('.cnt')){{const t0=+e.dataset.t0,d=+e.dataset.d,to=+e.dataset.to;let p=Math.min(1,Math.max(0,(t-t0)/d));p=1-Math.pow(1-p,3);const v=to*p;e.textContent=e.dataset.pre+(+e.dataset.dec?v.toFixed(+e.dataset.dec):Math.round(v))+e.dataset.suf}}
 for(const e of document.querySelectorAll('.clock')){{const t0=+e.dataset.t0,d=+e.dataset.d,a=+e.dataset.from,b=+e.dataset.to;let p=Math.min(1,Math.max(0,(t-t0)/d));p=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;const m=Math.round(a+(b-a)*p);let h=Math.floor(m/60),mi=m%60,ap=h>=12?'pm':'am';h=h%12||12;e.textContent=h+':'+String(mi).padStart(2,'0')+' '+ap}}
 for(const e of document.querySelectorAll('#cap span')){{e.style.display=(t>=+e.dataset.a&&t<+e.dataset.b)?'inline-block':'none'}}
}};
</script></body></html>'''

def window(url, at=0.3):
    return f'''<div style="position:absolute;left:80px;top:150px;width:1280px;height:760px;border-radius:18px;overflow:hidden;background:#000;box-shadow:0 50px 130px rgba(0,0,0,.65),0 0 0 2px #2d3a6b;{an('zoomin',at,.9)}"><div style="height:40px;background:#1a2244;display:flex;align-items:center;gap:9px;padding:0 16px"><span style="width:13px;height:13px;border-radius:50%;background:#ef4444"></span><span style="width:13px;height:13px;border-radius:50%;background:#fbbf24"></span><span style="width:13px;height:13px;border-radius:50%;background:#22c55e"></span><span style="margin-left:18px;flex:1;max-width:560px;height:26px;border-radius:13px;background:#0d142e;font:600 15px/26px Inter;color:#a5b4fc;padding-left:14px">{url}</span><span class=pill style="margin-left:auto;background:#ef4444;color:#fff;font-size:14px;padding:4px 12px">&#9679; LIVE SCREEN</span></div></div>'''

