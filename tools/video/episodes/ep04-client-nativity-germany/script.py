EP = 4
CHECKED = "late Nov 2026"
# Episode 4 (client story): every fact is taken from the published story page
# https://businesssanta.com/results/nativity-scenes-shop-seo-germany (published 18 Nov 2026, Christmas 2026 phase added 2 Dec 2026)
# and the client's own Search Console and Shopify screenshots shared by Manav on 1 Dec 2026 (client permission confirmed).
# Client quotes are word for word from that page. Company name only, never a person's name.
# Honesty rule (notes/manav-nativity-client-story-20261201): the Christmas season multiplies sales; SEO is never said to
# have caused the sales figure. No clicks change, no CTR, no link counts. No $149 offer in the video (it ends 10 Dec).

CAPS = [('five point three', '5.3'), ('six point one', '6.1'), ('two hundred thousand', '200,000'), ('a hundred eighty seven thousand', '187,000'),
        ('two hundred seventy three thousand euros', '273,000 euros'), ('forty five hundred', '4,500'), ('twenty twenty five', '2025'), ('twenty twenty six', '2026'),
        ('business santa dot com', 'businesssanta.com'), ('sixty', '60'), ('one hundred', '100'), ('three point one', '3.1'), ('Q four', 'Q4'),
        ('krippenfiguren holz', '"krippenfiguren holz"')]

SCENES = [
 dict(kind="three", bignum=True, title="Christmas comes once a year. Was this shop ready?",
      items=[("5.3", "average Google position in the peak weeks (6.1 a year earlier)"), ("200K", "Google impressions in 28 days, up 7%"), ("273K", "euros in sales, 1 Nov to 1 Dec 2026")],
      cap="Client's Google Search Console (Germany store) and Shopify, late Nov 2026. Story: businesssanta.com/results",
      n="Christmas comes once a year. This shop sells hand carved nativity figures, and in the four weeks before December, "
        "Google showed it two hundred thousand times, at an average position of five point three. "
        "Its sales from November first to December first came to about two hundred seventy three thousand euros. Here's why it was ready before the rush."),
 dict(kind="title",
      n="This is Local Visibility Check, from Business Santa. Today, a real client story, with the dates and the sources on screen.",
      big="Akantus Krippen", sub="Hand carved nativity scenes, three online stores", tag="CLIENT STORY  |  EPISODE 4"),
 dict(kind="three", title="Where they started",
      items=[("3 stores", "Germany, Switzerland and Italy, in two languages"), ("Short season", "Most sales happen between October and December"), ("The goal", "Rank ahead of specialist shops and marketplaces")],
      cap="Source: businesssanta.com/results/nativity-scenes-shop-seo-germany",
      n="Akantus Krippen sells handmade nativity figures from South Tyrol through three online stores, for Germany, Switzerland and Italy. "
        "Most of its sales happen between October and December. "
        "So the goal was clear. Be near the top of Google in all three countries, ahead of specialist competitors and marketplaces, before every Christmas."),
 dict(kind="list", title="What was done, and when",
      rows=[("1", "Full audit, on-page fixes in German and Italian", "Mar to May 2025", ""),
            ("2", "Authority building every week, all 3 stores", "Since May 2025", ""),
            ("3", "Collection content, B2B section, technical clean-up", "Feb to May 2026", ""),
            ("4", "Competitor tracking and AI search", "Jun to Nov 2026", "")],
      n="The work started in March twenty twenty five, with a full audit, then on-page fixes and new page titles in German and Italian. "
        "From May twenty twenty five, authority building every week, across all three stores. "
        "In early twenty twenty six, real content on every collection page, a new section for business buyers, and a technical clean-up. "
        "And from June, monthly competitor tracking and work on AI search."),
 dict(kind="three", bignum=True, title="Before the 2026 season began",
      items=[("5 of 5", "target keywords on page 1 of Google Germany (13 Nov 2026)"), ("#1", "for \"krippenfiguren holz\""), ("3.1x", "AI search impressions in October 2026")],
      cap="Source: businesssanta.com/results/nativity-scenes-shop-seo-germany",
      n="By mid November, before the rush, all five of the client's target keywords were on page one of Google Germany, "
        "with number one for krippenfiguren holz, which means wooden nativity figures. "
        "And impressions in AI search had grown three point one times in October."),
 dict(kind="shot", img="card-gsc-de-2026.jpg", hl=(408, 0, 768, 308), say="Average position 5.3, from 6.1 a year earlier.",
      n="Here is the client's own Search Console for the German store, for the last twenty eight days of November, against the same weeks a year earlier. "
        "Two hundred thousand impressions, up from a hundred eighty seven thousand. "
        "And an average position of five point three, up from six point one. On Google, a lower number is better.",
      cap="Client's Search Console, Germany store, late Nov 2026 (cropped)."),
 dict(kind="shot", img="card-shopify-nov-2026.jpg",
      n="And here are the store's sales, November first to December first, against October. About two hundred seventy three thousand euros. "
        "To be clear, the Christmas season is what multiplies sales like this. What the work did was make sure Google showed this shop near the top, when the demand arrived.",
      cap="Client's Shopify sales, 1 Nov to 1 Dec 2026 (solid) vs 1 to 31 Oct 2026 (dotted). The season drives the rise."),
 dict(kind="quote", title="In the client's own words",
      lines=["\"You are the expert, I trust you.\"  (Aug 2025)", "\"Great Job! ... I really like this approach\"  (Jan 2026)", "\"I think we can be confident for Q4...\"  (Jul 2026)"],
      n="In the client's own words. August twenty twenty five: OK, let's go. You can start. You are the expert, I trust you. "
        "January: Great job. I really like this approach. "
        "And in July: I think we can be confident for Q four if we continue working."),
 dict(kind="shot", img="card-t8-de-shop.jpg",
      n="That July message is here, as the client sent it, on July third, twenty twenty six.",
      cap="The client's own message, 3 July 2026, as shown on the story page."),
 dict(kind="three", title="What made the difference",
      items=[("Months ahead", "Started in March, not in December"), ("Clear targets", "Keywords per country, reported every month"), ("Real readers", "Links only on sites people actually read")],
      cap="Source: businesssanta.com/results/nativity-scenes-shop-seo-germany",
      n="So what made the difference? Timing, first. This shop started in March, so it was already near the top when the Christmas rush hit. "
        "Clear targets for each country and keyword, reported every month. "
        "And links only on sites that real people read."),
 dict(kind="fixes", title="3 things a US holiday seller can do",
      items=["Mark your peak weeks, and start Google work six to nine months before them",
             "Give every product category its own page with real text, named the way shoppers search",
             "This week: set holiday hours and your last order date on Google"],
      n="So, three things a US holiday seller can do. "
        "One. Mark your peak weeks on the calendar, and start the Google work six to nine months before them, not in December. "
        "Two. Give every product category its own page with real text, named the way shoppers search for it. "
        "Three. This week, set your holiday hours and your last order date on Google, so the shoppers searching now get the right answer."),
 dict(kind="cta", title="Free: check your Google profile in 2 minutes",
      url="businesssanta.com/google-profile-score",
      n="Want to know where your business stands before next season? Take our free Google profile score. Twelve yes or no questions, a score out of one hundred, and your fixes in order. "
        "It's at business santa dot com. No sign up needed."),
 dict(kind="end", ask="Subscribe for the next check. Full story: businesssanta.com/results",
      foot="Figures from the client's Google Search Console and Shopify, late Nov 2026, and the story page. Full story: businesssanta.com/results",
      n="This was Local Visibility Check, by Business Santa, powered by SEO Season. "
        "The full story, with every date and source, is at business santa dot com. Subscribe for the next check."),
]
