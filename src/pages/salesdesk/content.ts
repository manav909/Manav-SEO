/* Indi IT sales desk playbook (generic: no lead names or numbers; those live in the database).
   Written from the 22 ad chats read on 16 Dec 2026. The coach task adds new scenarios to the database. */

export const EN_Q: any = "Hi, thanks for reaching out to Indi IT Solutions. What kind of business do you run, and in which city? If you have a website, send the link and I'll send you a free check with the 3 changes that would bring you more calls from Google, Maps and ChatGPT. No website yet? Tell me and I'll show you what one would take.";
export const ES_Q: any = "Hola, gracias por escribirnos. ¿Qué tipo de negocio tienes y en qué ciudad? Así te digo exactamente cómo podemos traerte más llamadas desde Google, Maps y ChatGPT. Si tienes página web, mándame el enlace y te envío una revisión gratis con los 3 cambios más importantes.";
export const AFTER_CALL: any = "Hi, thanks for your time on the call. To follow up, could you send your website link, or your business name and city? I'll send a short free check with the top 3 fixes so you can see exactly what we would do.";
export const THINK: any = [
[
"They are busy, not interested yet",
"Your lead is a roofer on a ladder or a plumber in a truck. They tapped an ad in two seconds. Interest fades in hours. Your first job is not to explain: it is to get one easy answer back."
],
[
"Talk about their business, never ours",
"They care about calls, jobs, slow months and the competitor who shows up first on Google. They don't care about SEO, GEO or AEO. Use their words."
],
[
"One message, one question",
"Short, like a person texting a friend. Never two templates in a row. If your message needs scrolling, it's too long."
],
[
"Diagnose before you prescribe",
"A doctor examines before writing a prescription. Get the business type, city and website, then show 3 real problems on their own site. Andy's chat converted because of this."
],
[
"Proof beats promises",
"Show their own Google or Maps result next to a competitor's. One screenshot of their problem does more than a page of our services."
],
[
"One clear price, the same everywhere",
"The foundation is $350, one time. Never \"starts from $120\" followed by $350: a moving price kills trust."
],
[
"Speed wins, especially in US hours",
"Reply within 5 minutes when it's daytime in the US (about 7:30 pm to 5:30 am India time for the East Coast). Missed calls are returned within 10 minutes."
],
[
"Every chat ends with a next step and a time",
"\"I'll send your check by 3 pm your time\", \"Talk at 11 am Eastern?\" A chat without a next step dies."
],
[
"Honesty is the sales tool",
"Nobody can guarantee page 1. Say who we are, where the team is and what we do guarantee. Never invent results."
],
[
"Let non-buyers go fast and kindly",
"Job seekers, shoppers and sellers get one polite line and the Not a buyer stage. Your time belongs to business owners."
]
];
export const METHOD: any = [
[
"1. Open",
"0 to 5 minutes",
"Get a reply.",
"Thank them and ask one question: what business do you run, and in which city?",
"They told you their business."
],
[
"2. Qualify",
"First hour",
"Know if they can buy.",
"Ask, one at a time: website? How do customers find you now? What do you want more of: calls, bookings, a new website?",
"Business, city, website (or none) and goal known."
],
[
"3. Diagnose",
"Within 2 hours",
"Show the problem on their own site.",
"Free check: city and service pages, titles and headings, schema, Google listing. Send the top 3 issues in plain words, with one screenshot. Offer: \"Want me to walk you through it on a 10-minute call, or send the plan here?\"",
"They replied to the 3 issues or agreed to a call."
],
[
"4. Offer",
"Same day",
"Make yes easy.",
"The $350 foundation: what's included, 3 to 5 days, video walkthrough. One price, one next step.",
"They asked how to pay or what's next."
],
[
"5. Close",
"Within 30 minutes of a yes",
"Get paid and start.",
"Invoice in the same reply as the yes. Ask the payment way they prefer. Give a start date. Ask for the access you need (WordPress, Search Console).",
"Paid, start date set."
],
[
"6. Deliver and grow",
"Days 1 to 30",
"Turn a buyer into a client.",
"Kick-off message, daily progress, video at the end. Then offer the monthly plan, ask for a Google review and a referral.",
"Video delivered, review asked, monthly offer made."
]
];
export const SCORE: any = [
[
"Ad enquiry (they wrote first)",
"+10"
],
[
"Real business confirmed (said so, or a WhatsApp Business profile)",
"+20"
],
[
"Website shared",
"+20"
],
[
"Replied 2 or more times",
"+15"
],
[
"Asked price, scope or \"what's next\"",
"+20"
],
[
"Agreed to a call, or called us",
"+15"
],
[
"Asked for the invoice or how to pay",
"+25"
],
[
"Language mismatch not fixed",
"-10"
],
[
"No reply for 3 days",
"-15"
],
[
"No reply for 7 days",
"-30"
],
[
"Job seeker, shopper, seller or accidental tap",
"= 0"
]
];
export const BANDS: any = [
[
"70 and above",
"Hot",
"Close today: price, invoice, start date."
],
[
"40 to 69",
"Warm",
"Diagnose and offer within the day."
],
[
"15 to 39",
"Cool",
"Re-engage with one question or a call."
],
[
"Below 15",
"Cold",
"Follow-up cadence, then close."
]
];
export const SCN: any = [
{
"k": "open",
"t": "\"Can I get more info on this?\" (the ad's prefilled message)",
"mean": "They tapped the ad. They don't know what they want yet.",
"do": "Don't send a brochure. Ask one question about their business.",
"en": "Hi, thanks for reaching out to Indi IT Solutions! What kind of business do you run, and in which city?",
"es": "¡Hola, gracias por escribirnos! ¿Qué tipo de negocio tienes y en qué ciudad?"
},
{
"k": "open",
"t": "\"What services do you offer?\"",
"mean": "They want to know if we fit them.",
"do": "One line on what we do, then a question.",
"en": "We help local businesses get more calls from Google, Maps and ChatGPT. What's your business, so I can tell you exactly what would help you?",
"es": "Ayudamos a negocios locales a recibir más llamadas desde Google, Maps y ChatGPT. ¿Qué negocio tienes? Así te digo exactamente qué te ayudaría."
},
{
"k": "price",
"t": "\"How much?\" or \"Please quote\" before you've seen their site",
"mean": "Interested, testing whether it's affordable.",
"do": "Give the real price once, then ask for the website so the quote is real.",
"en": "Most local businesses start with our $350 one-time foundation (done in 3 to 5 days). Send me your website and I'll check it first, so you know exactly what you'd get before paying anything.",
"es": "La mayoría empieza con nuestra base de $350, un solo pago, lista en 3 a 5 días. Mándame tu página web y la reviso primero, para que sepas exactamente qué recibes antes de pagar."
},
{
"k": "qualify",
"t": "They send their website",
"mean": "Real interest. This is the moment that converted Andy.",
"do": "Thank them, give a time for the check, ask one more question while you work.",
"en": "Thanks! I'm checking it now and will send you the top 3 issues within the hour. Quick one while I look: which city or area do most of your customers come from?",
"es": "¡Gracias! Ya la estoy revisando y en menos de una hora te mando los 3 problemas principales. Mientras tanto: ¿de qué ciudad o zona vienen la mayoría de tus clientes?"
},
{
"k": "qualify",
"t": "\"I don't have a website\"",
"mean": "A website sale, or a Google listing first.",
"do": "Ask how customers find them now, then offer the right first step.",
"en": "No problem, many of our clients started there. How do customers find you today: Google Maps, referrals, Facebook? Based on that I'll tell you whether a simple website or your Google listing should come first.",
"es": "No hay problema, muchos clientes empezaron así. ¿Cómo te encuentran hoy tus clientes: Google Maps, recomendaciones, Facebook? Con eso te digo si conviene primero una página sencilla o tu perfil de Google."
},
{
"k": "diagnose",
"t": "Sending the free check",
"mean": "Your proof moment.",
"do": "3 issues, plain words, one screenshot, one question at the end.",
"en": "Here's what's holding [business] back on Google right now:\n1. [issue one, in plain words]\n2. [issue two]\n3. [issue three]\nAll three are fixable in 3 to 5 days. Want me to walk you through it on a 10-minute call, or send the plan here?",
"es": "Esto es lo que está frenando a [negocio] en Google ahora mismo:\n1. [problema uno, en palabras sencillas]\n2. [problema dos]\n3. [problema tres]\nLos tres se arreglan en 3 a 5 días. ¿Te lo explico en una llamada de 10 minutos o te mando el plan por aquí?"
},
{
"k": "price",
"t": "\"That's too expensive\"",
"mean": "They don't yet see what one new customer is worth.",
"do": "Ask what one job is worth to them. Don't drop the price; offer to start smaller only if truly needed.",
"en": "Fair question. What's one average job worth to you? If the fixes bring even one extra call a month, the $350 usually pays for itself. If you'd rather start smaller, I can fix the most urgent issue first and you decide after.",
"es": "Buena pregunta. ¿Cuánto vale para ti un trabajo promedio? Si los arreglos te traen aunque sea una llamada más al mes, los $350 normalmente se pagan solos. Si prefieres empezar con algo más pequeño, arreglo primero lo más urgente y tú decides después."
},
{
"k": "trust",
"t": "\"I already have someone doing my SEO\"",
"mean": "Loyal or unhappy: find out which.",
"do": "Be curious, not competitive. Offer a free second opinion.",
"en": "Good to hear. Are you getting calls from Google every week? If you'd like a free second opinion, send the website and I'll tell you honestly what's working and what isn't. No strings.",
"es": "¡Qué bien! ¿Te están llegando llamadas desde Google cada semana? Si quieres una segunda opinión gratis, mándame la página y te digo con honestidad qué funciona y qué no. Sin compromiso."
},
{
"k": "trust",
"t": "\"Can you guarantee page 1 or #1?\"",
"mean": "They've been burned, or they test you.",
"do": "Be honest. Guarantee the work, not Google.",
"en": "Nobody honest can guarantee Google's rankings, and I'd be careful with anyone who does. What I guarantee: every fix done in 3 to 5 days, shown to you on a video, and the before-and-after report.",
"es": "Nadie honesto puede garantizar posiciones en Google, y yo tendría cuidado con quien lo haga. Lo que sí garantizo: todos los arreglos hechos en 3 a 5 días, mostrados en video, y el reporte de antes y después."
},
{
"k": "trust",
"t": "\"Where are you based? Is this legit?\"",
"mean": "Fair worry about paying someone abroad.",
"do": "Tell the truth plainly, then remove the risk.",
"en": "Our team is in India and works US hours for US businesses. Happy to jump on a video call today so you can see who you're working with, and I can send an NDA. You'll see the free check before you pay anything.",
"es": "Nuestro equipo está en la India y trabaja en horario de EE. UU. para negocios de EE. UU. Con gusto hacemos una videollamada hoy para que veas con quién trabajas, y te puedo enviar un acuerdo de confidencialidad. Verás la revisión gratis antes de pagar."
},
{
"k": "close",
"t": "\"Let me think about it\" / \"I'll get back to you\"",
"mean": "One doubt is left. Find it.",
"do": "Ask for the one doubt. Agree a time to talk again.",
"en": "Of course. So I can help you decide: is there one thing you'd want to be sure of before starting? And shall I check back with you on [day]?",
"es": "Claro. Para ayudarte a decidir: ¿hay algo que quieras tener claro antes de empezar? ¿Te escribo de nuevo el [día]?"
},
{
"k": "close",
"t": "\"Okay, what do we need to do?\" (a yes)",
"mean": "This is a yes. Speed now decides the sale.",
"do": "Price, invoice and access list in the same reply, within 30 minutes.",
"en": "Great! Here's the invoice for the $350 foundation. Pay whichever way is easiest and tell me here. We start as soon as it's paid. I'll need: WordPress access and Search Console access (I can set that up if you don't have it). Start date: [date].",
"es": "¡Perfecto! Aquí está la factura de la base de $350. Paga como te sea más fácil y avísame por aquí. Empezamos en cuanto esté pagado. Necesito: acceso a WordPress y a Search Console (lo creo yo si no lo tienes). Fecha de inicio: [fecha]."
},
{
"k": "close",
"t": "Invoice sent, no payment yet",
"mean": "Busy, unsure about the payment way, or a doubt.",
"do": "Check it arrived, offer the payment ways, offer a call. Never pressure.",
"en": "Hi [name], just checking the invoice reached you fine. Pay whichever way is easiest and let me know here. Happy to do a quick call first if you have any questions.",
"es": "Hola [nombre], solo confirmo que te llegó la factura. Paga como te sea más fácil y avísame por aquí. Si tienes dudas, hacemos una llamada rápida."
},
{
"k": "calls",
"t": "\"Call me\" / \"Can we talk?\"",
"mean": "Hot. They want a person.",
"do": "Call within 5 minutes. If you can't, offer two times in their time zone.",
"en": "Sure! I can call you now, or at [time] or [time] your time. Which works?",
"es": "¡Claro! Te puedo llamar ahora, o a las [hora] o [hora] tu hora. ¿Cuál te queda mejor?"
},
{
"k": "calls",
"t": "You missed their call",
"mean": "The hottest signal there is.",
"do": "Call back within 10 minutes, then send this if they don't pick up.",
"en": "Sorry we missed your call! When is a good time to talk today? If it's easier, send your website and city and I'll have a free check ready before we speak.",
"es": "¡Perdón por no contestar tu llamada! ¿A qué hora podemos hablar hoy? Si te es más fácil, mándame tu página y tu ciudad y te tengo lista una revisión gratis antes de hablar."
},
{
"k": "calls",
"t": "After a call",
"mean": "What was said is lost if not written.",
"do": "Two lines in the chat's customer notes (outcome, next step), then this message.",
"en": "Thanks for your time on the call! As we discussed, [next step]. I'll [what you'll do] by [time, their time zone].",
"es": "¡Gracias por tu tiempo en la llamada! Como hablamos, [siguiente paso]. Te [lo que harás] antes de las [hora, su zona horaria]."
},
{
"k": "follow",
"t": "No reply to your first message",
"mean": "Busy. Not a no.",
"do": "Day 1, 3 and 7 (see Follow-ups). Each message different and short.",
"en": "Quick one: what kind of business do you run? I'll tell you in two lines whether we can bring you more calls, and if we can't, I'll say so.",
"es": "Una pregunta rápida: ¿qué tipo de negocio tienes? Te digo en dos líneas si podemos traerte más llamadas, y si no, te lo digo también."
},
{
"k": "follow",
"t": "Read your quote, silent for days",
"mean": "A doubt they haven't said.",
"do": "Ask which doubt it is. Offer to adjust the plan, not the quality.",
"en": "Quick question: is it the price, the timing, or something in the plan? I can adjust the plan to fit.",
"es": "Una pregunta rápida: ¿es el precio, el momento o algo del plan? Puedo ajustar el plan a lo que necesitas."
},
{
"k": "lang",
"t": "They write in Spanish",
"mean": "About 1 in 4 of our leads.",
"do": "Answer fully in Spanish from the first line, never English first, never the roofing template unless they said roofing.",
"en": "(Reply in Spanish using the Spanish script of the same scenario.)",
"es": "¡Hola, gracias por escribirnos! ¿Qué tipo de negocio tienes y en qué ciudad?"
},
{
"k": "lang",
"t": "They send voice notes",
"mean": "They'd rather talk than type.",
"do": "Listen to every note. Reply with 2 typed lines that sum up what they said, then ask your question, or offer a call.",
"en": "Thanks for the voice note! So you [what they said in one line]. Is that right? Want me to call you, or shall I check your website first?",
"es": "¡Gracias por el audio! Entonces [lo que dijeron en una línea], ¿verdad? ¿Te llamo o reviso primero tu página?"
},
{
"k": "other",
"t": "Job seeker",
"mean": "The ad looked like a job to them.",
"do": "One kind line. Stage: Not a buyer.",
"en": "Thanks for writing! We're a marketing company for business owners, so we don't have job openings. Wishing you the best in your search.",
"es": "¡Gracias por escribir! Somos una empresa de marketing para dueños de negocios, así que no tenemos vacantes. Te deseo lo mejor en tu búsqueda."
},
{
"k": "other",
"t": "Shopper confused by the ad (watches, wifi, products)",
"mean": "Not a business owner.",
"do": "One kind line. Stage: Not a buyer.",
"en": "Thanks for writing! We help business owners get more customers online, and we don't sell products. Have a great day!",
"es": "¡Gracias por escribir! Ayudamos a dueños de negocios a conseguir más clientes en internet, y no vendemos productos. ¡Que tengas un buen día!"
},
{
"k": "other",
"t": "Someone selling to us",
"mean": "A vendor.",
"do": "One line, then stop.",
"en": "Thanks, we're all set for now. Have a great day!",
"es": "Gracias, por ahora estamos bien. ¡Que tengas un buen día!"
},
{
"k": "other",
"t": "\"Stop messaging me\" or upset",
"mean": "A clear no.",
"do": "Apologise once, stop, Not a buyer. Never argue.",
"en": "Sorry about that, I won't message again. Have a good day.",
"es": "Disculpa, no te escribo más. Que tengas buen día."
},
{
"k": "other",
"t": "\"Do you also do websites, apps or ads?\"",
"mean": "A bigger sale may be possible.",
"do": "Yes, and find out what they need first.",
"en": "Yes, we build websites and mobile apps too. What do you need first, and is there a deadline?",
"es": "Sí, también hacemos páginas web y aplicaciones. ¿Qué necesitas primero y para cuándo?"
},
{
"k": "other",
"t": "\"Show me results\" / case studies",
"mean": "They need proof from their own kind of business.",
"do": "Send the case study for their trade only, never invent numbers, offer to show a live example on a call.",
"en": "Sure! Here's how we helped a [their trade or closest] business: [case study]. I can also show you a live example on a 10-minute call.",
"es": "¡Claro! Así ayudamos a un negocio de [su rubro o el más parecido]: [caso]. También te puedo mostrar un ejemplo en vivo en una llamada de 10 minutos."
}
];
export const SCK: any = {
"all": "All",
"open": "Opening",
"qualify": "Qualifying",
"diagnose": "Free check",
"price": "Price",
"trust": "Trust",
"close": "Closing",
"calls": "Calls",
"follow": "Follow-ups",
"lang": "Language",
"other": "Not a fit and other"
};
export const FOL: any = [
[
"No reply to the first message",
[
[
"Same day, US daytime",
"The one-question opener (if not sent)"
],
[
"Day 1",
"\"Quick one: what kind of business do you run?\""
],
[
"Day 3",
"What we usually find for local businesses, plus the free check offer"
],
[
"Day 7",
"Last message: \"I'll close your request for now; reply 'check' any time.\" Then stop."
]
]
],
[
"Sent the free check, no reply",
[
[
"Day 1",
"\"Did the 3 points make sense? Happy to show you on a 10-minute call.\""
],
[
"Day 3",
"One extra finding from their site, in one line"
],
[
"Day 7",
"Close politely, door open"
]
]
],
[
"Quote sent, no reply",
[
[
"Day 1",
"\"Any questions on the plan?\""
],
[
"Day 3",
"\"Is it the price, the timing or something in the plan?\""
],
[
"Day 7",
"Close politely, door open"
]
]
],
[
"Invoice sent, not paid",
[
[
"12 hours",
"\"Just checking the invoice reached you fine.\""
],
[
"Day 2",
"Call them; if no answer, offer a quick call by message"
],
[
"Day 5",
"\"Shall I hold your start date, or move it?\""
]
]
],
[
"Missed call from the lead",
[
[
"Within 10 minutes",
"Call back"
],
[
"If no answer",
"The missed-call message, with two call times"
],
[
"Next day",
"Call once more"
]
]
]
];
export const CALL: any = [
[
"1 min",
"Warm up",
"Their name, their business, their city. \"How's business this month?\""
],
[
"3 min",
"Discover",
"How do customers find you now? Roughly how many calls a week? What's one job worth? Who shows up above you on Google? What have you tried?"
],
[
"3 min",
"Show",
"Share your screen: their Google and Maps result, then the 3 issues on their own site."
],
[
"2 min",
"Offer",
"The $350 foundation: what it fixes, 3 to 5 days, the video. One price."
],
[
"1 min",
"Next step",
"\"Shall I send the invoice now so we can start [day]?\" Agree a time if they need to think."
]
];
export const DRILLS: any = [
{
"q": "A new lead writes: \"Can I get more info on this?\" What do you send?",
"o": [
"Our full services list and the free audit offer",
"\"Hi, thanks for reaching out! What kind of business do you run, and in which city?\"",
"\"Please share your website for a free SEO/GEO/AEO audit.\""
],
"a": 1,
"w": "One easy question about their business gets a reply. A list of our services gets read and ignored, which is what happened in 13 of our chats."
},
{
"q": "Before you've seen their site, a lead asks \"How much?\"",
"o": [
"\"Starts from $120 only\"",
"\"Our foundation is $350, one time. Send your website and I'll check it fits before you pay anything.\"",
"\"It depends. Let's get on a call.\""
],
"a": 1,
"w": "Give the real price once and turn it into a reason to send the website. A low teaser price that later becomes $350 breaks trust."
},
{
"q": "\"I already have someone doing my SEO.\"",
"o": [
"\"Ok, thanks!\"",
"\"We're better and cheaper.\"",
"\"Good to hear. Are you getting calls from Google every week? Happy to do a free second opinion.\""
],
"a": 2,
"w": "Curiosity, not competition. Their answer tells you whether they're happy."
},
{
"q": "\"Can you guarantee I'll be #1 on Google?\"",
"o": [
"\"Yes, in 30 days.\"",
"\"Nobody honest can guarantee rankings. I guarantee every fix done in 3 to 5 days, shown on video, with a report.\"",
"\"We'll try our best.\""
],
"a": 1,
"w": "An honest answer with a concrete guarantee wins trust. A false guarantee loses the client later."
},
{
"q": "A lead called you and you missed it. What now?",
"o": [
"Wait for them to call again",
"Call back within 10 minutes, then send the missed-call message",
"Message them tomorrow"
],
"a": 1,
"w": "A lead who calls is the hottest signal. Two of ours called and were never called back."
},
{
"q": "A lead writes \"¡Hola! Quiero más información\".",
"o": [
"The English intro template",
"The roofing template in Spanish",
"\"¡Hola, gracias por escribirnos! ¿Qué tipo de negocio tienes y en qué ciudad?\""
],
"a": 2,
"w": "Spanish from the first line, and a question, not a template for a trade they may not be in."
},
{
"q": "After the free check, the lead says \"Let me think about it.\"",
"o": [
"\"Sure, take your time.\"",
"\"Is there one thing you'd want to be sure of before starting? Shall I check back on Friday?\"",
"\"This price is only for today!\""
],
"a": 1,
"w": "Find the one doubt and agree a time. Fake urgency is dishonest and they can tell."
},
{
"q": "\"Where are you based? How do I know this is legit?\"",
"o": [
"\"We're US based.\"",
"\"Our team is in India and works US hours. Happy to video call today and send an NDA. You see the free check before paying.\"",
"\"Don't worry, we're very good.\""
],
"a": 1,
"w": "Never hide where we are. Remove the risk instead: video call, NDA, proof before payment."
},
{
"q": "A lead read your quote 3 days ago and went silent.",
"o": [
"\"Hello??\"",
"\"Following up!!!\"",
"\"Quick question: is it the price, the timing or something in the plan?\""
],
"a": 2,
"w": "Name the possible doubts so they can answer with one word."
},
{
"q": "Someone writes that they're looking for a job.",
"o": [
"Explain our SEO services anyway",
"One kind line, then mark them Not a buyer",
"Ignore them"
],
"a": 1,
"w": "Kind, fast, done. Your time belongs to business owners."
}
];
export const STEPS: any = {
"invoice": [
"Open the chat and check whether he has replied or paid since the invoice",
"Copy the message below and send it",
"Read the research note below before any call, so you can talk about his business",
"If no reply in 12 hours, call him on WhatsApp; if no answer, send the 'Invoice sent, no payment' script from Scenarios",
"When he pays: stage Paid, then send the kick-off message and ask for WordPress and Search Console access"
],
"hot": [
"Open the chat and tap the contact name: read their business profile (what they do, website, city)",
"Copy the message below; if the profile shows their website, add one line about it",
"Send it",
"When they answer, use Scenarios, Qualifying, then do the free check (Resources) within 2 hours",
"Set the stage to Follow up"
],
"call": [
"Call now from the chat (phone icon)",
"If they pick up, use the 10-minute call on the Calls tab",
"If no answer, copy and send the message below",
"Write 2 lines in the chat's customer notes: outcome and next step",
"Set the stage (Follow up, or Invoice sent if they said yes)"
],
"notes": [
"Ask the person who took this call what was said",
"Write 2 lines in the chat's customer notes: outcome and next step",
"Copy the message below and send it",
"Set the stage to Follow up"
],
"follow": [
"Open the chat; if it shows disappearing messages, turn them off (tap the name, Disappearing messages, Off)",
"Copy the message below and send it",
"If no reply, send day 3 and day 7 from the Follow-ups tab, then stop",
"Set the stage to Follow up"
]
};
export const DONE: any = {
"invoice": "Paid, or a call booked to answer his questions.",
"hot": "They told you their business and website, or the free check is sent.",
"call": "You spoke to them, or the message is sent and a call time offered.",
"notes": "Two lines of notes written and the follow-up sent.",
"follow": "The message is sent and the next follow-up date is set."
};
export const RES: any = [
{
"g": "Send to leads",
"t": "Local search statistics 2027 (45 facts, each linked to its study)",
"u": "https://seoseason.com/research/local-search-statistics",
"w": "When a lead doubts that Google or ChatGPT matters for a local business. Send the link with one line: \"Here's what the latest studies show about how customers find local businesses.\""
},
{
"g": "Send to leads",
"t": "Case study: Roof Service, Home and Construction (PDF, 6 pages)",
"u": "",
"w": "Roofers, home services and construction only, after they've told you their trade. The team already has this file in WhatsApp."
},
{
"g": "Send to leads",
"t": "Case study: Home Service and Construction (PDF, 4 pages)",
"u": "",
"w": "The shorter version, for leads who want a quick look. The team already has this file in WhatsApp."
},
{
"g": "Free check tools",
"t": "Google search, as a customer would",
"u": "https://www.google.com/",
"w": "Search \"[their service] [their city]\" and \"[their service] near me\". Note who shows up and where they are. Screenshot it."
},
{
"g": "Free check tools",
"t": "Google Maps",
"u": "https://www.google.com/maps",
"w": "Search the same words. Are they in the top 3? Do they have reviews, photos, hours, a website link?"
},
{
"g": "Free check tools",
"t": "PageSpeed Insights (speed on phones)",
"u": "https://pagespeed.web.dev/",
"w": "Paste their website. A red mobile score is an easy, visible issue."
},
{
"g": "Free check tools",
"t": "Rich Results Test (schema)",
"u": "https://search.google.com/test/rich-results",
"w": "Paste their website. No LocalBusiness result means Google and AI tools can't read their business details reliably."
},
{
"g": "Free check tools",
"t": "The 3-issue checklist",
"u": "",
"w": "1. City and service pages: does each main service and city have its own page? 2. Titles and headings: does the page title say the service and the city? 3. Schema and Google listing: LocalBusiness schema present, Google listing complete? Pick the 3 biggest, write each in one plain sentence."
}
];
