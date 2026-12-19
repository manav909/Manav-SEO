# Daily leadership report: Indi IT WhatsApp ad leads

Manav, 19 Dec 2026: "make it happen for my boss video as well. Daily once atleast in the morning". Every morning the report
PDF and the cinematic video are rebuilt from the live sales desk and put on the desk Dashboard (owner only) with Open,
Download and Share, and Manav's phone is told. The first edition was made by hand on 18 Dec 2026 and approved; this folder
rebuilds that same report with the day's data.

## Run (cloud session, about 40 minutes)

```
export REPORT_WORK=/tmp/report DESK_TOKEN=<desk task token>
pip install --break-system-packages -q playwright kokoro-onnx soundfile opencv-python-headless numpy pillow
python3 -m playwright install chromium        # if missing; ffmpeg, pdftoppm and node must be present
cd tools/report
python3 run.py prepare                        # writes $REPORT_WORK/brief.json (every lead with full chat)
# read brief.json, write quality.json and stories.json (below)
python3 run.py check                          # must print OK; fix what it lists and run it again
python3 run.py build                          # PDF, footage, voice, video, WhatsApp copy
python3 run.py sheet                          # look at out/sheet_pdf.jpg and out/sheet_video.jpg
python3 run.py publish                        # uploads and puts it on the desk Dashboard
```

## What the morning session writes

`quality.json`: one entry for every lead in brief.json: `{"id4", "cat", "why", "name"}`.
- cat: `ready` (offer, invoice or won: they shared their business and have a price), `voice` (a call held, or "Called us"),
  `talking` (a live conversation, not yet a call or offer), `quiet` (sent the ad's "more info" line, then went quiet, or left),
  `not` (not a buyer: shopper, job seeker, seller, accidental tap, no business need, voice notes only).
- why: 40 characters or less, plain words ("Call held", "Called us", "Shopper: wifi router", "Invoice out, 2nd site").
  For `voice`, write exactly "Called us" when they phoned us, else "Call held".
- name: the business name when it is known, else "" (the place shows instead).
The quality page is for the ads team (Manav asked for it): it may say who was not a buyer or went quiet. Everywhere else the
report is positive (below).

`stories.json`:
```
{"stories": [ {                       // 1 or 2: the leads that best show the team and the system this week
   "lead": "<full lead id>", "source": "<Business, State>", "kicker": "Lead story 1 · <Business> · <City, State>",
   "headline": "<one line, may hold one <em>...</em>>",
   "events": [{"at": "<the message's at>", "who": "them|us", "text": "..."}],   // 4 to 9, in time order
   "gaps": [[from_event, to_event, "label"]],                                    // up to 3 big numbers, computed by the build
   "why": ["3 or 4 short lines: why they were ready"], "badges": ["INVOICE SENT, $350"],
   "video": "<one of the lead's mp4 doc urls, or empty>", "videoLabel": "HIS VIDEO, 1 MIN",
   "whyHeadline": "<optional>", "say": "<narration for the story>", "sayWhy": "<narration for the why scene>" } ],
 "spanish": {"lead": "<a Spanish lead id>", "them": "<at of their message>", "us": "<at of our Spanish reply>", "picture": "<a png doc url, optional>"},
 "summary": ["1 to 3 story highlights for the desk card (the numbers line is added by the build)"], "msg": "<one or two sentences Manav can send with the files>"}
```
- Their words (`who: them`) are copied exactly from one of their messages, with that message's `at`. `check` refuses
  anything else (Manav: "never show a client quote that cannot be proven from the client's own words").
- Our steps (`who: us`) are short (under 80 characters), at the time of one of our messages, a doc or a log entry.
- Pick stories that are true today: the furthest stages first (won, invoice, offer), then the fastest and most personal
  handling. Never call a lead hired or paid unless the desk stage is won.
- `say` and `sayWhy`: warm, spoken English, numbers as words or digits, times checked against the events. Never say
  "Manav" or the company name (the voice mispronounces both; Manav, 18 Dec 2026); they stay as text on screen.

## The standard (Manav, 18 to 19 Dec 2026)

- Positive: show effort, quality and readiness. No "nobody answered", "missed", "unpaid", "pending", "no reply" in the
  stories, narration, summary or message. `check` blocks these words outside the quality page.
- Not judged on closed deals: the report says it is the start of a new system and what is already in place.
- Real footage of the desk (filmed with today's data, phone numbers masked, waiting and doubt notes hidden), the client
  videos as a sneak peek, animations, captions, a music bed.
- Lead quality for the ads team: every lead as a tile, the map, and four ideas for better leads.
- Trust: how we earn a US owner's trust (proof before price, one clear price, honest promises, their hours, their language,
  the living proposal).
- No phone numbers, bank details or invoices on any page or frame. No em dashes or en dashes.
- WhatsApp copy under 16 MB, full HD for meetings. Everything lives on the desk (Dashboard, owner); WhatsApp client matters
  never go to the Control Room (Manav, 19 Dec 2026).
