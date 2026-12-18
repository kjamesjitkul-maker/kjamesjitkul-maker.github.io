# Builds index.html from src/index.template.html: details, builds, timeline, experience, side. Run: python3 src/build.py
import os, re, html, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "assets/shots")

def dims(name):
    with Image.open(os.path.join(SHOTS, name + ".jpg")) as im:
        return im.size

def e(s):
    return html.escape(s, quote=True)

ARROW_OUT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'
ARROW_R = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m0 0-6-6m6 6-6 6"/></svg>'

def link(label, url, primary=False):
    cls = "btn" if primary else "btn ghost"
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener">{e(label)} {ARROW_OUT}</a>'

def fig(name, alt, cap):
    w, h = dims(name)
    return (f'<figure><img src="assets/shots/{name}-t.jpg" data-full="assets/shots/{name}.jpg" '
            f'width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'
            f'<figcaption>{e(cap)}</figcaption></figure>')

def diagram(steps, note):
    lis = []
    for s in steps:
        cls = ""
        if s.startswith("!"):
            cls, s = ' class="key"', s[1:]
        elif s.startswith("~"):
            cls, s = ' class="lock"', s[1:]
        lis.append(f"<li{cls}><span>{e(s)}</span></li>")
    return (f'<div class="shot diagram big" role="img" aria-label="{e(" then ".join(x.lstrip("!~") for x in steps))}">'
            f'<ol class="flow">{"".join(lis)}</ol><p class="note">{e(note)}</p></div>')

def ul(items, cls=None):
    c = f' class="{cls}"' if cls else ""
    return f"<ul{c}>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"

def article(p):
    k = p["key"]
    out = [f'<article class="detail" id="p-{k}" data-title="{e(p["title"])}">']
    badges = "".join(f'<span class="badge{" live" if b.startswith("Live") else ""}">{e(b)}</span>' for b in p.get("badges", []))
    meta = "".join(f"<span>{e(m)}</span>" for m in p.get("meta", []))
    out.append(f'<div class="d-head"><h3 id="t-{k}">{e(p["title"])}</h3><div class="meta">{badges}{meta}</div></div>')
    out.append(f'<p class="d-sub">{e(p["sub"])}</p>')
    if p.get("links"):
        out.append('<div class="d-links">' + "".join(link(l, u, i == 0) for i, (l, u) in enumerate(p["links"])) + "</div>")
    if p.get("diagram"):
        out.append(diagram(*p["diagram"]))
    if p.get("shots"):
        out.append('<div class="no-js-shots">' + "".join(fig(*s) for s in p["shots"]) + "</div>")
    left = []
    for head, keyname in (("The problem", "problem"), ("What I built", "built"), ("How I used AI", "ai"), ("What I learned", "learned")):
        v = p.get(keyname)
        if not v:
            continue
        body = ul(v) if isinstance(v, list) else f"<p>{e(v)}</p>"
        left.append(f"<section><h4>{head}</h4>{body}</section>")
    right = []
    if p.get("honest"):
        right.append(f'<p class="honest"><b>Honest note.</b> {e(p["honest"])}</p>')
    if p.get("numbers"):
        right.append("<h4>In numbers</h4>" + ul(p["numbers"], "facts-list"))
    if p.get("chips"):
        right.append("<h4>Built with</h4>" + ul(p["chips"], "chips"))
    out.append(f'<div class="d-cols"><div>{"".join(left)}</div><aside>{"".join(right)}</aside></div>')
    out.append("</article>")
    return "\n".join(out)

HP = "https://kjamesjitkul-maker.github.io/helloprint-ar-poster/"

PROJECTS = [
dict(key="helloprint", title="See it on your wall: AR for HelloPrint",
  badges=["Live demo"], meta=["December 2026", "Made for this application"],
  sub="A working copy of HelloPrint's poster page with one new feature, Bekijk aan je muur: you see the poster at its real size on your own wall before you order.",
  links=[("Try the live demo", HP), ("Watch the AR simulation", HP + "#ar=sim"), ("Code on GitHub", "https://github.com/kjamesjitkul-maker/helloprint-ar-poster")],
  shots=[
    ("hp-sim", "3D room with a person holding a phone up to a wall; the phone shows the poster hanging there", "AR simulation: a 3D person hangs the poster with a phone. On the phone it shows at its true size, 42 × 59.4 cm."),
    ("hp-photo", "Drawn sample wall with a sideboard; a poster is placed where an A4 sheet was taped", "Wall photo mode, shown with a drawn sample wall: the page finds the A4 sheet by itself, works out the scale and hangs the poster on that spot."),
    ("hp-room", "Living room drawn to scale with a sofa and the poster above it", "Sample room drawn in real centimetres. Drag the poster, compare sizes, add a 1.75 m person for scale."),
    ("hp-3d", "Poster shown in 3D with a QR code to open it on a phone", "3D & AR: scan the QR code and your phone opens the same poster, size and design, ready to hang."),
    ("hp-aim", "Phone in the simulation showing scan points and a frame on the wall", "Tap to hang: the frame on the phone already has the poster's real size before you tap."),
    ("hp-phone", "The wall-photo view on a phone screen", "The same page on a phone: the A4 sheet was found in the sample photo, 97% sure."),
  ],
  problem="Choosing a size is an easy place for a poster order to go wrong. A2 and A1 are just centimetres on a product page, and most people cannot picture 59.4 × 84.1 cm on their own wall. So they guess. A wrong guess turns into a reprint, a support ticket or a customer who does not come back. I study Logistics Engineering, so I look at a web shop the way I look at a supply chain: where does an order go wrong, and what does it cost when it does?",
  built=[
    "Four ways to see the size, one for each situation: a sample room drawn in real centimetres, a photo of your own wall, AR on the phone, and a 3D simulation that explains AR before you try it.",
    "An A4 finder that runs in the browser. You tape an A4 sheet to the wall and take a photo. The page finds the sheet, works out the scale and hangs the poster there. The photo never leaves your phone.",
    "A file check before you order with your own design: is it sharp enough for this size, how much gets cut off, is the orientation right. Each problem has a one-click fix.",
    "A 3D poster built in the browser from the chosen design at the exact size, so there is no 3D file to make for each product.",
  ],
  ai="I built it with Claude Code as my coding partner. I chose what to build, wrote the brief and checked every step on my own iPhone. Most of the code was written by Claude. The README says exactly which part of the demo counts as AI and which does not yet, because for an AI role I think that honesty matters.",
  learned=[
    "How WebAR works on an iPhone (AR Quick Look) and on Android (WebXR), and why each needs its own path.",
    "To find a known shape, an A4 sheet, with plain computer vision before reaching for a model.",
    "To start from one failure point in the order flow, and to write down how I would measure whether the fix pays off.",
  ],
  honest="This is an unofficial concept demo. I am not affiliated with HelloPrint, and nothing can be ordered.",
  numbers=["4 ways to see the size", "12 poster sizes, each at true scale", "7 of 7 drawn test photos passed: 5 sheets measured within 0.4%, nothing found on an empty wall, a question when cabinets looked like A4", "1 day to the first working version"],
  chips=["Claude Code", "three.js", "WebXR", "AR Quick Look", "Computer vision", "GitHub Pages"],
),
dict(key="ar-cv", title="AR CV",
  badges=["Live"], meta=["December 2026"],
  sub="My paper CV has a QR code. Scan it, tap Start AR and point your phone at the page: a 3D copy of the CV lifts off the paper, and you can tap any section to read it up close.",
  links=[("Open the AR CV", "https://kjamesjitkul-maker.github.io/ar-cv/"), ("View it without a camera", "https://kjamesjitkul-maker.github.io/ar-cv/?preview"), ("Code on GitHub", "https://github.com/kjamesjitkul-maker/ar-cv")],
  shots=[
    ("ar-start", "Start screen: Hi, I'm James, with a 3D CV floating on a dark desk", "The start screen, with a button to try it without a camera."),
    ("ar-out", "Simulated phone view: a 3D copy of the CV standing up from the printed page", "A copy comes out of the CV: the phone tracks the printed page and the 3D copy lifts off it."),
    ("ar-side", "Simulated phone view from the side: the 3D copy stays on the page", "Walk round it: the copy stays put on the paper."),
    ("ar-tap", "Simulated phone view: one section of the CV enlarged to read", "Tap a section to read it up close. Tap anywhere to put it back."),
    ("ar-debug", "Debug view with frame rate and tracking numbers over the 3D copy", "The debug view: frame rate, tracking state and camera size over the 3D copy."),
    ("ar-phase0", "Phone check page listing secure connection, camera, WebGL and rendering checks", "Phase 0: a check page that tests the phone before any AR code runs."),
    ("ar-mindmap", "Early concept: a mind map of glowing nodes growing out of two printed CVs", "My first idea was a mind map growing out of the page. I dropped it for a clean copy of the CV."),
  ],
  problem="A paper CV is flat, and a recruiter gives it a few seconds. I wanted the paper itself to show what I can build, without asking anyone to install an app.",
  built=[
    "A web app that recognises the printed CV through the phone camera and anchors a 3D copy to it.",
    "8th Wall tracks the room and the CV together, then fixes the copy in place, so a shaky hand barely moves it. If 8th Wall fails, MindAR takes over by itself.",
    "A no-camera view for desktop readers: the same 3D copy, which you drag to turn.",
    "Tap a section to read it up close, and tap anywhere to put it back.",
    "A check page and a debug view, so I can see on a real phone what works before blaming the code.",
  ],
  ai="I wrote the brief in eight phases, each ending with a test on my iPhone 16. My own tests then changed the plan: I dropped the mind map for a copy of the CV, then asked for a copy that stays still. Claude Code wrote the code. When the 3D copy shook on the page, I asked for numbers, not opinions: a simulation measured the shake, and every fix had to bring that number down.",
  learned=[
    "How image tracking works, and what makes a page easy or hard for a camera to follow.",
    "To measure a problem before fixing it. The shake went from 7.4 to 1.6 pixels per frame in simulation.",
    "To ship in small steps: each change deployed on its own, so I could try it on my phone.",
  ],
  honest="Most screenshots come from a simulated phone camera I use for testing, and they show an earlier version of my CV.",
  numbers=["21 commits on GitHub, 14 to 18 December 2026", "12 of 12 deploys succeeded", "Shake cut from 7.4 to 1.6 px per frame (simulated)", "Tested on my iPhone 16 on 4 days, 15 to 18 December"],
  chips=["three.js", "8th Wall", "MindAR", "TypeScript", "Vite", "GitHub Pages", "Claude Code"],
),
dict(key="mainslides", title="MainSlides",
  badges=["Live"], meta=["November 2026 - now"],
  sub="A presentation app for slides that do things. A slide can run a live website, a 3D scan or a video, and Claude can build a deck from your notes. In my own version the audience also joins by phone with a QR code; in the online app that part is coming soon.",
  links=[("Visit mainslides.com", "https://mainslides.com"), ("Open the app", "https://app.mainslides.com")],
  shots=[
    ("ms-og", "MainSlides: Slides that do things, with a slide and a phone", "MainSlides: keep your slides, add live websites, 3D and video."),
    ("ms-editor", "The editor with slide list, a slide holding a 3D model, and settings", "The editor: a slide with a live 3D model, and the settings for what the audience's phones do."),
    ("ms-website", "A slide that shows a real website inside a laptop frame", "A slide that runs a real website, live on stage."),
    ("ms-board", "Pink slide: Every phone joins the show, with ideas sent from phones", "The room joins in: phones scan the QR code and send ideas straight to the slide. This runs in my own version for now."),
    ("ms-remote", "Phone screen with next slide, previous and next buttons and notes", "The presenter's phone remote, with the next slide and notes."),
    ("ms-ai-dialog", "Dialog: Create a presentation with AI, with notes and slide count", "Create a presentation with AI: Claude is told to use only the notes and facts you give it."),
  ],
  problem="Most slides can only show a picture of the thing you are talking about. I wanted the live thing on the slide, a website, a 3D scan or a dashboard, and I wanted the room to take part from their phones instead of only watching.",
  built=[
    "An editor where a slide can hold a live website, a 3D model or scan, video and PDF pages.",
    "Audience phones: people scan a QR code, follow along and send ideas and questions, while the presenter stays in charge. This works in my own version and is coming to the online app.",
    "A phone remote for the presenter.",
    "AI that builds a deck from your notes, with your own API key. The next feature, Quick rebuild, runs every AI change past code checks, so it cannot add numbers, quotes, links or email addresses that are not already in the presentation. It is built on my Mac, tested so far with simulated Claude answers, and not online yet.",
    "An MCP server with 14 tools, so an AI assistant like Claude can list, build and edit decks directly.",
    "Online on Cloudflare, with its own website, sign-in and privacy page.",
  ],
  ai="MainSlides is the biggest thing I have built with AI. I ran it like a small team: builder agents for each part, a separate agent that only reviews security, and simulated users to test it. I made every product decision and wrote each one down with its reason.",
  learned=[
    "How a real web product goes online: domains, hosting, a database, privacy and security headers.",
    "To measure speed the way a phone sees it. In a test that slows the browser down to a mid-range phone on slow 4G, the website's main content now shows in 1.7 seconds instead of 6.5.",
    "To keep AI honest with code: AI proposes, code checks, a person decides.",
  ],
  honest="The code is private, so there is no repo link. Online, MainSlides has no AI of its own: you add your own API key.",
  numbers=["191 commits in 24 days", "Over 30 test files plus a speed test", "14 MCP tools", "Website, simulated mid-range phone: 6.5 s down to 1.7 s"],
  chips=["TypeScript", "React", "Cloudflare Workers", "D1", "Durable Objects", "MCP", "Claude API", "Claude Code"],
),
dict(key="sales-team", title="An AI sales team for Orbit 3D",
  badges=["Running, draft only"], meta=["December 2026"],
  sub="Seven Claude agents that find local businesses that could use 3D scans, research each one and write a first email in Dutch, in my voice. A rule in code blocks every send until a compliance check passes and I approve it.",
  diagram=(["Find leads", "Research each business", "Draft in my voice", "!Compliance check", "!My approval", "~Send"],
           "Its screens hold real business names and contacts, so here is the flow instead of a screenshot. Send stays locked for now."),
  problem="Orbit 3D is two people. We cannot research hundreds of venues, B&Bs and estate agents by hand, and a careless cold email in the Netherlands can break the law. I wanted the research and the drafting done for me, with the legal check and the final yes kept strict.",
  built=[
    "A Chief of Staff agent and six specialists: lead researcher, account researcher, outreach writer, compliance reviewer, inbox manager and deal desk.",
    "A hook in Claude Code that blocks every email-send tool unless the draft has a PASS from the compliance reviewer, I have approved it, the contact is not on the do-not-contact list and the daily cap allows it.",
    "Checks for Dutch and Belgian rules, including the KvK Non-Mailing-Indicator.",
    "Plain CSV files as the CRM, and a local dashboard built by a script, so refreshing it uses no AI calls.",
    "A daily round: research 25 businesses, draft, check twice, and write me a morning brief.",
  ],
  ai="The whole system is AI agents, and I chose the models by cost: six run on Sonnet, the lead researcher on the cheaper Haiku, and Opus stays out of routine runs. The rules that matter most live in code, not in a prompt. A prompt can be ignored. A hook cannot.",
  learned=[
    "To give each agent one job and only the tools it needs.",
    "To turn legal rules into automatic checks.",
    "To track what each agent costs. I estimate the daily round at about 1.5 to 2.5 million tokens.",
  ],
  numbers=["679 leads across 11 segments", "535 businesses researched", "273 drafts: 60 ready, 188 waiting for a legal basis, 25 blocked", "171 on the do-not-contact list", "870 Google Maps places for about $3.50", "0 emails sent: it runs in draft-only mode"],
  chips=["Claude Code subagents", "Hooks", "Skills", "Sonnet", "Haiku", "Apify", "CSV"],
),
dict(key="audit", title="From paper folder to audit file",
  badges=["Prototype"], meta=["October - December 2026"],
  sub="A tool for a small accounting practice whose clients still hand in paper binders. A camera captures the pages, Claude reads them, plain code checks every number, and the auditor decides what code cannot settle.",
  shots=[
    ("au-overview", "Overview with four cards: Scan, Extract, Check and Audit file", "The workstation: Scan, Extract, Check and Audit file, with the folder passed from station to station."),
    ("au-capture", "Capture station with a camera view and four scorers side by side", "Scan: four scorers work side by side, each keeping the sharpest frame of one page turn, and a registrar puts the pages back in order."),
    ("au-reading", "Extraction station: tiles for pages, readings, checks and items to decide", "Extract: every page is read twice by Claude Haiku, and code compares the two readings."),
    ("au-decide", "Cards for problems such as a column that does not add up or an invoice booked twice", "To decide: the problems code found, each waiting for a person."),
    ("au-workbook", "Summary: 441 amounts read, 34 wrong in the first reading, cost estimate", "A simulated run on fictional pages: 441 amounts, 34 wrong in the first reading, all 34 caught. The costs are estimates."),
    ("au-findings", "Checking station findings such as paid twice and in the bank but not in the books", "Check: code ties the bank, the books, invoices and receipts together."),
    ("au-questions", "Client questions next to the client's reply with matching sentences highlighted", "Audit file: questions to the client, with the sentences that answer them highlighted."),
  ],
  problem="Small businesses still hand their accountants paper: ledgers, invoices, bank statements. Typing it all in is slow, and one wrong number can hide a real problem. I wanted the auditor to flip through a folder in front of a camera and get checked data out, with AI used only where reading is really needed.",
  built=[
    "Version 1 (October): a local Python app in Thai, English and Dutch, with camera capture, Claude reading every page, a rules engine, a review screen with one flag at a time, Word and Excel reports, and 231 automated tests.",
    "Version 2 (December): four connected browser stations, one for each step.",
    "Scan: a camera view that keeps one sharp frame per page, sets aside repeats, spots missing pages and gives every page a serial number.",
    "Extract: Claude Haiku copies each page into data twice. Code lines up the two readings, flags every amount where they differ, and checks sums and running balances.",
    "Check: code ties the bank statements to the books, invoices and receipts, and runs nine checks.",
    "Audit file: client questions and replies, proposed entries and sign-off, sealed with a fingerprint (a hash), so any later change shows up.",
    "A simulator in every app, with fictional pages and planted errors, to measure accuracy and cost.",
  ],
  ai="Both versions were built by directing Claude Code. The split between AI, code and people was my own rule: Claude only reads, code does all the counting and tying, and a person makes every judgement call. In version 2, the reading uses Claude Haiku to keep the cost low.",
  learned=[
    "Reading everything twice and comparing catches AI misreads.",
    "Measure accuracy and cost with planted errors before trusting a model.",
    "A cheap model is enough when code checks its work.",
  ],
  honest="Tested on fictional sample pages with planted errors. It has not been used on real client binders yet, the accuracy figures come from a simulated run, and the demo is private.",
  numbers=["2 versions in 2 months", "231 automated tests in version 1", "Simulated run: 34 of 441 amounts misread first, all 34 caught", "About $0.03 per 24 pages (estimate)"],
  chips=["Python", "JavaScript", "Claude Code", "Claude Haiku", "MCP", "Word and Excel export"],
),
dict(key="orbit3d", title="Orbit 3D",
  badges=["Live"], meta=["September 2026 - now", "Co-founder"],
  sub="The 3D scanning startup I co-founded with Jack Lattery in Breda. We scan buildings and homes by drone and camera, train Gaussian splats and publish them as 3D links you can walk through. I am Co-founder and Head of Operations.",
  links=[("Visit orbit3d.nl", "https://orbit3d.nl/en.html"), ("Walk round a scanned castle", "https://superspl.at/s?id=6270cc96"), ("A scanned windmill", "https://superspl.at/s?id=3f86514a")],
  shots=[
    ("or-block", "Gaussian splat of a city block seen from the air, with the Orbit 3D logo", "A city block in Breda, scanned from the air by drone."),
    ("or-castle", "Aerial 3D scan of a castle surrounded by water and trees", "Bouvigne Castle in Breda as a Gaussian splat."),
    ("or-church", "Aerial 3D scan of a church tower above a town", "A church, scanned by drone."),
    ("or-windmill", "Aerial 3D scan of a windmill among houses", "De Korenbloem windmill."),
    ("or-design", "A living room as a clean 3D model with furniture", "Design mode: a room as a 3D model, with furniture you can swap."),
    ("or-dollhouse", "Dollhouse view of a 3D apartment model from above", "Dollhouse view of a 3D model built from the scan."),
    ("or-dashboard", "Scan library dashboard with cards for each scan", "Our scan library, where scans are uploaded, set up and published."),
    ("or-wording", "Editor showing website screens on the left and the page in the middle", "A wording editor I built so my co-founder could rewrite any text on the site without touching code."),
    ("or-flyer", "A5 flyer: Verander elke ruimte in een interactieve 3D-omgeving", "Our A5 flyer design for estate agents."),
  ],
  problem="Photos and floor plans do not show what a space feels like. Estate agents, venues and B&Bs need a way to let people walk through a place before they visit.",
  built=[
    "Captured drone and 360-camera footage, prepared the frames and trained Gaussian splats: 15 published scenes so far, the largest about 5 million splats.",
    "orbit3d.nl: a scroll story site in Dutch and English that streams the 3D scan live, then shows a 3D model built from the same scan, with a slider between the two.",
    "A design mode: swap furniture from a library of 299 models with real sizes, paint walls and switch lamps.",
    "A scan-to-dollhouse pipeline: Claude, scripts and a separate inspector agent turn a scan into a measured floor plan and then a Blender 3D model, with a quality gate at every step. On the first house, the 3D check found 39 wall, window and door fixes that the floor-plan check had missed.",
    "Our own viewer and dashboard to upload, set up and publish scans.",
    "An MVP test with four survey responses. It gave us a fix list for the next version: faster loading, nothing shown before it is ready, and a short explanation for new visitors.",
    "Print marketing: flyers and business cards.",
  ],
  ai="All the software was built by directing Claude Code. For each round I wrote a spec, let cheaper models build the simple parts and the strongest model the hard parts, then had a separate agent review it and a browser-test agent try it. I also wrote my own Claude skill with the house rules for editing the site.",
  learned=[
    "How 3D streaming works on a phone: level of detail and download budgets.",
    "That speed is a feature. The first site downloaded about 420 MB if you scrolled all the way through; now a phone visit takes about 39 MB.",
    "That interest is not the same as demand. Our MVP test told us what to fix before we ask anyone to pay.",
  ],
  honest="Early stage: we are still testing what customers will pay for.",
  numbers=["15 published 3D scenes", "Largest scene: about 5 million splats", "299 furniture models with real sizes", "Viewer and dashboard: 7 versions in 15 days", "Site data: about 420 MB per full scroll before, about 39 MB per phone visit now"],
  chips=["Gaussian splatting", "Drone capture", "PlayCanvas", "Cloudflare R2", "Claude Code", "Claude skills"],
),
dict(key="house-finder", title="House Finder Breda",
  badges=["Running"], meta=["October 2026 - now"],
  sub="An AI rental agent I built to support a house-hunting service in Breda. It runs on my Mac. Every 15 minutes it checks Breda rental agency sites, has Claude read each new listing and scores it against a client profile's must-haves. It never contacts anyone by itself.",
  diagram=(["Breda agency sites", "New listing", "Haiku reads it", "Free SQL filter", "!Sonnet scores", "Match or close match", "!I decide"],
           "Its screens hold client profiles and agency photos, so here is the flow instead of a screenshot."),
  problem="Rental homes in Breda are gone in hours, and they are spread over dozens of agency sites. I wanted to spot new homes early and judge each one against what a client actually needs, without paying for AI on every page.",
  built=[
    "A scanner with one parser per site that runs every 15 minutes and respects robots.txt and site delays. 22 sites are set up; five of them need a parser fix at the moment. 18 more sites are checked by hand, because of bot blocks, site terms, or pages the scanner cannot read.",
    "Claude Haiku reads only new listings and quotes its evidence. Anything unknown stays empty.",
    "A two-step matcher: a free SQL filter first, then Claude Sonnet scores what is left, with what fits, what is missing and the questions to ask the agency.",
    "A dashboard with profiles, results, source health and AI cost per run, a Re-check with Opus button, and an intake chat whose suggestions only apply after I click.",
    "An option to transcribe an intake call on the Mac itself with whisper.cpp, so the audio never leaves the computer.",
  ],
  ai="I wrote the spec and a brief for a coordinator agent, which ran seven subagents: five builders and two QC agents that only checked the others' work. Every phase went through QC rounds, 29 reports in total. Then three AI agents played a client, me and a note-taker, to test it the way it would really be used.",
  learned=[
    "Use AI only where it adds value: plain code fetches pages and spots changes, AI only reads what is new.",
    "Pick the model by the job: Haiku to read, Sonnet to judge, Opus only on request.",
    "Scraping has rules: robots.txt, site terms and rate limits.",
  ],
  honest="Tested with test profiles so far.",
  numbers=["829 listings seen since 4 October", "2,906 runs and 6,432 AI calls logged", "830 automated tests at handover", "Built in about 2 days"],
  chips=["Python", "FastAPI", "SQLite", "Playwright", "Claude Code (headless)", "whisper.cpp", "launchd"],
),
dict(key="home-server", title="A home AI server",
  badges=["In progress"], meta=["December 2026 - now"],
  sub="My old gaming laptop, a 2018 Acer Predator, now runs headless Ubuntu Server with Claude Code on it, so AI agents can work on it day and night. I am designing a slim 3D-printable case for its bare mainboard, with CAD written by AI.",
  shots=[
    ("hs-open", "3D render of the open case with mainboard, two fans and drive bridge", "Case version 3, open: the mainboard, two fans and a bridge for the drive."),
    ("hs-closed", "3D render of the closed grey case", "Case version 3, closed: 380 × 176 × 25 mm."),
    ("hs-exploded", "Exploded render of the case base on rods", "Exploded view of the base: three slices on steel rods, with the drive bridge and the charger clamp."),
    ("hs-board", "Diagram of the mainboard with screw points and ports", "A map of the mainboard I made from its boardview file, to place every screw."),
    ("hs-layout", "Layout drawing of airflow and port positions", "Where the air goes and where every port comes out."),
    ("hs-beds", "The case parts laid out on print beds", "Print plan: nine parts across the print beds."),
    ("hs-explain", "Terminal text: what the script does and what to type", "Claude explaining a server setup script to me in plain language before I run it."),
    ("hs-bios", "Photo of the laptop's BIOS settings screen", "BIOS settings for Linux: AHCI so the SSD shows up, the F12 boot menu and Wake on LAN."),
    ("hs-ubuntu", "Photo of the laptop screen after the Ubuntu Server install", "Ubuntu Server, installed."),
  ],
  problem="My old laptop was gathering dust, and my Mac has only 8 GB of memory. I wanted a machine that can run AI agents around the clock without keeping my Mac open.",
  built=[
    "Installed Ubuntu Server 26.04 with no desktop, reached from my Mac over SSH.",
    "Set it up to keep running with the lid closed, restart itself after a crash and install updates, with scripts Claude wrote and explained.",
    "Designed the case in four versions: the early ones in OpenSCAD, version 3 with a Blender Python generator. Version 3 is 380 × 176 × 25 mm in nine parts.",
    "Mapped the mainboard from its boardview file, so the 17 screw points line up.",
  ],
  ai="I learned Linux server work by asking Claude to explain each step in plain words before I typed it. The case is CAD written as code: Claude writes the Blender script, I check the renders and the measurements, and we change it together.",
  learned=[
    "Linux basics: SSH, services, watchdogs and updates.",
    "Designing physical parts with AI, and checking them before printing: version 3 has zero non-manifold edges.",
    "Not to print until the board is measured for real.",
  ],
  honest="The case is not printed yet. It waits until I have taken the laptop apart and measured the board.",
  numbers=["Case v3: 380 × 176 × 25 mm", "9 printable parts, about 380 g of PETG", "17 screw points mapped", "4 case versions so far"],
  chips=["Ubuntu Server", "SSH", "Blender Python", "3D printing", "Claude Code"],
),
dict(key="cassian", title="Cassian, my AI assistant",
  badges=["Private tool"], meta=["September 2026 - now"],
  sub="A personal assistant on my phone that connects to my computer at home. I talk to it about ideas, tasks and meetings, and it turns them into notes, calendar slots, invites and short briefs for ideas worth prototyping.",
  diagram=(["I talk to my phone", "Transcript", "!Structured note", "Task", "Calendar slot", "Invite", "Idea brief"],
           "It works on my own calendar, contacts and email, so here is the flow instead of a screenshot."),
  problem="I have more ideas and to-dos than I can keep track of. I wanted to say them out loud once and find them later in the right place: as a task, a calendar slot or a short brief.",
  built=[
    "Voice notes from my phone, sent to an assistant on my computer at home over a private network.",
    "Connections to Google Calendar and Gmail, so it can plan my schedule and send invites.",
    "Short briefs for ideas worth turning into a proof of concept.",
  ],
  ai="Built with Claude Code, with its own Claude skill. The assistant itself is AI: it turns what I say into structured tasks, schedules and briefs.",
  learned=[
    "Connecting an assistant to real tools like a calendar and email.",
    "Reaching a home computer from my phone without opening it to the internet.",
    "To keep a personal tool simple. The parts I use most are voice notes and reminders.",
  ],
  chips=["Claude Code", "Claude skills", "Google Calendar", "Gmail", "Tailscale"],
),
]

BUILDS = [
dict(key="digital-twin", title="Digital Twin x Physical Internet", thumb="dt-pi21",
  line="March 2026 · My first AI-built tool: a research page with a live simulation of five carriers sharing trucks.",
  badges=["Live"], meta=["March 2026", "BUas research"],
  sub="For a research project at BUas, I asked whether a digital-twin simulation could convince trucking companies to share capacity in a Physical Internet network. I built the simulation myself with Claude: five carriers, five depots and twenty customers on one map.",
  links=[("Open the research page", "https://kjamesjitkul-maker.github.io/Digital-Twin-Poster/"), ("Code on GitHub", "https://github.com/kjamesjitkul-maker/Digital-Twin-Poster")],
  shots=[
    ("dt-pi21", "Dark dashboard with a network map of truck routes and carrier statistics", "Mode PI 2.1: trucks pick up return loads on the way back. Load utilisation 60% on 1,181 orders."),
    ("dt-pi3", "The same dashboard in mode PI 3 with a dispatch tab", "Mode PI 3 adds smarter dispatch and en-route interception."),
  ],
  built=[
    "A discrete-event simulation with five cooperation modes, from working alone to full sharing with chained return loads.",
    "An onboarding mode where one carrier compares joining with not joining, on the same orders.",
    "Sliders for fleet and orders, a live log of routing decisions and results per carrier.",
  ],
  ai="I used Claude to structure the literature search, write the simulation code and help with the writing. The research framing and what the results mean were my calls. I went through 27 versions in three days.",
  learned=[
    "Peer reviewers liked the idea and the onboarding mode, but pointed out that I never tested the hypothesis with real carriers and that the data was estimated. They were right.",
    "Being honest about AI use is not the same as being specific about it. I now say exactly what AI did.",
  ],
  honest="Some sections on the page still say Coming soon.",
  numbers=["27 versions in 3 days", "540 lines in the first version, 2,234 in the last", "5 carriers, 5 depots, 20 customers", "5 cooperation modes"],
  chips=["Claude", "React", "SVG", "GitHub Pages"],
),
dict(key="splat-prep", title="Splat prep", thumb="sp-forest",
  line="August - October 2026 · A Claude skill and script that turn drone and 360 footage into clean training images for 3D scans.",
  badges=["Private tool"], meta=["August - October 2026"],
  sub="A Gaussian splat is only as good as the photos it learns from. Splat prep is a Claude skill with a Python script that turns raw drone and 360-camera footage into sharp, well-grouped image sets for training.",
  shots=[("sp-forest", "3D scan of a forest path between tall trees", "A forest scene trained from frames the tool picked out of a 360 video.")],
  built=[
    "A script that groups clips by camera, scores every frame for sharpness and keeps the sharpest one in each window, dropping blurred and duplicate frames.",
    "A 360-video workflow: nine virtual cameras at three tilts, each saved as its own image set.",
    "A capture guide with a table that links each defect in a finished scan back to its cause in the footage.",
  ],
  ai="I wrote it with Claude as a reusable skill, so any Claude session can run my prep workflow. The skill has honesty rules: it must say which numbers are firm and which are rules of thumb.",
  learned=["Data quality decides model quality.", "To package know-how as a reusable AI skill."],
  numbers=["1,102 training images prepared from 6 drone clips", "4,800 frames from 9 virtual cameras in one 360 video"],
  chips=["Python", "Claude skills", "Gaussian splatting", "COLMAP"],
),
dict(key="skills", title="My own Claude skills", thumb=None, mono="S",
  line="May - August 2026 · Four skills that teach Claude my workflows, including one that writes in my voice.",
  badges=["In daily use"], meta=["May - August 2026"],
  sub="A skill is a set of instructions Claude loads when a task needs it. I wrote four, so I do not have to explain the same thing twice.",
  built=[
    "james-voice: how I write, built from my own cover letter and a project report. My AI sales team uses it to draft emails, and I used it to help write this page.",
    "splat-prep: my workflow for preparing footage for 3D scans.",
    "orbit-site: the house rules for editing the Orbit 3D website and embedding 3D scans.",
    "prompt-helper: turns a rough request into a clear brief before the work starts.",
  ],
  learned=["To capture know-how as instructions an AI can follow.", "To write clear trigger descriptions, so the AI uses a skill at the right moment."],
  numbers=["4 skills", "james-voice: 245 lines"],
  chips=["Claude skills", "Prompt design"],
),
dict(key="control-room", title="A control room for my PC's AI", thumb="dm-approval",
  line="November - December 2026 · Run Claude Code on my home PC from anywhere. Risky actions wait for my approval.",
  badges=["Private tool"], meta=["November - December 2026"],
  sub="A desktop and phone app that lets me run Claude Code and AI agent teams on my home PC from anywhere, over a private network. Reading and normal work run by themselves. Deleting, installing, uploading and system changes wait for my OK.",
  shots=[("dm-approval", "Approval card with a command, a warning and Approve and Deny buttons", "An approval card: the command is not on the safe list, and approving is paused because the PC saw a change to my keys.")],
  built=[
    "Screens for chatting with Claude Code on the PC, watching agent teams, running 3D-scan jobs and approving risky actions.",
    "A Get ready checklist before I travel: restart after a power cut, network keys, updates, disk space.",
    "Signed keys and a built-in self-test.",
  ],
  ai="Built with Claude Code. The app itself is a front end for AI agents, so the approval flow mattered more than any feature.",
  learned=["How to reach a computer from anywhere without opening it to the internet.", "To put every risky AI action behind a human yes."],
  numbers=["About 30,800 lines of code", "22 screens", "Self-test: 9 passed, 0 failed"],
  chips=["Electron", "React", "TypeScript", "Claude Code"],
),
dict(key="truss", title="Mini stage truss kit", thumb="tr-overview",
  line="December 2026 · A 1:20 printable stage truss, designed with Claude and fit-tested in simulation first.",
  badges=["Prototype"], meta=["December 2026"],
  sub="A small modular stage truss at 1:20 scale, towers and roof spans, that prints without supports and holds together with filament pins and M3 rods. Claude generated the parts from scripts.",
  shots=[
    ("tr-overview", "Render of a small stage truss with towers and a roof span", "The kit assembled: towers and a roof span."),
    ("tr-exploded", "Render of the truss parts laid out with labels", "Every part, from the shortest segment to the corner block."),
  ],
  built=["10 printable parts with a print and assembly guide.", "A virtual fit test, a slicer check and strength estimates, all before printing."],
  learned=["Getting AI to design printable parts with tolerances.", "To check a design by simulation before spending filament."],
  honest="Simulated only. It is not printed yet.",
  numbers=["10 part designs", "Fit test: 62 pieces assembled, 0 overlaps, 4 planted faults caught", "Strength estimated with a beam model before printing"],
  chips=["Claude", "Blender Python", "STL", "PrusaSlicer"],
),
dict(key="pod", title="Print-on-demand designs", thumb="pod-minimal",
  line="May 2025 · Posters and T-shirts made with AI images: my first work with AI, ten months before my first AI-built software.",
  badges=["Side project"], meta=["May 2025"],
  sub="Before I built software with AI, I made print-on-demand designs with it: car posters styled as old newspapers under my own brand, The Daily Motors Club, minimalist art posters and car T-shirts.",
  shots=[
    ("pod-minimal", "Minimalist poster with red, cream and orange circles and blue curves", "A minimalist art poster, made with ChatGPT images."),
    ("pod-logo", "Round logo: The Daily Motors Club, Car Journal, Classic", "The logo for my car poster series."),
    ("pod-tshirt", "T-shirt design: Pure Driving Joy, a red roadster on a mountain road", "A T-shirt design."),
  ],
  built=["A poster series styled as old newspapers, with articles I wrote myself.", "Art posters and T-shirt designs, prepared as large print files."],
  learned=["How to get a consistent style out of an image model.", "That a print file needs the right size and resolution before anything else."],
  chips=["ChatGPT images", "Print design"],
),
dict(key="finance", title="Household finance tracker", thumb=None, mono="€",
  line="December 2026 · Replaced a household budget spreadsheet with a fast local app. 617 expenses moved over and checked.",
  badges=["Private tool"], meta=["December 2026"],
  sub="A household budget lived in a large Excel workbook. I replaced it with a small local app: quick keyboard entry for expenses, a database underneath, and Excel import and export so nothing is lost.",
  built=["A one-page entry screen with category hotkeys and cash-register style amounts.", "Monthly income and bank balance tracking, with automatic backups."],
  ai="Built with Claude Code in a day. There is no AI inside the app.",
  learned=["To move spreadsheet data into a database and prove the totals still match."],
  honest="It holds real household data, so there is no screenshot.",
  numbers=["617 expenses imported and checked against the workbook totals"],
  chips=["Python", "SQLite", "openpyxl"],
),
]

def build_row(b):
    if b.get("thumb"):
        w, h = dims(b["thumb"])
        th = f'<span class="thumb"><img src="assets/shots/{b["thumb"]}-t.jpg" alt="" width="{w}" height="{h}" loading="lazy" decoding="async"></span>'
    else:
        th = f'<span class="thumb" aria-hidden="true">{e(b["mono"])}</span>'
    when, _, rest = b["line"].partition(" · ")
    return (f'<a class="build" href="#p-{b["key"]}" data-project="{b["key"]}">{th}'
            f'<div><h3>{e(b["title"])}</h3><p><span class="when">{e(when)}</span> {e(rest)}</p></div>{ARROW_R}</a>')

TIMELINE = [
  ("May 2025", "First AI images", "Poster and T-shirt designs for print on demand, made with ChatGPT images. I wrote the newspaper articles on the posters myself.", ["ChatGPT images", "Print design"], False),
  ("January 2026", "AI in logistics", "With a student team, I started researching where AI actually helps a logistics organisation, and how to bring it in.", ["Research", "Process thinking"], False),
  ("March 2026", "My first AI-built tool", "The Digital Twin simulation: 27 versions in three days, and my first site on GitHub Pages. I also wrote my first handover brief, so the next Claude chat could continue where the last one stopped.", ["Claude", "React", "GitHub Pages"], False),
  ("April - July 2026", "Automation and simulation", "Python scripts that update Excel for me, and a smart-warehouse simulation with generated order data for an AI makerspace showcase.", ["Python", "Claude Cowork", "Simulation"], False),
  ("August - September 2026", "3D scanning and Claude Code", "Orbit 3D starts: drone scans, Gaussian splats and Claude skills for my 3D workflow. I moved to Claude Code for bigger builds.", ["Gaussian splatting", "Claude skills", "Claude Code"], False),
  ("October 2026", "My first multi-agent build", "House Finder Breda: Claude runs inside the product, and two reviewer agents checked the work of the builder agents.", ["Multi-agent builds", "Headless Claude", "Automated tests"], False),
  ("November 2026", "A system for working with AI", "Each fact written down in one place, a written reason for every decision, and a second AI that checks the first. MainSlides starts on 25 November.", ["Decision log", "Independent review", "MCP"], False),
  ("December 2026", "Shipping real products", "MainSlides goes online, a Linux server at home, WebAR for my CV and for HelloPrint, and an AI sales team that cannot send without my yes.", ["Cloudflare", "Linux", "WebAR", "Claude API"], True),
]

def timeline_html():
    out = []
    for when, h, p, chips, now in TIMELINE:
        cls = ' class="now reveal"' if now else ' class="reveal"'
        out.append(f'<li{cls}><span class="when">{e(when)}</span><h3>{e(h)}</h3><p>{e(p)}</p>{ul(chips, "chips")}</li>')
    return "\n".join(out)

JOBS = [
  ("PepsiCo Netherlands & Nordics", "PepsiCo First Gen: Logistics Intern", "August 2025 - January 2026", [
    "Designed an EDI-based process that automatically unblocks shipments marked as “blocked” in a 3PL warehouse: a reverse workflow to the existing blocking process.",
    "Used Six Sigma to analyse the root causes of blocked shipments and find ways to reduce them, improving supply chain efficiency.",
  ]),
  ("Student team", "AI in Logistics: research and implementation", "January 2026 - now", [
    "Researching how AI can be used in a logistics organisation, and how to implement it.",
  ]),
  ("Breda University of Applied Sciences", "Deep Dive research: Digital Twin x Physical Internet", "February - April 2026", [
    "Researched how a digital twin can work as an onboarding tool for truck carriers joining the Physical Internet. I built the simulation myself with Claude.",
  ]),
  ("Breda University of Applied Sciences, client project for Werfen", "Optimising field service logistics in the Benelux", "March - June 2025", [
    "Advised Werfen's service and repair department: analysed engineer routing and spare-part availability, and recommended improvements in inventory management, routing and predictive service planning.",
  ]),
  ("Breda University of Applied Sciences", "Degree Programme Committee member", "September 2024 - now", [
    "Represent the student voice in curriculum discussions for the Built Environment and Logistics programmes, and work with staff on improvements.",
  ]),
  ("Logistics Community Brabant (LCB)", "Research project team member", "December 2023 - April 2024", [
    "Analysed crowd flow for a Rammstein concert and the Breda Jazz Festival, and presented recommendations to improve entrance logistics and reduce congestion.",
  ]),
]

def jobs_html():
    out = []
    for org, role, when, items in JOBS:
        out.append(f'<div class="job reveal"><p class="org">{e(org)}</p><h3>{e(role)}</h3><p class="when">{e(when)}</p>{ul(items)}</div>')
    return "\n".join(out)

SIDE = """<div class="block"><h3>Education</h3><p><b>Bachelor in Logistics Engineering</b><br>Breda University of Applied Sciences</p><p><b>10th Grade Diploma</b><br>High school in Northern Michigan, USA</p></div>
<div class="block"><h3>Languages</h3><p><b>Thai</b> native</p><p><b>English</b> C1</p><p><b>Dutch</b> learning</p></div>
<div class="block"><h3>Key qualities</h3><ul class="chips"><li>Self-directed learning</li><li>Problem solving</li><li>Creative thinking</li><li>Process automation</li><li>AI application development</li><li>Prototyping</li></ul></div>
<div class="block"><h3>Tools</h3><p><b>AI:</b> Claude (Claude Code, API, skills, MCP), ChatGPT, Manus</p><p><b>Build:</b> GitHub, Cloudflare, Python, Blender</p><p><b>Office:</b> Excel (advanced), SAP, Microsoft Office</p></div>"""

src = open(os.path.join(ROOT, 'src', 'index.template.html'), encoding='utf-8').read()
details = "\n".join(article(p) for p in PROJECTS + BUILDS)
src = src.replace("<!--DETAILS-->", details)
src = src.replace("<!--BUILDS-->", "\n".join(build_row(b) for b in BUILDS))
src = src.replace("<!--TIMELINE-->", timeline_html())
src = src.replace("<!--EXPERIENCE-->", jobs_html())
src = src.replace("<!--SIDE-->", SIDE)
assert "<!--" not in re.sub(r"<!-- =+.*?=+ -->", "", src), "placeholder left"
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(src)
print("ok", len(src))
