# Indi IT sales desk: personal lead video

`make_lead_video.py spec.json` builds a spoken, labelled video for one lead (1080x1350, H.264, AAC).

Setup in a fresh cloud session:

```
pip install --break-system-packages -q kokoro-onnx soundfile playwright
python3 -m playwright install chromium   # only if Chromium is missing
mkdir -p /tmp/tts && cd /tmp/tts
curl -sL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
curl -sL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
```

Spec: `{lang: "en"|"es", out, label, date, foot, scenes: [...]}`; scene types `title` (kicker, title, sub, shot),
`rank` (kicker, title, rows [[pos, name, rating, reviews, note]], flag), `list` (kicker, title, items, bad), `cta`
(kicker, title, sub, cta, fine). Every scene has `say` (the spoken words). Upload the mp4 to the desk with
`POST /api/control?action=desk_media_put&t=TOKEN&ext=mp4&lead=<digits>&title=<title>` (raw body), which returns
`https://seoseason.com/m/<name>.mp4`.

## Pictures and PDFs for a lead (make_lead_doc.py)

Same look as the videos. Needs only Playwright with Chromium and pdfinfo (poppler-utils).

    python3 make_lead_doc.py spec.json

- `fmt: "png"` makes a 1080 x 1350 picture (fits WhatsApp). It stops with an error if the content is taller than 1350 px.
- `fmt: "pdf"` makes a US Letter PDF. It stops with an error past 2 pages, so it is for the plan and the kick-off checklist,
  never for the free audit (see the standard below).
- Blocks: `rank` (Google Maps rows: [pos, name, rating, reviews, note]), `list` (items, `bad: true` for problems), `text`, `cta`.
- Upload with `desk_media_put` (`ext=png` or `ext=pdf`) and attach with `addDocs`, titled with the ladder words the desk looks for:
  "Google Maps picture for <Business>", "Free check PDF for <Business>", "Video made for <Business>",
  "Your plan for <Business> as a PDF (1 page)", "Kick-off checklist for <Business>". Requests from the team: any title, then `askDone`.

## The free audit standard (Manav, 17 Dec 2026)

"Any audit to be sent from our company can't be so small or brief." A lead who asks for a free SEO and GEO (AI) audit gets
a full-value audit that answers what a US business owner wants to know, with proof on every page, plus a walkthrough video.
The desk refuses a "Free check PDF for ..." of ours under 8 pages (desk_push answers with `rejected`), so a 2-page check
can never reach a lead's card again. The reference is the SincPromo audit on the desk (lead ending 0489): read its PDF and
watch its video before making the first one.

What the owner wants to know, and the page that answers it (10 to 14 US Letter pages, plain words, no jargon, no dashes):

1. Cover: "Can buyers find <Business> on Google and in AI answers?", prepared for, date, what was checked (pages, links,
   searches, AI questions).
2. Summary: 6 number tiles (each verified), the 3 findings that cost them the most customers, what already works.
3. The most urgent problem with its proof (a screenshot, the exact setting or text, Google's own words, what it costs).
4. Google: 4 to 6 real searches for what they sell, from US cities where their buyers are. A table (search, where they
   stand, top 5 shown) and real results page screenshots with the competitor and their own result marked.
   AI Overviews: who Google's AI answer cites.
5. AI assistants: what ChatGPT (or another assistant) answers when a buyer asks for what they sell, and when asked about
   them by name. The exact answer, with the names it gives. Never guessed.
6. Competitors: the one that wins most often, side by side with their page (what Google reads on each: title, heading,
   words, schema, reviews shown).
7. Page by page: the 20 to 30 most important pages in one table (title, description, heading, words, schema, speed).
8. Technical findings, prioritised (Now / Soon / Later), each with the evidence, plus Google PageSpeed (phone and desktop).
9. The plan: what week 1 of the $350 foundation fixes for THEM, what comes after (quoted separately), what we need from them.
10. Method and sources: dates, tools, locations, what was and was not checked. Nothing estimated or guessed.

How to collect it from a cloud session (no browser needed):

- `GET https://seoseason.com/api/desk-audit?t=TOKEN&url=<site>&max=30&psi=1&ai=1&brand=<name>&aq=<q1>|<q2>` (about a
  minute): crawl, domain and robots checks, llms.txt, sitemap, broken links, per-page facts, duplicates, PageSpeed (scores,
  Core Web Vitals, real-user data, failed checks) and AI answers from the engines the server has keys for. The desktop
  PageSpeed result carries `fullShot`, the whole home page as an image: crop it for the report, scroll it in the video.
- `desk_serp` (web mode) for each search, from a US city; its `rawHtml` is the real results page. Screenshot it with
  `python3 serp_shot.py --token TOKEN --raw <rawHtml> --out g_<search>.jpg --mark <competitor domain> --mark <their domain>`
  (renders the page here with the network off; writes `_marked.jpg` and prints the box positions). Mind the SerpAPI budget
  that desk_serp reports: 4 to 6 searches per audit.
- Build the report as HTML and print it with Playwright (Letter, page numbers in the footer). Check every page visually
  before uploading, and check every number against the data.

The walkthrough video (`make_walkthrough.py spec.json`, 1920x1080, 3 to 5 minutes, US English voice): it shows the checks
happening on screen, built only from real screenshots: the camera scrolls their site (`fullShot`), opens the PageSpeed
finding, the real Google results pages with the competitor marked and their absence shown, the AI answers, the side by side
with the competitor, then the plan and one clear next step. Each scene has `img` / `imgs` (stacked, to scroll) / `split` /
`card`, `cam` windows to pan and zoom, `boxes` to mark (same pixel places the report uses), `cap` (the caption) and `say`
(the voice, written for the owner by name, warm and specific). Scenes are cached, so fixing one scene re-renders only it.
Look at stills from the busiest moments before uploading. The script's last step makes the file WhatsApp-ready (under
15.5 MB, same 1080p frames and length; about 16 MB for 4 minutes): never upload the big intermediate file.

Tone for the video and the report (Manav, 17 Dec 2026). A lead comes to us because they are missing from Google and AI
answers, so the material must not keep telling them so. Be direct and honest, but say each absence once, with its number,
at the moment it is proven ("we checked six of your products; you are not in Google's top ten for any of them"). After that,
speak about what buyers see and why, and land every problem scene on the fix or on how close they are. Open with what
genuinely works. Name competitors as "who buyers find today", not as a ranking to shame the owner.
  Repeating:  "SincPromo isn't there." ... "SincPromo was not one of them." ... "You are not in the top ten."
  Better:     "Buyers who ask ChatGPT this today get seven names. Your Etsy reputation is strong enough to be one of
               them once your own site carries it."  /  "G S J J ranks third with a page much like yours. The difference
               Google sees is the review count, the structured data and the words on the page: all things we can fix."

Upload files over 4.3 MB in chunks (Vercel caps a request at 4.5 MB): POST `desk_media_put` with `total=<bytes>` and
`off=<byte offset>`, each chunk but the last a multiple of 700,000 bytes (4,200,000 works), passing back the `name` the
first chunk returns; the last chunk returns the `url`. Then `addDocs`: "Free check PDF for <Business>: full SEO and AI
audit (N pages)" and "Video made for <Business>: live audit walkthrough (N min)", each with `when` and `msg`; addDocs
sends the team a phone notification ("Ready to send to ...").
