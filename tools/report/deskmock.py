import asyncio, json, os, re
from playwright.async_api import async_playwright
"""Opens the real sales desk page in headless Chromium with today's desk data, for filming (tools/report/README.md).
The page's code comes from seoseason.com (or a local build in REPORT_DIST); its data calls are answered from the work folder,
phone numbers are masked, and nothing is ever written to the desk."""
from common import wpath, person
DIST = os.environ.get('REPORT_DIST', ''); MAT = wpath('mat'); OUT = wpath('shots')
D = json.load(open(wpath('report.json')))
leads = D['leads']
A = json.load(open(wpath('assets.json'))) if os.path.exists(wpath('assets.json')) else {}
OWNER = os.environ.get('REPORT_OWNER', 'owner@seoseason.com')
team = [{'name': person(r['email']), 'email': r['email']} for r in {x.get('email'): x for x in D.get('activity') or [] if x.get('email')}.values()]
def mock(a):
    if a=='desk_list': return {'ok':True,'leads':leads,'meta':{'lastScanAt':D.get('at')},'me':{'email':OWNER,'owner':True},'team':team,'staff':[]}
    if a=='desk_inbox': return {'ok':True,'unread':2,'items':[{'id':str(i),'at':D.get('at'),'title':t,'body':b,'url':'/sales-desk','kind':'event','read':i>1} for i,(t,b) in enumerate(A.get('alerts') or [])]}
    if a=='desk_happening': return {'ok':True,'schedule':[{'what':'WhatsApp full read (all chats, every lead updated)','next':D.get('at'),'last':D.get('at'),'needs':''},{'what':'WhatsApp help check (the team\'s "Read chat and help" requests)','next':D.get('at'),'last':D.get('at'),'needs':''},{'what':'Cloud maker (lead material, proposals, videos, phone nudges)','next':D.get('at'),'last':D.get('at'),'needs':''}],'jobs':[]}
    if a in ('fd_list',): return {'ok':True,'buyers':[],'cases':[]}
    if a=='wv_list': return {'ok':True,'jobs':[],'brands':['Manav S','Indi IT Solutions','Business Santa']}
    return {'ok':True}
MASK="""(()=>{const re=/(\\+1\\s?\\(?)(\\d{3})(\\)?[\\s.-]?)(\\d{3})([\\s.-]?)(\\d{4})/g;const f=n=>{for(const t of document.createTreeWalker(n,NodeFilter.SHOW_TEXT)){} };
const walk=(root)=>{const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let x;while(x=w.nextNode()){if(re.test(x.nodeValue)){x.nodeValue=x.nodeValue.replace(re,'$1•••$3•••$5$6')}re.lastIndex=0}};
new MutationObserver(()=>walk(document.body)).observe(document.documentElement,{subtree:true,childList:true,characterData:true});})();"""
async def route(r):
    u=r.request.url
    if 'supabase.co' in u: return await r.fulfill(status=200,content_type='application/json',body='{}')
    if '/api/control' in u:
        try: a=json.loads(r.request.post_data or '{}').get('action','')
        except Exception: a=''
        return await r.fulfill(status=200,content_type='application/json',body=json.dumps(mock(a)))
    m=re.search(r'/m/([0-9a-f]{24}\.(png|jpg|pdf|mp4))',u)
    if m and os.path.isfile(os.path.join(MAT,m.group(1))):
        f=os.path.join(MAT,m.group(1)); ct={'png':'image/png','jpg':'image/jpeg','pdf':'application/pdf','mp4':'video/mp4'}[m.group(2)]
        return await r.fulfill(status=200,content_type=ct,body=open(f,'rb').read())
    if not u.startswith('https://seoseason.com'): return await r.fulfill(status=204,body='')
    if not DIST: return await r.continue_()
    path=u.split('://',1)[1].split('/',1)[1].split('?')[0] if '/' in u.split('://',1)[1] else ''
    f=os.path.join(DIST,path)
    if not path or not os.path.isfile(f): f=os.path.join(DIST,'index.html')
    ct={'js':'application/javascript','css':'text/css','html':'text/html','json':'application/json','png':'image/png','jpg':'image/jpeg','svg':'image/svg+xml','ico':'image/x-icon','woff2':'font/woff2'}.get(f.rsplit('.',1)[-1],'application/octet-stream')
    return await r.fulfill(status=200,content_type=ct,body=open(f,'rb').read())
async def newpage(b):
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True,timezone_id='Asia/Kolkata')
    await ctx.route('**/*',route); pg=await ctx.new_page()
    await pg.add_init_script("localStorage.setItem('sd_session', JSON.stringify({token:'x.y',email:'"+OWNER+"',owner:true,exp:Date.now()+9e9}))")
    await pg.add_init_script(MASK)
    await pg.goto('https://seoseason.com/sales-desk'); await pg.wait_for_timeout(2500)
    return ctx,pg
MASKNOW="""(()=>{const re=/\\+1 \\(\\d{3}\\) \\d{3}-(\\d{4})/g;const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let x,n=0;while(x=w.nextNode()){const v=x.nodeValue.replace(re,'+1 (•••) •••-$1');if(v!==x.nodeValue){x.nodeValue=v;n++}}return n})()"""
async def card(pg,name):
    await pg.add_style_tag(content='.sd-sheet{position:static!important;height:auto!important;inset:auto!important}.sd-sheet .in{overflow:visible!important;height:auto!important;max-height:none!important}.sd-shell>*:not(.sd-sheet){display:none!important}nav.sd-tabs{display:none!important}')
    await pg.wait_for_timeout(300); print('masked',await pg.evaluate(MASKNOW))
    await pg.screenshot(path=f'{OUT}/{name}.png',full_page=True)
async def full(pg,name):
    await pg.add_style_tag(content='nav.sd-tabs{visibility:hidden!important}')
    await pg.wait_for_timeout(200)
    await pg.screenshot(path=f'{OUT}/{name}.png',full_page=True)
    await pg.evaluate("document.querySelectorAll('style').forEach(s=>{if(s.textContent.includes('nav.sd-tabs{visibility:hidden'))s.remove()})")
