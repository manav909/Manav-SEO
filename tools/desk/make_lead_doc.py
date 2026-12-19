"""Personal lead picture (1080x1350 PNG, fits WhatsApp) or PDF (US Letter, 1 to 2 pages), from a JSON spec.
Same look as the lead videos, so everything a lead gets reads as one family.

spec = {
  "fmt": "png" | "pdf", "out": "/tmp/x.png", "label": "Made for KVX Cabinetry", "date": "16 Dec 2026",
  "foot": "Reply on WhatsApp", "shot": "/path/screenshot.jpg" (optional, PDF and picture title area),
  "kicker": "...", "title": "... <em>words</em> ...", "sub": "...",
  "blocks": [
    {"type": "rank", "kicker": "...", "title": "...", "rows": [[pos, name, rating, reviews, note]], "flag": "..."},
    {"type": "list", "kicker": "...", "title": "...", "items": ["..."], "bad": true},
    {"type": "text", "kicker": "...", "title": "...", "text": "..."},
    {"type": "cta", "title": "...", "cta": "...", "fine": "..."}
  ]
}
Run: python3 make_lead_doc.py spec.json   (needs: pip install playwright; python3 -m playwright install chromium)
Exits with an error if a picture overflows 1350 px or a PDF runs past 2 pages (5 with "kind": "proposal"), so nothing goes out cut off."""
import asyncio, base64, json, subprocess, sys, html as H
from playwright.async_api import async_playwright

DARK = """*{box-sizing:border-box;margin:0}body{width:1080px;min-height:1350px;font-family:Inter,Arial,sans-serif;background:#13203d;color:#fff;padding:120px 72px 120px;position:relative;display:flex;flex-direction:column;justify-content:center}
.lab{position:absolute;top:48px;left:72px;right:72px;display:flex;justify-content:space-between;font:700 22px Inter,Arial;color:#a5b4fc;letter-spacing:1px;text-transform:uppercase}.lab span{color:#8e9ab5}
.k{color:#a5b4fc;font:700 24px Inter,Arial;letter-spacing:2px;text-transform:uppercase;margin-bottom:14px}
h1{font:800 54px/1.12 Inter,Arial;letter-spacing:-1px}h1 em{font-style:normal;color:#a5b4fc}h2{font:800 38px/1.15 Inter,Arial;margin-bottom:6px}
.s{font:500 28px/1.4 Inter,Arial;color:#c9d2e6;margin-top:16px}
.blk{margin-top:38px}
.shot{margin-top:28px;border-radius:20px;overflow:hidden;border:3px solid rgba(255,255,255,.15)}.shot img{display:block;width:100%;max-height:420px;object-fit:cover;object-position:top}
.row{display:flex;align-items:center;gap:18px;background:rgba(255,255,255,.07);border-radius:16px;padding:14px 20px;margin-top:10px;font:600 26px/1.25 Inter,Arial}
.row b{flex:none;width:46px;height:46px;border-radius:50%;background:#4f46e5;font:800 22px/46px Inter,Arial;text-align:center}.row .n{flex:1}.row .r{flex:none;color:#fcd34d;font:700 22px Inter,Arial}.row .r small{color:#8e9ab5;font-weight:500}
.row.hi{background:rgba(37,211,102,.16);border:2px solid #25d366}.row .note{display:block;font:500 19px Inter,Arial;color:#8fe3b0;margin-top:3px}
.flag{margin-top:16px;background:#3f1d1d;border:2px solid #ff7b72;color:#ffd1cc;border-radius:16px;padding:16px 22px;font:700 27px/1.3 Inter,Arial}
.li{display:flex;gap:18px;align-items:flex-start;font:600 28px/1.3 Inter,Arial;margin-top:16px}.li i{flex:none;width:44px;height:44px;border-radius:50%;background:#4f46e5;font:700 22px/44px Inter,Arial;text-align:center;font-style:normal}
.li.bad i{background:#c62828}.tx{font:500 27px/1.45 Inter,Arial;color:#dfe5f2;margin-top:10px}
.cta{background:#25d366;color:#04220f;border-radius:22px;padding:24px 30px;font:800 32px/1.25 Inter,Arial;margin-top:18px}
.fine{font:500 20px/1.4 Inter,Arial;color:#8e9ab5;margin-top:16px}
.foot{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;font:700 22px Inter,Arial}.foot span{color:#a5b4fc;font-weight:500}"""

LIGHT = """*{box-sizing:border-box;margin:0}@page{size:Letter;margin:0.5in 0.55in}body{font-family:Inter,Arial,sans-serif;color:#13203d;font-size:12.5pt;line-height:1.45}
.top{background:#13203d;color:#fff;border-radius:14px;padding:22px 26px}.lab{display:flex;justify-content:space-between;font:700 9pt Inter,Arial;letter-spacing:1px;text-transform:uppercase;color:#a5b4fc}.lab span{color:#c9d2e6}
.top .k{color:#a5b4fc}.k{font:700 9pt Inter,Arial;letter-spacing:1.5px;text-transform:uppercase;color:#4f46e5;margin:10px 0 4px}
h1{font:800 22pt/1.15 Inter,Arial;letter-spacing:-.3px}h1 em{font-style:normal;color:#a5b4fc}h2{font:800 14.5pt/1.2 Inter,Arial;margin-bottom:4px}
.s{font-size:11.5pt;color:#c9d2e6;margin-top:6px}
.shot{margin-top:14px;border-radius:10px;overflow:hidden;border:1px solid #d6dbe8}.shot img{display:block;width:100%;max-height:3.1in;object-fit:cover;object-position:top}
.blk{margin-top:16px;border:1px solid #e3e7f0;border-radius:12px;padding:14px 18px;break-inside:avoid;page-break-inside:avoid}
.row{display:flex;align-items:center;gap:10px;border-bottom:1px solid #eef1f6;padding:6px 0;font-weight:600}.row:last-child{border-bottom:0}
.row b{flex:none;width:24px;height:24px;border-radius:50%;background:#4f46e5;color:#fff;font:800 10pt/24px Inter,Arial;text-align:center}.row .n{flex:1}.row .r{flex:none;color:#a16207;font-weight:700}.row .r small{color:#667085;font-weight:500}
.row.hi .n{color:#15803d}.row .note{display:block;font:500 9.5pt Inter,Arial;color:#15803d}
.flag{margin-top:8px;background:#fdecec;border:1px solid #f3a6a0;color:#8a1c12;border-radius:10px;padding:8px 12px;font-weight:700}
.li{display:flex;gap:10px;margin-top:7px}.li i{flex:none;width:20px;height:20px;border-radius:50%;background:#4f46e5;color:#fff;font:700 10pt/20px Inter,Arial;text-align:center;font-style:normal;margin-top:2px}.li.bad i{background:#c62828}
.tx{margin-top:4px;color:#344054}
.cta{background:#25d366;color:#04220f;border-radius:12px;padding:12px 16px;font:800 13pt/1.3 Inter,Arial;margin-top:8px}
.fine{font-size:9pt;color:#667085;margin-top:8px}.foot{margin-top:16px;display:flex;justify-content:space-between;font:700 9.5pt Inter,Arial;color:#13203d}.foot span{color:#4f46e5;font-weight:500}"""


def esc(x):
    return H.escape(str(x))


def img64(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()


def block(b):
    head = (f"<div class=k>{esc(b['kicker'])}</div>" if b.get("kicker") else "") + (f"<h2>{b['title']}</h2>" if b.get("title") else "")
    t = b["type"]
    if t == "rank":
        rows = []
        for r in b["rows"]:
            pos, name, rat, rev, note = (list(r) + [""] * 5)[:5]
            stars = f"<div class=r>{esc(rat)} &#9733; <small>({esc(rev)})</small></div>" if rat not in ("", None) else ""
            rows.append(f"<div class='row{' hi' if note else ''}'><b>{esc(pos)}</b><div class=n>{esc(name)}{'<span class=note>' + esc(note) + '</span>' if note else ''}</div>{stars}</div>")
        return head + "".join(rows) + (f"<div class=flag>{esc(b['flag'])}</div>" if b.get("flag") else "")
    if t == "list":
        mark = "!" if b.get("bad") else "&#10003;"
        return head + "".join(f"<div class='li{' bad' if b.get('bad') else ''}'><i>{mark}</i><div>{esc(x)}</div></div>" for x in b["items"])
    if t == "text":
        return head + f"<div class=tx>{esc(b['text'])}</div>"
    if t == "cta":
        return head + f"<div class=cta>{esc(b['cta'])}</div>" + (f"<div class=fine>{esc(b['fine'])}</div>" if b.get("fine") else "")
    raise SystemExit("unknown block type " + t)


def html(spec):
    dark = spec["fmt"] == "png"
    shot = f"<div class=shot><img src='{img64(spec['shot'])}'></div>" if spec.get("shot") else ""
    lab = f"<div class=lab>{esc(spec['label'])}<span>{esc(spec.get('date', ''))}</span></div>"
    top = (f"<div class=k>{esc(spec['kicker'])}</div>" if spec.get("kicker") else "") + f"<h1>{spec['title']}</h1>" + (f"<div class=s>{esc(spec['sub'])}</div>" if spec.get("sub") else "")
    blocks = "".join(f"<div class=blk>{block(b)}</div>" for b in spec.get("blocks", []))
    foot = f"<div class=foot>{esc(spec.get('brand', 'Indi IT Solutions'))}<span>{esc(spec.get('foot', 'Reply on WhatsApp' if spec.get('brand', 'Indi IT Solutions') == 'Indi IT Solutions' else ''))}</span></div>"
    if dark:
        return f"<html><head><meta charset=utf-8><style>{DARK}</style></head><body>{lab}{top}{shot}{blocks}{foot}</body></html>"
    return f"<html><head><meta charset=utf-8><style>{LIGHT}</style></head><body><div class=top>{lab}{top}</div>{shot}{blocks}{foot}</body></html>"


async def main(path):
    spec = json.load(open(path))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if spec["fmt"] == "png":
            pg = await b.new_page(viewport={"width": 1080, "height": 1350})
            await pg.set_content(html(spec))
            await pg.wait_for_timeout(300)
            h = await pg.evaluate("document.documentElement.scrollHeight")
            if h > 1352:
                raise SystemExit(f"Picture is {h}px tall, over 1350: shorten the text or drop a block")
            await pg.screenshot(path=spec["out"], clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
        else:
            pg = await b.new_page()
            await pg.set_content(html(spec))
            await pg.wait_for_timeout(300)
            await pg.pdf(path=spec["out"], format="Letter", print_background=True, prefer_css_page_size=True)
            n = int(next(l.split()[-1] for l in subprocess.run(["pdfinfo", spec["out"]], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")))
            cap = 5 if spec.get("kind") == "proposal" else 2  # the living proposal may run 3 to 5 pages (README)
            if n > cap:
                raise SystemExit(f"PDF has {n} pages, over {cap}: shorten it")
        await b.close()
    print(spec["out"])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
