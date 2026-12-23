EP = 6
CHECKED = "14 Nov 2026"
# Episode 6 (client story): every fact is taken from the published story page
# https://www.businesssanta.com/results/remodeling-contractor-leads-seattle (published 14 Nov 2026).
# Client quotes are word for word from that page. Company names only, never a person's name. No offer price. No Fiverr. No dashes.

CAPS = [('eleven', '11'), ('twenty one', '21'), ('fifteen hundred dollar', '$1,500'), ('twenty twenty four', '2024'), ('twenty twenty five', '2025'),
        ('twenty twenty six', '2026'), ('business santa dot com', 'businesssanta.com'), ('A D U', 'ADU'), ('D A D U', 'DADU'), ('C R M', 'CRM'),
        ('one hundred', '100'), ('July eighteenth', 'July 18')]

SRC = "Source: businesssanta.com/results/remodeling-contractor-leads-seattle"
SCENES = [
 dict(kind="three", bignum=True, title="6 of 11 leads booked in two weeks. How?",
      items=[("6 of 11", "leads booked as appointments in two weeks (July 2025)"), ("< 1 day", "to launch a flood-response campaign (Dec 2025)"), ("5", "brands run as one plan")],
      cap=SRC,
      n="Eleven leads in two weeks, and six of them booked as appointments. That's what a remodeling group near Seattle got in July twenty twenty five. "
        "When the December floods hit, its restoration campaign was live in under a day. Here's how, and what any contractor can copy."),
 dict(kind="title",
      n="This is Local Visibility Check, from Business Santa. Today, a real client story, with the dates and the sources on screen.",
      big="United Signature and TOV Siding", sub="Remodeling and construction group, Seattle area", tag="CLIENT STORY  |  EPISODE 6"),
 dict(kind="three", title="Where they started",
      items=[("5 brands", "Remodels, new homes, siding, flood restoration"), ("A drop", "They came to us after a traffic drop"), ("The ask", "Steady local leads for every brand")],
      cap=SRC,
      n="The group runs five home improvement brands around Seattle, from kitchen remodels and new homes to siding and flood restoration. "
        "A marketing lead runs the work with the owner and the sales team. "
        "They came to us after a drop in search traffic, and asked for steady local leads for every brand."),
 dict(kind="three", title="The goals",
      items=[("Win back", "Search traffic and on-page SEO"), ("Follow the season", "ADU in summer, storms in winter"), ("No lost leads", "Every lead reaches the sales team")],
      cap=SRC,
      n="The goals were clear. Win back search traffic. Bring in local leads for each brand through Google. "
        "Move with the season: A D U builds in summer, storm and flood work in winter. And make sure every single lead reaches the sales team."),
 dict(kind="list", title="What was done, and when",
      rows=[("1", "Audit, on-page SEO, city pages", "Nov to Dec 2024", ""),
            ("2", "Google profile, links, Google Ads", "Jan to Mar 2025", ""),
            ("3", "Blogs for 4 websites, ADU campaign", "Apr to Sep 2025", ""),
            ("4", "Budgets that follow the season", "Oct 2025 to Jan 2026", ""),
            ("5", "Local Service Ads, lead routing", "Feb to May 2026", "")],
      n="It started in November twenty twenty four with a full audit, on-page fixes and city pages for every area they serve. "
        "From January, the Google Business Profile, posts with photos of their real jobs, links and Google Ads. "
        "From April, blogs for four websites and a booking campaign for A D U and D A D U builds. "
        "From October, budgets moved between campaigns as the market changed. "
        "And from February twenty twenty six, Local Service Ads, and every lead routed to the sales team."),
 dict(kind="three", bignum=True, title="July 2025: the leads arrive",
      items=[("11", "leads in two weeks"), ("6", "booked as appointments"), ("Aug 2025", "budget raised after the results")],
      cap=SRC + " (July and August 2025)",
      n="Then, in July twenty twenty five, eleven leads in two weeks, and six booked appointments. "
        "In August, after those results, the team approved a fifteen hundred dollar budget increase."),
 dict(kind="shot", img="card-t1-us-remodeling-leads.jpg",
      n="This is the client's own message from July eighteenth, twenty twenty five. It's on screen exactly as it was written.",
      cap="The client's own message, 18 July 2025, as shown on the story page."),
 dict(kind="three", title="Speed when a storm hits",
      items=[("Dec 2025", "Floods hit the Seattle area"), ("< 1 day", "Landing page and restoration ads live"), ("Every lead", "Routed to sales and the CRM (Apr 2026)")],
      cap=SRC,
      n="Here's the part that matters most for contractors. When the floods came in December twenty twenty five, a landing page and restoration campaigns were live within a day. "
        "And in April twenty twenty six, every Google Ads lead was routed straight to the sales team's inboxes and C R M, so no lead got lost on the way."),
 dict(kind="quote", title="In the client's own words",
      lines=["\"Google ads have been bringing us consistent leads.\"  (Mar 2025)", "\"Everyone is really happy with the Google Ads results so far.\"  (Aug 2025)", "\"Thank you for the extensive breakdown of everything.\"  (Nov 2025)"],
      n="In the client's own words. March twenty twenty five: Google ads have been bringing us consistent leads. "
        "August: Everyone is really happy with the Google Ads results so far. "
        "And November: Thank you for the extensive breakdown of everything."),
 dict(kind="fixes", title="3 things a US contractor can do",
      items=["Move ad budget to the jobs in demand this season, every month",
             "Have a storm or emergency page ready to launch in a day",
             "Trace every form and call until it reaches a person on your team"],
      n="So, three things a US contractor can do. "
        "One. Move your ad budget to the jobs people want this season, and check it every month. "
        "Two. Have a storm or emergency page ready, so you can launch it in a day. "
        "Three. Trace every form and every call until it reaches a real person on your team."),
 dict(kind="cta", title="Free: check your Google profile in 2 minutes",
      url="businesssanta.com/google-profile-score",
      n="Want to know where your business stands on Google? Take our free Google profile score. Twelve yes or no questions, a score out of one hundred, and your fixes in order. "
        "It's at business santa dot com. No sign up needed."),
 dict(kind="end", ask="Subscribe for the next check. Full story: businesssanta.com/results",
      foot="Every figure and quote from the story page, businesssanta.com/results/remodeling-contractor-leads-seattle (published 14 Nov 2026).",
      n="This was Local Visibility Check, by Business Santa. "
        "The full story, with every date and source, is at business santa dot com. Subscribe for the next check."),
]
