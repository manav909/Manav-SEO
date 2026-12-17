# -*- coding: utf-8 -*-
"""Screenshot the REAL Google results page behind a desk_serp answer, from a cloud session (which cannot reach Google or
serpapi.com): the page comes through seoseason.com (desk_serp_html) and Chromium renders it here with the network off,
so nothing is fetched from Google again and nothing is invented. Optionally marks results with red boxes.

python3 serp_shot.py --token TOKEN --raw <rawHtml from desk_serp> --out g_coins.jpg [--mark gs-jj.com --mark sincpromo.com]
       [--height 3000]   (full-page height cap in px; the image is 1372 px wide, JPEG quality 90)
Prints JSON: {out, width, height, marks: [{text, box: [x0,y0,x1,y1]}]} so captions and video boxes use the same places."""
import argparse, asyncio, json, sys, urllib.parse, urllib.request

def fetch(token, raw):
    u = 'https://seoseason.com/api/control?' + urllib.parse.urlencode({'action': 'desk_serp_html', 't': token, 'u': raw})
    body = urllib.request.urlopen(u, timeout=60).read().decode('utf-8', 'replace')
    if body.lstrip().startswith('{'): sys.exit('desk_serp_html: ' + body[:200])
    return body

async def shoot(html, out, marks, height):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1372, 'height': 896}, java_script_enabled=True, offline=True)
        pg = await ctx.new_page()
        await pg.set_content(html, wait_until='domcontentloaded', timeout=30000)
        await pg.wait_for_timeout(2500)
        found = []
        for m in marks:  # the result block whose link or cite text contains the mark (domain or name)
            box = await pg.evaluate('''(m) => { m = m.toLowerCase();
              for (const a of document.querySelectorAll('a[href], cite')) {
                const t = ((a.getAttribute('href') || '') + ' ' + a.textContent).toLowerCase();
                if (!t.includes(m) || /google\\./.test(a.getAttribute('href') || '') && !a.matches('cite')) continue;
                let el = a; for (let i = 0; i < 8 && el.parentElement; i++) { el = el.parentElement; const r = el.getBoundingClientRect(); if (r.height > 90 && r.width > 400) break; }
                const r = el.getBoundingClientRect(); if (r.width < 50) continue;
                return [Math.round(r.left - 6), Math.round(r.top + scrollY - 6), Math.round(r.right + 6), Math.round(r.bottom + scrollY + 6)]; }
              return null; }''', m)
            found.append({'text': m, 'box': box})
        full = await pg.evaluate('document.documentElement.scrollHeight')
        h = min(full, height)
        await pg.screenshot(path=out, type='jpeg', quality=90, clip={'x': 0, 'y': 0, 'width': 1372, 'height': h}, full_page=True)
        await b.close()
    if any(f['box'] for f in found):
        from PIL import Image, ImageDraw
        im = Image.open(out).convert('RGB'); d = ImageDraw.Draw(im)
        for f in found:
            if f['box']: d.rectangle(f['box'], outline=(220, 38, 38), width=5)
        im.save(out.replace('.jpg', '_marked.jpg'), quality=90)
    return {'out': out, 'width': 1372, 'height': h, 'marks': found}

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--token', required=True); a.add_argument('--raw', required=True); a.add_argument('--out', required=True)
    a.add_argument('--mark', action='append', default=[]); a.add_argument('--height', type=int, default=3000)
    x = a.parse_args()
    print(json.dumps(asyncio.run(shoot(fetch(x.token, x.raw), x.out, x.mark, x.height))))
