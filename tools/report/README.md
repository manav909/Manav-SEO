# Daily leadership report: Indi IT WhatsApp ad leads

Manav, 19 Dec 2026: "make it happen for my boss video as well. Daily once atleast in the morning". Every morning a new
**edition** (PDF and cinematic video) is built from the live sales desk and put on the desk Dashboard (owner only) with Open,
Download and Share, and Manav's phone is told.

Manav, 27 Dec 2026: "no need to be repetitive on that [how our system works] but use the time and resources to make always an
updated video like, any pattern, leads oriented, client stories and success stories ... keep updating the content, style of
video making, more advanced, designs, layouts, effects and it should look fresh", and "portal work or something can be on
demand creation as not everytime is required but on demand". So:
- Each edition is **new content only**: what moved since yesterday (or this week on a quiet day), one or two patterns from the
  data, a client story, the AI and search research of the week, what is new in our system plus one new skill the desk learns
  that day, and as fits: what the desk knows about a trade, owners in their own words, a fresh piece, pipeline, what is ahead.
- **System chapters are on demand.** The desk walkthrough, alerts, playbook, process, trust, Spanish, team, the material wall,
  ads lead quality and all-time numbers appear only when Manav asks on the Dashboard ("Add to the next edition"), as topics or
  in his own words. The next edition covers every open ask and marks it done.
- **The look and mood rotate.** `themes.py` has six looks (midnight, aurora, editorial, signal, sunrise, carbon), each with its
  own music mood and narrator voice; each edition takes the one used longest ago, never yesterday's. Every chapter alternates
  its layout by edition number; headlines rise word by word, with film grain and gradient type on the dark looks.
- **Nothing repeats by accident.** The desk keeps the last 20 editions (theme, chapters, story leads, patterns, spotlight).
  `check` refuses a pattern shown in the last 4 editions while fresh ones exist, a spotlight shown in the last 6, and
  yesterday's story when nothing new happened to that owner.

## Run (cloud session, about 40 to 60 minutes)

```
export REPORT_WORK=/tmp/report DESK_TOKEN=<desk task token>
pip install --break-system-packages -q playwright kokoro-onnx soundfile opencv-python-headless numpy pillow
python3 -m playwright install chromium        # if missing; ffmpeg, pdftoppm and node must be present
cd tools/report
python3 run.py prepare                        # brief.json (every lead with full chat), facts.json (patterns, moves, spots), edition_ctx.json
# read brief.json, facts.json and edition_ctx.json; write quality.json, stories.json and edition.json (below)
python3 run.py plan                           # prints a starting edition.json: fresh patterns, a new spotlight, every open ask
python3 run.py check                          # must print OK; fix what it lists and run it again
python3 run.py build                          # PDF, voice, video, WhatsApp copy (desk footage only when asked)
python3 run.py sheet                          # look at out/sheet_pdf.jpg and out/sheet_video.jpg
python3 run.py publish                        # uploads, puts it on the desk Dashboard, adds the learned scenario to the playbook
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

## Two short videos (Manav, 28 Dec 2026: "leads and everything status can be done in different video and the research and advance information use and pattern can be in different ... We need engaging video with little excitement not a same beat lazy video")

One edition makes one PDF (everything) and two videos, each under about three minutes:
- **Part 1, Leads and status**: title, Today in short, scorecard, what moved, the story, pipeline, what is ahead, spotlight,
  decisions, and any on-request chapters. Upbeat music.
- **Part 2, Insights and research**: patterns, what the desk knows about a trade, owners' own words, the week in AI and search
  and how we put it to work, and what is new in the system. Its own title card and close.
`check` counts the words each video will speak and refuses more than 420 (about three minutes): drop a chapter, shorten "say"
lines, or use fewer story events. The pace is brisk on purpose: a quicker voice, short holds, each scene entering its own way,
a slow push-in, a colour sweep and a soft whoosh on every cut, a low hit on each title, music ducking under the voice.

## The opening (Manav, 28 Dec 2026: his boss "got no idea what this video is about ... started telling things abruptly")

Every edition opens the same clear way, built by the code: a title card that says what this is (Daily Leadership Report, the
leads from our WhatsApp ads, US business owners asking about SEO and AI search), the edition, the date, the time of the data,
who prepared it and what is inside; then "Today, in short": the headline and the summary takeaways with the key numbers.
The PDF adds "Words we use" (lead, free check, pieces, stages). Every later scene and page says which part it is ("Part 3 of 9").
Write the headline and summary for a reader who has never seen the desk: no internal words, no shorthand.

## What leadership cares about (Manav, 27 Dec 2026: "Identify everything what leadership might be interested in")

Each edition answers the questions a boss and an ads team ask, in rotation, always from the data or a source read that day:

| Leadership asks | Chapter | From |
|---|---|---|
| Are we growing week on week? | `scorecard` (every edition): new leads, owners who wrote, team replies, moved to free check or beyond, pieces made, first reply time, against the week before | facts.json scorecard |
| What happened since yesterday? | `moves` | facts.json day or week |
| Where is the money? Who is close to paying? | `pipeline`, `ahead` (invoices, offers, free checks, named) | desk stages |
| Is the ad money working? Which ad brings buyers? | `insight` id `ads` (owners moved forward and conversations per ad), `quality` on request | first message each ad pre-fills, stages |
| What do we know about our customers' trades? | `market` | Google Maps checks by trade |
| When and how do owners buy? | `insight`: hours, weekday, speed, depth, time to offer, material, zones, industries, reads, revive | facts.json insights |
| Show me proof | `story` (turning points, success stories), `spotlight` (a real piece made for an owner) | stories.json, docs |
| How do owners feel? | `voices` (exact words) | chats |
| What is changing out there, and what do we do about it? | `research` with its "put to work" scene: each finding's `use` and the live `leads` it applies to; publish writes it onto those lead cards | news read that morning |
| Is the system getting better? | `upgrades`: this week's real changes, one new playbook reply, and the running tally (replies learned, findings used, lead cards guided) | git history, edition records |
| What do you need from us? | `decisions`: 1 to 3 asks only leadership can decide (budget shifts, offers to approve, hires), each grounded in today's numbers | facts, research |
| How does it work? Trust, process, team, Spanish, all numbers | `topic` on request only | asks on the Dashboard |

Every edition carries scorecard, moves, a pattern, a story, research and upgrades; pick the rest by what changed most (aim for
a 4 to 5 minute video: 9 to 11 chapters), and do not
repeat a pattern, trade, spotlight or source too soon (check enforces it). Add `decisions` whenever the data points to one.

## The edition (edition.json)

```
{"headline": "<today's main news in plain words, 80 characters or less, may hold one <em>...</em>>",
 "summary": ["<2 to 4 takeaways leadership should know today, one plain sentence each, 150 or less, numbers from facts>"],
 "closing": "<optional last line, may hold <em>>",
 "segments": [                                     // 6 to 14, in the order you want them seen
   {"type": "moves"},                              // what moved since the last edition (facts.json day, or week on a quiet day)
   {"type": "insight", "id": "<facts.json insights id>", "headline": "<optional>", "say": "<optional narration>"},   // 1 or 2
   {"type": "story", "n": 1},                      // a story from stories.json (n = 1 or 2); gives the story and its "why"
   {"type": "scorecard"},                          // the week against the week before (from facts.json)
   {"type": "research", "items": [                 // REQUIRED: 2 or 3 pieces of AI and search news or research of the week
     {"title": "<your own short title>", "source": "<publication>", "url": "<https page you read>", "date": "<YYYY-MM-DD published>",
      "finding": "<what it found, in your own words, 230 characters or less>", "soWhat": "<what it means for US owners, 170 or less>",
      "use": "<how we use it with current and upcoming leads, 200 or less: what the team says or makes differently from today>",
      "leads": ["<ids of live leads it applies to now, up to 15>"]}]},    // at least one item must reach live leads
   {"type": "decisions", "items": [{"title": "<70 or less>", "why": "<200 or less, numbers from facts>", "impact": "<90 or less>"}]},
   {"type": "upgrades",                            // REQUIRED: new in our system, and one thing the desk learns today
    "items": [{"ref": "<facts.json upgrades hash>", "text": "<plain words for leadership, 110 or less>"}],   // 0 to 3
    "learned": {"id": "<new-kebab-id>", "k": "<open|qualify|diagnose|price|trust|close|calls|follow|lang|other>",
                "t": "<what the owner says>", "mean": "<what it really means>", "do": "<how to handle it>",
                "en": "<the exact reply>", "es": "<the same in Spanish>"}},
   {"type": "market", "id": "<facts.json markets trade>", "headline": "<optional>", "say": "<optional>"},   // what we know about a trade
   {"type": "voices", "quotes": [{"lead": "<lead id>", "at": "<message at>", "text": "<their exact words>", "context": "<who, no names>"}]},  // 1 to 3
   {"type": "spotlight", "doc": "<facts.json spots url>", "label": "<optional>", "say": "<optional>"},
   {"type": "pipeline"}, {"type": "ahead"},
   {"type": "topic", "id": "<desk|alerts|playbook|process|trust|spanish|team|wall|quality|numbers>", "ask": "<ask id>"},
   {"type": "custom", "ask": "<ask id>", "kicker": "...", "headline": "...", "points": ["2 to 4 short facts"], "say": "...", "chart": "<optional insight id>"}]}
```
- Needs moves, an insight, a story, research and upgrades (put scorecard first unless something bigger leads). Choose what makes today worth watching: lead with the strongest news,
  and pick patterns that are fresh (not in edition_ctx.json editions[-4:] insights) and say something leadership can act on.
- **Research of the week (Manav, 27 Dec 2026: "relevant independent research of the week from current AI release, research").**
  Search the web that morning (WebSearch, then WebFetch the page) for AI and search news that touches US local owners or our
  desk: Google AI Mode and AI Overviews, Business Profile and Maps changes, ChatGPT and Gemini local answers, studies of how AI
  picks businesses, WhatsApp and Meta business AI, new model releases that change what we can do. Published within 21 days,
  a source not used in the last 7 editions, the date and source as printed on the page. Paraphrase only, never more than a short
  phrase of the source's words. Then put it to work: `use` says what the team says or makes differently, and `leads` lists the
  live leads it fits today (by their trade, stage, website or what they said). Publish writes one note per lead card ("From this
  week's research ..."), which the team sees and the coach and material maker read, so the finding shapes the next reply and
  the next piece for that owner. Numbers inside research items come from the source, so `check` lets them through; everywhere
  else numbers must be in facts.json or the metrics.
- **Upgrades (Manav: "include every day something new which makes our system more capable").** `items` describe real changes
  from facts.json upgrades (the repository's last 8 days). `learned` is one new playbook scenario, ideally drawn from today's
  research or from a real chat; publish writes it into the desk's playbook (meta.scen), so the team gains it the same day.
  Never one already learned (edition_ctx.json editions[].learned).
- **Market** (optional): not a trade shown in the last 3 editions. **Voices** (optional, for the human side): owners' exact
  words from brief.json, checked like stories; no phone numbers or emails.
- Every open ask in edition_ctx.json asks gets covered: each topic as a `topic` segment with that ask id, written text as a
  `custom` segment answering it from the data. System topics appear only when asked, and are drawn fresh in the day's look
  (desk, playbook and alerts filmed that morning).
- Words: positive, no dashes, never say Manav or the company name in "say".
- Sync (Manav, 27 Dec 2026: "This should be perfectly in sync and proper time to read"): every sentence is voiced on its own,
  so its start time is exact; each picture, card, chip and chart appears a beat before the sentence that names it (matched by
  its numbers and words), and every scene holds after its last line so it can be read. So narrate one item per sentence, in the
  order the items appear, and use the item's own words or numbers in that sentence.
- The look, the music mood and the narrator's voice come with the theme (themes.py MOOD) and are chosen by the build; open
  and close frame every edition.

## The standard (Manav, 18 to 19 Dec 2026)

- Positive: show effort, quality and readiness. No "nobody answered", "missed", "unpaid", "pending", "no reply" in the
  stories, narration, summary or message. `check` blocks these words outside the quality page.
- Not judged on closed deals: the report says it is the start of a new system and what is already in place.
- Fresh every day (27 Dec 2026): new chapters, new patterns, new stories, a rotating look. Client videos as a sneak peek,
  animations, captions, a music bed.
- On demand (27 Dec 2026): real footage of the desk (filmed with today's data, phone numbers masked, waiting and doubt notes
  hidden), alerts, the playbook, lead quality for the ads team (chart and four ideas), trust, process, Spanish, team,
  the material wall and all-time numbers, only when Manav asks for them.
- No phone numbers, bank details or invoices on any page or frame. No em dashes or en dashes.
- WhatsApp copy under 16 MB, full HD for meetings. Everything lives on the desk (Dashboard, owner); WhatsApp client matters
  never go to the Control Room (Manav, 19 Dec 2026).
