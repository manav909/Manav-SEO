"""Personal lead video: spoken (Kokoro TTS), labelled with the business, built from a JSON spec.
spec = {lang, out, label, foot, shot (screenshot path, optional), scenes: [{type, say, ...}]}
types: title {kicker,title,sub,shot}; rank {kicker,title,rows:[[pos,name,rating,reviews,note]],flag}; list {kicker,title,items}; cta {kicker,title,sub,cta,fine}"""
import asyncio, subprocess, os, sys, json, base64, html as H
import numpy as np, soundfile as sf
from playwright.async_api import async_playwright
from kokoro_onnx import Kokoro
W,Hh=1080,1350
CSS="""*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;font-family:Inter,sans-serif;background:#13203d;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:80px 80px 150px;position:relative}
.lab{position:absolute;top:56px;left:80px;right:80px;display:flex;justify-content:space-between;font:700 24px Inter;color:#a5b4fc;letter-spacing:1px;text-transform:uppercase}.lab span{color:#8e9ab5}
.k{color:#a5b4fc;font:700 28px Inter;letter-spacing:2px;text-transform:uppercase;margin-bottom:22px}
h1{font:800 66px/1.1 Inter;letter-spacing:-1.5px}h1 em{font-style:normal;color:#a5b4fc}
.s{font:500 34px/1.4 Inter;color:#c9d2e6;margin-top:24px}
.shot{margin-top:40px;border-radius:24px;overflow:hidden;border:3px solid rgba(255,255,255,.15);box-shadow:0 20px 60px rgba(0,0,0,.45)}.shot img{display:block;width:100%}
.row{display:flex;align-items:center;gap:22px;background:rgba(255,255,255,.07);border-radius:20px;padding:18px 24px;margin-top:14px;font:600 30px/1.25 Inter}
.row b{flex:none;width:54px;height:54px;border-radius:50%;background:#4f46e5;font:800 26px/54px Inter;text-align:center}.row .n{flex:1}.row .r{flex:none;color:#fcd34d;font:700 26px Inter}.row .r small{color:#8e9ab5;font-weight:500}
.row.hi{background:rgba(37,211,102,.16);border:2px solid #25d366}.row .note{display:block;font:500 22px Inter;color:#8fe3b0;margin-top:4px}
.flag{margin-top:22px;background:#3f1d1d;border:2px solid #ff7b72;color:#ffd1cc;border-radius:20px;padding:20px 26px;font:700 32px/1.3 Inter}
.li{display:flex;gap:22px;align-items:flex-start;font:600 36px/1.3 Inter;margin-top:26px}.li i{flex:none;width:54px;height:54px;border-radius:50%;background:#4f46e5;font:700 28px/54px Inter;text-align:center;font-style:normal;margin-top:2px}
.li.bad i{background:#c62828}
.cta{background:#25d366;color:#04220f;border-radius:28px;padding:30px 36px;font:800 40px/1.25 Inter;margin-top:40px}
.fine{font:500 24px/1.4 Inter;color:#8e9ab5;margin-top:26px}
.foot{position:absolute;left:80px;right:80px;bottom:56px;display:flex;justify-content:space-between;font:700 26px Inter}.foot span{color:#a5b4fc;font-weight:500}
.hide{visibility:hidden}"""
def page(body,spec): 
  return f"<html><head><style>{CSS}</style></head><body><div class=lab>{H.escape(spec['label'])}<span>{H.escape(spec.get('date',''))}</span></div>{body}<div class=foot>{H.escape(spec.get('brand', 'Indi IT Solutions'))}<span>{H.escape(spec.get('foot', ''))}</span></div></body></html>"
def img64(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def frames(sc,spec):
  t=sc['type']; out=[]
  if t=='title':
    shot=f"<div class=shot><img src='{img64(sc['shot'])}'></div>" if sc.get('shot') else ''
    out=[(f"<div class=k>{sc['kicker']}</div><h1>{sc['title']}</h1><div class=s>{sc['sub']}</div>{shot}",1)]
  elif t=='rank':
    rows=[]
    for r in sc['rows']:
      pos,name,rat,rev,note=(r+[''])[:5]
      rows.append(f"<div class='row{' hi' if note else ''}'><b>{pos}</b><div class=n>{H.escape(name)}{'<span class=note>'+H.escape(note)+'</span>' if note else ''}</div><div class=r>{rat} &#9733; <small>({rev})</small></div></div>")
    head=f"<div class=k>{sc['kicker']}</div><h1 style='font-size:54px'>{sc['title']}</h1>"
    out=[(page_part(head,rows,0,sc),0.18)]+[(page_part(head,rows,n,sc),w) for n,w in zip(range(1,len(rows)+1),[0.1]*len(rows))]
    out.append((page_part(head,rows,len(rows),sc,True),1-0.18-0.1*len(rows)))
  elif t=='list':
    items=[f"<div class='li{' bad' if sc.get('bad') else ''}'><i>{'!' if sc.get('bad') else '&#10003;'}</i><div>{x}</div></div>" for x in sc['items']]
    n=len(items); ws=[0.08]+[0.92/n]*n
    out=[(f"<div class=k>{sc['kicker']}</div><h1 style='font-size:54px'>{sc['title']}</h1>"+''.join(it if k<i else it.replace("class='li","class='hide li",1) for k,it in enumerate(items)),ws[i]) for i in range(n+1)]
  elif t=='cta':
    out=[(f"<div class=k>{sc['kicker']}</div><h1>{sc['title']}</h1><div class=s>{sc['sub']}</div><div class=cta>{sc['cta']}</div><div class=fine>{sc.get('fine','')}</div>",1)]
  return [(page(b,spec),w) for b,w in out]
def page_part(head,rows,n,sc,flag=False):
  body=head+''.join(r if k<n else r.replace("<div class='row","<div class='hide row",1) for k,r in enumerate(rows))
  if sc.get('flag'): body+=f"<div class='flag{'' if flag else ' hide'}'>{sc['flag']}</div>"
  return body
VOICES={'en':('af_heart','en-us',1.08),'es':('ef_dora','es',1.1)}
async def main(specp):
  spec=json.load(open(specp)); L=spec['lang']; wd=os.path.splitext(specp)[0]; os.makedirs(wd,exist_ok=True)
  k=Kokoro('/tmp/tts/kokoro-v1.0.onnx','/tmp/tts/voices-v1.0.bin'); v,lang,sp=VOICES[L]
  segs=[]; audio=[]; sr=24000
  for i,sc in enumerate(spec['scenes']):
    a,sr=k.create(sc['say'],voice=v,speed=sp,lang=lang)
    lead,tail=0.3,(0.45 if i<len(spec['scenes'])-1 else 1.4); D=lead+len(a)/sr+tail
    audio.append(np.concatenate([np.zeros(int(lead*sr)),a,np.zeros(int(tail*sr))]))
    for h,w in frames(sc,spec): segs.append((h,D*w))
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':Hh}); pngs=[]
    for i,(h,d) in enumerate(segs):
      await pg.set_content(h); await pg.wait_for_timeout(150); f=f'{wd}/f{i:02d}.png'; await pg.screenshot(path=f); pngs.append((f,d))
    await b.close()
  lst=[]
  for i,(f,d) in enumerate(pngs):
    tmp=f'{wd}/s{i:02d}.tmp.mp4'; o=f'{wd}/s{i:02d}.mp4'
    fade=',fade=t=in:st=0:d=0.25' if i==0 else ''
    if i==len(pngs)-1: fade+=f',fade=t=out:st={max(0,d-0.6):.3f}:d=0.6'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',f,'-vf',f'format=yuv420p,loop=-1:1,trim=duration={d:.3f}{fade}','-c:v','libx264','-crf','22','-preset','veryfast','-pix_fmt','yuv420p','-r','30',tmp],check=True)
    os.rename(tmp,o); lst.append(o)
  open(f'{wd}/list.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in lst))
  sf.write(f'{wd}/voice.wav',np.concatenate(audio).astype(np.float32),sr)
  subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{wd}/list.txt','-c','copy',f'{wd}/silent.mp4'],check=True)
  out=spec['out']; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{wd}/silent.mp4','-i',f'{wd}/voice.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-af','loudnorm=I=-16:TP=-1.5','-shortest','-movflags','+faststart',out+'.tmp.mp4'],check=True)
  os.rename(out+'.tmp.mp4',out); print(out, os.path.getsize(out))
asyncio.run(main(sys.argv[1]))
