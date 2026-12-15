# SEO Season research section builder (seoseason.com/research).
# Writes static pages into public/research/. Run: python3 sites/_src/seoseason-research/build.py
# Rules: every figure comes from its source page as read on the "checked" date; no dashes anywhere;
# research pages carry no sales push (one quiet audit link in the footer only).
import html, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(ROOT, "..", "..", "..", "public", "research"))
SITE = "https://seoseason.com"
CHECKED = "2026-12-15"
CHECKED_TXT = "15 December 2026"

SOURCES = {
    "BL": dict(name="BrightLocal, Local Consumer Review Survey 2026",
               url="https://www.brightlocal.com/research/local-consumer-review-survey/",
               when="2026", sample="1,002 US adult consumers, online panel via SurveyMonkey"),
    "BLAI": dict(name="BrightLocal, Local AI Visibility Study",
                 url="https://www.brightlocal.com/research/local-ai-visibility-study/",
                 when="published 16 Sep 2026", sample="about 200,000 non-branded local prompts for about 1,300 business locations on ChatGPT, Google AI Mode and AI Overviews, over 60 days"),
    "SOCI": dict(name="SOCi, 2026 Local Visibility Index (as reported by Search Engine Land)",
                 url="https://searchengineland.com/ai-local-visibility-report-2026-468085",
                 when="reported 28 Jan 2026", sample="nearly 350,000 locations of 2,751 multi-location brands"),
    "INS": dict(name="Insites, 2026 AI Visibility Report",
                url="https://insites.com/what-ai-uses-to-choose-local-businesses-and-what-it-ignores",
                when="published 5 May 2026", sample="10,000 local businesses on ChatGPT and Perplexity, over 200 signals"),
    "LF": dict(name="Local Falcon, The State of Local AI Search Report",
               url="https://www.localfalcon.com/research/the-state-of-local-ai-search-report",
               when="published 26 Nov 2026", sample="90,000 'near me' searches in the 100 largest US cities, run 24 Nov 2026 on Google Maps, AI Overviews, AI Mode, ChatGPT and Gemini"),
    "PEW": dict(name="Pew Research Center, Google users are less likely to click on links when an AI summary appears",
                url="https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/",
                when="published 22 Jul 2025", sample="browsing data of 900 US adults, 68,879 Google searches in March 2025"),
    "AH": dict(name="Ahrefs, Update: AI Overviews Reduce Clicks by 58%",
               url="https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/",
               when="published 4 Feb 2026", sample="300,000 keywords, click data for December 2023 and December 2025"),
}

# (number, statement, source key)
SECTIONS = [
  ("choose", "How people choose a local business", [
    ("97%", "of US consumers read reviews when choosing a local business.", "BL"),
    ("41%", "always read reviews when browsing for a business, up from 29% the year before.", "BL"),
    ("45%", "now use ChatGPT or other AI tools for local recommendations, up from 6%. AI is the third most used source.", "BL"),
    ("71%", "use Google to read reviews, down from 83% in 2025.", "BL"),
    ("27%", "use Apple Maps for reviews, up from 14%.", "BL"),
    ("6 sites", "is how many review sites the average consumer uses.", "BL"),
    ("85%", "are more likely to use a business after reading positive reviews.", "BL"),
    ("40%", "trust AI tools to recommend a business, and 42% trust those recommendations as much as reviews.", "BL"),
  ]),
  ("reviews", "Reviews: rating, count, recency and replies", [
    ("68%", "will only use a business rated 4 stars or more, up from 55%.", "BL"),
    ("31%", "will only use a business rated 4.5 stars or more, up from 17%.", "BL"),
    ("47%", "will not use a business with fewer than 20 reviews.", "BL"),
    ("74%", "only care about reviews written in the last three months.", "BL"),
    ("89%", "expect the owner to reply to reviews.", "BL"),
    ("80%", "are likely to use a business that replies to all reviews; 42% are unlikely to use one that never replies.", "BL"),
    ("50%", "are put off by template or generic replies.", "BL"),
    ("81%", "expect a reply within a week; 19% expect one the same day.", "BL"),
    ("78%", "were asked to leave a review in the last 12 months.", "BL"),
    ("82%", "read AI summaries of reviews.", "BL"),
  ]),
  ("ai-vs-maps", "AI recommendations versus Google Maps", [
    ("1.2%", "of locations were recommended by ChatGPT, against 11% by Gemini, 7.4% by Perplexity. In Google's local 3-pack, locations appeared 35.9% of the time.", "SOCI"),
    ("64.6%", "of businesses in Google Maps' top 20 were not named by any AI tool. For small businesses it was 66.8%, for chains 44.3%.", "LF"),
    ("76.9%", "of small businesses ranked 1st on Google Maps were recommended by AI tools, against 19.8% of those ranked 11th to 20th.", "LF"),
    ("87%", "of Google AI Overviews' picks were in Google Maps' top 20. ChatGPT: 72%. AI Mode: 71%. Gemini: 35%.", "LF"),
    ("20 vs 4", "businesses per search: Google Maps lists 20, ChatGPT names 4.0 on average, AI Overviews 3.2.", "LF"),
    ("66%", "of searches on Google Maps mentioned the tracked business, against 38% on AI Overviews, 33% on ChatGPT and 32% on AI Mode.", "BLAI"),
    ("About half", "the time, a business named once by an AI tool came back when the same search was run again. Repeat answers overlapped only 20% to 33%.", "BLAI"),
    ("3.5x", "more often recommended by AI: businesses that appear in Google's local pack, against those that do not.", "INS"),
    ("68%", "accuracy of business details on ChatGPT and Perplexity, against 100% on Gemini, which draws on Google Maps.", "SOCI"),
    ("55%", "of businesses had accurate details in AI answers, although 93% were known to at least one AI tool.", "INS"),
  ]),
  ("signals", "What AI tools look at", [
    ("133 vs 11", "Google reviews on average: businesses found by both ChatGPT and Perplexity, against businesses invisible to AI.", "INS"),
    ("53.3% vs 7.7%", "of small businesses recommended by AI: those with 1,000 or more reviews, against those with none.", "LF"),
    ("41.0% vs 24.0%", "recommended: businesses rated 4.5 to 4.9 stars, against those under 4.0. A perfect 5.0 did worse, at 30.5%.", "LF"),
    ("36.6% vs 16.7%", "recommended: businesses with a website on their Google profile, against those without.", "LF"),
    ("43.5% vs 27.1%", "recommended: businesses with 4 or more Google categories, against those with one.", "LF"),
    ("44.9%", "of the sources AI tools cited were the business's own website, the largest single source type.", "LF"),
    ("93%", "of the unique websites cited by AI tools for local searches were business websites.", "BLAI"),
    ("28.5%", "of all AI citations pointed to Google Business Profile, the largest single source.", "BLAI"),
    ("Over 2x", "the number of pages on average: businesses visible to AI, against invisible ones. Sites not recently updated were much less likely to appear.", "INS"),
    ("No link", "found between AI visibility and Core Web Vitals, page speed, structured data, llms.txt or FAQ schema.", "INS"),
    ("90%", "of ChatGPT's local scans cited Yellow Pages; Cylex 54%, Birdeye 48%, BBB 37%.", "LF"),
    ("72.7%", "of therapists, 72.6% of contractors and 72.6% of landscapers in Google Maps' top 20 were invisible to AI tools.", "LF"),
  ]),
  ("clicks", "Clicks when AI answers the question", [
    ("8% vs 15%", "of Google visits led to a click on a normal result when an AI summary appeared, against visits without one.", "PEW"),
    ("1%", "of visits with an AI summary led to a click on a link inside the summary.", "PEW"),
    ("26% vs 16%", "of searches ended the browsing session: pages with an AI summary, against pages without.", "PEW"),
    ("18%", "of Google searches in March 2025 produced an AI summary.", "PEW"),
    ("58%", "lower average click rate for the top result when an AI Overview appears (December 2025 data), up from 34.5% in the earlier study.", "AH"),
  ]),
]

MEANS = [
    ("Win Google Maps first.", "Every study points the same way: AI tools mostly pick from the businesses Google Maps already ranks. A top 3 Maps spot is still the surest road into AI answers."),
    ("Keep reviews coming, recent and answered.", "Volume, a rating between 4.5 and 4.9, reviews from the last three months and real (not template) replies show up in both buyer choices and AI picks."),
    ("Complete the Google profile.", "Add the website link, every category that truly fits, hours and services. Profiles with a website and several categories were recommended far more often."),
    ("Give your own website depth and keep it current.", "The business website is the source AI tools cite most. More pages that answer real questions, kept up to date, beat technical tweaks."),
    ("Make every listing match.", "AI tools read Yellow Pages, Yelp, BBB and industry directories. Wrong or mismatched details are a common reason AI tools describe a business wrongly."),
    ("Do not chase shortcuts.", "In the largest study, speed scores, structured data and llms.txt showed no link to AI visibility. Spend the time on reviews, the profile and the website."),
]

FAQ = [
    ("What percentage of consumers read online reviews for local businesses?", "97% of US consumers read reviews for local businesses, according to BrightLocal's Local Consumer Review Survey 2026, and 41% always read them when browsing."),
    ("How many people use ChatGPT to find local businesses?", "45% of US consumers used ChatGPT or other AI tools for local recommendations in BrightLocal's 2026 survey, up from 6% the year before, making AI the third most used source."),
    ("Does ChatGPT recommend businesses that rank on Google Maps?", "Mostly, yes. In Local Falcon's November 2026 study, 72% of ChatGPT's local recommendations were businesses in Google Maps' top 20, and 76.9% of small businesses ranked first on Maps were recommended by AI tools."),
    ("How many reviews does a business need to be recommended by AI?", "There is no fixed number, but more helps. Insites found that businesses found by both ChatGPT and Perplexity averaged 133 Google reviews, against 11 for businesses invisible to AI."),
    ("Can I use these statistics on my website or in my article?", "Yes. Every statistic is free to use. Please name the original source and link to this page, so your readers can find the source and the date."),
]

CSS = """
@font-face{font-family:"Bebas Neue";src:url(/offer/fonts/bebas-neue.woff2) format("woff2");font-display:swap}
@font-face{font-family:"DM Sans";src:url(/offer/fonts/dm-sans.woff2) format("woff2");font-weight:100 1000;font-display:swap}
:root{--night:#020515;--blue:#0068FF;--cyan:#009DFF;--green:#16C784;--ink:#0B1530;--mute:#56627A;--paper:#F5F8FC;--line:#DCE3EE}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:17px/1.6 "DM Sans",system-ui,sans-serif;color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}
a{color:var(--blue)}a:hover{color:#0047B3}
.nav{background:var(--night);border-bottom:1px solid rgba(255,255,255,.08)}
.nw{max-width:1120px;margin:0 auto;padding:0 22px;height:64px;display:flex;align-items:center;gap:18px}
.logo{display:inline-flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-size:20px;letter-spacing:-.02em}
.logo svg{width:30px;height:30px}.logo b{font-weight:800}
.nav ul{margin:0 0 0 auto;padding:0;list-style:none;display:flex;gap:22px}
.nav ul a{color:#C9D3E0;text-decoration:none;font-size:15px}.nav ul a:hover,.nav ul a[aria-current]{color:#fff}
.hero{background:radial-gradient(70% 140% at 100% 0%,rgba(0,104,255,.35),transparent 60%),var(--night);color:#fff;padding:52px 22px 46px}
.hw{max-width:1120px;margin:0 auto}
.crumb{font-size:14px;color:#9FB0C6;margin:0 0 14px}.crumb a{color:#9FB0C6}
h1{font:400 clamp(40px,6vw,66px)/1 "Bebas Neue",Impact,sans-serif;letter-spacing:.01em;margin:0 0 16px}
.hero p.lead{font-size:19px;color:#D6DEEA;max-width:760px;margin:0 0 18px}
.meta{font-size:14px;color:#9FB0C6;display:flex;flex-wrap:wrap;gap:6px 18px}.meta b{color:#fff;font-weight:600}
main{max-width:1120px;margin:0 auto;padding:36px 22px 20px}
.keys{background:#fff;border:1px solid var(--line);border-left:5px solid var(--blue);border-radius:14px;padding:20px 24px;margin:0 0 34px}
.keys h2{font-size:20px;margin:0 0 8px}.keys ul{margin:0;padding-left:20px}.keys li{margin:6px 0}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 34px;padding:0;list-style:none}
.toc a{display:inline-block;padding:7px 14px;border:1px solid var(--line);border-radius:999px;background:#fff;text-decoration:none;color:var(--ink);font-size:15px}
.toc a:hover{border-color:var(--blue);color:var(--blue)}
section{margin:0 0 42px;scroll-margin-top:16px}
h2.sec{font:400 clamp(30px,4vw,40px)/1.05 "Bebas Neue",Impact,sans-serif;letter-spacing:.01em;margin:0 0 16px;color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
@media (min-width:960px){.grid{grid-template-columns:repeat(3,1fr)}.stat.wide{grid-column:span 2}.stat.wide .n{font-size:52px}}
.stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px;display:flex;flex-direction:column;gap:8px}
.stat .n{font:400 40px/1 "Bebas Neue",Impact,sans-serif;color:var(--blue);letter-spacing:.01em}
.stat p{margin:0;font-size:16px}
.stat .src{margin-top:auto;font-size:13px;color:var(--mute)}.stat .src a{color:var(--mute)}
.means{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px;counter-reset:m}
.means div{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px 18px 62px;position:relative}
.means div:before{counter-increment:m;content:counter(m);position:absolute;left:18px;top:16px;width:30px;height:30px;border-radius:50%;background:var(--green);color:#fff;font-weight:700;display:grid;place-items:center;font-size:15px}
.means h3{margin:0 0 4px;font-size:17px}.means p{margin:0;font-size:15.5px;color:#2B3650}
.note{font-size:14px;color:var(--mute);margin:10px 0 0}
.cite{background:var(--night);color:#E3EAF4;border-radius:14px;padding:20px 22px}
.cite h2{color:#fff;font-size:20px;margin:0 0 6px}.cite p{margin:0 0 10px;font-size:15px}
.cite code{display:block;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:10px;padding:12px 14px;font:14px/1.5 ui-monospace,Menlo,monospace;color:#fff;white-space:pre-wrap;word-break:break-word}
.cite button{margin-top:10px;background:var(--blue);color:#fff;border:0;border-radius:999px;padding:9px 18px;font:600 15px "DM Sans",sans-serif;cursor:pointer}
.cite button:hover{background:#0056D7}
.srcs{padding-left:20px}.srcs li{margin:8px 0;font-size:15.5px}.srcs span{color:var(--mute)}
details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:0 0 10px}
summary{cursor:pointer;font-weight:600}details p{margin:10px 0 0}
.studies{display:grid;gap:14px}
.study{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 24px;text-decoration:none;color:var(--ink)}
.study:hover{border-color:var(--blue)}.study h2{margin:0 0 6px;font-size:22px}.study p{margin:0;color:#2B3650}.study small{color:var(--mute)}
.soon{border-style:dashed;background:transparent}
footer{background:var(--night);color:#9FB0C6;margin-top:40px}
.fw{max-width:1120px;margin:0 auto;padding:28px 22px;display:flex;flex-wrap:wrap;gap:10px 28px;align-items:center;font-size:14.5px}
footer a{color:#C9D3E0}footer .sp{margin-left:auto}
@media (max-width:640px){.nav ul{gap:14px}.nav ul li.hide{display:none}.hero{padding:38px 18px 34px}main{padding:28px 16px 10px}.stat .n{font-size:36px}footer .sp{margin-left:0}}
"""

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="a" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#1F5BFF"/>'
        '<stop offset="1" stop-color="#5CCBFF"/></linearGradient><linearGradient id="b" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#16C784"/>'
        '<stop offset="1" stop-color="#8CF5C8"/></linearGradient></defs><path d="M54 10C54 30 42 34 28 34C28 20 36 10 54 10Z" fill="url(#a)"/>'
        '<path d="M10 54C10 34 22 30 36 30C36 44 28 54 10 54Z" fill="url(#b)"/></svg>')

def e(s): return html.escape(s, quote=True)

def page(path, title, desc, body, ld, og_img, current):
    url = SITE + path
    nav = (f'<header class="nav"><div class="nw"><a class="logo" href="{SITE}/">{LOGO}<span><b>SEO</b> Season</span></a>'
           f'<ul><li><a href="/research"{" aria-current=\"page\"" if current == "research" else ""}>Research</a></li>'
           f'<li class="hide"><a href="/offer">Free SEO audit</a></li></ul></div></header>')
    foot = ('<footer><div class="fw"><span>&copy; 2026 SEO Season. Intelligence-led SEO, GEO and AEO.</span>'
            '<a href="/research">Research</a><a href="/offer">Free SEO audit</a>'
            '<a href="https://www.businesssanta.com/">Business Santa</a><span class="sp">Data checked against each original source.</span></div></footer>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}{og_img}">
<meta name="theme-color" content="#020515">
<link rel="icon" href="/offer/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/offer/fonts/bebas-neue.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/offer/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{nav}
{body}
{foot}
</body>
</html>
"""

def src_link(k):
    s = SOURCES[k]
    return f'<a href="{e(s["url"])}" rel="noopener" target="_blank">{e(s["name"].split(",")[0])}</a>, {e(s["when"])}'

def build_stats():
    path = "/research/local-search-statistics"
    title = "Local Search Statistics 2027: 45 Facts on Reviews, Google Maps and AI"
    total = sum(len(s[2]) for s in SECTIONS)
    assert total == 45, total
    desc = ("45 local search statistics for 2027 from 7 studies: how people choose local businesses, reviews, "
            "Google Maps versus ChatGPT and AI Overviews, and what AI tools look at. Every figure sourced and dated.")
    keys = [
        "45% of US consumers now use ChatGPT or other AI tools for local recommendations, up from 6% (BrightLocal).",
        "AI tools mostly pick from Google Maps: 72% of ChatGPT's local picks were in the Maps top 20 (Local Falcon).",
        "Yet 64.6% of businesses in the Maps top 20 were named by no AI tool at all (Local Falcon).",
        "Reviews are the clearest signal: 133 Google reviews on average for businesses AI finds, 11 for those it misses (Insites).",
        "Technical tricks did not matter: no link between AI visibility and speed scores, structured data or llms.txt (Insites).",
    ]
    body = [f'<div class="hero"><div class="hw"><p class="crumb"><a href="/">SEO Season</a> / <a href="/research">Research</a> / Local search statistics</p>'
            f'<h1>Local search statistics 2027</h1>'
            f'<p class="lead">{total} facts on how people choose local businesses, what reviews do, and how Google Maps and AI tools such as ChatGPT decide which business to show. Each one is taken from its original study, with the source and date beside it.</p>'
            f'<p class="meta"><span>By <b>SEO Season Research</b></span><span>Facts checked: <b>{CHECKED_TXT}</b></span><span>Sources: <b>7 studies</b></span><span>Updated every month</span></p></div></div>',
            '<main>',
            '<div class="keys"><h2>The short version</h2><ul>' + "".join(f"<li>{e(k)}</li>" for k in keys) + '</ul></div>',
            '<ul class="toc">' + "".join(f'<li><a href="#{sid}">{e(name)}</a></li>' for sid, name, _ in SECTIONS) +
            '<li><a href="#what-it-means">What it means</a></li><li><a href="#sources">Sources and method</a></li></ul>']
    for sid, name, stats in SECTIONS:
        body.append(f'<section id="{sid}"><h2 class="sec">{e(name)}</h2><div class="grid">')
        # fill the 3-column grid with no empty cells: widen the first card (and the last when one cell would be left)
        wide = {0} if len(stats) % 3 == 2 else ({0, len(stats) - 1} if len(stats) % 3 == 1 else set())
        for i, (n, text, k) in enumerate(stats):
            cls = "stat wide" if i in wide else "stat"
            body.append(f'<div class="{cls}"><span class="n">{e(n)}</span><p>{e(text)}</p><span class="src">Source: {src_link(k)}</span></div>')
        body.append('</div></section>')
    body.append('<section id="what-it-means"><h2 class="sec">What it means for a local business</h2><div class="means">' +
                "".join(f'<div><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in MEANS) +
                '</div><p class="note">This part is SEO Season\'s reading of the studies above, not a finding of any one study.</p></section>')
    cite_txt = f"SEO Season Research. Local search statistics 2027. Updated {CHECKED_TXT}. {SITE}{path}"
    body.append('<section id="cite"><div class="cite"><h2>Use these statistics</h2>'
                '<p>Every figure here is free to use in your article, deck or report. Please name the original study and link to this page, so readers can check the source and the date.</p>'
                f'<code id="ct">{e(cite_txt)}</code>'
                '<button type="button" id="cb">Copy citation</button></div></section>')
    body.append('<section id="sources"><h2 class="sec">Sources and method</h2>'
                f'<p>We read each study on its own page on {CHECKED_TXT} and copied only figures the page states, in our own words. Where a study compares with an earlier year, the earlier figure is the study\'s own. Survey figures describe the people asked; tracking studies describe the searches they ran. We recheck every figure each month and add new studies as they come out.</p><ol class="srcs">' +
                "".join(f'<li><a href="{e(s["url"])}" rel="noopener" target="_blank">{e(s["name"])}</a> <span>({e(s["when"])}; {e(s["sample"])})</span></li>' for s in SOURCES.values()) +
                '</ol></section>')
    body.append('<section id="faq"><h2 class="sec">Questions</h2>' +
                "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ) + '</section>')
    body.append('</main><script>document.getElementById("cb").addEventListener("click",function(){var t=document.getElementById("ct").textContent,b=this;'
                'navigator.clipboard&&navigator.clipboard.writeText(t).then(function(){b.textContent="Copied";setTimeout(function(){b.textContent="Copy citation"},1800)})});</script>')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": SITE + path + "#article", "headline": "Local search statistics 2027",
         "description": desc, "url": SITE + path, "datePublished": CHECKED, "dateModified": CHECKED,
         "author": {"@type": "Organization", "name": "SEO Season Research", "url": SITE + "/research"},
         "publisher": {"@id": SITE + "/#org"}, "image": SITE + "/research/img/local-search-statistics.jpg",
         "isPartOf": {"@id": SITE + "/#site"}, "inLanguage": "en",
         "citation": [{"@type": "CreativeWork", "name": s["name"], "url": s["url"]} for s in SOURCES.values()]},
        {"@type": "Organization", "@id": SITE + "/#org", "name": "SEO Season", "url": SITE + "/", "logo": SITE + "/offer/img/icon-512.png"},
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "SEO Season"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SEO Season", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Research", "item": SITE + "/research"},
            {"@type": "ListItem", "position": 3, "name": "Local search statistics 2027", "item": SITE + path}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]}
    return path, page(path, title + " | SEO Season", desc, "\n".join(body), ld, "/research/img/local-search-statistics.jpg", "stats")

def build_hub():
    path = "/research"
    title = "SEO Season Research: Local Search and AI Search Data"
    desc = "Free research from SEO Season on local search, Google Maps and AI answers: statistics and studies, every figure sourced, dated and free to cite."
    body = ('<div class="hero"><div class="hw"><p class="crumb"><a href="/">SEO Season</a> / Research</p>'
            '<h1>SEO Season Research</h1>'
            '<p class="lead">Data on how people find local businesses on Google, Google Maps and AI answers such as ChatGPT. Every figure is sourced and dated, and everything here is free to cite with a link.</p></div></div>'
            '<main><div class="studies">'
            f'<a class="study" href="/research/local-search-statistics"><small>Statistics &middot; updated {CHECKED_TXT}</small><h2>Local search statistics 2027</h2>'
            '<p>45 facts from 7 studies on reviews, Google Maps and AI recommendations, each with its source and date.</p></a>'
            '<div class="study soon"><small>In progress</small><h2>SEO Season Local Search Report</h2>'
            '<p>Our own study of which US local businesses AI tools recommend, by industry and city. Published when the data is complete and checked.</p></div>'
            '</div></main>')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": SITE + path + "#page", "url": SITE + path, "name": "SEO Season Research", "description": desc,
         "isPartOf": {"@id": SITE + "/#site"}, "inLanguage": "en",
         "hasPart": [{"@type": "Article", "name": "Local search statistics 2027", "url": SITE + "/research/local-search-statistics"}]},
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "SEO Season"}]}
    return path, page(path, title, desc, body, ld, "/research/img/local-search-statistics.jpg", "research")

def write(path, text):
    assert "—" not in text and "–" not in text, "dash found in " + path
    d = os.path.join(OUT, path.replace("/research", "").strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f: f.write(text)

if __name__ == "__main__":
    for p, t in (build_hub(), build_stats()): write(p, t)
    print("research pages written to", OUT)
