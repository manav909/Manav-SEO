"""Writes the leadership report PDF from the edition's pages (edition.pages): numbers them and prints 1600 x 900 landscape."""
import re
from common import wpath


def write(pages, out, extra_css=''):
    """pages: [html] in order. Numbers the pages, renders the PDF and returns the page count."""
    n = [0]
    def num(m): n[0] += 1; return f'{n[0]:02d}'
    body = re.sub('@@PN@@', num, ''.join(pages))
    html = f'<!doctype html><html><head><meta charset=utf-8><style>{extra_css}</style></head><body>{body}</body></html>'
    hp = wpath('pdf', 'report.html'); open(hp, 'w').write(html)
    import asyncio
    from playwright.async_api import async_playwright
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1600, 'height': 900})
            await pg.goto('file://' + hp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(1500)
            # nothing may run into the footer or off the page: shrink a page's content evenly when it is too tall or wide
            await pg.evaluate('''() => { for (const f of document.querySelectorAll('.ep .fit')) { const h = f.scrollHeight, w = f.scrollWidth;
                const z = Math.min(1, (900 - 84 - 74) / Math.max(1, h), (1600 - 192) / Math.max(1, w)); if (z < 0.999) f.style.zoom = z; } }''')
            await pg.wait_for_timeout(300)
            await pg.pdf(path=out, width='1600px', height='900px', print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
            await b.close()
    asyncio.run(go())
    return len(pages)
