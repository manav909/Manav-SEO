"""Records real desk footage frame by frame (crisp 1920x1080), with a visible cursor and smooth scrolling.
Each clip -> rec/<name>/f00001.jpg ... then encoded to rec/<name>.mp4 at 30 fps."""
import asyncio, os, re, subprocess, sys, math, shutil
from deskmock import *
from common import wpath

OUTD = wpath('rec')
SEARCH = os.environ.get('REPORT_SEARCH', '')  # first name of the lead opened in the desk film (story 1)
CUR = """(()=>{if(document.getElementById('fc'))return;const d=document.createElement('div');d.id='fc';
d.innerHTML='<svg width="34" height="40" viewBox="0 0 34 40"><path d="M3 2 L3 32 L11 25 L17 38 L23 35 L17 23 L28 23 Z" fill="#fff" stroke="#111" stroke-width="2.2" stroke-linejoin="round"/></svg><div id=fcr></div>';
d.style.cssText='position:fixed;left:800px;top:500px;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 3px 6px rgba(0,0,0,.35))';
document.documentElement.appendChild(d);const r=document.getElementById('fcr');r.style.cssText='position:absolute;left:-22px;top:-22px;width:48px;height:48px;border-radius:50%;background:rgba(79,70,229,.35);transform:scale(0);';})()"""

HIDE = """(()=>{const bad=/^(What happened|Their doubt|Holding them back)|has not opened|No reply yet|not read yet|nobody|Nobody|never replied|doubt is holding|gone quiet|Two fixes|which has passed|correction|typo|mistake/;
for(const e of document.querySelectorAll('.sd-box,.sd-card,p,div,li,span')){if(e.dataset.h)continue;const t=(e.innerText||'').trim();
 if(e.children.length<=3&&t.length<400&&bad.test(t)){ if(/^What happened/.test(t)){ (e.closest('.sd-box')||e).style.display='none'} else e.style.display='none'; e.dataset.h=1}}
for(const b of document.querySelectorAll('.sd-lbl')){if(/what happened/i.test(b.textContent)){const box=b.closest('.sd-box')||b.parentElement;box.style.display='none'}}})()"""

class Rec:
    def __init__(self, pg, name):
        self.pg, self.name, self.n = pg, name, 0
        self.d = os.path.join(OUTD, name); shutil.rmtree(self.d, ignore_errors=True); os.makedirs(self.d)
        self.x, self.y = 1300, 600
    async def snap(self, k=1):
        await self.pg.evaluate(MASKNOW)
        if self.name == 'desk': await self.pg.evaluate(HIDE)
        b = await self.pg.screenshot(type='jpeg', quality=90)
        for _ in range(k):
            self.n += 1; open(f'{self.d}/f{self.n:05d}.jpg', 'wb').write(b)
    async def cur(self):
        await self.pg.evaluate(CUR)
        await self.pg.evaluate(f"(()=>{{const d=document.getElementById('fc');d.style.left='{self.x}px';d.style.top='{self.y}px'}})()")
    async def hold(self, sec):
        await self.cur(); await self.snap(int(sec * 30))
    async def move(self, x, y, sec=0.7):
        n = max(2, int(sec * 30)); x0, y0 = self.x, self.y
        for i in range(1, n + 1):
            p = i / n; p = p * p * (3 - 2 * p)
            self.x, self.y = x0 + (x - x0) * p, y0 + (y - y0) * p
            await self.pg.mouse.move(self.x, self.y); await self.cur(); await self.snap()
    async def moveto(self, loc, sec=0.7, dx=0.35, dy=0.5):
        bb = await loc.bounding_box()
        await self.move(bb['x'] + bb['width'] * dx, bb['y'] + bb['height'] * dy, sec)
    async def click(self, loc, sec=0.7, after=1.0, dx=0.35, dy=0.5):
        await self.moveto(loc, sec, dx, dy)
        await self.pg.evaluate("(()=>{const r=document.getElementById('fcr');r.style.transition='none';r.style.transform='scale(.2)';r.style.opacity=1})()")
        await self.snap(2)
        await self.pg.mouse.click(self.x, self.y)
        for i in range(int(after * 30)):
            if i < 8:
                await self.pg.evaluate(f"(()=>{{const r=document.getElementById('fcr');r.style.transform='scale({0.2+i*0.15})';r.style.opacity={1-i/8}}})()")
            await self.cur(); await self.snap()
    async def scroll(self, px, sec):
        n = int(sec * 30); done = 0
        for i in range(1, n + 1):
            p = i / n; p = p * p * (3 - 2 * p); want = px * p
            step = round(want - done); done += step
            if step: await self.pg.mouse.wheel(0, step)
            await self.pg.wait_for_timeout(16)
            await self.cur(); await self.snap()
    def encode(self):
        out = f'{OUTD}/{self.name}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{self.d}/f%05d.jpg', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], check=True)
        os.replace(out + '.tmp.mp4', out); print(self.name, self.n / 30, 's')

async def page(b):
    ctx = await b.new_context(viewport={'width': 1600, 'height': 900}, device_scale_factor=1.2, timezone_id='Asia/Kolkata')
    await ctx.route('**/*', route); pg = await ctx.new_page()
    await pg.add_init_script("localStorage.setItem('sd_session', JSON.stringify({token:'x.y',email:'"+OWNER+"',owner:true,exp:Date.now()+9e9}))")
    await pg.add_init_script(MASK)
    await pg.goto('https://seoseason.com/sales-desk'); await pg.wait_for_timeout(2500)
    return ctx, pg

async def main(which):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if 'desk' in which:
            ctx, pg = await page(b); r = Rec(pg, 'desk')
            await r.click(pg.get_by_role('button', name='Leads').first, 0.8, 1.2)
            await r.move(1000, 620, 0.5); await r.scroll(700, 2.6); await r.scroll(-700, 1.0)
            box = pg.get_by_placeholder(re.compile('Name, business'))
            await r.click(box, 0.8, 0.4)
            for ch in SEARCH:
                await pg.keyboard.type(ch); await r.cur(); await r.snap(6)
            await r.hold(0.8)
            await r.click(pg.get_by_text(SEARCH, exact=True).first, 0.8, 1.6)
            await r.move(1500, 650, 0.5)
            for px, sec, h in [(420, 2.4, 1.4), (560, 2.6, 1.4), (620, 2.8, 1.2), (700, 3.0, 1.4), (600, 2.6, 1.6)]:
                await r.scroll(px, sec); await r.hold(h)
            r.encode(); await ctx.close()
        if 'spanish' in which:
            ctx, pg = await page(b); r = Rec(pg, 'spanish')
            await r.hold(0.5)
            await r.click(pg.get_by_text('Chicago suburbs, IL', exact=True).first, 0.9, 1.5)
            await r.move(1500, 650, 0.5)
            for px, s, h in [(420, 2.4, 1.0), (600, 3.0, 1.0)]:
                await r.scroll(px, s); await r.hold(h)
            r.encode(); await ctx.close()
        if 'book' in which:
            ctx, pg = await page(b); r = Rec(pg, 'book')
            await r.hold(0.4)
            nav = pg.locator('nav').first
            await r.click(pg.get_by_role('button', name='Playbook').first, 0.9, 1.0)
            pills = pg.locator('.sd-pills').first
            await r.click(pills.get_by_role('button', name='How to think', exact=True), 0.8, 1.0)
            await r.move(1000, 600, 0.4); await r.scroll(700, 3.4); await r.hold(0.5)
            await r.scroll(-700, 0.8)
            await r.click(pills.get_by_role('button', name='What they say', exact=True), 0.8, 1.0)
            await r.move(1000, 600, 0.4); await r.scroll(900, 3.6); await r.hold(0.4)
            await r.scroll(-900, 0.8)
            await r.click(pg.get_by_role('button', name='Español').first, 0.8, 1.6)
            await r.scroll(-200, 0.3)
            await r.click(pills.get_by_role('button', name='Method', exact=True), 0.8, 1.0)
            await r.move(1000, 600, 0.4); await r.scroll(600, 2.6); await r.hold(0.4)
            await r.scroll(-600, 0.6)
            await r.click(pills.get_by_role('button', name='Practice', exact=True), 0.8, 1.2)
            await r.move(1000, 600, 0.4); await r.scroll(500, 2.2); await r.hold(1.0)
            r.encode(); await ctx.close()
        if 'bell' in which:
            ctx, pg = await newpage(b)
            await pg.locator('nav.sd-tabs').get_by_role('button', name='Playbook').click(); await pg.wait_for_timeout(900)
            await pg.locator('.sd-pills').first.get_by_role('button', name='How to think', exact=True).click(); await pg.wait_for_timeout(600)
            r = Rec(pg, 'bell'); r.x, r.y = 200, 600
            await r.hold(0.6)
            await r.click(pg.get_by_role('button', name=re.compile('Notifications')).first, 0.9, 2.6)
            await r.click(pg.get_by_role('tab', name=re.compile('happening', re.I)), 0.9, 2.6)
            r.encode(); await ctx.close()
        if 'progress' in which:
            ctx, pg = await page(b); r = Rec(pg, 'progress')
            await r.hold(0.4)
            await r.click(pg.get_by_role('button', name='Progress').first, 0.9, 1.6)
            await r.move(1000, 600, 0.4); await r.scroll(500, 3.0); await r.hold(1.0)
            r.encode(); await ctx.close()
        await b.close()

if __name__=="__main__": asyncio.run(main(sys.argv[1:] or ["desk","book","bell"]))
