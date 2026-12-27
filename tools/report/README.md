# Daily leadership report: Indi IT WhatsApp ad leads

Manav, 19 Dec 2026: "make it happen for my boss video as well. Daily once atleast in the morning". Every morning a new
**edition** (PDF and cinematic video) is built from the live sales desk and put on the desk Dashboard (owner only) with Open,
Download and Share, and Manav's phone is told.

Manav, 27 Dec 2026: "no need to be repetitive on that [how our system works] but use the time and resources to make always an
updated video like, any pattern, leads oriented, client stories and success stories ... keep updating the content, style of
video making, more advanced, designs, layouts, effects and it should look fresh", and "portal work or something can be on
demand creation as not everytime is required but on demand". So:
- Each edition is **new content only**: what moved since yesterday (or this week on a quiet day), one or two patterns from the
  data, a client story, a fresh piece of material, the pipeline and what is ahead.
- **System chapters are on demand.** The desk walkthrough, alerts, playbook, process, trust, Spanish, team, the material wall,
  ads lead quality and all-time numbers appear only when Manav asks on the Dashboard ("Add to the next edition"), as topics or
  in his own words. The next edition covers every open ask and marks it done.
- **The look rotates.** `themes.py` has six looks (midnight, aurora, editorial, signal, sunrise, carbon); each edition takes the
  one used longest ago, never yesterday's. Every chapter alternates its layout by edition number.
- **Nothing repeats by accident.** The desk keeps the last 20 editions (theme, chapters, story leads, patterns, spotlight).
  `check` refuses a pattern shown in the last 4 editions while fresh ones exist, a spotlight shown in the last 6, and
  yesterday's story when nothing new happened to that owner.

## Run (cloud session, about 25 to 40 minutes)

```
export REPORT_WORK=/tmp/report DESK_TOKEN=<desk task token>
pip install --break-system-packages -q playwright kokoro-onnx soundfile opencv-python-headless numpy pillow
python3 -m playwright install chromium        # if missing; ffmpeg, pdftoppm and node must be present
cd tools/report
python3 run.py prepare                        # brief.json (every lead with full chat), facts.json (patterns, moves, spots), edition_ctx.json
# read brief.json, facts.json and edition_ctx.json; write quality.json, stories.json and edition.json (below)
python3 run.py plan                           # prints a starting edition.json: fresh patterns, a new spotlight, every open ask
python3 run.py check                          # must print OK; fix what it lists and run it again
python3 run.py build                          # PDF, footage, voice, video, WhatsApp copy
python3 run.py sheet                          # look at out/sheet_pdf.jpg and out/sheet_video.jpg
python3 run.py publish                        # uploads and puts it on the desk Dashboard
```

## What the morning session writes

`quality.json`: one entry for every lead in brief.json: `{"id4", "cat", "why", "name", "ind"}`.
- ind: the kind of business in one or two plain words ("roofing", "hvac", "dental", "food", "education"), empty when unknown
  or not a business. It feeds the "Who is writing to us" pattern.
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
{"stories": [ {                       // 1 or 2: the owners whose story is freshest and strongest today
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
- Pick stories that are fresh: an owner who moved or wrote since the last edition first (furthest stages first: won, invoice,
  offer, check), then the fastest and most personal handling. Not yesterday's story unless something new happened to that
  owner (edition_ctx.json editions[-1].stories holds the last 4 digits; check enforces it). Rotate through success stories
  (won, invoice), turning points (first call, first offer) and service stories (a Spanish owner, a reply at night).
  Never call a lead hired or paid unless the desk stage is won.
- "spanish" is needed only when the Spanish chapter was asked for.
- `say` and `sayWhy`: warm, spoken English, numbers as words or digits, times checked against the events. Never say
  "Manav" or the company name (the voice mispronounces both; Manav, 18 Dec 2026); they stay as text on screen.

## The edition (edition.json)

```
{"headline": "<one line for the cover, 80 characters or less, may hold one <em>...</em>: today's real news>",
 "closing": "<optional last line, may hold <em>>",
 "segments": [                                     // 5 to 12, in the order you want them seen
   {"type": "moves"},                              // what moved since the last edition (facts.json day, or week on a quiet day)
   {"type": "insight", "id": "<facts.json insights id>", "headline": "<optional>", "say": "<optional narration>"},   // 1 or 2
   {"type": "story", "n": 1},                      // a story from stories.json (n = 1 or 2); gives the story and its "why"
   {"type": "spotlight", "doc": "<facts.json spots url>", "label": "<optional>", "say": "<optional>"},
   {"type": "pipeline"}, {"type": "ahead"},
   {"type": "topic", "id": "<desk|alerts|playbook|process|trust|spanish|team|wall|quality|numbers>", "ask": "<ask id>"},
   {"type": "custom", "ask": "<ask id>", "kicker": "...", "headline": "...", "points": ["2 to 4 short facts"], "say": "...", "chart": "<optional insight id>"}]}
```
- Needs a moves, an insight and a story segment. Choose what makes today worth watching: lead with the strongest news, and
  pick patterns that are fresh (not in edition_ctx.json editions[-4:] insights) and say something leadership can act on.
- Every open ask in edition_ctx.json asks gets covered: each topic as a `topic` segment with that ask id, written text as a
  `custom` segment answering it from the data. System topics appear only when asked.
- Words: positive, no dashes, never say Manav or the company name in "say", and every number must exist in facts.json or
  the metrics (`check` refuses any other number).
- The theme and layouts are chosen by the build; open and close frame every edition.

## The standard (Manav, 18 to 19 Dec 2026)

- Positive: show effort, quality and readiness. No "nobody answered", "missed", "unpaid", "pending", "no reply" in the
  stories, narration, summary or message. `check` blocks these words outside the quality page.
- Not judged on closed deals: the report says it is the start of a new system and what is already in place.
- Fresh every day (27 Dec 2026): new chapters, new patterns, new stories, a rotating look. Client videos as a sneak peek,
  animations, captions, a music bed.
- On demand (27 Dec 2026): real footage of the desk (filmed with today's data, phone numbers masked, waiting and doubt notes
  hidden), alerts, the playbook, lead quality for the ads team (tiles, map, four ideas), trust, process, Spanish, team,
  the material wall and all-time numbers, only when Manav asks for them.
- No phone numbers, bank details or invoices on any page or frame. No em dashes or en dashes.
- WhatsApp copy under 16 MB, full HD for meetings. Everything lives on the desk (Dashboard, owner); WhatsApp client matters
  never go to the Control Room (Manav, 19 Dec 2026).
