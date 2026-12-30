EP = 7
CHECKED = "30 Dec 2026"
# Episode 7 (client story): every fact is taken from the published story page
# https://www.businesssanta.com/results/pet-hospice-seo-9-us-cities (results_all.json "us-pet-hospice").
# Client quotes are word for word from that page. Company name only, never a person's name. No offer price. No Fiverr. No dashes.

CAPS = [('nine', '9'), ('eighteen', '18'), ('fifteen', '15'), ('fifty one point one thousand', '51.1K'), ('twenty twenty four', '2024'),
        ('twenty twenty five', '2025'), ('twenty twenty six', '2026'), ('six hundred seventy five', '675'), ('two thousand', '2K'),
        ('two and a half thousand', '2.5K'), ('twenty fourth', '24'), ('business santa dot com', 'businesssanta.com'), ('G E O', 'GEO'),
        ('one hundred', '100'), ('twelve', '12')]

SRC = "Source: businesssanta.com/results/pet-hospice-seo-9-us-cities"
SCENES = [
 dict(kind="three", bignum=True, title="Page 1 of Google in 9 US cities. How?",
      items=[("9", "US cities in Google's top 10"), ("51.1K", "Google impressions (June 2025)"), ("Every week", "a report, for 18 months")],
      cap=SRC,
      n="Page one of Google in nine US cities. That's where an in-home pet hospice got to, one city at a time. "
        "It happened over eighteen months, with a report every single week. Here's how it was done, and what any business with more than one location can copy."),
 dict(kind="title",
      n="This is Local Visibility Check, from Business Santa. Today, a real client story, with the dates and the sources on screen.",
      big="Heartstrings Pet Hospice", sub="In-home pet hospice, from Atlanta to 18 US locations", tag="CLIENT STORY  |  EPISODE 7"),
 dict(kind="three", title="Where they started",
      items=[("Atlanta", "Started in the Atlanta metro"), ("A new city", "Opened every few weeks"), ("The ask", "Near the top in every market")],
      cap=SRC,
      n="The client gives gentle, in-home end of life care for pets. It started in the Atlanta metro, and then opened a new city every few weeks. "
        "Every new location had to be found by pet owners at one of the hardest moments of their lives. "
        "And the owners wanted to rank near the top, consistently, in every market."),
 dict(kind="three", title="The goals",
      items=[("Atlanta", "Rank near the top, consistently"), ("Each new city", "Page 1 as it opens"), ("Redesign and AI", "Lose nothing, show up in AI answers")],
      cap=SRC,
      n="So there were four goals. Rank consistently near the top in Atlanta. Win page one for each new city as it opened. "
        "Protect the SEO work through a full website redesign. And appear in AI search answers, not only in Google results."),
 dict(kind="list", title="What was done, and when",
      rows=[("1", "Audit and on-page foundation", "Jun to Jul 2024", ""),
            ("2", "Links and a report every week", "Jul 2024 onward", ""),
            ("3", "Content and links, city by city", "Oct 2024 to May 2025", ""),
            ("4", "Redesign without losing ground", "Jan to Apr 2025", ""),
            ("5", "18 locations and AI search", "May 2025 to Jan 2026", "")],
      n="It started in June twenty twenty four with a full site audit and on-page fixes: titles, headings, image text and speed. "
        "From July, quality links every week, and a report every single week, with the focus keywords and the top ten tracked. "
        "From October, keyword research and a location page for each new city, with its own links as it went live. "
        "From January twenty twenty five, a full website redesign, guided so no SEO work was lost. "
        "And from May, the work grew to eighteen location pages, plus work for AI search."),
 dict(kind="shot", img="hs-results3.jpg",
      n="This is the results summary from the client's own Google Search Console and Semrush reports, from twenty twenty four to twenty twenty five.",
      cap="Results summary from the client's Google Search Console and Semrush reports, 2024 to 2025, as shown on the story page."),
 dict(kind="three", bignum=True, title="June 2025: a snapshot",
      items=[("675", "clicks"), ("51.1K", "Google impressions"), ("2.5K", "ranking keywords")],
      cap=SRC + " (15 June 2025 snapshot)",
      n="On June fifteenth, twenty twenty five, the snapshot read: about two thousand visits from organic search, two and a half thousand ranking keywords, "
        "six hundred seventy five clicks and fifty one point one thousand impressions."),
 dict(kind="three", title="The moments that mattered",
      items=[("Apr 2025", "Clicks and impressions almost doubled after the errors were fixed"), ("Jul 2025", "The owners asked to cover all 15 new locations"), ("Sep to Oct 2025", "Seen in Google AI Overviews, AI Mode and ChatGPT")],
      cap=SRC,
      n="Three moments stand out. In April twenty twenty five, after every Search Console error was fixed in the redesign, clicks and impressions almost doubled. "
        "In July, the owners asked us to cover all fifteen new locations. "
        "And from September, the site began to appear in Google AI Overviews, then in AI Mode and ChatGPT."),
 dict(kind="shot", img="card-t3-us-pet-hospice-15.jpg",
      n="This is the client's own message from July twenty fourth, twenty twenty five, asking us to cover all fifteen new locations. It's on screen exactly as it was written.",
      cap="The client's own message, 24 July 2025, as shown on the story page."),
 dict(kind="quote", title="In the client's own words",
      lines=["\"We are excited to see where this year goes.\"  (Jan 2025)", "\"Thank you, this looks great.\"  (Sep 2025)", "\"Is there a way to do twice a month to grow faster?\"  (Nov 2025)"],
      n="In the client's own words. January twenty twenty five: We are excited to see where this year goes. "
        "September: Thank you, this looks great. "
        "And in November, asking for more AI search work: Is there a way to do twice a month to grow faster?"),
 dict(kind="fixes", title="3 things a business with several locations can do",
      items=["One strong page per real location, with its own keywords and links",
             "Before a redesign, list every SEO element to keep, then check the new pages",
             "Track the same keywords every week, so you can see what moves"],
      n="So, three things any business with more than one location can do. "
        "One. Give every real location its own strong page, with its own keywords and its own links. "
        "Two. Before a website redesign, list every SEO element you need to keep, then check the new pages against that list. "
        "Three. Track the same keywords every week, so you can see what is moving and what is not."),
 dict(kind="cta", title="Free: check your Google profile in 2 minutes",
      url="businesssanta.com/google-profile-score",
      n="Want to know where your business stands on Google? Take our free Google profile score. Twelve yes or no questions, a score out of one hundred, and your fixes in order. "
        "It's at business santa dot com. No sign up needed."),
 dict(kind="end", ask="Subscribe for the next check. Full story: businesssanta.com/results",
      foot="Every figure and quote from the story page, businesssanta.com/results/pet-hospice-seo-9-us-cities.",
      n="This was Local Visibility Check, by Business Santa. "
        "The full story, with every date and source, is at business santa dot com. Subscribe for the next check."),
]
