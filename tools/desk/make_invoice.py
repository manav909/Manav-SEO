# -*- coding: utf-8 -*-
"""US-style invoice + one-page scope for an Indi IT Solutions lead (Manav, 17 Dec 2026: "generating invoice their way").

Page 1: the invoice (number, date, Due on receipt, Bill to, one line item, total in USD, how to pay).
Page 2: the scope of work and terms the client is buying (from the US client closing kit).
Bank details are NEVER stored in this public repo: they come from the spec file at run time.

spec.json = {
  "out": "/path/Invoice_INV-2026-0001_KVX_Cabinetry.pdf",
  "number": "INV-2026-0001", "date": "2026-12-16",
  "from": {"name": "Indi IT Solutions", "lines": ["F 195, Phase 8B, Industrial Area", "Sector 74, Mohali, Punjab 140307, India"], "web": "indiit.com", "email": ""},
  "bill": {"business": "KVX Cabinetry", "person": "Andy Kaye", "lines": ["Santa Ana, CA"], "email": "", "site": "kvxcabinetry.com"},
  "item": {"name": "SEO and AI Foundation (one time)", "detail": "...", "amount": 350},
  "card": "https://... (a real card payment link, or omit)",
  "ach": {"bank": "...", "routing": "...", "account": "...", "name": "...", "type": "Checking"}   (US account details, or omit),
  "wire": {"beneficiary": "...", "bank": "...", "account": "...", "swift": "...", "branch": "..."}   (international wire, or omit),
  "scope": {"findings": ["...", "..."]}   (their own top fixes, optional),
  "paid": "2026-12-18"   (optional: prints PAID with the date, for the receipt)
}
python3 make_invoice.py spec.json"""
import json, sys, html, asyncio, datetime

def esc(x): return html.escape(str(x or ''))
def money(n): return '${:,.2f}'.format(float(n))
def nice(d): return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')

CSS = """
@page { size: Letter; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, Arial, sans-serif; color: #0f172a; font-size: 10.5pt; line-height: 1.45; }
.page { width: 8.5in; height: 11in; padding: 0.7in 0.75in; position: relative; page-break-after: always; }
.page:last-child { page-break-after: auto; }
.top { display: flex; justify-content: space-between; align-items: flex-start; }
.brand { font-weight: 800; font-size: 19pt; letter-spacing: -0.02em; color: #13203d; }
.brand small { display: block; font-weight: 500; font-size: 9pt; color: #475569; letter-spacing: 0; margin-top: 4px; line-height: 1.5; }
.title { text-align: right; }
.title h1 { margin: 0; font-size: 26pt; letter-spacing: 0.08em; color: #13203d; }
.meta { margin-top: 8px; font-size: 9.5pt; }
.meta td { padding: 1px 0 1px 14px; } .meta td:first-child { color: #64748b; text-align: right; }
.paid { display: inline-block; margin-top: 10px; border: 3px solid #16a34a; color: #16a34a; font-weight: 800; font-size: 15pt; padding: 4px 14px; border-radius: 6px; transform: rotate(-4deg); }
.parties { display: flex; gap: 40px; margin-top: 34px; }
.parties div { flex: 1; }
.lbl { font-size: 8pt; font-weight: 700; color: #64748b; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 5px; }
table.items { width: 100%; border-collapse: collapse; margin-top: 30px; }
table.items th { text-align: left; font-size: 8pt; letter-spacing: 0.1em; text-transform: uppercase; color: #64748b; border-bottom: 2px solid #13203d; padding: 8px 6px; }
table.items th.r, table.items td.r { text-align: right; white-space: nowrap; }
table.items td { padding: 12px 6px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
.iname { font-weight: 700; } .idet { color: #475569; font-size: 9.5pt; margin-top: 3px; }
.tot { margin-left: auto; width: 46%; margin-top: 14px; }
.tot div { display: flex; justify-content: space-between; padding: 5px 6px; }
.tot .big { border-top: 2px solid #13203d; margin-top: 4px; padding-top: 9px; font-weight: 800; font-size: 13pt; }
.due { margin-top: 6px; text-align: right; color: #475569; font-size: 9.5pt; }
.pay { margin-top: 30px; border: 1px solid #cbd5e1; border-radius: 10px; padding: 16px 18px; }
.pay h3 { margin: 0 0 10px; font-size: 11pt; }
.opt { display: flex; gap: 14px; margin-top: 10px; }
.opt .n { flex: 0 0 22px; height: 22px; border-radius: 50%; background: #13203d; color: #fff; font-weight: 700; font-size: 9pt; display: flex; align-items: center; justify-content: center; }
.kv { display: grid; grid-template-columns: 1.6in 1fr; gap: 2px 10px; margin-top: 4px; font-size: 9.5pt; }
.kv span:nth-child(odd) { color: #64748b; }
a.btn { display: inline-block; background: #4f46e5; color: #fff; text-decoration: none; font-weight: 700; padding: 6px 14px; border-radius: 6px; margin-top: 4px; }
.note { margin-top: 22px; color: #334155; font-size: 9.5pt; }
.foot { position: absolute; left: 0.75in; right: 0.75in; bottom: 0.55in; border-top: 1px solid #e2e8f0; padding-top: 8px; font-size: 8.5pt; color: #64748b; display: flex; justify-content: space-between; }
h2 { font-size: 16pt; margin: 0 0 4px; color: #13203d; }
.sub { color: #475569; margin-bottom: 18px; }
.sec { margin-top: 14px; } .sec b.h { display: block; font-size: 10.5pt; margin-bottom: 3px; color: #13203d; }
ul { margin: 2px 0 0; padding-left: 18px; } li { margin: 1px 0; }
"""

def build(spec):
    f, b, it = spec['from'], spec['bill'], spec['item']
    amt = float(it['amount'])
    fromlines = '<br>'.join(esc(x) for x in f.get('lines', []))
    contact = ' · '.join(x for x in [esc(f.get('web')), esc(f.get('email'))] if x)
    billlines = ''.join(f'<div>{esc(x)}</div>' for x in [b.get('person')] + b.get('lines', []) + [b.get('email'), b.get('site')] if x)
    opts, n = [], 0
    if spec.get('card'):
        n += 1; opts.append(f'<div class="opt"><div class="n">{n}</div><div><b>Pay by card</b> (Visa, Mastercard, Amex), takes a minute:<br><a class="btn" href="{esc(spec["card"])}">Pay {money(amt)} securely</a></div></div>')
    if spec.get('ach'):
        a = spec['ach']; n += 1
        opts.append(f'<div class="opt"><div class="n">{n}</div><div><b>Pay by bank transfer (ACH)</b> from your US bank, usually free:<div class="kv"><span>Account name</span><span>{esc(a["name"])}</span><span>Bank</span><span>{esc(a["bank"])}</span><span>Routing number</span><span>{esc(a["routing"])}</span><span>Account number</span><span>{esc(a["account"])}</span><span>Account type</span><span>{esc(a.get("type","Checking"))}</span></div></div></div>')
    if spec.get('wire'):
        w = spec['wire']; n += 1
        opts.append(f'<div class="opt"><div class="n">{n}</div><div><b>Pay by international wire</b>, sent in US dollars (USD):<div class="kv"><span>Beneficiary</span><span>{esc(w["beneficiary"])}</span><span>Bank</span><span>{esc(w["bank"])}</span><span>Account number</span><span>{esc(w["account"])}</span><span>SWIFT code</span><span>{esc(w["swift"])}</span>{"<span>Branch</span><span>"+esc(w["branch"])+"</span>" if w.get("branch") else ""}<span>Reference</span><span>{esc(spec["number"])}</span></div></div></div>')
    paid = f'<div class="paid">PAID {esc(nice(spec["paid"]))}</div>' if spec.get('paid') else ''
    finds = ''.join(f'<li>{esc(x)}</li>' for x in (spec.get('scope') or {}).get('findings', []))
    page1 = f"""<div class="page">
 <div class="top"><div class="brand">{esc(f['name'])}<small>{fromlines}{'<br>'+contact if contact else ''}</small></div>
  <div class="title"><h1>INVOICE</h1><table class="meta"><tr><td>Invoice number</td><td><b>{esc(spec['number'])}</b></td></tr><tr><td>Invoice date</td><td>{esc(nice(spec['date']))}</td></tr><tr><td>Due</td><td><b>On receipt</b></td></tr></table>{paid}</div></div>
 <div class="parties"><div><div class="lbl">Bill to</div><div style="font-weight:700">{esc(b['business'])}</div>{billlines}</div>
  <div><div class="lbl">Project</div><div style="font-weight:700">{esc(it['name'])}</div><div>Work starts within one business day of payment and is live on your site in 3 to 5 days. Scope and terms on page 2.</div></div></div>
 <table class="items"><tr><th>Description</th><th class="r">Qty</th><th class="r">Amount</th></tr>
  <tr><td><div class="iname">{esc(it['name'])}</div><div class="idet">{esc(it.get('detail',''))}</div></td><td class="r">1</td><td class="r">{money(amt)}</td></tr></table>
 <div class="tot"><div><span>Subtotal</span><span>{money(amt)}</span></div><div class="big"><span>Total due (USD)</span><span>{money(amt)}</span></div></div>
 <div class="due">One-time payment. No monthly fee, no automatic renewal.</div>
 {'<div class="pay"><h3>How to pay</h3>' + ''.join(opts) + '</div>' if opts else ''}
 <div class="note">Thank you for your business. Questions about this invoice? Reply on WhatsApp{(' or email ' + esc(f['email'])) if f.get('email') else ''} and we answer the same day.</div>
 <div class="foot"><span>{esc(f['name'])} · {esc(spec['number'])}</span><span>Page 1 of 2</span></div>
</div>"""
    page2 = f"""<div class="page">
 <h2>{esc(it['name'])}: scope of work</h2>
 <div class="sub">Prepared for {esc(b['business'])}{(', ' + esc(b['site'])) if b.get('site') else ''}, with invoice {esc(spec['number'])}.</div>
 {('<div class="sec"><b class="h">The fixes from your audit</b><ul>' + finds + '</ul></div>') if finds else ''}
 <div class="sec"><b class="h">What you get</b><ul>
  <li>A full audit of your website: what Google and AI assistants read today</li>
  <li>Keyword research for the services and places you want customers from</li>
  <li>New page titles, descriptions and headings on your key pages</li>
  <li>Descriptions (alt text) on your images, so Google can read them</li>
  <li>Broken links and wrong page addresses fixed</li>
  <li>Your sitemap and robots.txt set up and sent to Google</li>
  <li>Structured data (schema), so Google can show your business details</li>
  <li>Setup so AI assistants such as ChatGPT can read and cite your site</li>
  <li>A video walkthrough of every change on your live site, and a before and after report</li></ul></div>
 <div class="sec"><b class="h">Timeline</b><ul><li>Day 0: payment, then you share access to your site (about 10 minutes, we guide you)</li><li>Days 1 to 5: we make the changes on your live site, with a short update each working day</li><li>Day 5 at the latest: the walkthrough video and the report</li></ul></div>
 <div class="sec"><b class="h">Price</b>{money(amt)} USD, one time, paid before work starts. Anything beyond this scope is quoted in writing first; nothing is added without your yes.</div>
 <div class="sec"><b class="h">Our promise</b><ul><li>Before we start: change your mind and you get a full refund.</li><li>After delivery: if anything listed above is missing or not working, we fix it at no cost.</li><li>We do not promise rankings or a number of calls. Nobody honest can; Google decides. We promise the work above, done and shown to you.</li></ul></div>
 <div class="sec"><b class="h">Your site stays yours</b>Every change belongs to you. We use your access only for this work, never share your data, and you can remove our access the day we finish.</div>
 <div class="sec"><b class="h">Who we are</b>{esc(f['name'])}, {esc(', '.join(f.get('lines', [])[-1:]))}. Our team works US business hours.</div>
 <div class="foot"><span>{esc(f['name'])} · {esc(spec['number'])}</span><span>Page 2 of 2</span></div>
</div>"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{page1}{page2}</body></html>'

async def render(spec):
    from playwright.async_api import async_playwright
    doc = build(spec)
    assert '\u2014' not in doc and '\u2013' not in doc, 'no dashes'
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page()
        await pg.set_content(doc, wait_until='load')
        await pg.pdf(path=spec['out'], format='Letter', print_background=True)
        await br.close()
    print(json.dumps({'out': spec['out']}))

if __name__ == '__main__':
    asyncio.run(render(json.load(open(sys.argv[1]))))
