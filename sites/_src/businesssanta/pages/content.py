"""Content for the Business Santa SEO pages: one page per kind of business, the local SEO hub,
the AI search page and the guides. Plain American English, no dashes as punctuation."""

SITE = "https://www.businesssanta.com"
TODAY = "2026-11-06"

GOOGLE_LOCAL = ("https://support.google.com/business/answer/7091", "Google Business Profile Help: How to improve your local ranking on Google")
# Sources for the local SEO cost guide (checked 16 Nov 2026). The Ahrefs figures are the only market figures on that page.
AHREFS_PRICING = ("https://ahrefs.com/blog/seo-pricing/", "Ahrefs blog: SEO pricing, a survey of 439 SEO service providers (published 17 Dec 2023, updated 15 Aug 2024)")
GOOGLE_BP = ("https://www.google.com/business/", "Google: Google Business Profile (free)")
GOOGLE_NOSEO = ("https://developers.google.com/search/docs/fundamentals/do-i-need-seo", "Google Search Central: Do you need an SEO? (no one can guarantee a #1 ranking)")

# HVAC page proof: the one real HVAC result on the site (Hays HVAC, results.json "us-hvac-durham").
# Every figure is copied from that story with its own source and date. Company name only.
HVAC_PROOF = ("<p>Hays HVAC has served Durham and the Triangle in North Carolina since 1996. The work started in October 2025 with an audit, keyword research, "
  "on-page fixes, sitemap, robots and schema, and the owner has renewed it month after month since. "
  "Here is where it stands, with the source and date for every number.</p>"
  "<div class=\"tiles\" data-track=\"hvac-proof\"><div><b>#2</b><span>on Google US for \"hvac company durham nc\" (14 Nov 2026)</span></div>"
  "<div><b>#5</b><span>for \"ac repair cost durham nc\" with a Hays blog page (14 Nov 2026)</span></div>"
  "<div><b>54.2K</b><span>Google impressions (November 2025 report)</span></div>"
  "<div><b>24.5</b><span>average Google position, improved from 41.9 (December 2025)</span></div></div>"
  "<blockquote class=\"qt\">\u201cYes I want to keep working with you.\u201d<small>Owner, Hays HVAC, Durham, NC, January 2026</small></blockquote>"
  "<p class=\"src\">Sources: #2 and #5 are from a live Google US check on 14 November 2026 (#2 is the first HVAC company website for that search; the same check also found a Hays blog page at #5 for \"hvac maintenance plan durham nc\"). "
  "Impressions are from the November 2025 report. Average position is for December 2025, where lower is better (roughly from page 5 to page 3). "
  "Rankings change over time and no one can guarantee them. <a href=\"/results/hvac-seo-durham-nc\">Read the full Hays HVAC story</a> or <a href=\"/results\">see all client results</a>.</p>")

# Each industry page: slug, type key for the free check form, names, the searches people make,
# what we fix (title, text), the AI answer angle, and its own questions.
INDUSTRIES = [
 {
  "slug": "seo-for-plumbers", "k": "plumbing", "noun": "plumbers", "one": "plumber", "biz": "plumbing business",
  "more": (("/local-seo", "Local SEO for local service businesses that want more repair customers"),),
  "title": "SEO for Plumbers: Get More Calls From Google Maps | Business Santa",
  "desc": "Local SEO for US plumbers: show up for \"plumber near me\" and \"emergency plumber\" on Google, Maps and ChatGPT. Free check, fixes from $120.",
  "h1": "SEO for plumbers", "h1ac": "that makes the phone ring",
  "answer": "SEO for plumbers means getting your plumbing business into the top results when someone nearby searches \"plumber near me\" or \"emergency plumber open now\". Most of those calls go to the three businesses Google shows on the map, so the work starts with your Google Business Profile, then your website, your reviews and the listings that AI assistants read.",
  "intro": "Plumbing calls are urgent. A homeowner with a burst pipe does not compare ten websites. They tap the first business on the map that looks open, trusted and close. Our job is to make that business yours.",
  "searches": ["plumber near me", "emergency plumber open now", "water heater repair", "who fixes leaky pipes", "drain cleaning near me", "24 hour plumber"],
  "fixes": [
   ("Your Google Business Profile, filled in properly", "Primary category set to Plumber, every service you offer listed (water heaters, drains, repiping, sewer lines), your real service area, and hours that match when you actually answer the phone."),
   ("24/7 and emergency signals", "If you take emergency calls, we make sure Google and your website both say so clearly, so you show up for \"open now\" and \"emergency plumber\" searches at night and on weekends."),
   ("A page for each service and town", "One clear page for water heater repair, one for drain cleaning, and pages for the towns you serve. Google matches searches to pages, so a single \"Services\" page misses most of them."),
   ("A website that gets the call", "A tap-to-call button at the top, a fast load on a phone, and your number the same everywhere. A slow site loses the caller to the next plumber on the list."),
   ("Reviews that mention the job", "A simple text link that asks happy customers for a review. Reviews that say \"fixed our water heater the same day\" help you show up for those exact searches."),
   ("Listings that match", "Your name, address and phone the same on Google, Bing, Apple Maps, Yelp and the directories AI assistants read. Mismatches make search engines less sure about you."),
  ],
  "ai": "When someone asks ChatGPT or Google's AI Overview \"who is a good emergency plumber near me\", the answer is built from what is written about plumbers in that area: listings, reviews, local articles and websites. We make sure your business is described clearly and consistently in those places, so AI assistants can name you.",
  "faq": [
   ("How long does SEO take for a plumbing business?", "Fixes to your Google Business Profile can start helping within a few weeks. Ranking higher for competitive searches like \"plumber near me\" usually builds over three to six months, depending on your town and your competitors."),
   ("Should plumbers use Google Local Services Ads too?", "They work well together. Local Services Ads are paid and show above everything else. SEO brings the free calls from the map and the regular results. Many plumbers use both, and a strong profile helps both."),
   ("Can you help if I only serve customers at their homes?", "Yes. Most plumbers are service-area businesses. We set up your profile with a service area instead of a public address, which is how Google wants it done."),
   ("Do I need a new website?", "Usually not. We fix the one you have so it loads fast on phones, shows your number at the top and has a page for each service you want calls for."),
  ],
 },
 {
  "slug": "seo-for-dentists", "k": "dental", "noun": "dentists", "one": "dentist", "biz": "dental practice",
  "title": "Dental SEO: Get New Patients From Google Maps | Business Santa",
  "desc": "Dental SEO for US practices: show up for \"dentist near me\" and \"emergency dentist\" on Google, Maps and ChatGPT. Free check, fixes from $120.",
  "h1": "Dental SEO", "h1ac": "for practices that want new patients",
  "answer": "Dental SEO means getting your practice into the top results when people nearby search \"dentist near me\", \"emergency dentist today\" or \"dentist taking new patients\". The biggest wins usually come from a complete Google Business Profile, a page for each treatment, steady patient reviews, and listings that match across the web.",
  "intro": "People choose a dentist on trust. They read reviews, look at photos of the office and check whether you take their insurance before they ever call. If that information is missing, they book somewhere else.",
  "searches": ["dentist near me", "emergency dentist today", "teeth cleaning near me", "dentist taking new patients", "dentist that takes my insurance", "Invisalign near me"],
  "fixes": [
   ("A complete Google Business Profile", "The right primary category (Dentist, or your specialty), every treatment listed, office photos, accessibility details, and new-patient booking links."),
   ("A page for each treatment", "Cleanings, implants, crowns, Invisalign, emergency visits. Patients search for the treatment, so each one needs its own clear page."),
   ("Insurance and new-patient answers", "The plans you accept and whether you take new patients, written plainly on your site. These are some of the first things people ask Google and AI assistants."),
   ("Review replies that protect patient privacy", "We help you ask for reviews and reply to them without confirming that someone is a patient or mentioning treatment. HHS has fined dental practices for revealing patient information in review replies."),
   ("A fast, easy website", "Online booking or a tap-to-call button at the top, fast loading on a phone, and your hours clear on every page."),
   ("Matching listings", "Your practice name, address and phone the same on Google, Bing, Apple Maps, Healthgrades, Zocdoc, Yelp and other directories that search engines and AI read."),
  ],
  "ai": "Patients now ask AI assistants things like \"which dentist near me is good with nervous patients\". Those answers come from reviews, directories and practice websites. We make sure your practice is described clearly in those places: your treatments, your insurance, and what patients say about you.",
  "faq": [
   ("How long does dental SEO take to work?", "Profile and listing fixes can help within weeks. Ranking for \"dentist near me\" in a busy area usually takes three to six months of steady work."),
   ("Is it safe to reply to patient reviews?", "Yes, if you keep replies general. Thank the person without confirming they are a patient or mentioning any treatment. We give you reply templates that follow that rule."),
   ("Do you work with specialists like orthodontists?", "Yes. Orthodontists, oral surgeons, pediatric dentists and cosmetic practices all follow the same approach, with pages built around their own treatments."),
   ("Can you help with our practice website?", "Yes. We work on WordPress and most website builders. Usually we improve your current site instead of replacing it."),
  ],
 },
 {
  "slug": "seo-for-roofers", "k": "roofing", "noun": "roofers", "one": "roofer", "biz": "roofing company",
  "more": (("/local-seo", "Local SEO for local service businesses that want more repair customers"),),
  "title": "SEO Agency for Roofers: Local Roofing SEO | Business Santa",
  "desc": "A local SEO agency for roofing companies in the US: Google Maps, storm season pages, reviews and ChatGPT. Free check, fixes from $120, $299 a month.",
  "h1": "SEO services for roofers", "h1ac": "from a local roofing SEO agency",
  "answer": "An SEO agency for roofers is a team that works on the places homeowners find a roofer: the Google Maps results for \"roofer near me\", the regular Google results for searches like \"roof leak repair\" or \"storm damage roof\", and AI answers like ChatGPT. A local SEO agency for roofing companies starts with your Google Business Profile, then adds a page for each service and town you really serve, a steady flow of reviews that name the job and the town, and a website that turns a visit into an inspection request. Business Santa does this remotely for roofing companies across the US: a free check first, one-time fixes from $120, and monthly local SEO at $299 a month for one location with no contract.",
  "intro": "Roofing searches jump after every storm. The roofers who show up first that week get the inspections, and the inspections become the big jobs. Being ready before the storm is the whole game.",
  "searches": ["roofer near me", "roof leak repair", "storm damage roof", "new roof cost", "roof inspection near me", "hail damage roof repair"],
  "fixes": [
   ("Your Google Business Profile, built for roofing", "Primary category Roofing contractor, every service listed (repairs, replacements, inspections, gutters), your full service area, and project photos with real before and after shots."),
   ("Storm-ready pages", "Clear pages for storm damage, hail damage and insurance claims, so you are already there when the searches spike."),
   ("A page for each town you serve", "Homeowners search with their town name. A page for each area you cover, with real jobs you did there, helps you show up across your whole service area."),
   ("Trust on the website", "Licenses, insurance, warranties and reviews near the top, plus a fast tap-to-call and a simple estimate form."),
   ("Reviews that describe the work", "Reviews that mention the roof, the town and the speed help you show up for those exact searches."),
   ("Matching listings", "Name, address and phone the same on Google, Bing, Apple Maps, the BBB, Angi and other directories AI assistants read."),
  ],
  "ai": "Homeowners ask AI assistants \"who is a reliable roofer near me after a hail storm\". The answer comes from reviews, local directories, news and roofing websites. We make sure your company, your service area and your track record are described clearly in those places.",
  "faq": [
   ("How long does roofing SEO take?", "Profile fixes can help within weeks. Ranking across a whole service area usually builds over three to six months. Starting before storm season matters."),
   ("Should we use Google Local Services Ads?", "They can work well for roofers and show above the map. SEO brings the free leads from the map and regular results. A strong profile and reviews help both."),
   ("We work in many towns. Can we show up in all of them?", "Yes, within reason. Google favors businesses close to the searcher, so we build pages and proof for each town you really serve, starting with the ones that matter most to you."),
   ("Do you write the website pages?", "Yes. We write and publish the pages, or hand them to your web person. You approve everything first."),
   ("What does a roofing SEO agency actually do each month?", "Keeps your Google Business Profile active with job photos and posts, gets new reviews coming in, adds and improves service and town pages, fixes website problems, keeps your listings matching, and reports calls and rankings you can check in your own Google accounts."),
   ("Do you offer SEO services for roofers anywhere in the US?", "Yes. We work remotely with roofing companies in all 50 states. Everything happens in your own Google Business Profile, website and Search Console, so you can see every change and every result yourself."),
   ("Do you do local SEO for gutter companies too?", "Yes. Gutter installation and gutter cleaning companies are found the same way roofers are: the right primary category on Google (for example Gutter service), every gutter service listed in the homeowner's words, a real service area, job photos, reviews that name the work and the town, and a page for each service. If you also do roofing, list it as a secondary category and give it its own page."),
   ("Do you handle listing management for roofers?", "Yes. We make your name, address, phone and services match on Google, Bing, Apple Maps, the BBB, Angi, Yelp and the other directories search engines and AI assistants read, and we fix duplicates."),
   ("Is a local SEO agency for roofing companies different from a general SEO agency?", "The tools are the same, but the focus is not. A local roofing SEO agency spends most of its time on Google Maps, service-area settings, town pages, reviews and storm season timing, because most roofing calls come from homeowners searching near them."),
   ("How much does an SEO agency for roofers cost?", "It depends on your market, the number of towns and how much needs fixing. Our free check costs nothing, one-time fixes start at $120, and monthly local SEO for one location is $299 a month with no contract. Our roofing SEO cost guide explains what drives the price and the red flags to avoid."),
  ],
 },
 {
  "slug": "seo-for-hvac", "k": "hvac", "noun": "HVAC companies", "one": "HVAC company", "biz": "HVAC company", "nav": "HVAC companies",
  "title": "SEO for HVAC Companies: More Calls From Google Maps | Business Santa",
  "desc": "Local SEO for US HVAC contractors: show up for \"ac repair near me\" and \"furnace repair\" on Google, Maps and ChatGPT. Free check, fixes from $120.",
  "h1": "SEO for HVAC companies", "h1ac": "that books calls in every season",
  "answer": "SEO for HVAC companies means getting your heating and cooling business into the top results when someone nearby searches \"ac repair near me\", \"furnace repair\" or \"no heat emergency\". Most of those calls go to the three businesses Google shows on the map, so the work starts with your Google Business Profile, then a page for each service and town, steady reviews, and the listings that ChatGPT and other AI assistants read.",
  "intro": "HVAC demand follows the weather. The first heat wave fills the phones with AC repair calls, and the first cold snap brings furnace and no-heat calls, often at night. The companies Google shows first that week get the jobs, and many of those jobs turn into maintenance plans and new systems. The work is getting ready before the season turns, not after.",
  "searches": ["ac repair near me", "furnace repair near me", "hvac company near me", "no heat emergency", "heat pump installation", "ac not blowing cold air"],
  "fixes": [
   ("Your Google Business Profile, built for HVAC", "Primary category set to HVAC contractor, secondary categories only for work you really do, every service listed (AC repair, furnace repair, heat pumps, ductwork, maintenance plans, indoor air quality), your real service area, and hours that match when you answer the phone."),
   ("No-heat and no-AC emergency signals", "If you take after-hours calls, we make sure your profile, website and listings all say so clearly, so you can show up for \"no heat\" and \"emergency ac repair\" searches at night and on weekends."),
   ("A page for each service and town", "Separate pages for AC repair, furnace repair, heat pump installation and maintenance plans, plus pages for the towns you serve. People search the job and their town, and one \"Services\" page misses most of those searches."),
   ("Seasonal pages, published early", "AC tune-up and cooling pages before summer, furnace and heat pump pages before the first cold snap, with profile posts that say you are booking. Pages need time to be found, so we publish them weeks ahead."),
   ("Reviews that name the job", "A simple text link for happy customers after each visit. Reviews that say \"furnace fixed the same night\" or \"new heat pump, clean install\" help you show up for those searches and help the next caller choose you."),
   ("Listings that match", "Your name, address and phone the same on Google, Bing, Apple Maps, Yelp, the BBB, Angi and the directories AI assistants read. Mismatches make search engines less sure about you."),
  ],
  "ai": "Homeowners now ask ChatGPT and Google's AI Overviews things like \"who is a good HVAC company near me for a heat pump\" or \"how much does AC repair cost here\". Those answers are built from listings, reviews, local articles and company websites that answer service and cost questions clearly. We make sure your company, your services and your service area are described clearly and consistently in those places, so AI assistants can name you.",
  "res": {"head": "Real results <span class=\"ac\">for an HVAC company</span>", "after": HVAC_PROOF, "sub": True},
  "more": (("/results/hvac-seo-durham-nc", "Hays HVAC case study"), ("/local-seo", "Local SEO for local service businesses that want more repair customers"), ("/guides/winter-plumbing-and-heating-leads", "Winter plumbing and heating leads"), ("/seo-for-plumbers", "SEO for plumbers"), ("/seo-for-roofers", "SEO for roofers")),
  "track": "Our founder Manav S has 10+ years in SEO, 3,000+ orders and a 4.9 average from 2,000+ client reviews.",
  "faq": [
   ("How long does SEO take for an HVAC company?", "Fixes to your Google Business Profile can start helping within a few weeks. Ranking higher for competitive searches like \"ac repair near me\" usually builds over three to six months, depending on your towns and your competitors. Starting before your busy season matters."),
   ("Can you help if we only work at customers' homes?", "Yes. Most HVAC companies are service-area businesses. We set up your profile with a service area instead of a public address, which is how Google wants it done."),
   ("We serve a lot of towns. Can we show up in all of them?", "Within reason, yes. Google favors businesses close to the person searching, so we build pages and proof for each town you really serve, starting with the ones that bring you the best jobs."),
   ("Can you help us sell more maintenance plans?", "Yes. A clear maintenance plan page, linked from every service page and from your Google profile, makes it easy to sign up. For Hays HVAC in Durham, NC we built a new service plan page from the owner's own PDF (May to June 2026)."),
   ("What does an HVAC SEO company actually do each month?", "Keeps your Google Business Profile active with job photos and posts, gets new reviews coming in, adds and improves service and town pages, publishes seasonal pages before the rush, fixes website problems, keeps your listings matching, and reports calls and searches you can check in your own Google accounts."),
   ("Do I need a new website?", "Usually not. We fix the one you have so it loads fast on phones, shows your number at the top and has a page for each service you want calls for. We work on WordPress and most website builders."),
  ],
 },
 {
  "slug": "seo-for-law-firms", "k": "law", "noun": "law firms", "one": "lawyer", "biz": "law firm", "nav": "Law firm SEO services",
  "title": "Law Firm SEO Services for Small US Firms | Business Santa",
  "desc": "Law firm SEO services for small US firms and solo attorneys: Google Maps, practice area pages and reviews, within bar rules. Free check, $299 a month.",
  "h1": "Law firm SEO services", "h1ac": "for small US firms",
  "answer": "Our law firm SEO services get small US firms and solo attorneys into Google's top results and the Google Maps top 3 when people nearby search \"lawyer near me\" or a practice area like \"car accident lawyer\", through a strong Google Business Profile, a clear page for each practice area and steady reviews, all within your state bar's advertising rules. Profile and listing fixes can help within weeks, competitive practice areas in big cities can take six months or more, and the price is simple: a free check first, one-time fixes from $120, and monthly local SEO at $299 a month for one office with no contract. This work is also called lawyer SEO or attorney SEO, and it is what gets your firm named when people ask ChatGPT who to call. Business Santa does it remotely for law firms across the US.",
  "intro": "A new client usually needs a lawyer this week, and they pick from the few firms they see first. They look for the right practice area, good reviews and a free consultation. If your firm does not show up there, the call goes to someone else.",
  "searches": ["lawyer near me", "car accident lawyer", "free consultation attorney", "family lawyer near me", "DUI lawyer near me", "estate planning attorney"],
  "fixes": [
   ("A strong Google Business Profile", "The right primary category for your main practice, each practice area listed, office photos, and a clear consultation booking link."),
   ("A page for each practice area", "Car accidents, divorce, estate planning, criminal defense. People search for the problem they have, so each practice area needs its own page that answers their first questions."),
   ("Content that follows bar rules", "Clear, accurate descriptions with no promises of outcomes. We avoid words like \"specialist\" unless your state allows it, and we keep your required disclaimers in place."),
   ("Reviews, handled carefully", "A simple way to ask clients for reviews, and replies that never reveal private case details."),
   ("A website that converts", "Fast on a phone, a tap-to-call button at the top, and a short consultation form. Many legal searches happen on phones, often at night."),
   ("Matching listings", "Your firm name, address and phone the same on Google, Bing, Apple Maps, Avvo, Justia, FindLaw and Super Lawyers, the directories AI assistants read."),
  ],
  "ai": "People ask AI assistants \"what should I do after a car accident, and who can help near me\". Those answers lean on legal directories, reviews and firm websites that explain things clearly. We make sure your firm and your practice areas are described clearly in those places.",
  "faq": [
   ("How much does lawyer SEO cost?", "It depends on your city, your practice areas and how much needs fixing. Our free check costs nothing, one-time fixes start at $120, and monthly local SEO for one office is $299 a month with no contract. Big city personal injury terms cost more to win than a small town estate planning practice."),
   ("How long does SEO take for a law firm?", "Profile and listing fixes can help within weeks. Competitive practice areas in big cities can take six months or more. Smaller towns and narrower practice areas often move faster."),
   ("What do your law firm SEO services include each month?", "Keeping your Google Business Profile active with posts and photos, a steady way to ask clients for reviews, one new or better practice area page, fixes to website problems, matching listings on the legal directories, and a report of calls and rankings you can check in your own Google accounts."),
   ("How do attorneys show up on Google Maps?", "Google ranks the map results on relevance, distance and prominence. For a law firm that means the right primary category for your main practice area, a verified office address, each practice area listed on your Business Profile, steady client reviews, and the same firm name, address and phone on Avvo, Justia, FindLaw and your website. Being close to the person searching matters, so a firm usually shows best in the area around its office."),
   ("Do you follow state bar advertising rules?", "Yes. We write plain, accurate content, avoid outcome promises and keep your disclaimers. Your firm approves everything before it goes live, and you remain responsible for final compliance."),
   ("Can solo attorneys benefit?", "Yes. Solo and small firms often win locally because they are close to the searcher and have personal reviews. A complete profile and clear practice pages go a long way."),
   ("Will you write our practice area pages?", "Yes. We write them in plain English so clients understand them, and you review them before anything is published."),
  ],
 },
 {
  "slug": "seo-for-restaurants", "k": "restaurant", "noun": "restaurants", "one": "restaurant", "biz": "restaurant",
  "title": "Restaurant SEO: Fill More Tables From Google Maps | Business Santa",
  "desc": "Restaurant SEO for US restaurants and cafes: show up for \"restaurant near me\" and \"takeout near me\" on Google, Maps and ChatGPT. Free check.",
  "h1": "Restaurant SEO", "h1ac": "for fuller tables",
  "answer": "Restaurant SEO means getting your restaurant into the top results when people nearby search \"restaurant near me\", \"takeout near me\" or a dish they are craving. Most diners decide from Google Maps, so the work centers on your Google Business Profile: hours, menu, photos, reviews and ordering links.",
  "intro": "Diners decide fast. They open Google Maps, look at photos, check the menu and the hours, read a few reviews and go. If your hours are wrong or your menu is missing, they pick the place that looks ready.",
  "searches": ["best restaurant near me", "dinner open late", "takeout near me", "good spot for date night", "brunch near me", "best tacos near me"],
  "fixes": [
   ("Hours you can trust", "Regular hours, holiday hours and special hours kept up to date. Wrong hours send diners somewhere else and lead to bad reviews."),
   ("Your menu on Google and your site", "A menu people can read on a phone, with your best dishes named the way people search for them."),
   ("Photos that sell the food", "Fresh photos of dishes, the dining room and the outside, so people recognize you when they arrive."),
   ("Order and reservation links", "Direct links for ordering and booking on your profile and website, so people do not drift to a third-party app."),
   ("Reviews and replies", "A simple way to ask happy guests for reviews, and short, friendly replies that show you care."),
   ("Matching listings", "Name, address, phone and hours the same on Google, Yelp, Apple Maps, TripAdvisor and the apps people use to find food."),
  ],
  "ai": "People ask AI assistants \"where should we eat tonight near me\" or \"best brunch spot in town\". The answers come from reviews, local food articles and restaurant listings. We make sure your restaurant, your dishes and your vibe are described clearly in those places.",
  "faq": [
   ("How fast can restaurant SEO help?", "Fixing hours, menu, photos and links on Google can help within days or weeks. Showing up higher for busy searches like \"restaurant near me\" builds over a few months."),
   ("Do reviews really matter that much?", "Yes. Diners read them before they choose, and Google uses them as a sign of how well known you are. A steady flow of recent reviews helps the most."),
   ("We are on delivery apps already. Why do SEO?", "Delivery apps take a cut and keep the customer. People who find you on Google can order or book with you directly."),
   ("Can you manage our Google profile for us?", "Yes. We set it up properly and can keep hours, posts and photos updated each month on a monthly plan."),
  ],
 },
 {
  "slug": "seo-for-salons-and-spas", "k": "salon", "noun": "salons and spas", "one": "salon", "biz": "salon or spa",
  "more": (("/guides/how-salons-get-found-on-ai-search", "How salons and spas get found on AI search"),),
  "title": "Salon SEO for Hair & Nail Salons, Spas and Barbers | Business Santa",
  "desc": "SEO for US hair salons, nail salons, barbershops and spas. Show up for \"hair salon near me\" on Google, Maps and ChatGPT. Free check, fixes from $120.",
  "h1": "SEO for salons and spas", "h1ac": "that fills your calendar",
  "answer": "Salon SEO means getting your salon, spa or barbershop into the top results when people nearby search \"hair salon near me\", \"haircut open now\" or \"nail salon walk in\". Most bookings start on Google Maps, so the work centers on your Google Business Profile, your booking link, photos of your work and reviews.",
  "intro": "People pick a salon by looking at the work. They scroll photos, check if they can book today and read what others say about the stylists. A profile with old photos and no booking link loses them in seconds.",
  "searches": ["hair salon near me", "haircut open now", "nail salon walk in", "best massage nearby", "balayage near me", "barber near me"],
  "fixes": [
   ("A complete Google Business Profile", "The right category (Hair salon, Nail salon, Day spa, Barber shop), every service with prices, hours, and walk-in information."),
   ("A booking button", "Your booking link on your profile and website, and a Book button on Google if your booking software supports it."),
   ("Photos of real work", "Fresh photos of cuts, colors, nails and the space. These sell more than any description."),
   ("A page for each service", "Color, balayage, extensions, facials, massage. People search for the service, so each one needs its own page."),
   ("Reviews that name the stylist", "A simple text link after each visit. Reviews that mention a stylist or a service help you show up for those searches."),
   ("Matching listings", "Name, address and phone the same on Google, Yelp, Apple Maps and booking sites people use."),
  ],
  "ai": "People ask AI assistants \"where can I get a good balayage near me\" or \"relaxing spa for a gift\". The answers come from reviews, booking sites and salon websites. We make sure your services, your stylists and your reviews are described clearly in those places.",
  "faq": [
   ("How long until we get more bookings?", "Profile fixes, photos and a booking button can help within weeks. Showing up higher for busy searches builds over a few months."),
   ("Do you work with barbershops and nail salons?", "Yes. Hair salons, barbershops, nail salons, med spas and day spas all follow the same approach, built around your own services."),
   ("We are booked on Instagram. Do we still need Google?", "Instagram helps people who already follow you. Google is where new people nearby look when they need a cut today. Both matter."),
   ("Can you post photos and updates for us?", "Yes, on a monthly plan we keep your profile fresh with photos and posts you approve."),
  ],
 },
 {
  "slug": "seo-for-retail-stores", "k": "store", "noun": "retail stores and boutiques", "one": "store", "biz": "store",
  "more": (("/guides/local-store-pages", "Store address pages for every location"),),
  "title": "Retail Store SEO: Get More Shoppers in the Door | Business Santa",
  "desc": "Local SEO for US shops and boutiques: show up for \"gift shop near me\" on Google, Maps and ChatGPT, with your products on Google. Free check.",
  "h1": "SEO for retail stores", "h1ac": "that brings shoppers in",
  "answer": "Local SEO for retail stores means getting your shop into the top results when people nearby search \"gift shop near me\", \"store open Sunday\" or the products you sell. The work combines a complete Google Business Profile with your products on Google through free product listings, so shoppers see what is on your shelves before they visit.",
  "intro": "Shoppers check before they drive. Is it open? Do they have it? Is it worth the trip? The stores that answer those questions on Google get the visit.",
  "searches": ["gift shop near me", "store open Sunday", "local boutique", "unique gifts nearby", "where to buy near me", "shops open late"],
  "fixes": [
   ("A complete Google Business Profile", "The right category, hours including holiday hours, in-store pickup and delivery options, and photos of the store and products."),
   ("Your products on Google", "Free product listings through Google Merchant Center, so your items can show up in Google search and on Maps."),
   ("Holiday-ready hours and posts", "Special hours and timely posts for the shopping seasons, so people know you are open."),
   ("Category and product pages", "Pages for what people search for, written the way shoppers describe it."),
   ("Reviews and replies", "A simple way to ask happy customers for reviews, with short replies that show you are local and personal."),
   ("Matching listings", "Name, address, phone and hours the same on Google, Apple Maps, Bing, Yelp and local directories."),
  ],
  "ai": "Shoppers ask AI assistants \"where can I find a unique gift near me\" or \"best local boutiques downtown\". The answers come from reviews, local guides and store listings. We make sure your store and what you sell are described clearly in those places.",
  "faq": [
   ("Can my products really show up on Google for free?", "Yes. Google offers free product listings through Google Merchant Center. Setting it up takes some care, and we can handle it for you."),
   ("Do you also help online Shopify stores?", "Yes. We handle Shopify product and collection SEO too, for stores that sell online as well as in person."),
   ("How soon will we see more visits?", "Profile and hours fixes can help within weeks. Showing up for wider searches builds over a few months."),
   ("Is this worth it for a small shop?", "Usually yes. Local shoppers search before they visit, and small shops often win because they are close and personal."),
   ("What is retail SEO?", "Retail SEO is the work that gets a shop found when people search for what it sells, on Google, on Google Maps and in AI answers. For a store with a door, that means a complete Google Business Profile, your products on Google through free listings, a page for each product category and steady reviews. For an online store, it means every product and collection page written the way shoppers search. One US Shopify baby clothing store we worked with reached 76.7K Google impressions and 500 ranking keywords in the USA (September 2025 report) after every product page was optimized. Not sure where your shop stands? Start with our free Google profile check.",
    "Retail SEO is the work that gets a shop found when people search for what it sells, on Google, on Google Maps and in AI answers. For a store with a door, that means a complete Google Business Profile, your products on Google through free listings, a page for each product category and steady reviews. For an online store, it means every product and collection page written the way shoppers search. One US Shopify baby clothing store we worked with reached 76.7K Google impressions and 500 ranking keywords in the USA (September 2025 report) after every product page was optimized: <a href=\"/results/shopify-seo-baby-boutique\">read the baby boutique story</a>. Not sure where your shop stands? Start with our <a href=\"/google-profile-score\">free Google profile check</a>."),
   ("How do I get more Google reviews for my store after the holidays?", "Ask every customer at the register, in person, with your Google review link or a review QR code. Google's own Business Profile best practices guide (read January 1, 2027) suggests putting the QR code on receipts or in your storefront window, says replying to both positive and negative reviews is equally important, and cites a 2025 SOCi study where 65% of consumers say they are more likely to choose a business that responds to reviews. Never offer a discount or gift for a review: Google Business Profile Help says incentives for reviews are strictly prohibited (read December 17, 2026).",
    "Ask every customer at the register, in person, with your Google review link or a review QR code. Google's own Business Profile best practices guide (read January 1, 2027) suggests putting the QR code on receipts or in your storefront window, says replying to both positive and negative reviews is equally important, and cites a 2025 SOCi study where 65% of consumers say they are more likely to choose a business that responds to reviews. Never offer a discount or gift for a review: Google Business Profile Help says incentives for reviews are strictly prohibited (read December 17, 2026). Reviews gone missing? See <a href=\"/guides/google-reviews-disappeared\">why Google reviews disappear</a>. Want a person to look at your profile? <a href=\"/google-profile-score\">Get the free check</a>."),
  ],
 },
]

# The local SEO hub page (the "every local business" option).
HUB = {
 "slug": "local-seo", "k": "other",
 "title": "Local SEO Services for Small and Local Service Businesses | Business Santa",
 "desc": "Local SEO and marketing for US small and local service businesses that want more customers and repair calls: Google Maps, website, reviews, AI search.",
 "h1": "Local SEO services", "h1ac": "for small and local service businesses",
 "answer": "If you want someone to handle your marketing and bring in more customers and repair calls from people nearby, local SEO is where to start. It is the work that gets your business into the results people see when they search for something near them, like \"plumber near me\", \"furnace repair\" or \"best tacos in Austin\". It covers your Google Business Profile, your position on Google Maps, your website, your reviews, your listings across the web, and now the answers AI assistants like ChatGPT give.",
 "intro": "Most people choose from the first few businesses they see. Local SEO is how you become one of them, without paying for every click.",
 "parts": [
  ("Google Business Profile", "The box with your hours, photos, reviews and directions. We fill in every field, pick the right categories and keep it fresh."),
  ("Google Maps ranking", "The three businesses on the map get most of the calls. Google ranks them on relevance, distance and prominence, and we work on the two you can change."),
  ("Website fixes", "Fast on a phone, a page for each service, clear contact details, and technical fixes so Google can read every page."),
  ("Reviews", "A simple way to get more reviews and reply to them well. Reviews are one of the strongest local signals."),
  ("Listings and citations", "Your name, address and phone the same on Google, Bing, Apple Maps, Yelp and the directories for your industry."),
  ("AI search (GEO)", "Making sure ChatGPT, Google AI Overviews, Gemini and Perplexity can find and describe your business correctly."),
 ],
 "more": (("/guides/local-seo-cost", "How much local SEO costs per month (2026)"),),
 "cost_note": "<p>How do these prices compare? Our guide to <a href=\"/guides/local-seo-cost\">how much local SEO costs per month in 2026</a> sets them next to the survey averages, with the source and date for every number.</p>",
 "faq": [
  ("What is local SEO?", "Local SEO is improving how your business shows up when people nearby search for what you offer, on Google search, Google Maps and AI assistants. It covers your Google Business Profile, website, reviews and listings."),
  ("How much does local SEO cost?", "With us, the first check is free. One-time fixes start at $120 for on-page work and $160 for technical fixes. Monthly local SEO for one location is $299 a month with no contract; bigger plans are quoted after the free check, so you only pay for what your business needs."),
  ("How long does local SEO take?", "Profile and listing fixes can help within a few weeks. Ranking higher for competitive searches usually takes three to six months."),
  ("Can anyone guarantee a #1 ranking?", "No. Google says no one can guarantee a top position. We promise honest work, every change shown to you, and results you can check in your own Google account."),
  ("Who owns my website and Google accounts, and how will I hear from you?", "You do. Your website and your Google accounts stay in your name, and you get a short update from us on WhatsApp every week."),
   ("Can you handle the marketing for a local service business?", "Yes. We handle the parts that bring calls from people nearby: your Google Business Profile, Google Maps, website fixes, reviews, listings and AI search, plus Google and Meta ads if you want them. You approve every change and see the results in your own Google accounts."),
   ("How does local SEO bring in more repair customers?", "Most people who need a repair search the job and their town, for example \"water heater repair\" or \"garage door repair near me\", and call one of the first businesses they see. Local SEO puts your business there: the right categories and services on Google, a page for each repair you do, reviews that name the job, and hours that show when you answer."),
   ("Do you work with home service and repair businesses?", "Yes. Plumbers, HVAC companies, roofers, electricians, garage door and appliance repair companies, and other service-area businesses are a big part of our work. We set up your profile with a service area instead of a public address when you work at customers' homes, which is how Google wants it done."),
 ],
}

AI_PAGE = {
 "slug": "ai-search-optimization", "k": "other",
 "title": "AI Search Optimization: Get Recommended by ChatGPT | Business Santa",
 "desc": "AI search optimization (GEO) for US small businesses. Get your business named in ChatGPT, Google AI Overviews, Gemini and Perplexity answers. Free check from a real team.",
 "h1": "Get your business recommended", "h1ac": "by ChatGPT and AI search",
 "answer": "AI search optimization, also called GEO (generative engine optimization), is the work of making sure AI assistants like ChatGPT, Google AI Overviews, Gemini and Perplexity know your business and name it when people ask for a recommendation. They build answers from what is published about you across the web, so the work is about being described clearly, consistently and often in the places they read.",
 "how": [
  ("They read the web, not your mind", "AI assistants answer from sources they can find: your website, your listings on Google, Bing and Apple Maps, review sites, industry directories and local articles."),
  ("They trust what agrees", "If your name, address, services and hours are the same everywhere, assistants are more confident about you. Conflicting details make them skip you."),
  ("They quote clear answers", "Pages that answer common questions directly, in plain words, are easier for AI to use than vague marketing copy."),
  ("They like proof", "Detailed reviews, mentions in local \"best of\" lists and articles give assistants a reason to recommend you over others."),
 ],
 "steps": [
  ("Check what AI says now", "We ask ChatGPT, Google AI Overviews, Gemini and Perplexity the questions your customers ask, and record whether you are named."),
  ("Fix your facts everywhere", "Same name, address, phone, hours and services on Google, Bing Places, Apple Business Connect, Yelp and your industry directories."),
  ("Add answer-ready content", "Plain-English service pages and FAQs that answer what people actually ask, plus structured data so machines read them correctly."),
  ("Open the door to AI crawlers", "Make sure your website lets search and AI crawlers like Googlebot, Bingbot, OAI-SearchBot and PerplexityBot read it."),
  ("Earn mentions", "Reviews that describe your work, and mentions in local guides, lists and articles that AI assistants rely on."),
  ("Check again, every month", "We re-run the same questions so you can see when your business starts being named."),
 ],
 "faq": [
  ("What is GEO?", "GEO stands for generative engine optimization. It means improving how AI assistants like ChatGPT and Google AI Overviews find, understand and recommend your business."),
  ("Is GEO different from SEO?", "They overlap a lot. Good SEO makes your business easy to find and understand. GEO adds a focus on clear answers, consistent facts across the web and mentions in the sources AI assistants rely on."),
  ("Can you guarantee ChatGPT will recommend me?", "No one can. AI answers change and depend on the question. We make your business as clear and well supported as possible, and we show you what the assistants say before and after."),
  ("Is AI search included in your packages?", "Yes. Every free check looks at AI search, and AI visibility work is part of our packages."),
 ],
}

ADS_PAGE = {
 "slug": "google-and-meta-ads", "k": "other",
 "title": "Google Ads and Meta Ads for Small Businesses in the US | Business Santa",
 "desc": "Google Ads and Facebook and Instagram ads for US small businesses, set up and run by a real team. Calls and leads now, while SEO builds. Free check first.",
 "h1": "Google and Meta ads", "h1ac": "that bring calls now",
 "answer": "Google Ads put your business at the top of Google and Google Maps when someone searches for what you do, and you pay when they click. Meta ads show your business to people nearby on Facebook and Instagram before they start searching. We set up, run and report on both for US small businesses, so the phone rings this week while SEO builds traffic that lasts.",
 "types": [
  ("Google Search ads", "For people already looking, like \"emergency plumber near me\" or \"dentist open Saturday\". You show up at the top and pay per click."),
  ("Google Local Services Ads", "The Google Guaranteed or Google Screened listings above everything else for many trades. You pay per lead, not per click."),
  ("Facebook and Instagram ads", "For people nearby who are not searching yet: a new salon, a seasonal offer, a restaurant opening. Photos and videos of real work do best."),
  ("Retargeting", "Bring back people who visited your website or watched your video but did not call yet."),
 ],
 "steps": [
  ("Free check first", "We look at your Google profile, website and competitors, and tell you honestly whether ads make sense for you yet."),
  ("Fix the basics", "A page that turns clicks into calls, call and form tracking, and a complete Google Business Profile."),
  ("Set up the campaigns", "Keywords and audiences for your trade and town, negative keywords to block wasted clicks, and ads written in plain words."),
  ("Watch the money every day", "We cut what does not bring calls and move the budget to what does."),
  ("Report in plain English", "Every month you see what you spent, how many calls and forms came in, and what each lead cost."),
 ],
 "faq": [
  ("How much should a small business spend on Google Ads?", "It depends on your trade and town, because clicks cost more for a lawyer in a big city than for a salon in a small town. During the free check we look at real click prices for your area and suggest a starting budget you are comfortable with."),
  ("Do you run Facebook and Instagram ads too?", "Yes. Meta ads are good for showing your work to people nearby before they need you, and for offers, openings and seasonal services."),
  ("Should I start with SEO or ads?", "If you need calls this month, start with ads. If you can wait a few months, SEO brings traffic you do not pay for per click. Many small businesses run a small ads budget while SEO builds."),
  ("Who owns the ad account?", "You do. Campaigns run in your own Google Ads and Meta accounts, your ad budget is paid straight to Google or Meta, and you can see every number yourself."),
  ("Can you guarantee results?", "No one honest can. We promise careful setup, daily checks on your spend, and plain reports on what each lead cost."),
 ],
}

GUIDES = [
 {
  "slug": "guides/google-business-profile-checklist",
  "title": "Google Business Profile Checklist: 15 Steps to Rank on Maps | Business Santa",
  "desc": "A plain-English Google Business Profile checklist for US small businesses: categories, services, hours, photos, reviews and more. 15 steps to show up higher on Google Maps.",
  "also": (("/guides/google-business-profile-verification-problems", "Stuck on verification? Fix it here"), ("/guides/google-reviews-disappeared", "Google reviews disappeared? Why and what to do"), ("/guides/google-business-profile-calls-dropped", "Calls from Google suddenly dropped? What to check first")),
  "h1": "Google Business Profile checklist:", "h1ac": "15 steps to show up on Maps",
  "answer": "To optimize your Google Business Profile, verify it, choose the most accurate primary category, fill in every service and attribute, keep hours current (including holidays), add real photos regularly, get a steady flow of reviews and reply to them, and keep your name, address and phone exactly the same everywhere online. Google ranks local results on relevance, distance and prominence, and a complete, active profile improves the two you control.",
  "items": [
   ("Claim and verify your profile", "An unverified profile cannot rank well or be edited safely. Verify at business.google.com."),
   ("Use your real business name", "Exactly as it appears on your sign and paperwork. Adding keywords to the name breaks Google's guidelines and can get the profile suspended."),
   ("Pick the most accurate primary category", "This is one of the strongest relevance signals. Choose what you are, not what you wish to rank for."),
   ("Add secondary categories", "Only for things you really do, like Water heater installation for a plumber."),
   ("List every service", "Add each service with a short plain description. Services help Google match you to specific searches."),
   ("Set your service area or address correctly", "If customers come to you, show your address. If you go to them, set a service area and hide the address."),
   ("Keep hours accurate, including holidays", "Wrong hours cost visits and reviews. Add special hours for every holiday."),
   ("Write a clear description", "Say what you do, where, and for whom, in plain words. No links or promotions."),
   ("Add photos every month", "Real photos of your work, team, inside and outside. Fresh photos show the business is active."),
   ("Turn on messaging and booking", "Let people message you or book directly if you can respond quickly."),
   ("Ask every happy customer for a review", "Send a short link by text right after the job. A steady flow of recent reviews matters more than one burst."),
   ("Reply to every review", "Thank people by name, keep replies short, and handle complaints calmly. Never share private details."),
   ("Answer common questions", "Add the questions customers ask most to your website's FAQ and make sure your profile details answer them too."),
   ("Post updates", "Offers, events and seasonal news. Posts keep your profile active and give people a reason to call."),
   ("Match your details everywhere", "Same name, address and phone on your website, Bing, Apple Maps, Yelp and directories. Mismatches weaken trust."),
  ],
  "faq": [
   ("How long does it take for profile changes to help?", "Some changes, like categories and hours, can affect results within days or weeks. Reviews and photos build their effect over months."),
   ("Is a Google Business Profile free?", "Yes. Creating and managing a Google Business Profile is free."),
   ("What is the most important part of the profile?", "Your primary category, followed by complete services, accurate hours and a steady flow of reviews."),
  ],
 },
 {
  "slug": "guides/why-my-business-is-not-on-google-maps",
  "title": "Why Isn't My Business Showing Up on Google Maps? 10 Fixes | Business Santa",
  "desc": "Not showing up on Google Maps? The 10 most common reasons a US small business is missing from Maps or ranks low, and exactly how to fix each one.",
  "also": (("/guides/google-business-profile-verification-problems", "Google Business Profile verification problems, and how to fix them"), ("/guides/google-business-profile-suspended", "Google Business Profile suspended? How to get it back"), ("/guides/duplicate-google-business-profile", "Two listings for your business? Find and remove the duplicate"), ("/guides/wrong-location-on-google-maps", "Showing in the wrong place? Fix your Maps pin")),
  "h1": "Why isn't my business showing up", "h1ac": "on Google Maps?",
  "answer": "A business usually does not show up on Google Maps because its Google Business Profile is not verified, is suspended, uses the wrong primary category, is too far from the person searching, has few reviews, or has details that do not match across the web. Search your exact business name first: if you appear, the problem is ranking, not visibility, and the fixes below apply.",
  "items": [
   ("The profile is not verified", "Unverified profiles often do not show at all. Check business.google.com and finish verification."),
   ("The profile was suspended", "Usually from keywords in the business name, a virtual office address or a rule break. Fix the cause and request reinstatement."),
   ("You are searching from too far away", "Google favors businesses close to the searcher. Check results from inside your service area, not from home."),
   ("The wrong primary category", "If your category does not match the search, you will not show for it. Choose the most accurate one."),
   ("Missing services and details", "Empty services, hours and descriptions give Google little to match against searches."),
   ("Too few reviews", "Competitors with more recent reviews look more prominent. Ask every happy customer, every time."),
   ("Details that do not match", "Different names, addresses or phone numbers on different sites confuse Google. Make them identical."),
   ("A duplicate listing", "Two profiles for one business split your signals. Report or merge the duplicate."),
   ("A new or inactive profile", "New profiles take time. Add photos and posts regularly to show the business is active."),
   ("A weak website", "Your website supports your profile. A slow site with one vague page does not help Google understand what you do."),
  ],
  "faq": [
   ("Why does my business show up on my phone but not my customer's?", "Results depend on where the person searching is. You may appear near your location but not near theirs. Check from inside your service area."),
   ("How do I check if my profile is suspended?", "Sign in at business.google.com. A suspended profile shows a notice at the top of the dashboard."),
   ("Can I pay Google to show up on Maps?", "You can run ads that appear on Maps, but the regular map results cannot be bought. They are earned with a complete profile, reviews and a good website."),
  ],
 },
 {
  "slug": "guides/google-business-profile-suspended",
  "src": (("https://support.google.com/business/answer/13763036", "Google Business Profile Help: Business eligibility and ownership guidelines"),),
  "title": "Google Business Profile Suspended? How to Get It Back | Business Santa",
  "desc": "Your Google Business Profile was suspended and the calls stopped. Why it happens, what to fix first, what proof to gather, and how to appeal the right way.",
  "also": (("/guides/google-business-profile-verification-problems", "Asked to verify again? Verification problems and fixes"), ("/guides/google-reviews-disappeared", "Reviews missing after reinstatement? Why reviews disappear"), ("/guides/duplicate-google-business-profile", "Made a second profile? How duplicate profiles are handled"), ("/guides/google-business-profile-calls-dropped", "Calls from Google dropped? What to check first"), ("/guides/google-business-profile-marked-closed", "Shown as closed instead? How to reopen")),
  "h1": "Google Business Profile suspended?", "h1ac": "How to get it back",
  "answer": "Most suspensions come from something Google reads as a rule break: extra keywords in the business name, an address you do not really work from, a service-area business that shows its address, or a manager whose own Google account was flagged. Find the cause, fix it on the profile, gather proof that the business is real, then appeal once through the official appeal link in your Business Profile. Do not make a new profile while you wait.",
  "items": [
   ("Check which kind of suspension it is", "Sign in at business.google.com. If the profile is gone from Search and Maps, even for your exact name, it is a hard suspension. If it still shows but you cannot edit it, your access was limited. The fix is different, so start here."),
   ("Read the business name like Google does", "\"Smith Plumbing\" is fine. \"Smith Plumbing Best Emergency Plumber Dallas\" is keyword stuffing and a common cause. Change it to the name on your sign and paperwork."),
   ("Check the address", "Virtual offices, PO boxes and coworking desks are not eligible unless staff meet customers there during your hours. If you visit customers instead, hide the address and list service areas."),
   ("Check everyone who manages the profile", "If any owner or manager has their own Google account flagged, every profile they manage can be suspended at once. Remove anyone you do not know or no longer work with."),
   ("Stop editing for a while", "Many changes in a short time, or switching between storefront and service area, can trigger a suspension. Make the fixes once, then leave the profile alone."),
   ("Gather proof before you appeal", "A business license or registration, a utility bill, and clear photos of your sign, shopfront or branded vehicle. Every name and address must match the profile exactly, letter for letter."),
   ("Appeal once, through the official link", "Use the appeal option shown on the suspended profile in your Business Profile manager. Upload the proof and describe what you fixed in plain words. Then wait for Google's answer."),
   ("Do not make a new profile", "A second profile while the first is under review looks like a duplicate and can make things worse. Keep your website, reviews and phone number unchanged."),
   ("If the appeal is denied", "Read the reason, fix what is still wrong, and appeal again with better proof. The Google Business Profile Help Community has volunteer Product Experts who look at hard cases."),
   ("Once you are back, stay back", "Keep the name clean, the address true, the managers few, and edits slow. Then rebuild: photos, posts and fresh reviews."),
  ],
  "faq": [
   ("How long does a reinstatement take?", "It depends on Google. Many owners hear back within days, some wait weeks. Appealing again while you wait does not speed it up."),
   ("Will my reviews come back?", "When a suspended profile is reinstated, it usually comes back with its reviews and history. A brand new profile starts from zero, which is another reason not to make one."),
   ("Can anyone guarantee reinstatement?", "No. Google makes the final decision. Anyone who promises a guaranteed result is guessing. What helps is fixing the real cause and sending clean, matching proof."),
   ("Can I still be found while suspended?", "Your website can still rank in the regular results, and ads can still run. Make sure your site shows your phone number and service area clearly while the profile is down."),
  ],
 },
 {
  "slug": "guides/remove-fake-google-reviews", "date": "2026-11-15",
  "src": (("https://support.google.com/business/answer/4596773", "Google Business Profile Help: Report inappropriate reviews on your Business Profile"),
          ("https://support.google.com/contributionpolicy/answer/7400114", "Maps User Generated Content Policy: Prohibited and restricted content"),
          ("https://support.google.com/business/answer/16404809", "Google Business Profile Help: Report negative review extortion scams")),
  "title": "How to Remove a Fake Google Review: Report, Appeal, Reply | Business Santa",
  "desc": "A fake or abusive review on your Google Business Profile? What Google will remove, how to report it in the Reviews Management Tool, how to appeal, and what to do while you wait.",
  "also": (("/guides/google-reviews-disappeared", "Lost real reviews instead? Why Google reviews disappear"), ("/guides/google-business-profile-checklist", "Google Business Profile checklist: 15 steps")),
  "h1": "How to remove a fake Google review:", "h1ac": "report, appeal, reply",
  "answer": "You cannot delete a Google review yourself, but Google removes reviews that break its content policies, such as fake engagement, reviews from people who were never customers, harassment, hate speech, personal information, profanity, off-topic posts and advertising. Report the review in Google's Reviews Management Tool (or from Google Maps), check its status after a few days, and appeal once if Google finds no violation. A review that is real but unfair stays up, so reply calmly and outweigh it with fresh reviews from real customers.",
  "items": [
   ("Check it against Google's rules first", "Google only removes reviews that break its policies. A review from someone who was never a customer, a competitor, a review swap, a rant about something unrelated to your business, insults, threats, someone's phone number or address, or an ad all qualify. A harsh but honest opinion does not."),
   ("Save the evidence now", "Take a screenshot of the review with the date and the reviewer's name, and copy the link to it. Check your records: if you cannot find that person as a customer, note it. Evidence helps if you need to appeal."),
   ("Report it in the Reviews Management Tool", "Open Google's Reviews Management Tool, confirm the Google account that manages your profile, pick your business, choose Report a new review for removal, select Report next to the review, pick the reason that fits (for example Spam or Off topic) and submit."),
   ("Or report it from Google Maps", "Find your business on Google Maps, open Reviews, select the three dots next to the review and choose Report review. Use this if you do not manage the profile yourself."),
   ("Report each review once, with the right reason", "Pick the policy the review really breaks. Reporting the same review again and again does not speed anything up. Google says evaluation usually takes several days."),
   ("Check the status", "Go back to the Reviews Management Tool. Decision pending means it has not been evaluated yet. Report reviewed, no policy violation means Google kept it, and you can appeal. Escalated means a final answer will come by email."),
   ("Appeal once if Google says no", "In the tool, choose to check the status of reviews you reported, then Appeal eligible reviews. You can pick up to 10 reviews at a time, and each review can be appealed only once, so explain clearly which policy it breaks."),
   ("Reply while you wait", "Keep it short and calm: thank them, say you cannot find their visit in your records, and invite them to call you. Never share customer details. Future customers read your reply more than the review."),
   ("A flood of 1-star reviews and a demand for money?", "That is review extortion. Do not pay or bargain. Google has a separate report form for it: send the business details, links to the reviews, and screenshots of the demand with dates and the sender's contact details."),
   ("Bury a real but unfair review with real ones", "Send a review link to happy customers after every job. Never pay for reviews or offer a discount for them, which breaks Google's rules. Ten fresh, detailed reviews matter more than one bad one."),
  ],
  "faq": [
   ("Can I delete a Google review myself?", "No. Only Google can remove a review, and only when it breaks Google's content policies. The reviewer can also edit or delete their own review, which sometimes happens after a calm reply."),
   ("How long does Google take to remove a fake review?", "Google says evaluating a report usually takes several days. An appeal adds more time. Owners often wait longer during busy periods, so report early."),
   ("Can anyone guarantee a review will be removed?", "No. Google makes the decision. Anyone who promises removal for a fee is guessing, and some are scammers. What helps is picking the right policy reason and keeping clear evidence."),
   ("What if the review is defamatory?", "Google's review tools handle policy breaks. If you believe a review is false and damaging in a legal sense, talk to a lawyer about your options before you reply in public."),
  ],
 },
 {
  "slug": "guides/google-business-profile-verification-problems", "date": "2026-11-16", "nav": "Verification problems",
  "src": (("https://support.google.com/business/answer/7107242", "Google Business Profile Help: Verify your business on Google"),
          ("https://support.google.com/business/answer/14271705", "Google Business Profile Help: Verify your business with a video recording")),
  "also": (("/guides/google-business-profile-suspended", "Google Business Profile suspended? How to get it back"), ("/guides/google-business-profile-for-roofers", "Google Business Profile optimization for roofers (a service-area business example)")),
  "title": "Google Business Profile Verification Problems: Fixes That Work | Business Santa",
  "desc": "Stuck on Google Business Profile verification? Video rejected, Get verified showing again, or a Review issues notice. What each problem means and how to fix it, from Google's own rules.",
  "h1": "Google Business Profile verification", "h1ac": "problems, and how to fix them",
  "answer": "Most verification problems come from a video that misses one of Google's three proofs (where the business is, that it exists, and that you manage it), a profile set up as a storefront when it should be a service-area business, or a name that does not match what the video shows. Google picks the verification method for you, so you cannot switch it. Fix the profile first, record one complete live video on your phone that shows all three proofs, then wait up to 5 business days before you try again.",
  "items": [
   ("Find out which problem you have", "Open your Business Profile on your phone. A Get verified button means verification is not finished or must be done again. A Review issues notice means Google checked your video and lists what was missing. Read it before you record anything new."),
   ("Set the right business type first", "If customers come to you, you are a storefront. If you go to them, like a roofer, plumber or cleaner, you are a service-area business, and Google says not to add an address customers cannot visit. Fix this before you record, because the video rules are different for each."),
   ("Match the business name exactly", "The name on your sign, van, uniform or paperwork in the video must match the name on your profile. Extra keywords in the profile name cause a mismatch and can also get the profile suspended."),
   ("Proof 1: show where you are", "Storefronts: street signs, the building number and nearby businesses. Service-area businesses: street signs and landmarks at your business address, or signs in your immediate neighborhood if you work from home. Avoid empty land with no markers."),
   ("Proof 2: show the business exists", "Storefronts: the permanent sign with your business name. Service-area businesses: your tools and equipment, a branded van, branded uniforms or business cards."),
   ("Proof 3: show you manage it", "Something only staff can do: unlock the shop or a branded van, open the register or point of sale, or show a business permit, invoice or utility bill in the business name."),
   ("Record it live, in one take", "Google needs one unedited, continuous recording of at least 30 seconds, captured live and uploaded from your phone through your Business Profile. Pre-recorded or edited videos are not accepted. Keep other people's faces and any ID, tax or bank numbers out of the shot."),
   ("Then wait, and leave the profile alone", "Google says the review takes up to 5 business days, and on rare occasions longer. Do not edit the profile or start a new one while you wait."),
   ("Rejected? Add only what was missing", "Google lists reasons such as business name not visible on storefront, no nearby area shown, or missing proof of authorization. Record a new video with everything from the first one plus what was missing. If you are still stuck, ask in the Google Business Profile Help Community."),
   ("Verify your website in Search Console too", "Google names this as one case where a profile can be verified instantly. It is free, and Search Console also shows the searches your website appears for."),
  ],
  "faq": [
   ("Can I choose a different verification method?", "No. Google decides which methods your profile can use, based on your business type, public info, region and hours, and some profiles must use more than one."),
   ("How long does Google Business Profile verification take?", "Google says up to 5 business days after you finish the steps, and on rare occasions longer."),
   ("Can a business with no storefront get verified?", "Yes. Service-area businesses verify by showing where they operate, their tools or branded vehicle, and proof they manage the business. They should not add an address customers cannot visit."),
   ("Can I use a virtual office to get verified?", "No. Virtual offices and mailboxes are not eligible unless staff meet customers there during business hours, and using one can get the profile suspended."),
  ],
 },
 {
  "slug": "guides/google-reviews-disappeared", "date": "2026-11-16", "nav": "Google reviews disappeared",
  "src": (("https://support.google.com/business/answer/10313341", "Google Business Profile Help: About missing or delayed reviews"),
          ("https://support.google.com/contributionpolicy/answer/7400114", "Maps User Generated Content Policy: Prohibited and restricted content")),
  "also": (("/guides/remove-fake-google-reviews", "How to remove a fake Google review"), ("/guides/google-business-profile-for-roofers", "Google Business Profile optimization for roofers: reviews that name the job and the town")),
  "title": "Google Reviews Disappeared? Why They Go Missing and What to Do | Business Santa",
  "desc": "Google reviews disappeared from your profile, or a new review is not showing? The reasons Google gives for missing and delayed reviews, what you can fix, and how to keep the reviews you earn.",
  "h1": "Google reviews disappeared?", "h1ac": "Why they go missing and what to do",
  "answer": "Google reviews usually go missing because Google removed them for breaking its policies, most often as spam or fake engagement. A new review can also be delayed for a few days while Google checks it, reviews can take a few days to show after two profiles are merged, and Google sometimes turns reviews off for a business category for a while. Reviews removed for a policy reason are not restored, so find the cause, stop anything that breaks the rules, and keep asking every real customer.",
  "items": [
   ("Give a brand new review a few days", "Google checks each review against its policies before it shows, and Google says this can take a few days."),
   ("Check that the customer's review really posted", "Customers on older phones or software can have trouble leaving reviews. Google suggests they update the Google Maps app and try again."),
   ("Merged two profiles recently?", "After a merge, Google says it can take a few days for reviews from both profiles to show on Search and Maps."),
   ("Look for reviews that break the rules", "Reviews from owners, staff, family, competitors or people who were never customers, reviews given for a discount or a gift, and review swaps all count as fake engagement under Google's content policy. Reviews removed for policy reasons are not restored."),
   ("Stop review gating and rewards today", "Sending the review link only to happy customers, or offering anything in return for a review, breaks Google's policy. Send the same short link to every customer after every job."),
   ("Came back from a suspension?", "Google notes that reviews are sometimes removed after a profile is reinstated, and says to contact support if that happens."),
   ("Is your whole category affected?", "Google says it can temporarily turn off reviews for some profiles or business categories to protect owners. If every business like yours lost reviews at the same time, the cause is likely not your profile."),
   ("Use only official help", "Contact Google Business Profile support or ask in the Google Business Profile Help Community. Never pay anyone who promises to bring removed reviews back."),
   ("Rebuild with steady, real reviews", "A short link by text on the day of the job, every time, builds a natural flow of reviews. Reply to each one: future customers read the replies."),
  ],
  "faq": [
   ("Will Google restore reviews removed for spam?", "No. Google says reviews removed for policy violations will not be restored."),
   ("How long can a new review take to appear?", "Google checks reviews before they show, and says this can take a few days."),
   ("Can a competitor get my real reviews removed?", "Anyone can report a review, but Google removes it only if it breaks a policy. A real review that follows the rules should stay up."),
   ("Should I ask the customer to post again?", "If a real customer's review never appeared, they can update the Google Maps app and try again. Never write the review for them or post it from your own device."),
  ],
 },
 {
  # Local SEO cost (added 16 Nov 2026). Market figures come only from the Ahrefs survey below, each with its source and date.
  # Business Santa prices are the ones published on /local-seo (price_html) and the Christmas offer.
  "slug": "guides/local-seo-cost", "date": "2026-11-16", "nav": "Local SEO cost",
  "src": (AHREFS_PRICING, GOOGLE_BP, GOOGLE_NOSEO),
  "also": (("/guides/roofing-seo-cost", "Roofing SEO cost"), ("/guides/plumbing-seo-cost", "Plumbing SEO cost"), ("/guides/dental-seo-cost", "Dental SEO cost"), ("/guides/google-business-profile-checklist", "Google Business Profile checklist: 15 steps you can do yourself")),
  "title": "How Much Does Local SEO Cost per Month? 2026 | Business Santa",
  "desc": "What local SEO costs a US small business per month: dated Ahrefs survey averages, what drives the price, what a plan should include, red flags and our prices.",
  "h1": "How much does local SEO cost", "h1ac": "per month in 2026?",
  "answer": "There is no single price, but survey data gives a clear benchmark. In Ahrefs' SEO pricing survey of 439 SEO service providers (published 17 December 2023, updated 15 August 2024), providers who offer local SEO charged an average of $1,557 a month for it: about $1,819 for agencies and about $1,150 for freelancers. The most common monthly retainer across all SEO providers in that survey was $501 to $1,000. What you pay depends on how many locations you have, how competitive your trade and city are, and how much needs fixing. A Google Business Profile itself is free from Google. Business Santa's monthly local SEO is $299 a month for one location, with no contract.",
  "pre": [
   ("The benchmarks, <span class=\"ac\">with their source</span>",
    "<div class=\"tiles\" data-track=\"cost-benchmarks\"><div><b>$1,557</b><span>a month: average for local SEO, from providers who offer it</span></div>"
    "<div><b>$1,819</b><span>a month: agencies' average for local SEO (rounded)</span></div>"
    "<div><b>$1,150</b><span>a month: freelancers' average for local SEO (rounded)</span></div>"
    "<div><b>$501 to $1,000</b><span>a month: the most common retainer across all SEO providers</span></div></div>"
    "<p>In Ahrefs' SEO pricing survey of 439 SEO service providers (published 17 December 2023, updated 15 August 2024), providers who offer local SEO charged an average of $1,557 a month for it, about $1,819 for agencies and about $1,150 for freelancers. "
    "Across all SEO services, the most common monthly retainer in the same survey was $501 to $1,000 (20.4% of respondents), and the most common hourly rate was $75 to $100 an hour (24% of respondents).</p>"
    "<p>These are survey figures from late 2023, updated in 2024, not 2026 price quotes. We use them because they come from a named survey with a sample size and a date. The prices you are quoted in 2026 can be higher or lower.</p>"
    "<p class=\"src\">Source: <a href=\"https://ahrefs.com/blog/seo-pricing/\" rel=\"noopener\">Ahrefs blog, \"SEO pricing\"</a>, a survey of 439 SEO service providers, published 17 December 2023, updated 15 August 2024.</p>"
    "<p>One part costs nothing at all: a <a href=\"https://www.google.com/business/\" rel=\"noopener\">Google Business Profile is free from Google</a>. If a quote includes a fee for the profile, that fee is for someone's work on it, not for Google.</p>"),
   ("Business Santa's prices, <span class=\"ac\">in public</span>",
    "<p>We publish our prices so you can compare like for like. They are the same prices shown on our <a href=\"/local-seo#prices\">local SEO services page</a> and in our <a href=\"https://seoseason.com/businesssanta\" rel=\"noopener\">full list of services and prices</a>.</p>"
    "<div class=\"price\" data-track=\"pricing\"><div><b>Free</b><span>Your first check, from a real person. No card, no contract.</span></div>"
    "<div><b>From $120</b><span>On-page SEO fixes, one time.</span></div>"
    "<div><b>From $160</b><span>Technical SEO fixes, one time.</span></div>"
    "<div><b>$299/mo</b><span>Monthly local SEO for one location. No contract.</span></div></div>"
    "<p class=\"src\">More locations, ads and full AI search plans are quoted after the free check.</p>"
    "<p>Our monthly price for one location is below the survey averages above. Whoever you hire, us included, ask for three things in writing: what is done each month, who owns the accounts, and how you will see the results yourself.</p>"),
  ],
  "list_h": "What drives the price, <span class=\"ac\">and the red flags</span>",
  "items": [
   ("How many locations you have", "Each location has its own Google Business Profile, its own town pages and its own reviews to look after, so the work, and the price, grow with every location."),
   ("How competitive your trade and city are", "A plumber in a big metro area competes with far more businesses on the map than a salon in a small town, so it takes more pages, more reviews and more time to move up."),
   ("How much is broken today", "A verified, complete profile and a fast website cost less to improve than a suspended profile, duplicate listings or a slow, one-page site."),
   ("How many pages and how much content you need", "A page for each main service and each town you really serve takes writing, real photos and upkeep. Some businesses need a few, others need many."),
   ("Whether ads are included", "Some quotes include running Google or Meta ads and some do not. The ad budget itself is a separate cost that goes to Google or Meta, so ask whether a price covers the work, the ads, or both."),
   ("Red flag: a guaranteed #1 ranking", "Google says no one can guarantee a #1 ranking on Google. A promise like that tells you more about the seller than about your results."),
   ("Red flag: a long lock-in contract", "Good work keeps clients without a 12 month contract. If you cannot leave, you cannot judge the work."),
   ("Red flag: the agency owns your profile or accounts", "You should own your Google Business Profile, website, Google Search Console and ad accounts, and add the agency as a manager. If you leave, everything stays with you."),
   ("Red flag: bought reviews", "Paying for reviews, or giving a discount for them, breaks Google's rules, and reviews Google removes for that are not restored. Only real reviews from real customers are worth having."),
   ("Red flag: no reporting", "Every month you should see what was done and what changed in calls, direction requests and website clicks, in numbers you can check in your own Google account."),
  ],
  "post": [
   ("What a monthly plan <span class=\"ac\">should include</span>",
    "<div class=\"grid\"><div class=\"card\"><h3>Google Business Profile work</h3><p>The right categories, every service listed, a real service area, accurate hours including holidays, fresh photos and regular posts.</p></div>"
    "<div class=\"card\"><h3>Service and town pages</h3><p>A clear page for each main service and each town you really serve, written in the words your customers type.</p></div>"
    "<div class=\"card\"><h3>A reviews process</h3><p>A simple way to ask every customer for a review after every job, and a reply to each review, good or bad.</p></div>"
    "<div class=\"card\"><h3>Listings that match</h3><p>Your name, address or service area and phone the same on Google, Bing, Apple Maps, Yelp and the directories for your trade.</p></div>"
    "<div class=\"card\"><h3>Reporting you can check</h3><p>Calls, direction requests, website clicks and the searches that found you, taken from your own Google Business Profile and Search Console, every month.</p></div></div>"
    "<div class=\"mid\"><p>Want a price for your business, not an average?</p><a class=\"btn\" href=\"#check\">Get my free check</a></div>"),
   ("One-time fixes <span class=\"ac\">or a monthly plan?</span>",
    "<div class=\"grid\"><div class=\"card\"><h3>One-time fixes fit when</h3><p>Something specific is broken: wrong categories, a missing service area, pages Google cannot read, a slow site on phones. Fix it once and you may not need more for a while. Ours start at $120 for on-page work and $160 for technical work.</p></div>"
    "<div class=\"card\"><h3>A monthly plan fits when</h3><p>You compete with other businesses on the map every day. Photos, posts, reviews, new pages and listings need steady work, and rankings across a whole area usually build over months, not days. Ours is $299 a month for one location, with no contract.</p></div></div>"),
   ("Doing it yourself: <span class=\"ac\">the cost is your time</span>",
    "<p>You can do a lot of local SEO yourself. The main tools are free: your Google Business Profile and Google Search Console cost nothing. What DIY costs is time, every week: adding photos and posts, asking for reviews and replying to them, keeping hours and listings correct, and writing pages for your services and towns. "
    "The harder part is the website and technical work, which is where many owners hire help. Start with our <a href=\"/guides/google-business-profile-checklist\">Google Business Profile checklist</a>, then see <a href=\"/guides/why-my-business-is-not-on-google-maps\">why a business may not show on Google Maps</a>.</p>"),
  ],
  "faq": [
   ("How much does local SEO cost per month for a small business?", "In Ahrefs' SEO pricing survey of 439 SEO service providers (published 17 December 2023, updated 15 August 2024), providers who offer local SEO charged an average of $1,557 a month for it, about $1,819 for agencies and about $1,150 for freelancers. The most common monthly retainer across all SEO providers was $501 to $1,000. Business Santa's monthly local SEO is $299 a month for one location, with no contract."),
   ("What is the most common hourly rate for SEO?", "In the same Ahrefs survey (published 17 December 2023, updated 15 August 2024), the most common hourly rate was $75 to $100 an hour, given by 24% of respondents."),
   ("Is a Google Business Profile free?", "Yes. Google offers the Business Profile for free. You pay only if you hire someone to work on it, or if you choose to run ads."),
   ("Why do local SEO prices vary so much?", "Because the work varies: the number of locations, how competitive your trade and city are, how much is broken today, how many pages need writing, and whether ads are part of the plan."),
   ("Should I sign a long contract for local SEO?", "You do not have to. Business Santa's monthly plan has no contract. If any provider asks for a long lock-in, ask what happens if you are not happy after three months, and who keeps the accounts if you leave."),
   ("Can I do local SEO myself?", "Yes, much of it. Your Google Business Profile and Google Search Console are free, and our Google Business Profile checklist covers the basics. The cost is your time each week, plus the website and technical work, which is where many owners hire help."),
   ("Can anyone guarantee a #1 ranking on Google?", "No. Google says no one can guarantee a #1 ranking on Google. Treat any guarantee as a red flag, whatever the price."),
   ("How much does Business Santa charge for local SEO?", "The first check is free. One-time fixes start at $120 for on-page work and $160 for technical work. Monthly local SEO for one location is $299 a month with no contract. Bigger plans, such as more locations or ads, are quoted after the free check."),
  ],
 },
 {
  "slug": "guides/duplicate-google-business-profile", "date": "2026-11-17", "nav": "Duplicate Google profile",
  "src": (("https://support.google.com/business/answer/4669139", "Google Business Profile Help: Resolve duplicate profiles and ownership issues"),),
  "also": (("/guides/why-my-business-is-not-on-google-maps", "Why isn't my business showing up on Google Maps? 10 fixes"), ("/guides/google-business-profile-verification-problems", "Google Business Profile verification problems, and how to fix them"), ("/guides/google-reviews-disappeared", "Reviews missing after a merge? Why Google reviews disappear"), ("/guides/wrong-location-on-google-maps", "Showing in the wrong place on Maps? Fix your pin")),
  "title": "Duplicate Google Business Profile: Find and Fix | Business Santa",
  "desc": "Two Google listings for one business? How to find a duplicate Google Business Profile, remove or merge it, claim one you do not control, and appeal.",
  "h1": "Duplicate Google Business Profile:", "h1ac": "how to find and remove it",
  "answer": "Google allows only one Business Profile per business, and it hides profiles it marks as duplicates from Search and Maps. To fix a duplicate listing, search Google Maps for your business name and phone number to find every copy, keep your verified profile, and then remove the extra one: delete it if it is in your own account, report it on Google Maps as a duplicate so Google can merge it, or request access if someone else owns it. Never fix a move or a new service by making a new profile: update the one you have.",
  "list_h": "How to find and remove it, <span class=\"ac\">step by step</span>",
  "items": [
   ("Find every listing first", "On Google Maps, search your business name, your phone number and any old names or past addresses. Note each listing that is really your business, including ones made by a past employee, an old agency or a customer."),
   ("Decide which profile to keep", "Keep the verified profile you manage, with your current name, address or service area and phone. Write down what the other listing has, such as reviews or photos, before you change anything."),
   ("Delete a duplicate in your own account", "If you made a second profile by mistake, Google says you can remove it without affecting your verified listing. Removing it also deletes its content and linked managers, so check you have picked the right one."),
   ("Report a duplicate you do not manage", "If the extra listing is on Maps and not in your account, open it on Google Maps, choose Suggest an edit, and report that it is a duplicate of your business. Google calls this a merge request and reviews every one."),
   ("Know what a merge keeps", "Google says the profiles must be the same business with the same info. Reviews are combined, but replies to reviews may be lost."),
   ("Someone else owns the duplicate", "Request access from the current owner through your Business Profile. Google gives the owner 3 days to respond. If they deny it, you can appeal, and if they do not respond, you may be able to claim the profile, although Google says that option is not always available."),
   ("Lost the login to an old profile", "If you set up a profile years ago and cannot get into that Google account, use Google's Accounts troubleshooter to recover it before you request access."),
   ("Moved or added a service? Do not make a new profile", "Google says to update the address on your existing profile when you move, and to list every service on one profile instead of making a profile per service."),
   ("Your real profile was marked as a duplicate", "Contact Google Business Profile support to appeal. Google says both businesses must be eligible and distinct, and if they serve customers at the same location you must show evidence of permanent signage for both."),
   ("Two real businesses at one address are allowed", "Each can have its own profile if it has a different name, clearly different signage and is eligible for a profile, such as separate brands or individual practitioners."),
   ("Then keep your details the same everywhere", "Use the same business name, phone and address or service area on your website, Bing, Apple Maps, Yelp and the directories for your trade, so there is one clear version of your business online."),
  ],
  "faq": [
   ("Why does Google hide a duplicate Business Profile?", "Google allows one profile per business. Profiles it marks as duplicates are hidden from Search and Maps, for example when a verified profile already exists for the same business or several profiles share one address."),
   ("Will I lose my reviews if Google merges two listings?", "Google says reviews are combined when duplicates are merged, but replies to reviews may be lost. If you delete a profile instead, its content goes with it."),
   ("Can I have a separate profile for each service?", "No. Google says not to create separate Business Profiles for each service. List all your services on one profile."),
   ("I moved. Should I make a new profile for the new address?", "No. Google says to update the address on your existing profile rather than create a new one."),
   ("How long does a duplicate merge take?", "Google says all merge requests are subject to review and does not give a fixed time. Check the listing on Maps again after a few days."),
  ],
 },
 {
  "slug": "guides/google-business-profile-calls-dropped", "date": "2026-11-17", "nav": "Calls from Google dropped",
  "src": (("https://support.google.com/business/answer/9918094", "Google Business Profile Help: Understand your Business Profile performance and insights"),
          ("https://support.google.com/business/answer/3480441", "Google Business Profile Help: Understand Google updates on your Business Profile"),
          ("https://support.google.com/business/answer/3038311", "Google Business Profile Help: Understand what happens to your Business Profile edits")),
  "also": (("/guides/google-business-profile-suspended", "Google Business Profile suspended? How to get it back"), ("/guides/holiday-hours-on-google", "Holiday hours on Google: set them right"), ("/guides/duplicate-google-business-profile", "Duplicate Google Business Profile: how to find and remove it"), ("/guides/google-business-profile-marked-closed", "Google says you are closed? How to reopen")),
  "title": "Calls From Google Dropped? What to Check First | Business Santa",
  "desc": "Calls from your Google Business Profile suddenly dropped? Check the phone number, hours, Google updates, suspension, duplicates and rankings, in that order.",
  "h1": "Calls from Google suddenly dropped?", "h1ac": "What to check first",
  "answer": "When calls from Google drop suddenly, check the simple things first: that the phone number on your Google Business Profile is still yours and rings through, that your hours do not show you as closed, and that Google has not changed your profile from another source, which shows as blue text in the profile editor. Then check that the profile is not suspended, hidden as a duplicate or stuck on an edit under review, and only then look at rankings, reviews and the season. Your Performance report shows the calls Google counts, which are taps on the call button on your profile.",
  "list_h": "What to check, <span class=\"ac\">in this order</span>",
  "items": [
   ("Confirm the drop in your Performance report", "In your Business Profile, open Performance and compare the same weeks last month and last year. Google counts a call each time someone taps the call button on your profile, so calls from your website or ads are not in this number."),
   ("Call your own number from Google", "Tap the call button on your profile from another phone. Check that it rings, that call forwarding still works, that the voicemail box is not full, and that any call tracking number on the profile is still active."),
   ("Check that the phone number is still yours", "Google can update your profile from other sources, such as user reports. In the profile editor, info Google changed shows in blue, and a notice appears at the top. Fix anything wrong straight away."),
   ("Answer suggested edits within 4 days", "Google says it may notify you about some suggested edits, and you have 4 days to accept or reject them before Google may publish them if other public info supports them. Check your email and the profile for these notices."),
   ("Check your hours and status", "Wrong hours, missing holiday hours or a profile marked temporarily closed can make you look shut when people search. Fix main hours first, then special hours."),
   ("Look for a pending or rejected edit", "Google reviews edits to verified profiles. Most take about 10 minutes, but Google says some take up to 30 days, and edits Google cannot confirm may not be approved. A changed name, category or address that is still under review can explain a sudden change."),
   ("Check the profile is not suspended", "Search your business name on Google Maps. If the profile is missing, or your dashboard shows a suspension notice, the calls stop with it. Fix the cause before you appeal."),
   ("Check for a duplicate listing", "Google hides profiles it marks as duplicates. If an old or second listing exists, the wrong one may be the one showing."),
   ("Check your primary category", "If your category was changed by you, a manager or a Google update, you can stop showing for your main searches. Set it back to the most accurate one."),
   ("Then check rankings and reviews", "Search your main service and town from where your customers are, not from your office. Google ranks local results on relevance, distance and prominence, so a new competitor nearby or lost reviews can push you down."),
   ("Rule out the season and your ads", "Many trades are seasonal, so compare with the same month last year. If you run Google Ads or Local Services Ads, check budgets, billing and paused campaigns in those accounts too, since those calls are tracked there."),
  ],
  "faq": [
   ("Does the Performance report count every call from Google?", "No. Google says the calls metric counts taps on the call button on your Business Profile. Calls from your website, ads or people who dial the number by hand are not counted there."),
   ("Why is my Performance data delayed?", "Google says the searches metric updates at the start of each month and can take up to 5 days to show. Performance data is only available for verified profiles."),
   ("Can Google change my phone number without asking?", "Google can update profile info using other sources, such as user reports, and some changes can go live without your review. Check your profile regularly for blue text and update notices."),
   ("How long can a Business Profile edit take to go live?", "Google says most edits take up to 10 minutes to review, but some can take up to 30 days."),
  ],
 },
]

GUIDES += [
 {
  "slug": "guides/google-business-profile-marked-closed", "date": "2026-11-18", "nav": "Shows closed on Google",
  "src": (("https://support.google.com/business/answer/15300196", "Google Business Profile Help: Mark your business as closed"),
          ("https://support.google.com/business/answer/15300571", "Google Business Profile Help: Mark your business as reopened"),
          ("https://support.google.com/business/answer/3480441", "Google Business Profile Help: Understand Google updates on your Business Profile")),
  "also": (("/guides/holiday-hours-on-google", "Closed only for the holiday? Set special hours instead"), ("/guides/google-business-profile-calls-dropped", "Calls from Google dropped? What to check first"), ("/guides/duplicate-google-business-profile", "Two listings for your business? Find and remove the duplicate")),
  "title": "Google Says My Business Is Closed: How to Fix It | Business Santa",
  "desc": "Google shows your business as temporarily or permanently closed? How to reopen it, when not to, and why a holiday closure belongs in special hours.",
  "h1": "Google says your business is closed?", "h1ac": "How to fix it",
  "answer": "If Google shows your business as temporarily or permanently closed and you are open, reopen it in your Business Profile: choose Edit profile, then Hours, then Open with main hours, set your days and times and save. Google says a profile marked permanently closed by mistake can be reopened, but if it was marked closed because you moved or changed your name, do not reopen it. For short closures such as Thanksgiving or Christmas, Google says to use special hours, not a temporarily closed status.",
  "list_h": "How to fix it, <span class=\"ac\">step by step</span>",
  "items": [
   ("Check what Google shows", "Search your business name on Google and on Google Maps from a phone. Note whether it says Temporarily closed or Permanently closed, and check the hours shown."),
   ("Check who changed it", "Open your Business Profile and look for a notice at the top or info in blue in the profile editor. Google says it can update profiles from other sources, such as user reports, and blue text shows what it changed."),
   ("Reopen the profile", "Choose Edit profile, then Hours. In Business hours, choose Edit, then Open with main hours, tick each day you are open, set the times and save. Google says the profile is then no longer marked temporarily or permanently closed."),
   ("Many locations? Reopen them together", "In Business Profile Manager, select the locations, choose Actions, then Open, and confirm Mark as open."),
   ("Do not reopen after a move or a name change", "Google says that if the profile was marked permanently closed as part of a location or name change, you should not reopen it. Add and verify a new profile instead, and contact Google if you want reviews moved."),
   ("Closing for the holiday? Use special hours", "Google says to use special hours for closures of 7 days or less. Temporarily closed is for closures longer than 7 days, the off season, or closing indefinitely."),
   ("Know the cost of Temporarily closed", "Google says temporarily closed businesses can rank below open ones for broad searches. Switch back to open as soon as you reopen."),
   ("Answer Google's emails", "Google may email you when it gets an update that your location is closed, and you have 4 days to accept or reject some suggested edits. Check the inbox of the Google account that manages the profile."),
   ("Make your website and listings agree", "Show the same hours on your website, Apple Maps, Bing, Yelp and Facebook, so the info Google reads elsewhere matches your profile."),
   ("Check again in a few days", "Most profile edits are reviewed in about 10 minutes, but Google says some can take up to 30 days. Search your business again to confirm it shows as open."),
  ],
  "faq": [
   ("Why does Google say my business is permanently closed?", "Usually because someone marked it closed, a user reported it closed, or Google updated it from other sources. It can also happen after a move or a name change. Check the profile editor for blue text and notices to see what changed."),
   ("Should I mark my business temporarily closed for Thanksgiving?", "No. Google says to use special hours for closures of 7 days or less. Temporarily closed is meant for longer closures, and it can make you rank below open businesses."),
   ("Does a permanently closed business still show on Google?", "Yes. Google says a permanently closed profile may still appear on Search and Maps, clearly marked as closed, which is why fixing it quickly matters."),
   ("How long does it take to show as open again?", "Google says most edits go live within minutes, but some reviews can take up to 30 days. Search your business again after a few days."),
  ],
 },
 {
  "slug": "guides/wrong-location-on-google-maps", "date": "2026-11-18", "nav": "Wrong location on Maps",
  "src": (("https://support.google.com/business/answer/2853879", "Google Business Profile Help: Manage your business address"),
          ("https://support.google.com/business/answer/3038311", "Google Business Profile Help: Understand what happens to your Business Profile edits")),
  "also": (("/guides/why-my-business-is-not-on-google-maps", "Why isn't my business showing up on Google Maps? 10 fixes"), ("/guides/google-business-profile-verification-problems", "Asked to verify again after an address change?"), ("/guides/duplicate-google-business-profile", "Old address still showing? Check for a duplicate listing")),
  "title": "Wrong Location on Google Maps? Fix Your Business Pin | Business Santa",
  "desc": "Your business shows in the wrong place on Google Maps? How to fix the address, move the map pin, hide the address for a service area, and what to avoid.",
  "h1": "Wrong location on Google Maps?", "h1ac": "How to fix your business pin",
  "answer": "If your business shows in the wrong place on Google Maps, open your Business Profile, choose Edit profile, then Location, and check the address first: Google asks for the full official street address, with suite or unit. If the address is right but the marker is not, Google lets you adjust the pin and move the map until the marker sits on your business. If customers do not come to you, hide the address and set a service area instead. Edits usually show fast, but Google says some reviews take up to 30 days.",
  "list_h": "How to fix it, <span class=\"ac\">step by step</span>",
  "items": [
   ("See what customers see", "Search your business on Google Maps from a phone, not only from your office. Check the address line, where the marker sits, and the directions it gives."),
   ("Fix the address first", "In Edit profile, open Location. Google asks for a complete, accurate street address including building, suite or floor, with only official address details."),
   ("Then move the pin", "If the address is right but the marker is in the wrong spot, choose Adjust and move the map until the marker sits on your door. Google allows this when it cannot find your business at the address or the address has no street number."),
   ("Customers do not come to you? Hide the address", "Google says businesses that serve customers at their location should show it, and service-area businesses, such as plumbers or roofers, can hide the address and list the towns or areas they serve. If you hide it and add no service area, Google picks one for you."),
   ("Use landmarks only when the address fails", "Google says cross-streets or landmarks belong in the address only where the official address is not accurate, for example in a large complex."),
   ("Moved? Change the address on your profile", "Update the address on your existing profile. Do not make a new profile for the new address, which creates a duplicate. You may be asked to verify again."),
   ("Check for an old listing at the old address", "If an older or duplicate listing still points to your old spot, it can be the one people see. Find it on Maps and report it as a duplicate or as moved."),
   ("Match your address everywhere", "Use the exact same address or service area on your website, Apple Maps, Bing, Yelp and your trade directories. Fix the old address wherever it still appears."),
   ("Give the edit time, then check", "Google says most edits take up to 10 minutes to review but some can take up to 30 days. Check the marker and directions again after a few days."),
  ],
  "faq": [
   ("Why is my business pin in the wrong place on Google Maps?", "Usually because the address is incomplete, Google matched it to the wrong spot, the address changed, or an old listing is still showing. Fix the address first, then adjust the pin."),
   ("Can I move my Google Maps pin myself?", "Yes. In your Business Profile, open Location, choose Adjust and move the map until the marker sits on your business."),
   ("Should a service-area business show its address?", "No, not if customers do not visit you there. Google says service-area businesses can hide the address and list the areas they serve instead."),
   ("How long does a location fix take on Google Maps?", "Google says edits usually appear quickly, but a review can take up to 30 days. Check the listing again after a few days."),
  ],
 },
]

# ---------- Roofing topic cluster: extra pillar sections and the guides that support it ----------
ROOF_EXTRA = [
 ("What our SEO services for roofers <span class=\"ac\">include</span>",
  "<div class=\"grid\"><div class=\"card\"><h3>First month: the foundation</h3><p>A full check of your Google Business Profile against the searches in your service area, the right primary and secondary categories, every roofing service listed, your real service area, and your name, address and phone made to match on Google, Bing, Apple Maps, the BBB, Angi and Yelp.</p></div><div class=\"card\"><h3>Every month: steady proof</h3><p>Job photos and posts on your profile, a simple review link for happy homeowners, replies to reviews, one new or better service or town page, and a report of calls, direction requests and searches you can check in your own Google account.</p></div><div class=\"card\"><h3>Before storm season</h3><p>Storm damage, hail damage and insurance claim pages ready before the searches spike, plus profile posts that tell homeowners you are taking inspections. See <a href=\"/guides/roofing-leads-after-a-storm\">how roofers get more leads after a storm</a>.</p></div><div class=\"card\"><h3>Always: ChatGPT and AI answers</h3><p>Your company, towns and track record described the same way on your site and the directories AI assistants read, so they can name you when a homeowner asks who to call.</p></div></div>"),
 ("Local SEO or organic SEO: <span class=\"ac\">where roofers need to show up</span>",
  "<div class=\"grid\"><div class=\"card\"><h3>Local results: the map</h3><p>Searches like \"roofer near me\" and \"roof repair [town]\" show a map with three companies at the top. Google ranks these on relevance, distance and prominence, so your Google Business Profile, your reviews and how close you are to the searcher decide most of it.</p></div>"
  "<div class=\"card\"><h3>Organic results: the website</h3><p>Below the map are the regular results. Searches like \"how much does a new roof cost\" or \"does insurance cover hail damage\" often show no map at all. These depend on your website: a clear page for each service and town, honest answers to cost and insurance questions, and a site that loads fast on phones.</p></div>"
  "<div class=\"card\"><h3>Why a roofer needs both</h3><p>The map brings the ready-to-hire calls from nearby. The website wins the research searches and the towns at the edge of your service area, where you are too far away to make the map. Each one helps the other: your profile links to your pages, and your pages back up the services on your profile.</p></div></div>"),
 ("Google Maps for roofing companies: <span class=\"ac\">the part that brings calls</span>",
  "<p>Most roofers are service-area businesses: you go to the homeowner, they do not come to you. Google expects you to set the towns or ZIP codes you serve and hide an address customers cannot visit. Choose Roofing contractor as the primary category, list every roofing service in the homeowner's words, add job photos every month, and never add keywords to the business name, which can get a profile suspended. The step-by-step version is in our <a href=\"/guides/google-business-profile-for-roofers\">Google Business Profile optimization guide for roofers</a>, and if Google keeps asking you to verify, see <a href=\"/guides/google-business-profile-verification-problems\">verification problems and how to fix them</a>.</p>"),
 ("Storm season: <span class=\"ac\">why timing decides the work</span>",
  "<p>Searches for storm damage, hail damage and emergency tarping jump the days after a storm. Pages and profile changes take time to be found, so a roofing SEO agency should get your storm pages live and your profile ready months before your local hail, wind or hurricane season, not the week it hits. In winter, the work shifts to ice dams, leaks and inspections. See <a href=\"/guides/roofing-leads-after-a-storm\">the storm season playbook for roofers</a> and <a href=\"/guides/winter-roofing-leads\">how roofers get found in winter</a>.</p>"),
 ("What a roofing SEO agency <span class=\"ac\">costs</span>",
  "<p>Prices vary with how competitive your market is, how many towns you serve and how much needs fixing today. Ours are public: the first check is free, one-time fixes start at $120 for on-page work and $160 for technical work, and monthly local SEO for one location is $299 a month with no contract. For what drives the price and the red flags to watch for, read <a href=\"/guides/roofing-seo-cost\">how much roofing SEO costs</a>, and for survey averages across all trades, <a href=\"/guides/local-seo-cost\">how much local SEO costs per month</a>.</p>"),
 ("Hiring a local SEO agency for roofing companies: <span class=\"ac\">the first 90 days</span>",
  "<ol class=\"steps\"><li><b>Week 1: free check</b>We search like your customers do in your towns and send your rank on the map, the 3 companies above you and your top 3 fixes. No cost, no contract.</li><li><b>Weeks 2 to 4: profile and website fixes</b>Categories, services, service area, photos, tap-to-call and the estimate form. These are the changes that can help within weeks.</li><li><b>Months 2 and 3: pages and reviews</b>Service and town pages that answer what homeowners type, and a steady flow of reviews that name the job and the town. Rankings across a whole service area usually build over three to six months.</li></ol><p>Want to know the budget first? Read <a href=\"/guides/roofing-seo-cost\">how much roofing SEO costs</a> and <a href=\"/guides/roofing-seo-keywords\">the roofing keywords homeowners use</a>.</p>"),
 ("Your roofing website, <span class=\"ac\">kept in shape</span>",
  "<p>Your website is where a search becomes an inspection request. It needs your phone number and an estimate button at the top, a page for each service (repairs, replacements, storm damage, gutters, commercial), real job photos, and proof: licenses, insurance, warranties and reviews. It also needs looking after. Broken pages, a slow load on phones and an expired security certificate quietly cost you rankings. Our monthly plan covers this website maintenance along with the SEO.</p>"),
 ("Local Services Ads or SEO: <span class=\"ac\">which first?</span>",
  "<p>Google Local Services Ads put a Google Screened or Google Guaranteed badge above everything else, and you pay per lead. SEO brings the free calls from the map and the regular results, and keeps working when you stop paying. Most roofing companies do best with both. A strong Google Business Profile and steady reviews help your ads and your free rankings at the same time.</p>"),
 ("Choosing a roofing SEO company: <span class=\"ac\">5 questions to ask</span>",
  "<ol class=\"steps\"><li><b>Will I see every change?</b>A good roofing SEO company shows you what it changes on your profile and website, before and after.</li><li><b>Can I check results myself?</b>You should see calls, direction requests and searches in your own Google Business Profile and Search Console, not only in their report.</li><li><b>Do you promise #1?</b>Walk away if they do. Google says no one can guarantee a ranking.</li><li><b>Do I own everything?</b>Your profile, website, pages and reviews should stay yours if you leave.</li><li><b>What happens in storm season?</b>Ask how they prepare your pages and profile before the storms, not after.</li></ol>"),
]

ROOF_GUIDES = [
 {
  "slug": "guides/roofing-seo-keywords", "parent": "seo-for-roofers",
  "title": "Roofing SEO Keywords: 56 Keywords for Roofing Companies | Business Santa",
  "desc": "Roofing SEO keywords: 56 roofer keywords homeowners type, grouped by job, which to target first, and how to see your own roofing keyword data free.",
  "also": (("/seo-for-roofers", "SEO services for roofers: what we do for roofing companies"), ("/results/hvac-seo-durham-nc", "Case study: #2 on Google for \"hvac company durham nc\""), ("/guides/google-business-profile-for-roofers", "Google Business Profile optimization for roofers")),
  "h1": "Roofing SEO keywords:", "h1ac": "56 keywords for roofing companies",
  "answer": "The best roofing SEO keywords for a roofing company are the ones homeowners type when they are ready to hire: \"roofer near me\", \"roof leak repair\", \"roof replacement cost\", \"storm damage roof repair\" and the same searches with your town's name. Group them by the job they describe, give each group its own page, and use the homeowner's words in your titles, headings and Google Business Profile services.",
  "groups": [
   ("Ready to hire", ["roofer near me", "roofing contractor near me", "roofing company near me", "best roofer in [town]", "local roofers", "roofing contractors open now", "licensed roofer [town]", "roofer free estimate"]),
   ("Repairs", ["roof leak repair", "roof repair near me", "emergency roof repair", "fix leaking roof", "shingle replacement", "flat roof repair", "roof flashing repair", "chimney leak repair"]),
   ("Replacement", ["roof replacement", "new roof cost", "roof replacement cost [town]", "metal roof installation", "shingle roof replacement", "how long does a new roof take", "reroofing contractor", "roof financing"]),
   ("Storm and insurance", ["storm damage roof repair", "hail damage roof", "wind damage roof repair", "roof insurance claim help", "roof tarp service", "emergency tarping", "does insurance cover roof replacement", "storm roofer near me"]),
   ("Inspections and upkeep", ["roof inspection near me", "free roof inspection", "roof inspection for home sale", "gutter installation", "gutter cleaning", "roof maintenance", "skylight repair", "attic ventilation"]),
   ("Materials", ["asphalt shingle roof", "metal roofing contractor", "tile roof repair", "TPO roofing", "slate roof repair", "cedar shake roof", "standing seam metal roof", "solar roof installer"]),
   ("Commercial", ["commercial roofing contractor", "commercial roof repair", "flat roof contractor", "EPDM roofing", "warehouse roof repair", "commercial roof inspection", "roof coating contractor", "industrial roofing company"]),
  ],
  "items": [
   ("One page per job group", "A page for repairs, one for replacements, one for storm damage, one for inspections. Each answers the questions behind its searches."),
   ("One page per town you really serve", "Real jobs, photos and reviews from that town. Thin pages that only swap the town name do not help."),
   ("Match your Google Business Profile services", "List the same services on your profile, in the same words homeowners use."),
   ("Use the words in titles and headings", "\"Roof leak repair in Plano\" beats \"Quality roofing solutions\"."),
   ("Answer the cost questions", "Homeowners search for prices. Give honest ranges or what changes the price, even if you quote each job."),
   ("Target the keywords closest to a call first", "Start with repair, replacement and storm searches plus your main town. Broad words like \"roofing\" bring visits from people who are not ready to hire."),
   ("See your own roofing keyword data for free", "In Google Search Console, Performance then Queries shows the searches your website appears for. In your Google Business Profile, the Performance report shows the searches people used to find your profile. Check both every month."),
   ("Proof the service plus town approach works", "Our client Hays HVAC, a home services company in Durham, NC, ranked #2 on Google US for \"hvac company durham nc\" (live Google check, 14 November 2026) with a page per service and articles that answer cost questions. Roofing keywords follow the same pattern."),
  ],
  "faq": [
   ("Where do I find keyword data for my roofing company?", "Free, in your own accounts: Google Search Console shows the searches your website appears for, with impressions, clicks and position, and your Google Business Profile Performance report shows the searches that found your profile."),
   ("What is the most important roofing keyword?", "Usually \"roofer near me\" and \"roof repair near me\". They show up on Google Maps, so they depend mostly on your Google Business Profile, reviews and how close you are."),
   ("Should I target every town around me?", "Only the towns you really serve and can prove with jobs and reviews. Start with the ones that matter most to your business."),
   ("Do I need a separate page for each keyword?", "No. One page per job group or town is enough. Similar searches like \"roof leak repair\" and \"fix leaking roof\" belong on the same page."),
  ],
 },
 {
  "slug": "guides/google-business-profile-for-roofers", "parent": "seo-for-roofers",
  "title": "Google Business Profile Optimization for Roofers: Google Maps Guide | Business Santa",
  "desc": "Google Business Profile optimization for roofers: category, services, service area, photos, reviews and posts that rank a roofing company on Google Maps.",
  "nav": "Google profile for roofers",
  "also": (("/seo-for-roofers", "SEO services for roofers"), ("/guides/google-business-profile-verification-problems", "Verification problems, and how to fix them"), ("/guides/google-reviews-disappeared", "Google reviews disappeared? Why and what to do")),
  "h1": "Google Business Profile optimization for roofers:", "h1ac": "rank on Google Maps",
  "answer": "Google Business Profile optimization for roofers is the main part of Google Maps optimization for a roofing company. To rank on Google Maps, set the primary category to Roofing contractor, list every roofing service you offer, set your real service area, add job photos every month, get steady reviews that mention the work and the town, and post updates before and after storms. Google ranks map results on relevance, distance and prominence, and these steps improve the two you control.",
  "items": [
   ("Primary category: Roofing contractor", "This one choice decides most of the searches you can show up for. Add secondary categories only for work you really do, like gutter or siding work."),
   ("List every service", "Roof repair, roof replacement, storm damage repair, roof inspection, gutters, metal roofing, commercial roofing. Use the homeowner's words."),
   ("Set a real service area", "Most roofers visit customers, so set the towns or ZIP codes you serve and hide your address if customers do not come to you."),
   ("Add job photos every month", "Before and after shots, crews at work, finished roofs. Fresh photos show an active business and help people trust you."),
   ("Ask for a review after every job", "Send a text link the day the job is done. Reviews that mention \"new roof in Plano\" or \"fixed our leak fast\" help for those searches."),
   ("Reply to every review", "Thank people, keep it short, and handle complaints calmly. Homeowners read replies."),
   ("Post before and after storms", "A post when a storm is forecast, and another with your availability afterwards. It shows you are local and ready."),
   ("Keep hours and phone accurate", "If you take emergency calls, say so, and answer the phone in those hours."),
   ("Use the booking or quote link", "Point it to a short estimate form on your website, not your home page."),
   ("Never add keywords to your business name", "\"Smith Roofing\" not \"Smith Roofing Best Roofer Dallas\". Keyword stuffing breaks Google's rules and can get the profile suspended."),
   ("Verify as a service-area business", "Most roofers are service-area businesses. For video verification, show street signs near your business address, your tools or branded truck, and proof you run the business, such as unlocking the truck or a business permit in the company name."),
   ("Measure it in your own Performance report", "Your Business Profile Performance report shows calls, direction requests, website clicks and the searches that found you. Note the numbers before you start and compare each month."),
  ],
  "faq": [
   ("What is Google Maps optimization for roofers?", "Making your roofing company show higher in the Google Maps results for searches like \"roofer near me\". Most of it happens in your Google Business Profile: category, services, service area, photos, reviews and posts, backed by a website with a page for each service and town."),
   ("Can someone do Google Business Profile optimization for roofers remotely?", "Yes. The work happens inside your own Business Profile, where you add a manager and keep ownership, and on your website. You see every change and every number yourself."),
   ("What category should a roofer use on Google?", "Roofing contractor as the primary category. Add secondary categories only for services you really offer."),
   ("Can a roofer hide their address on Google?", "Yes. If customers do not visit your office, set a service area and hide the address. That is how Google expects service-area businesses to set it up."),
   ("How many reviews does a roofing company need?", "There is no magic number. What matters is having more recent, detailed reviews than the roofers you compete with in your area, and getting them steadily."),
  ],
 },
 {
  "slug": "guides/roofing-leads-after-a-storm", "parent": "seo-for-roofers",
  "also": (("/seo-for-roofers", "Local SEO agency for roofing companies: storm-ready pages, Google Maps and reviews"), ("/guides/google-business-profile-for-roofers", "Google Business Profile optimization for roofers")),
  "title": "How Roofers Get More Leads After a Storm: SEO Playbook | Business Santa",
  "desc": "A storm-season SEO playbook for roofing companies: what to prepare before hail and wind season, what to do the week of a storm, and how to turn storm jobs into reviews.",
  "h1": "Storm season SEO:", "h1ac": "how roofers get the calls first",
  "answer": "Roofers who get the most leads after a storm prepare before it: storm damage and insurance pages already live, a Google Business Profile with storm services listed and fresh photos, and a fast way to request an inspection. In the storm week, post your availability, answer every call and message quickly, and afterwards ask every customer for a review that mentions the storm work.",
  "items": [
   ("Before the season: build the pages", "Storm damage repair, hail damage, wind damage, emergency tarping and insurance claim help, each on its own page with real photos."),
   ("Before the season: update your profile", "Add the storm services to your Google Business Profile, refresh photos, and check your hours and phone."),
   ("Before the season: make booking easy", "A short inspection form and a tap-to-call button at the top of every page."),
   ("Storm week: post your availability", "A Google Business Profile post and a website banner saying you are taking inspections in the affected towns."),
   ("Storm week: answer fast", "Homeowners call several roofers. The first one to answer usually gets the inspection."),
   ("Storm week: be clear and honest", "Explain your inspection, your licenses and how insurance claims work. Follow your state's rules on insurance claims and deductibles."),
   ("After: ask for reviews", "A review that says \"repaired our hail damage in two days\" helps you show up the next time a storm hits."),
   ("After: add the jobs to your town pages", "Photos and short write-ups of storm repairs make your town pages stronger for the next season."),
  ],
  "faq": [
   ("When should a roofer prepare for storm season?", "A few months before your local hail or hurricane season. Pages and profile changes need time to be found and ranked."),
   ("Do storm damage pages really help?", "Yes. Searches like \"hail damage roof repair\" spike right after storms, and the roofers with a clear page for it are the ones that show up."),
   ("Should I run ads during a storm?", "Ads can help in a short spike. SEO makes sure you also show up in the free map and search results, which many homeowners trust more."),
  ],
 },
 {
  "slug": "guides/roofing-seo-cost", "also": (("/seo-for-roofers", "SEO agency for roofers: what a local SEO agency for roofing companies does"), ("/guides/local-seo-cost", "How much local SEO costs per month for any small business (2026 benchmarks)")), "parent": "seo-for-roofers",
  "title": "How Much Does Roofing SEO Cost? Honest Pricing Guide | Business Santa",
  "desc": "What roofing SEO costs, what drives the price, what a fair package includes, and red flags. With Business Santa's own prices: free check, fixes from $120.",
  "h1": "How much does roofing SEO cost?", "h1ac": "An honest answer",
  "answer": "Roofing SEO costs depend on how competitive your market is, how many towns you want to rank in, and the state of your Google Business Profile and website today. With Business Santa, the first check is free, one-time fixes start at $120 for on-page work and $160 for technical work, monthly local SEO for one location is $299 a month with no contract, and bigger plans are priced after the free check so you only pay for what your company needs.",
  "items": [
   ("Your market", "A roofer in a big metro with dozens of competitors needs more work than one in a small town."),
   ("How many towns you serve", "Each town you want to rank in needs its own proof: a page, jobs, photos and reviews."),
   ("Where you start", "A complete profile and a fast website cost less to improve than a new profile and a slow, one-page site."),
   ("What is included", "A fair package covers your Google Business Profile, website fixes, service and town pages, review requests, listings and a monthly report you can check yourself."),
   ("Red flag: guaranteed #1", "No one can guarantee a ranking. Google says so."),
   ("Red flag: long lock-in contracts", "Good work keeps clients without a 12 month contract."),
   ("Red flag: no access", "You should own your profile, website and reviews, and see every change."),
  ],
  "faq": [
   ("Is roofing SEO worth the money?", "For most roofers, yes. One roof replacement can be worth thousands of dollars, so a few extra jobs a year usually cover the cost."),
   ("Can I do roofing SEO myself?", "Some of it. Our Google Business Profile guide for roofers covers the basics. Many owners do that part and hire help for the website and technical work."),
   ("How long before roofing SEO pays off?", "Profile fixes can help within weeks. Ranking across your service area usually builds over three to six months."),
  ],
 },
]

# ---------- Dental topic cluster: extra pillar sections and the guides that support it ----------
HHS_NVD = ("https://www.hhs.gov/hipaa/for-professionals/compliance-enforcement/agreements/new-vision/index.html", "HHS: Settlement with New Vision Dental over patient information in online review replies")

DENT_EXTRA = [
 ("Your practice website, <span class=\"ac\">kept in shape</span>",
  "<p>Your website is where a search becomes a booked appointment. It needs online booking or a tap-to-call button at the top, a page for each treatment, the insurance plans you accept, new-patient information, and your dentists with their credentials. It also needs looking after. Broken booking links, a slow load on phones and outdated hours quietly send patients to the practice down the street. Our monthly plan covers this website maintenance along with the SEO.</p>"),
 ("Google Ads or SEO: <span class=\"ac\">which first?</span>",
  "<p>Google Ads can bring emergency and implant patients quickly, and you pay for every click. SEO brings the free calls from the map and the regular results, and keeps working when you stop paying. Most practices do best with both: ads for the high-value treatments while SEO builds, and a strong Google Business Profile that helps both.</p>"),
 ("Choosing a dental SEO company: <span class=\"ac\">5 questions to ask</span>",
  "<ol class=\"steps\"><li><b>Will I see every change?</b>A good dental SEO company shows you what it changes on your profile and website, before and after.</li><li><b>Can I check results myself?</b>You should see calls, booking clicks and searches in your own Google Business Profile and Search Console, not only in their report.</li><li><b>Do you promise #1?</b>Walk away if they do. Google says no one can guarantee a ranking.</li><li><b>Do I own everything?</b>Your profile, website, pages and reviews should stay yours if you leave.</li><li><b>How do you protect patient privacy?</b>SEO work should never need patient records. Ask how they handle review replies and patient photos. If a vendor will see patient information, HIPAA requires a business associate agreement.</li></ol>"),
]

DENT_GUIDES = [
 {
  "slug": "guides/dental-seo-keywords", "parent": "seo-for-dentists", "nav": "Dental SEO keywords",
  "title": "Dental SEO Keywords: 50+ Searches Patients Use | Business Santa",
  "desc": "The dental SEO keywords patients actually type, grouped by need: booking, emergencies, cosmetic, implants, insurance and kids, and how to turn them into pages.",
  "h1": "Dental SEO keywords:", "h1ac": "what patients really search",
  "answer": "What keywords should a dental practice target? Five groups: service plus city (\"dental implants [city]\"), emergency, insurance and cost, cosmetic, and near me. Give each group its own page in the patient's words; \"dentist near me\" depends mostly on your Google Business Profile.",
  "also": (("/guides/dental-seo-cost", "Dental SEO cost"), ("/guides/google-business-profile-for-dentists", "Google Business Profile for dentists"), ("/seo-for-dentists", "Dental SEO services")),
  "groups": [
   ("Ready to book", ["dentist near me", "dentist taking new patients", "best dentist in [city]", "family dentist near me", "dentist open Saturday", "dentist open late", "dental office near me", "general dentist [city]"]),
   ("Emergencies", ["emergency dentist near me", "emergency dentist open now", "same day dentist", "tooth pain dentist", "broken tooth repair", "dentist for swollen face", "lost filling", "walk in dentist"]),
   ("Cleanings and checkups", ["teeth cleaning near me", "dental checkup", "deep cleaning teeth", "dental x rays", "gum disease treatment", "fluoride treatment", "dental exam cost", "cleaning without insurance"]),
   ("Cosmetic", ["teeth whitening near me", "veneers cost", "cosmetic dentist [city]", "smile makeover", "dental bonding", "porcelain veneers", "gummy smile fix", "chipped tooth repair"]),
   ("Straightening", ["Invisalign near me", "Invisalign cost", "clear aligners", "braces for adults", "orthodontist near me", "Invisalign vs braces", "retainers", "teeth straightening"]),
   ("Implants and repairs", ["dental implants near me", "dental implants cost", "all on 4 implants", "dental crown", "root canal near me", "tooth extraction", "dentures near me", "dental bridge"]),
   ("Insurance and cost", ["dentist that takes Delta Dental", "dentist that accepts Medi-Cal", "dentist that takes Cigna", "dental membership plan", "dentist payment plans", "affordable dentist near me", "dentist no insurance", "dental financing"]),
   ("Kids and family", ["pediatric dentist near me", "kids dentist", "dentist for toddlers", "sedation dentist for kids", "family dentist", "first dental visit", "dentist for anxious patients", "sedation dentistry"]),
  ],
  "items": [
   ("One page per treatment group", "Emergencies, cleanings, cosmetic, Invisalign, implants. Each page answers what patients ask before they book: what happens, how long, and what it costs."),
   ("A clear insurance page", "List the plans you accept by name. Patients search for their insurance, and AI assistants read this page when they answer."),
   ("Match your Google Business Profile services", "List the same treatments on your profile, in the words patients use."),
   ("Use the words in titles and headings", "\"Emergency dentist in Pasadena, same-day visits\" beats \"Comprehensive dental care\"."),
   ("Answer the cost questions", "Patients search for prices. Give honest ranges or what changes the price, even if each treatment plan is quoted."),
  ],
  "faq": [
   ("What is the most important dental keyword?", "Usually \"dentist near me\" and \"emergency dentist near me\". They show up on Google Maps, so they depend mostly on your Google Business Profile, reviews and how close you are."),
   ("Should we target insurance plan names?", "Yes, if you really accept them. \"Dentist that takes Delta Dental\" is a ready-to-book search. List each plan by name on your insurance page."),
   ("Do we need a page for every keyword?", "No. One page per treatment group is enough. Similar searches like \"Invisalign near me\" and \"clear aligners\" belong on the same page."),
   ("What are the most searched dental keywords?", "Search counts change by city and by month, so we do not quote one national number here. To see real figures for your area, open Keyword Planner in a free Google Ads account (it shows monthly search ranges), and open Search Console, Performance, then Queries, to see the searches your own website already shows up for. Whatever the counts, the searches closest to a booking are the near me, emergency and insurance searches in the groups above."),
   ("What are the best keywords for dentist Google Ads (AdWords)?", "Google Ads is the new name for AdWords. Bid first on the searches closest to a booking: emergency searches (\"emergency dentist open now\"), high-value treatments with your city (\"dental implants [city]\", \"Invisalign [city]\") and the insurance plans you really accept. Add negative keywords such as \"jobs\", \"school\" and \"DIY\" so your ads skip people who are not looking for a dentist, and send each ad group to the matching treatment page, not your home page."),
   ("Which keywords should go on a dental website, and where?", "Put each group's main search in that page's title, its main heading and the first lines of the page, in the patient's own words (\"Emergency dentist in [city], same-day visits\"). List the insurance plans you accept by name on one page, and give each office its own location page. Use the same treatment words in your Google Business Profile services."),
   ("Where do keywords go in a Google Business Profile for dentists?", "In your categories (Dentist, or your specialty), your services list and your description, written the way patients search. Never add keywords to the business name: Google's guidelines do not allow it and it can get the profile suspended."),
  ],
 },
 {
  "slug": "guides/google-business-profile-for-dentists", "parent": "seo-for-dentists", "nav": "Google profile for dentists",
  "also": (("/guides/dental-seo-keywords", "Dental SEO keywords"), ("/guides/dental-seo-cost", "Dental SEO cost")),
  "title": "Google Business Profile for Dentists: Rank in the Map Pack | Business Santa",
  "desc": "How dental practices set up a Google Business Profile that ranks on Google Maps: categories, treatments, booking link, photos, HIPAA-safe reviews and hours.",
  "h1": "Google Business Profile for dentists:", "h1ac": "get into the map pack",
  "answer": "To rank a dental practice on Google Maps, choose the right primary category (Dentist, or your specialty), list every treatment, add an online booking link, post real photos of your office and team, get steady reviews and reply to them without confirming anyone is a patient, and keep hours and emergency availability accurate. Google ranks map results on relevance, distance and prominence, and these steps improve the two you control.",
  "items": [
   ("Pick the right primary category", "Dentist for general practices, or your specialty: Cosmetic dentist, Orthodontist, Pediatric dentist, Endodontist, Oral surgeon. Add secondary categories only for care you really provide."),
   ("List every treatment", "Cleanings, emergency visits, fillings, crowns, implants, Invisalign, whitening, root canals. Use the patient's words."),
   ("Add a booking link", "Point it to online booking or a short appointment form, not your home page."),
   ("Show your office and team", "Reception, treatment rooms, the building from the street, your dentists and staff. No patient photos unless you have their written permission."),
   ("Ask for reviews after visits", "Send a text link after the appointment. Ask every patient the same way: Google does not allow offering rewards for reviews."),
   ("Reply without confirming anyone is a patient", "Thank people in general terms and never mention a visit, treatment or insurance. See our HIPAA review reply guide."),
   ("Keep hours and emergencies accurate", "If you see same-day emergencies, say so in your description and answer the phone in those hours."),
   ("Mention insurance in your description", "Name the main plans you accept. It is one of the first things patients check."),
   ("One profile per real location", "Each office with its own address and staff gets its own profile. Never create profiles for places you do not see patients."),
   ("Never add keywords to your name", "\"Bright Smile Dental\" not \"Bright Smile Dental Best Dentist Pasadena\". Keyword stuffing breaks Google's rules and can get the profile suspended."),
  ],
  "faq": [
   ("What category should a dentist use on Google?", "Dentist for a general practice, or your specialty as the primary category. Add secondary categories only for services you really offer."),
   ("Can each dentist have their own Google profile?", "Google allows profiles for individual practitioners who see the public, with rules for solo and group practices. Follow Google's practitioner guidelines so profiles do not compete or get merged."),
   ("How many reviews does a dental practice need?", "There is no magic number. What matters is having more recent, detailed reviews than the practices you compete with nearby, and getting them steadily."),
   ("Can patients text our practice from Google?", "Yes, where Google offers it. Google Business Profile Help (Chat with customers from your Business Profile, read January 2, 2027) says a verified profile can add a Text message, WhatsApp or Facebook Messenger option: select Edit profile, then Contact, then Edit next to Chat, pick the option, enter a phone number that can receive texts (or a WhatsApp click-to-chat link, or an m.me link for Messenger) and select Save. Google says chat options are currently available for select regions, so the option may not show on every profile. Answer texts in general terms, the way you reply to reviews, and move anything about a patient's care to a phone call.",
    "Yes, where Google offers it. Google Business Profile Help (Chat with customers from your Business Profile, read January 2, 2027) says a verified profile can add a Text message, WhatsApp or Facebook Messenger option: select Edit profile, then Contact, then Edit next to Chat, pick the option, enter a phone number that can receive texts (or a WhatsApp click-to-chat link, or an m.me link for Messenger) and select Save. Google says chat options are currently available for select regions, so the option may not show on every profile. Answer texts in general terms, the way you <a href=\"/guides/dental-reviews-hipaa\">reply to reviews</a>, and move anything about a patient's care to a phone call. Not sure what your profile shows patients today? Our <a href=\"/google-profile-score\">free Google profile check</a> tells you."),
  ],
 },
 {
  "slug": "guides/dental-reviews-hipaa", "parent": "seo-for-dentists", "nav": "Dental reviews and HIPAA",
  "src": [HHS_NVD],
  "title": "Dental Reviews and HIPAA: How to Reply Without a Fine | Business Santa",
  "desc": "How dental practices can get more Google reviews and reply to good and bad ones without revealing patient information. Safe reply templates and the HIPAA cases to learn from.",
  "h1": "Dental reviews and HIPAA:", "h1ac": "how to reply without a fine",
  "answer": "A dental practice can reply to every review, as long as the reply never confirms that the reviewer is a patient or mentions a visit, treatment, insurance or bill, even if the patient wrote about it first. Federal regulators have fined dental practices for review replies that did exactly that, including a California practice that paid $23,000 in 2022. Use short, general replies and move any real conversation to a private phone call.",
  "items": [
   ("Never confirm they are a patient", "\"We're sorry your visit went badly\" already confirms it. Write about your practice and your standards instead."),
   ("Never repeat health details", "Not the treatment, the tooth, the insurance or the bill, even if the patient mentioned it in the review."),
   ("Never use a real name they did not use", "If the review is under a nickname, so is your reply."),
   ("Safe reply to a good review", "\"Thank you for the kind words. Our team works hard to make every visit easy and comfortable.\""),
   ("Safe reply to a bad review", "\"We take every concern seriously and would welcome the chance to talk. Please call our office manager at [number].\""),
   ("Take the conversation offline", "Fix the problem by phone. Many reviewers update their review after a good call."),
   ("Ask every patient the same way", "A text link after each visit. No rewards and no asking only happy patients: Google's rules forbid both."),
   ("Give your team a reply library", "Five or six approved replies that staff adapt, so nobody writes in frustration at 10pm."),
  ],
  "faq": [
   ("Can a dentist reply to Google reviews at all?", "Yes. Replying shows patients you care. The rule is what you say: nothing that confirms someone is a patient or reveals their care."),
   ("What if the patient already shared their treatment in the review?", "You still cannot discuss it. The patient can share their own information, but that does not give your practice permission to repeat or add to it."),
   ("Has any dental practice really been fined for a review reply?", "Yes. In 2022 a California practice, New Vision Dental, paid $23,000 to HHS after replies on Yelp included patient names, treatment and insurance details. A Dallas practice paid $10,000 in 2019 for a similar reply."),
  ],
 },
 {
  "slug": "guides/dental-seo-cost", "also": (("/guides/dental-seo-keywords", "Dental SEO keywords"), ("/guides/google-business-profile-for-dentists", "Google Business Profile for dentists"), ("/guides/local-seo-cost", "How much local SEO costs per month for any small business (2026 benchmarks)")), "parent": "seo-for-dentists", "nav": "Dental SEO cost",
  "title": "How Much Does Dental SEO Cost? Honest Pricing Guide | Business Santa",
  "desc": "What dental SEO costs, what drives the price, what a fair package includes, and red flags. With Business Santa's own prices: free check, fixes from $120.",
  "h1": "How much does dental SEO cost?", "h1ac": "An honest answer",
  "answer": "Dental SEO costs depend on how competitive your area is, how many locations and treatments you want to rank for, and the state of your Google Business Profile and website today. With Business Santa, the first check is free, one-time fixes start at $120 for on-page work and $160 for technical work, monthly local SEO for one location is $299 a month with no contract, and bigger plans are priced after the free check so you only pay for what your practice needs.",
  "items": [
   ("Your market", "A practice in a dense city area with dozens of dentists nearby needs more work than one in a small town."),
   ("Locations and treatments", "Each office and each high-value treatment you want to rank for, like implants or Invisalign, needs its own page and proof."),
   ("Where you start", "A complete profile and a fast website cost less to improve than a new profile and a slow, outdated site."),
   ("What is included", "A fair package covers your Google Business Profile, website fixes, treatment pages, HIPAA-safe review requests and replies, listings and a monthly report you can check yourself."),
   ("Red flag: guaranteed #1", "No one can guarantee a ranking. Google says so."),
   ("Red flag: long lock-in contracts", "Good work keeps clients without a 12 month contract."),
   ("Red flag: no access", "You should own your profile, website and reviews, and see every change."),
  ],
  "faq": [
   ("Is dental SEO worth the money?", "For most practices, yes. A new patient often stays for years, and one implant or Invisalign case can cover months of SEO."),
   ("Can we do dental SEO ourselves?", "Some of it. Our Google Business Profile guide for dentists covers the basics. Many practices do that part and hire help for the website and technical work."),
   ("How long before dental SEO pays off?", "Profile fixes can help within weeks. Ranking for \"dentist near me\" across your area usually builds over three to six months."),
  ],
 },
]

# ---------- Salon topic cluster: extra pillar sections and the guides that support it ----------
SALON_EXTRA = [
 ("Hair, nail, barber or spa: <span class=\"ac\">same playbook, different words</span>",
  "<p>A nail salon, a barbershop, a hair salon and a day spa all get found the same way: a complete Google Business Profile, a booking button, fresh photos of real work and steady reviews. What changes is the words. Nail salon clients search \"gel manicure near me\" and \"nail salon walk in\". Barbershop clients search \"fade haircut near me\" and \"barber open Sunday\". Spa clients search \"couples massage\" and \"facial near me\". We build your profile and pages around the words your own clients use.</p>"),
 ("Your booking link <span class=\"ac\">is your best salesperson</span>",
  "<p>Most salon searches happen on a phone, often for today or this weekend. If the person can book in two taps, you get the appointment. Many salon booking systems, such as Vagaro, Booksy and Fresha, can add a Book button straight to your Google profile. We check that your link works, opens the right service and shows real open times, on Google, on your website and on Instagram.</p>"),
 ("Choosing a salon SEO company: <span class=\"ac\">5 questions to ask</span>",
  "<ol class=\"steps\"><li><b>Will I see every change?</b>A good salon SEO company shows you what it changes on your profile and website, before and after.</li><li><b>Can I check results myself?</b>You should see calls, booking clicks and searches in your own Google Business Profile, not only in their report.</li><li><b>Do you promise #1?</b>Walk away if they do. Google says no one can guarantee a ranking.</li><li><b>Do I own everything?</b>Your profile, website, photos and reviews should stay yours if you leave.</li><li><b>Who posts the photos?</b>Fresh photos of real work matter more for salons than almost anything. Ask who takes, approves and posts them each month.</li></ol>"),
]

SALON_GUIDES = [
 {
  "slug": "guides/salon-seo-keywords", "parent": "seo-for-salons-and-spas", "nav": "Salon SEO keywords",
  "title": "Hair Salon Keywords for SEO: What Salon Clients Search | Business Santa",
  "desc": "The hair salon keywords clients actually type, grouped for hair salons, nail salons, barbershops and spas, plus how to use them on your pages and Google profile.",
  "h1": "Hair salon keywords:", "h1ac": "what salon clients really search",
  "answer": "The best hair salon keywords for SEO are the ones clients type when they want to book: \"hair salon near me\", \"nail salon walk in\", \"barber open now\", \"balayage near me\" and \"massage near me\", plus the same searches with your town's name. Group them by service, give each group its own page, and use the client's words in your titles, headings and Google Business Profile services.",
  "groups": [
   ("Ready to book", ["hair salon near me", "salon open now", "best hair salon in [town]", "walk in hair salon", "salon open Sunday", "book haircut today", "hair salon near me open late", "salons that take walk ins"]),
   ("Color and styling", ["balayage near me", "highlights near me", "hair color salon", "blonde specialist", "keratin treatment near me", "hair extensions near me", "curly hair salon", "bridal hair near me"]),
   ("Nails", ["nail salon near me", "nail salon walk in", "gel manicure near me", "acrylic nails near me", "pedicure near me", "dip powder nails", "nail art near me", "nail salon open now"]),
   ("Barbershop", ["barber near me", "barbershop open now", "fade haircut near me", "beard trim near me", "barber open Sunday", "kids haircut near me", "walk in barber", "best barber in [town]"]),
   ("Spa and massage", ["massage near me", "couples massage", "facial near me", "day spa near me", "spa gift card", "deep tissue massage", "spa packages", "waxing near me"]),
   ("Price and value", ["haircut prices near me", "cheap haircut near me", "how much is balayage", "nail salon prices", "massage deals near me", "salon first visit discount", "spa membership", "gift cards near me"]),
  ],
  "items": [
   ("One page per service group", "Color, cuts, nails, barbering, spa. Each page shows real photos, prices or price ranges, and a booking button."),
   ("Match your Google profile services", "List the same services on your Google Business Profile, with prices, in the words clients use."),
   ("Use the words in titles and headings", "\"Balayage and blonde color in Scottsdale\" beats \"Our services\"."),
   ("Say if you take walk ins", "\"Walk in\" and \"open now\" are some of the busiest salon searches. Say it clearly on your profile and website, and keep hours exact."),
   ("Name your stylists", "A page or section for each stylist, with their specialties and their own work, helps people who search for a style choose you."),
  ],
  "faq": [
   ("What is the most important salon keyword?", "Usually \"hair salon near me\", \"nail salon near me\" or \"barber near me\". They show up on Google Maps, so they depend mostly on your Google Business Profile, reviews and how close you are."),
   ("Should a nail salon and a hair salon use the same keywords?", "No. The approach is the same, but the words are different. Build your pages around the services you really offer."),
   ("Do we need a page for every keyword?", "No. One page per service group is enough. Similar searches like \"gel manicure\" and \"gel nails near me\" belong on the same page."),
   ("What are the best keywords for a hair salon website?", "Your main service plus your town, written the way clients say it: \"hair salon in [town]\", \"balayage [town]\", \"curly hair salon [town]\" and \"walk in hair salon\". Put the main one in your home page title and first heading, and give color, cuts and extensions their own pages."),
   ("Where do hair salon keywords go on Google Maps?", "In your Google Business Profile: the primary category (Hair salon), the services list with prices, your description, and the posts and photo captions you add each month. Reviews that name the service, such as \"great balayage\", help too."),
  ],
  "also": (("/guides/google-business-profile-for-salons", "Google Business Profile for salons: get booked from Maps"), ("/guides/how-salons-get-found-on-ai-search", "How salons and spas get found on AI search"), ("/results/barbershop-seo-los-angeles", "Client result: two Los Angeles barbershops found for exactly what they do best")),
 },
 {
  "slug": "guides/google-business-profile-for-salons", "parent": "seo-for-salons-and-spas", "nav": "Google profile for salons",
  "title": "Google Business Profile for Salons, Nail Salons & Spas | Business Santa",
  "desc": "How hair salons, nail salons, barbershops and spas set up a Google Business Profile that ranks on Google Maps and gets bookings: categories, services, Book button, photos, reviews.",
  "h1": "Google Business Profile for salons:", "h1ac": "get booked from Maps",
  "answer": "To rank a salon on Google Maps, choose the most accurate primary category (Hair salon, Nail salon, Barber shop, Day spa), list every service with prices, connect a Book button through your booking software, add fresh photos of real work every month, get steady reviews that mention the service, and keep hours and walk-in details exact. Google ranks map results on relevance, distance and prominence, and these steps improve the two you control.",
  "items": [
   ("Pick the right primary category", "Hair salon, Nail salon, Barber shop, Beauty salon, Day spa or Massage spa. Choose what most of your income comes from, and add secondary categories only for services you really offer."),
   ("List every service with prices", "Cuts, color, balayage, extensions, gel nails, pedicures, fades, facials, massage. Add a price or a \"from\" price when you can."),
   ("Connect a Book button", "Many booking systems, such as Vagaro, Booksy and Fresha, can link to Google so people book without leaving Maps."),
   ("Post real work every month", "Fresh photos of cuts, color, nails and the space. Before and after shots work well, with the client's permission."),
   ("Show your team", "Photos of your stylists or technicians help people feel they know you before they walk in."),
   ("Say if you take walk ins", "Mention walk ins in your description if you take them, and keep hours exact, including holidays."),
   ("Ask every client for a review", "A text link after the visit. Reviews that mention the stylist and the service help you show up for those searches."),
   ("Reply to every review", "Short, warm, and by name. Handle a bad review calmly and invite the person to call."),
   ("Never add keywords to your name", "\"Luna Hair Studio\" not \"Luna Hair Studio Best Balayage Austin\". Keyword stuffing breaks Google's rules and can get the profile suspended."),
   ("Suite renters need their own profile", "If you rent a suite and run your own business, you can have your own profile at that address. Make sure it does not copy the salon's details."),
  ],
  "faq": [
   ("What category should a nail salon use on Google?", "Nail salon as the primary category. Add secondary categories like Waxing hair removal service only if you really offer them."),
   ("Can I get a Book button on my Google profile?", "Yes, if your booking software is connected to Google. Check your booking system's settings, or add your booking link as the appointment link."),
   ("How often should a salon post photos?", "Every month at least. Fresh photos of real work show Google and clients that you are active and good at what you do."),
  ],
 },
 {
  "slug": "guides/how-salons-get-found-on-ai-search", "parent": "seo-for-salons-and-spas", "nav": "Salons on ChatGPT and AI search",
  "title": "How Salons and Spas Get Found on AI Search like ChatGPT | Business Santa",
  "desc": "How salons and spas get found on AI search: what ChatGPT and Google AI Overviews read, and 6 steps that get hair salons, nail salons and spas named.",
  "h1": "How salons and spas get found on AI search", "h1ac": "like ChatGPT and Google",
  "answer": "Salons and spas get found on AI search when ChatGPT, Google AI Overviews and other assistants can read clear, matching facts about them across the web: Google and Bing listings, Yelp and booking sites, reviews, local articles and the salon's own website. A salon gets named when those places describe it the same way: what services it offers, where it is, what it costs and what clients say. There is no separate trick for AI. It rewards the same clear, consistent information that local SEO builds.",
  "items": [
   ("Say plainly what you do", "\"Curly hair specialists in Austin, open Sundays\" is something an AI assistant can repeat. \"Where beauty meets passion\" is not."),
   ("Be on the listings AI reads", "Google, Bing, Apple Maps and Yelp, plus the booking sites your clients use. Bing matters more than most salons think, because some AI assistants draw on it."),
   ("Keep details the same everywhere", "Same name, address, phone, hours and services on every listing. Mismatches make AI less sure about you."),
   ("Get reviews that describe the work", "\"Best balayage I have had, and Maria explained everything\" gives AI something specific to say about you."),
   ("Answer the questions clients ask", "Prices, walk ins, parking, how long a service takes, and who each stylist is best for. Put the answers on your website in plain words."),
   ("Get mentioned locally", "A local news piece, a \"best salons in town\" list or a wedding blog feature gives AI another trusted source that names you."),
  ],
  "faq": [
   ("Can I pay to be recommended by ChatGPT?", "No. AI assistants build their answers from what is published about you. The way in is clear listings, reviews and mentions."),
   ("Do I need a website for AI search?", "It helps a lot. Your website is the one place you control completely, and AI assistants read it to understand your services and prices."),
   ("How do I check if AI recommends my salon?", "Ask ChatGPT, Google and Bing something like \"best nail salon in [your town]\" and see who is named. Our free check includes this."),
   ("How do salons get recommended by ChatGPT?", "When ChatGPT searches the web for an answer, it leans on listings, review sites, local articles and salon websites that say plainly what each salon does. A salon with a complete Google and Bing listing, recent reviews that name services, and a website that lists services, prices and hours gives it the most to work with."),
   ("Do spas and nail salons get found on AI search the same way as hair salons?", "Yes. The steps are the same for hair salons, nail salons, barbershops, med spas and day spas: say what you offer in plain words, keep your details the same on every listing, and earn reviews that describe the service. Only the words change, for example \"gel manicure walk ins\" or \"couples massage\"."),
   ("How long does it take for AI search to start naming my salon?", "There is no fixed timeline. Assistants that search the web live, like ChatGPT search, Perplexity and Google AI Overviews, can pick up a fixed listing or a new page once it has been crawled, often within weeks. What an assistant knows without searching updates far less often, so clear listings and reviews matter most."),
  ],
 },
]

# ---------- Plumbing topic cluster: extra pillar sections and the guides that support it ----------
PLUMB_EXTRA = [
 ("Night and weekend calls: <span class=\"ac\">where plumbers win or lose</span>",
  "<p>A burst pipe at 11pm is the most valuable call a plumber gets, and the homeowner calls whoever looks open right now. If you take emergency calls, your Google Business Profile hours, your website and your listings must all say so, and someone must answer. If you do not, say that clearly too, so you do not collect angry reviews from people who could not reach you.</p>"),
 ("Local Services Ads or SEO: <span class=\"ac\">which first?</span>",
  "<p>Google Local Services Ads put a Google Guaranteed badge above everything else, and you pay per lead. SEO brings the free calls from the map and the regular results, and keeps working when you stop paying. Most plumbing companies do best with both. A strong Google Business Profile and steady reviews help your ads and your free rankings at the same time.</p>"),
 ("Choosing a plumbing SEO company: <span class=\"ac\">5 questions to ask</span>",
  "<ol class=\"steps\"><li><b>Will I see every change?</b>A good plumbing SEO company shows you what it changes on your profile and website, before and after.</li><li><b>Can I check results myself?</b>You should see calls, direction requests and searches in your own Google Business Profile and Search Console, not only in their report.</li><li><b>Do you promise #1?</b>Walk away if they do. Google says no one can guarantee a ranking.</li><li><b>Do I own everything?</b>Your profile, website, pages and reviews should stay yours if you leave.</li><li><b>How do you handle emergency searches?</b>Ask how they show you as open for \"emergency plumber\" searches at night, and how they keep that honest.</li></ol>"),
]

# ---------- HVAC page: extra pillar sections (no guides of its own yet) ----------
HVAC_EXTRA = [
 ("Cooling season and heating season: <span class=\"ac\">two rushes a year</span>",
  "<div class=\"grid\"><div class=\"card\"><h3>Before summer</h3><p>AC repair, AC tune-up and \"ac not blowing cold air\" pages live and linked, profile posts that say you are booking tune-ups, and fresh photos of real installs. The first hot week is when people search, so the pages need to be found before it.</p></div>"
  "<div class=\"card\"><h3>Before the first cold snap</h3><p>Furnace repair, heat pump repair and no-heat pages ready, emergency hours checked on your profile, and holiday hours set. See <a href=\"/guides/winter-plumbing-and-heating-leads\">how HVAC companies get found before the freeze</a>.</p></div>"
  "<div class=\"card\"><h3>The shoulder months</h3><p>Spring and fall are for the pages that bring bigger jobs: system replacement, heat pump installation, financing and maintenance plans. They are also the time to ask busy-season customers for reviews.</p></div>"
  "<div class=\"card\"><h3>All year: ChatGPT and AI answers</h3><p>Your company, services and towns described the same way on your site and the directories AI assistants read, plus pages that answer cost questions, so they can name you when a homeowner asks who to call.</p></div></div>"),
 ("No heat at 10pm: <span class=\"ac\">where HVAC companies win or lose</span>",
  "<p>A family with no heat on a freezing night, or no AC in a heat wave, calls whoever looks open right now. If you take emergency calls, your Google Business Profile hours, your website header and your listings must all say so, and someone must answer or call back within minutes. If you do not take them, say that clearly too, so you do not collect angry reviews from people who could not reach you.</p>"),
 ("Service areas, <span class=\"ac\">town by town</span>",
  "<p>Most HVAC companies cover a city and the towns around it, but Google favors the business closest to the person searching. So we set your real service area on your Google Business Profile, build a page for each town that matters to you with the jobs you have done there and how fast you can get there, and get reviews that mention the town. We start with the towns that bring the best jobs, then add more.</p>"),
 ("Local Services Ads or SEO: <span class=\"ac\">which first?</span>",
  "<p>Google Local Services Ads put a Google Guaranteed badge above everything else, and you pay per lead. SEO brings the free calls from the map and the regular results, and keeps working when you stop paying. Most HVAC companies do best with both, often with ads turned up in the busy weeks. A strong Google Business Profile and steady reviews help your ads and your free rankings at the same time. See <a href=\"/google-and-meta-ads\">how we run Google and Meta ads</a>.</p>"),
 ("Choosing an HVAC SEO company: <span class=\"ac\">5 questions to ask</span>",
  "<ol class=\"steps\"><li><b>Will I see every change?</b>A good HVAC SEO company shows you what it changes on your profile and website, before and after.</li><li><b>Can I check results myself?</b>You should see calls, direction requests and searches in your own Google Business Profile and Search Console, not only in their report.</li><li><b>Do you promise #1?</b>Walk away if they do. Google says no one can guarantee a ranking.</li><li><b>Do I own everything?</b>Your profile, website, pages and reviews should stay yours if you leave.</li><li><b>What happens before each season?</b>Ask how they prepare your cooling and heating pages and your profile before the rush, not after.</li></ol>"),
]

PLUMB_GUIDES = [
 {
  "slug": "guides/plumbing-seo-keywords", "parent": "seo-for-plumbers", "nav": "Plumbing SEO keywords",
  "title": "Plumbing SEO Keywords: 50+ Searches Homeowners Use | Business Santa",
  "desc": "The plumbing SEO keywords homeowners actually type, grouped by job: emergencies, drains, water heaters, leaks, sewer lines and remodels. Plus how to turn them into pages.",
  "h1": "Plumbing SEO keywords:", "h1ac": "what homeowners really search",
  "answer": "The best plumbing SEO keywords are the ones homeowners type when they need help now: \"plumber near me\", \"emergency plumber\", \"water heater repair\", \"drain cleaning near me\" and \"leak detection\", plus the same searches with your town's name. Group them by the job they describe, give each group its own page, and use the homeowner's words in your titles, headings and Google Business Profile services.",
  "groups": [
   ("Ready to hire", ["plumber near me", "plumbing company near me", "best plumber in [town]", "licensed plumber [town]", "local plumbers", "plumber free estimate", "residential plumber", "plumbing contractor near me"]),
   ("Emergencies", ["emergency plumber", "24 hour plumber", "plumber open now", "burst pipe repair", "emergency plumber near me", "weekend plumber", "frozen pipe repair", "same day plumber"]),
   ("Drains and sewer", ["drain cleaning near me", "clogged drain", "sewer line repair", "main line clog", "hydro jetting", "sewer camera inspection", "toilet clog won't clear", "septic line repair"]),
   ("Water heaters", ["water heater repair", "water heater installation", "tankless water heater", "no hot water", "water heater replacement cost", "water heater leaking", "gas water heater repair", "electric water heater installation"]),
   ("Leaks and pipes", ["leak detection", "slab leak repair", "water leak under sink", "repiping", "pipe repair near me", "low water pressure", "PEX repiping", "water line repair"]),
   ("Fixtures and remodels", ["toilet repair", "faucet installation", "garbage disposal repair", "shower valve replacement", "bathroom remodel plumbing", "sump pump installation", "water softener installation", "backflow testing"]),
  ],
  "items": [
   ("One page per job group", "Emergencies, drains, water heaters, leaks, sewer lines. Each page answers what homeowners ask before they call: how fast, how much and what happens next."),
   ("One page per town you really serve", "Real jobs, photos and reviews from that town. Pages that only swap the town name do not help."),
   ("Match your Google Business Profile services", "List the same services on your profile, in the words homeowners use."),
   ("Use the words in titles and headings", "\"24 hour emergency plumber in Mesa\" beats \"Quality plumbing solutions\"."),
   ("Answer the cost questions", "Homeowners search for prices. Give honest ranges or what changes the price, even if you quote each job."),
  ],
  "faq": [
   ("What is the most important plumbing keyword?", "Usually \"plumber near me\" and \"emergency plumber\". They show up on Google Maps, so they depend mostly on your Google Business Profile, your hours, your reviews and how close you are."),
   ("Should a small plumbing company target water heaters and sewer work separately?", "Yes, if you do both. People search for the job, not the trade, so each big job type needs its own page."),
   ("Do I need a separate page for each keyword?", "No. One page per job group or town is enough. Similar searches like \"clogged drain\" and \"drain cleaning\" belong on the same page."),
  ],
 },
 {
  "slug": "guides/google-maps-seo-for-plumbers", "parent": "seo-for-plumbers", "nav": "Google Maps SEO for plumbers",
  "title": "Google Maps SEO for Plumbers: Map Pack Guide | Business Santa",
  "desc": "Google Maps SEO for plumbers: the category, service area, hours, photos, reviews and fixes that help a plumbing company rank in the map pack. 14 steps.",
  "also": (("/seo-for-plumbers", "SEO for plumbers: what we do for plumbing companies"), ("/guides/duplicate-google-business-profile", "Duplicate Google Business Profile: how to find and remove it"), ("/guides/google-business-profile-calls-dropped", "Calls from Google suddenly dropped? What to check first")),
  "h1": "Google Maps SEO for plumbers:", "h1ac": "get into the map pack",
  "answer": "Google Maps SEO for plumbers is the work that moves a plumbing company into the top three map results, the map pack, when someone nearby searches \"plumber near me\" or \"emergency plumber\". To rank a plumbing company on Google Maps, choose Plumber as the primary category, list every service, set a real service area, keep hours exact (including whether you take emergency calls), post job photos, get steady reviews that mention the work, and keep your name, address and phone identical everywhere. Google ranks map results on relevance, distance and prominence, and these steps improve the two you control.",
  "items": [
   ("Primary category: Plumber", "Add secondary categories only for work you really do, such as Water heater installation service, Drainage service or Septic system service."),
   ("List every service", "Drain cleaning, water heaters, leak detection, repiping, sewer lines, fixtures. Use the homeowner's words."),
   ("Set a real service area", "Most plumbers go to the customer, so list the towns or ZIP codes you serve and hide your street address if customers do not visit you."),
   ("Make your hours honest", "If you answer 24 hours, set your hours to open 24 hours. If you do not, set your real hours. Wrong hours lose calls and earn bad reviews."),
   ("Post real job photos", "Before and after shots, your van, your team. Fresh photos show Google and homeowners that you are active."),
   ("Ask for reviews after every job", "Send a text link right after the job. Reviews that mention the job and the town help you show up for those searches."),
   ("Reply to every review", "Short, by name, and calm with complaints. Never share private details."),
   ("Keep your details identical everywhere", "Same name, phone and service area on your website, Bing, Apple Maps, Yelp, Angi and the BBB."),
   ("Never add keywords to your name", "\"Rivera Plumbing\" not \"Rivera Plumbing 24/7 Emergency Plumber Phoenix\". Keyword stuffing breaks Google's rules and can get the profile suspended."),
   ("Link the profile to the right page", "Point your website link to your main service page or home page, with your phone number at the top."),
   ("Find and remove duplicate listings", "Search your business name and phone number on Google Maps. Google allows one profile per business and hides duplicates from Search and Maps, so an old listing from a past address or a second profile made for one service can split your reviews and calls."),
   ("Verify as a service-area business", "For video verification, show street signs near your business address, your tools or branded van, and proof you run the business, such as unlocking the van or a permit in the company name."),
   ("Check your profile for Google updates", "Google can change your hours, phone or category from other sources. Changed info shows in blue in the profile editor, and Google says you get 4 days to accept or reject some suggested edits before they may go live."),
   ("Measure it in your own Performance report", "Your Business Profile Performance report shows calls, direction requests, website clicks and the searches that found you. Note the numbers before you start and compare the same months each year, because plumbing calls rise and fall with the weather."),
  ],
  "faq": [
   ("Why does my plumbing company not show on Google Maps?", "Common reasons are an unverified or suspended profile, the wrong primary category, searching from outside your service area, few reviews, or details that do not match across the web. Our guide on why a business is not on Google Maps covers each fix."),
   ("Can I rank on Maps in towns where I have no office?", "Google favors businesses close to the searcher, so ranking far from your location is hard. A service area tells Google where you work, and strong reviews and pages for those towns help at the edges."),
   ("Does posting on my Google profile help a plumbing business?", "Posts keep the profile active and give people a reason to call, such as seasonal water heater checks. They are a small ranking help, not a magic fix."),
   ("What is the map pack for plumbers?", "The block of three businesses with a map that Google shows above the regular results for searches like \"plumber near me\". Google ranks it on relevance, distance and prominence, so a complete profile and steady reviews matter most."),
   ("How long does Google Maps SEO take for a plumber?", "Profile fixes such as the right category, services and hours can help within weeks. Moving up across a whole service area usually builds over three to six months of photos, reviews and pages."),
  ],
 },
 {
  "slug": "guides/emergency-plumber-seo", "parent": "seo-for-plumbers", "nav": "Emergency plumber SEO",
  "title": "Emergency Plumber SEO: Get the 24 Hour Calls First | Business Santa",
  "desc": "How plumbing companies show up for \"emergency plumber\" and \"24 hour plumber\" searches on Google, Maps and ChatGPT, and turn those urgent searches into booked jobs.",
  "h1": "Emergency plumber SEO:", "h1ac": "get the 24 hour calls first",
  "answer": "To show up for \"emergency plumber\" and \"24 hour plumber\" searches, your Google Business Profile hours must show you as open when people search, your website needs a clear emergency page with a tap-to-call button at the top, your listings must say you take emergency calls, and someone must actually answer. Google shows businesses that look open and close to the searcher first, so honest hours and fast answers matter as much as rankings.",
  "items": [
   ("Set hours that match reality", "Open 24 hours only if you really answer 24 hours. If you take emergencies after hours, say so in your profile description and on your website."),
   ("Build one emergency page", "Burst pipes, no hot water, sewer backups and leaks, what to do while waiting, and your number in big type at the top."),
   ("Make calling one tap", "A sticky call button on phones and your number in the header of every page. Emergency visitors will not fill in a form."),
   ("Answer every call", "A missed call at night goes to the next plumber. Use an answering service or call forwarding if you cannot pick up yourself."),
   ("Ask emergency customers for reviews", "Reviews that say \"came out at midnight and fixed our burst pipe\" are the strongest proof for emergency searches."),
   ("Say it the same way everywhere", "Your website, Google, Bing, Apple Maps and Yelp should all show the same emergency hours, so AI assistants and search engines trust it."),
  ],
  "faq": [
   ("Will Google show me for emergency searches if I am closed at night?", "Usually not. Google favors businesses that are open when someone searches. Showing as open when you are not leads to missed calls and bad reviews, so only set the hours you really work."),
   ("Should I run ads for emergency plumbing?", "Many plumbers do. Local Services Ads and search ads catch urgent searches right away while SEO builds. Both work better with a strong profile and reviews."),
   ("How do I get ChatGPT to name my plumbing company for emergencies?", "AI assistants repeat what is written about you across the web. Clear emergency hours on your site and listings, and reviews that mention fast emergency work, give them something to say."),
  ],
 },
 {
  "slug": "guides/plumbing-seo-cost", "also": (("/guides/local-seo-cost", "How much local SEO costs per month for any small business (2026 benchmarks)"),), "parent": "seo-for-plumbers", "nav": "Plumbing SEO cost",
  "title": "How Much Does Plumbing SEO Cost? Honest Pricing Guide | Business Santa",
  "desc": "What plumbing SEO costs, what drives the price, what a fair package includes, and red flags. With Business Santa's own prices: free check, fixes from $120.",
  "h1": "How much does plumbing SEO cost?", "h1ac": "An honest answer",
  "answer": "Plumbing SEO costs depend on how competitive your area is, how many towns and services you want to rank for, and the state of your Google Business Profile and website today. With Business Santa, the first check is free, one-time fixes start at $120 for on-page work and $160 for technical work, monthly local SEO for one location is $299 a month with no contract, and bigger plans are priced after the free check so you only pay for what your business needs.",
  "items": [
   ("Your market", "A plumber in a big metro area with dozens of competitors needs more work than one in a small town."),
   ("Towns and services", "Each town and each big job type you want to rank for, like water heaters or sewer lines, needs its own page and proof."),
   ("Where you start", "A complete profile and a fast website cost less to improve than a new profile and a slow, outdated site."),
   ("What is included", "A fair package covers your Google Business Profile, website fixes, service and town pages, review requests, listings and a monthly report you can check yourself."),
   ("Red flag: guaranteed #1", "No one can guarantee a ranking. Google says so."),
   ("Red flag: long lock-in contracts", "Good work keeps clients without a 12 month contract."),
   ("Red flag: no access", "You should own your profile, website and reviews, and see every change."),
  ],
  "faq": [
   ("Is plumbing SEO worth the money?", "For most plumbers, yes. One water heater replacement or sewer line job can cover months of SEO, and the calls keep coming after the work is done."),
   ("Can I do plumbing SEO myself?", "Some of it. Our Google Maps guide for plumbers covers the basics. Many owners do that part and hire help for the website and technical work."),
   ("How long before plumbing SEO pays off?", "Profile fixes can help within weeks. Ranking for \"plumber near me\" across your area usually builds over three to six months."),
  ],
 },
]

# ---------- Single guides that answer searches from Search Console ----------
REST_GUIDES = [
 {
  "slug": "guides/google-maps-for-restaurants-and-caterers", "parent": "seo-for-restaurants", "nav": "Google Maps for restaurants and caterers",
  "title": "Google Maps Listing Tips for Restaurants and Caterers | Business Santa",
  "desc": "Google Maps listing tips for US restaurants, cafes and catering companies: categories, menus, hours, photos, ordering links, catering details and reviews that bring more orders.",
  "h1": "Google Maps listing tips", "h1ac": "for restaurants and caterers",
  "answer": "To get more orders from Google Maps, a restaurant or catering company needs the right primary category (Restaurant type, Caterer, or both where Google allows), a readable menu, exact hours including holidays, fresh food photos, direct ordering or inquiry links, and steady reviews that mention dishes and events. Caterers should also list the event types, guest counts and areas they serve, because people search for those details.",
  "items": [
   ("Pick the most specific category", "\"Mexican restaurant\" beats \"Restaurant\". A catering business that does not serve walk-in diners should use Caterer as its main category."),
   ("Add your menu", "A menu on your profile and a readable menu page on your website, with dishes named the way people search for them."),
   ("Keep hours exact", "Regular, holiday and special hours. Wrong hours send people elsewhere and bring bad reviews."),
   ("Post food photos every month", "Real dishes, your space and your setups for events. Photos sell more than any description."),
   ("Link orders and inquiries directly", "An ordering link for restaurants and a short catering inquiry form for caterers, so people do not drift to third-party apps."),
   ("List what caterers really offer", "Weddings, office lunches, parties, guest counts, delivery areas and dietary options, on your profile and website."),
   ("Ask every guest and client for a review", "Reviews that name a dish or an event, like \"catered our office lunch for 40\", help you show up for those searches."),
   ("Answer reviews kindly", "Short, warm replies to good reviews and calm replies to bad ones show you care."),
  ],
  "faq": [
   ("Can a catering company rank on Google Maps without a storefront?", "Yes. A caterer can be a service-area business with a hidden address, as long as it serves customers in the area it lists."),
   ("How do restaurants get more Google reviews?", "Ask at the right moment: a small card with a QR code, a line on the receipt, or a text after an online order. Never offer rewards for reviews."),
   ("Do Google posts help restaurants?", "They help people decide: specials, events and seasonal menus give diners a reason to come in now."),
  ],
 },
]

RETAIL_GUIDES = [
 {
  "slug": "guides/local-store-pages", "parent": "seo-for-retail-stores", "nav": "Local store pages",
  "title": "Store Address Pages: Local Store Pages That Rank on Google | Business Santa",
  "desc": "Store address pages for US shops: what each local store page needs (address, hours, phone, directions), how to list several store addresses, and mistakes.",
  "h1": "Store address pages:", "h1ac": "local store pages that show up in local search",
  "answer": "A store address page is the page on your website for one physical store: its full street address, hours, phone, directions, what it sells, photos and reviews. Every store address you have needs its own local store page, linked from that location's Google Business Profile, with details that match the profile exactly. It gives Google and shoppers one clear place to confirm the store is real, open and nearby.",
  "items": [
   ("One page per real store", "Each location gets its own page with its own address and phone. Never make pages for towns where you have no store."),
   ("Put the basics at the top", "Address, today's hours, phone and a directions button, readable on a phone in two seconds."),
   ("Show what this store sells", "Top brands, categories and local favorites, so the page matches what people search for nearby."),
   ("Add store photos", "The front of the store so people recognize it, the inside, and your team."),
   ("Link it from the Google profile", "Each store's Google Business Profile should link to its own store page, not the home page."),
   ("Mark it up with schema", "LocalBusiness structured data with the same name, address, phone and hours as the profile helps search engines connect them."),
   ("Show local proof", "Reviews from that store, local events and pickup or delivery options."),
   ("Keep holiday hours current", "Shopping seasons are when hours change most and when shoppers check most."),
  ],
  "faq": [
   ("Does a single-location shop need a store page?", "Yes, though it can be your contact or visit page. It should hold the full address, hours, directions and what you sell, matching your Google profile."),
   ("Can store pages show products?", "Yes. Showing popular products and brands helps, and free product listings through Google Merchant Center can put your items on Google and Maps."),
   ("What are the most common store page mistakes?", "Different hours from the Google profile, missing phone numbers, no directions, and copy that is the same on every location page."),
   ("How should I list several store addresses on my website?", "Give every store its own page with its own web address, for example /stores/austin, and list all of them on one locations page with each store's address, phone and today's hours. Link each store's Google Business Profile to its own page, not to the locations list."),
   ("What should a store address page show first?", "The street address written exactly as it is on Google, today's hours, a tap-to-call phone number and a directions button, all visible on a phone without scrolling. Shoppers checking a store address usually want to know if it is open and how to get there."),
   ("Do I need a store locator page?", "If you have more than a few stores, yes: a store locator or locations page helps shoppers find the nearest store and helps Google find every store page. With one or two stores, a short list of store addresses on your contact page linking to each store page is enough."),
  ],
 },
]

# ---------- Christmas 2026 cluster: one hub plus seasonal guides (added 14 Nov 2026) ----------
GOOGLE_SPECIAL = ("https://support.google.com/business/answer/6303076", "Google Business Profile Help: How to set special hours")
XMAS_DATE = "2026-11-14"
HOLIDAY_HUB = {
 "slug": "christmas-marketing-for-small-business",
 "title": "Christmas Marketing for Small Businesses: 2026 Plan | Business Santa",
 "desc": "A week-by-week Christmas 2026 plan for US small businesses: holiday hours, Small Business Saturday, Google profile posts, ads and ChatGPT, with every key date.",
 "h1": "Christmas marketing for small businesses:", "h1ac": "the 2026 plan before December 25",
 "answer": "Christmas shoppers decide fast and mostly on their phones, so the businesses that win in December are the ones Google, Maps and ChatGPT can show with confidence: correct holiday hours, a fresh Google profile with offers and photos, pages that answer the questions shoppers ask, and steady reviews. Fix those first, then add ads to reach more people in your area before your busiest days.",
 "dates": [
  ("Thursday, November 26", "Thanksgiving", "Holiday hours confirmed on Google, Apple Maps, Bing, Yelp and Facebook"),
  ("Friday, November 27", "Black Friday", "Your offer live on your Google profile and website"),
  ("Saturday, November 28", "Small Business Saturday", "Profile photos, an Offer post and a shop local reason to visit"),
  ("Monday, November 30", "Cyber Monday", "Online orders, gift cards and pickup options easy to find"),
  ("Thursday, December 24", "Christmas Eve", "Short hours set as special hours, last order and pickup times clear"),
  ("Friday, December 25", "Christmas Day", "Closed or open hours confirmed, emergency line shown if you have one"),
  ("Thursday, December 31", "New Year's Eve", "Special hours set, January bookings open"),
  ("Friday, January 1, 2027", "New Year's Day", "Hours confirmed, review requests sent for December work"),
 ],
 "weeks": [
  ("Now to November 25", "Get found", "Set every holiday's hours on Google, confirm your categories and services, add new photos, and fix any page that loads slowly on a phone. This is the week to ask your best customers of the year for a review."),
  ("November 26 to November 30", "Get chosen", "Post your Black Friday and Small Business Saturday offer on your Google profile and website, with clear dates and terms. Reply to every review and message the same day."),
  ("December 1 to December 13", "Get remembered", "Publish gift guides, holiday menus or winter service pages that answer what people ask. Start or raise ads for your area while people are still planning."),
  ("December 14 to December 24", "Get the last-minute buyer", "Show last order dates, pickup times and same-day options everywhere. Keep Google posts and hours current, since this is when shoppers check them most."),
  ("December 26 to January 1", "Get January", "Ask December customers for reviews, post your New Year hours, and open January bookings so the season keeps paying after Christmas."),
 ],
 "faq": [
  ("Is it too late to do SEO before Christmas?", "Not for the fixes that matter most in December. Holiday hours, profile posts, photos, offers and review replies can show on Google within days. Bigger ranking gains take longer, which is why December work also sets up your next season."),
  ("Should a small business run ads in December?", "Often yes, for a short, local campaign aimed at people near you who are ready to buy. Ads reach shoppers today, while the work on your Google profile and website keeps bringing customers after the ads stop."),
  ("What is the first thing to fix?", "Your hours. Wrong holiday hours on Google cost visits and bring bad reviews, and Google can warn shoppers that your hours may differ if you have not confirmed them."),
  ("Does Business Santa only work with Christmas businesses?", "No. Business Santa helps US small and local businesses of every kind get found on Google, Google Maps and AI search like ChatGPT, all year. The name just means we bring good things to your business."),
 ],
}
HOLIDAY_GUIDES = [
 {
  "slug": "guides/holiday-hours-on-google", "holiday": True, "date": XMAS_DATE, "nav": "Holiday hours on Google",
  "title": "Holiday Hours on Google: Set Them Right for 2026 | Business Santa",
  "desc": "How to set holiday hours on Google for Thanksgiving, Christmas and New Year 2026, why to confirm them even when you are open, and mistakes to avoid.",
  "h1": "Holiday hours on Google:", "h1ac": "set them right for Christmas 2026",
  "answer": "Set holiday hours as special hours on your Google Business Profile: open Edit profile, then Hours, then Special hours, pick the date and enter your hours or mark it closed. Google says to confirm hours for official holidays even when they are the same as usual, so shoppers can see your hours are accurate. Special hours only show when your profile is set to Open with main hours.",
  "items": [
   ("Set main hours first", "Special hours only show when the profile is set to Open with main hours. If main hours are missing, add them before anything else."),
   ("Open Special hours", "In your Business Profile, choose Edit profile, then Hours, then the pencil next to Special hours."),
   ("Confirm the suggested holidays", "Google lists upcoming official holidays. Confirm each one, even if you keep normal hours that day, so shoppers can see your hours are confirmed."),
   ("Add your own dates", "Use Add a date for days Google does not list, like Christmas Eve short hours, a staff party or extra late opening for last-minute shoppers."),
   ("Split hours past midnight", "A set of special hours cannot be longer than 24 hours, so an overnight opening goes in as two dates."),
   ("Use the right tool for long breaks", "Special hours cover changes of up to 6 days in a row. For a longer closure, Google suggests marking the business temporarily closed instead."),
   ("Match every other listing", "Set the same hours on Apple Maps, Bing Places, Yelp and Facebook, and on your website's contact or store page."),
   ("Check after saving", "Google may review changes before they show. Search for your business a day later and check the hours on Search and Maps."),
  ],
  "src": (GOOGLE_SPECIAL,),
  "also": (("/guides/google-business-profile-calls-dropped", "Calls from Google dropped after a holiday? What to check first"), ("/guides/local-store-pages", "Store address pages: keep each store's address and hours matching Google")),
  "faq": [
   ("When should I set Christmas hours on Google?", "As early as you know them. Set Thanksgiving through New Year's Day in one sitting in November, then adjust if plans change."),
   ("Why do my holiday hours not show on Google?", "Usually because the profile is not set to Open with main hours, or because Google is still reviewing the edit. Check both, then search again the next day."),
   ("Do I need to set hours if I am open as usual?", "Yes, confirm them. Google recommends confirming hours for official holidays even when they do not change."),
  ],
 },
 {
  "slug": "guides/small-business-saturday-checklist", "holiday": True, "date": XMAS_DATE, "nav": "Small Business Saturday checklist",
  "title": "Small Business Saturday 2026 Checklist for Local Shops | Business Santa",
  "desc": "Small Business Saturday is November 28, 2026. A checklist to get found on Google and Maps that weekend: hours, offer posts, photos, reviews and orders.",
  "h1": "Small Business Saturday 2026:", "h1ac": "a checklist to get found on November 28",
  "answer": "Small Business Saturday 2026 is Saturday, November 28, the day after Black Friday. To get found that weekend, confirm your holiday hours on Google, post your offer on your Google Business Profile with clear dates, add fresh photos of the shop, make online orders and pickup easy to find, and reply to reviews quickly. Shoppers searching near me that weekend pick businesses whose details look current.",
  "items": [
   ("Confirm hours for the whole weekend", "Thanksgiving, Black Friday, Saturday and Sunday, set as special hours on Google and matched everywhere else."),
   ("Post an Offer on your Google profile", "One clear offer with start and end dates and simple terms. Vague offers bring calls and unhappy reviews."),
   ("Add fresh photos", "The shop front, the holiday window, the counter and your team. Shoppers want to recognize the place before they go."),
   ("Say why to shop with you", "Local, owner-run, gift wrapping, parking, kids' corner: put the real reasons on your profile description and website."),
   ("Make pickup and delivery easy to find", "If you offer pickup, curbside or local delivery, show it on your Google profile and at the top of your website."),
   ("Get your website ready for phones", "Address, hours, phone, directions and the offer, readable in two seconds on a phone."),
   ("Ask for reviews that weekend", "Hand out a short link or QR code at the counter. Recent reviews help the next shopper choose you."),
   ("Keep the offer going online", "If many buyers find you online, run the same offer on your website through Cyber Monday, November 30."),
  ],
  "src": (GOOGLE_SPECIAL,),
  "faq": [
   ("When is Small Business Saturday 2026?", "Saturday, November 28, 2026. It is always the Saturday after Thanksgiving, between Black Friday and Cyber Monday."),
   ("Who started Small Business Saturday?", "American Express started it in 2010, and the U.S. Small Business Administration has cosponsored it since 2011."),
   ("What if my business is a service, not a shop?", "Use the weekend for a service offer, like a winter tune-up or a gift card, posted on your Google profile with clear dates."),
  ],
 },
 {
  "slug": "guides/christmas-google-business-profile-posts", "holiday": True, "date": XMAS_DATE, "nav": "Christmas Google profile posts",
  "title": "Christmas Google Business Profile Posts: Ideas That Bring Calls | Business Santa",
  "desc": "Christmas post ideas for your Google Business Profile, by business type: offers, events and updates that help shoppers choose you on Search and Maps this holiday season.",
  "h1": "Christmas Google profile posts:", "h1ac": "ideas that bring calls and visits",
  "answer": "Google Business Profile posts show on your profile in Search and Maps, so in December they are a free place to show offers, events and holiday news right where shoppers decide. Use an Offer post for a dated deal, an Event post for anything with a date and time, and Update posts for holiday hours, gift ideas and last order dates. Keep each post short, add a real photo and a clear button.",
  "items": [
   ("Holiday hours update", "A post with your Christmas Eve, Christmas Day and New Year hours, matching your special hours."),
   ("One clear holiday offer", "An Offer post with dates and simple terms, like a winter tune-up price or a gift card bonus."),
   ("Gift cards", "Shops, salons, restaurants and spas: a post that says gift cards are available and how to buy them today."),
   ("Holiday event", "Late shopping night, tasting, open house or kids' photo day as an Event post with a date and time."),
   ("Last order and pickup dates", "Tell shoppers the last day to order for Christmas and when pickup closes."),
   ("Winter service reminder", "Plumbers, HVAC and roofers: a post on frozen pipes, heating checks or ice dams, with your emergency line."),
   ("Holiday party bookings", "Restaurants and venues: an Event or Update post that opens December group bookings."),
   ("A thank you after Christmas", "A short post thanking customers, with your January hours and a link to leave a review."),
  ],
  "faq": [
   ("Do Google posts help ranking?", "Posts mainly help shoppers choose you once they see your profile. They keep the profile active and current, which matters most in busy seasons."),
   ("How often should I post in December?", "About once a week, plus a post whenever hours or offers change."),
   ("Can every business use Offer posts?", "Most can, but post types can vary by business category. If you do not see Offer, use an Update post with the same details."),
  ],
 },
 {
  "slug": "guides/holiday-ads-for-small-business", "holiday": True, "date": XMAS_DATE, "nav": "Holiday ads for small business",
  "title": "Holiday Ads for Small Businesses: Google and Meta in December | Business Santa",
  "desc": "How a US small business can run Google and Meta ads for Christmas without wasting money: local targeting, timing, offers, call buttons and what to measure.",
  "h1": "Holiday ads for small businesses:", "h1ac": "Google and Meta in December",
  "answer": "For Christmas, a small business gets the most from short, local ads: target the area you actually serve, run them on the days and hours people buy, lead with one clear offer, and send clicks to a page or call button that matches the ad. Google ads reach people who are searching right now; Meta ads on Facebook and Instagram reach nearby people who are not searching yet. Start before your busiest week so the ads have time to learn.",
  "items": [
   ("Pick one goal", "Calls, bookings, store visits or online orders. One goal per campaign keeps the money in one place."),
   ("Target your real area", "Set a radius or the ZIP codes you serve. Shoppers far away cost money and rarely buy."),
   ("Start early in December", "Ads often need several days to settle, so launch before your peak days, not on them."),
   ("Lead with one offer", "The same offer as your Google profile and website, with the end date in the ad."),
   ("Use call buttons for service businesses", "Plumbers, HVAC, roofers and salons: let people call or book straight from the ad."),
   ("Send clicks to a matching page", "A page with the offer, prices or service, your phone and a short form. Not just the home page."),
   ("Schedule around your hours", "Pause or lower ads when no one can answer the phone, and on days you are closed."),
   ("Measure leads, not clicks", "Track calls, forms and bookings. A cheap click that never calls is not a good result."),
  ],
  "faq": [
   ("Google ads or Meta ads for Christmas?", "Google ads catch people searching for what you sell or fix right now. Meta ads reach nearby people who have not searched yet. Many local businesses use both, with most of the budget where their customers buy."),
   ("How much should a small business spend on holiday ads?", "Set a daily amount you are comfortable losing while you test, watch the leads for a few days, then move money to what brings calls. Business Santa helps set a budget that fits your area and goal."),
   ("Do ads help my SEO?", "Not directly. Ads bring customers today, while your Google profile, reviews and pages bring customers for free over time."),
  ],
 },
 {
  "slug": "guides/get-found-on-chatgpt-by-holiday-shoppers", "holiday": True, "date": XMAS_DATE, "nav": "ChatGPT and holiday shoppers",
  "also": (("/guides/how-salons-get-found-on-ai-search", "How salons and spas get found on AI search"), ("/ai-search-optimization", "AI search optimization for small businesses")),
  "title": "Get Found on ChatGPT by Holiday Shoppers: A Local Guide | Business Santa",
  "desc": "More holiday shoppers ask ChatGPT and other AI assistants where to buy and who to call. How a US local business makes sure it is the one they recommend this Christmas.",
  "h1": "Get found on ChatGPT", "h1ac": "by holiday shoppers",
  "answer": "When someone asks ChatGPT or another AI assistant for the best gift shop, bakery or emergency plumber nearby, it can search the web and answer from the clearest, most trusted information it finds. To be the business it names, keep your Google and Bing listings complete and current, have pages that answer real holiday questions in plain words, earn reviews and mentions on other sites, and make sure your name, address and phone match everywhere.",
  "items": [
   ("Ask it yourself", "Ask ChatGPT for your service in your city, with its web search on, and note who it names and which sources it shows."),
   ("Complete your Google and Bing listings", "Some AI assistants draw on search engine results, so a complete Google Business Profile and Bing Places listing both matter."),
   ("Answer holiday questions on your site", "Gift ideas, holiday menus, last order dates, winter emergency service: short, clear answers on real pages."),
   ("Say exactly what you do and where", "One line near the top of each page: what you do, for whom, in which city or area."),
   ("Get mentioned on other sites", "Local news, gift guides, chambers of commerce and directories. AI answers lean on sources other than you."),
   ("Keep reviews steady", "Recent reviews that mention your products or services give assistants and shoppers something concrete."),
   ("Match your details everywhere", "The same name, address, phone and hours across Google, Bing, Apple Maps, Yelp, Facebook and your website."),
   ("Check again every two weeks", "Ask the same questions again and see if your business shows up more often."),
  ],
  "faq": [
   ("Can I pay to be recommended by ChatGPT?", "No. You earn it by being the clearest, best-supported answer, which is the same work that helps you on Google."),
   ("How fast can a business start showing in AI answers?", "Fixes to listings and pages can be picked up within weeks; mentions on other sites build up over months. Starting now helps this season and the next."),
   ("Is this different from SEO?", "It builds on SEO. The same clear pages, listings and reviews help both, with extra care that every answer is easy for an assistant to quote."),
  ],
 },
 {
  "slug": "guides/winter-plumbing-and-heating-leads", "holiday": True, "date": XMAS_DATE, "nav": "Winter plumbing and heating leads",
  "title": "Winter Plumbing and Heating Leads: Get Found Before the Freeze | Business Santa",
  "desc": "How US plumbers and HVAC companies get found on Google and Maps when the cold hits: frozen pipe and no heat pages, holiday hours, emergency calls and reviews.",
  "h1": "Winter plumbing and heating leads:", "h1ac": "get found before the freeze",
  "answer": "When the first hard freeze hits, people search for burst pipe repair, frozen pipes and no heat near me, and they call the first business that looks open and close. Plumbers and HVAC companies win those calls with a Google profile that shows emergency service and correct holiday hours, a page for each winter problem, a phone number that is answered, and recent reviews that mention fast help.",
  "items": [
   ("Show emergency service clearly", "If you take emergency calls, say so on your Google profile, website header and every winter page."),
   ("Set holiday hours and an after-hours line", "Christmas Eve, Christmas Day and New Year as special hours, with how to reach you when closed."),
   ("Build a page for each winter problem", "Frozen pipes, burst pipe repair, water heater out, furnace not working, heat pump in cold weather."),
   ("Add the towns you really serve", "Name your service area on each page and in your Google profile service area."),
   ("Post a freeze tip before the cold", "A short Google post on how to keep pipes from freezing, with your number for when it goes wrong."),
   ("Answer the phone or call back fast", "Winter callers move to the next business in minutes. Missed calls are missed jobs."),
   ("Ask every winter job for a review", "Reviews that say fast response and fixed it on a cold night help the next caller choose you."),
   ("Run a small local call ad on cold nights", "A call-only or call-first ad for your area when the forecast drops below freezing."),
  ],
  "also": (("/seo-for-hvac", "SEO for HVAC companies: heating and cooling calls from Google Maps"), ("/seo-for-plumbers", "SEO for plumbers that makes the phone ring")),
  "src": (GOOGLE_SPECIAL,),
  "faq": [
   ("When should plumbers prepare for winter searches?", "Before the first freeze in your area. Pages and profile updates need a little time to be picked up, so November is the right time."),
   ("Do HVAC companies need separate pages for heating?", "Yes. Furnace repair, heat pump repair and no heat emergencies are different searches and deserve their own clear pages."),
   ("Should I show prices on winter pages?", "If you can, a starting price or a call-out fee builds trust. If not, say what affects the price and that you quote before work starts."),
  ],
 },
 {
  "slug": "guides/winter-roofing-leads", "holiday": True, "date": XMAS_DATE, "nav": "Winter roofing leads",
  "title": "Winter Roofing Leads: Get Found for Ice Dams and Storm Damage | Business Santa",
  "desc": "How US roofers get found on Google and Maps in winter: pages for ice dams, snow and storm damage, emergency tarping, holiday hours and reviews from winter jobs.",
  "h1": "Winter roofing leads:", "h1ac": "get found for ice dams and storm damage",
  "answer": "In winter, homeowners search for ice dam removal, roof leak repair and emergency roof tarping near me, often after a storm and often at night. Roofers who win those calls show emergency service on their Google profile, keep holiday hours correct, have a clear page for each winter problem and the towns they serve, answer the phone fast and ask every winter customer for a review.",
  "items": [
   ("Show emergency service clearly", "If you tarp or repair leaks after hours, say so on your Google profile, website header and every winter page."),
   ("Build a page for each winter problem", "Ice dams, roof leaks, snow load damage, wind and storm damage, emergency tarping. Each one is a different search."),
   ("Name the towns you really serve", "Add your service area to each page and to your Google profile, so Maps shows you to the right homeowners."),
   ("Set holiday hours and an after-hours line", "Christmas Eve, Christmas Day and New Year as special hours on Google, with how to reach you when closed."),
   ("Post a winter tip before storms", "A short Google post on spotting ice dams or roof leaks, with your number for when help is needed."),
   ("Answer the phone or call back fast", "Leak calls go to the next roofer in minutes. A missed call in a storm is a missed job."),
   ("Ask every winter job for a review", "Reviews that say fast help and fixed the leak during a storm help the next homeowner choose you."),
   ("Get ready for the spring rush now", "Storm work in winter leads to inspections and replacements in spring. Collect contacts and follow up."),
  ],
  "src": (GOOGLE_SPECIAL,),
  "faq": [
   ("Do roofers get leads in winter?", "Yes. Leaks, ice dams and storm damage bring urgent calls, and homeowners pick the roofer who looks open and close by on Google."),
   ("Should a roofer show emergency service on Google?", "Only if you really offer it. If you do, say it clearly on your profile and website, and make sure someone answers."),
   ("What should a winter roofing page include?", "The problem in plain words, what you do about it, the towns you cover, your phone number, photos of real jobs and how fast you respond."),
  ],
 },
]

# 19 Nov 2026 (cloud daily run): last-minute Christmas guide, third in the Christmas cluster.
HOLIDAY_GUIDES.insert(2, {
 "slug": "guides/last-minute-christmas-marketing",
 "holiday": True,
 "date": "2026-11-19",
 "nav": "Last-minute Christmas marketing",
 "title": "Last-Minute Christmas Marketing Ideas for Small Business 2026 | Business Santa",
 "desc": "Eight last-minute Christmas marketing ideas a US small business can still do in December 2026: last order dates, holiday hours, Google offers, gift cards, reviews and AI search.",
 "h1": "Last-minute Christmas marketing:",
 "h1ac": "8 ideas that still work in December",
 "answer": "The best last-minute Christmas marketing for a small business is the work shoppers see the moment they search: your last order and pickup dates, your Christmas Eve and Christmas Day hours on Google, one clear offer posted on your Google profile, gift cards that are easy to buy, and fresh reviews. All of it can be done in a day or two and shows on Google within days, which is why it still pays off in the last weeks before December 25.",
 "pre": [
  ("Why the last weeks <span class=\"ac\">still count</span>",
   "<p>Holiday shoppers are still deciding where to buy in December, and many decide on their phones. In the 2026 American Express Shop Small Impact Study (reported by Small Business Trends on November 13, 2026), 88% of US consumers said they are likely to shop at a small, independently owned business or restaurant this holiday season, 45% said they rely on ratings and reviews to find one, and 35% plan to use AI to find small businesses. Those are stated plans, not sales, but they point to the same thing: the businesses that look current on Google, Maps and AI answers in December get the visit.</p>"),
 ],
 "list_h": "8 last-minute ideas, <span class=\"ac\">in the order to do them</span>",
 "items": [
  ["Show your last order and pickup dates",
   "Put them at the top of your website and in a Google profile post. If you ship, USPS recommends sending by December 17 (Ground Advantage), December 18 (Priority Mail) and December 19 (Priority Mail Express) for delivery by Christmas in the lower 48 states."],
  ["Set Christmas Eve, Christmas Day and New Year hours on Google",
   "Add them as special hours on your Google Business Profile, even if you keep normal hours, and match them on Apple Maps, Bing, Yelp and Facebook."],
  ["Post one clear offer on your Google profile",
   "An Offer post needs a title, dates and times, and Google adds a View offer button for you. Keep it to one simple deal with an end date, so shoppers know it is current."],
  ["Make gift cards easy to buy",
   "A gift card is the last-minute gift that never misses a shipping date. Link to it from your home page, your Google profile and every December post."],
  ["Say what makes you the easy choice",
   "Open late, same-day pickup, gift wrapping, local delivery, parking: one line near the top of your home page and in your Google profile description."],
  ["Ask December customers for a review",
   "Hand out a short review link or QR code at the counter or in your receipt email. A fresh review helps the next shopper pick you the same week."],
  ["Answer the questions AI assistants get",
   "Write short, plain answers on your site to what shoppers ask: last order date, gift ideas under $50, holiday menu, emergency service on Christmas. ChatGPT and other assistants quote clear pages like these."],
  ["Run a short local ad for your busiest days",
   "If budget allows, a small Google or Meta ad aimed at people near you for the last 10 days before Christmas reaches shoppers today, while the fixes above keep working after it stops."],
 ],
 "post": [
  ("What to skip <span class=\"ac\">this late</span>",
   "<p>A new website, a brand-new social channel or a big content plan will not pay off before December 25. Put the time into the eight steps above, then plan January: ask your December customers for reviews, post your New Year hours and open January bookings.</p>"),
 ],
 "src": [
  ["https://www.usps.com/holiday/holiday-shipping-dates.htm", "USPS: 2026 holiday shipping deadlines"],
  ["https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts"],
  ["https://support.google.com/business/answer/6303076", "Google Business Profile Help: How to set special hours"],
  ["https://smallbiztrends.com/88-of-consumers-plan-to-shop-small-this-holiday-season/", "Small Business Trends: 2026 American Express Shop Small Impact Study (November 13, 2026)"],
 ],
 "also": [
  ["/guides/holiday-hours-on-google", "How to set holiday hours on Google"],
  ["/guides/christmas-google-business-profile-posts", "Christmas Google profile post ideas"],
  ["/guides/holiday-ads-for-small-business", "Holiday ads for small businesses"],
  ["/guides/get-found-on-chatgpt-by-holiday-shoppers", "Get found on ChatGPT by holiday shoppers"],
 ],
 "faq": [
  ["Is it too late for Christmas marketing in December?",
   "No. Holiday hours, Google profile posts, offers, photos and review replies can show on Google within days, so they still help in the last two weeks before Christmas."],
  ["What is the fastest thing to fix?",
   "Your Christmas Eve and Christmas Day hours on Google. Wrong hours cost visits and bring unhappy reviews, and they take a few minutes to set."],
  ["Can Business Santa do this for me?",
   "Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it."],
 ],
})

# 20 Nov 2026 (cloud daily run): Black Friday checklist, placed before Small Business Saturday in the Christmas cluster.
HOLIDAY_GUIDES.insert(1, {
 "slug": "guides/black-friday-small-business-checklist",
 "holiday": True,
 "date": "2026-11-20",
 "nav": "Black Friday checklist",
 "title": "Black Friday 2026 Checklist for Small Businesses on Google | Business Santa",
 "desc": "Black Friday is November 27, 2026. A checklist for US small businesses to get found on Google and Maps: hours, an Offer post, stock, pickup and reviews.",
 "h1": "Black Friday 2026:",
 "h1ac": "a checklist to get found on Google",
 "answer": "Black Friday 2026 is Friday, November 27. To get found that day, set your Thanksgiving and Black Friday hours as special hours on your Google Business Profile, post one clear Black Friday offer with start and end dates, make sure your website shows the same offer at the top on a phone, show pickup or delivery options, and reply to reviews and messages the same day. Shoppers compare businesses on Google in seconds, and the one with current hours, a dated offer and fresh reviews gets the visit or the order.",
 "pre": [
  ("Why Black Friday <span class=\"ac\">is a Google day</span>",
   "<p>The National Retail Federation expects 182.7 million US shoppers between Thanksgiving and Cyber Monday 2026, with Black Friday the busiest day at 126 million. Of the people planning to shop on Black Friday, 89% plan to shop online and 67% in stores (NRF survey released November 19, 2026, reported by Chain Drug Review). Most of them will check a business on their phone before they buy or drive over, so what Google shows about you that morning decides a lot of the weekend.</p>"),
 ],
 "list_h": "The Black Friday checklist, <span class=\"ac\">in the order to do it</span>",
 "items": [
  ["Set Thanksgiving and Black Friday hours on Google",
   "Add both days as special hours on your Google Business Profile, even if Friday is a normal day, and match them on Apple Maps, Bing, Yelp, Facebook and your website. Google can review edits before they show, so do it this week, not on Thursday night."],
  ["Post one Black Friday offer on your Google profile",
   "Use an Offer post with a short title, the start and end dates, and simple terms. One clear deal with an end date reads as current; a vague sale brings questions and calls you cannot answer on a busy day."],
  ["Put the same offer at the top of your website",
   "A shopper who taps through from Google should see the offer, your hours and your address or order button on a phone screen without scrolling. If the website says something different from Google, fix the website."],
  ["Check stock and limits before you post",
   "Only promote what you can deliver. If quantities are limited, say so in the offer terms. Sold-out deals are one of the fastest routes to an unhappy review."],
  ["Show pickup, curbside or local delivery",
   "If you offer them, say so on your Google profile and near the top of your website. Many Black Friday shoppers want the deal without the line."],
  ["Add fresh photos of what is on offer",
   "Real photos of the shop, the holiday display or the products in the deal, taken this month. Shoppers trust a profile that looks recent."],
  ["Answer reviews and messages the same day",
   "Black Friday brings more questions than any other weekend. Reply to every review and message quickly, and keep a short answer ready for parking, returns and gift receipts."],
  ["Plan the weekend, not just the day",
   "Small Business Saturday is November 28 and Cyber Monday is November 30. Decide now whether the offer runs all weekend or changes each day, and update the Google post and website when it does."],
 ],
 "post": [
  ("If you are a service business, <span class=\"ac\">not a shop</span>",
   "<p>Plumbers, HVAC companies, salons, dentists and law firms can use Black Friday too: a dated gift card bonus, a winter tune-up price or a free consultation week, posted on your Google profile with clear terms. For a firm, see what our <a href=\"/seo-for-law-firms\">law firm SEO services</a> set up on Google. The same rules apply: correct hours, one simple offer with an end date, and quick replies.</p>"),
 ],
 "src": [
  ["https://support.google.com/business/answer/6303076", "Google Business Profile Help: How to set special hours"],
  ["https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts"],
  ["https://chaindrugreview.com/nrf-expects-182-7-million-shoppers-over-thanksgiving-weekend/", "Chain Drug Review: NRF expects 182.7 million shoppers over Thanksgiving weekend (November 19, 2026)"],
 ],
 "also": [
  ["/guides/holiday-hours-on-google", "How to set holiday hours on Google"],
  ["/guides/small-business-saturday-checklist", "Small Business Saturday 2026 checklist"],
  ["/guides/christmas-google-business-profile-posts", "Christmas Google profile post ideas"],
  ["/guides/holiday-ads-for-small-business", "Holiday ads for small businesses"],
 ],
 "faq": [
  ["When is Black Friday 2026?",
   "Friday, November 27, 2026, the day after Thanksgiving. Small Business Saturday is November 28 and Cyber Monday is November 30."],
  ["How do I add a Black Friday offer to my Google Business Profile?",
   "Open your Business Profile on Google, choose to add a post, pick Offer, then add a title, the start and end dates and any terms. If your category does not show Offer, use an Update post with the same details."],
  ["Is it too late to prepare for Black Friday?",
   "No. Hours, an Offer post, photos and a clear offer on your website can all be done in an afternoon. Do them early in the week so Google has time to show the changes."],
  ["Can Business Santa do this for me?",
   "Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it."],
 ],
})
for _g in HOLIDAY_GUIDES:
    if _g["slug"] == "guides/small-business-saturday-checklist" and not _g.get("also"):
        _g["also"] = (("/guides/black-friday-small-business-checklist", "Black Friday 2026 checklist for small businesses"), ("/guides/holiday-hours-on-google", "How to set holiday hours on Google"), ("/guides/christmas-google-business-profile-posts", "Christmas Google profile post ideas"))

# 21 Nov 2026 (cloud daily run): Cyber Monday guide, placed after Small Business Saturday in the Christmas cluster.
_CM = {
 "slug": "guides/cyber-monday-small-business",
 "holiday": True,
 "date": "2026-11-21",
 "nav": "Cyber Monday plan",
 "title": "Cyber Monday 2026 for Small Businesses: Get Found on Google | Business Santa",
 "desc": "Cyber Monday is November 30, 2026. How US small businesses get found on Google that day: one offer, product listings, pickup, gift cards and reviews.",
 "h1": "Cyber Monday 2026:",
 "h1ac": "how a small business gets found on Google",
 "answer": "Cyber Monday 2026 is Monday, November 30. A small business gets found that day by running one clear online offer with an end date, posting it on its Google Business Profile, putting it at the top of its website with a checkout that works on a phone, showing its products on Google (free local listings are free for stores with a physical location), and making gift cards, local pickup and delivery easy to find. You do not need a big online store: a local shop, salon or service business can sell gift cards, prepaid packages and pickup orders the same way.",
 "pre": [
  ("Cyber Monday morning: <span class=\"ac\">3 things to check on Google before noon</span>",
   "<p>Open Google Maps on your phone, search your business name and check three things before the lunch rush. <b>1. Hours:</b> it should say Open for Monday, November 30, with the right times (if your hours are different that day, set special hours). <b>2. Your offer:</b> the Offer post shows the right deal, the right end date and a button that works. <b>3. Call and website:</b> tap Call and Website yourself; the number rings and the page opens on your offer. If any of these is wrong, fix it in your Business Profile first; most edits show within minutes, though Google can review some changes before they appear.</p>"),
  ("Why Cyber Monday <span class=\"ac\">matters for local businesses</span>",
   "<p>The National Retail Federation expects 182.7 million US shoppers from Thanksgiving through Cyber Monday 2026 (NRF survey released November 19, 2026, reported by Chain Drug Review). Last year NRF named Cyber Monday the second most popular day of that weekend, with 73.9 million people planning to shop (NRF, November 20, 2025). Many of those shoppers search Google for a gift, a deal or a local option they can pick up, so a small business with a clear offer on Google competes on the same screen as the big brands.</p>"),
 ],
 "list_h": "The Cyber Monday plan, <span class=\"ac\">in the order to do it</span>",
 "items": [
  ["Pick one online offer with an end date",
   "One simple deal, such as 20% off gift cards, a holiday bundle or free local delivery, with clear dates and terms. Use the same wording everywhere so shoppers trust it."],
  ["Post it on your Google Business Profile",
   "Add an Offer post with a short title, the start and end dates and the terms. If your category does not show Offer, use an Update post with the same details."],
  ["Put it at the top of your website",
   "The offer, the price and an order or book button should be visible on a phone without scrolling. Test the whole checkout on your own phone before Monday."],
  ["Show your products on Google",
   "If you have a store, Google Merchant Center can show the products on your shelves on Search, Maps and your Business Profile through free local listings, at no cost. If you only sell online, Merchant Center is also where Google product listings start."],
  ["Sell gift cards and prepaid packages",
   "Service businesses win Cyber Monday with gift cards: a salon package, a spa day, a dental whitening voucher, an HVAC tune-up. Put the gift card link on your Google profile and your home page."],
  ["Say how people get it",
   "Local pickup, curbside, same-day delivery or email delivery for gift cards. Say it in the offer and near the top of your website, so a shopper does not have to ask."],
  ["Be ready for questions",
   "Answer Google messages, reviews and calls the same day, with a short ready answer for shipping, returns and gift receipts."],
  ["Plan the next date",
   "After Cyber Monday, update the offer for December: your last day to order for Christmas delivery, Christmas Eve hours and gift cards for last-minute buyers."],
 ],
 "post": [
  ("If you are a service business, <span class=\"ac\">not a store</span>",
   "<p>Plumbers, HVAC companies, roofers, dentists, salons and law firms can use Cyber Monday too: a dated gift card bonus, a winter maintenance plan at a holiday price, or a free consultation week booked online. For a firm, see what our <a href=\"/seo-for-law-firms\">law firm SEO services</a> set up on Google. Post it on your Google profile with clear terms, and make the booking or gift card link the first thing people see on your website.</p>"),
 ],
 "src": [
  ["https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts"],
  ["https://support.google.com/merchants/answer/15310605?hl=en", "Google Merchant Center Help: Benefits of free local listings"],
  ["https://support.google.com/merchants/answer/14615117?hl=en", "Google Merchant Center Help: Local inventory ads and free local listings overview"],
  ["https://nrf.com/media-center/press-releases/thanksgiving-weekend-expected-to-draw-largest-number-of-shoppers-on-record", "NRF: Thanksgiving weekend expected to draw largest number of shoppers on record (November 20, 2025)"],
  ["https://chaindrugreview.com/nrf-expects-182-7-million-shoppers-over-thanksgiving-weekend/", "Chain Drug Review: NRF expects 182.7 million shoppers over Thanksgiving weekend (November 19, 2026)"],
 ],
 "also": [
  ["/guides/black-friday-small-business-checklist", "Black Friday 2026 checklist for small businesses"],
  ["/guides/small-business-saturday-checklist", "Small Business Saturday 2026 checklist"],
  ["/guides/holiday-hours-on-google", "How to set holiday hours on Google"],
  ["/guides/last-minute-christmas-marketing", "Last-minute Christmas marketing ideas"],
 ],
 "faq": [
  ["When is Cyber Monday 2026?",
   "Monday, November 30, 2026, the Monday after Thanksgiving. Black Friday is November 27 and Small Business Saturday is November 28."],
  ["Can a local business without an online store use Cyber Monday?",
   "Yes. Sell gift cards or prepaid packages online, offer local pickup, or take bookings at a holiday price. Post the offer on your Google profile so local shoppers see it when they search."],
  ["Are Google product listings free?",
   "Free local listings are free: Google shows the in-store products of eligible stores across Search, Maps and the Business Profile at no cost. Local inventory ads are the paid option, and you can use either or both."],
  ["Can Business Santa do this for me?",
   "Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it."],
 ],
}
HOLIDAY_GUIDES.insert(next(i for i, _g in enumerate(HOLIDAY_GUIDES) if _g["slug"] == "guides/small-business-saturday-checklist") + 1, _CM)
for _g in HOLIDAY_GUIDES:
    if _g["slug"] in ("guides/black-friday-small-business-checklist", "guides/small-business-saturday-checklist") and _g.get("also") and not any(u == "/guides/cyber-monday-small-business" for u, _ in _g["also"]):
        _g["also"] = tuple(_g["also"]) + (("/guides/cyber-monday-small-business", "Cyber Monday 2026 plan for small businesses"),)
# 22 Nov 2026: in-body link to the store address pages guide from the Small Business Saturday guide (striking distance push).
for _g in HOLIDAY_GUIDES:
    if _g["slug"] == "guides/small-business-saturday-checklist" and not any(u == "/guides/local-store-pages" for u, _ in _g.get("also", ())):
        _g["also"] = tuple(_g.get("also", ())) + (("/guides/local-store-pages", "Store address pages for shoppers who visit in person"),)

# 22 Nov 2026 (cloud daily run): Christmas promotion ideas guide, in the Christmas cluster after Cyber Monday.
# Targets the fixed cluster query "small business christmas promotions"; offer ideas by industry, each posted on Google.
HOLIDAY_GUIDES.insert(next(i for i, _g in enumerate(HOLIDAY_GUIDES) if _g["slug"] == "guides/cyber-monday-small-business") + 1, {
 "slug": "guides/christmas-promotion-ideas-for-small-business",
 "holiday": True,
 "date": "2026-11-22",
 "nav": "Christmas promotion ideas",
 "title": "Christmas Promotion Ideas for Small Businesses 2026: 12 Offers | Business Santa",
 "desc": "12 Christmas promotion ideas for US small businesses in 2026, with examples for shops, salons, restaurants and home services, and how to post each on Google.",
 "h1": "Christmas promotion ideas for small businesses:",
 "h1ac": "12 offers that work in 2026",
 "answer": "The best Christmas promotions for a small business are simple, dated and easy to find on Google: a gift card bonus, a holiday bundle, a last order or booking date, a pickup or delivery promise, and a thank you offer that brings people back in January. Pick two or three that fit your business, give each one a clear end date, and post them on your Google Business Profile and at the top of your website, so shoppers who search in December see them first.",
 "pre": [
  ("The 2026 Christmas calendar <span class=\"ac\">for your promotions</span>",
   "<p>Thanksgiving is Thursday, November 26, Black Friday November 27, Small Business Saturday November 28, Cyber Monday November 30 and Giving Tuesday December 1. The last Saturday before Christmas is December 19, Christmas Eve is a Thursday and Christmas Day a Friday. Plan each promotion around one of these dates, and set your <a href=\"/guides/holiday-hours-on-google\">holiday hours on Google</a> before the first one.</p>"),
 ],
 "list_h": "12 Christmas promotion ideas, <span class=\"ac\">and who they suit</span>",
 "items": [
  ["Gift card bonus",
   "Buy a $100 gift card, get a $20 bonus card for January. It suits salons, spas, restaurants, shops and even dentists and HVAC companies, and it brings the buyer back after the holidays."],
  ["A holiday bundle",
   "Two or three things people already buy together, at one holiday price: a cut and color with a take-home product, a dinner for four, a furnace check plus a filter change. One price is easier to say on Google than a list of discounts."],
  ["A last order or booking date",
   "\"Order by December 18 for Christmas delivery\" or \"Book by December 20 for a Christmas Eve appointment\". A clear deadline is a promotion on its own, and it stops angry calls on December 23."],
  ["Christmas Eve pickup",
   "Online or phone orders ready to collect on Christmas Eve, with the pickup hours set as special hours on Google. It suits bakeries, restaurants, florists, gift shops and liquor stores."],
  ["Free gift wrapping or a gift receipt",
   "Small, cheap and loved by busy shoppers. Say it in the offer post and at the till, and add a photo of your wrapped gifts to your Google profile."],
  ["A Giving Tuesday partner",
   "On December 1, give part of the day's sales to a named local charity, school or food bank, and say exactly how much. Partners often share it with their own followers."],
  ["A twelve days countdown",
   "One small daily deal from December 1 to 12, each with its own Google post. It gives people a reason to check your profile every day and gives you fresh posts to show."],
  ["A winter readiness check",
   "For plumbers, HVAC companies and roofers: a fixed-price furnace, pipe or roof check before the holidays, so guests do not arrive to a cold house or a leak. Post it before the first cold snap."],
  ["A holiday party package",
   "For restaurants, bars, event spaces and caterers: a set menu for office and family parties with a booking deadline. Put the menu on your website and link it from your Google profile."],
  ["Gifts from a local business",
   "A \"gifts under $50\" or \"gifts for him\" page or table, with real products and prices. People search that way in December, and Google can show your products for free with free local listings."],
  ["A New Year booking offer",
   "Book in December for January at a holiday price: a cleaning, a consultation, a service plan. It fills the quiet first weeks of the year."],
  ["A thank you and a review request",
   "After each December sale or job, send a short thank you with your review link. December reviews help you show up in January, when many people search for a new provider."],
 ],
 "post": [
  ("How to post a Christmas promotion <span class=\"ac\">on Google</span>",
   "<ol class=\"steps\"><li><b>Use an Offer post</b>On your Google Business Profile, add a post, choose Offer, and write a short title, the start and end dates and the terms. If your category does not show Offer, use an Update post with the same details.</li><li><b>Add one good photo</b>A real photo of the product, the bundle or your team, not a stock picture.</li><li><b>Put the same offer on your website</b>The same words and dates near the top of your home page on a phone, with one button to buy, book or call.</li><li><b>Set your holiday hours</b>Special hours for every day the promotion changes your hours, so Google does not show you as open when you are closed.</li><li><b>Update it when it ends</b>Swap the post when the date passes, so nobody finds an expired offer.</li></ol>"),
  ("Promotions to <span class=\"ac\">avoid</span>",
   "<p>Offers you cannot keep, a fake \"was\" price, \"ends tonight\" that never ends, and discounts so deep that a busy December loses money. Google also asks that offer posts are real and accurate. One honest offer with a date beats five vague ones.</p>"),
 ],
 "also": (("/guides/christmas-google-business-profile-posts", "Christmas Google profile post ideas"), ("/guides/last-minute-christmas-marketing", "Last-minute Christmas marketing ideas"), ("/guides/cyber-monday-small-business", "Cyber Monday 2026 plan for small businesses"), ("/12-days-of-business-santa", "Nominate a business for the 12 Days of Business Santa")),
 "src": [
  ["https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts"],
  list(GOOGLE_SPECIAL),
  ["https://support.google.com/merchants/answer/15310605?hl=en", "Google Merchant Center Help: Benefits of free local listings"],
 ],
 "faq": [
  ["What is a good Christmas promotion for a small business?",
   "One that is simple, dated and fits what customers already buy from you: a gift card bonus, a holiday bundle, a last order date or a pickup promise. Post it on your Google Business Profile and your website with a clear end date."],
  ["When should a small business start Christmas promotions?",
   "Before Thanksgiving if you can, and no later than the first week of December. Shoppers start comparing on Black Friday weekend, and posts and pages need a few days to be seen."],
  ["Do service businesses need Christmas promotions?",
   "They help. Plumbers, HVAC companies, roofers, dentists and law firms can offer a winter check, a gift card, a New Year booking price or a free consultation week, posted on Google with dates and terms."],
  ["Can Business Santa set up my Christmas promotion on Google?",
   "Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it."],
 ],
})

# 23 Nov 2026 (cloud daily run): striking distance upgrades (optimiser note 22 Nov) and a new Christmas cluster guide.
_ALL23 = GUIDES + ROOF_GUIDES + DENT_GUIDES + SALON_GUIDES + PLUMB_GUIDES + REST_GUIDES + RETAIL_GUIDES + HOLIDAY_GUIDES
def _g23(slug): return next(_g for _g in _ALL23 if _g["slug"] == slug)
def _also23(slug, link):
    _g = _g23(slug)
    if not any(u == link[0] for u, _ in _g.get("also", ())):
        _g["also"] = tuple(tuple(x) for x in _g.get("also", ())) + (link,)
def _more23(slug, link):
    _p = next(_i for _i in INDUSTRIES if _i["slug"] == slug)
    if not any(u == link[0] for u, _ in _p.get("more", ())):
        _p["more"] = tuple(_p.get("more", ())) + (link,)

# (1) "temporarily closed business" (position 27, 28 days to 21 Nov) on the closed profile guide.
_mc = _g23("guides/google-business-profile-marked-closed")
_mc["title"] = "Temporarily Closed Business on Google? How to Fix It | Business Santa"
_mc["desc"] = "Temporarily closed business on Google, or marked permanently closed by mistake? How to reopen it, when not to, and why holiday closures need special hours."
_mc["h1"], _mc["h1ac"] = "Temporarily closed business on Google?", "How to fix it"
_mc["answer"] = ("If Google shows your business as temporarily closed and you are open, reopen it in your Business Profile: choose Edit profile, then Hours, then Open with main hours, set your days and times and save. "
                 "The same steps work for a business marked permanently closed by mistake, but if it was marked closed because you moved or changed your name, do not reopen it. "
                 "For short closures such as Thanksgiving or Christmas, Google says to use special hours, not a temporarily closed status.")
_mc["faq"] = list(_mc["faq"]) + [
 ("What does temporarily closed mean on Google?", "It means the Business Profile is set to closed for now, so Google shows Temporarily closed on Search and Maps. Google says it is meant for closures longer than 7 days, and temporarily closed businesses can rank below open ones for broad searches."),
 ("How do I remove permanently closed from my Google listing?", "If you are still open at the same place under the same name, open your Business Profile, choose Edit profile, then Hours, choose Open with main hours and save. If you moved or changed your name, add and verify a new profile instead."),
]
for _s in ("guides/holiday-hours-on-google", "guides/why-my-business-is-not-on-google-maps", "guides/christmas-promotion-ideas-for-small-business"):
    _also23(_s, ("/guides/google-business-profile-marked-closed", "Temporarily closed business on Google? How to fix it"))

# (2) Emergency plumber guide (page average position 10): winter angle, 2 more FAQs, 3 internal links.
_ep = _g23("guides/emergency-plumber-seo")
_ep["title"] = "Emergency Plumber SEO: Get 24 Hour and Frozen Pipe Calls | Business Santa"
_ep["desc"] = "Emergency plumber SEO for US plumbing companies: show up for \"emergency plumber\", \"24 hour plumber\" and frozen pipe searches on Google, Maps and ChatGPT."
_ep["answer"] = ("Emergency plumber SEO means showing up first when someone searches \"emergency plumber\" or \"24 hour plumber\" with water on the floor. "
                 "Your Google Business Profile hours must show you as open when people search, your website needs a clear emergency page with a tap-to-call button at the top, your listings must say you take emergency calls, and someone must actually answer. "
                 "Google shows businesses that look open and close to the searcher first, so honest hours and fast answers matter as much as rankings, and in winter that includes frozen and burst pipe searches.")
_ep["pre"] = [("Winter is <span class=\"ac\">emergency season</span>",
  "<p>Cold snaps bring frozen and burst pipe calls, no heat and no hot water, often at night and over the holidays. Before the first freeze, add a frozen pipes section to your emergency page, post a winter tip on your Google profile, and set your Thanksgiving, Christmas and New Year hours as special hours, so Google shows you as open on the nights you take calls. See <a href=\"/guides/winter-plumbing-and-heating-leads\">winter plumbing and heating leads</a> for the full plan.</p>")]
_ep["faq"] = list(_ep["faq"]) + [
 ("How do I rank for \"24 hour plumber near me\"?", "Only list 24 hour hours if you really answer around the clock, name the towns you cover on your profile and website, and collect reviews that mention night or weekend jobs. Distance still matters, so you show up most where you are close to the searcher."),
 ("Should my emergency page mention frozen pipes?", "Yes, in winter. People search for the problem, such as \"frozen pipe burst\" or \"no hot water\", so a short section that names each problem, what to do while waiting and your number helps you show up and get the call."),
]
_also23("guides/winter-plumbing-and-heating-leads", ("/guides/emergency-plumber-seo", "Emergency plumber SEO: get the 24 hour and frozen pipe calls"))
_also23("guides/google-maps-seo-for-plumbers", ("/guides/emergency-plumber-seo", "Emergency plumber SEO for 24 hour calls"))
_more23("seo-for-plumbers", ("/guides/emergency-plumber-seo", "Emergency plumber SEO: 24 hour and frozen pipe calls"))

# (3) Google Maps for restaurants and caterers (page average position 10): holiday catering angle, 2 more FAQs, 3 internal links.
_rc = _g23("guides/google-maps-for-restaurants-and-caterers")
_rc["title"] = "Google Maps Tips for Restaurants and Catering Companies | Business Santa"
_rc["desc"] = "Google Maps listing tips for US restaurants and catering companies: categories, menus, hours, photos, order links and holiday party catering."
_rc["pre"] = [("Holiday party season <span class=\"ac\">starts on Google Maps</span>",
  "<p>Office and family parties are booked in late November and early December, and many planners start with a Google search for catering near them. Add a holiday party or catering menu with a booking deadline, post it on your Google profile as an Offer or Update, and set special hours for Christmas Eve and New Year's Eve. Our <a href=\"/guides/christmas-promotion-ideas-for-small-business\">Christmas promotion ideas</a> include a party package you can copy.</p>")]
_rc["faq"] = list(_rc["faq"]) + [
 ("How do caterers get holiday party orders from Google?", "Show a holiday catering menu with prices or a starting price, a clear booking deadline and a short inquiry form, then post it on your Google profile and answer inquiries the same day. Reviews that mention office parties help you show up for those searches."),
 ("What category should a catering company use on Google Maps?", "Use Caterer as the main category if you do not serve walk-in diners. A restaurant that also caters keeps its restaurant type as the main category and adds Caterer as an extra one where Google offers it."),
]
_more23("seo-for-restaurants", ("/guides/google-maps-for-restaurants-and-caterers", "Google Maps tips for restaurants and catering companies"))
_also23("guides/christmas-promotion-ideas-for-small-business", ("/guides/google-maps-for-restaurants-and-caterers", "Holiday catering on Google Maps for restaurants and caterers"))
_also23("guides/christmas-google-business-profile-posts", ("/guides/google-maps-for-restaurants-and-caterers", "Google Maps tips for restaurants and catering companies"))

# (4) Wrong map pin (query "my business address on google maps is right but the map pin is wrong", position 6.3): answer that exact case.
_wl = _g23("guides/wrong-location-on-google-maps")
_wl["title"] = "Wrong Location on Google Maps? Fix a Wrong Map Pin | Business Santa"
_wl["faq"] = [("My address is right but the map pin is wrong. What do I do?", "Keep the address and move only the marker: in your Business Profile choose Edit profile, then Location, choose Adjust and drag the map until the marker sits on your door, then save. Check it again from a phone after a few days.")] + list(_wl["faq"])

# (5) New Christmas cluster guide: Christmas shipping deadlines 2026 (USPS dates from its 22 Sep 2026 release).
USPS_2026 = ("https://about.usps.com/newsroom/national-releases/2026/0922-usps-recommends-2026-holiday-mailing-shipping-dates.htm", "USPS newsroom: USPS recommends 2026 holiday mailing and shipping dates (September 22, 2026)")
FEDEX_2026 = ("https://www.fedex.com/content/dam/fedex/us-united-states/services/2026_Peak_Last_Day_to_ship.pdf", "FedEx: 2026 last day to ship for arrival by December 24, 2026 (PDF)")
HOLIDAY_GUIDES.insert(next(i for i, _g in enumerate(HOLIDAY_GUIDES) if _g["slug"] == "guides/christmas-promotion-ideas-for-small-business") + 1, {
 "slug": "guides/christmas-shipping-deadlines-2026",
 "holiday": True,
 "date": "2026-11-23",
 "nav": "Christmas shipping deadlines 2026",
 "title": "Christmas Shipping Deadlines 2026 for Small Businesses | Business Santa",
 "desc": "USPS Christmas 2026 ship-by dates (December 17 to 19) and how a small business turns them into a last order date on Google, its website and order emails.",
 "h1": "Christmas shipping deadlines 2026:",
 "h1ac": "set your last order date",
 "answer": ("For delivery before December 25, 2026, USPS recommends shipping by Thursday, December 17 for USPS Ground Advantage and First-Class Mail, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express, within the lower 48 states. "
            "Set your own last order date a day or two before the deadline of the service you use, then show that date on your Google Business Profile, at the top of your website and in every order email, so shoppers know when to buy and you avoid refunds after Christmas."),
 "pre": [
  ("USPS ship-by dates <span class=\"ac\">for Christmas 2026</span>",
   "<div class=\"tbl\"><table><thead><tr><th>USPS service</th><th>Ship by (lower 48 states)</th><th>Last order date if you need one day to pack</th></tr></thead><tbody>"
   "<tr><td><b>USPS Ground Advantage</b></td><td>Thursday, December 17</td><td>Wednesday, December 16</td></tr>"
   "<tr><td><b>First-Class Mail</b></td><td>Thursday, December 17</td><td>Wednesday, December 16</td></tr>"
   "<tr><td><b>Priority Mail</b></td><td>Friday, December 18</td><td>Thursday, December 17</td></tr>"
   "<tr><td><b>Priority Mail Express</b></td><td>Saturday, December 19</td><td>Friday, December 18</td></tr>"
   "</tbody></table></div><p>Dates from the USPS release of September 22, 2026, for expected delivery before December 25. USPS says Ground Advantage to Alaska, Hawaii and US territories can take 10 days or more, so set an earlier date for those buyers. FedEx publishes its own chart of last days to ship for arrival by December 24, 2026, and UPS publishes its own holiday schedule: check the carrier you use before you set your date.</p>"),
 ],
 "list_h": "How to set and show your <span class=\"ac\">last order date</span>",
 "items": [
  ["Start from the service you really use", "Look at how most of your December orders ship: Ground Advantage, Priority Mail, FedEx or UPS. Your last order date comes from that service, not the fastest one you could pay for."],
  ["Work back from the carrier date", "If you need a day to pack, your last order date is one working day before the ship-by date. For USPS Ground Advantage that is Wednesday, December 16."],
  ["Offer a faster option for late buyers", "After your normal cutoff, offer Priority Mail or Priority Mail Express at checkout until their dates, with the extra cost shown clearly."],
  ["Post the date on your Google profile", "Add an Update or Offer post such as \"Order by December 16 for Christmas delivery\" with a photo, and refresh it in the week before the date."],
  ["Put it at the top of your website", "One short line above the fold on phones and on every product page, so nobody has to search for it."],
  ["Add it to checkout and order emails", "Show the date in the cart and in order confirmations, and say plainly when an order placed today will arrive."],
  ["Give late shoppers a plan B", "After the last shipping date, point people to local pickup, local delivery or a gift card they can print. Set Christmas Eve pickup times as special hours on Google."],
  ["Tell far away buyers earlier", "Alaska, Hawaii, US territories and overseas buyers need earlier dates. Put them in your shipping policy and your FAQ."],
  ["Change the message the day after", "When the date passes, swap every banner and post to your plan B, so no one orders expecting a delivery you cannot make."],
 ],
 "post": [
  ("Copy this wording <span class=\"ac\">for your site and Google post</span>",
   "<ol class=\"steps\"><li><b>Banner</b>Order by Wednesday, December 16 for Christmas delivery in the lower 48 states. Need it later? Choose Priority Mail at checkout until December 17.</li><li><b>Google post</b>Last day to order for Christmas delivery: Wednesday, December 16. Missed it? Pick up in store on Christmas Eve or send a gift card today.</li><li><b>After the date</b>Shipping for Christmas has closed. Pick up in store until 3 pm on Christmas Eve, or send a gift card by email in two minutes.</li></ol><p>Change the dates and times to match your own carrier, packing time and Christmas Eve hours.</p>"),
 ],
 "also": (("/guides/christmas-promotion-ideas-for-small-business", "Christmas promotion ideas for small businesses"), ("/guides/last-minute-christmas-marketing", "Last-minute Christmas marketing ideas"), ("/guides/holiday-hours-on-google", "How to set holiday hours on Google"), ("/guides/cyber-monday-small-business", "Cyber Monday 2026 plan for small businesses")),
 "src": [list(USPS_2026), list(FEDEX_2026), ["https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts"], list(GOOGLE_SPECIAL)],
 "faq": [
  ["What is the last day to ship for Christmas 2026 with USPS?",
   "USPS recommends Saturday, December 19 for Priority Mail Express, Friday, December 18 for Priority Mail, and Thursday, December 17 for USPS Ground Advantage and First-Class Mail, for delivery before December 25 within the lower 48 states."],
  ["What last order date should a small business use?",
   "One working day before your carrier's ship-by date if you need a day to pack, or the same day if you ship orders the day they come in. For USPS Ground Advantage that usually means Wednesday, December 16."],
  ["How do I show my holiday shipping cutoff on Google?",
   "Add an Update or Offer post on your Google Business Profile with the date and a photo, keep it fresh until the date, then replace it with your pickup or gift card message."],
  ["Can Business Santa set this up for me?",
   "Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it."],
 ],
})
for _s in ("guides/christmas-promotion-ideas-for-small-business", "guides/last-minute-christmas-marketing", "guides/cyber-monday-small-business"):
    _also23(_s, ("/guides/christmas-shipping-deadlines-2026", "Christmas shipping deadlines 2026 and your last order date"))

# 23 Nov 2026 (quality audit): meta descriptions over 160 characters trimmed, same meaning, query words kept first.
for _s, _d in (
 ("guides/google-business-profile-checklist", "A plain-English Google Business Profile checklist for US small businesses: categories, services, hours, photos and reviews. 15 steps to rank higher on Maps."),
 ("guides/remove-fake-google-reviews", "A fake review on your Google Business Profile? What Google removes, how to report it in the Reviews Management Tool, how to appeal and what to do meanwhile."),
 ("guides/google-business-profile-verification-problems", "Stuck on Google Business Profile verification? Video rejected, Get verified showing again or a Review issues notice: what each means and how to fix it."),
 ("guides/google-reviews-disappeared", "Google reviews disappeared, or a new review is not showing? The reasons Google gives for missing and delayed reviews, and how to keep the reviews you earn."),
 ("guides/google-business-profile-for-salons", "How hair salons, nail salons, barbershops and spas set up a Google Business Profile that ranks on Maps: categories, services, Book button, photos, reviews."),
 ("guides/dental-reviews-hipaa", "How dental practices get more Google reviews and reply to good and bad ones without revealing patient information, with safe replies and HIPAA cases."),
 ("guides/last-minute-christmas-marketing", "Eight last-minute Christmas marketing ideas a US small business can still do in December 2026: last order dates, holiday hours, Google offers and gift cards."),
 ("guides/christmas-google-business-profile-posts", "Christmas post ideas for your Google Business Profile by business type: offers, events and updates that help shoppers choose you on Search and Maps."),
 ("guides/get-found-on-chatgpt-by-holiday-shoppers", "More holiday shoppers ask ChatGPT where to buy and who to call. How a US local business makes sure it is the one AI assistants recommend this Christmas."),
 ("guides/plumbing-seo-keywords", "The plumbing SEO keywords homeowners type, grouped by job: emergencies, drains, water heaters, leaks, sewer lines and remodels, and how to use them."),
):
    _g23(_s)["desc"] = _d
AI_PAGE["desc"] = "AI search optimization (GEO) for US small businesses: get named in ChatGPT, Google AI Overviews, Gemini and Perplexity answers. Free check from a real team."

# 24 Nov 2026 (Business Santa daily, cloud): insights BS-E1 (roofing: one page per search intent), BS-E2 (hair salon keywords, position 14.6),
# a Maps pin anchor, and Small Business Saturday 2026 with the Amex Shop Small Impact Study figure.
# "top" is optional raw HTML shown right under the answer (guides) or the intro (industry pages).
_rf = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-roofers")
_rf["title"] = "Roofing SEO Services for Roofing Companies | Business Santa"
_rf["desc"] = "Roofing SEO services for US roofing companies: Google Maps, storm season pages, reviews and ChatGPT. Free check, fixes from $120, $299 a month."
_rf["h1"], _rf["h1ac"] = "Roofing SEO services", "for roofing companies"
_rf["answer"] = ("Roofing SEO is the work that gets a roofing company found when homeowners look for a roofer on Google, Google Maps and AI answers like ChatGPT. "
                 "For a roofer, we fix your Google Business Profile, build a page for each service and town you really serve, grow reviews that name the job and the town, and make your website turn a visit into an inspection request. "
                 "Business Santa does this remotely for roofing companies across the US: a free check first, one-time fixes from $120, and monthly local SEO at $299 a month for one location with no contract.")
_rf["top"] = '<p>Want the words homeowners type first? See our <a href="/guides/roofing-seo-keywords">roofing SEO keywords list</a>, grouped by job.</p>'

_rk = _g23("guides/roofing-seo-keywords")
_rk["title"] = "Roofing SEO Keywords: 56 Keywords for Roofers (2026) | Business Santa"
_rk["desc"] = "Roofing SEO keywords for 2026: 56 searches homeowners type, grouped by job, which to target first, and how to see your own roofing keyword data free."
_rk["h1ac"] = "56 keywords for roofers in 2026"
_rk["top"] = '<p>This page is the keyword list. If you would rather have a team do the work, see our <a href="/seo-for-roofers">roofing SEO services</a>.</p>'
for _s in ("guides/google-business-profile-for-roofers", "guides/roofing-seo-cost", "guides/roofing-leads-after-a-storm", "guides/winter-roofing-leads"):
    _g = _g23(_s)
    _rest = tuple(tuple(x) for x in _g.get("also", ()) if x[0] != "/seo-for-roofers")
    _g["also"] = (("/seo-for-roofers", "SEO for roofers"),) + _rest

_sk = _g23("guides/salon-seo-keywords")
_sk["title"] = "Hair Salon Keywords: 48 Salon SEO Keywords for 2026 | Business Santa"
_sk["desc"] = "Hair salon keywords for 2026: 48 searches clients type, grouped for hair salons, nail salons, barbers and spas, and which page should use each one."
_sk["h1ac"] = "48 searches salon clients type in 2026"
_sk["top"] = ('<div class="tbl"><table><thead><tr><th>Hair salon keyword</th><th>What the searcher wants</th><th>Which page of a salon site should use it</th></tr></thead><tbody>'
  '<tr><td><b>hair salon near me</b></td><td>A good salon close by, often today</td><td>Home page and Google Business Profile</td></tr>'
  '<tr><td><b>hair salon in [town]</b></td><td>A salon in a named town, comparing options</td><td>Home page title and first heading</td></tr>'
  '<tr><td><b>walk in hair salon</b></td><td>A cut without booking ahead</td><td>Home page and hours on Google</td></tr>'
  '<tr><td><b>balayage near me</b></td><td>A colorist for one style, judged by photos</td><td>Color services page with real work</td></tr>'
  '<tr><td><b>hair extensions near me</b></td><td>A specialist, price and a consultation</td><td>Extensions page with prices or a range</td></tr>'
  '<tr><td><b>haircut prices near me</b></td><td>What a visit will cost before booking</td><td>Prices page and services on Google</td></tr>'
  '</tbody></table></div>')
_sk["faq"] = [
 ("What keywords should a hair salon use?", "The ones clients type when they want to book: \"hair salon near me\", \"hair salon in [town]\", \"walk in hair salon\" and service searches such as \"balayage near me\" or \"hair extensions near me\". Put your main service and town in your home page title and first heading, and give each service group its own page."),
 ("Should a salon target its city name?", "Yes, for the town where clients really come from. Use it in your home page title, your first heading and your Google Business Profile description. Nearby towns only get their own pages when you can show real clients and work from there."),
] + list(_sk["faq"])
_also23("guides/google-business-profile-for-salons", ("/guides/salon-seo-keywords", "Hair salon keywords: 48 searches salon clients type"))
_sl = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-salons-and-spas")
_sl["top"] = '<p>Need the exact words? Here are the <a href="/guides/salon-seo-keywords">hair salon keywords</a> clients type, with the page each one belongs on.</p>'

_wm = _g23("guides/why-my-business-is-not-on-google-maps")
_wm["also"] = tuple(((u, "Address right but the map pin wrong? Fix your Google Maps pin") if u == "/guides/wrong-location-on-google-maps" else (u, t)) for u, t in _wm["also"])

AMEX_2026 = ("https://www.americanexpress.com/en-us/newsroom/amex-for-business/2026-shop-small-impact-study-results/", "American Express: 2026 Shop Small Impact Study results (November 12, 2026)")
_sb = _g23("guides/small-business-saturday-checklist")
_sb["date"] = "2026-11-24"
_sb["answer"] = ("Small Business Saturday 2026 is Saturday, November 28, the day after Black Friday. "
                 "American Express says 88% of US consumers plan to shop at small businesses this holiday season, the highest level since 2012, so the shoppers are out that weekend: confirm your holiday hours on Google, post your offer on your Google Business Profile with clear dates, add fresh photos of the shop, make online orders and pickup easy to find, and reply to reviews quickly.")
_sb["top"] = ('<p>The figure comes from the American Express 2026 Shop Small Impact Study, released November 12, 2026. '
              'Short on time this week? Ask for our <a href="#check">free Google and ChatGPT visibility check</a> and we tell you which holiday fixes matter most for your shop.</p>')
_sb["src"] = tuple(_sb.get("src", ())) + (AMEX_2026,)
_sb["faq"] = list(_sb["faq"]) + [
 ("How many people shop small on Small Business Saturday?", "American Express's 2026 Shop Small Impact Study found 88% of US consumers plan to shop at small businesses this holiday season, the highest level since 2012. Being easy to find on Google that weekend is how a local shop gets its share."),
]
_g23("guides/roofing-leads-after-a-storm")["desc"] = "A storm-season SEO playbook for roofing companies: what to prepare before hail and wind season, what to do the week of a storm, and how to win reviews."
_g23("guides/roofing-seo-cost")["desc"] = "What roofing SEO costs, what drives the price, what a fair package includes and the red flags. Business Santa's own prices: free check, fixes from $120."

# 26 Nov 2026 (Business Santa daily, cloud): insight-BS-20261126-1 (Manav's yes on ins-20261124-1).
# A roofer version of the $149 Holiday Google tune-up, answering "roofing company local seo marketing" and
# "roofing seo services" in the first lines, linked from the roofing pages with exact anchors.
HOLIDAY_GUIDES.append({
 "slug": "guides/holiday-google-tune-up-for-roofers",
 "holiday": True,
 "parent": "seo-for-roofers",
 "date": "2026-11-26",
 "nav": "Winter Google profile check for roofers",
 "title": "Roofing Company Local SEO: Winter Google Profile Check | Business Santa",
 "desc": "Local SEO marketing for roofing companies before winter storms: what we check and fix on your Google profile, hours, photos and storm searches. Free check.",
 "h1": "Winter Google profile check for roofing companies:",
 "h1ac": "start free",
 "answer": ("Roofing company local SEO marketing is the work that gets a roofer chosen when a homeowner searches Google or Google Maps for a roof leak, storm damage or a roofer near me. "
            "Before winter storms and the holidays, the fastest part of our roofing SEO services is the Google profile: we check your Google Business Profile for roofing, your Christmas and New Year hours, your winter offer post and job photos, and what ChatGPT says when people ask for a roofer in your town. "
            "It starts with a free check, with no contract."),
 "top": ('<p>Want ongoing work instead? See our <a href="/seo-for-roofers">roofing SEO services</a>. Want the words homeowners type? '
         'See the <a href="/guides/roofing-seo-keywords">roofing SEO keywords list</a>.</p>'),
 "pre": [
  ("Winter and storm searches <span class=\"ac\">your profile must answer</span>",
   '<ul class="qs"><li>emergency roof repair near me</li><li>roof leak repair</li><li>roof tarping near me</li><li>ice dam removal</li><li>storm damage roof repair</li><li>roofer open today</li></ul>'
   "<p>Homeowners type these in a hurry, often at night or the day after a storm. Google says local results are based mainly on relevance, distance and prominence, so a roofer whose profile names the job, the towns served and the hours clearly has the best chance to show up and get the call. "
   'For the page side of winter work, read our <a href="/guides/winter-roofing-leads">winter roofing leads guide</a> and the <a href="/guides/roofing-leads-after-a-storm">storm season playbook for roofers</a>.</p>'),
 ],
 "list_h": "What we check and fix <span class=\"ac\">on your Google profile</span>",
 "items": [
  ("Category and services", "Primary category Roofing contractor, with roof repair, roof replacement, inspections, gutters and emergency tarping listed in the words homeowners use, if you offer them."),
  ("Service area", "The towns you really serve, so Google Maps shows you to the right homeowners and not to people two counties away."),
  ("Holiday and after-hours details", "Special hours for Thanksgiving, Christmas Eve, Christmas Day and New Year, and how to reach you for a leak when the office is closed."),
  ("A winter offer post", "One Google post with a clear winter offer or storm check, its dates and a button that works, written for a homeowner, not for search engines."),
  ("Fresh photos of real jobs", "Recent roofs, repairs and crews from your own work, added to the profile. We never use stock photos as your work."),
  ("Call and website buttons", "We tap them the way a homeowner would: the number rings, and the website opens on a page about the job they searched for."),
  ("Reviews", "We check that recent reviews have replies and show you a simple way to ask every winter customer for one. We never post or buy reviews."),
  ("A ChatGPT check", "We ask ChatGPT for a roofer in your town and show you what it says, plus the first thing to fix so you are easier to name."),
 ],
 "post": [
  ("How to start <span class=\"ac\">and what you need</span>",
   "<p><b>Start with a free check.</b> We send you what we found and the first fixes, with no contract. If you want us to make the fixes, you add us as a manager on your own Google Business Profile and can remove us at any time; we never ask for your password. "
   "Every change is made in your own profile, so you can see each one yourself. If you would rather have monthly help after the holidays, our roofing SEO services start with the same free check.</p>"),
 ],
 "src": (GOOGLE_SPECIAL,),
 "also": (("/seo-for-roofers", "Roofing SEO services for roofing companies"), ("/guides/google-business-profile-for-roofers", "Google Business Profile for roofers"), ("/christmas-marketing-for-small-business", "Christmas marketing plan for small businesses")),
 "faq": [
  ("What is local SEO marketing for a roofing company?", "It is the work that gets a roofing company found and chosen on Google, Google Maps and AI answers in the towns it serves: a complete Google Business Profile, a page for each service and town, reviews that name the job, and a website that turns a visit into a call or an inspection request."),
  ("What do roofing SEO services include?", "A free check, then fixes to your Google Business Profile, service and town pages, reviews, matching listings and the website. The winter Google profile check is the quick first part of that work."),
  ("Will this get my roofing company to the top of Google Maps?", "No one can promise a ranking, and Google says so too. The check and fixes cover the things Google and homeowners look at first, so your profile is complete, correct and ready for winter and storm searches."),
  ("Do you need my Google password?", "No. You add us as a manager on your Google Business Profile, and you can remove us any time."),
  ("What does the free check cost?", "Nothing. Ask for the free check and we tell you what to fix first on your roofing company's Google profile, before the winter storm calls start."),
 ],
})

# Exact-anchor links to the new roofer tune-up page from the roofing pages (insight-BS-20261126-1, step 3).
_RT = '<p>Before winter storms: see our <a href="/guides/holiday-google-tune-up-for-roofers">winter Google profile check for roofing companies</a>, which starts free.</p>'
_rf["top"] = _rf.get("top", "") + _RT
_rk["top"] = _rk.get("top", "") + _RT
for _s in ("guides/winter-roofing-leads", "guides/roofing-leads-after-a-storm"):
    _g = _g23(_s)
    _g["top"] = _g.get("top", "") + _RT

# Striking-distance FAQ upgrades (notes/opt-cloud-business-santa-daily-20261122), Search Console 28 days to 23 Nov:
# "small business cyber monday deals" 14.0 and "cyber monday business deals" 9.0 on the Cyber Monday guide;
# "roofing website maintenance services" 26.8 on /seo-for-roofers; "geo for roofing companies" 29.8 on the roofing keywords guide.
_cmg = _g23("guides/cyber-monday-small-business")
_cmg["faq"] = list(_cmg["faq"]) + [
 ["What are good Cyber Monday deals for a small business?", "Deals that are simple and easy to claim online: a gift card bonus (for example a $10 bonus card with every $50 gift card), a holiday bundle, free local delivery or pickup, or a prepaid service package at a holiday price. Give it a clear end date, post it on your Google Business Profile and put it at the top of your website."],
]
_rf["faq"] = list(_rf["faq"]) + [
 ("Do you offer roofing website maintenance services?", "We look after the search side of a roofing website: page speed on phones, titles and headings, service and town pages, broken links, the call button and estimate form, and fixes to what Search Console reports. Hosting stays with your current provider, and you approve every change first."),
]
_rk["faq"] = list(_rk["faq"]) + [
 ("What is GEO for roofing companies?", "GEO, or generative engine optimization, means making your roofing company easy for AI answers like ChatGPT, Google AI Overviews and Perplexity to name. It uses the same keywords as SEO, plus clear facts about your services, towns, reviews and licenses in the places those tools read."),
]

# 27 Nov 2026 (Business Santa daily, cloud): insight-BS-20261127-3. Google began rolling out Ask Maps features in the US
# on 16 Nov 2026 that look for open appointments at beauty, pet care, auto and home repair businesses and can phone
# local businesses for the user (PPC Land, 16 Nov 2026; Search Engine Journal; checked 27 Nov 2026).
ASK_MAPS = ("https://ppc.land/google-maps-ai-now-calls-us-salons-groomers-and-garages-to-find-open-slots/", "PPC Land: Google Maps AI now calls US salons, groomers and garages to find open slots (November 16, 2026)")
_AM_H = 'Google Maps may call you now <span class="ac" id="ask-maps">(Nov 2026)</span>'
def _am_body(one, svc):
    return ("<p>On November 16, 2026, Google began rolling out new Ask Maps features in the US that look for open appointments at beauty, pet care, auto and home repair businesses, "
            "and can phone local businesses for the person asking. Google has not said how a business can opt out. "
            f"If Google's assistant calls your {one}, three things decide whether you get the booking:</p>"
            '<ol class="steps"><li><b>Answer the phone in business hours.</b>A call that rings out looks the same as a closed business, to a customer and to an assistant.</li>'
            "<li><b>Keep your hours and booking link right on Google.</b>Holiday hours included, so what Maps says matches what you say on the phone.</li>"
            f"<li><b>List your services in plain words.</b>{svc}, with a price or a \"from\" price where you can, so it is clear you do what was asked for.</li></ol>"
            f'<p class="src">Source: <a href="{ASK_MAPS[0]}" rel="noopener">{ASK_MAPS[1]}</a>. Checked November 27, 2026. No one can promise a booking from these calls; these checks only make sure you are not skipped.</p>')
SALON_EXTRA.insert(0, (_AM_H, _am_body("salon", "\"Gel manicure\", \"balayage\", \"men's fade\" and \"deep tissue massage\"")))
_gbs = _g23("guides/google-business-profile-for-salons")
_gbs["date"] = "2026-11-27"
_gbs["pre"] = list(_gbs.get("pre", [])) + [(_AM_H, _am_body("salon", "\"Gel manicure\", \"balayage\", \"men's fade\" and \"deep tissue massage\""))]
_gbs["src"] = tuple(_gbs.get("src", ())) + (ASK_MAPS,)
_AM_LINE = ('<p><b>New in November 2026:</b> Google Maps has started phoning some local businesses, home repair included, to find open slots for customers. '
            '<a href="/guides/google-business-profile-for-salons#ask-maps">See the 3 checks so Google Maps does not skip you</a>.</p>')
for _s in ("seo-for-hvac", "seo-for-plumbers"):
    _i = next(_i for _i in INDUSTRIES if _i["slug"] == _s)
    _i["top"] = _i.get("top", "") + _AM_LINE

# Striking-distance upgrades (notes/opt-cloud-business-santa-daily-20261122), Search Console 28 days to 24 Nov 2026:
# "christmas promotions" 22.0 on the Christmas promotion ideas guide, "small business friday 2026" 6.0 on the Black Friday
# checklist, "dentist fined" 7.0 on the dental reviews and HIPAA guide. Query first in the title, direct answers, FAQs.
_cp = _g23("guides/christmas-promotion-ideas-for-small-business")
_cp["title"] = "Christmas Promotions for Small Business 2026: 12 Ideas | Business Santa"
_cp["desc"] = "Christmas promotions for small business in 2026: 12 dated offers for shops, salons, restaurants and home services, and how to post each one on Google."
_cp["faq"] = list(_cp["faq"]) + [
 ("What Christmas promotions work best for a small local business?", "The ones a shopper can understand in one line and claim today: a gift card bonus, a holiday bundle, a last order or booking date, free pickup or local delivery, and a January thank you offer. Put the end date in the offer, post it on your Google Business Profile and show it at the top of your website on a phone."),
]
_bf = _g23("guides/black-friday-small-business-checklist")
_bf["faq"] = list(_bf["faq"]) + [
 ("Is there a Small Business Friday in 2026?", "There is no official Small Business Friday. Black Friday 2026 is Friday, November 27, and Small Business Saturday, the day for shopping small, is Saturday, November 28, 2026. Many small businesses run one offer across both days; set special hours for each day on your Google Business Profile."),
]
_dh = _g23("guides/dental-reviews-hipaa")
_dh["title"] = "Dentist Fined Over a Review Reply? HIPAA and Dental Reviews | Business Santa"
_dh["desc"] = "Why dentists get fined for review replies under HIPAA, the $23,000 case from 2022, and safe ways to reply to good and bad Google reviews."

# 28 Nov 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 28 days to 25 Nov 2026.
# (1) insight-BS-20261128-1: /seo-for-law-firms is the service page closest to page 1 ("law firm seo services" 52
# impressions at 31.0, "seo services for attorneys" 48.0, "lawyer seo services" 46.9; 7 days to 25 Nov page average 25.4).
# An attorneys section, a cost FAQ that uses only the dated ranges on /guides/local-seo-cost, and links with the
# anchor "law firm SEO services" from the local SEO cost guide and the AI search page.
_lw = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-law-firms")
_lw["top"] = _lw.get("top", "") + (
 '<h2>SEO services for <span class="ac">attorneys and lawyers</span></h2>'
 "<p>Solo attorneys, small partnerships and growing firms need the same three things on Google: a Business Profile with the right primary category for the main practice area, "
 "a clear page for each practice area, and reviews that clients leave in their own words. We do that work for attorneys across the US, remotely, and your firm approves every page before it goes live, "
 "so it stays within your state bar's advertising rules. Lawyer SEO, attorney SEO and law firm SEO are the same work; what changes is the practice area and the city you compete in.</p>")
_LCOST_A = ("It depends on your city, your practice areas and how much needs fixing. For a benchmark, Ahrefs' SEO pricing survey of 439 SEO service providers (published 17 December 2023, updated 15 August 2024) found that providers who offer local SEO charged an average of $1,557 a month for it, "
            "and the most common monthly retainer across all SEO providers was $501 to $1,000. Business Santa's prices are public: a free check, one-time fixes from $120, and monthly local SEO at $299 a month for one office with no contract. "
            "Big city personal injury terms take more work to win than a small town estate planning practice.")
_LCOST_H = (_LCOST_A.replace("For a benchmark, Ahrefs'", 'For a benchmark, <a href="/guides/local-seo-cost">our guide to local SEO cost</a> cites Ahrefs\'')
            .replace("2024) found that providers", "2024), which found that providers"))
_lw["faq"] = [("How much does law firm SEO cost?", _LCOST_A, _LCOST_H) if q.startswith("How much does lawyer SEO cost") else (q, a) for q, a in _lw["faq"]]
_lc = _g23("guides/local-seo-cost")
_lc["top"] = _lc.get("top", "") + ('<p>Pricing SEO for a law firm? Our <a href="/seo-for-law-firms">law firm SEO services</a> use the same public prices, '
                                   "and the survey averages below are a fair benchmark for attorneys too.</p>")
AI_PAGE["faq"] = list(AI_PAGE["faq"]) + [
 ("Can a law firm get named in ChatGPT answers?",
  "Yes, if the firm is described clearly where AI assistants look: legal directories like Avvo, Justia and FindLaw, client reviews, and a website with a plain page for each practice area. Our law firm SEO services cover those places, within your state bar's advertising rules.",
  'Yes, if the firm is described clearly where AI assistants look: legal directories like Avvo, Justia and FindLaw, client reviews, and a website with a plain page for each practice area. Our <a href="/seo-for-law-firms">law firm SEO services</a> cover those places, within your state bar\'s advertising rules.'),
]

# (2) insight-BS-20261128-2, experiment X1 (clicks before impressions): answer-first titles on two guides with impressions
# at positions 2 to 20 and no clicks. Closed profile guide: 20 impressions at 19.5 in 19 to 25 Nov ("google my business
# permanently closed" 2.0, "google my business temporarily closed" 9.0). Wrong pin guide: 6 at 5.5 ("my business address
# on google maps is right but the map pin is wrong" 6.3).
GOOGLE_HOURS = ("https://support.google.com/business/answer/15300403", "Google Business Profile Help: Edit your business hours")
_mc["date"] = "2026-11-28"
_mc["title"] = "Google Business Profile Permanently Closed? How to Fix It | Business Santa"
_mc["desc"] = "Google My Business listing marked permanently or temporarily closed by mistake? Reopen it in 3 steps, when not to, and why holiday closures need Special hours."
_mc["h1"], _mc["h1ac"] = "Google Business Profile marked closed?", "How to reopen it"
_mc["answer"] = ("If your Google Business Profile (still often called Google My Business) is marked permanently closed or temporarily closed and you are open, reopen it: choose Edit profile, then Hours, then Open with main hours, set your days and times and save. "
                 "Google says the profile is then no longer marked closed. Do not reopen it if it was marked permanently closed because you moved or changed your name; add and verify a new profile instead. "
                 "For holidays such as Thanksgiving and Christmas, use Special hours, not Temporarily closed.")
_mc["top"] = _mc.get("top", "") + ('<p class="src"><b>Holiday hours belong in Special hours, not Temporarily closed.</b> Google Business Profile Help says to use Special hours for holidays and for closures of 7 days or less, '
  'and Temporarily closed for closures longer than 7 days, the off season or closing indefinitely. Sources: <a href="https://support.google.com/business/answer/15300196" rel="noopener">Mark your business as closed</a> and '
  '<a href="https://support.google.com/business/answer/15300403" rel="noopener">Edit your business hours</a>, Google Business Profile Help, read November 28, 2026.</p>')
_mc["src"] = tuple(_mc.get("src", ())) + (GOOGLE_HOURS,)
_wl["date"] = "2026-11-28"
_wl["title"] = "Wrong Map Pin on Google Maps? How to Move It | Business Santa"
_wl["desc"] = "Address right but the map pin wrong on Google Maps? Move the marker in your Business Profile in 4 steps, fix a wrong address, and what to avoid."
_wl["h1"], _wl["h1ac"] = "Wrong map pin on Google Maps?", "How to move it"
_wl["answer"] = ("If your business address on Google Maps is right but the map pin is wrong, keep the address and move only the marker: open your Business Profile, choose Edit profile, then Location, choose Adjust and drag the map until the marker sits on your door, then save. "
                 "If the address itself is wrong, fix it first in the same Location screen, with the full official street address and any suite or unit. "
                 "If customers do not come to you, hide the address and set a service area instead. Edits usually show fast, but Google says some reviews take up to 30 days.")

# 29 Nov 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 27 Nov 2026.
# (1) insight-BS-20261129-2: the shipping guide has 15 impressions at 59.2 ("last day to ship for christmas" 4 at 77,
# "when to ship for christmas delivery" 3 at 74). Answer-first title, H1 and first line with the exact search words,
# USPS dates only (UPS and FedEx dates were not read this run). FAQ "What is the last day to ship for Christmas 2026?".
_sd = next(_g for _g in HOLIDAY_GUIDES if _g["slug"] == "guides/christmas-shipping-deadlines-2026")
_sd["date"] = "2026-11-29"
_sd["title"] = "Last Day to Ship for Christmas 2026: USPS Dec 17 to 19 | Business Santa"
_sd["desc"] = "The last day to ship for Christmas 2026 with USPS is December 17, 18 or 19, by service. A dated table, and how a small business sets its last order date."
_sd["h1"], _sd["h1ac"] = "Last day to ship for Christmas 2026:", "USPS December 17 to 19"
_sd["answer"] = ("The last day to ship for Christmas 2026 with USPS is Thursday, December 17 for USPS Ground Advantage and First-Class Mail, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express, "
                 "for delivery before December 25 within the lower 48 states (USPS, September 22, 2026). "
                 "Set your own last order date a day or two before the deadline of the service you use, then show that date on your Google Business Profile, at the top of your website and in every order email, so shoppers know when to buy and you avoid refunds after Christmas.")
_sd["faq"] = [["What is the last day to ship for Christmas 2026?",
               "With USPS, Thursday, December 17 for Ground Advantage and First-Class Mail, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express, for delivery before December 25 within the lower 48 states (USPS release of September 22, 2026). FedEx and UPS publish their own dates; check the carrier you use."],
              ["When should I ship for Christmas delivery?",
               "Ship on or before your carrier's date. If you need a day to pack, set your last order date one working day earlier: Wednesday, December 16 for USPS Ground Advantage. Ship earlier to Alaska, Hawaii and US territories."]] + [f for f in _sd["faq"] if not f[0].startswith("What is the last day to ship for Christmas 2026 with USPS")]

# (2) insight-BS-20261129-2: the Black Friday, Small Business Saturday and Cyber Monday guides rank better (32.0 and 32.9
# for two of them) but lose their reason after 30 Nov, so each gets a short "Next" block to the shipping guide and the
# Christmas promotion ideas guide, with the anchors the insight names.
_NEXT = ('<p class="src"><b>Next: your last order date for Christmas.</b> See the <a href="/guides/christmas-shipping-deadlines-2026">last day to ship for Christmas 2026</a> '
         '(USPS December 17 to 19) and our <a href="/guides/christmas-promotion-ideas-for-small-business">Christmas promotion ideas</a> for December.</p>')
for _s in ("guides/black-friday-small-business-checklist", "guides/small-business-saturday-checklist", "guides/cyber-monday-small-business"):
    _g = _g23(_s)
    _g["top"] = _g.get("top", "") + _NEXT

# (3) 12 Days of Business Santa, Day 2 (2 Dec): offer posts. Google Business Profile Help, "Create and manage posts on
# your Business Profile" (support.google.com/business/answer/7342169, read 29 Nov 2026): the Offers post type needs a
# title and dates, adds a "View offer" button, and can carry a coupon code, link and terms; posts show on Search and Maps.
GOOGLE_POSTS = ("https://support.google.com/business/answer/7342169?hl=en", "Google Business Profile Help: Create and manage posts on your Business Profile")
_gp = _g23("guides/christmas-google-business-profile-posts")
_gp["date"] = "2026-11-29"
_gp["top"] = _gp.get("top", "") + (
 '<h2>How to add a Christmas <span class="ac" id="offer-post">Offer post</span></h2>'
 '<ol class="steps"><li><b>Open your Business Profile.</b>Search your business name on Google while signed in, or go to business.google.com.</li>'
 "<li><b>Choose Posts, then Add post, then Offer.</b>If you do not see Offer, use an Update post with the same details.</li>"
 "<li><b>Add a title, a start date and an end date.</b>These are required. Google adds a View offer button to the post.</li>"
 "<li><b>Add the extras if you have them.</b>A photo, a coupon code, a link to the offer page and short terms are optional.</li>"
 "<li><b>Post it, then check it.</b>Posts show on Search and Maps, and a post can show as pending before it goes live. Do not put a phone number in the post text; Google may reject it.</li></ol>"
 f'<p class="src">Source: <a href="{GOOGLE_POSTS[0]}" rel="noopener">{GOOGLE_POSTS[1]}</a>, read November 29, 2026. This is Day 2 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one Google fix a day, December 1 to 12.</p>')
_gp["faq"] = [("How do I add an offer on my Google Business Profile?", "Open your Business Profile, choose Posts, then Add post, then the post type Offer. Add a title, a start date and an end date, plus a photo, coupon code, link and terms if you have them, then post it. Google adds a View offer button (Google Business Profile Help, read November 29, 2026).")] + list(_gp["faq"])

# 1 Dec 2026 (Business Santa daily, cloud): the 30 Nov run edited these built pages by hand, so a rebuild would have
# reverted them. Ported here word for word from the live HTML (commit 377de02) so the source matches the site again.
_mp = _g23("guides/why-my-business-is-not-on-google-maps")
_mp.update({'date': '2026-11-30',
 'title': 'Why Is My Business Not Showing on Google Maps? 10 Fixes | Business Santa',
 'desc': "Why is my business not showing on Google Maps? Usually it is not verified, was suspended or is too new. A 10 step cause and fix checklist, with Google's rules.",
 'h1': 'Why is my business not showing',
 'h1ac': 'on Google Maps?',
 'answer': 'Your business is usually not showing on Google Maps because its Google Business Profile is not verified, was suspended for a guideline problem, or is too new or too recently edited to '
           'appear yet. Google says only verified businesses can show on Maps and Search, rankings for new businesses can take up to a month and edits up to 3 days, so check those first, then work '
           'down the list below.',
 'top': '<p class="src"><b>One minute check:</b> sign in to the Google Account that manages your profile and search your business name and city on Google Maps, or search &quot;my business&quot; on '
        'Google. If you appear for your name but not for a search like &quot;plumber near me&quot;, the problem is ranking, not visibility, and fixes 4 to 10 apply. Source: <a '
        'href="https://support.google.com/business/answer/145585?hl=en" rel="noopener">Google Business Profile Help: Find your business on Google</a>, read November 30, 2026.</p>',
 'list_h': 'Business not showing on Google Maps: <span class="ac">10 causes and fixes</span>',
 'items': [('The profile is not verified', 'Google says only verified businesses can show their business info on Maps and Search. Fix: sign in at business.google.com and finish verification.'),
           ('The profile is suspended or disabled',
            'Google says a profile that breaks its guidelines becomes disabled or suspended and will not show to other users until you resolve the issue; the owner gets a notice in the account. Fix: '
            'read the notice, fix the cause (often keywords in the name or a virtual office address), then appeal. How to get a suspended profile back.'),
           ('The profile is new or was just edited',
            'Google says rankings for new businesses can take up to a month to appear, and edits can take up to 3 days. Fix: wait out those windows before you change anything else, and do not create '
            'a second profile.'),
           ('You are searching from too far away', 'Google favors businesses close to the person searching. Fix: check results from inside your service area, not from home.'),
           ('The wrong primary category', 'If your category does not match the search, you will not show for it. Fix: choose the most accurate primary category, then add secondary ones.'),
           ('Missing services and details',
            'Empty services, hours and descriptions give Google little to match. Fix: fill in services, hours, Special hours for the holidays and a plain description.'),
           ('Too few reviews', 'Competitors with more recent reviews look more prominent. Fix: ask every happy customer, every time, with your review link.'),
           ('Details that do not match', 'Different names, addresses or phone numbers on different sites confuse Google. Fix: make them identical everywhere.'),
           ('A duplicate listing', 'Two profiles for one business split your signals. Fix: find and remove the duplicate.'),
           ('A weak website', 'Your website supports your profile. Fix: one fast page per main service and city, with the same name, address and phone as the profile.')],
 'items_raw': [('1. The profile is not verified',
                'Google says only verified businesses can show their business info on Maps and Search. <b>Fix:</b> sign in at business.google.com and finish verification.'),
               ('2. The profile is suspended or disabled',
                'Google says a profile that breaks its guidelines becomes disabled or suspended and will not show to other users until you resolve the issue; the owner gets a notice in the account. '
                '<b>Fix:</b> read the notice, fix the cause (often keywords in the name or a virtual office address), then appeal. <a href="/guides/google-business-profile-suspended">How to get a '
                'suspended profile back</a>.'),
               ('3. The profile is new or was just edited',
                'Google says rankings for new businesses can take up to a month to appear, and edits can take up to 3 days. <b>Fix:</b> wait out those windows before you change anything else, and do '
                'not create a second profile.'),
               ('4. You are searching from too far away', 'Google favors businesses close to the person searching. <b>Fix:</b> check results from inside your service area, not from home.'),
               ('5. The wrong primary category',
                'If your category does not match the search, you will not show for it. <b>Fix:</b> choose the most accurate primary category, then add secondary ones.'),
               ('6. Missing services and details',
                'Empty services, hours and descriptions give Google little to match. <b>Fix:</b> fill in services, hours, Special hours for the holidays and a plain description.'),
               ('7. Too few reviews', 'Competitors with more recent reviews look more prominent. <b>Fix:</b> ask every happy customer, every time, with your review link.'),
               ('8. Details that do not match', 'Different names, addresses or phone numbers on different sites confuse Google. <b>Fix:</b> make them identical everywhere.'),
               ('9. A duplicate listing', 'Two profiles for one business split your signals. <b>Fix:</b> <a href="/guides/duplicate-google-business-profile">find and remove the duplicate</a>.'),
               ('10. A weak website', 'Your website supports your profile. <b>Fix:</b> one fast page per main service and city, with the same name, address and phone as the profile.')],
 'also': [('/guides/google-business-profile-verification-problems', 'Google Business Profile verification problems, and how to fix them'),
          ('/guides/google-business-profile-suspended', 'Google Business Profile suspended? How to get it back'),
          ('/guides/duplicate-google-business-profile', 'Two listings for your business? Find and remove the duplicate'),
          ('/guides/wrong-location-on-google-maps', 'Address right but the map pin wrong? Fix your Google Maps pin'),
          ('/guides/google-business-profile-marked-closed', 'Temporarily closed business on Google? How to fix it')],
 'src_html': '<p class="src">Sources: <a href="https://support.google.com/business/answer/145585?hl=en" rel="noopener">Google Business Profile Help: Find your business on Google</a> (verification, '
             'suspension, new profile and edit times; read November 30, 2026) and <a href="https://support.google.com/business/answer/7091" rel="noopener">How to improve your local ranking on '
             'Google</a>.</p>',
 'after_src': '<div class="mid"><p>Want it fixed for January? This fix was Day 3 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>. Start with a free check '
              'and we tell you exactly what is keeping your business off Google Maps.</p><a class="btn" '
              'href="#check">Get my free check</a></div>',
 'faq': [['Why is my business not showing up on Google Maps when I search the name?',
          'Search the exact business name and the city on Google Maps. If it still does not appear, check three things in this order: the profile is verified (Google says only verified businesses '
          'show on Maps and Search), it is not suspended or disabled for a guideline problem, and it is not brand new (Google says new businesses can take up to a month to appear in results).'],
         ['Why is my business not appearing on Google Maps after verification?',
          'Give it time first: Google says edits can take up to 3 days to appear and rankings for new businesses up to a month. If it is still missing after that, look for a suspension or policy '
          "notice in the Google Account that manages the profile, and check that your name, address and category follow Google's guidelines."],
         ["Why does my business show up on my phone but not my customer's?",
          'Results depend on where the person searching is. You may appear near your location but not near theirs. Check from inside your service area.'],
         ['How do I check if my profile is suspended?', 'Sign in at business.google.com. A suspended profile shows a notice at the top of the dashboard.'],
         ['Can I pay Google to show up on Maps?',
          'You can run ads that appear on Maps, but the regular map results cannot be bought. They are earned with a complete profile, reviews and a good website.']]})
_g23("guides/google-business-profile-marked-closed")["also"] = (('/guides/why-my-business-is-not-on-google-maps', 'Open but business not showing on Google Maps? 10 fixes'),
 ('/guides/holiday-hours-on-google', 'Closed only for the holiday? Set special hours instead'),
 ('/guides/google-business-profile-calls-dropped', 'Calls from Google dropped? What to check first'),
 ('/guides/duplicate-google-business-profile', 'Two listings for your business? Find and remove the duplicate'))
_g23("guides/wrong-location-on-google-maps")["also"] = (('/guides/why-my-business-is-not-on-google-maps', 'Business not showing on Google Maps at all? 10 fixes'),
 ('/guides/google-business-profile-verification-problems', 'Asked to verify again after an address change?'),
 ('/guides/duplicate-google-business-profile', 'Old address still showing? Check for a duplicate listing'))
_sd2 = next(_g for _g in HOLIDAY_GUIDES if _g["slug"] == "guides/christmas-shipping-deadlines-2026")
_sd2["date"] = "2026-11-30"
_SD_CHUNK = '<p>Dates from the USPS release of September 22, 2026, for expected delivery before December 25. USPS says Ground Advantage to Alaska, Hawaii and US territories can take 10 days or more, so set an earlier date for those buyers. Ship with FedEx or UPS? See their rules for Christmas 2026 just below.</p>\n<h2 id="ups-fedex">UPS and FedEx <span class="ac">for Christmas 2026</span></h2><div class="tbl"><table><thead><tr><th>Carrier</th><th>What it says for Christmas 2026</th><th>Christmas Eve and Christmas Day</th></tr></thead><tbody><tr><td><b>UPS</b></td><td>No single last day to ship. UPS says it depends on the service, where the package starts, where it goes and when it must arrive, and points to its Calculate Time and Cost tool. UPS 2nd Day Air sent on December 14, 15, 16 or 21 and UPS 3 Day Select sent on December 14 or 15 may need an extra day in transit.</td><td>Thursday, December 24: no UPS Ground pickup; Air pickup only if arranged by Friday, December 18; deliveries run. Friday, December 25: closed.</td></tr><tr><td><b>FedEx</b></td><td>FedEx publishes last ship dates for each service for arrival by Thursday, December 24, 2026, in its 2026 holiday PDF. Its Ground and Home Delivery dates assume a regular pickup or a drop off at a staffed FedEx location, and Ground transit is typically 1 to 5 business days in the lower 48 states.</td><td>Thursday, December 24: modified service and modified Ground pickups. Friday, December 25: closed.</td></tr></tbody></table></div><p>Read on ups.com and fedex.com on November 30, 2026. UPS also says a limited number of UPS Ground packages need extra time in transit from November 16, 2026 to January 8, 2027. Our tip: look up your own route in the carrier tool, then set your UPS or FedEx Ground last order date one working day before that ship date, as with USPS.</p>'
_SD_SRC = '<p class="src">Sources: <a href="https://support.google.com/business/answer/7091" rel="noopener">Google Business Profile Help: How to improve your local ranking on Google</a>; <a href="https://about.usps.com/newsroom/national-releases/2026/0922-usps-recommends-2026-holiday-mailing-shipping-dates.htm" rel="noopener">USPS newsroom: USPS recommends 2026 holiday mailing and shipping dates (September 22, 2026)</a>; <a href="https://www.fedex.com/content/dam/fedex/us-united-states/services/2026_Peak_Last_Day_to_ship.pdf" rel="noopener">FedEx: 2026 last day to ship for arrival by December 24, 2026 (PDF)</a>; <a href="https://www.fedex.com/en-us/holiday/last-days-to-ship.html" rel="noopener">FedEx: holiday schedule and last days to ship</a>; <a href="https://www.ups.com/us/en/support/shipping-support/shipping-services/holiday-shipping-schedule" rel="noopener">UPS holiday schedule</a>; <a href="https://support.google.com/business/answer/7342169?hl=en" rel="noopener">Google Business Profile Help: Create and manage posts</a>; <a href="https://support.google.com/business/answer/6303076" rel="noopener">Google Business Profile Help: How to set special hours</a>.</p>'
def _sdfix(sec):
    h, b = sec
    if "FedEx publishes its own chart" in b:
        i = b.index("<p>Dates from the USPS release"); j = b.index("</p>", i) + 4
        b = b[:i] + _SD_CHUNK + b[j:]
    return (h, b)
for _k in ("pre", "post"):
    if _sd2.get(_k): _sd2[_k] = [_sdfix(x) for x in _sd2[_k]]
_sd2["src_html"] = _SD_SRC
_sd2["faq"] = [['What is the last day to ship for Christmas 2026?',
  'With USPS, Thursday, December 17 for Ground Advantage and First-Class Mail, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express, for delivery before December '
  '25 within the lower 48 states (USPS release of September 22, 2026). FedEx lists a last ship date for each service for arrival by December 24 in its 2026 holiday PDF. UPS gives no single date and '
  'points to its Calculate Time and Cost tool; it has no Ground pickup on December 24 and is closed on December 25 (both read November 30, 2026).'],
 ['What is the last day to ship UPS for Christmas 2026?',
  'UPS does not publish one date. It says the last day depends on the service, the start and end of the trip and the arrival date, and points to its Calculate Time and Cost tool. On Thursday, '
  'December 24 there is no UPS Ground pickup and Air pickup needs to be arranged by Friday, December 18; UPS is closed on December 25 (ups.com, read November 30, 2026).'],
 ['When should I ship for Christmas delivery?',
  "Ship on or before your carrier's date. If you need a day to pack, set your last order date one working day earlier: Wednesday, December 16 for USPS Ground Advantage. Ship earlier to Alaska, "
  'Hawaii and US territories.'],
 ['What last order date should a small business use?',
  "One working day before your carrier's ship-by date if you need a day to pack, or the same day if you ship orders the day they come in. For USPS Ground Advantage that usually means Wednesday, "
  'December 16.'],
 ['How do I show my holiday shipping cutoff on Google?',
  'Add an Update or Offer post on your Google Business Profile with the date and a photo, keep it fresh until the date, then replace it with your pickup or gift card message.'],
 ['Can Business Santa set this up for me?',
  'Yes. Start with our free Google and ChatGPT visibility check: we look at your holiday hours, Christmas posts, photos and what ChatGPT says when people ask for a business like yours, then tell you what to fix first and help you fix it.']]

# 1 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days 23 to 29 Nov 2026.
# (1) insight-scn-scenario-BS-1796044632564-1, experiment BS-E16: /guides/remove-fake-google-reviews had 34 impressions at
# 46.2 on review searches ("google review removal request", "false review on google", "how do you dispute a google
# review"). Title and H1 answer the question, a two sentence answer, a dated "What changed in 2026" box, 3 new FAQs and
# links with the anchor "remove a fake Google review" from the dentist, salon and roofer profile guides and the Maps guide.
# Sources read 1 Dec 2026: Google's Keyword blog (16 Apr 2026) and Search Engine Roundtable (20 Oct 2026).
GOOGLE_PROTECT = ("https://blog.google/products-and-platforms/products/maps/new-ways-were-protecting-businesses-on-maps/", "Google Keyword blog: New ways we're protecting businesses on Maps (April 16, 2026)")
SER_APPEALS = ("https://www.seroundtable.com/google-business-profiles-review-appeals-delays-42331.html", "Search Engine Roundtable: Google Business Profiles review appeals are delayed again (October 20, 2026)")
_TUNE = ('<div class="mid"><p>Want help in January? Get a free check of your Google profile and we tell you what to fix first. '
         'This fix was part of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>, December 1 to 12.</p><a class="btn" href="#check">Get my free check</a></div>')
_fr = _g23("guides/remove-fake-google-reviews")
_fr["date"] = "2026-12-01"
_fr["title"] = "How to Remove a Fake Google Review in 2026 | Business Santa"
_fr["desc"] = "Remove a fake Google review in 2026: report it in the Reviews Management Tool under the policy it breaks, appeal once if Google says no, and reply calmly."
_fr["h1"], _fr["h1ac"] = "How to remove a fake Google review (2026):", "report, appeal once, reply"
_fr["answer"] = ("To remove a fake Google review, report it in Google's Reviews Management Tool and pick the exact policy it breaks, such as fake engagement, off topic or harassment, then check its status after a few days. "
                 "If Google finds no violation, appeal once, and reply calmly in public while you wait. Only Google can remove a review, and a real but unfair review stays up, so outweigh it with fresh reviews from real customers.")
_fr["top"] = _fr.get("top", "") + (
 '<div class="note"><p><b>What changed in 2026</b></p><ul>'
 '<li><b>Review extortion is easier to catch.</b> Google says its systems now better detect scam patterns such as demands for payment to remove fake one-star reviews, and owners can report these scams on a separate form.</li>'
 '<li><b>A sudden flood of fake reviews can be paused.</b> Google says that when it sees a sudden spike in spam reviews it will remove the fake content, pause new reviews on the profile, alert the owner and show a notice on the profile.</li>'
 '<li><b>Appeals can take longer.</b> Search Engine Roundtable reported on October 20, 2026 that Google posted &quot;Due to high volume of review related appeals, processing times are currently extended&quot;, with no timeframe, and asked owners not to file duplicate appeals.</li></ul>'
 f'<p class="src">Sources: <a href="{GOOGLE_PROTECT[0]}" rel="noopener">{GOOGLE_PROTECT[1]}</a>; <a href="{SER_APPEALS[0]}" rel="noopener">{SER_APPEALS[1]}</a>. Read December 1, 2026. No one can promise a removal; Google decides.</p></div>')
_fr["src"] = tuple(_fr.get("src", ())) + (GOOGLE_PROTECT, SER_APPEALS)
_fr["after_src"] = _TUNE
_fr["faq"] = [
 ("How do I dispute a Google review?", "Report it in Google's Reviews Management Tool (or with Report review on Google Maps) and choose the policy it breaks. If the status later says no policy violation, use Appeal eligible reviews in the same tool. Each review can be appealed once, so say clearly which policy it breaks and keep your evidence."),
 ("What happens when you report a fake review on Google?", "Google checks the review against its content policies. In the Reviews Management Tool the status shows Decision pending until it is checked, then either the review is removed, or Report reviewed, no policy violation, which you can appeal once. Google says checking usually takes several days, and appeals have taken longer during busy periods in 2026."),
 ("Will Google remove fake reviews?", "Google removes reviews that break its policies, such as fake engagement, reviews from people who were never customers, harassment and off topic posts. A harsh but honest review stays up. In 2026 Google also said it pauses new reviews on a profile under a sudden spam attack and alerts the owner."),
] + list(_fr["faq"])
_FR_LINK = ("/guides/remove-fake-google-reviews", "Fake 1-star review? How to remove a fake Google review")
for _s in ("guides/google-business-profile-for-dentists", "guides/google-business-profile-for-salons", "guides/google-business-profile-for-roofers", "guides/why-my-business-is-not-on-google-maps"):
    _g = _g23(_s)
    if not any(a[0] == _FR_LINK[0] for a in _g.get("also", ())):
        _g["also"] = tuple(_g.get("also", ())) + (_FR_LINK,)

# (2) council W49 point 2, experiment C1: an answer-first guide on Google's Ask Maps appointment finding and calls
# (US, from 16 Nov 2026; PPC Land read 1 Dec 2026), Day 4 of the 12 Days. Google has not said which profile fields the
# calls use or how to opt out, so the guide says only that and gives owner checks, not promises.
GUIDES.append({
 "slug": "guides/google-ask-maps-calling-your-business", "date": "2026-12-01", "nav": "Google Maps calling your business",
 "src": (ASK_MAPS, GOOGLE_SPECIAL),
 "title": "Is Google Maps Calling Your Business? Ask Maps, 2026 | Business Santa",
 "desc": "Since November 16, 2026, Google's Ask Maps can find open slots and call US beauty, pet care, auto and home repair businesses. What it does and 5 checks.",
 "also": (("/guides/holiday-hours-on-google", "Set holiday hours on Google the right way"), ("/guides/google-business-profile-for-salons#ask-maps", "Salons: 3 checks so Google Maps does not skip you"),
          ("/guides/why-my-business-is-not-on-google-maps", "Business not showing on Google Maps? 10 fixes"), ("/12-days-of-business-santa", "12 Days of Business Santa: one Google fix a day")),
 "h1": "Is Google Maps calling your business?", "h1ac": "What Ask Maps does, and 5 checks",
 "answer": ("Yes, it may be. Since November 16, 2026, Google's Ask Maps in the US can look for open appointment slots at nearby beauty, pet care, auto and home repair businesses and phone local businesses for the person asking, who then decides what to book. "
            "Google has not said how a business can opt out, so the safe move is to be ready: answer the phone in business hours, keep your hours, holiday hours and booking link right on your Business Profile, and list your services in plain words."),
 "list_h": '5 checks so Ask Maps <span class="ac">does not skip you</span>',
 "items": [
  ("Answer every call in business hours", "A call that rings out looks like a closed business, to a customer and to an assistant. Forward calls to a phone someone carries, or set a clear voicemail with your next open times."),
  ("Keep your hours and holiday hours right", "Ask Maps looks for open slots, so your hours on Google must match the hours you really work. Set Christmas Eve, Christmas Day and New Year's Day as Special hours on your Business Profile."),
  ("Make your booking link work on a phone", "If you take bookings online, open the booking link on your Business Profile from your own phone and book a test slot. A broken or slow booking page loses the customer at the last step."),
  ("List your services in plain words, with prices", "Name each service the way customers say it, such as gel manicure, dog grooming, brake repair or water heater repair, with a price or a from price where you can, so it is clear you do what was asked."),
  ("Treat an automated call like a customer", "Give the open times and the price clearly, and never share another customer's details. If the call offers a way to stop future calls and you do not want them, use it."),
 ],
 "after_src": _TUNE,
 "faq": [
  ("Is Google Maps calling businesses now?", "Yes. PPC Land reported that from November 16, 2026, Ask Maps in the US can find beauty, pet care, auto and home repair appointments online and call local businesses for the person asking, on Android and iOS, with more regions coming later."),
  ("Can I stop Google Maps from calling my business?", "Google has not said how a business can opt out of Ask Maps calls (PPC Land, November 16, 2026). Check your Business Profile settings for call options, and treat each call as a possible customer until Google says more."),
  ("Does Ask Maps book the appointment for the customer?", "Google's example is a request like \"Find me a 4 p.m. nail appointment near me\". Ask Maps shows open slots across nearby businesses, and the person decides what to book."),
  ("Which Business Profile details does Ask Maps use?", "Google has not listed them. Hours, attributes and photos all sit in your Business Profile, so keep them current, along with your services, prices and booking link."),
 ],
})

# (3) 12 Days page: Dec 4 (Ask Maps) and Dec 5 (fake 1-star review) fixes are added in build_pages.py.
_fr["list_h"] = 'Remove a fake Google review <span class="ac">in 10 steps</span>'
_AMG = ("/guides/google-ask-maps-calling-your-business", "Is Google Maps calling your business? Ask Maps, 5 checks")
for _s in ("guides/google-business-profile-for-salons", "guides/holiday-hours-on-google"):
    _g = _g23(_s)
    if not any(a[0] == _AMG[0] for a in _g.get("also", ())):
        _g["also"] = tuple(_g.get("also", ())) + (_AMG,)

# 1 Dec 2026 (claude-chat, from Manav's plumber AI search draft): new plumbing cluster guide on getting named in ChatGPT and AI search.
# Facts checked 1 Dec 2026: OpenAI bots page (OAI-SearchBot controls ChatGPT search inclusion), Perplexity bots page (PerplexityBot),
# Google "AI features and your website" (no extra requirements or special schema for AI Overviews, last updated 10 Dec 2025).
PLUMB_GUIDES.append({
 "slug": "guides/how-plumbers-get-named-in-chatgpt", "parent": "seo-for-plumbers", "date": "2026-12-01", "nav": "Plumbers on ChatGPT and AI search",
 "title": "How Plumbers Get Named in ChatGPT and AI Search | Business Santa",
 "desc": "How plumbing companies get named when homeowners ask ChatGPT, Google AI Overviews or Perplexity for a plumber: what they read, and 7 steps to take first.",
 "h1": "How plumbers get named in ChatGPT", "h1ac": "and other AI search",
 "answer": ("A plumbing company gets named in ChatGPT, Google AI Overviews and Perplexity when those tools can read clear, matching facts about it across the web: "
            "its own website, its Google, Bing and Apple Maps listings, Yelp and trade directories, reviews and local articles. "
            "The plumbers who get named say plainly which jobs they do, which towns they cover and when they answer, say it the same way everywhere, "
            "let the AI search crawlers read their site, and have reviews that describe real jobs. No one can guarantee a recommendation, because answers change with every question."),
 "list_h": '7 steps that get a plumber <span class="ac">named first</span>',
 "items": [
  ("Keep your details the same everywhere", "Name, address, phone, service area, hours and emergency hours should read the same on your website, Google, Bing Places, Apple Business Connect, Yelp and the trade directories. Conflicting details make AI tools less sure about you."),
  ("Let the AI search crawlers in", "Check your robots.txt allows Googlebot, Bingbot, OAI-SearchBot and PerplexityBot. OpenAI says sites that block OAI-SearchBot are not shown in ChatGPT search answers."),
  ("Give each core job its own page", "Drain cleaning, water heater repair, leak detection, sewer line work and burst pipes, each on its own plain-English page that says who you serve, how fast you arrive and what the first visit involves."),
  ("Put emergency facts where they can be read", "Response times, after-hours availability and the towns you cover, written as text on your site and listings. A homeowner asking for an emergency plumber wants speed, and so does the answer."),
  ("Get winter and holiday pages ready early", "Frozen pipe and no hot water pages should be live before the first hard freeze, and holiday hours set on Google and your site before Christmas Eve, when emergency calls come in and wrong hours bring angry reviews."),
  ("Earn reviews that describe the job", "\"Found our slab leak and fixed it the same afternoon\" gives an AI tool far more to say than five stars alone. Ask right after the job, reply to every review, and mention the service and town naturally."),
  ("Get mentioned in local sources", "Local news, best-of lists, neighborhood guides and community pages that name your company give AI tools another trusted source to point to."),
 ],
 "post": (("How to check <span class=\"ac\">whether ChatGPT names you</span>",
           "<p>Ask ChatGPT, Google, Gemini and Perplexity the same questions your customers ask, such as \"who can fix a leaking water heater near [your town] tonight\", and note whether your company appears and what is said about it. "
           "Use the same questions every month so the results can be compared fairly. Google says there are no extra requirements and no special markup needed to appear in its AI Overviews: a page only has to be indexed and able to show in Search. "
           "Structured data still helps machines read your services and service area, as long as it matches what the page shows.</p>"),),
 "src": (("https://developers.openai.com/api/docs/bots", "OpenAI: Overview of OpenAI crawlers"),
         ("https://docs.perplexity.ai/guides/bots", "Perplexity: Perplexity crawlers"),
         ("https://developers.google.com/search/docs/appearance/ai-features", "Google Search Central: AI features and your website")),
 "also": (("/seo-for-plumbers", "SEO for plumbers: what we do for plumbing companies"),
          ("/guides/emergency-plumber-seo", "Emergency plumber SEO: get the 24 hour calls first"),
          ("/ai-search-optimization", "AI search optimization for small businesses")),
 "faq": [
  ("What is GEO for plumbers?", "GEO, or generative engine optimization, is the work of making AI tools like ChatGPT, Google AI Overviews and Perplexity find, describe and recommend your plumbing company correctly. For a plumber it mostly means clear job and town pages, matching listings, open crawler access and reviews that describe real jobs."),
  ("Is GEO different from regular SEO?", "They overlap heavily. GEO puts extra weight on plain answers, the same facts everywhere and mentions in the sources AI tools rely on, while the basics, a fast readable website and a strong Google Business Profile, serve both."),
  ("Can anyone guarantee ChatGPT will recommend my plumbing company?", "No, and be careful with anyone who promises it. AI answers change with the wording of each question and the sources the tool finds that day."),
  ("Do I still need Google Maps work if I want AI answers?", "Yes. AI tools lean on the same listings and reviews that power your Google Maps presence, so each effort supports the other."),
  ("How often should I check what AI says about my plumbing company?", "Once a month works well, with the same set of questions each time. Our free check includes what ChatGPT says about your business today."),
  ("How much does Business Santa charge for this?", "The free check costs nothing and covers AI search. One-time fixes start at $120 for on-page work and $160 for technical work, and monthly local SEO for one location is $299 a month with no contract. You keep your website and Google accounts in your name and get a short update on WhatsApp every week."),
 ],
})
_PAI = ("/guides/how-plumbers-get-named-in-chatgpt", "How plumbers get named in ChatGPT and AI search")
_also23("guides/emergency-plumber-seo", _PAI)
_more23("seo-for-plumbers", _PAI)

# ---------- Blog (added 1 Dec 2026, Manav's yes): short posts on narrow or timely questions no guide targets. ----------
# Rule before every post: check the question against the guides; a post that repeats a guide is re-aimed or merged.
# Each post links to one matching guide ("guide"), and that guide links back (added below).
BLOG = [
 {
  "slug": "blog/how-google-picks-the-maps-top-3", "date": "2026-12-01", "nav": "How Google picks the Maps top 3",
  "title": "How Google Picks the Maps Top 3: Relevance, Distance and Prominence | Business Santa",
  "desc": "Google ranks Maps results on relevance, distance and prominence. What each one means for your business, what you can change, and how long rankings take to move.",
  "h1": "How Google picks the Maps top 3:", "h1ac": "relevance, distance and prominence",
  "answer": ("Google picks the businesses in the Maps top 3 using three things: relevance, which is how well your Business Profile matches the search; distance, which is how far you are from the person searching; "
             "and prominence, which is how well known and trusted your business is, including your reviews and the sites that link to you. You cannot move closer to every customer, "
             "so the work that changes rankings is relevance and prominence. Google says there is no way to request or pay for a better local ranking."),
  "items": [("Relevance", "How well your profile matches the search"), ("Distance", "How far you are from the person searching"), ("Prominence", "How well known and trusted you are")],
  "secs": [
   ("Relevance: <span class=\"ac\">does your profile match the search?</span>",
    "<p>Google describes relevance as how well a Business Profile matches what someone is searching for. It reads your primary category, the services you list, your description and attributes, and the pages on your website.</p>"
    "<p>A plumber whose profile says only \"Plumber\", with no water heater service listed and no page about it on the website, gives Google little reason to show that plumber for \"water heater repair\". "
    "Pick the most specific primary category that fits, list every service in the words customers use, and give each main service its own page that names the town.</p>"),
   ("Distance: <span class=\"ac\">the one you cannot change</span>",
    "<p>Distance is how far each business is from the person searching. If the searcher does not share a location, Google uses what it knows about where they are. That is why the map changes from street to street, "
    "and why checking from your own office makes you look stronger than you are to customers across town.</p>"
    "<p>Check from where your customers are, or search with the town name included. Never list an address you do not really work from to look closer: it breaks Google's rules and can get the profile suspended.</p>"),
   ("Prominence: <span class=\"ac\">how well known you are</span>",
    "<p>Prominence is how well known your business is, online and off. Google says it looks at how many reviews you have and how many sites link to your business, and that positive reviews and helpful replies help you stand out.</p>"
    "<p>In practice that means a steady flow of recent reviews, a calm reply to every one, the same name, address and phone on every listing, and links from real local sources such as your chamber of commerce, a local news story or a sponsorship page.</p>"),
   ("What to change first, <span class=\"ac\">in order</span>",
    "<ol class=\"steps\"><li><b>Primary category</b>Compare yours with the top 3 for your main search and pick the most specific one that is true.</li>"
    "<li><b>Services and description</b>Every service you sell, named the way customers say it.</li>"
    "<li><b>Hours and special hours</b>Regular hours current, and special hours set for every holiday.</li>"
    "<li><b>Photos</b>Real photos of your work, your team and your storefront, added by you, not only by customers.</li>"
    "<li><b>Reviews</b>Ask every happy customer with a direct link, and reply to every review.</li>"
    "<li><b>Website pages</b>One clear page per main service and town, with your phone number at the top.</li></ol>"),
   ("How long to wait, <span class=\"ac\">and how to measure</span>",
    "<p>Profile and listing fixes can help within a few weeks. Competitive searches usually take three to six months to move. Before you change anything, write down the calls, direction requests and website clicks "
    "from the Performance screen of your Business Profile, then compare the same numbers every month. That shows what is working without relying on anyone's word, including ours.</p>"),
  ],
  "guide": ("/guides/why-my-business-is-not-on-google-maps", "Not showing on Google Maps at all? Read the full guide: 10 causes and fixes"),
  "src": (),
  "faq": [
   ("Can I pay Google to rank higher in Maps?", "No. Google says there is no way to request or pay for a better local ranking. Ads can appear above the map results, but the map ranking itself is not for sale."),
   ("Why do I rank in the top 3 at my office but not across town?", "Distance. Google favors businesses close to the person searching, so your ranking changes with where the search happens. Check from where your customers are."),
   ("Does adding keywords to my business name help?", "Do not do it. Google's guidelines say your name on Google should match your real-world name, and adding extra words can get the profile suspended."),
   ("How many reviews do I need to reach the top 3?", "There is no fixed number. Compare your count, rating and how recent your reviews are with the businesses in the top 3 for your main search, and aim to beat them steadily."),
  ],
 },
 {
  "slug": "blog/restaurant-menu-on-google", "date": "2026-12-01", "nav": "Restaurant menu on Google",
  "title": "Restaurant Menu on Google: Why a Photo of Your Menu Loses Tables | Business Santa",
  "desc": "An old or blurry menu photo on Google sends diners elsewhere. How to add a real menu with Google's menu editor, keep prices current and publish it on your site.",
  "h1": "Restaurant menu on Google:", "h1ac": "why a photo of your menu loses tables",
  "answer": ("Many diners check the menu before they choose where to eat. If the only menu on your Google profile is an old or blurry photo, often one a customer took months ago, guests cannot read the prices "
             "or find the dish they want, and they move on to a place that shows a clear menu. Google's menu editor lets food and drink businesses list sections, dishes, descriptions and prices on the profile, "
             "and the same menu as text on your website gives guests, Google and AI tools one clear, current version."),
  "items": [("Use Google's menu editor", "Sections, dishes and prices on your profile"), ("Put the menu on your site as text", "Not only a photo or PDF"), ("Keep it current", "Prices, specials and holiday menus")],
  "secs": [
   ("What goes wrong <span class=\"ac\">with a photo menu</span>",
    "<p>Both owners and customers can add menu photos to a restaurant's profile. That means the first menu a guest sees may be a customer's photo from last spring, with old prices, dishes you no longer serve, glare from the table lamp, and type too small to read on a phone. "
    "A guest deciding between two places in a parked car will not zoom and squint for long.</p>"),
   ("Add a real menu <span class=\"ac\">with Google's menu editor</span>",
    "<ol class=\"steps\"><li><b>Open your Business Profile</b>Search your restaurant's name on Google while signed in and choose Edit menu.</li>"
    "<li><b>Add sections</b>Starters, mains, desserts, drinks, or however your menu is laid out.</li>"
    "<li><b>Add each dish</b>Name, short description and price, written the way guests order it.</li>"
    "<li><b>Or start from a photo</b>Google can turn a clear photo of a one-page menu into menu items for you to check. Google says blurry or low-contrast photos may not work well.</li>"
    "<li><b>Review and publish</b>Check every price before you publish, then add photos of real dishes.</li></ol>"
    "<p>The menu editor is for food and drink businesses, such as restaurants, cafes and bars.</p>"),
   ("Publish the same menu <span class=\"ac\">on your website</span>",
    "<p>Put the full menu on a page of your website as real text, with sections and prices, rather than only a PDF or a picture of the printed menu. Text is easy to read on any phone, easy to update, and easy for search engines and AI assistants to read and quote when someone asks where to get a dish nearby. "
    "Add dietary notes such as vegan or gluten free only where they are true, and use that page as the menu link on your Google profile.</p>"),
   ("Keep it fresh <span class=\"ac\">all year</span>",
    "<p>Update the menu the day prices change, add holiday and seasonal menus before the season starts, and give catering its own menu page. When you add photos of dishes, name them, so guests looking at the photos know what they are ordering.</p>"),
   ("Check it <span class=\"ac\">the way a guest does</span>",
    "<p>On your phone, search your restaurant's name plus \"menu\". Can you read the name and price of your three best sellers within ten seconds? If not, the menu is costing you tables, and it is the cheapest fix on this page.</p>"),
  ],
  "guide": ("/guides/google-maps-for-restaurants-and-caterers", "Read the full guide: Google Maps listing tips for restaurants and caterers"),
  "src": (("https://support.google.com/business/answer/9455840", "Google Business Profile Help: About the menu editor"),
          ("https://support.google.com/business/answer/9322475", "Google Business Profile Help: Find and edit popular dishes for restaurants")),
  "faq": [
   ("Can customers add menu photos to my Google profile?", "Yes. Google says both the business and its customers can add menu photos, which is why an old customer photo can be the first menu guests see. Adding your own clear menu gives them a current one."),
   ("Can I delete a customer's old menu photo?", "Usually not directly. You can report a photo that breaks Google's rules, and the best fix is to publish your own menu with the menu editor so the current version is easy to find."),
   ("Is a PDF menu on my website enough?", "It is better than nothing, but a menu page written as text is easier to read on a phone, quicker to update and easier for search engines and AI assistants to read."),
   ("Does a menu help my ranking on Google Maps?", "Google says complete, accurate information can make your business more likely to show in local results. A clear menu is part of that, and it helps the guests who already found you choose you."),
  ],
 },
]
for _p in BLOG:
    _also23(_p["guide"][0].lstrip("/"), ("/" + _p["slug"], "From the blog: " + _p["h1"].rstrip(":") + ", " + _p["h1ac"]))

# 2 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 29 Nov 2026.
# (1) insight-BS-20261202-2: /seo-for-law-firms is on page 1 for "law firm seo services" (6 impressions at 8.3),
# "lawyer seo service" (2 at 8.0), "seo services for attorneys" (3 at 10.0). Title and H1 stay; only the search
# snippet changes. The $149 line drops by itself on any build after 10 Dec 2026, when the offer ends.
import datetime as _dt
if _dt.date.today() <= _dt.date(2026, 12, 10):
    _lw["desc"] = "Law firm SEO for US lawyers and attorneys: Google Maps, practice pages, reviews. One-time $149 holiday Google tune-up until Dec 10. See what we check."
else:
    # 11 Dec 2026: no price anywhere (insight-BS-20261209-2, insight-BS-20261211-3, option A). Only the expired
    # $149 clause is swapped for the free check; the rest of the 2 Dec snippet stays for the 14 Dec reading.
    _lw["desc"] = "Law firm SEO for US lawyers and attorneys: Google Maps, practice pages, reviews. Start with a free Google and ChatGPT visibility check. See what we check."
# (2) Christmas promotion ideas guide is the holiday page closest to page 1: "christmas offers for business" 15.0,
# "christmas discount ideas" 16.0, "christmas promotions" 17.5, "december sales promotion ideas" 26.0.
# A dated December section answers the after-Cyber-Monday question, two FAQs for the discount and December queries,
# and links in with those words from the last-minute and Google post guides.
_cp["desc"] = "Christmas promotions and discount ideas for small business 2026: 12 dated December offers for shops, salons, restaurants and home services, posted on Google."
_cp["pre"] = list(_cp["pre"]) + [
 ("December sales promotion ideas <span class=\"ac\">after Cyber Monday</span>",
  "<p>Cyber Monday is over, but most Christmas shopping is still ahead. Three December windows are left, and each suits a different offer:</p>"
  "<ol class=\"steps\"><li><b>Now to December 13: gift cards and bundles</b>People buy gifts for others. A gift card bonus or a holiday bundle at one price is the easiest offer to post on Google this week.</li>"
  "<li><b>December 14 to 19: the last order and booking dates</b>Say the date a customer must order or book by to get it before Christmas, and match it to your carrier's real cut-off. December 19 is the last Saturday before Christmas.</li>"
  "<li><b>December 20 to 24: pickup, local delivery and last-minute gift cards</b>Christmas Eve pickup, same-day local delivery and digital gift cards for shoppers who left it late. Set special hours on Google for December 24.</li></ol>"
  "<p>Then run one thank you offer from December 26 that brings people back in January. Keep the full list of <a href=\"/guides/last-minute-christmas-marketing\">last-minute Christmas marketing ideas</a> for the final week.</p>"),
]
_cp["faq"] = list(_cp["faq"]) + [
 ["What are good Christmas discount ideas for a small business?",
  "A bonus instead of a cut works best for most small businesses: a $20 bonus card with every $100 gift card, a free add-on with a holiday bundle, or free gift wrapping. You keep your price, the shopper gets something extra, and a bonus card brings them back in January. If you do discount, use one simple percentage with a clear end date, never a fake \"was\" price."],
 ["What December sales promotion ideas work after Cyber Monday?",
  "Gift cards and bundles in the first two weeks of December, a clear last order or booking date from December 14, and pickup, local delivery and digital gift cards from December 20 to Christmas Eve. Post each one on your Google Business Profile with its dates."],
]
_also23("guides/last-minute-christmas-marketing", ("/guides/christmas-promotion-ideas-for-small-business", "December sales promotion ideas and Christmas discount ideas"))
_also23("guides/christmas-google-business-profile-posts", ("/guides/christmas-promotion-ideas-for-small-business", "Christmas promotions and discount ideas to post"))

# 3 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 30 Nov 2026.
# (1) insight-BS-20261203-3: Google's December 2026 core update is announced, not finished. The law firm page keeps its
# title, H1 and URL; only the "how long" answer grows to cover the longer question people ask
# ("seo services for attorneys" 5 impressions at 14.2, "law firm seo services" 2 at 6.5, "lawyer seo service" 2 at 8.0).
_lw["faq"] = [("How long does law firm SEO take to show results?",
               "It comes in stages. Fixes to your Google Business Profile and legal directory listings are the first to show: Google says edits to a Business Profile can take a few days to appear, and a brand new profile can take up to a month to rank. "
               "Practice area pages usually take a few months to settle in Google's results. Competitive practice areas in big cities, like personal injury, can take six months or more, while a narrow practice in a smaller town often moves faster. "
               "Every month you can check calls and searches in your own Google accounts, so you see what is moving before it turns into new clients.")
              if q.startswith("How long does SEO take for a law firm") else f for f in _lw["faq"] for q in [f[0]]]
# (2) insight-BS-20261203-3: /ai-search-optimization gets a dated facts box from BrightLocal's Local AI Visibility Study
# (published 16 Sep 2026, updated 13 Nov 2026, read 3 Dec 2026). Figures exactly as the study states them.
BRIGHTLOCAL_AI = ("https://www.brightlocal.com/research/local-ai-visibility-study/", "BrightLocal, Local AI Visibility Study")
AI_PAGE["top"] = (
 '<section class="facts" aria-label="What AI assistants read about local businesses">'
 '<h2>What AI assistants <span class="ac">read about local businesses</span></h2>'
 "<p>BrightLocal reviewed about 200,000 local searches for about 1,300 business locations on ChatGPT, Google AI Overviews and Google AI Mode. Three findings matter for a US owner:</p>"
 '<ol class="steps"><li><b>AI names fewer businesses than Google Maps</b>Google Maps mentioned a tracked business in 66% of searches. ChatGPT did in 33%, AI Overviews in 38% and AI Mode in 32%.</li>'
 "<li><b>Your own website is the biggest source</b>Business websites made up 42% of all the citations the three AI tools used.</li>"
 "<li><b>Your Google profile comes next, then Yelp</b>Google Business Profile made up 28.5% of citations and Yelp about 9.5%.</li></ol>"
 "<p>The lesson: your own website and your Google Business Profile are most of what AI assistants read about you. Make both complete, clear and matching before you spend on anything else.</p>"
 f'<p class="src">Source: <a href="{BRIGHTLOCAL_AI[0]}" rel="noopener">{BRIGHTLOCAL_AI[1]}</a>, published September 16, 2026, updated November 13, 2026, read December 3, 2026.</p>'
 "</section>")
AI_PAGE["faq"] = list(AI_PAGE["faq"]) + [
 ("How often does ChatGPT recommend local businesses?",
  "Less often than Google Maps shows them. In BrightLocal's Local AI Visibility Study (updated November 13, 2026), ChatGPT mentioned a tracked local business in 33% of searches, against 66% for Google Maps. Business websites were the most cited source, at 42% of citations, followed by Google Business Profile at 28.5%."),
]
# insight-BS-20261210-2 (BS-E33): one dated line under the BrightLocal box on a newer, smaller test. Read in the Semrush
# article itself on 10 Dec 2026 (published 17 Nov 2026), with its caveats; no price.
SEMRUSH_MAP = ("https://www.semrush.com/blog/ai-overviews-are-taking-over-the-map-pack/", "Semrush, AI Overviews are taking over the map pack")
AI_PAGE["top"] = AI_PAGE["top"] + (
 '<p id="ai-answer-vs-map"><b>A newer test, November 2026.</b> In one Semrush test, a local SEO agency owner ran 480 manual Google searches in 12 US markets for 10 services, including roofing contractor, dentist, emergency plumber, HVAC repair and personal injury lawyer. '
 "In the final round, Google's AI Overview replaced the separate map on 79 of 80 searches and named about five businesses instead of the map's three. "
 "It is one person's sample, captured on a single day and published by a company that sells search tracking software, and it counted what showed on screen, not calls. "
 "A check you can do today: search your service as a full question in your city, and see whether the AI answer names you.</p>"
 f'<p class="src">Source: <a href="{SEMRUSH_MAP[0]}" rel="noopener">{SEMRUSH_MAP[1]}</a>, published November 17, 2026, read December 10, 2026.</p>')
# (3) Striking distance: "google ads for heating and cooling repair companies" 8 impressions at 14.5 on /seo-for-hvac
# (7 days to 30 Nov). A short answer-first section on Google's Local Services Ads, from Google's own help pages
# (read 3 Dec 2026), linked to the ads page, plus one FAQ.
LSA_START = ("https://support.google.com/localservices/answer/6224841?hl=en", "Google Local Services Ads Help: Getting started")
LSA_LEADS = ("https://support.google.com/localservices/answer/7195435", "Google Local Services Ads Help: How leads work")
_hv = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-hvac")
_hv["top"] = _hv.get("top", "") + (
 '<h2>Google Ads for <span class="ac">heating and cooling repair companies</span></h2>'
 "<p>For a heating and cooling repair company, the Google ad to look at first is usually a Local Services ad, not a regular search ad. "
 "HVAC (heating or air conditioning) is on Google's list of eligible US business types, the ads show prominently in Google Search results, and you pay for leads, not clicks. "
 "Google counts a lead when you answer a call, call back and speak with the customer, miss a call in business hours and the caller stays on the line for more than 20 seconds, or get a message, voicemail or booking request. "
 'Regular search ads still help for jobs Local Services ads do not cover. We set up and run both for you, with the budget paid straight to Google from your own account: <a href="/google-and-meta-ads">Google Ads management for small businesses</a>.</p>'
 f'<p class="src">Sources: <a href="{LSA_START[0]}" rel="noopener">{LSA_START[1]}</a> and <a href="{LSA_LEADS[0]}" rel="noopener">{LSA_LEADS[1]}</a>, read December 3, 2026.</p>')
_hv["faq"] = list(_hv["faq"]) + [
 ("Should an HVAC company run Google Ads or Local Services Ads?",
  "Start with Local Services Ads if you qualify: HVAC is an eligible category in the US and you pay per lead, such as an answered call or a booking request, not per click. Add regular Google search ads for the jobs and towns they miss, and keep working on your Google Business Profile so the free map results bring calls too.",
  'Start with Local Services Ads if you qualify: HVAC is an eligible category in the US and you pay per lead, such as an answered call or a booking request, not per click. Add regular Google search ads for the jobs and towns they miss, and keep working on your Google Business Profile so the free map results bring calls too. See <a href="/google-and-meta-ads">how we run Google Ads</a>.'),
]
# (4) 12 Days, Day 6 (Dec 6): holiday hours on Apple Maps too. Apple Support "Configure location attributes in Apple
# Business" (read 3 Dec 2026): holiday changes are Temporary hours with a start and end date, they must differ from
# standard hours, and a part-day closure is entered as the open times only. Apple Newsroom, 11 Jan 2023: Business Connect
# is free and place cards show across Apple Maps, Messages, Wallet and Siri.
APPLE_HOURS = ("https://support.apple.com/en-is/guide/business/abcbdc543423/web", "Apple Support: Configure location attributes in Apple Business")
APPLE_NEWS = ("https://apple.com/newsroom/2023/01/introducing-apple-business-connect", "Apple Newsroom: Introducing Apple Business Connect")
_hh = _g23("guides/holiday-hours-on-google")
_hh["pre"] = list(_hh.get("pre", ())) + [
 ("Set the same holiday hours <span class=\"ac\">on Apple Maps</span>",
  "<p>iPhone users see your hours on Apple Maps, so set them there too, in Apple's free Business Connect tool. Apple says your place card reaches Apple users across Apple Maps, Messages, Wallet and Siri.</p>"
  "<ol class=\"steps\"><li><b>Sign in to Apple Business Connect</b>With an account that can manage locations, choose Brands, then Locations, and pick your business.</li>"
  "<li><b>Add Temporary hours</b>Apple calls holiday changes Temporary hours. Set a start date and an end date, for example December 24 to December 26.</li>"
  "<li><b>Enter only the hours you are open</b>Temporary hours must differ from your standard hours, and Apple cannot record a closed stretch inside a day, so for Christmas Eve short hours enter only your open times.</li></ol>"
  f'<p class="src">Sources: <a href="{APPLE_HOURS[0]}" rel="noopener">{APPLE_HOURS[1]}</a>, read December 3, 2026; <a href="{APPLE_NEWS[0]}" rel="noopener">{APPLE_NEWS[1]}</a>, January 11, 2023. '
  'This is Day 6 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one fix a day, December 1 to 12.</p>'),
]
_hh["faq"] = list(_hh["faq"]) + [
 ("How do I set holiday hours on Apple Maps?",
  "In Apple Business Connect, choose your location and add Temporary hours with a start date and an end date. Apple says they must differ from your standard hours, and for a day you close early you enter only the hours you are open."),
]

# 4 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 1 Dec 2026.
# (1) insight-BS-20261204-1, experiment BS-E20: the Christmas promotions guide is the only seasonal money page near
# page 1 ("christmas promotions" 12 to 17.5, "christmas offers for business" 15, "christmas discount ideas" 16,
# "december sales promotion ideas" 26). A 56 word direct answer, a dated December box, the FAQ in the searchers' own
# words and four in-body links. Title kept: it already carries "Christmas Promotions" and "Ideas", the words of the
# queries it ranks for, and a title change at position 12 to 17 in the core update week is the bigger risk.
# Dates read 4 Dec 2026: nationaltoday.com (Free Shipping Day, Monday, December 14, 2026); Wikipedia "Green Monday"
# (comScore: the last Monday at least 10 days before Christmas, which in 2026 is December 14).
FREE_SHIP_DAY = ("https://nationaltoday.com/free-shipping-day/", "National Today: Free Shipping Day, December 14, 2026")
GREEN_MONDAY = ("https://en.wikipedia.org/wiki/Green_Monday", "Wikipedia: Green Monday (comScore definition)")
_cp["date"] = "2026-12-04"
_cp["answer"] = ("Good Christmas promotions for a small business are simple and dated: a gift card bonus, a holiday bundle, a last order or booking date, and Christmas Eve pickup or local delivery. "
                 "Pick two or three, give each a clear end date, and post them on your Google Business Profile and at the top of your website.")
_TUNE_DATE = ('<li><b>Thursday, December 10</b>Last day to book our one-time <a href="/christmas-marketing-for-small-business#offer">$149 Holiday Google tune-up</a>.</li>'
              if _dt.date.today() <= _dt.date(2026, 12, 10) else "")
_cp["top"] = _cp.get("top", "") + (
 '<section class="facts" id="december-dates" aria-label="Dates that matter in December 2026">'
 '<h2>Dates that matter <span class="ac">in December 2026</span></h2>'
 '<ol class="steps">' + _TUNE_DATE +
 '<li><b>Monday, December 14: Free Shipping Day and Green Monday</b>Both fall on the same Monday this year. Shoppers look for free shipping that still arrives by Christmas, so a free shipping or free local delivery offer with a clear order by date fits this day.</li>'
 '<li><b>Thursday, December 17 to Saturday, December 19: USPS ship by dates</b>The last USPS dates for Christmas delivery, by service. See our <a href="/guides/christmas-shipping-deadlines-2026">last day to ship for Christmas 2026</a> guide and set your own last order date a day earlier.</li>'
 '<li><b>Saturday, December 19</b>The last Saturday before Christmas, often the busiest day in a shop. Post your pickup and last-minute gift card offer before it.</li>'
 '<li><b>Thursday, December 24</b>Christmas Eve. Short hours go in Special hours on your Google profile, not Temporarily closed.</li></ol>'
 f'<p class="src">Sources: <a href="{FREE_SHIP_DAY[0]}" rel="noopener">{FREE_SHIP_DAY[1]}</a>; <a href="{GREEN_MONDAY[0]}" rel="noopener">{GREEN_MONDAY[1]}</a>; '
 f'<a href="{USPS_2026[0]}" rel="noopener">{USPS_2026[1]}</a>. Read December 4, 2026.</p></section>')
_cp["src"] = tuple(tuple(x) for x in _cp.get("src", ())) + (FREE_SHIP_DAY, GREEN_MONDAY, USPS_2026)
_cp["faq"] = [
 ["What are good December sales promotion ideas?",
  "Gift cards and holiday bundles in the first two weeks of December, a free shipping or local delivery offer on Monday, December 14 (Free Shipping Day and Green Monday), a clear last order or booking date from December 14, and Christmas Eve pickup and digital gift cards from December 20. Post each one on your Google Business Profile with its dates."]
 if f[0].startswith("What December sales promotion ideas") else
 ["What Christmas discount ideas work for a small shop?", f[1]]
 if f[0].startswith("What are good Christmas discount ideas") else f
 for f in _cp["faq"]]
_cp["faq"].insert(1, ("How do I put a Christmas offer on Google?",
 "Add an Offer post on your Google Business Profile: open the profile, choose Posts, then Add post, then Offer, and give it a title, a start date and an end date. Google adds a View offer button, and offer posts show on Search and Maps. Use the same words and dates at the top of your website.",
 'Add an Offer post on your Google Business Profile: open the profile, choose Posts, then Add post, then Offer, and give it a title, a start date and an end date. Google adds a View offer button, and offer posts show on Search and Maps. '
 'Our <a href="/guides/christmas-google-business-profile-posts#offer-post">step by step Offer post guide</a> is Day 2 of the 12 Days of Business Santa. Use the same words and dates at the top of your website.'))
_CP_LINK = ('<p class="src"><b>Planning your December offers?</b> Pick two or three from our <a href="/guides/christmas-promotion-ideas-for-small-business">Christmas promotion ideas for small businesses</a>, '
            'with December sales and discount ideas dated to each week.</p>')
_sd["date"] = "2026-12-04"
_sd["top"] = _sd.get("top", "") + ('<p class="src"><b>Pair your last order date with an offer.</b> Our <a href="/guides/christmas-promotion-ideas-for-small-business">Christmas promotion ideas and December discount ideas</a> '
                                   'show which offer fits each week, including Free Shipping Day on December 14.</p>')
_hh["top"] = _hh.get("top", "") + ('<p class="src"><b>Hours set? Add a reason to visit.</b> See our <a href="/guides/christmas-promotion-ideas-for-small-business">Christmas promotion ideas for small businesses</a>, '
                                   'from gift card bonuses to Christmas Eve pickup, each posted on Google with its dates.</p>')
HOLIDAY_HUB["top"] = _CP_LINK
_hd = list(HOLIDAY_HUB["dates"]); _i24 = next(i for i, d in enumerate(_hd) if d[0].startswith("Thursday, December 24"))
_hd[_i24:_i24] = [("Monday, December 14", "Free Shipping Day and Green Monday", "Free shipping or local delivery offer with an order by date"),
                  ("Thursday, December 17 to Saturday, December 19", "USPS last ship dates", "Your last order date shown on Google, your website and order emails")]
HOLIDAY_HUB["dates"] = _hd

# (2) insight-BS-20261204-2, BS-E16: the fake review guide shows at 2 to 11 for long owner questions. Search Engine
# Roundtable (Barry Schwartz, November 26, 2026, read 4 Dec 2026): some local pack listings show "No reviews" with no
# stars while the full profile shows the reviews; Google has not commented. Labelled as a report, not a Google statement.
SER_NO_REVIEWS = ("https://seroundtable.com/google-local-pack-no-reviews-bug-42624.html", "Search Engine Roundtable: Google Local Pack No Reviews Bug (November 26, 2026)")
_fr["date"] = "2026-12-04"
_fr["faq"] = [("Why does my business show No reviews in the Google local pack?",
  "It has been reported as a display bug. Search Engine Roundtable reported on November 26, 2026 that some businesses show \"No reviews\", with no stars, in Google's local pack, while the reviews still show when you open the full Business Profile. Google has not commented. Open your profile itself to check your reviews are there, do not delete reviews or ask customers to post them again, and if it lasts, contact Google Business Profile support from your profile.",
  'It has been reported as a display bug. <a href="' + SER_NO_REVIEWS[0] + '" rel="noopener">Search Engine Roundtable reported on November 26, 2026</a> that some businesses show &quot;No reviews&quot;, with no stars, in Google\'s local pack, while the reviews still show when you open the full Business Profile. '
  "Google has not commented, so treat it as a report, not a Google statement. Open your profile itself to check your reviews are there, do not delete reviews or ask customers to post them again, and if it lasts, contact Google Business Profile support from your profile.")] + list(_fr["faq"])
_fr["src"] = tuple(_fr.get("src", ())) + (SER_NO_REVIEWS,)

# (3) 12 Days, Day 7 (Dec 7) and insight-BS-20261204-3: the Glendale roofers one-fix Reel teaches the service area.
# Google Business Profile Help "Manage your service areas for service-area & hybrid businesses" (answer 9157481, read
# 4 Dec 2026): up to 20 service areas by city, postal code or other area; the overall area should stay within about
# 2 hours of driving time from where the business is based; Edit profile, Location, Service area, Edit, Save.
GOOGLE_SAB = ("https://support.google.com/business/answer/9157481?hl=en", "Google Business Profile Help: Manage your service areas for service-area and hybrid businesses")
_rf = _g23("guides/google-business-profile-for-roofers")
_rf["date"] = "2026-12-04"
_rf["top"] = _rf.get("top", "") + (
 '<h2 id="service-area">Set your service area <span class="ac">the way Google allows</span></h2>'
 "<p>Most roofers drive to the customer, so Google Maps decides where to show you partly from the service area on your Business Profile. Google's rules are short:</p>"
 '<ol class="steps"><li><b>Up to 20 service areas</b>Add the cities, ZIP codes or areas you really work in, up to 20.</li>'
 "<li><b>About 2 hours of driving, at most</b>Google says the whole area should stay within about 2 hours of driving time from where your business is based.</li>"
 "<li><b>Where to change it</b>Open your Business Profile, choose Edit profile, then Location, then Edit next to Service area, add the areas and save. If customers do not come to your address, remove the address from the profile.</li></ol>"
 f'<p class="src">Source: <a href="{GOOGLE_SAB[0]}" rel="noopener">{GOOGLE_SAB[1]}</a>, read December 4, 2026. '
 'This is Day 7 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one fix a day, December 1 to 12.</p>')
_rf["src"] = tuple(tuple(x) for x in _rf.get("src", ())) + (GOOGLE_SAB,)
_rf["faq"] = list(_rf["faq"]) + [
 ("How many service areas can a roofer add on Google?",
  "Up to 20, by city, ZIP code or other area. Google says the overall area should stay within about 2 hours of driving time from where the business is based, so list the towns you really serve rather than a whole state."),
]

# 5 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 2 Dec 2026.
# (1) insight-BS-20261205-1, BS-E16: the fake review guide ranks 2 to 11 for owner questions ("report fake reviews on
# google" 2, "false review on google" 6, "how to ask google to remove a review" 7, "how do you dispute a google review" 11).
# Checked first, as the note asked: Search Engine Roundtable (November 24, 2026, read 5 Dec 2026) reports the new single
# appeal form for SUSPENDED profiles (Ben Fisher: "appeal for suspended profiles", "one form now", case ID "in less than
# 30 seconds"); it does not cover reviews. Google Business Profile Help answer 4596773 (read 5 Dec 2026) keeps reviews on
# the one-time appeal inside the Reviews Management Tool, up to 10 reviews. So the review guide gets a searcher FAQ and
# a short line that the new form is not the review route; the single form goes on the suspended profile guide instead.
GOOGLE_REVIEW_APPEAL = ("https://support.google.com/business/answer/4596773#appeal", "Google Business Profile Help: Report inappropriate reviews (appeal a review decision)")
SER_ONE_FORM = ("https://www.seroundtable.com/google-business-profiles-appeals-form-simplified-42593.html", "Search Engine Roundtable: Google Business Profiles Appeals Simplified Into A Single Form (November 24, 2026)")
GOOGLE_APPEALS_HELP = ("https://support.google.com/business/answer/13597551", "Google Business Profile Help: Appeal Business Profile content and profile restrictions")
_fr["date"] = "2026-12-05"
_fr["top"] = _fr.get("top", "") + (
 '<p class="src"><b>Heard Google made appeals one form?</b> That change is for suspended profiles, not reviews. '
 f'<a href="{SER_ONE_FORM[0]}" rel="noopener">Search Engine Roundtable reported on November 24, 2026</a> that the appeal for a suspended Business Profile is now a single form. '
 'A review Google kept is still appealed once inside the Reviews Management Tool, as in step 7 below '
 f'(<a href="{GOOGLE_REVIEW_APPEAL[0]}" rel="noopener">Google Business Profile Help</a>, read December 5, 2026). '
 'Profile suspended instead? See <a href="/guides/google-business-profile-suspended#one-form-appeal">how the new single appeal form works</a>.</p>')
_fr["faq"] = list(_fr["faq"])
_fr["faq"].insert(1, ("How do I appeal a Google review that was not removed?",
 "Open Google's Reviews Management Tool, pick your business, choose to check the status of a review you reported, then select Appeal eligible reviews, pick the review and submit the form. You can appeal each review once and select up to 10 at a time, so name the exact policy it breaks and keep your evidence.",
 "Open Google's Reviews Management Tool, pick your business, choose to check the status of a review you reported, then select Appeal eligible reviews, pick the review and submit the form. "
 f'You can appeal each review once and select up to 10 at a time (<a href="{GOOGLE_REVIEW_APPEAL[0]}" rel="noopener">Google Business Profile Help</a>, read December 5, 2026), so name the exact policy it breaks and keep your evidence.'))
_fr["src"] = tuple(_fr.get("src", ())) + (SER_ONE_FORM,)

_su = _g23("guides/google-business-profile-suspended")
_su["date"] = "2026-12-05"
_su["top"] = _su.get("top", "") + (
 '<h2 id="one-form-appeal">The appeal is <span class="ac">one form now</span></h2>'
 f'<p><a href="{SER_ONE_FORM[0]}" rel="noopener">Search Engine Roundtable reported on November 24, 2026</a> that Google replaced the multi-step appeal for suspended Business Profiles with a single form, '
 'reached from Google Business Profile Help. Ben Fisher of Steady Demand, quoted in that report, said the case ID came back in less than 30 seconds; that is one expert\'s report, not a promise from Google.</p>'
 '<ol class="steps"><li><b>Fix the cause before you send it</b>Appeals can only be submitted once, Google says, so correct the name, address or manager problem first.</li>'
 '<li><b>Have your proof ready</b>A business license or registration, a utility bill, and photos of your sign or branded vehicle, with the name and address exactly as on the profile.</li>'
 '<li><b>Keep the case ID</b>Save the case ID from the confirmation, and do not send a second appeal or make a new profile while you wait.</li></ol>'
 f'<p class="src">Sources: <a href="{SER_ONE_FORM[0]}" rel="noopener">{SER_ONE_FORM[1]}</a>; <a href="{GOOGLE_APPEALS_HELP[0]}" rel="noopener">{GOOGLE_APPEALS_HELP[1]}</a>. Read December 5, 2026. '
 'A fake review instead of a suspension? Reviews use a different route: <a href="/guides/remove-fake-google-reviews">how to remove a fake Google review</a>.</p>')
_su["src"] = tuple(tuple(x) for x in _su.get("src", ())) + (SER_ONE_FORM, GOOGLE_APPEALS_HELP)
_su["faq"] = list(_su["faq"]) + [
 ("Is the Google Business Profile appeal one form now?",
  "Search Engine Roundtable reported on November 24, 2026 that Google replaced the multi-step appeal for suspended profiles with a single form. Fix the cause and gather proof first, because Google says an appeal can only be submitted once."),
]

# (2) 12 Days, Day 8 (Dec 8) and insight-BS-20261205-2: salons and spas choose which booking buttons show.
# Search Engine Roundtable (November 23, 2026, read 5 Dec 2026): Google added self-serve controls so owners choose which
# third-party appointment and reservation links appear; Lisa Landsman: "You now choose which booking links appear on
# Google." Google Business Profile Help answer 7475773 (read 5 Dec 2026): Bookings, Get started, pick the provider; to
# hide one, turn off the switch next to it under Bookings and Confirm; existing bookings stay active.
SER_BOOKING = ("https://seroundtable.com/google-business-profiles-appt-book-dinner-reserve-42605.html", "Search Engine Roundtable: New Google Business Profiles Controls For Appointments and Dinner Reservations (November 23, 2026)")
GOOGLE_BOOKINGS = ("https://support.google.com/business/answer/7475773", "Google Business Profile Help: Set up bookings through a provider")
# 15 Dec 2026 (Business Santa daily, cloud), insight-BS-20261215-1 (BS-E42): the section is rebuilt around Google's
# December announcement. PPC Land (December 7, 2026, read 15 Dec 2026, stored copy of 14 Dec): Google announced on
# 7 Dec in the December edition of its Small Business Bulletin newsletter on LinkedIn that owners can opt out of
# specific booking providers. Google Business Profile Help answer 6218037 'Manage your local business links' (read
# 15 Dec 2026, page as of 14 Dec 2026): Booking (or Edit profile on Google Maps, then Booking), switch off, Confirm;
# switch back on to show it again. The Help page does not show a 'Manage preferences' or 'Featured book button'
# label, so neither is written here. Title, H1 and URL unchanged; the #booking-buttons anchor is kept.
GOOGLE_BIZ_LINKS = ("https://support.google.com/business/answer/6218037?hl=en", "Google Business Profile Help: Manage your local business links")
PPC_BOOKING_OFF = ("https://ppc.land/google-hands-local-businesses-the-off-switch-for-their-booking-partners/", "PPC Land: Google hands local businesses the off switch for their booking partners (December 7, 2026)")
_sl = _g23("guides/google-business-profile-for-salons")
_sl["date"] = "2026-12-15"
_sl["top"] = _sl.get("top", "") + (
 '<h2 id="booking-buttons">How to turn off a booking provider on your Google profile <span class="ac">(new in December 2026)</span></h2>'
 '<p>Why it matters: an old or unwanted booking partner can send a client who taps Book to a calendar you no longer use, so the appointment goes somewhere else instead of to your chair.</p>'
 f'<p>On December 7, 2026, Google said in the December edition of its Small Business Bulletin newsletter on LinkedIn: &quot;You can now manage and opt out of specific reservation and booking providers directly from your Business Profile dashboard.&quot; (<a href="{PPC_BOOKING_OFF[0]}" rel="noopener">reported by PPC Land on December 7, 2026</a>). Google Business Profile Help gives these steps:</p>'
 '<ol class="steps"><li><b>Open Booking</b>Go to your Business Profile and select Booking. On Google Maps, select Edit profile, then Booking.</li>'
 '<li><b>Turn off the partner you do not use</b>Next to the third-party provider you want to hide, turn the switch off and select Confirm.</li>'
 '<li><b>Changed your mind?</b>Turn the same switch back on to show that provider again. Links you added yourself can still be edited or removed directly.</li>'
 '<li><b>Keep the one you really use</b>To add your own booking software, select Get started, pick your provider and select Done. Google says a new provider can take up to a week to show, and existing bookings and reminders stay active when you hide one.</li>'
 '<li><b>Test it like a client</b>Search your salon name on Google, tap Book and make sure it opens the calendar your front desk actually checks.</li></ol>'
 f'<p class="src">Sources: <a href="{GOOGLE_BIZ_LINKS[0]}" rel="noopener">{GOOGLE_BIZ_LINKS[1]}</a>, read December 15, 2026 (page as of December 14, 2026); '
 f'<a href="{GOOGLE_BOOKINGS[0]}" rel="noopener">{GOOGLE_BOOKINGS[1]}</a>, read December 5, 2026; <a href="{PPC_BOOKING_OFF[0]}" rel="noopener">{PPC_BOOKING_OFF[1]}</a>; '
 f'<a href="{SER_BOOKING[0]}" rel="noopener">{SER_BOOKING[1]}</a>.</p>')
_sl["src"] = tuple(tuple(x) for x in _sl.get("src", ())) + (GOOGLE_BOOKINGS, SER_BOOKING, GOOGLE_BIZ_LINKS, PPC_BOOKING_OFF)
_sl["faq"] = list(_sl["faq"]) + [
 ("How do I turn off a booking provider on my Google Business Profile?",
  "Go to your Business Profile and select Booking (on Google Maps, select Edit profile, then Booking). Next to the provider you want to hide, turn the switch off and select Confirm. Turn it back on any time to show that provider again. Google added this owner control in December 2026."),
]

# 6 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 28 days and 7 days to 4 Dec 2026.
# (1) insight-BS-20261206-2, BS-E25: the Christmas promotions guide is our best timely page (12 impressions at 17.7,
# 28 Nov to 4 Dec) and its searches end on Dec 24. The seasonal pages with the most impressions now feed it with one
# contextual link each, in the first half of the page (right under the answer). Cyber Monday (Nov 30) and Black Friday
# (Nov 27) get a dated line that the day has passed, with the Christmas promotions guide as the next step.
# Shipping deadlines guide and the Christmas plan already carry the link in "top" (4 Dec); the 12 Days page link moves
# up to the top half in build_pages.py; the home page gets it in m.tpl.html and home-desktop.html.
_CP_URL = "/guides/christmas-promotion-ideas-for-small-business"
_cmg["date"] = "2026-12-06"
_cmg["top"] = ('<p class="src"><b>Cyber Monday 2026 has passed.</b> It was Monday, November 30, 2026. Next for your shop: '
               f'<a href="{_CP_URL}">Christmas promotion ideas for December</a>, from gift card bonuses to Free Shipping Day on December 14, each dated to its week. '
               'Updated December 6, 2026.</p>') + _cmg.get("top", "")
_bf["date"] = "2026-12-06"
_bf["top"] = ('<p class="src"><b>Black Friday 2026 has passed.</b> It was Friday, November 27, 2026. Next step: pick two or three '
              f'<a href="{_CP_URL}">December sales promotion ideas</a> and post them on your Google profile with their dates. Updated December 6, 2026.</p>') + _bf.get("top", "")
_sbs = _g23("guides/small-business-saturday-checklist")
_sbs["date"] = "2026-12-06"
_sbs["top"] = ('<p class="src"><b>Small Business Saturday was November 28, 2026.</b> Keep the shoppers it brought: our '
               f'<a href="{_CP_URL}">Christmas promotion ideas for December</a> show which offer fits each week up to Christmas Eve. Updated December 6, 2026.</p>') + _sbs.get("top", "")

# (2) 12 Days, Day 9 (Dec 9) and insight-BS-20261206-1: Google wrongly showing an open business as closed.
# The Search Engine Roundtable recap of December 2, 2026 (read 6 Dec 2026) links an Inc article titled "Google
# Incorrectly Said Their Restaurant Was Shutting Down. Here's How the Owners Fought Back." (the Inc page itself could not
# be read from this session, so no detail from it is used). Google Maps Help answer 10552932 (read 6 Dec 2026): anyone
# familiar with a place can suggest "Place closed or not here" or "Operating status changed", and that feedback "helps
# Google Maps decide whether to change a place's operating status"; edits are reviewed. Owner steps stay as already
# sourced on this guide (Google Business Profile Help 15300571 and 3480441).
SER_RECAP_1202 = ("https://www.seroundtable.com/recap-12-02-2026-42659.html", "Search Engine Roundtable: Daily Search Forum Recap, December 2, 2026")
GOOGLE_MAPS_CLOSED = ("https://support.google.com/maps/answer/10552932", "Google Maps Help: Mark a place reopened or closed on Google Maps")
_mc["date"] = "2026-12-06"
_mc["top"] = _mc.get("top", "") + (
 '<h2 id="wrongly-closed">Open, but Google says <span class="ac">closed?</span></h2>'
 '<p>It happens to real businesses in the busiest weeks of the year. The <a href="' + SER_RECAP_1202[0] + '" rel="noopener">Search Engine Roundtable recap of December 2, 2026</a> '
 'links an Inc story titled &quot;Google Incorrectly Said Their Restaurant Was Shutting Down.&quot; One reason it can happen: '
 f'<a href="{GOOGLE_MAPS_CLOSED[0]}" rel="noopener">Google Maps Help</a> says anyone familiar with a place can suggest it is closed, and that feedback helps Google Maps decide whether to change its status. Fix it in this order:</p>'
 '<ol class="steps"><li><b>Search yourself from a phone today</b>Look up your business name on Google and Google Maps. Note the exact words: Temporarily closed, Permanently closed or Closing soon.</li>'
 '<li><b>Reopen it in your own profile</b>Open your Business Profile, choose Edit profile, then Hours, then Open with main hours, set your days and times and save. The list below has every step, including many locations at once.</li>'
 '<li><b>Check the blue text and the inbox</b>Blue text in the profile editor shows what Google changed from other sources. Accept or reject suggested edits in the Google account that manages the profile.</li>'
 '<li><b>Give Google matching proof elsewhere</b>Post an Update on your profile with a fresh photo, and show the same hours on your website, Apple Maps, Yelp and Facebook.</li></ol>'
 f'<p class="src">Sources: <a href="{GOOGLE_MAPS_CLOSED[0]}" rel="noopener">{GOOGLE_MAPS_CLOSED[1]}</a>; <a href="{SER_RECAP_1202[0]}" rel="noopener">{SER_RECAP_1202[1]}</a>. Read December 6, 2026. '
 'This is Day 9 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one fix a day, December 1 to 12.</p>')
_mc["src"] = tuple(tuple(x) for x in _mc.get("src", ())) + (GOOGLE_MAPS_CLOSED,)
_mc["faq"] = list(_mc["faq"]) + [
 ("Why does Google say my business is closed when it is open?",
  "Google can change a profile from other sources. Google Maps Help says anyone familiar with a place can suggest it is closed, and that feedback helps Google Maps decide whether to change its status. Reopen it in your Business Profile under Edit profile, then Hours, and check the profile editor for blue text showing what changed."),
]

# 7 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 7 days to 5 Dec 2026.
# (1) insight-BS-20261207-1, BS-E27: /seo-for-salons-and-spas is the fastest climbing money page (44.9 on 36 impressions
# in 7 days against 73.4 over 28 days; "hair salon seo" at 21.4). Four salon guides link to it with the anchor
# "hair salon SEO" right under their answer (first third of the page); the salon page's first 2 sentences answer
# "hair salon SEO" in plain words and it gets one dated FAQ on Ask Maps calls (PPC Land, November 16, 2026, already
# cited on the Ask Maps guide). Titles and URLs unchanged.
def _find_any(slug):
    return next(_g for _l in (GUIDES, ROOF_GUIDES, DENT_GUIDES, SALON_GUIDES, PLUMB_GUIDES, REST_GUIDES, RETAIL_GUIDES, HOLIDAY_GUIDES) for _g in _l if _g["slug"] == slug)
_HSS = '<a href="/seo-for-salons-and-spas">hair salon SEO</a>'
for _s, _p in (
    ("guides/salon-seo-keywords", f'<p>Keywords are one part of {_HSS}. Your Google profile, booking link, photos of your work and reviews do the rest, and the table below shows where each search belongs.</p>'),
    ("guides/google-business-profile-for-salons", f'<p>Most salon bookings start on Google Maps, so this profile is the heart of {_HSS}. The steps below cover the profile; your website and reviews carry the rest.</p>'),
    ("guides/how-salons-get-found-on-ai-search", f'<p>AI answers lean on the same signals Google uses for salons: listings, reviews and clear service pages. Get the basics of {_HSS} right first, then add the AI steps below.</p>'),
    ("guides/google-ask-maps-calling-your-business", f'<p>Run a hair salon, nail salon or spa? Beauty businesses are among the first that Ask Maps looks for. The same work as {_HSS} (right hours, services in plain words, a working booking link) is what keeps you in its answers.</p>'),
):
    _g = _find_any(_s)
    _g["date"] = "2026-12-07"
    _g["top"] = _p + _g.get("top", "")

_sln = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-salons-and-spas")
_sln["answer"] = ("Hair salon SEO means getting your salon, nail salon, spa or barbershop into the top results on Google, Google Maps and ChatGPT when people nearby search \"hair salon near me\", \"haircut open now\" or \"nail salon walk in\". "
                  "Most bookings start on Google Maps, so the work centers on your Google Business Profile, your booking link, photos of your work and reviews.")
_sln["faq"] = [
 ("How do salons show up when Google Maps calls for appointments?",
  "Since November 16, 2026, Google's Ask Maps in the US can look for open slots at nearby beauty businesses and call them for the person asking (PPC Land, November 16, 2026). Google has not said which profile details it uses, so keep your hours, holiday hours, services with prices and booking link right on your Business Profile, and answer the phone in business hours. Updated December 7, 2026.",
  "Since November 16, 2026, Google's Ask Maps in the US can look for open slots at nearby beauty businesses and call them for the person asking "
  f'(<a href="{ASK_MAPS[0]}" rel="noopener">PPC Land, November 16, 2026</a>). Google has not said which profile details it uses, so keep your hours, holiday hours, services with prices and booking link right on your Business Profile, and answer the phone in business hours. '
  'See the <a href="/guides/google-ask-maps-calling-your-business">5 Ask Maps checks</a>. Updated December 7, 2026.'),
] + list(_sln["faq"])

# (2) insight-BS-20261207-3, BS-E28: owners searching "address right but the map pin is wrong" find the wrong location
# guide at 6.3. Google Business Profile Help answer 2853879 (read 7 Dec 2026): Edit profile, Location, Edit next to
# Business location, Adjust, move the map so the pin is on your location, Done, Save; "Changes to your profile usually
# take about 10 minutes to show up" and "In some cases, it can take up to 30 days." (The page does not say 3 days, so
# the guide uses Google's own words.) Day 10 of the 12 Days (Dec 10). Title and URL unchanged.
GOOGLE_ADDRESS = ("https://support.google.com/business/answer/2853879", "Google Business Profile Help: Manage your business address")
_wl["date"] = "2026-12-07"
_wl["answer"] = ("Address right but the pin is in the wrong place? Keep the address and move only the pin: open your Business Profile, choose Edit profile, then Location, select Edit next to Business location, then Adjust, drag the map until the pin sits on your door, and select Done, then Save. "
                 "Google says profile changes usually show in about 10 minutes, but in some cases can take up to 30 days. "
                 "If the address itself is wrong, fix it first in the same Location screen, with the full official street address and any suite or unit. "
                 "If customers do not come to you, hide the address and set a service area instead.")
_wl["top"] = (
 '<h2 id="wrong-pin">Address is right but <span class="ac">the pin is wrong</span></h2>'
 '<p>Patients, diners and shoppers follow the pin, not the address line. If the pin sits on the wrong block, they get directions to the wrong door. Move it in your own profile:</p>'
 '<ol class="steps"><li><b>Open your profile</b>Go to your Business Profile while signed in to the Google account that manages it.</li>'
 '<li><b>Edit profile, then Location</b>Select Edit profile, then Location. Next to Business location, select Edit.</li>'
 '<li><b>Adjust the pin</b>Select Adjust, then move the map so the pin sits on your front door or entrance.</li>'
 '<li><b>Done, then Save</b>Select Done, then Save. Google says changes usually show in about 10 minutes, and in some cases can take up to 30 days.</li>'
 '<li><b>Check from a phone</b>Search your business on Google Maps from a phone and tap Directions to confirm the route ends at your door.</li></ol>'
 f'<p class="src">Source: <a href="{GOOGLE_ADDRESS[0]}" rel="noopener">{GOOGLE_ADDRESS[1]}</a>, read December 7, 2026. '
 'This is Day 10 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one fix a day, December 1 to 12.</p>') + _wl.get("top", "")
_wl["faq"] = list(_wl["faq"])
if _wl["faq"] and _wl["faq"][0][0].startswith("My address is right but the map pin is wrong"):
    _wl["faq"][0] = ("My address is right but the map pin is wrong. What do I do?",
                     "Keep the address and move only the pin: in your Business Profile choose Edit profile, then Location, select Edit next to Business location, then Adjust, move the map until the pin sits on your door, and select Done, then Save. Google says changes usually show in about 10 minutes, but can take up to 30 days.")

_WPIN = '<a href="/guides/wrong-location-on-google-maps#wrong-pin">address right but the pin in the wrong place</a>'
_mc["top"] = _mc.get("top", "") + f'<p class="src">Open, but customers still end up at the wrong door? If your {_WPIN}, here is how to move it in 4 steps.</p>'
_wm["date"] = "2026-12-07"
_wm["top"] = f'<p class="src">Your business shows on Maps, but with the {_WPIN}? That is a different fix: move the pin in 4 steps.</p>' + _wm.get("top", "")

# 8 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 28 days 9 Nov to 6 Dec 2026, query rows.
# (1) Weekly council experiment C2 (notes/council-202650): before Google's December 2026 core update (preannounced
# 24 Nov, focused on longer and more complex questions), the law firm page and the closed profile guide answer real
# long questions from our own query rows first, dated. Titles, H1s and URLs unchanged (law page frozen to 16 Dec).
# Law rows: "hire a local seo company for my estate planning practice" (35), "where can i find seo services for
# lawyers" (60), "search engine optimization for civil litigation law firms" (96) with "civil litigation seo" and
# "business litigation attorney seo". Closed rows: "operational status of google business profile" (54),
# "google my business permanently closed" (2), "google my business temporarily closed" (9).
_lw["top"] = (
 '<h2 id="long-questions">Questions lawyers ask us, <span class="ac">answered first</span></h2>'
 '<h3>Where can I find SEO services for lawyers?</h3>'
 '<p>From a team that works with law firms and shows its prices and its monthly report before you sign. Business Santa works with small US firms and solo attorneys remotely: '
 'a free check first, one-time fixes from $120, and monthly local SEO at $299 a month for one office, with no contract. Your firm approves every page before it goes live.</p>'
 '<h3>Should I hire a local SEO company for my estate planning practice?</h3>'
 '<p>Yes, if people in your area search for an estate planning attorney and your firm is not in the Google Maps top 3 for that search. Estate planning is a narrower practice area than personal injury, '
 'so a complete Google Business Profile, one clear estate planning page and steady client reviews often move faster, above all in smaller towns. Before you hire, ask which searches they will track in your city.</p>'
 '<h3>How does search engine optimization work for civil litigation law firms?</h3>'
 '<p>A business owner with a dispute searches the problem and the city, such as "business litigation attorney near me". That calls for a page for each kind of case you take (contract disputes, partnership disputes, business torts), '
 'the right primary category on your Google Business Profile, reviews replied to without any case details, and the same firm name, address and phone on Avvo, Justia and FindLaw. No outcome promises, within your state bar\'s advertising rules.</p>'
 '<p class="src">Updated December 8, 2026. These are questions people typed into Google before reaching this page.</p>') + _lw.get("top", "")

_mc["date"] = "2026-12-08"
_mc["top"] = (
 '<h2 id="long-questions">Long questions owners ask <span class="ac">about a closed listing</span></h2>'
 '<h3>How do I check the operational status of my Google Business Profile?</h3>'
 '<p>Search your business name on Google Maps from a phone and read the line under the name: open hours, Temporarily closed or Permanently closed. Then open your Business Profile, choose Edit profile, then Hours, and see which status is selected there.</p>'
 '<h3>How do I fix Google My Business saying permanently closed?</h3>'
 '<p>In your Business Profile choose Edit profile, then Hours, then Open with main hours, set your days and times and save. Check the profile editor for blue text, which shows what Google changed from other sources, and post a fresh Update with a photo.</p>'
 '<h3>When should I mark my business temporarily closed on Google?</h3>'
 '<p>Only for a real closure, such as a renovation. Google Business Profile Help says holidays and closures of 7 days or less belong in Special hours instead, so Christmas Day and New Year\'s Day go in Special hours, not Temporarily closed.</p>'
 '<p class="src">Updated December 8, 2026. These are questions people typed into Google before reaching this page.</p>') + _mc.get("top", "")

# (2) Day 11 of the 12 Days (Dec 11): post your last order date as a Google Update. Google Business Profile Help
# "Create and manage posts" (answer 7342169, read 8 Dec 2026): Posts, then Add post, choose Update, add the post info,
# optional Schedule this post, then Post. USPS dates from its 22 Sep 2026 release (already on the shipping guide).
# Placed on the Christmas promotions guide (council: page work only on climbing pages; its searches end 24 Dec).
_cp["date"] = "2026-12-08"
_cp["pre"] = [
 ("Last day to order for Christmas? <span class=\"ac\">Post it on Google</span>",
  '<p id="last-order-date">Shoppers who find you on Google Maps in mid December ask one thing first: will it arrive by Christmas? Put your last order date where they look. USPS recommends shipping by Thursday, December 17 for Ground Advantage, Friday, December 18 for Priority Mail and Saturday, December 19 for Priority Mail Express, within the lower 48 states. If you need a day to pack, your last order date for Ground Advantage is Wednesday, December 16.</p>'
  '<ol class="steps"><li><b>Open Posts</b>Go to your Business Profile and select Posts, then Add post.</li>'
  '<li><b>Choose Update</b>Pick the Update post type and add a photo of a gift or your shop.</li>'
  '<li><b>Write one date</b>For example: "Order by Wednesday, December 16 for Christmas delivery. Local pickup in store until Christmas Eve." Use your own dates and hours.</li>'
  '<li><b>Post it, then repeat it</b>Select Post. You can turn on Schedule this post to publish a reminder a few days before the date.</li></ol>'
  f'<p class="src">Sources: <a href="{GOOGLE_POSTS[0]}" rel="noopener">{GOOGLE_POSTS[1]}</a>, read December 8, 2026; <a href="{USPS_2026[0]}" rel="noopener">{USPS_2026[1]}</a>. '
  'Every carrier date is in our <a href="/guides/christmas-shipping-deadlines-2026">Christmas shipping deadlines 2026</a> guide. '
  'This is Day 11 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>: one fix a day, December 1 to 12.</p>'),
] + list(_cp["pre"])

# 8 Dec 2026 catch-up run (Business Santa daily, cloud).
# (3) insight-BS-20261208-1: the marked closed guide had 1 to 5 impressions a day at positions 3 to 49 (20 to 25 Nov)
# and 0 from 26 Nov to 6 Dec after the answer-first title pass (commit 422fb53f, 28 Nov). Title and meta description
# go back exactly to the version before that pass (422fb53f^); body, FAQ and links stay. Standing to 31 Dec: no title
# or description rewrite on pages that averaged 20 or better on 3 or more days in the last 28.
_mc["title"] = "Temporarily Closed Business on Google? How to Fix It | Business Santa"
_mc["desc"] = "Temporarily closed business on Google, or marked permanently closed by mistake? How to reopen it, when not to, and why holiday closures need special hours."

# (4) insight-BS-20261208-2: /guides/local-store-pages is the page closest to page 1 with real volume (91 impressions at
# 14.9, 30 Nov to 6 Dec). Body only, title and URL unchanged: first two sentences answer "What is a local store page?",
# one H2 with 5 items checked against Google Business Profile Help 3038177 (read 7 Dec 2026, stored copy) and Google
# Search Central LocalBusiness structured data (read 8 Dec 2026), and a link from /seo-for-retail-stores.
GBP_GUIDELINES = ("https://support.google.com/business/answer/3038177?hl=en", "Google Business Profile Help: Guidelines for representing your business on Google")
GSC_LOCALBIZ = ("https://developers.google.com/search/docs/appearance/structured-data/local-business", "Google Search Central: Local Business (LocalBusiness) structured data")
_lsp = _find_any("guides/local-store-pages")
_lsp["date"] = "2026-12-08"
_lsp["answer"] = ("A local store page is the page on your website for one physical store: its street address, hours, phone, a map and what that store sells. "
                  "If you run more than one location, each store needs its own local store page, linked from that store's Google Business Profile, with details that match the profile exactly. "
                  "It gives Google and shoppers one clear place to confirm the store is real, open and nearby.")
_lsp["top"] = (
 '<h2 id="what-to-show">What should a local store page <span class="ac">show?</span></h2>'
 '<ol class="steps"><li><b>The full street address</b>Exactly as it appears on that store\'s Google profile. Google asks for a precise, accurate address for your real location.</li>'
 '<li><b>Hours, with holiday hours</b>Regular hours plus the special hours for holidays. Google lets you set special hours for particular days on the profile, and LocalBusiness markup can carry seasonal hours with start and end dates.</li>'
 '<li><b>A map to this store</b>An embedded map or a directions button that lands on this store. LocalBusiness markup recommends the store\'s map coordinates, to at least 5 decimal places.</li>'
 '<li><b>Photos of this store</b>The storefront so people recognize it, the inside and your team. Google\'s own LocalBusiness examples include photos of the location.</li>'
 '<li><b>A link to this store\'s Google profile</b>And the profile links back here. Google asks for a website that represents your individual business location, and LocalBusiness markup wants the URL of that specific location.</li></ol>'
 f'<p class="src">Sources: <a href="{GBP_GUIDELINES[0]}" rel="noopener">{GBP_GUIDELINES[1]}</a>, read December 7, 2026; <a href="{GSC_LOCALBIZ[0]}" rel="noopener">{GSC_LOCALBIZ[1]}</a>, read December 8, 2026.</p>') + _lsp.get("top", "")
_lsp["src"] = tuple(tuple(x) for x in _lsp.get("src", ())) + (GBP_GUIDELINES, GSC_LOCALBIZ)
_rt = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-retail-stores")
_rt["top"] = ('<p>More than one shop? Each location needs its own page on your website. See what goes on <a href="/guides/local-store-pages">local store pages</a>: '
              'address, hours with holiday hours, a map, photos and a link to that store\'s Google profile.</p>') + _rt.get("top", "")


# RESTORED 10 Dec 2026: the 9 Dec run (commit b985b39) changed only the built HTML of these 4 pages, so the next build
# would have dropped its work. The same content now lives in the source (texts copied from the 9 Dec built pages).
_lm = _g23("guides/last-minute-christmas-marketing")
_lm["post"] = [('Too late to ship? <span class="ac">Offer pickup on Google</span>', '<p id="pickup">Once the last ship dates pass, a shopper who still needs a gift by December 25 has one question: can I pick it up? USPS recommends shipping by Thursday, December 17 for Ground Advantage within the lower 48 states, so from December 18 pickup is how your gifts still make Christmas. Tell Google you offer it, so the answer shows on your profile before anyone calls.</p><ol class="steps"><li><b>Open your profile</b>Go to your Business Profile and select Edit profile, then More.</li><li><b>Find curbside pickup</b>Look for curbside pickup among the attributes. Some attributes only appear for certain business categories and countries, so if you do not see it, skip to step 4.</li><li><b>Select Yes, then Save</b>Google usually reviews an attribute edit in about 10 minutes, though it can take longer.</li><li><b>Say it in a post too</b>Add an Update post such as "Order online, pick up in store until 4 PM on Christmas Eve", using your own hours, and match your Christmas Eve special hours.</li></ol><p class="src">Sources: <a href="https://support.google.com/business/answer/9049526?hl=en-GB" rel="noopener">Google Business Profile Help: Manage your business attributes</a> (Edit profile, More, Yes or No, Save; review usually about 10 minutes, sometimes up to 30 days); <a href="https://support.google.com/merchants/answer/11363239?hl=en" rel="noopener">Google Merchant Center Help: Curbside pickup</a> (the curbside pickup attribute on your Business Profile); <a href="https://about.usps.com/newsroom/national-releases/2026/0922-usps-recommends-2026-holiday-mailing-shipping-dates.htm" rel="noopener">USPS newsroom: 2026 holiday mailing and shipping dates (September 22, 2026)</a>. Read December 9, 2026. Day 12 of the <a href="/12-days-of-business-santa">12 Days of Business Santa</a>.</p>')] + list(_lm.get("post", ()))
_PICKUP_Q = ("How do I show curbside pickup on Google?", "In your Business Profile, select Edit profile, then More, find curbside pickup, select Yes and Save. If your category does not show it, add an Update post that says pickup is available, with your hours.")
_ci = next((n for n, f in enumerate(_lm["faq"]) if f[0].startswith("Can Business Santa")), len(_lm["faq"]))
_lm["faq"] = list(_lm["faq"])[:_ci] + [_PICKUP_Q] + list(_lm["faq"])[_ci:]
_sd["top"] = '<p>Missed the date? <a href="/guides/last-minute-christmas-marketing#pickup">Offer pickup on Google</a> so last-minute shoppers can still buy from you.</p>' + _sd.get("top", "")
_RK_SVC = '<a href="/seo-for-roofers">roofing SEO services</a>.</p>'
_rk["top"] = _rk["top"].replace(_RK_SVC, _RK_SVC + '<h2 id="long-questions">Two questions roofers <span class="ac">ask us most</span></h2><h3>How many keywords should you target on a roofer&#x27;s website?</h3><p>There is no magic number. Give each job you want calls for its own page, such as roof repair, roof replacement and storm damage repair, and aim each page at one main search plus its close versions and your town&#x27;s name. More pages for real jobs beats more keywords on one page.</p><h3>How do you choose keywords for a roofing company?</h3><p>Start with the searches you already show for: Google Search Console lists them free, with impressions and position. Keep the ones that describe a job a homeowner would hire you for, group them by job, add your town&#x27;s name, and use those exact words in your titles, headings and Google Business Profile services.</p><p class="src">Answered December 9, 2026, from the searches that show this guide in Google Search Console.</p>', 1)
_rk["faq"] = [("How many keywords should you target on a roofer's website?", "There is no magic number. Give each job you want calls for its own page, such as roof repair, roof replacement and storm damage repair, and aim each page at one main search plus its close versions and your town's name. More pages for real jobs beats more keywords on one page."),
              ("How do you choose keywords for a roofing company?", "Start with the searches you already show for: Google Search Console lists them free, with impressions and position. Keep the ones that describe a job a homeowner would hire you for, group them by job, add your town's name, and use those exact words in your titles, headings and Google Business Profile services.")] + [f for f in _rk["faq"] if not f[0].startswith(("How many keywords should you target", "How do you choose keywords for a roofing"))]

# 11 Dec 2026 (Business Santa daily, cloud). Search Console via Windsor.ai, 2 to 8 Dec 2026: "google holiday hours"
# 10 impressions at 61.8 and "google business holiday hours" 13 at 67.7 (insight-BS-20261211-2). The holiday hours
# guide is not on the 14 Dec hold list and is not at position 20 or better, so body only: title, H1 and URL unchanged.
# Steps and rules re-read 11 Dec 2026 on Google Business Profile Help "How to set Special hours" (answer 6303076):
# pencil Edit, Business information, Hours, Edit next to Special hours; Review or Add a date; Closed box; Save;
# up to 6 days in a row; one set at most 24 hours; Open with main hours required; confirm official holidays.
# 17 Dec 2026 (Business Santa daily, cloud): Saturday, December 26 added to the dates box (insight-BS-20261217-1, the 26 Dec
# Reel links this guide). Special hours steps re-read 17 Dec on Google Business Profile Help answer 6303076 (Add a date exists).
# Title, H1, description and first answer unchanged (ranking reset).
_hh = _g23("guides/holiday-hours-on-google")
_hh["answer"] = ("To set Christmas Eve, Christmas Day and New Year hours on Google, add them as special hours on your Google Business Profile: select Edit, then Business information, then Hours, then Edit next to Special hours, pick the date and enter your hours or keep Closed checked, and save. "
                 "Google says to confirm hours for official holidays even when they are the same as usual, so shoppers can see your hours are accurate. Special hours only show when your profile is set to Open with main hours.")
_hh["pre"] = [
 ("Christmas and New Year 2026: <span class=\"ac\">the dates to set this week</span>",
  "<ul><li><b>Thursday, December 24</b>: Christmas Eve</li><li><b>Friday, December 25</b>: Christmas Day</li><li><b>Saturday, December 26</b>: the day after Christmas. Google may not suggest it, so select Add a date if your hours are different that day</li><li><b>Thursday, December 31</b>: New Year's Eve</li><li><b>Friday, January 1, 2027</b>: New Year's Day</li></ul>"
  "<ol class=\"steps\"><li><b>Open Special hours</b>On your Business Profile, select the pencil Edit icon, then Business information, then Hours, then the Edit pencil next to Special hours.</li>"
  "<li><b>Pick the date</b>Select Review to confirm a date Google suggests, or Add a date for one it does not list, such as Christmas Eve short hours.</li>"
  "<li><b>Open or closed</b>Open that day? Uncheck Closed and type your hours. Closed? Keep Closed checked. Then select Save.</li>"
  "<li><b>Closed for a week or more?</b>Special hours cover up to 6 days in a row. For 7 days or longer, Google says to mark the business temporarily closed instead.</li></ol>"
  "<p>Then search your business on Google Maps from your phone a day later and check that each date shows the hours you set. "
  "Want a second pair of eyes? Our <a href=\"#check\">free Google and ChatGPT visibility check</a> looks at your holiday hours too.</p>"
  f'<p class="src">Source: <a href="{GOOGLE_SPECIAL[0]}" rel="noopener">{GOOGLE_SPECIAL[1]}</a>, read December 11, 2026, and again December 17, 2026.</p>'),
] + [x for x in _hh.get("pre", ()) if "Apple Maps" in x[0]]
_hh["faq"] = list(_hh["faq"]) + [
 ("How do I add holiday hours to my Google Business Profile?",
  "Select Edit on your Business Profile, then Business information, then Hours, then Edit next to Special hours. Confirm the dates Google suggests or select Add a date, enter your hours or keep Closed checked, and save."),
 ("Can I set New Year's hours on Google now?",
  "Yes. You can add special hours for future dates, so set Christmas Eve, Christmas Day, New Year's Eve and New Year's Day in one sitting this week."),
]

# 12 Dec 2026 (Business Santa daily, cloud). insight-BS-20261212-2: until 21 Dec the lead page slot improves one existing
# page with impressions, and every page with impressions (except the law firm and 3 dental pages, held to 21 Dec, and the
# pages held to the 14 Dec reading) gets one plain sentence pointing to the free check, saying only what it does today.
# (1) Maps guide: answers the long question from its own Search Console rows (28 Nov to 10 Dec, Windsor.ai):
# "why is my business not showing in google search? in durham", "why can't i find my business on google",
# "my business isn't on google". Title, H1 and URL unchanged. Facts re-read 12 Dec 2026 on Google Business Profile Help:
# answer 145585 (only verified businesses show; new businesses up to a month; changes up to 3 days; search name and city
# or "my business") and answer 3038311 (edits usually reviewed in up to 10 minutes, sometimes up to 30 days).
GBP_EDITS = ("https://support.google.com/business/answer/3038311?hl=en", "Google Business Profile Help: Understand what happens to your Business Profile edits")
_mq = _g23("guides/why-my-business-is-not-on-google-maps")  # in _ALL23 (GUIDES)
_mq["date"] = "2026-12-12"
_mq["pre"] = [("Not on Google Search either? <span class=\"ac\">Why you can't find your business on Google</span>",
  "<p id=\"not-on-google\">If you cannot find your business anywhere on Google, not even when you type its exact name and city, the cause is almost always one of three things: the profile is not verified, it was suspended or disabled, or it is new or was just changed. Search the way Google suggests: sign in to the Google Account that manages the profile, then search your business name and city, or search &quot;my business&quot;.</p>"
  "<ol class=\"steps\"><li><b>You see it only when signed in</b>Finish verification. Google says only verified businesses can show their business info on Maps and Search.</li>"
  "<li><b>There is a notice in your account</b>The profile was suspended or disabled for a guideline problem and will not show to others until you fix it. <a href=\"/guides/google-business-profile-suspended\">How to get a suspended profile back</a>.</li>"
  "<li><b>You just made changes</b>Google says edits usually take up to 10 minutes to review, but sometimes up to 30 days, and changes can take up to 3 days to appear in results. Make your fixes once, then wait.</li>"
  "<li><b>It is a brand new business</b>Google says rankings for new businesses can take up to a month to appear.</li></ol>"
  "<p>Found it by name but not for a search like &quot;roofer near me&quot;? Then you are visible and the fixes below are about ranking.</p>"
  f'<p class="src">Sources: <a href="https://support.google.com/business/answer/145585?hl=en" rel="noopener">Google Business Profile Help: Find your business on Google</a> and <a href="{GBP_EDITS[0]}" rel="noopener">{GBP_EDITS[1]}</a>, read December 12, 2026.</p>')] + list(_mq.get("pre", ()))
_mq["faq"] = [("Why can't I find my business on Google at all?",
  "Sign in to the Google Account that manages your profile and search your business name and city, or search \"my business\". If it only shows to you, finish verification. If there is a suspension notice, fix the cause and appeal. If you just edited it, wait: Google says edits usually take up to 10 minutes to review but sometimes up to 30 days.")] + list(_mq["faq"])

# (2) One sentence to the free check on pages with impressions (Search Console via Windsor.ai, 28 Nov to 10 Dec 2026).
FREE_CHECK_LINE = ('<p>Not sure what is keeping customers from finding you? Our <a href="/google-profile-score">free Google profile check</a> '
                   'gives your profile a score out of 100 with your fixes in order in about 2 minutes, and if you send the short form, a real person on our team '
                   'looks at your Google profile, Google Maps and ChatGPT and sends you your top 3 fixes in writing, with no card and no contract.</p>')
_FC_GUIDES = ("guides/roofing-seo-keywords", "guides/google-business-profile-for-roofers", "guides/local-seo-cost", "guides/why-my-business-is-not-on-google-maps",
              "guides/remove-fake-google-reviews", "guides/salon-seo-keywords", "guides/cyber-monday-small-business", "guides/small-business-saturday-checklist",
              "guides/holiday-hours-on-google", "guides/black-friday-small-business-checklist", "guides/christmas-shipping-deadlines-2026",
              "guides/how-plumbers-get-named-in-chatgpt", "guides/google-business-profile-for-salons", "guides/plumbing-seo-cost", "guides/emergency-plumber-seo",
              "guides/google-business-profile-suspended", "guides/google-business-profile-calls-dropped", "guides/last-minute-christmas-marketing",
              "guides/holiday-google-tune-up-for-roofers")
_FC_HELD = ("seo-for-law-firms", "guides/dental-seo-keywords", "guides/dental-seo-cost", "guides/google-business-profile-for-dentists",
            "guides/local-store-pages", "guides/christmas-promotion-ideas-for-small-business", "guides/google-business-profile-marked-closed", "guides/wrong-location-on-google-maps")
def _gnow(slug): return next(_g for _g in GUIDES + ROOF_GUIDES + DENT_GUIDES + SALON_GUIDES + PLUMB_GUIDES + REST_GUIDES + RETAIL_GUIDES + HOLIDAY_GUIDES if _g["slug"] == slug)
for _s in _FC_GUIDES:
    assert _s not in _FC_HELD
    _g = _gnow(_s)
    if "/google-profile-score\">free Google profile check" not in _g.get("top", ""):
        _g["top"] = _g.get("top", "") + FREE_CHECK_LINE
for _i in INDUSTRIES:
    if _i["slug"] in ("seo-for-roofers", "seo-for-retail-stores", "seo-for-salons-and-spas", "seo-for-hvac", "seo-for-plumbers", "seo-for-dentists"):
        _i["top"] = _i.get("top", "") + FREE_CHECK_LINE
AI_PAGE["top"] = AI_PAGE.get("top", "") + FREE_CHECK_LINE
for _p in BLOG:
    if _p["slug"] in ("blog/how-google-picks-the-maps-top-3", "blog/restaurant-menu-on-google"):
        _p["top"] = _p.get("top", "") + FREE_CHECK_LINE

# 13 Dec 2026 (Business Santa daily, cloud). insight-BS-20261212-2 queue (holiday hours 11 Dec, Maps guide 12 Dec, then
# the fake review guide). Its own Search Console queries (Windsor.ai, 14 Nov to 11 Dec 2026) ask most often how to DISPUTE
# a Google review: "how to dispute a google review" 6 at 58.3, "how to dispute a fake google review" 3, "google dispute
# review" 2, "how to dispute a review on google" 2, "how to dispute google reviews" 2, "dispute a google review" 1 at 35,
# "how do i dispute a google review" 1, "how do you dispute a google review" 1 at 11, and "what happens when you report
# fake reviews on google" 1 at 7. Title, H1 and URL unchanged. Facts: Google Business Profile Help answer 4596773
# (page copy of 11 Dec 2026, read 13 Dec): evaluation typically takes several days; the 3 status names; one-time appeal,
# up to 10 reviews; a review that complies stays live; a reviewer can be reported from the Google Maps app.
GOOGLE_REPORT_REVIEWS = ("https://support.google.com/business/answer/4596773?hl=en", "Google Business Profile Help: Report inappropriate reviews on your Business Profile")
_fr = _g23("guides/remove-fake-google-reviews")
_fr["date"] = "2026-12-13"
_fr["pre"] = [("How do I dispute a Google review? <span class=\"ac\">4 steps, and what each status means</span>",
  "<p id=\"dispute\">Disputing a Google review means reporting it to Google under the policy it breaks, then appealing once if Google keeps it. The dispute runs in Google's Reviews Management Tool, and Google makes the final decision.</p>"
  "<ol class=\"steps\"><li><b>Report it</b>In the Reviews Management Tool, confirm the account that manages your profile, pick your business, choose Report a new review for removal, select Report next to the review and pick the reason it breaks, such as spam or off topic.</li>"
  "<li><b>Wait for Decision pending to change</b>Decision pending means Google has flagged the review but not checked it yet. Google says review evaluation typically takes several days, so report it once and leave it.</li>"
  "<li><b>Appeal once if it says no policy violation</b>Report reviewed, no policy violation means Google checked it and kept it. If you disagree, submit the one-time appeal in the same tool. You can select up to 10 reviews in one appeal, so name the exact policy each one breaks.</li>"
  "<li><b>Escalated means watch your email</b>Escalated, check your email for updates, means the appeal went up and the final decision comes by email. If Google decides the review follows its policies, it stays live, so reply calmly and ask happy customers for fresh reviews.</li></ol>"
  "<p>Same person behind several fake reviews? In the Google Maps app you can also report the reviewer: open your business, then Reviews, tap the reviewer's profile, then More, then Report.</p>"
  f'<p class="src">Source: <a href="{GOOGLE_REPORT_REVIEWS[0]}" rel="noopener">{GOOGLE_REPORT_REVIEWS[1]}</a>, read December 13, 2026 (page as of December 11, 2026). No one can promise a removal; Google decides.</p>')] + list(_fr.get("pre", ()))

# 14 Dec 2026 (Business Santa daily, cloud). insight-BS-20261214-1 (BS-E40): the suspended profile guide is the lead page.
# Search Console via Windsor.ai (6 to 12 Dec): 14 impressions at 29.6; 'fix suspended google business profile' 2 at 10.5,
# 'google business profile reinstatement' 3 at 18.7, 'google business profile suspended' 4 at 21.2. Title, H1 and URL unchanged.
# Facts: Google Business Profile Help answer 4569145 'Fix suspended or disabled profiles' (page copy of 13 Dec 2026, read
# 14 Dec): fix to guidelines first; appeals tool; sign in, Confirm, pick profile and decision; evidence (registration,
# license, tax certificates, utility bills, name and address matching); appeals only once; account restriction first;
# statuses; additional review request with new evidence after a denial; no time frame, decision by email; do not create
# a new Business Profile for the same business. Single form: Search Engine Roundtable, 24 Nov 2026 (own 6 Dec correction).
GOOGLE_SUSPENDED = ("https://support.google.com/business/answer/4569145?hl=en", "Google Business Profile Help: Fix suspended or disabled profiles")
_su = _g23("guides/google-business-profile-suspended")
_su["date"] = "2026-12-14"
_su["answer"] = ("To fix a suspended Google Business Profile, first correct the guideline problem that caused it (often extra keywords in the business name, "
  "an address you do not really work from, or a manager whose Google account was flagged), then send one appeal with proof through Google's Business Profile appeals tool. "
  "Google reviews the appeal and emails you its decision, and it says appeals can only be submitted once and that you should not create a new profile for the same business.")
_su["top"] = (
 '<h2 id="one-form-appeal">How to get a suspended profile reinstated: <span class="ac">Google\'s steps</span></h2>'
 '<ol class="steps">'
 '<li><b>Make sure the profile follows the guidelines</b>Google asks you to check this before you appeal, so fix the business name, address, service area or managers first.</li>'
 '<li><b>Open the appeals tool</b>From Google Business Profile Help, open the Business Profile appeals tool, sign in to the Google Account linked to the profile and select Confirm.</li>'
 '<li><b>Pick the profile and the decision</b>Select the profile, then the decision you are appealing. The tool shows the decision date, the reason, the policy and whether it can be appealed.</li>'
 '<li><b>Add your proof</b>Upload files with Choose file and say in the box why the profile should be reinstated. Google suggests a business registration, a business license, tax certificates or utility bills, with the name and address matching the profile.</li>'
 '<li><b>Submit once and watch the status</b>Tick the box and select Submit appeal. Reopen the tool to see the status: Submitted, Approved, Not approved, Can\'t be appealed or Eligible for appeal.</li>'
 '<li><b>Whole account restricted?</b>Appeal the account restriction on your Google Account first. Once it is lifted, appeal the profile suspension.</li>'
 '<li><b>Appeal denied?</b>Google says you can send an additional review request with new evidence through its local appeals contact form.</li></ol>'
 f'<p>The appeal is one form now: <a href="{SER_ONE_FORM[0]}" rel="noopener">Search Engine Roundtable reported on November 24, 2026</a> that Google replaced the multi-step appeal for suspended Business Profiles with a single form. '
 'Ben Fisher of Steady Demand, quoted in that report, said the case ID came back in less than 30 seconds; that is one expert\'s report, not a promise from Google.</p>'
 f'<p class="src">Sources: <a href="{GOOGLE_SUSPENDED[0]}" rel="noopener">{GOOGLE_SUSPENDED[1]}</a>, read December 14, 2026 (page as of December 13, 2026); '
 f'<a href="{SER_ONE_FORM[0]}" rel="noopener">{SER_ONE_FORM[1]}</a>. A fake review instead of a suspension? Reviews use a different route: <a href="/guides/remove-fake-google-reviews">how to remove a fake Google review</a>.</p>'
 '<h2 id="what-not-to-do">What not to do while your profile is <span class="ac">suspended</span></h2>'
 '<ul>'
 '<li><b>Do not make a new profile.</b> Google says not to create a new Business Profile for the same business. A second listing looks like a duplicate.</li>'
 '<li><b>Do not send a second appeal.</b> Google says appeals can only be submitted once, so send it when the fixes and proof are ready.</li>'
 '<li><b>Do not keep editing the profile.</b> Our advice: make your fixes once, then leave the name, address, category and hours alone while Google reviews it.</li>'
 '<li><b>Do not lose your proof.</b> Keep your business license or registration, a recent utility bill and photos of your sign or branded vehicle, all with the same name and address as the profile.</li>'
 '</ul>'
 + FREE_CHECK_LINE)
_su["items"] = [(t, d) for t, d in _su["items"]]
_si = {t: i for i, (t, d) in enumerate(_su["items"])}
_su["items"][_si["Appeal once, through the official link"]] = ("Appeal once, through the official link",
  "Use Google's Business Profile appeals tool, linked from Google Business Profile Help. Upload the proof and describe what you fixed in plain words. Then wait for Google's email.")
_su["items"][_si["If the appeal is denied"]] = ("If the appeal is denied",
  "Read the reason and fix what is still wrong. Google says you can then send an additional review request with new evidence. The Google Business Profile Help Community has volunteer Product Experts who look at hard cases.")
_su["faq"] = [q for q in _su["faq"] if q[0] != "How long does a reinstatement take?"]
_su["faq"].insert(0, ("How long does it take to get a suspended Google Business Profile back?",
  "Google's help page gives no time frame. It says Google reviews your appeal and sends you an email with the decision, and you can check the status at any time in the appeals tool. Sending another appeal does not speed it up, because an appeal can only be submitted once."))
_su["src"] = tuple(tuple(x) for x in _su.get("src", ())) + (GOOGLE_SUSPENDED,)
# Links in (insight-BS-20261214-1 point 6): the marked closed guide (released from the 14 Dec hold) and the Maps guide (already links in its body).
_mc = _g23("guides/google-business-profile-marked-closed")
_mc["date"] = "2026-12-14"
_also23("guides/google-business-profile-marked-closed", ("/guides/google-business-profile-suspended", "Suspended, not closed? How to fix a suspended Google Business Profile"))
_mc["top"] = _mc.get("top", "") + ('<p>Not marked closed but gone from Maps with a notice in your account? That is a suspension, and it needs an appeal, not a reopen: '
  '<a href="/guides/google-business-profile-suspended">how to fix a suspended Google Business Profile</a>.</p>')
# insight-BS-20261213-1: the Christmas promotions guide and the marked closed guide are released on 14 Dec, so they get the free check line too.
for _s in ("guides/christmas-promotion-ideas-for-small-business", "guides/google-business-profile-marked-closed"):
    _g = _gnow(_s)
    if "/google-profile-score\">free Google profile check" not in _g.get("top", ""):
        _g["top"] = _g.get("top", "") + FREE_CHECK_LINE

# 15 Dec 2026 (insight-BS-20261215-1): the salon page links the new booking provider steps.
_ssp = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-salons-and-spas")
_ssp["top"] = _ssp.get("top", "") + ('<p>New in December 2026: Google lets you switch off booking partners you do not use, so the Book button lands on your real calendar. '
  '<a href="/guides/google-business-profile-for-salons#booking-buttons">How to turn off a booking provider on your Google profile</a>.</p>')

# 15 Dec 2026 (main chat, Manav: "do what you feel right to climb positions"). Search Console via Windsor.ai, US, 28 days to about 12 Dec.
# (1) Roofing de-overlap: "roofing seo" splits across /guides/roofing-seo-keywords (184 impressions at 61.0) and /seo-for-roofers
#     (138 at 54.3); "seo for roofers" goes mostly to the keywords guide (126 at 61.7) instead of the service page (23 at 56.7).
#     The service page now owns "roofing SEO" and "SEO for roofers"; the keywords guide keeps "roofing SEO keywords" only
#     (207 US impressions at 78.9) and drops "for roofers" from its title and H1. Check 4 Jan 2027: one page per query.
_rfs = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-roofers")
_rfs["title"] = "Roofing SEO Services: SEO for Roofers | Business Santa"
_rk["title"] = "Roofing SEO Keywords: 56 Searches Homeowners Type (2026) | Business Santa"
_rk["h1ac"] = "56 searches homeowners type in 2026"
_rk["desc"] = "Roofing SEO keywords for 2026: 56 searches homeowners type, grouped by job, which to target first, and how to see your own roofing keyword data free."
_rk["top"] = _rk["top"].replace('see our <a href="/seo-for-roofers">roofing SEO services</a>.',
                                'see our <a href="/seo-for-roofers">roofing SEO services</a>, our full page on SEO for roofers.', 1)
assert "our full page on SEO for roofers" in _rk["top"]

# (2) Hair salon keywords guide (18 US impressions at 19.9): the 48 keywords as a free spreadsheet, a reason for salon
#     owners, salon software blogs and beauty schools to link to the page. Title, H1 and URL unchanged.
_sk["csv"] = "/assets/files/hair-salon-keywords-2026.csv"
_sk["top"] = ('<p class="note"><b>Free download:</b> all 48 hair salon keywords in one spreadsheet, grouped by service, ready for Google Sheets or Excel. '
              '<a href="/assets/files/hair-salon-keywords-2026.csv" download>Download the hair salon keyword list (CSV)</a>.</p>') + _sk.get("top", "")

# (3) Law firm cluster, step 1: /seo-for-law-firms sits at 10.6 for "law firm local seo" (5 US impressions) but has no supporting
#     guides, while every page 1 result for that search belongs to a site with several law firm pages. The service page is held
#     to 21 Dec, so this guide has no "parent" yet (a parent would add a section to the held page); it links in with plain words.
#     From the first run after 21 Dec: give it parent "seo-for-law-firms" so the cluster shows both ways.
GOOGLE_PRACTITIONERS = ("https://support.google.com/business/answer/3038177", "Google Business Profile Help: Guidelines for representing your business on Google (individual practitioners, business names)")
ABA_71 = ("https://www.americanbar.org/groups/professional_responsibility/publications/model_rules_of_professional_conduct/rule_7_1_communication_concerning_a_lawyer_s_services/",
          "American Bar Association: Model Rule 7.1, Communications concerning a lawyer's services")
GUIDES.append({
  "slug": "guides/google-business-profile-for-lawyers", "date": "2026-12-15", "nav": "Google profile for lawyers",
  "also": (("/seo-for-law-firms", "Law firm SEO services: local SEO for attorneys and small firms"), ("/guides/local-seo-cost", "How much local SEO costs per month"), ("/guides/remove-fake-google-reviews", "How to remove a fake Google review")),
  "title": "Google Business Profile for Lawyers and Law Firms: Maps Guide | Business Santa",
  "desc": "How lawyers and law firms set up a Google Business Profile that shows on Google Maps: categories, one profile per lawyer or firm, names, practice areas and reviews.",
  "h1": "Google Business Profile for lawyers:", "h1ac": "get your firm on the map",
  "list_h": "10 steps for a <span class=\"ac\">law firm's profile</span>",
  "answer": "To get a law firm into the Google Maps results, verify one Business Profile for each office where clients can reach you, choose the primary category for your main practice area, list every practice area as a service, use your firm's real name with no added keywords, link a consultation page, and ask every client for a review the same way. Google ranks map results on relevance, distance and prominence, and these steps improve the two you control.",
  "items": [
   ("One profile for each real office", "Each office where clients can reach your team during your stated hours gets its own profile. A mail drop or a room you never staff does not count."),
   ("Pick the primary category for your main practice", "The category that matches most of your work, such as Personal injury attorney or Family law attorney. Add secondary categories only for practice areas you really take on."),
   ("Use the firm's real name", "Exactly as it appears on your sign, website and letterhead. Google does not allow extra words in the name, so \"Smith Law\" stays \"Smith Law\", never \"Smith Law Car Accident Lawyer Dallas\"."),
   ("Decide on lawyer profiles with Google's rules", "Google lets a lawyer who serves clients directly have a profile of their own, separate from the firm's, with only the lawyer's name as the title. One lawyer gets one profile, not one per practice area."),
   ("Solo lawyer under a brand?", "Google asks for a single profile named as the brand, a colon, then your name, in the form Brand: Name."),
   ("List every practice area as a service", "Car accidents, divorce, child custody, estate planning, DUI defense. Use the words clients type, and write one plain line for each."),
   ("Link a consultation page", "Point the appointment link to a short consultation form or booking page, not your home page, and say whether the first meeting is free."),
   ("Ask every client for a review the same way", "Send the review link when a matter closes. Google does not allow rewards for reviews, and asking only happy clients can break its rules."),
   ("Reply without case details", "Thank people in general terms. Never confirm that someone is a client or mention their matter, and follow your state bar's rules on confidentiality."),
   ("Keep every claim accurate", "Your description, posts and replies are advertising. ABA Model Rule 7.1 says a lawyer shall not make a false or misleading communication, and most states follow it."),
  ],
  "src": (GOOGLE_PRACTITIONERS, ABA_71),
  "faq": [
   ("What category should a law firm use on Google Business Profile?", "The category for the practice area that brings most of your clients, such as Personal injury attorney or Family law attorney, as the primary category. Add secondary categories only for practice areas you really handle. A general category like Law firm fits only if no practice area clearly leads."),
   ("Can each lawyer at our firm have a Google Business Profile?", "Yes, if the lawyer serves clients directly. Google's guidelines allow a profile for an individual practitioner, separate from the firm's profile, titled with only the lawyer's name. Support staff should not have profiles, and a lawyer should not have several profiles for different practice areas."),
   ("Can I add keywords like car accident lawyer to my firm's name on Google?", "No. Google's guidelines do not allow unnecessary information in the business name, and keyword names are a common reason for suspensions. Put practice areas in your categories, services and description instead."),
   ("How should a lawyer reply to a Google review?", "Briefly and in general terms, without confirming that the person is a client or saying anything about their matter. For a fake review, report it to Google rather than arguing in public."),
   ("How long does it take a law firm to show in the Google Maps top 3?", "Profile fixes can help within weeks. In a big city, competitive practice areas like personal injury can take six months or more, because distance and prominence matter as much as the profile itself."),
  ],
})

# 22 Dec 2026 (Business Santa daily, cloud). insight-BS-20261222-1 (core update complete 18 Dec; one held body change per
# run, first: client proof blocks on pages with impressions) and council-202652 (proof blocks from the live client stories,
# figures exactly as the stories state). /seo-for-roofers had impressions in the last reading (climb plan baseline: roofing
# seo 138, seo for roofers 23, roofing seo services 71). No roofing client story exists, so this says so and shows the
# closest real one: the Seattle-area remodeling group (results.json "us-remodeling-group"; its brands include siding and
# storm and flood restoration). Every figure and the quote are copied from that story with its own month. Company names only.
# Body only: title, H1, description and first answer unchanged (bs-ranking-reset-20261215, bs-climb-plan-20261215 a).
ROOF_PROOF = ("<p>We do not have a roofing client story to show yet, so here is the closest one: a home-improvement group around Seattle "
  "whose five brands include siding and storm and flood restoration (United Signature, TOV Siding and three sister brands). "
  "What won the calls there is what wins roofing calls: speed when a storm hits, budgets that follow the season, and every lead traced to the sales team.</p>"
  "<div class=\"tiles\" data-track=\"roof-proof\"><div><b>6 of 11</b><span>leads booked as appointments in two weeks (July 2025)</span></div>"
  "<div><b>&lt; 1 day</b><span>to launch a flood-response campaign and landing page (December 2025)</span></div>"
  "<div><b>5</b><span>brands run as one plan</span></div>"
  "<div><b>21 mo</b><span>partnership, from one website to five brands</span></div></div>"
  "<blockquote class=\"qt\">\u201cGoogle ads have been bringing us consistent leads.\u201d<small>Marketing lead, remodeling and construction group, Seattle area, March 2025</small></blockquote>"
  "<p class=\"src\">These are home-improvement results from the client's story, each with its month, not roofing results, and no one can guarantee leads or rankings. "
  "<a href=\"/results/remodeling-contractor-leads-seattle\">Read the full remodeling group story</a>, or start with the "
  "<a href=\"/google-profile-score\">free Google profile check for your roofing company</a>.</p>")
_rfp = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-roofers")
assert "res" not in _rfp
_rfp["res"] = {"head": "Real results <span class=\"ac\">for a home-improvement contractor</span>", "after": ROOF_PROOF, "sub": True}

# 23 Dec 2026 (Business Santa daily, cloud). insight-BS-20261222-1 (one held body change per run; order: client proof blocks
# on pages with impressions first) and council-202652 (proof blocks from the live client stories, figures exactly as the
# stories state, company names only). /seo-for-salons-and-spas showed pet hospice and HVAC cards; it now shows the closest
# real stories (Naamza barbershops in Los Angeles, a Glendale headshot studio) and a proof block copied from the Naamza
# story (results.json "us-barbershop-la", live check 13 Nov 2026, March 2026 report, client's own words with month).
# Body only: title, H1, description and first answer unchanged (bs-ranking-reset-20261215).
SALON_PROOF = ("<p>Naamza runs two barbershops in Los Angeles, on Olympic Blvd and in Koreatown, known for Asian straight hair and the Korean men's perm. "
  "They had tried links-only SEO before with nothing to show for it. From November 2025 the work went into what they do best: "
  "service pages for the men's perm, blogs on Asian straight hair written in their clients' words, and Google listings for both shops. "
  "Here is where it stood, with the source and date for every number.</p>"
  "<div class=\"tiles\" data-track=\"salon-proof\"><div><b>#3</b><span>on Google US for \"mens perm los angeles\" (13 Nov 2026)</span></div>"
  "<div><b>#3</b><span>for \"asian mens haircut los angeles\" (13 Nov 2026)</span></div>"
  "<div><b>Page 1</b><span>for 3 core Los Angeles searches (13 Nov 2026)</span></div>"
  "<div><b>837</b><span>organic visits a month (March 2026 report)</span></div></div>"
  "<blockquote class=\"qt\">\u201cI love the content about Korean down perm.\u201d<small>Owner, barbershops, Los Angeles, February 2026</small></blockquote>"
  "<p class=\"src\">Sources: the #3 and page 1 results are from live Google US screenshots on 13 November 2026; traffic is from the March 2026 report. "
  "Rankings change over time and no one can guarantee them. <a href=\"/results/barbershop-seo-los-angeles\">Read the full Naamza story</a>, or start with the "
  "<a href=\"/google-profile-score\">free Google profile check for your salon or spa</a>.</p>")
_slp = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-salons-and-spas")
assert "res" not in _slp
_slp["res"] = {"head": "Real results <span class=\"ac\">for a barbershop</span>", "after": SALON_PROOF, "sub": True}

# 24 Dec 2026 (Business Santa daily, cloud). insight-BS-20261222-1 (one held body change per run; client proof blocks on pages
# with impressions first: roofers 22 Dec, salons 23 Dec, dentists today) and council-202652 (proof blocks from the live client
# stories, figures exactly as the stories state, company names only). /seo-for-dentists showed pet hospice and HVAC cards; it
# now shows the dental story (results.json "uk-dental-practice": #1 screenshot 13 Nov 2026, backlinks 28 to 122, client's own
# words with month). The practice is in England, said plainly for the US reader. Body only: title, H1, description and first
# answer unchanged (bs-ranking-reset-20261215).
DENTAL_PROOF = ("<p>Manningtree Dental Practice is a general and implant practice in Essex, England. Implants were the treatment they most wanted "
  "patients to find, and every patient-facing word had to be clinically accurate. From late 2025 the work went into a faster website, "
  "implant pages and blogs reviewed line by line with the practice, steady links from sites real people read, and weekly Google profile posts "
  "with the practice's own photos. The market is in the UK, but the method is the same one a US practice needs for \"dental implants near me\".</p>"
  "<div class=\"tiles\" data-track=\"dental-proof\"><div><b>#1</b><span>on Google UK for \"dental implants manningtree\" (13 Nov 2026)</span></div>"
  "<div><b>4x</b><span>more backlinks, from 28 to 122</span></div>"
  "<div><b>10</b><span>quality links every week</span></div>"
  "<div><b>Weekly</b><span>Google profile and social posts</span></div></div>"
  "<blockquote class=\"qt\">\u201cI'm happy with the GMB publications.\u201d<small>Practice lead, dental practice, UK, July 2026</small></blockquote>"
  "<p class=\"src\">Sources: the #1 result is from a live Google UK screenshot on 13 November 2026; the link figures are as the full story states them. "
  "Rankings change over time and no one can guarantee them. <a href=\"/results/dental-implants-seo-essex\">Read the full dental practice story</a>, or start with the "
  "<a href=\"/google-profile-score\">free Google profile check for your practice</a>.</p>")
_dnp = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-dentists")
assert "res" not in _dnp
_dnp["res"] = {"head": "Real results <span class=\"ac\">for a dental practice</span>", "after": DENTAL_PROOF, "sub": True}

# 29 Dec 2026 (Business Santa daily, cloud, Normal mode from notes/manav-20261229-use-spare-allowance). insight-BS-20261222-1
# and council-202653 point 3 (one held body change per run until the 5 industry pages carry a client proof block: roofers
# 22 Dec, salons 23 Dec, dentists 24 Dec, plumbers today). /seo-for-plumbers showed the HVAC and remodeling cards with the
# generic sample line; it now explains that no plumbing story exists yet and shows the closest real one, Hays HVAC in Durham
# (results.json "us-hvac-durham": live Google US check 14 Nov 2026, November 2025 report, client's own words with month).
# Body only: title, H1, description and first answer unchanged (bs-ranking-reset-20261215).
PLUMB_PROOF = ("<p>We do not have a plumbing client story to show yet, so here is the closest one: Hays HVAC, a home services company "
  "that has served Durham, North Carolina and the Triangle since 1996 with repairs, installs and maintenance plans. "
  "Plumbing calls are won the same way HVAC calls are: a page for each service in your city, plain answers to the cost questions "
  "people ask before they call, and a site Google and AI answers can read.</p>"
  "<div class=\"tiles\" data-track=\"plumb-proof\"><div><b>#2</b><span>on Google US for \"hvac company durham nc\" (14 Nov 2026)</span></div>"
  "<div><b>#5</b><span>for \"ac repair cost durham nc\" with a blog page (14 Nov 2026)</span></div>"
  "<div><b>54.2K</b><span>Google impressions (November 2025 report)</span></div>"
  "<div><b>Monthly</b><span>links, blogs and page content, renewed month after month</span></div></div>"
  "<blockquote class=\"qt\">\u201cEverything seems to be going well.\u201d<small>Owner, HVAC company, Durham, NC, USA, May 2026</small></blockquote>"
  "<p class=\"src\">These are HVAC results from the client's story, each with its date, not plumbing results. Rankings change over time and no one can guarantee them. "
  "<a href=\"/results/hvac-seo-durham-nc\">Read the full Hays HVAC story</a>, or start with the "
  "<a href=\"/google-profile-score\">free Google profile check for your plumbing company</a>.</p>")
_plp = next(_i for _i in INDUSTRIES if _i["slug"] == "seo-for-plumbers")
assert "res" not in _plp
_plp["res"] = {"head": "Real results <span class=\"ac\">for a home services company</span>", "after": PLUMB_PROOF, "sub": True}

# 30 Dec 2026 (Business Santa daily, cloud, Normal mode). Waiting list of insight-BS-20261222-1, insight-BS-20261229-2 and
# insight-BS-20261230-2 (one body-only item a run before the January 2027 core update starts): the HVAC proof block was already
# live (HVAC_PROOF, res on /seo-for-hvac), so the next item is the law firm local SEO section of notes/bs-climb-plan-20261215 (c),
# answering "what is law firm local SEO" first, from Google's local ranking help (answer 7091, stored copy of 29 Dec 2026, read
# 30 Dec 2026). Body only: title, H1, description, first answer and URL unchanged; the lawyer guide parent move still waits.
LAW_EXTRA = [
 ("Law firm local SEO: <span class=\"ac\">what it is and what it covers</span>",
  "<p>Law firm local SEO is the work that gets your firm shown when someone nearby searches for a lawyer, for example "
  "\"divorce lawyer near me\" or \"personal injury attorney\" plus your city, in the map results and the local results under them. "
  "Google says it ranks local results on three things: relevance, which is how well a Business Profile matches what someone is searching for; "
  "distance, which is how far each business is from the person searching; and prominence, which is how well known a business is.</p>"
  "<div class=\"grid\" data-track=\"law-local\"><div class=\"card\"><h3>Relevance for a law firm</h3><p>A primary category that names your main practice area, "
  "the practice areas you really handle listed on your profile, and one clear page on your website for each of them, in the words clients use.</p></div>"
  "<div class=\"card\"><h3>Distance for a law firm</h3><p>You cannot move your office, so make sure the address and hours on Google match your signage exactly. "
  "If you have more than one office, give each office its own page on your website.</p></div>"
  "<div class=\"card\"><h3>Prominence for a law firm</h3><p>Reviews that clients leave in their own words, your firm described the same way on legal directories, "
  "and mentions and links from local organizations and news sites.</p></div></div>"
  "<p>Google also says there is no way to request or pay for a better local ranking. For how attorneys and individual lawyers should set up their own profiles, "
  "see <a href=\"/guides/google-business-profile-for-lawyers\">Google Business Profile for lawyers</a>, or start with a "
  "<a href=\"/google-profile-score\">free Google profile check for your law firm</a>.</p>"
  f'<p class="src">Source: <a href="{GOOGLE_LOCAL[0]}" rel="noopener">Google Business Profile Help: Tips to improve your local ranking on Google</a>, read December 30, 2026.</p>'),
]

# 31 Dec 2026 (Business Santa daily, cloud, Normal mode). Next item of the waiting list (insight-BS-20261222-1, insight-BS-20261229-2,
# insight-BS-20261230-2): the emergency plumber upgrade. Body only, on /guides/emergency-plumber-seo: the winter section said to set
# Thanksgiving, Christmas and New Year hours, which is past from 1 Jan, so it now covers the January and February freeze weeks and the
# next two US holidays (Martin Luther King Jr. Day, Mon Jan 18, 2027; Presidents' Day, Mon Feb 15, 2027), with Google's own rules for
# special hours and 24 hour main hours (Google Business Profile Help 15300403 'Edit your business hours', stored copy of 21 Dec 2026,
# read 31 Dec 2026), plus the closest real result (Hays HVAC, results.json "us-hvac-durham"). Title, H1, description, first answer,
# list, FAQs and URL unchanged (page section last changed 25 Nov 2026, so the 14 day rule is met).
GOOGLE_HOURS = ("https://support.google.com/business/answer/15300403?hl=en", "Google Business Profile Help: Edit your business hours")
_ep = _g23("guides/emergency-plumber-seo")
_ep["pre"] = [("January and February are <span class=\"ac\">emergency season</span>",
  "<p>The holidays are over, but the coldest weeks are still ahead. Frozen and burst pipes, no heat and no hot water come in at night and on weekends, "
  "and the plumber who shows as open and answers gets the job. Three things to check this week:</p>"
  "<div class=\"grid\" data-track=\"ep-winter\"><div class=\"card\"><h3>Main hours that tell the truth</h3><p>If you really answer around the clock, "
  "set each day to Open 24 hours in your Business Profile hours. Google's steps: for each day your business is open, select Opens at, then 24 hours, then Save. "
  "If you only take emergency calls after hours, keep your normal hours and say so in your profile description and on your website.</p></div>"
  "<div class=\"card\"><h3>Special hours for the next two holidays</h3><p>Google says special hours are for unusual hours such as holidays or special events. "
  "Set them now for Martin Luther King Jr. Day (Monday, January 18, 2027) and Presidents' Day (Monday, February 15, 2027), so Google shows you open, "
  "or closed, on the days you really are.</p></div>"
  "<div class=\"card\"><h3>A frozen pipes section on your emergency page</h3><p>Name the problems people search for, such as a frozen pipe, a burst pipe or no hot water, "
  "say what to do while waiting (where the main shutoff valve is), and put your number in big type at the top.</p></div></div>"
  "<p>We do not have a plumbing client story yet. The closest real one is a home services company: "
  "<a href=\"/results/hvac-seo-durham-nc\">Hays HVAC in Durham, NC</a>, #2 on Google US for \"hvac company durham nc\" in a live check on November 14, 2026. "
  "For the full cold weather plan see <a href=\"/guides/winter-plumbing-and-heating-leads\">winter plumbing and heating leads</a>, "
  "or start with a <a href=\"/google-profile-score\">free Google profile check</a>.</p>"
  f'<p class="src">Source: <a href="{GOOGLE_HOURS[0]}" rel="noopener">{GOOGLE_HOURS[1]}</a>, read December 31, 2026. Rankings change over time and no one can guarantee them.</p>')]
