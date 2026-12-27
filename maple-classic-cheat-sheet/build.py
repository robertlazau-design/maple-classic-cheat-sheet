#!/usr/bin/env python3
"""Builds the Maple Classic Guide into ./public as plain static HTML.
Edit the JSON in ./data, run `python3 build.py`, commit, and Vercel serves ./public.
No dependencies."""
import json, os, re, shutil, html, urllib.parse, hashlib
from datetime import date, datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
SITE = "https://www.mapleclassicguide.com"
NAME = "Maple Classic Guide"
COFFEE = "https://buymeacoffee.com/goldenboypro"  # your Buy Me a Coffee link, e.g. "https://buymeacoffee.com/yourname". Empty = hidden.
COFFEE_GO = "/go/coffee/"  # coffee buttons go through this page so Web Analytics counts the tap as a pageview (custom events need Vercel Pro)
# The tip ask names the next thing players are waiting for. Update it after each patch; past "until" it falls back to the plain ask.
# TIP_ASK sits in every guide's <main>, so any change to what it prints re-dates about 76 pages. Its text is frozen until the Jan 9 pilot
# read-out, and "until" was moved from Dec 31 to Jan 9 so a deploy in early January doesn't swap it by itself. The home page and /events/
# aren't in the pilot, so they show TIP_NOW instead (Dec 27).
TIP_NOW = {"until": "2027-01-05","head": "Next up: Winter Boxes, then the 3rd job test server.", "text": "A coffee helps us keep every date and guide current. The guide has no ads and runs on players."}
TIP_ASK = {"until": "2027-01-09","head": "Next up: King Clang's drops and the Road Home puzzles.", "text": "A coffee helps us fill them in as players find them, and get New Year's ready by Dec 31. The guide has no ads and runs on players."}
TIP_PLAIN = {"head": "No ads. Powered by players.", "text": "If this page helped, a coffee keeps the guide free and updated every patch."}
# "We hear you" bubble: answers a question a player sent through the fix form, on every page until "until" (site.js also checks the date).
# The fix form's email box is optional, so this bubble reaches players who left it blank. Give a new question a new "id": site.js remembers
# the last one each visitor closed (mccs-seen-ask). Set PLAYER_ASK = None to turn it off.
PLAYER_ASK = {"id": "2026-12-04-amethyst", "until": "2026-12-18", "q": "Who drops Amethyst?",
              "a": "Monsters drop Amethyst Ore. Zombie Lupin, Ribbon Pig, Raffle and Skeledog are the most confirmed. Cut it into Amethyst at Arcforge Lv 5.",
              "u": "/crafting/#amethyst", "go": "Show me where"}
# Seasonal look: <html> gets class "maplemas" from "from" to "until" (UTC), set by a tiny <head> script before paint, so it switches
# on and off by itself whenever the site was last deployed. Dec 9 00:00 Pacific to Jan 5 23:59 UTC, when Happyville closes (Dec 9 patch notes).
# ?maplemas=1 previews it in that tab (?maplemas=0 turns it off). Snow and confetti live in src/vendor; site.js starts them. None = off.
SEASON = {"id": "maplemas", "from": "2026-12-09T08:00:00Z", "until": "2027-01-06T00:00:00Z", "event": "Happyville, New Year and Winter Boxes"}
# Most visitors read on a computer next to the game, so walkthroughs and the leveling route can open in a narrow side window. site.js shows it on wide screens only.
POP_BTN = '<p class="pop-row" data-pop-row data-pagefind-ignore hidden><button type="button" class="btn btn-ghost sm" data-pop>⧉ Pop out next to the game</button><span class="muted">Opens this page in a small window you can park beside MapleStory.</span></p>'
CHECKED = "Dec 20, 2026"
CHECKED_ISO = "2026-12-20"
# Pages re-checked since the last patch without a new one (Dec 14: bosses, KPQ). Using it per page keeps the other pages' dates honest.
RECHECKED = "Dec 14, 2026"
DATA_NOTE = "Patch notes through Dec 17 (v3.1.0) and launch data"
PRIVACY_UPDATED = "Dec 9, 2026"  # the privacy policy's own date: change it only when the policy text changes, not with CHECKED
WEB3FORMS_KEY = os.environ.get("WEB3FORMS_KEY", "").strip()  # set in Vercel > Settings > Environment Variables; empty = feedback opens an email instead

def load(n):
    with open(os.path.join(ROOT, "data", n)) as f:
        return json.load(f)

JOBS = load("jobs.json"); TIERS = load("tiers.json"); EXP = load("exp.json"); UPDATES = load("updates.json"); CRAFT = load("crafting.json"); LEV = load("leveling.json"); SEC = load("secrets.json"); IMG = load("images.json"); DIR = load("directions.json"); PRICES = load("prices.json")
API = "https://maplestory.io/api/GMS/83"

e = lambda s: html.escape(str(s if s is not None else ""), quote=True)

SHORTHAND = {"MG": "Magic Guard", "IMR": "Improved MP Recovery", "MMI": "Max MP Increase", "MA": "Magic Armor", "EB": "Energy Bolt",
             "PB": "Poison Breath", "PS": "Power Strike", "SB": "Slash Blast", "IHR": "Improved HP Recovery", "MHI": "Max HP Increase",
             "PKB": "Power Knockback", "FA": "Final Attack"}
GLOSSARY = {"STR": "Strength", "DEX": "Dexterity", "INT": "Intelligence", "LUK": "Luck", "AP": "Ability Points: 5 per level, put into stats",
            "SP": "Skill Points, put into skills", "HP": "Health", "MP": "Mana", "ACC": "Accuracy", "ATK": "Attack",
            "WDEF": "Weapon Defense", "EHP": "Effective HP (how much damage you can take)", "NX": "Nexon cash currency", "EXP": "Experience",
            "AoE": "Hits several monsters at once", "Lv": "Level", "PQ": "Party quest", "KPQ": "Kerning City Party Quest", "FM": "Free Market",
            "F/P": "Fire/Poison Wizard", "I/L": "Ice/Lightning Wizard", "NPC": "A character you talk to: shops, quests and job advancement",
            "UTC": "World time. US Pacific is 7 hours behind (8 hours from Nov 1)", "PDT": "US Pacific time", "mesos": "MapleStory's money",
            "respawn": "How long until it shows up again"}
_GLOSS_RE = re.compile(r"\b(" + "|".join(sorted(GLOSSARY, key=len, reverse=True)) + r")(?=\b|\d)")

def gloss(html_text):
    """Wrap game shorthand in <abbr> so a tap or hover explains it. Skips scripts and tag attributes."""
    parts = re.split(r"(<script.*?</script>|<[^>]+>)", html_text, flags=re.S)
    seen = set()
    for i, part in enumerate(parts):
        if part.startswith("<h2"):
            seen.clear()  # explain each term once per section, so a tap is never far away
        if not part or part.startswith("<"):
            continue
        def sub(m):
            k = m.group(1)
            if k in seen: return k
            seen.add(k)
            return f'<abbr title="{GLOSSARY[k]}">{k}</abbr>'
        parts[i] = _GLOSS_RE.sub(sub, part)
    return "".join(parts)

def glossary_fixes(html_text):
    """<summary> and the chip links are flex rows, so an <abbr> inside one splits the text into spaced-out pieces.
    Keep summary text in one span, and leave links plain: a tap there should follow the link, not explain a word."""
    html_text = re.sub(r"<summary>(?!<span)(.*?)</summary>",
                       lambda m: f"<summary><span>{m.group(1)}</span></summary>" if "<abbr" in m.group(1) else m.group(0), html_text, flags=re.S)
    return re.sub(r"(<a\b[^>]*>)(.*?)(</a>)", lambda m: m.group(1) + re.sub(r"</?abbr[^>]*>", "", m.group(2)) + m.group(3), html_text, flags=re.S)

def tidy(s):
    """Small copy fixes on research text before it reaches readers."""
    s = str(s)
    s = s.replace(" Don't promise readers a route to 100.", "")
    s = re.sub(r"\(inference(, verify)?\)", "(our estimate)", s)
    s = s.replace("(MeowDB)", "").replace("  ", " ").replace(" -> ", " → ")
    for short, full in SHORTHAND.items():
        s = re.sub(r"\b" + short + r"\b", full, s)
    return s.strip()

def conf(c):
    c = (c or "medium").lower()
    label = {"high": "Confirmed", "medium": "Likely", "low": "Unconfirmed"}.get(c, c)
    why = {"high": "Several Classic sources agree.", "medium": "One Classic source, or partly our estimate. Could still change.",
           "low": "Not verified yet, or not in the game yet."}.get(c, "How sure we are")
    return f'<span class="chip c-{e(c)}" title="{why}">{label}</span>'

SOURCE_NAMES = {"meowdb.com": "NiaMeowDB", "metaroad.gg": "Metaroad", "mapleclassic.wiki": "Classic Wiki", "maplestorywiki.net": "MapleStory Wiki",
                "maplestory.quest": "maplestory.quest", "maplestoryguide.wiki": "maplestoryguide.wiki", "nexon.com": "Nexon"}

def srcs(s):
    if not s: return ""
    items = s if isinstance(s, list) else [x.strip() for x in str(s).split(";")]
    groups = {}
    for u in items:
        u = u.strip()
        if not u.startswith("http"): continue
        host = re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
        groups.setdefault(SOURCE_NAMES.get(host, host), []).append(u)
    if not groups: return ""
    out = []
    for name, urls in groups.items():
        if len(urls) == 1:
            out.append(f'<a href="{e(urls[0])}" rel="nofollow noopener" target="_blank">{e(name)}</a>')
        else:
            nums = " · ".join(f'<a href="{e(u)}" rel="nofollow noopener" target="_blank">{i + 1}</a>' for i, u in enumerate(urls))
            out.append(f"{e(name)} ({nums})")
    return f'<p class="src">Source{"s" if sum(map(len, groups.values())) > 1 else ""}: {", ".join(out)}</p>'

def _img(src, alt, cls):
    return f'<img class="{cls}" src="{src}" alt="{e(alt)}" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">'
FLYERS = {2300100, 5300100}  # Stirge, Malady: no "stand" pose, only "fly"
def mob_src(i):
    return f"{API}/mob/{i}/render/{'fly' if i in FLYERS else 'stand'}"
def mob_img(name, cls="sprite"):
    i = IMG["mobs"].get(name)
    return _img(mob_src(i), name, cls) if i else ""
def npc_img(i, name, cls="sprite"):
    return _img(f"{API}/npc/{i}/render/stand", name, cls)
def map_img(i, name):
    return f'<figure class="mini">{_img(f"{API}/map/{i}/minimap", name + " minimap", "mm")}<figcaption>{e(name)}</figcaption></figure>'
def mobs_in(text, n=3):
    found = []
    for name in sorted(IMG["mobs"], key=len, reverse=True):
        if re.search(r"(?<![A-Za-z.])" + re.escape(name) + r"(?![a-z])", text) and not any(name in f for f in found):
            found.append(name)
    order = sorted(found, key=lambda m: text.find(m))
    return order[:n]
def secret_img(name):
    for k, v in IMG["secrets"].items():
        if name.startswith(k) or k in name:
            parts = []
            if v.get("mob"): parts.append(mob_img(v["mob"]))
            if v.get("npc"): parts.append(npc_img(v["npc"][0], v["npc"][1]))
            fig = map_img(v["map"], name.split(" (")[0]) if v.get("map") else ""
            return f'<div class="pics">{fig}<div class="sprites">{"".join(parts)}</div></div>'
    return ""

LEAF = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="var(--maple)" d="M16 2l2.6 5.4 4.2-2-1 5.6 5.2-1.6-2.6 4.6 4.6 1.6-6 3.6 1.4 3.2-6.2-1.2.4 6.8h-5.2l.4-6.8-6.2 1.2 1.4-3.2-6-3.6 4.6-1.6L5 9.4l5.2 1.6-1-5.6 4.2 2z"/><path stroke="var(--ink)" stroke-width="1.6" d="M16 12v18" fill="none"/></svg>'
# Header logo: the same leaf plus an outline copy, so it can draw itself on the first page of a visit (see .lg-line in style.css)
_LEAF_D = "M16 2l2.6 5.4 4.2-2-1 5.6 5.2-1.6-2.6 4.6 4.6 1.6-6 3.6 1.4 3.2-6.2-1.2.4 6.8h-5.2l.4-6.8-6.2 1.2 1.4-3.2-6-3.6 4.6-1.6L5 9.4l5.2 1.6-1-5.6 4.2 2z"
LEAF_DRAW = (f'<svg viewBox="0 0 32 32" aria-hidden="true"><path class="lg-fill" fill="var(--maple)" d="{_LEAF_D}"/>'
             f'<path class="lg-line" pathLength="1" d="{_LEAF_D}"/><path stroke="var(--ink)" stroke-width="1.6" d="M16 12v18" fill="none"/></svg>')
# Sound switch (header). Game sounds stay off until the visitor turns them on; the choice is saved as mccs-sfx.
SFX_BTN = ('<button class="sfx-btn" type="button" data-sfx aria-pressed="false" aria-label="Game sounds" title="Game sounds (off)">'
           '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path class="off" d="M16 9.5l5 5M21 9.5l-5 5"/>'
           '<path class="on" d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/></svg></button>')
# Seasonal header extras (shown only while html.maplemas is set): a Santa hat on the logo, the snow switch (mccs-snow) and a string of lights
MM_HAT = ('<svg class="mm-hat" viewBox="0 0 30 22" aria-hidden="true"><path d="M3 16C5 8 11 2.5 19.5 3c3.5.3 6 2.4 7 5.5L26 15z" fill="#d9453a"/>'
          '<path d="M19.5 3c3 .6 5.3 2.6 6.4 5.4" fill="none" stroke="#a8301f" stroke-width="1.2"/><rect x="1.5" y="13.5" width="25.5" height="6" rx="3" fill="#f6f1ea"/>'
          '<circle cx="26.5" cy="8.5" r="3.1" fill="#f6f1ea"/></svg>')
SNOW_BTN = ('<button class="snow-btn" type="button" data-snow aria-pressed="true" aria-label="Snow" title="Snow (on)">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5v19M3.8 7.25l16.4 9.5M3.8 16.75l16.4-9.5M9.5 4.2 12 6.2l2.5-2M9.5 19.8l2.5-2 2.5 2"/></svg></button>')
# Phones have no room in the header row, so the snow switch sits in the More sheet there
SNOW_SHEET = ('<button class="snow-btn sheet" type="button" data-snow aria-pressed="true" title="Snow (on)">'
              '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5v19M3.8 7.25l16.4 9.5M3.8 16.75l16.4-9.5M9.5 4.2 12 6.2l2.5-2M9.5 19.8l2.5-2 2.5 2"/></svg>Snow</button>')
MM_LIGHTS = '<div class="mm-lights" aria-hidden="true">' + "<i></i>" * 36 + "</div>"
MM_TREE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l3.2 5H13l4 6h-3l4.2 6H5.8l4.2-6H7l4-6H8.8z"/><path d="M12 19.5v2.5"/></svg>'

def season_js():
    """<head> script: adds the season class to <html> before paint (by date, or ?maplemas=1 / =0 for this tab)."""
    if not SEASON: return ""
    ms = lambda s: int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000)
    sid = SEASON["id"]
    return (f'<script>(function(){{var o=null;try{{var q=/[?&]{sid}=([01])/.exec(location.search);if(q)sessionStorage.setItem("mccs-season",q[1]);'
            f'o=sessionStorage.getItem("mccs-season")}}catch(e){{}}var n=Date.now();if(o==="1"||(o!=="0"&&n>={ms(SEASON["from"])}&&n<{ms(SEASON["until"])}))'
            f'document.documentElement.classList.add("{sid}")}})();</script>\n')

LEAVES = '<div class="leaves" aria-hidden="true">' + "".join(
    f'<i style="right:{r}%;top:{t}px;--s:{sz}px;--rot:{rot}deg"></i>' for r, t, sz, rot in
    [(4, 70, 54, -20), (14, 150, 40, 25), (25, 60, 34, 10), (9, 290, 62, -35), (22, 250, 44, 40), (33, 360, 36, -10), (3, 470, 48, 15), (18, 520, 38, -25), (30, 180, 30, 55)]) + "</div>"
HOUSE = '<svg class="house" viewBox="0 0 120 110" aria-hidden="true"><path fill="currentColor" d="M60 4C28 4 6 24 6 46c0 6 4 9 10 9h88c6 0 10-3 10-9C114 24 92 4 60 4z"/><rect x="26" y="55" width="68" height="48" rx="10" fill="currentColor"/><rect x="50" y="70" width="20" height="33" rx="10" fill="#fff" opacity=".5"/></svg>'
LEAF_SM = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 2l2.6 5.4 4.2-2-1 5.6 5.2-1.6-2.6 4.6 4.6 1.6-6 3.6 1.4 3.2-6.2-1.2.4 6.8h-5.2l.4-6.8-6.2 1.2 1.4-3.2-6-3.6 4.6-1.6L5 9.4l5.2 1.6-1-5.6 4.2 2z"/></svg>'

NAV = [("/", "Home"), ("/events/", "Events & patches"), ("/happyville/", "Happyville"), ("/roadmap/", "Roadmap"), ("/leveling/", "Leveling guide"), ("/jobs/", "Builds"), ("/tier-list/", "Tier list"), ("/bosses/", "Bosses"), ("/party-quest/", "KPQ"), ("/quests/", "Quests"), ("/citizenship/", "Citizenship"), ("/money-making/", "Mesos"), ("/prices/", "Price check"), ("/free-market/", "Market"), ("/crafting/", "Crafting"), ("/job-advancement/", "Job up"), ("/guilds/", "Guilds"), ("/secrets/", "Secrets"), ("/classic-rules/", "Rules")]

MORE_EMOJI = {"/guilds/": "🛡️", "/happyville/": "🎄", "/roadmap/": "🧭","/events/": "📰", "/citizenship/": "🏠", "/free-market/": "🏪", "/leveling/": "🗺️", "/jobs/": "⚔️", "/tier-list/": "🏆", "/bosses/": "👑", "/party-quest/": "🎟️", "/quests/": "📜", "/money-making/": "💰", "/prices/": "🔎",
              "/crafting/": "⚒️", "/job-advancement/": "⬆️", "/secrets/": "🤫", "/classic-rules/": "📏"}

# Top bar: five menus instead of 17 links. Every page in NAV should appear in exactly one group.
# Dec 2: News folded into Events, and the two tools moved onto the pages they serve (EXP calculator → /leveling/#exp, scroll simulator → /classic-rules/#scrolls).
NAV_GROUPS = [
    ("News", [("/events/", "Events & patch notes", "What's on, patch notes, key dates"), ("/happyville/", "Happyville", "The Christmas event, to Jan 5"), ("/roadmap/", "Roadmap", "What's out and what's next"), ("/updates/", "What's new", "Changes to this guide")]),
    ("Leveling", [("/leveling/", "Leveling guide", "Where to train, plus the EXP calculator"), ("/quests/", "Quests", "Best quests by level"), ("/party-quest/", "KPQ", "Party quest: every answer and combo"), ("/bosses/", "Bosses", "Respawn timers and drops")]),
    ("Classes", [("/jobs/", "Builds", "AP and SP for all 10 jobs"), ("/tier-list/", "Tier list", "Best class for how you play"), ("/job-advancement/", "Job up", "1st and 2nd job tests")]),
    ("Mesos", [("/prices/", "Price check", "What it's worth + the money farms"), ("/money-making/", "Mesos", "What sells and what to keep"), ("/free-market/", "Market", "Shops, prices and scams"), ("/crafting/", "Crafting", "What each profession needs"), ("/citizenship/", "Citizenship", "Grades, perks and housing")]),
    ("More", [("/guilds/", "Guilds", "Make one, grow it, get an emblem"), ("/secrets/", "Secrets", "Hidden maps and jump quests"), ("/classic-rules/", "Rules", "How Classic works, scroll simulator")]),
]

def nav_html(cur):
    out = ""
    for label, items in NAV_GROUPS:
        here = any(h == cur for h, _, _ in items)
        links = "".join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}><span class="dd-e" aria-hidden="true">{MORE_EMOJI.get(h, "✨")}</span><span><b>{e(t)}</b><small>{e(d)}</small></span></a>' for h, t, d in items)
        out += f'<details class="dd"{" data-here" if here else ""}><summary>{label}</summary><div class="dd-menu">{links}</div></details>'
    return out

LAUNCHED = "2026-10-19"  # first commit and first updates.json entry
PUBLISHED = {"/guilds/": "2026-12-09", "/happyville/": "2026-12-09", "/quests/the-road-home/": "2026-12-09", "/roadmap/": "2026-12-09"}  # pages newer than launch
UNDATED = {"/", "/about/", "/privacy/", "/updates/", "/404"}  # pages that get no Article dates
PUBLISHER = {"@type": "Organization", "name": NAME, "url": SITE + "/", "logo": {"@type": "ImageObject", "url": f"{SITE}/icon-512.png"}}  # Google's Article check wants publisher.logo (Dec 12 audit)

def page(path, title, desc, body, crumbs=None, schema=None, side_extra="", hero="", extra_ld=None):
    """extra_ld: more JSON-LD objects to add after the page's own schema, e.g. a FAQPage next to a walkthrough's Article."""
    if len(title) > 60:
        print(f"WARNING: {path} title is {len(title)} characters (max 60, Google cuts the rest): {title}")
    canon = SITE + path
    sect = "/jobs/" if path.startswith("/jobs/") else "/quests/" if path.startswith("/quests/") else path
    nav = nav_html(sect)
    bc = ""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "alternateName": "MapleStory Classic Guide", "url": SITE + "/", "inLanguage": "en", "publisher": PUBLISHER},
          {"@context": "https://schema.org", **PUBLISHER, "logo": f"{SITE}/icon-512.png", "description": "A free, no-ads fan guide to MapleStory Classic World."}] if path == "/" else []
    if crumbs:
        bc = '<nav class="crumbs" aria-label="Breadcrumb">' + " › ".join(f'<a href="{h}">{e(t)}</a>' if h else e(t) for h, t in crumbs) + "</nav>"
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": SITE + h} if h else {})} for i, (h, t) in enumerate(crumbs)]})
    art = lambda s: {**s, "description": desc, "image": f"{SITE}/og.png", "datePublished": PUBLISHED.get(path, LAUNCHED), "dateModified": "__DATEMOD__",
                     "author": PUBLISHER, "publisher": PUBLISHER, "mainEntityOfPage": canon, "inLanguage": "en"}
    if schema and schema.get("@type") == "Article":
        schema = art(schema)
    if schema: ld.append(schema)
    if path not in UNDATED and not (schema and schema.get("@type") == "Article"):
        # Every guide carries its dates, so Bing and Google show when it last changed (hub pages showed "Oct 20" before Dec 9).
        ld.append(art({"@context": "https://schema.org", "@type": "Article", "headline": title}))
    ld += extra_ld or []
    tabs = [("/", "M3.5 11 12 4l8.5 7v8.5a1 1 0 0 1-1 1H15v-6H9v6H4.5a1 1 0 0 1-1-1z", "Home"),
            ("/leveling/", "M9 4.5 3.5 6.5v13l5.5-2 6 2 5.5-2v-13l-5.5 2zM9 4.5v13M15 6.5v13", "Grind"),
            ("/jobs/", "M14.5 3.5h6v6L10 20l-6-6zM7 11l6 6M3.5 20.5l3-3", "Builds"),
            ("/tier-list/", "M8 3.5h8V9a4 4 0 0 1-8 0zM8 5.5H5a3 3 0 0 0 3 4.5M16 5.5h3a3 3 0 0 1-3 4.5M12 13v4M8.5 20.5h7M10 17h4", "Tiers"),
            ("/events/", "M4.5 6.5h15v13h-15zM4.5 10.5h15M8.5 4v4M15.5 4v4M8 14h2M14 14h2M8 17h2", "Events")]
    cur = sect
    tabbar = "".join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>{t}</a>' for h, d, t in tabs)
    in_more = cur not in [h for h, _, _ in tabs]
    tabbar += f'<button type="button" class="tb-more" data-more aria-expanded="false" aria-controls="more-sheet"{" aria-current=page" if in_more else ""}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 4.5h6v6h-6zM13.5 4.5h6v6h-6zM4.5 13.5h6v6h-6zM13.5 13.5h6v6h-6z"/></svg>More</button>'
    more = "".join(f'<p class="more-sec">{label}</p><nav class="more-grid" aria-label="{label}">' +"".join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}><span aria-hidden="true">{MORE_EMOJI.get(h, "✨")}</span>{t}</a>' for h, t, _ in items) + "</nav>" for label, items in NAV_GROUPS)

    ldtxt = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in ld)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="max-image-preview:large">
<meta property="og:type" content="{"article" if schema and schema.get("@type") == "Article" else "website"}"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Maple Classic Guide: MapleStory Classic builds, leveling and secrets">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#120a05">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/nunito-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/pixelify-mcg.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script>try{{if(!sessionStorage.getItem("mccs-drawn")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){{document.documentElement.classList.add("draw-logo");sessionStorage.setItem("mccs-drawn","1")}}}}catch(e){{}}</script>
{season_js()}<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js"></script>
<script defer src="/_vercel/speed-insights/script.js" data-sample-rate="0.5"></script>
{ldtxt}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="frame">{LEAVES}
<header class="site-h"><div class="wrap">
<a class="brand" href="/"><span class="lg">{LEAF_DRAW}{MM_HAT if SEASON else ""}</span><span>Maple Classic <span>Guide</span></span></a>
<nav class="nav" aria-label="Main">{nav}</nav>
<button class="search-btn" type="button" data-search aria-label="Search the guide"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M16.5 16.5L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg><span>Search</span><kbd>/</kbd></button>{SFX_BTN}{SNOW_BTN if SEASON else ""}
</div>{MM_LIGHTS if SEASON else ""}</header>
{hero}
<div class="wrap">
<div class="layout{" has-side" if side_extra else ""}">
<main id="main"{"" if path in NO_INDEX else " data-pagefind-body"}>{_pf_skip(bc)}{glossary_fixes(gloss(body))}{_pf_skip(tipjar(path))}{_pf_skip(feedback(path))}</main>
<aside class="side" aria-label="Sidebar"><div class="sticky">{side_extra}</div></aside>
</div></div>
<footer class="site-f"><div class="wrap">
<a class="brand" href="/">{LEAF}<span>Maple Classic <span>Guide</span></span></a>
<nav aria-label="Footer">{"".join(f'<a href="{h}">{t}</a>' for h, t in NAV)}<a href="/updates/">What's new</a><a href="/about/">About &amp; sources</a><a href="/privacy/">Privacy</a></nav>
{coffee_btn()}<p>Unofficial fan site. Not affiliated with or endorsed by NEXON. MapleStory © NEXON. Data checked {CHECKED} ({DATA_NOTE}); we re-check after every patch. <a href="mailto:robertlazau@gmail.com?subject=Maple%20Classic%20Guide%20fix">Spotted a mistake? Tell us</a>.</p>
<p>Game sprites and minimaps © Nexon, loaded from <a href="https://maplestory.io" rel="nofollow noopener">maplestory.io</a>. Built by <a href="https://www.robertlazau.com">Golden Boy Productions</a>.</p>
</div></footer>
</div>
<nav class="tabbar" aria-label="Quick nav">{tabbar}</nav>
<div class="more-sheet" id="more-sheet" hidden><div class="more-box" tabindex="-1" role="dialog" aria-modal="true" aria-label="All guides"><p class="more-h"><b>All guides</b>{SNOW_SHEET if SEASON else ""}<button type="button" class="search-x" data-more-close aria-label="Close menu">Close</button></p>{more}</div></div>
<div class="search" id="search" hidden><div class="search-box" role="dialog" aria-modal="true" aria-label="Search">
<input id="q" type="search" placeholder="Try: assassin, mushmom, level 35, scrolls" autocomplete="off" aria-label="Search the guide"><button type="button" class="search-x" data-close aria-label="Close search">Esc</button>
<ul id="hits" role="listbox"></ul></div></div>{ask_data(path)}
<script src="/site.js" defer></script>
</body>
</html>"""

def coffee_btn(big=False):
    if not COFFEE: return ""
    return f'<a class="coffee{" big" if big else ""}" href="{COFFEE_GO}" target="_blank" rel="noopener nofollow">☕ Buy me a coffee</a>'

def tip_ask(ask=None):
    ask = ask or TIP_ASK
    return ask if TODAY <= ask["until"] else TIP_PLAIN

def ask_data(path):
    """The "We hear you" bubble's data (src/site.js shows it once per visitor). Empty once PLAYER_ASK is None or past its date."""
    if not PLAYER_ASK or path in NO_INDEX or TODAY > PLAYER_ASK["until"]: return ""
    data = json.dumps(PLAYER_ASK, ensure_ascii=False).replace("</", "<\\/")
    return f'\n<script type="application/json" id="ask-data">{data}</script>'

def build_go():
    """/go/coffee/: a pass-through page. Web Analytics records the visit, then it forwards to Buy Me a Coffee."""
    if not COFFEE: return
    d = os.path.join(OUT, "go", "coffee")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Off to Buy Me a Coffee | {NAME}</title><meta name="robots" content="noindex, nofollow">
<meta http-equiv="refresh" content="3;url={COFFEE}"><meta name="theme-color" content="#120a05"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#120a05;color:#f5e9d8;font:17px/1.5 system-ui,sans-serif;text-align:center;padding:24px}}a{{color:#f0a24a}}</style>
<script>var gone=false;function go(){{if(gone)return;gone=true;location.replace({json.dumps(COFFEE)})}}setTimeout(go,2500);window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js" onload="setTimeout(go,500)" onerror="go()"></script>
</head><body><p>☕ Thanks! Taking you to Buy Me a Coffee…<br><a href="{COFFEE}" rel="noopener">Tap here if nothing happens</a></p></body></html>
""")

def _pf_skip(s):
    """Keep a block out of the full-text search index."""
    return re.sub(r"^<(\w+)", r"<\1 data-pagefind-ignore", s, count=1) if s else s

NO_INDEX = {"/404", "/privacy/"}

def stamp():
    return f'<p class="stamp" data-pagefind-ignore><b>✓ Checked {CHECKED}</b><span>{DATA_NOTE}. Tags show how sure we are: {conf("high")} {conf("medium")} {conf("low")}</span></p>'

def job_title(name):
    """People search "cleric stats" and "warrior skill guide", not "AP & SP"."""
    for t in (f"{name} Build Guide: MapleStory Classic Stats & Skills", f"{name} Build: MapleStory Classic Stats & Skills"):
        if len(t) <= 60: return t
    return f"{name}: MapleStory Classic Stats & Skills"

LASTMOD_FILE = os.path.join(ROOT, "data", "lastmod.json")
LASTMOD = json.load(open(LASTMOD_FILE)) if os.path.exists(LASTMOD_FILE) else {}
LASTMOD_SEEN = {}

def _live_lastmod():
    """On Vercel, read the fingerprints the last production deploy published at /lastmod.json, so a page keeps its date
    unless its <main> really changed, even when data/lastmod.json wasn't refreshed by a local build. Per page, the newer record wins."""
    if not os.environ.get("VERCEL"): return
    try:
        import urllib.request
        with urllib.request.urlopen(urllib.request.Request(SITE + "/lastmod.json", headers={"User-Agent": "maple-build"}), timeout=8) as r:
            live = json.loads(r.read().decode())
    except Exception as ex:
        print(f"NOTE: the live /lastmod.json wasn't read ({ex}), so dates come from data/lastmod.json")
        return
    kept = 0
    for k, v in live.items():
        if isinstance(v, dict) and v.get("h") and v.get("d") and v["d"] >= LASTMOD.get(k, {}).get("d", ""):
            LASTMOD[k] = {"h": v["h"], "d": v["d"]}
            kept += 1
    print(f"Dates: {kept} pages compared against the live site's /lastmod.json")
_live_lastmod()
try:
    TODAY = datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
except Exception:  # no time zone data on the build machine
    TODAY = date.today().isoformat()

def page_date(path, text):
    """Date this page last changed, judged by a hash of its <main> content."""
    m = re.search(r"<main\b.*?</main>", text, re.S)
    main = re.sub(r'data-fb-key="[^"]*"', "", m.group(0) if m else text)  # the form key differs between local and Vercel builds
    h = hashlib.sha256(main.encode()).hexdigest()[:16]
    old = LASTMOD.get(path)
    d = old["d"] if old and old["h"] == h else TODAY
    LASTMOD_SEEN[path] = {"h": h, "d": d}
    return d

def human_date(iso):
    """2026-12-19 → Dec 19, 2026 (the site's usual date style)."""
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d:%b} {d.day}, {d.year}"

def write(path, text):
    d = page_date(path, text)  # hashed with the placeholders still in, so filling them in never changes the date
    text = text.replace("__DATEMOD_HUMAN__", human_date(d)).replace("__DATEMOD__", d)
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(text)

ALLJOBS = [(c, j) for c in JOBS["classes"] for j in c["jobs"]]

PATHFINDER = "https://meowdb.com/msclassic/pathfinder"

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]

def _squash(stops):
    """Ant Tunnel I, Ant Tunnel II, Ant Tunnel III -> Ant Tunnel I–III, so long walks stay readable."""
    out = []
    for x in stops:
        base, _, num = x.rpartition(" ")
        if out and num in ROMAN and out[-1][2] is not None and out[-1][0] == base and ROMAN.index(num) == out[-1][2] + 1:
            out[-1][2] = ROMAN.index(num)
        else:
            out.append([base, num, ROMAN.index(num)] if (base and num in ROMAN) else [x, None, None])
    return [b if n is None else (f"{b} {n}" if ROMAN.index(n) == hi else f"{b} {n}–{ROMAN[hi]}") for b, n, hi in out]

def go_html(name, lead="", tip=True):
    """Map-by-map walk from the nearest town (checked with NiaMeowDB's Pathfinder), plus a link to see each step on a minimap."""
    d = DIR["maps"].get(name)
    if not d: return ""
    stops = [d["from"]] + d["via"] + [name]
    hops = len(stops) - 1
    show = [stops[0]] + _squash(stops[1:-1]) + [name]
    arrow = '<span class="go-a" aria-hidden="true">›</span>'
    path = arrow.join(f'<span class="go-s{" town" if i == 0 else ""}{" dest" if i == len(show) - 1 else ""}">{e(x)}</span>' for i, x in enumerate(show))
    f, t = d["pf"].split("-")
    walk = "It's right outside town." if hops == 1 else f"{hops} maps from town."
    tip = f' <span class="go-tip">{e(d["tip"])}</span>' if tip and d.get("tip") else ""
    return f'''<div class="go"><p class="go-h">🧭 {lead}Start in <b>{e(d["from"])}</b>. {walk}{tip}</p><p class="go-path">{path}</p><a class="go-link" href="{PATHFINDER}?from={f}&amp;to={t}" target="_blank" rel="noopener">See every step on a minimap (NiaMeowDB) ↗</a></div>'''

def route_go(text, n=2):
    """Directions for the first n maps named in a route entry that we have a walk for."""
    names = {k: k for k in DIR["maps"]}; names.update(DIR["alias"])
    hits = sorted((text.find(k), -len(k), k) for k in names if k in text)
    taken, out = [], []
    for pos, neg, k in hits:
        span = (pos, pos - neg)
        if any(a <= span[0] and span[1] <= b for a, b in taken): continue  # inside a longer name we already used
        dest = names[k]
        if dest in out: continue
        taken.append(span); out.append(dest)
    seen, html = set(), []
    for i, k in enumerate(out[:n]):
        t = DIR["maps"][k].get("tip")
        html.append(go_html(k, "" if i == 0 else "Or: ", t not in seen))
        seen.add(t)
    return "".join(html)

BEST_NAMES = {"warrior": "Warriors", "magician": "Magicians", "cleric": "Clerics", "bowman": "Bowmen", "thief": "Thieves",
              "magician (ice)": "Ice/Lightning Wizards", "party": "parties"}
def and_list(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
def best_for(tags):
    """bestFor ["all", "cleric"] reads as "good for everyone, best for Clerics"."""
    names = [BEST_NAMES.get(t, t) for t in (tags or []) if t != "all"]
    if not names: return ""
    return ("good for everyone, best for " if "all" in tags else "best for ") + and_list(names)
def fmt_exp(n):
    if n >= 1e9: return f"{n / 1e9:.1f}B"
    if n >= 1e6: return f"{n / 1e6:.1f}M"
    if n >= 1e4: return f"{round(n / 1e3)}k"
    return f"{n:,}"
def band_exp(lo, hi):
    """EXP to go from level lo to level hi."""
    return sum(EXP["toNext"][lo - 1:hi - 1])
def stats_at(at, lv):
    """Base stats at a level from a build's checkpoints [[level, stat1, stat2], ...]; same math as statsAt() in site.js."""
    for p, q in zip(at, at[1:]):
        if p[0] <= lv <= q[0]:
            f = (lv - p[0]) / (q[0] - p[0])
            return round(p[1] + f * (q[1] - p[1])), round(p[2] + f * (q[2] - p[2]))
    return None

def route_li(r):
    cls = "future" if "Nov 18" in r["map"] or "from Nov" in r["map"] else ("wall" if r["from"] >= 80 else "")
    band = "b1" if r["from"] < 30 else "b2" if r["from"] < 60 else "b3" if r["from"] < 80 else "b4"  # level band color (style.css)
    cls = f"{cls} {band}".strip()
    # EXP bar: the fill runs from level 1 to where this spot starts; the bright segment is this spot's own range
    xpbar = (f'<span class="xpbar" aria-hidden="true"><b style="width:{r["from"]}%"></b>'
             f'<i style="left:{r["from"]}%;width:{max(1, r["to"] - r["from"])}%"></i></span>')
    lv = f'{r["from"]}–{r["to"]}'
    best = best_for(r.get("bestFor"))
    xp = f'<small data-tip="EXP to go from level {r["from"]} to {r["to"]}">{fmt_exp(band_exp(r["from"], r["to"]))} EXP</small>'
    sprites = "".join(mob_img(m) for m in mobs_in(r.get("monsters", "")))
    mm = next((v for k, v in IMG["routeMaps"].items() if k in r["map"]), None)
    pics = f'<div class="pics">{map_img(mm, tidy(r["map"]).split(" / ")[0].split(" (")[0]) if mm else ""}<div class="sprites">{sprites}</div></div>' if (sprites or mm) else ""
    go = route_go(r["map"])
    # "Too crowded?" backups: [map, why] pairs from leveling.json. Channel-hopping comes first; these are for when every channel is full.
    alts = r.get("crowded") or []
    crowd = (f'<span class="crowd"><b>Too crowded?</b> Change channel first. Still packed? Try '
             + "; or ".join(f'<b>{e(m)}</b> ({e(tidy(w))})' for m, w in alts) + ".</span>") if alts else ""
    return f'''<li class="{cls}" id="lv-{r["from"]}-{r["to"]}" data-from="{r["from"]}" data-to="{r["to"]}"{" data-all" if "all" in (r.get("bestFor") or []) else ""} data-best="{e("|".join(r.get("bestFor") or []))}"><span class="lv">Lv {lv}{xp}</span>{xpbar}{pics}
<span class="map">{e(tidy(r["map"]))} {conf(r.get("confidence"))}</span>
<span class="sub">{e(r.get("region",""))} · {e(r.get("monsters",""))} (lv {e(r.get("monsterLevel",""))}){" · " + e(best) if best else ""}</span>
<span class="tip">{e(tidy(r.get("tip","")))}</span>{crowd}{go}</li>'''

def build_home():
    route = sorted([r for r in LEV["route"]], key=lambda r: ("Nov 18" in r["map"], r["from"], r["to"]))
    fdata = {"route": [{"from": r["from"], "to": r["to"], "map": tidy(r["map"]), "monsters": r.get("monsters", ""), "monsterLevel": r.get("monsterLevel", ""), "confidence": r.get("confidence", "medium"),
                        "region": r.get("region", "").replace("Victoria Island - ", ""), "mm": next((v for k, v in IMG["routeMaps"].items() if k in r["map"]), None),
                        "opens": "2026-11-18T16:00:00Z" if "Nov 18" in r["map"] else None,
                        "alt": next((m for m, _ in r.get("crowded") or [] if m not in r["map"]), None),  # first "Too crowded?" backup that isn't already in the spot's own name
                        "best": r.get("bestFor") or [], "who": and_list([BEST_NAMES.get(t, t) for t in r.get("bestFor") or [] if t != "all"] or ["everyone"]),
                        "sprites": [IMG["mobs"][m] for m in mobs_in(r.get("monsters", ""), 2)]} for r in route],
             "gloss": {k: GLOSSARY[k] for k in ("AP", "SP", "STR", "DEX", "INT", "LUK", "HP", "MP")},
             "classes": [{"id": c["id"], "name": c["name"], "npc": c["firstJob"]["npc"], "town": c["firstJob"]["town"], "sprite": IMG["classNpc"][c["id"]][0],
                          "jobs": [j["id"] for j in c["jobs"]], "start": JOBS["creation"]["classes"][c["id"]]["stats"]} for c in JOBS["classes"]],
             "jobs": {j["id"]: {"name": j["name"], "cls": c["id"], "weapon": j["weapon"], "play": tidy(j["playstyle"]), "adv": {"test": tidy(j["advancement"]["test"])},
                                 "apSummary": tidy(j["ap"]["summary"]), "ap": [tidy(x) for x in j["ap"]["steps"]], "at": j["ap"].get("at"), "atStats": j["ap"].get("atStats"), "sp1": [tidy(x) for x in j["sp"]["firstJob"]], "sp2": [tidy(x) for x in j["sp"]["secondJob"]]} for c, j in ALLJOBS},
             "fits": {j["id"]: [c["id"], j["id"]] + (["magician (ice)"] if j["id"] == "il-wizard" else []) for c, j in ALLJOBS},
             "tagNames": BEST_NAMES,
             "api": API}
    cards = [("/leveling/", "🗺️ Leveling guide", "Where to train at every level, 1 to 100, and how long each level takes.", "mob/1210103"),
             ("/jobs/", "⚔️ Builds", "AP + SP for all 10 jobs. Resets cost 7,000 NX, so don't wing it.", "npc/1012100"),
             ("/tier-list/", "🏆 Tier list", "Best class for grinding, bossing, parties or your first run.", "npc/1022000"),
             ("/crafting/", "⚒️ Crafting", "What to keep for each profession, and where it drops. Stop vendoring Iron Ore.", "npc/1022003"),
             ("/bosses/", "👑 Bosses", "Every boss, its respawn timer and what it drops. Mano to Jr. Balrog.", "mob/6130101"),
             ("/party-quest/", "🎟️ KPQ", "Kerning PQ answers and every combo, so your party never stalls.", "npc/9020000"),
             ("/quests/", "📜 Quests", "The quests worth doing at every level, and the ones to skip.", "npc/1012101"),
             ("/prices/", "🔎 Price check", "What's it worth? One tap to live prices, plus the best money farms right now.", "npc/9030000"),
             ("/money-making/", "💰 Mesos", "What sells, what to keep and the quests that pay the most.", "npc/1052102"),
             ("/events/", "📰 Events & patch notes", "What's on now, every patch in plain words, and the dates that matter.", "npc/9010000"),
             ("/roadmap/", "🧭 Roadmap", "Every update so far and what Nexon has lined up next, from 3rd job to new continents.", "npc/9000069"),
             ("/citizenship/", "🏠 Citizenship", "Henesys or Kerning? Every grade, the donation items and how to get a house.", "npc/1012113"),
             ("/free-market/", "🏪 Market", "Sell fast, price right and dodge the classic trade scams.", "npc/9030000"),
             ("/job-advancement/", "⬆️ Job up", "Who to talk to at 10 and 30, and how the marble test works.", "npc/1032001"),
             ("/guilds/", "🛡️ Guilds", "Make a guild, grow it to 200 and get an emblem. Every cost, new on Dec 9.", "npc/2010007"),
             ("/secrets/", "🤫 Secrets", f'{len(SEC["secrets"])} hidden maps, jump quests and boss rooms.', "mob/1210101"),
             ("/classic-rules/", "📜 Rules", "Scroll odds (with a free scroll simulator), the EXP wall, crafting and mesos.", "mob/1110100")]
    musts = ["Finish every Maple Island quest before you take the boat. It's one-way.",
             "Taxi to your job town while you're still a Beginner. It's 90% off.",
             "Plan your AP and SP. Fixing a mistake costs 7,000 NX.",
             "Carry a Return Scroll. There's no cab back out of the Ant Tunnel.",
             "Buy Orange Potions or Lemons for MP, not Blue Potions. Better value."]
    cast = [("mob", 210100, "mob", 10, 20, 2.4, .4), ("mob", 1210102, "mob", 38, 10, 2.3, .9), ("mob", 100101, "mob", 70, 24, 2.8, 1.3),
            ("npc", 1022000, "npc", 2, 58, 1.9, 0), ("npc", 1032001, "npc", 27, 50, 1.6, .6), ("npc", 1012100, "npc", 49, 58, 1.9, 1.1), ("npc", 1072003, "npc", 72, 56, 2.0, 1.6)]
    castimg = "".join(f'<img src="{API}/{kind}/{i}/render/stand" alt="" loading="eager" referrerpolicy="no-referrer" onerror="this.remove()" style="left:{left}%;top:{top}%;--k:{k};--d:{d}s">' for _, i, kind, left, top, k, d in cast)
    hero = f'''<section class="hero"><div class="wrap">
<div class="hero-copy">{HOUSE}<p class="kicker" data-launch>Classic World · live now</p><h1>MapleStory Classic <br>Guide</h1>
<p class="sub">Pick your class. Get your build, your grind spot and the secrets. That's it.</p>
<div class="btns"><a class="btn btn-primary" href="#run">Start here {LEAF_SM}</a><button class="btn btn-ghost" type="button" data-search>Search anything</button></div>
{stamp()}</div>
<div class="cast" aria-hidden="true">{castimg}</div>
</div></section>'''
    # Seasonal card (CSS shows it only while html.maplemas is set). Kept out of the search index, since it's hidden most of the year.
    mm_card = _pf_skip(f'<section class="mm-card" aria-labelledby="mmh">{MM_TREE}<div><h2 id="mmh">Happyville is open</h2>'
                       '<p>Decorate the tree with up to 6 friends, find the lost Rudolph and trade snowballs for Magic Christmas Socks. '
                       "Rooney in Ellinia gets you in, and it runs until Jan 5 (3:59 PM PST).</p></div>"
                       '<a class="btn btn-primary" href="/happyville/">The Happyville guide →</a></section>\n') if SEASON else ""
    classes = "".join(f'<button type="button" class="cls" data-cls="{e(c["id"])}" aria-pressed="false"><img src="{API}/npc/{IMG["classNpc"][c["id"]][0]}/render/stand" alt="" referrerpolicy="no-referrer" onerror="this.remove()"><b>{e(c["name"])}</b></button>' for c in JOBS["classes"])
    # News bar: New Year's leads until it ends (site.js hides anything with data-dl once its data-left date passes), then the patch bar under it
    # shows again. style.css keeps the patch bar hidden while the New Year's one is up, so there's only ever one.
    body = f'''<a class="newsbar nb-first" data-dl href="/happyville/#newyear"><span class="nb-dot" aria-hidden="true"></span><b>New Year's event, Dec 30 (4 PM PST) to Jan 1: free fireworks, and +27 fame for 100,000 mesos</b><span hidden data-left="2027-01-01T23:59:00Z"></span><span>The guide →</span></a>
<a class="newsbar" href="/events/#p2026-12-17"><span class="nb-dot" aria-hidden="true"></span><b>Dec 17 patch: The Road Home needs 75 Glowing Dust, Darkwood hits softer</b><span>Patch notes →</span></a>
{mm_card}{deadline_bar()}
<section class="run" id="run" aria-labelledby="runh">
<h2 id="runh">Your run</h2>
<p class="step"><span>1</span>Pick your class</p><div class="classes" role="group" aria-label="Class">{classes}</div>
<p class="step"><span>2</span>Pick your job</p><div class="jobs" id="jobchips" role="group" aria-label="Job"></div>
<p class="step"><span>3</span>Your level</p>
<div class="lvl"><button type="button" class="lv-btn" data-step="-1" aria-label="Level down">−</button><output id="lvout">1</output><button type="button" class="lv-btn" data-step="1" aria-label="Level up">+</button>
<input id="lv" type="range" min="1" max="100" value="1" aria-label="Level"></div>
<div class="result" id="finder-out" aria-live="polite"></div>
<script type="application/json" id="finder-data">{json.dumps(fdata).replace("</", "<\\/")}</script></section>
<script type="application/json" id="wn-data">{json.dumps(whatsnew_data(), ensure_ascii=False).replace("</", "<\\/")}</script>
<h2>Don't be that guy</h2><ol class="musts">{"".join(f"<li>{e(m)}</li>" for m in musts)}</ol>
{tipjar_box("big", TIP_NOW) if COFFEE else ""}
<h2>Everything else</h2><div class="grid tiles">{"".join(f'<a class="card" href="{h}"><div class="icon">{_img(f"{API}/{ic}/render/stand", "", "")}</div><h3>{t}</h3><p>{d}</p></a>' for h, t, d, ic in cards)}</div>
<div class="facts" style="margin-top:28px"><div><b>Lv 100</b><span>Level cap</span></div><div><b>1st + 2nd job</b><span>3rd job planned for 2027</span></div><div><b>Victoria Island</b><span>Plus Maple Island; no Ossyria yet</span></div><div><b>7,000 NX</b><span>Per AP or SP reset</span></div></div>
<details style="margin-top:20px"><summary>What's different in Classic (60-second version)</summary><ul>{"".join(f"<li>{e(tidy(x))}</li>" for x in JOBS["classicChanges"][:8])}</ul></details>'''
    write("/", page("/", "MapleStory Classic Guide: Leveling, Builds & Secrets (2026)",
                    "MapleStory Classic World guide: pick your class and level, then get your build, where to train, quests and events. All 10 jobs, free and no ads.", body, hero=hero))

def build_leveling():
    route = sorted(LEV["route"], key=lambda r: (r["from"], r["to"]))
    regions = "".join(f'<tr><td data-th="Region"><b>{e(r["region"])}</b></td><td data-th="Status">{e(r["status"])}</td><td data-th="Notes">{e(tidy(r["notes"]))}</td></tr>' for r in LEV["regionsAvailable"])
    lv_lines = lambda n: "".join(f'<li><b>Lv {a if a == b else f"{a}–{b}"}:</b> {e(tidy(t))}</li>' for a, b, t in n["lines"])
    notes = f'<p>{e(tidy(LEV["classIntro"]))}</p>' + "".join(
        f'<details id="class-{e(n["job"])}"><summary>{e(n["class"])}</summary><p>{e(tidy(n["note"]))} {conf(n.get("confidence"))}</p><ul>{lv_lines(n)}</ul>{srcs(n.get("source"))}</details>'
        for n in LEV["classNotes"])
    tips = "".join(f'<li>{e(tidy(t["tip"]))}</li>' for t in LEV["tips"])
    more = [("/party-quest/", "🎟️ KPQ from level 21", "Grab 3 friends. Half a level a run in your low 20s, and every answer's on the page.", "npc/9020000"),
            ("/quests/", "📜 Quests worth doing", "Free EXP and gear by level, plus the ones to skip.", "npc/1012101"),
            ("/bosses/", "👑 Bosses and timers", "Where each boss spawns, how to walk there and when it's back.", "mob/6130101")]
    body = f'''<h1>MapleStory Classic Leveling Guide: Where to Train, Level 1 to 100</h1>
<p class="lede">Tell us your level. We'll show you the spot, how to walk there map by map, and what to hit. Want to know how long a level takes? Try the <a href="#exp">EXP calculator</a>.</p>
{stamp()}{POP_BTN}
<div class="lvpick" id="quick"><label for="pick-lv">I'm level</label><div class="pick-row"><input id="pick-lv" type="number" inputmode="numeric" min="1" max="100" placeholder="23" aria-describedby="pick-out"><button type="button" class="btn btn-primary" id="pick-go">Show me where</button></div><p class="pick-out" id="pick-out" aria-live="polite">Or tap a level range below.</p></div>
<div class="jump" role="group" aria-label="Jump to level">{"".join(f'<a href="#lv-{r["from"]}-{r["to"]}">{r["from"]}–{r["to"]}</a>' for r in route if not (r["from"] == 39 and r["to"] == 60))}</div>
<p class="callout warn" style="margin:4px 0 16px"><b>Heads up:</b> Classic is Maple Island and Victoria Island only for now. Monsters top out around level 75, so the last stretch to 100 is a long grind.</p>
<h2 id="route">The route</h2><ol class="route">{"".join(route_li(r) for r in route)}</ol>
<p class="go-credit">Routes checked with <a href="{PATHFINDER}" target="_blank" rel="noopener">NiaMeowDB's Pathfinder</a> on {e(DIR["checked"])}. Tap "See every step" to see where each portal sits.</p>
<p class="callout" style="margin-top:12px">📈 Past 55? <a href="#endgame">Level 60 and beyond</a> has the best maps, a hit-chance checker and the EXP math.</p>
{exp_calc_html()}
<h2 id="class">Training by class</h2>{notes}
<h2 id="more">Also worth your time</h2><div class="grid tiles">{"".join(f'<a class="card" href="{h}"><div class="icon">{_img(f"{API}/{ic}/render/stand", "", "")}</div><h3>{t}</h3><p>{d}</p></a>' for h, t, d, ic in more)}</div>
{endgame_html()}
<h2 id="tips">Tips that save you time</h2><ul>{tips}</ul>
<details id="map" style="margin-top:20px"><summary>What's in the game right now</summary><table class="tbl" style="margin-top:10px"><thead><tr><th>Region</th><th>Status</th><th>Notes</th></tr></thead><tbody>{regions}</tbody></table></details>'''
    # Bing (Dec 4): "leveling guide" and "training guide" are this page's top searches, so the title and H1 lead with them.
    write("/leveling/", page("/leveling/", "MapleStory Classic Leveling Guide: Training Spots 1–100",
                             "MapleStory Classic leveling and training guide: type your level and get the best spot, the monsters there and the walk from town, map by map. Lv 1 to 100.", body,
                             crumbs=[("/", "Guide"), (None, "Leveling")],
                             schema={"@context": "https://schema.org", "@type": "Article", "headline": "MapleStory Classic Leveling Guide: Training Spots 1–100"}))

def mage_pick_html():
    MP = JOBS["magicianPick"]
    names = {j["id"]: j["name"] for c, j in ALLJOBS}
    rows = "".join(f'<tr><td data-th="Job"><a href="/jobs/{e(r["job"])}/"><b>{e(names[r["job"]])}</b></a><span class="show-sm" style="margin-top:4px">{e(r["pick"])}</span></td><td data-th="Solo"><span class="g g-{r["solo"].lower()}">{e(r["solo"])}</span></td><td data-th="Bossing"><span class="g g-{r["boss"].lower()}">{e(r["boss"])}</span></td><td data-th="Party"><span class="g g-{r["party"].lower()}">{e(r["party"])}</span></td><td data-th="1st character"><span class="g g-{r["first"].lower()}">{e(r["first"])}</span></td><td data-th="Pick it if" class="hide-sm">{e(r["pick"])}</td></tr>' for r in MP["rows"])
    return f'''<h3 id="which-magician" style="margin-top:18px">Which Magician? F/P vs I/L vs Cleric 🔮</h3><p class="muted">{e(MP["intro"])} <a href="/tier-list/">Full tier list →</a></p>
<table class="tbl compact grades"><thead><tr><th>Job</th><th>Solo</th><th>Bossing</th><th>Party</th><th>1st character</th><th class="hide-sm">Pick it if</th></tr></thead><tbody>{rows}</tbody></table>'''

def glance(j):
    at, names = j["ap"].get("at"), j["ap"].get("atStats")
    if not at: return ""
    pts = " · ".join(f"Lv{lv} {'{}/{}'.format(*stats_at(at, lv))}" for lv in (10, 20, 30, 40, 50, 60, 70))
    return f'<p class="callout" style="margin-top:12px"><b>Base {names[0]} / {names[1]} at a glance:</b> {pts}. Before gear.</p>'

def train_html(j):
    """Where to train from 30 to 70 on a job's own page, from its picks in leveling.json classNotes (also on /leveling/#class-<job>).
    Bing sends clicks to the job pages, so each one carries its own training spots instead of only linking out."""
    n = next((x for x in LEV["classNotes"] if x["job"] == j["id"]), None)
    if not n: return ""
    a = "an" if j["name"][0] in "AEIOU" else "a"
    rows = "".join(f'<li><b>Lv {lo if lo == hi else f"{lo}–{hi}"}:</b> {e(tidy(t))}</li>' for lo, hi, t in n["lines"])
    return (f'<h2 id="where-to-train">Where to train as {a} {e(j["name"])} 🗺️</h2>'
            f'<p>Under level 30, follow the <a href="/leveling/#route">main leveling route</a>. It works for every class. From 30, these are the {e(j["name"])} picks. {e(tidy(n["note"]))} {conf(n.get("confidence"))}</p>'
            f'<ul>{rows}</ul>'
            '<p class="muted">Each pick is a map where a sample build kills everything in one or two hits, so it can sit below your level. Fast, safe kills beat slow fights. '
            f'The level 70 picks assume endgame gear{", and most of the Cleric set isn&#39;t out until Ossyria opens" if j["id"] == "cleric" else ""}. '
            f'Need the walk from town, or a backup when a map is packed? The <a href="/leveling/">leveling guide</a> has both for its route spots, plus <a href="/leveling/#class-{e(j["id"])}">the picks for every class</a>.</p>'
            + srcs(n.get("source")))

PATCH = JOBS["patch"]  # the latest balance patch: a summary per class on /jobs/, a box per job on each build page

def patch_html(j):
    lines = PATCH["jobs"].get(j["id"])
    if not lines: return ""
    return (f'<div class="callout" id="patch" style="margin-top:16px"><b>⚖️ {e(PATCH["title"])}</b> {conf("high")}'
            f'<ul style="margin:8px 0 0">{"".join(f"<li>{e(x)}</li>" for x in lines)}</ul></div>')

def build_jobs():
    CR = JOBS["creation"]
    start = ""
    for c in JOBS["classes"]:
        st = CR["classes"][c["id"]]
        cn = IMG["classNpc"][c["id"]]
        tiles = "".join(f'<div{" class=hot" if n == st["main"] else ""}><b>{v}</b><span>{n}</span></div>' for n, v in zip(["STR", "DEX", "INT", "LUK"], st["stats"]))
        start += f'<article class="card start-card"><div class="start-top">{npc_img(cn[0], cn[1], "sprite sm")}<h3>{e(c["name"])}</h3></div><div class="facts stats" aria-label="{e(c["name"])} starting stats">{tiles}</div><p>{e(st["then"])}</p><p class="muted">Job up at level {e(c["firstJob"]["level"])} with {e(c["firstJob"]["npc"])} in {e(c["firstJob"]["town"])}.</p></article>'
    start_html = f'''<h2 id="start">New character? Your first 9 points 🎲</h2>
<p>{e(CR["intro"])}</p>
<div class="start-grid">{start}</div>
<p class="callout" style="margin-top:14px">🐌 {e(CR["beginner"])}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in CR["tips"])}</ul>'''
    blocks = ""
    for c in JOBS["classes"]:
        fj = c["firstJob"]
        jobs = "".join(f'<a class="card" href="/jobs/{e(j["id"])}/"><h3>{e(j["name"])}</h3><p class="meta">{e(j["weapon"])}</p><p>{e(tidy(j["playstyle"]))}</p></a>' for j in c["jobs"])
        cn = IMG["classNpc"][c["id"]]
        blocks += f'''<h2 id="{e(c["id"])}">{e(c["name"])}</h2><div class="npc-row">{npc_img(cn[0], cn[1])}<span>{e(cn[1])}, {e(fj["town"])}</span></div>
<p><b>1st job:</b> level {e(fj["level"])} with {e(fj["npc"])} in {e(fj["town"])}. {e(tidy(fj["notes"]))}</p>
<div class="grid">{jobs}</div>{mage_pick_html() if c["id"] == "magician" else ""}'''
    body = f'''<h1>MapleStory Classic Classes &amp; Job Builds</h1>
<p class="lede">Where your first 9 points go when you make a character, then AP and SP plans for every 2nd job. You place every point by hand in Classic, and a reset costs 7,000 NX, so plan before you click. Still choosing? See the <a href="/tier-list/">tier list</a>.</p>
{stamp()}<div class="toc"><a href="#start">New character</a>{"".join(f'<a href="#{e(c["id"])}">{e(c["name"])}</a>' for c in JOBS["classes"])}<a href="#patch">Dec 9 balance</a></div>{start_html}{blocks}
<h2 id="patch">{e(PATCH["title"])} {conf("high")}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in PATCH["classes"])}</ul><p class="muted">Each build page lists its own job's changes.</p>{srcs(PATCH["src"])}
<h2>What changed for jobs in Classic</h2><ul>{"".join(f"<li>{e(tidy(x))}</li>" for x in JOBS["classicChanges"])}</ul>'''
    write("/jobs/", page("/jobs/", "MapleStory Classic Classes & Builds for All 10 Jobs",
                         "MapleStory Classic classes and builds: starting stats, then where to put your stats (AP) and skills (SP) for all 10 Warrior, Magician, Bowman and Thief jobs.", body,
                         crumbs=[("/", "Guide"), (None, "Job builds")]))
    for c, j in ALLJOBS:
        def steps(lst):
            out = ""
            for s in lst:
                s = tidy(s)
                note = not re.match(r"^(lv|beginner)", s, re.I)
                out += f'<li class="{"note" if note else ""}">{e(s)}</li>'
            return out
        others = "".join(f'<a href="/jobs/{e(x["id"])}/">{e(x["name"])}</a>' for x in c["jobs"] if x["id"] != j["id"])
        side = f'<div class="card"><h3>Other {e(c["name"])} jobs</h3>{"".join(f"<p><a href=/jobs/{e(x["id"])}/>{e(x["name"])}</a></p>" for x in c["jobs"] if x["id"] != j["id"])}</div>'
        adv = j["advancement"]
        body = f'''<h1>{e(j["name"])} Build: MapleStory Classic</h1>
<p class="lede">{e(tidy(j["playstyle"]))}</p>
<p class="stamp"><span class="tag">{e(c["name"])}</span><span class="tag">{e(j["weapon"])}</span>{conf(j.get("confidence"))}<span>Checked {CHECKED}</span></p>
<section class="tldr" aria-label="TL;DR"><h2>TL;DR</h2><dl>
<div><dt>Stats</dt><dd>{e(tidy(j["ap"]["summary"]))}</dd></div>
<div><dt>Skills first</dt><dd>{e(" · ".join([tidy(x) for x in j["sp"]["secondJob"] if re.match(r"^lv", x, re.I) and not re.match(r"^lv\s?7[01]", x, re.I)][:2] or ["; ".join(tidy(j["sp"]["secondJob"][0]).split("; ")[:3])]))}</dd></div>
<div><dt>Job up</dt><dd>Level {e(adv["level"])}, {e(adv["npc"])} in {e(adv["town"])}</dd></div>
<div><dt>Good at</dt><dd>{e(tidy(j["pros"][0]))}</dd></div>
<div><dt>Watch out</dt><dd>{e(tidy(j["cons"][0]))}</dd></div></dl></section>
{patch_html(j)}
<div class="toc">{'<a href="#how-to-level">How to level</a>' if j.get("leveling") else ""}<a href="#patch">Dec 9 changes</a><a href="#ap">AP build</a><a href="#sp">SP build</a><a href="#adv">Job advancement</a><a href="#where-to-train">Where to train</a><a href="#pros">Pros &amp; cons</a>{'<a href="#which-magician">Which Magician?</a>' if c["id"] == "magician" else ""}</div>
{f'<h2 id="how-to-level">How to level a {e(j["name"])} 📈</h2><ol class="musts">{"".join(f"<li>{e(x)}</li>" for x in j["leveling"])}</ol>' if j.get("leveling") else ""}
<h2 id="ap">AP build</h2><p class="callout">{e(tidy(j["ap"]["summary"]))}</p>
<ol class="steps" style="margin-top:12px">{steps(j["ap"]["steps"])}</ol>
{glance(j)}
<h2 id="sp">SP build</h2><h3>1st job (levels 10–29)</h3><ol class="steps" style="margin-top:8px">{steps(j["sp"]["firstJob"])}</ol>
<h3 style="margin-top:20px">2nd job (level 30+)</h3><ol class="steps" style="margin-top:8px">{steps(j["sp"]["secondJob"])}</ol>
<h2 id="adv">Job advancement</h2><div class="pics">{map_img(IMG["testMap"][c["id"]], "2nd job test map")}<div class="sprites">{npc_img(IMG["classNpc"][c["id"]][0], IMG["classNpc"][c["id"]][1])}</div></div><p><b>1st job:</b> level {e(c["firstJob"]["level"])}, {e(c["firstJob"]["npc"])} in {e(c["firstJob"]["town"])}.</p>
<p><b>2nd job:</b> level {e(adv["level"])}, {e(adv["npc"])} in {e(adv["town"])}. {e(tidy(adv["test"]))}</p>
{mage_pick_html() if c["id"] == "magician" else ""}
{train_html(j)}
<h2 id="pros">Pros &amp; cons</h2><div class="pc"><div class="card"><h3>Pros</h3><ul>{"".join(f"<li>{e(tidy(x))}</li>" for x in j["pros"])}</ul></div><div class="card"><h3>Cons</h3><ul>{"".join(f"<li>{e(tidy(x))}</li>" for x in j["cons"])}</ul></div></div>
<p style="margin-top:20px">How does {e(j["name"])} rank? See the <a href="/tier-list/">MapleStory Classic tier list</a>.</p>
<p>Other {e(c["name"])} jobs: {" · ".join(f'<a href="/jobs/{e(x["id"])}/">{e(x["name"])}</a>' for x in c["jobs"] if x["id"] != j["id"])}</p>
{srcs(j.get("sources"))}'''
        write(f"/jobs/{j['id']}/", page(f"/jobs/{j['id']}/", job_title(j["name"]),
                                        f"MapleStory Classic {j['name']} build: stats (AP) and skills (SP) for 1st and 2nd job, where to train from 30 to 70, job advancement, pros and cons.", body,
                                        crumbs=[("/", "Guide"), ("/jobs/", "Job builds"), (None, j["name"])], side_extra=side,
                                        schema={"@context": "https://schema.org", "@type": "Article", "headline": f"{j['name']} Build Guide: MapleStory Classic"}))

def build_adv():
    first = "".join(f'<tr><td data-th="Class">{npc_img(IMG["classNpc"][c["id"]][0], IMG["classNpc"][c["id"]][1], "sprite sm")}<b>{e(c["name"])}</b></td><td data-th="Level">{e(c["firstJob"]["level"])}</td><td data-th="NPC">{e(c["firstJob"]["npc"])}</td><td data-th="Where">{e(c["firstJob"]["town"])}</td><td data-th="Stat req">{e(c["firstJob"]["statReq"])}</td></tr>' for c in JOBS["classes"])
    second = "".join(f'<tr><td data-th="Job"><a href="/jobs/{e(j["id"])}/"><b>{e(j["name"])}</b></a></td><td data-th="NPC">{e(j["advancement"]["npc"])}, {e(j["advancement"]["town"])}</td><td data-th="Test">{e(tidy(j["advancement"]["test"]))}</td></tr>' for c, j in ALLJOBS)
    body = f'''<h1>MapleStory Classic Job Advancement</h1>
<p class="lede">1st job at level 10 with no stat requirement, 2nd job at level 30 after a short Dark Marble test. Here's who to see and where.</p>
{stamp()}
<h2 id="quick">The 30-second version</h2><ol class="musts">{"".join(f'<li><b>{e(c["name"])}:</b> level {e(c["firstJob"]["level"])}, talk to {e(c["firstJob"]["npc"])} in {e(c["firstJob"]["town"])}. Come back to them at 30 for 2nd job.</li>' for c in JOBS["classes"])}<li><b>2nd job test:</b> collect 30 Dark Marbles in the test map, trade them for The Proof of a Hero, then pick your path. <a href="#second">Details</a></li></ol>
<p class="callout" style="margin-top:12px">💡 Still a Beginner? Taxis are 90% off until you job up, so ride to your job town. New character? See <a href="/jobs/#start">where your first 9 points go</a>.</p>
<h2>1st job (level 10)</h2><table class="tbl"><thead><tr><th>Class</th><th>Level</th><th>NPC</th><th>Where</th><th>Stat req</th></tr></thead><tbody>{first}</tbody></table>
<p style="margin-top:12px">Tip: ride the taxi to your job town while you're still a Beginner. Beginners get 90% off taxis.</p>
<h2 id="second">2nd job (level 30)</h2><p>Every class works the same way: your job NPC gives you a letter, the Job Instructor sends you into a test map, you collect 30 Dark Marbles, trade them for The Proof of a Hero and bring it back to choose your path.</p>
<table class="tbl"><thead><tr><th>Job</th><th>Who</th><th>The test</th></tr></thead><tbody>{second}</tbody></table>
<h2>3rd job</h2><p>Not in Classic at launch. Nexon has said a 3rd job test server is planned for early 2027, alongside the Ossyria rework.</p>'''
    write("/job-advancement/", page("/job-advancement/", "MapleStory Classic Job Advancement: 1st & 2nd Job Guide",
                                    "How to job advance in MapleStory Classic: level 10 1st job NPCs, the level 30 2nd job Dark Marble test for all 10 jobs, and when 3rd job arrives.", body,
                                    crumbs=[("/", "Guide"), (None, "Job advancement")]))

def spoil(inner, s):
    if "Forgotten Hollow" in (s.get("name", "") + s.get("region", "") + s.get("howToGet", "")):
        return f'<details class="spoiler"><summary>Spoiler: Forgotten Hollow (new Nov 18). Tap to show</summary>{inner}</details>'
    return inner

SECRET_GROUPS = {"jump quest": "Jump quests", "boss map": "Boss maps", "hidden hunting ground": "Hunting spots", "deep dungeon": "Hunting spots",
                 "hidden NPC area": "Hidden places", "secret entrance": "Hidden places", "hidden map / curiosity": "Hidden places", "hub": "Hidden places",
                 "secret / missable": "Hidden places", "party quest": "Quests & PQs", "instanced job maps": "Quests & PQs", "repeatable quest": "Quests & PQs"}
def build_secrets():
    cap = lambda t: t[:1].upper() + t[1:]
    group = lambda t: SECRET_GROUPS.get(t, cap(t))
    groups = []
    for s in SEC["secrets"]:
        if group(s["type"]) not in groups: groups.append(group(s["type"]))
    slug = lambda t: re.sub(r"[^a-z]+", "-", t.lower()).strip("-")
    count = lambda g: sum(group(s["type"]) == g for s in SEC["secrets"])
    btns = '<button type="button" data-f="all" aria-pressed="true">All</button>' + "".join(f'<button type="button" data-f="{slug(g)}" aria-pressed="false">{e(g)} ({count(g)})</button>' for g in groups)
    cards = ""
    for s in SEC["secrets"]:
        future = "" if s.get("classicConfirmed", True) else ' <span class="tag">Not confirmed in Classic</span>'
        cards += f'''<article class="card" id="{slug(s["name"].split(" (")[0])}" data-type="{slug(group(s["type"]))}">{secret_img(s["name"])}<h3>{e(s["name"])}</h3>
<p class="meta">{e(cap(s["type"]))} · {e(s["region"])} · Level {e(s["level"])} {conf(s.get("confidence"))}{future}</p>
{spoil(f'<p><b>How to get there:</b> {e(tidy(s["howToGet"]))}</p>{route_go(s["name"], 1) or route_go(s["howToGet"], 1)}<p><b>Why go:</b> {e(tidy(s["reward"]))}</p>', s)}</article>'''
    body = f'''<h1>MapleStory Classic Hidden Maps &amp; Secrets</h1>
<p class="lede">Hidden streets, jump quests, boss rooms and one-time rewards on Maple Island and Victoria Island, with directions.</p>
{stamp()}
<p class="callout warn" style="margin-top:12px"><b>Don't miss:</b> Maple Island is one-way. Finish its quests (including Pio's boxes for the Green Relaxer chair) before you take the boat.</p>
<h2 id="all">All {len(SEC["secrets"])} secrets</h2>
<div class="filters" data-filters role="group" aria-label="Filter by type">{btns}</div>
<div class="grid">{cards}</div>
'''
    write("/secrets/", page("/secrets/", "MapleStory Classic Hidden Maps, Jump Quests & Secrets",
                            f"{len(SEC['secrets'])} MapleStory Classic secrets: hidden streets, Forest of Patience and Shumi jump quests, Mushmom and Jr. Balrog rooms, and missable Maple Island rewards.", body,
                            crumbs=[("/", "Guide"), (None, "Secrets")]))

def build_rules():
    mech = "".join(f'<h2 id="m{i}">{e(m["topic"])}</h2><p>{conf(m.get("confidence"))}</p><ul>{"".join(f"<li>{e(tidy(x))}</li>" for x in m["facts"])}</ul>{srcs(m.get("source"))}' + ('<p class="callout">⚒️ Full breakdown, with what to keep for each profession: <a href="/crafting/">Crafting guide</a>.</p>' if "raft" in m["topic"] else "") + (scroll_sim_html() if m["topic"].startswith("Scroll grades") else "") for i, m in enumerate(SEC["mechanics"]))
    money = "".join(f'<div class="card"><h3>{e(m["method"])} {conf(m.get("confidence"))}</h3><p>{e(tidy(m["details"]))}</p></div>' for m in SEC["moneyMaking"])
    toc = "".join(f'<a href="#m{i}">{e(m["topic"])}</a>' for i, m in enumerate(SEC["mechanics"])) + '<a href="#money">Making mesos</a>'
    body = f'''<h1>MapleStory Classic Rules &amp; Mechanics</h1>
<p class="lede">What's different in Classic: scroll odds, resets, death penalty, the EXP curve, crafting, bosses, the Cash Shop and the economy. Feeling lucky? Try the <a href="#scrolls">scroll simulator</a> before you spend real mesos.</p>
{stamp()}<div class="toc">{toc}</div>{mech}
<h2 id="money">Making mesos</h2><p class="callout">💰 Prices, meso quests and boss drops in one place: <a href="/money-making/">Money making guide</a>.</p><div class="grid" style="margin-top:12px">{money}</div>'''
    write("/classic-rules/", page("/classic-rules/", "MapleStory Classic Mechanics: Scrolls, EXP, Crafting & Mesos",
                                  "MapleStory Classic rules explained: scroll success rates with a scroll simulator, AP/SP reset cost, the EXP wall at 90+, crafting, boss timers and mesos.", body,
                                  crumbs=[("/", "Guide"), (None, "Classic rules")]))

def build_tiers():
    jobs = {j["id"]: (c, j) for c, j in ALLJOBS}
    def jname(jid): return jobs[jid][1]["name"]
    def face(jid):
        c = jobs[jid][0]; n = IMG["classNpc"][c["id"]]
        return npc_img(n[0], c["name"], "sprite sm")
    picks = "".join(f'<a class="pick" href="/jobs/{e(p["job"])}/"><span class="pl">{e(p["label"])}</span><b>{e(jname(p["job"]))}</b><span>{e(p["why"])}</span></a>' for p in TIERS["picks"])
    toc = "".join(f'<a href="#{e(l["id"])}">{l["emoji"]} {e(l["title"])}</a>' for l in TIERS["lists"]) + '<a href="#grades">All grades</a><a href="#faq">FAQ</a>'
    lists = ""
    for l in TIERS["lists"]:
        rows = ""
        for t in ["S", "A", "B"]:
            items = "".join(f'<li><a href="/jobs/{e(jid)}/">{face(jid)}<b>{e(jname(jid))}</b></a><span>{e(why)}</span></li>' for jid, why in l["tiers"][t])
            rows += f'<div class="tier t-{t.lower()}"><div class="tl" aria-label="{t} tier">{t}</div><ul>{items}</ul></div>'
        lists += f'<h2 id="{e(l["id"])}">{l["emoji"]} {e(l["title"])}</h2><p>{e(l["intro"])}</p><div class="tiers">{rows}</div>'
    cols = TIERS["grades"]["cols"]
    grows = "".join(f'<tr><td data-th="Job"><a href="/jobs/{e(jid)}/"><b>{e(jname(jid))}</b></a> <span class="muted">{e(jobs[jid][0]["name"])}</span></td>' +
                    "".join(f'<td data-th="{e(cols[i])}"><span class="g g-{g.lower()}">{g}</span></td>' for i, g in enumerate(gs)) + "</tr>"
                    for jid, gs in TIERS["grades"]["rows"].items())
    faq = "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in TIERS["faq"])
    body = f"""<h1>MapleStory Classic Tier List: Best Class for How You Play</h1>
<p class="lede">There's no single best class in Classic. So we ranked all 10 jobs four ways: solo grinding, bossing, party play and how forgiving they are for new players.</p>
<p class="stamp"><b>✓ Checked {CHECKED}</b><span>Level 70, 1st + 2nd job, launch build. {conf(TIERS["meta"]["confidence"])} We re-rank after launch.</span></p>
<p class="callout" id="rankings">🏆 <b>Looking for player rankings?</b> Nexon's ranking site doesn't list Classic World yet (we checked Dec 2). The fan-run <a href="https://classicrank.com/" target="_blank" rel="noopener nofollow">ClassicRank</a> lists Windia and Zenith characters by level, fame and job, but it isn't official. This page ranks the 10 jobs, not players.</p>
<h2 id="picks">Quick picks</h2><div class="picks">{picks}</div>
<div class="toc">{toc}</div>
{lists}
<h2 id="grades">All grades at a glance</h2>
<table class="tbl grades"><thead><tr><th>Job</th>{"".join(f"<th>{e(c)}</th>" for c in cols)}</tr></thead><tbody>{grows}</tbody></table>
<p class="muted" style="margin-top:8px">S = among the best, A = middle of the pack, B = among the weakest of the 10 jobs for that column. Mobility counts Teleport and Haste.</p>
<h2>How we ranked them</h2><p>{e(TIERS["meta"]["basis"])} Gear, scrolls, party makeup and the maps you pick change real results, and 3rd job (planned for 2027) will shake this up. Picked a job? Grab its <a href="/jobs/">AP and SP build</a> next.</p>
{srcs(TIERS["meta"]["sources"])}
<h2 id="faq">FAQ</h2>{faq}"""
    schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in TIERS["faq"]]}
    side = '<div class="card"><h3>Job builds</h3>' + "".join(f'<p><a href="/jobs/{e(j["id"])}/">{e(j["name"])}</a></p>' for _, j in ALLJOBS) + "</div>"
    write("/tier-list/", page("/tier-list/", "MapleStory Classic Tier List: Best Class & Rankings (2026)",
                              "MapleStory Classic tier list and class rankings for all 10 jobs: best class for grinding, bossing, party play and beginners, and where to see player rankings.", body,
                              crumbs=[("/", "Guide"), (None, "Tier list")], schema=schema, side_extra=side))

def tipjar(path):
    if not COFFEE or path in ("/", "/404", "/privacy/", "/about/", "/events/"): return ""  # /events/ shows it next to the patch notes instead
    return tipjar_box()

def tipjar_box(cls="slim", ask=None):
    t = tip_ask(ask)
    return f'<div class="tipjar {cls}"><div><b>{e(t["head"])}</b><span>{e(t["text"])}</span></div>{coffee_btn(cls != "slim")}</div>'

def feedback(path):
    if path in ("/404", "/privacy/"): return ""
    return f"""<section class="fb" data-fb-key="{e(WEB3FORMS_KEY)}" aria-labelledby="fbh">
<p id="fbh" class="fb-q">Was this page right?</p>
<div class="fb-btns"><button type="button" class="fb-b" data-fb="up">👍 Yep</button><button type="button" class="fb-b" data-fb="down">👎 Something's off</button></div>
<form class="fb-form" hidden><label for="fbm">What did you see in game?</label>
<textarea id="fbm" name="message" rows="3" maxlength="1500" required placeholder="e.g. Ant Tunnel I beats Ant Tunnel II at level 25, I get about 40k EXP an hour there"></textarea>
<label for="fbe">Your email <span class="fb-opt">(optional, so we can answer you)</span></label>
<input id="fbe" name="email" type="email" maxlength="200" autocomplete="email" placeholder="you@example.com">
<input type="checkbox" name="botcheck" class="fb-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="fb-row"><button type="submit" class="btn btn-primary">Send fix</button><span class="fb-note">Goes straight to us. No account needed.</span></div></form>
</section>"""

def exp_calc_html():
    """EXP calculator (src/site.js drives #expcalc). Lives on /leveling/#exp since Dec 2; it used to be on /tools/."""
    expdata = json.dumps({"toNext": EXP["toNext"]})
    return f"""<h2 id="exp">⏱ How long until your next level?</h2>
<p>Type your level, your EXP bar and how much EXP you make an hour. Classic uses the old-school EXP curve up to level 89, then every level from 90 costs 2.1× the last. Level 99 to 100 alone is about 9.5 billion EXP.</p>
<div class="tool" id="expcalc">
<div class="tool-grid">
<label>Your level<input type="number" id="xc-lv" min="1" max="99" value="1" inputmode="numeric"></label>
<label>EXP bar %<input type="number" id="xc-pct" min="0" max="99.99" step="0.01" value="0" inputmode="decimal"></label>
<label>Goal level<input type="number" id="xc-goal" min="2" max="100" value="10" inputmode="numeric"></label>
<label>EXP per hour<input type="number" id="xc-rate" min="0" step="1000" placeholder="e.g. 40000" inputmode="numeric"></label>
</div>
<div class="tool-row"><button type="button" class="btn btn-ghost" id="xc-start">⏱ Measure my EXP/hour</button><span class="muted" id="xc-timer" aria-live="polite"></span></div>
<div class="tool-out" id="xc-out" aria-live="polite"></div>
<script type="application/json" id="exp-data">{expdata}</script>
</div>
<p class="muted" style="margin-top:8px">How to measure: tap the button, grind for 10 minutes or more, update your level and EXP %, then tap it again. Saved on your device only.</p>{srcs(EXP["source"])}"""

def scroll_sim_html():
    """Scroll simulator (src/site.js drives #scrollsim). Lives on /classic-rules/#scrolls since Dec 2; it used to be on /tools/."""
    return f"""<h3 id="scrolls" style="margin-top:20px">✨ Try it: scroll simulator</h3>
<p>Classic's scrolls come in four grades, and how much each one adds depends on the scroll type. Every attempt uses a slot, pass or fail, and only Chaos scrolls can destroy the item (half of failed Chaos attempts). Try your luck here before you spend real mesos.</p>
<div class="tool" id="scrollsim">
<div class="tool-grid">
<label>Scroll type<select id="ss-type">
<option value="watk" selected>Weapon attack</option>
<option value="matk">Magic attack (staff, wand)</option>
<option value="stat">Stat or accuracy</option></select></label>
<label>Scroll<select id="ss-grade">
<option value="lesser">Lesser: 100%</option>
<option value="inter" selected>Intermediate: 60%</option>
<option value="greater">Greater: 10%</option>
<option value="chaos">Chaos: 10%, can boom</option></select></label>
<label>Upgrade slots<input type="number" id="ss-slots" min="1" max="10" value="7" inputmode="numeric"></label>
</div>
<div class="item" id="ss-item" aria-live="polite"></div>
<div class="tool-row"><button type="button" class="btn btn-primary" id="ss-one">Use 1 scroll</button><button type="button" class="btn btn-ghost" id="ss-all">Use all slots</button><button type="button" class="btn btn-ghost" id="ss-reset">New item</button></div>
<ol class="ss-log" id="ss-log"></ol>
</div>
<p class="muted" style="margin-top:8px">Weapon attack scrolls add +1 / +2 / +4 / +5 (Lesser / Intermediate / Greater / Chaos), so the average gain per slot is 1.0, 1.2, 0.4 and 0.5. Magic attack scrolls add +2 / +4 / +8 / +10, and stat scrolls +1 / +2 / +3 / +4. Intermediate is the best value every time, and each Chaos attempt has a 45% chance to boom.</p>"""

def build_crafting():
    C = CRAFT
    def icon(name, cls="ic"):
        it = C["items"].get(name, {})
        if it.get("icon"):
            return f'<img class="{cls}" src="{API}/item/{it["icon"]}/icon" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.replaceWith(Object.assign(document.createElement(\'span\'),{{className:\'{cls} emo\',textContent:\'📦\'}}))">'
        return f'<span class="{cls} emo" aria-hidden="true">{it.get("emoji", "📦")}</span>'
    def mob(name):
        i = C["mobs"].get(name)
        return _img(mob_src(i), name, "mobxs") if i else ""
    def source(name):
        it = C["items"].get(name, {})
        if it.get("made"): return f'<span class="src-line">Made: {e(it["made"])}</span>'
        if it.get("from"): return f'<span class="src-line"><span class="mobs">{"".join(mob(m) for m in it["from"])}</span>From {e(", ".join(it["from"]))}</span>'
        return ""
    def keep_card(name, why):
        return f'<li class="kp">{icon(name)}<div><b>{e(name)}</b><span>{e(why)}</span>{source(name)}</div></li>'
    chips = "".join(f'<a href="#{p["id"]}">{p["emoji"]} {e(p["name"])}</a>' for p in C["professions"])
    every = "".join(f'<li class="kp sm">{icon(n)}<div><b>{e(n)}</b>{source(n)}</div></li>' for n in C["everyone"])
    lv = "".join(f'<tr><td data-th="Crafting level"><b>{l}</b></td><td data-th="EXP to next">{(f"{x:,}" if x else "max at launch")}</td><td data-th="Character level needed">{c}</td></tr>' for l, x, c in C["levels"])
    profs = ""
    for p in C["professions"]:
        keep = "".join(keep_card(n, w) for n, w in p["keep"])
        extra = (f'<p class="callout">{e(p["tip"])}</p>' if p.get("tip") else "") + \
                (f'<p class="callout warn"><b>Don\'t sell your bases.</b> {e(p["bases"])}</p>' if p.get("bases") else "") + \
                (f'<p class="muted">💰 {e(p["money"])}</p>' if p.get("money") else "")
        profs += f'''<section class="prof" id="{p["id"]}" aria-labelledby="h-{p["id"]}">
<h2 id="h-{p["id"]}">{p["emoji"]} {e(p["name"])}</h2>
<p class="prof-meta"><span class="tag">Mentor: {e(p["mentor"])}, {e(p["town"])}</span></p>
<p>{e(p["makes"])} <b>Best for:</b> {e(p["goodFor"])}.</p>
<h3>Leveling {e(p["name"])}? Keep these</h3>
<ul class="keep">{keep}</ul>{extra}</section>'''
    # An FAQ entry can carry a third value, an anchor id (e.g. "amethyst" → /crafting/#amethyst); site.js opens it on arrival
    faq_id = lambda f: f' id="{e(f[2])}"' if len(f) > 2 else ""
    faq = "".join(f'<details class="faq"{faq_id(f)}><summary>{e(f[0])}</summary><p>{e(f[1])}</p></details>' for f in C["faq"])
    # Catalysts (Dec 20): players search "catalyst classic maplestory" (Semrush, 1,900/mo) and the page never said the word
    K = C["catalysts"]
    krows = "".join(f'<tr><td data-th="Catalyst"><span class="rw">{gicon(n)}<b>{e(n)}</b></span></td><td data-th="Use it on">{e(u)}</td><td data-th="Where to get one">{e(w)}</td></tr>' for n, u, w in K["kinds"])
    cats = (f'<h2 id="catalysts">⚗️ Crafting catalysts {conf("medium")}</h2><p>{e(K["intro"])}</p>'
            f'<table class="tbl compact"><thead><tr><th>Catalyst</th><th>Use it on</th><th>Where to get one</th></tr></thead><tbody>{krows}</tbody></table>'
            f'<ul style="margin-top:12px">{"".join(f"<li>{e(x)}</li>" for x in K["tips"])}</ul>'
            f'<p>The quests are on the <a href="/quests/in-my-own-right-crafting-quests/">In My Own Right! guide</a>, the bosses on the <a href="/bosses/">boss page</a>, and every scroll grade in the <a href="/classic-rules/#scrolls">scroll simulator</a>.</p>'
            f'<p class="muted">{e(K["unknown"])}</p>{srcs(K["src"])}')
    body = f"""<h1>MapleStory Classic Crafting Guide: What to Keep for Every Profession</h1>
<p class="lede">Six professions, 290 launch recipes, and one rule: stop vendoring the wrong drops. Pick your profession and see exactly which items to hold on to, and which monsters drop them.</p>
<p class="stamp"><b>✓ Checked {CHECKED}</b><span>Launch recipes, crafting levels 1 to 8. {conf(C["meta"]["confidence"])}</span></p>
<div class="toc">{chips}<a href="#basics">How it works</a><a href="#catalysts">Catalysts</a><a href="#faq">FAQ</a></div>
<h2 id="never">🎒 Never sell these (every crafter needs them)</h2>
<p>These show up across the most recipes and sell fast on the Free Market, so they're never wasted bag space.</p>
<ul class="keep cols">{every}</ul>
<h2 id="basics">📜 How crafting works in Classic</h2>
<ul>{"".join(f"<li>{e(b)}</li>" for b in C["basics"])}</ul>
<table class="tbl grades"><thead><tr><th>Crafting level</th><th>EXP to next</th><th>Character level needed</th></tr></thead><tbody>{lv}</tbody></table>
{cats}
{profs}
<h2 id="faq">FAQ</h2>{faq}
<p class="muted" style="margin-top:16px">{e(C["meta"]["note"])} Item and monster art from maplestory.io (classic sprites; a few Classic-only items use a stand-in icon).</p>
{srcs(C["meta"]["sources"])}"""
    schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f[0], "acceptedAnswer": {"@type": "Answer", "text": f[1]}} for f in C["faq"]]}
    side = '<div class="card"><h3>Professions</h3>' + "".join(f'<p><a href="#{p["id"]}">{p["emoji"]} {e(p["name"])}</a></p>' for p in C["professions"]) + "</div>"
    write("/crafting/", page("/crafting/", "MapleStory Classic Crafting Guide: What to Keep and Sell",
                             "MapleStory Classic crafting: what to keep for Smithing, Weaponcrafting, Tailoring, Woodcrafting, Leatherworking and Arcforge, plus what catalysts do.", body,
                             crumbs=[("/", "Guide"), (None, "Crafting")], schema=schema, side_extra=side))

G = load("guides.json")
QG = load("questguides.json")  # step-by-step data for each quest page (/quests/<slug>/)
QGB = {q["name"]: q for q in QG["quests"]}

def icon_id(name):
    """maplestory.io (GMS v83) item ID for an item name, or None. Classic's scroll names get a stand-in scroll icon."""
    if name in G["icons"]: return G["icons"][name]
    if name in QG["icons"]: return QG["icons"][name]
    if "Scroll:" in name or name.startswith("Greater weapon"):
        kind = "attack" if "Attack" in name or "weapon" in name else "shoes" if name.startswith("Shoes") else "armor"
        return QG["icons"]["_scroll_" + kind]
    return None

def gicon(spec, cls="ic"):
    name = spec.split("|")[0]
    iid = icon_id(name)
    if iid:
        return f'<img class="{cls}" src="{API}/item/{iid}/icon" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.replaceWith(Object.assign(document.createElement(\'span\'),{{className:\'{cls} emo\',textContent:\'📦\'}}))">'
    em = next((v for k, v in {**G["emoji"], **QG["emoji"]}.items() if k in name), "📦")
    return f'<span class="{cls} emo" aria-hidden="true">{em}</span>'

def rw(spec):
    name, _, label = spec.partition("|")
    text = name if not label else (f"{name} {label}" if label.startswith("x") else label)
    return f'<span class="rw">{gicon(spec, "ic")}<span>{e(text)}</span></span>'

def who(npc_id, name, cls="sprite"):
    if isinstance(npc_id, int): return npc_img(npc_id, name, cls)
    return f'<span class="npc-emo" aria-hidden="true">{npc_id}</span>'

def boss_sprite(b, cls="sprite"):
    s = _img(mob_src(b["mob"]), b["name"] + (" (stand-in art)" if b.get("rotten") else ""), cls + (" rotten" if b.get("rotten") else ""))
    return s

def faq_html(rows):
    return "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in rows)

def faq_schema(rows):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in rows]}

def guide_stamp(extra="", when=None):
    """when: a page re-checked after the shared guides date (e.g. against a newer patch)."""
    return f'<p class="stamp" data-pagefind-ignore><b>✓ Checked {when or G["checked"]}</b><span>{extra}Tags show how sure we are: {conf("high")} {conf("medium")} {conf("low")}</span></p>'

def build_bosses():
    B = G["bosses"]
    ladder = "".join(f'<a href="#{b["id"]}" class="rung">{boss_sprite(b, "bs")}<b>{e(b["name"])}</b><span>Lv {b["lv"]}</span></a>' for b in B)
    num = lambda n: f"{n:,}" if n is not None else "?"  # a new boss can be live before its HP and EXP are published
    rows = "".join(f'<tr><td data-th="Boss"><a href="#{b["id"]}"><b>{e(b["name"])}</b></a></td><td data-th="Level">{b["lv"]}</td><td data-th="HP">{num(b["hp"])}</td><td data-th="EXP">{num(b["exp"])}</td><td data-th="Respawn">{e(b.get("short", b["respawn"]))}</td></tr>' for b in B)
    cards = ""
    for b in B:
        el = "".join(f'<span class="el good">Weak: {e(x)}</span>' for x in b["weak"]) + "".join(f'<span class="el bad">Resists: {e(x)}</span>' for x in b["strong"])
        traits = "".join(f'<span class="tag">{e(t)}</span>' for t in b["traits"])
        drops = "".join(rw(d) for d in b["drops"]) or '<span class="muted">None reported yet.</span>'
        timer = f'<div class="timer" data-boss="{b["id"]}" data-min="{60 if b["timer"] == 75 else b["timer"]}" data-max="{b.get("timerMax") or (90 if b["timer"] == 75 else b["timer"])}"><button type="button" class="btn btn-ghost sm" data-kill>⏱ I just killed it</button><span class="timer-out" aria-live="polite"></span></div>' if b["timer"] else (f'<p><a class="btn btn-ghost sm" href="{b["link"]}">Read the KPQ guide →</a></p>' if b.get("link") else "")
        stats = f'<div class="bstats"><div><b>{num(b["hp"])}</b><span>HP</span></div><div><b>{num(b["exp"])}</b><span>EXP</span></div><div><b>{e(b["mesos"] or "–")}</b><span>Mesos/kill</span></div></div>'
        maybe = f'<p class="muted" style="margin-top:6px">{e(b["maybe"])}</p>' if b.get("maybe") else ""
        cards += f'''<article class="boss{" future" if b.get("future") else ""}" id="{b["id"]}">
<div class="boss-art"><span class="lvb">Lv {b["lv"]}</span>{boss_sprite(b, "big")}</div>
<div class="boss-body"><h2>{e(b["name"])} {conf(b["conf"])}{' <span class="chip c-medium">Nov 18</span>' if b.get("future") else ""}</h2>
<p class="meta">📍 {e(b["where"])} · 🔁 {e(b["respawn"])}</p>
{go_html(DIR["bosses"].get(b["id"], ""), "How to get there: ")}
{stats}<div class="els">{el}{traits}</div>
<p><b>Try it at:</b> {e(b["tryAt"])}</p>
<h3>Drops players have seen</h3><div class="rws">{drops}</div>{maybe}
<p class="callout">{e(b["tip"])}</p>{timer}{srcs(b["src"])}</div></article>'''
    body = f"""<h1>MapleStory Classic Bosses: Where to Find Every Boss and What It Drops</h1>
<p class="lede">Every boss on Maple Island and Victoria Island, from Mano to Jr. Balrog: where it spawns, how long the respawn takes, what it drops and when you're ready to fight it.</p>
{guide_stamp("Launch data, Founder's Access drops, Nexon's Dec 9 notes, and Stumpy and King Clang from the game data and player reports on NiaDB. ", RECHECKED)}
<nav class="ladder" aria-label="Bosses by level">{ladder}</nav>
<p class="callout" style="margin-top:14px">⏱ <b>Respawn timers:</b> tap "I just killed it" on any boss and we'll count down to its next spawn window. It's saved on this device only.</p>
<h2 id="glance">At a glance</h2><table class="tbl compact"><thead><tr><th>Boss</th><th>Level</th><th>HP</th><th>EXP</th><th>Respawn</th></tr></thead><tbody>{rows}</tbody></table>
<div class="bosses">{cards}</div>
<h2 id="faq">FAQ</h2>{faq_html(G["bossFaq"])}"""
    side = '<div class="card"><h3>Bosses</h3>' + "".join(f'<p><a href="#{b["id"]}">{e(b["name"])}</a> <span class="muted">Lv {b["lv"]}</span></p>' for b in B) + '<p><a href="/party-quest/">KPQ guide →</a></p></div>'
    # Searchers want the timer itself, so the description leads with real respawn times.
    rs = {b["id"]: b.get("short", b["respawn"]) for b in B}
    desc = f"MapleStory Classic boss respawn timers: Mano {rs['mano']}, Mushmom {rs['mushmom']}, Jr. Balrog {rs['jr-balrog']}. Where each boss spawns and what it drops."
    write("/bosses/", page("/bosses/", "MapleStory Classic Bosses: Locations, Respawn Timers & Drops",
                           desc, body,
                           crumbs=[("/", "Guide"), (None, "Bosses")], schema=faq_schema(G["bossFaq"]), side_extra=side))

def build_kpq():
    K = G["kpq"]
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in K["facts"])
    stages = ""
    for s in K["stages"]:
        sprites = "".join(_img(mob_src(m), "", "sprite") for m in s["mobs"])
        combo = ""
        if s.get("combo"):
            btns = "".join(f'<button type="button" aria-pressed="false">{e(c)}</button>' for c in s["combo"])
            combo = f'<div class="combo" data-combo="s{s["n"]}"><p class="combo-h"><b>Tap each combo as you try it, double-tap the winner</b><span>{len(s["combo"])} combos</span><button type="button" class="combo-reset">Reset</button></p><div class="combo-g">{btns}</div></div>'
        tip = f'<p class="callout">💡 {e(s["tip"])}</p>' if s.get("tip") else ""
        stages += f'<li class="stage" id="stage-{s["n"]}"><span class="sn">{s["n"]}</span><div><h3>{e(s["title"])}</h3>{f"<div class=sprites>{sprites}</div>" if sprites else ""}<p>{e(s["text"])}</p>{combo}{tip}</div></li>'
    cloto = "".join(f'<tr><td data-th="Cloto asks">{e(q)}</td><td data-th="Coupons"><span class="rw">{gicon("Coupon")}<b>{n}</b></span></td></tr>' for q, n in K["cloto"])
    mobs = "".join(f'<tr><td data-th="Monster">{_img(mob_src(i), n, "sprite sm")}<b>{e(n)}</b></td><td data-th="Level">{lv}</td><td class="hide-sm" data-th="HP">{hp:,}</td><td data-th="EXP">{x:,}</td><td data-th="Where">{e(w)}</td></tr>' for n, i, lv, hp, x, w in K["mobs"])
    box = "".join(rw(x) for x in K["box"])
    other = "".join(f'<div class="card"><h3>{e(n)} {conf(c)}</h3><p class="meta">{e(lv)}</p><p>{e(t)}</p>{f"<a class=evt-go href={go}>Full guide →</a>" if go.startswith("/") else ""}</div>' for n, lv, t, c, go in K["other"])
    npcs = "".join(f'<figure class="npcfig">{npc_img(i, n)}<figcaption>{e(n)}</figcaption></figure>' for i, n in [(9020000, "Lakelis"), (9020001, "Cloto"), (9020002, "Nella")])
    body = f"""<h1>Kerning City Party Quest (KPQ) Guide for MapleStory Classic</h1>
<p class="lede">Four players, five stages and King Slime at the end. Every answer, every combination and what's in the box, so your party never stalls on the barrels again.</p>
{guide_stamp("Launch version of KPQ, with the Dec 9 changes from Nexon's notes. ", RECHECKED)}
<div class="facts" style="margin-top:18px">{facts}</div>
<div class="toc"><a href="#start">Start</a><a href="#stages">Stages</a><a href="#cloto">Coupon answers</a><a href="#rewards">Rewards</a><a href="#etiquette">Party tips</a><a href="#other">Other PQs</a><a href="#faq">FAQ</a></div>
<h2 id="start">How to start</h2><div class="npcs">{npcs}</div><p>{e(K["start"])}</p>
<h2 id="stages">Stage by stage</h2><ol class="stages">{stages}</ol>
<h2 id="cloto">Cloto's coupon answers</h2><table class="tbl compact"><thead><tr><th>Cloto asks</th><th>Coupons</th></tr></thead><tbody>{cloto}</tbody></table><p class="muted" style="margin-top:8px">{e(K["clotoNote"])}</p>
<h2 id="monsters">Monsters inside KPQ</h2><p>KPQ uses its own weaker copies: stage 1's Ligators are level 21, not the level 31 ones in the swamp.</p><table class="tbl compact"><thead><tr><th>Monster</th><th>Lv</th><th class="hide-sm">HP</th><th>EXP</th><th>Where</th></tr></thead><tbody>{mobs}</tbody></table>
<h2 id="rewards">Rewards</h2><p>EXP as you clear each stage, a shot at Squishy Shoes from King Slime, and a Companion's Magic Box for every member at the end. {e(K.get("expNote", ""))}</p>
<div class="kp shoes">{gicon("Squishy Shoes")}<div><b>Squishy Shoes</b><span>{e(K["shoes"])}</span></div></div>
<h3>What players pull from the Companion's Magic Box</h3><div class="rws">{box}</div>
<h2 id="etiquette">Party tips</h2><ul>{"".join(f"<li>{e(r)}</li>" for r in K["rules"])}</ul>
<p class="callout"><b>If someone dies or disconnects:</b> {e(K["death"])}</p>
<h2 id="other">Other party quests</h2><div class="grid">{other}</div>
{srcs(K["src"])}
<h2 id="faq">FAQ</h2>{faq_html(K["faq"])}"""
    side = '<div class="card"><h3>KPQ stages</h3>' + "".join(f'<p><a href="#stage-{s["n"]}">{s["n"]}. {e(s["title"])}</a></p>' for s in K["stages"]) + '<p><a href="/bosses/#king-slime">King Slime →</a></p></div>'
    write("/party-quest/", page("/party-quest/", "KPQ Guide & Answers: Kerning City PQ in MapleStory Classic",
                                "MapleStory Classic KPQ guide with every answer: Cloto's coupon questions, rope, kitten and barrel combos, King Slime and the rewards worth farming. Level 21+.", body,
                                crumbs=[("/", "Guide"), (None, "Party quest")], schema=faq_schema(K["faq"]), side_extra=side))

def build_guilds():
    """/guilds/: guilds arrived with v3.0.0 on Dec 9. Costs come from Nexon's notes; the running totals are our sums of them."""
    Gd = G["guild"]
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in Gd["facts"])
    quick = "".join(f"<li>{e(x)}</li>" for x in Gd["quick"])
    ranks = "".join(f'<span class="tag">{i}. {e(r)}</span>' for i, r in enumerate(Gd["ranks"], 1))
    extras = "".join(f'<div class="card"><span class="evt-emo" aria-hidden="true">{em}</span><h3>{e(n)}</h3><p>{e(t)}</p></div>' for em, n, t in Gd["extras"])
    total, rows = 0, ""
    for size in range(25, 201, 5):  # Mariel adds 5 slots at a time; each step costs 10,000 mesos x the new size
        total += size * 10000
        if size in (25, 30, 50, 75, 100, 150, 200):
            rows += f'<tr><td data-th="Max members"><b>{size}</b></td><td data-th="That step">{size * 10000:,}</td><td data-th="Total from 20">{total:,}</td></tr>'
    tags = "".join(f'<tr><td data-th="Max members"><b>{n}</b></td><td data-th="Tag for 30 days">{p:,} mesos</td></tr>' for n, p in Gd["tags"])
    body = f"""<h1>MapleStory Classic Guilds: How to Make One, Costs &amp; Ranks</h1>
<p class="lede">Guilds arrived with the Dec 9 update. Here's what it costs to make one, grow it to 200 members and put your emblem under everyone's name.</p>
{guide_stamp("Nexon's Dec 9 patch notes (updated Dec 9). ", CHECKED)}
<div class="facts">{facts}</div>
<div class="toc"><a href="#start">Make one</a><a href="#size">Growing</a><a href="#ranks">Ranks</a><a href="#emblem">Emblem &amp; tag</a><a href="#dormant">Inactive guilds</a><a href="#tips">Tips</a><a href="#faq">FAQ</a></div>
<h2 id="start">The 30-second version {conf("high")}</h2><ol class="musts">{quick}</ol>
<h2 id="size">Growing your guild</h2><p>A new guild holds 20. Mariel adds 5 slots at a time, up to 200, and each step costs 10,000 mesos times the new size.</p>
<table class="tbl compact"><thead><tr><th>Max members</th><th>That step</th><th>Total from 20</th></tr></thead><tbody>{rows}</tbody></table>
<p class="muted" style="margin-top:8px">Totals add up every step in between, in mesos. Going all the way to 200 costs 40,500,000, plus the 500,000 to make the guild.</p>
<h2 id="ranks">Ranks and permissions</h2><div class="els">{ranks}</div><p>{e(Gd["rankNote"])}</p>
<h2 id="emblem">Emblem, tag, journal and chat</h2><div class="grid two">{extras}</div>
<h3 style="margin-top:18px">Guild Tag prices</h3><table class="tbl compact"><thead><tr><th>Max members</th><th>Tag for 30 days</th></tr></thead><tbody>{tags}</tbody></table>
<p class="muted" style="margin-top:8px">{e(Gd["tagNote"])}</p>
<h2 id="dormant">If your guild goes quiet</h2><p class="callout warn">{e(Gd["dormant"])}</p>
<h2 id="tips">Tips</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in Gd["tips"])}</ul>
<p class="callout warn"><b>Not in the game yet:</b> {e(Gd["unknown"])}</p>
<p class="callout">🏮 Got your crew? Take 3 or 4 of them on <a href="/quests/the-road-home/">The Road Home</a>, the new Lv 41+ party quest, or the <a href="/party-quest/">KPQ</a> from Lv 21.</p>
{srcs(Gd["src"])}
<h2 id="faq">FAQ</h2>{faq_html(Gd["faq"])}"""
    side = '<div class="card"><h3>Guilds</h3><p><a href="#start">Make one</a></p><p><a href="#size">Expansion costs</a></p><p><a href="#ranks">Ranks</a></p><p><a href="#emblem">Emblem and tag</a></p><p><a href="/quests/the-road-home/">The Road Home PQ →</a></p></div>'
    write("/guilds/", page("/guilds/", "MapleStory Classic Guilds: How to Make One, Costs & Ranks",
                           "How to make a guild in MapleStory Classic: Mariel in Lith Harbor, Lv 25 and 500,000 mesos. Every expansion cost to 200, ranks, emblems and Guild Tags.", body,
                           crumbs=[("/", "Guide"), (None, "Guilds")], schema=faq_schema(Gd["faq"]), side_extra=side))

def build_road_home():
    """/quests/the-road-home/: the Forgotten Hollow party quest (v3.0.0, Dec 9). Zelya's older story chain is /quests/a-step-toward-home/."""
    R = G["roadHome"]
    path = "/quests/the-road-home/"
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in R["facts"])
    quick = "".join(f"<li>{e(x)}</li>" for x in R["quick"])
    stages = "".join(f'<li class="stage" id="stage-{i}"><span class="sn">{i}</span><div><h3>{e(s["title"])}</h3><p>{e(s["do"])}</p></div></li>' for i, s in enumerate(R["stages"], 1))
    body = f"""<h1>The Road Home: MapleStory Classic's Forgotten Hollow Party Quest</h1>
<p class="lede">The Forgotten Hollow Party Quest (FHPQ), new on Dec 9. Get Zelya home through five stages in 45 minutes, then raid her house for furniture.</p>
{guide_stamp("Nexon's Dec 9 and Dec 17 patch notes, plus launch-week party runs and the game files for the stages. ", CHECKED)}
{POP_BTN}<div class="facts">{facts}</div>
<div class="toc"><a href="#quick">30-second version</a><a href="#stages">Stages</a><a href="#rewards">Rewards</a><a href="#house">Zelya's house</a><a href="#tips">Tips</a><a href="#faq">FAQ</a></div>
<h2 id="quick">The 30-second version {conf("high")}</h2><ol class="musts">{quick}</ol>
<h2 id="stages">Stage by stage {conf("medium")}</h2>{f'<p>{e(R["before"])}</p>' if R.get("before") else ""}<ol class="stages">{stages}</ol>{f'<p class="muted">{e(R["stagesNote"])}</p>' if R.get("stagesNote") else ""}
<h2 id="rewards">Rewards</h2><div class="rws">{"".join(rw(x) for x in R["rewards"])}</div><p class="muted">{e(R["rewardNote"])}</p>
<h2 id="house">Zelya's house</h2><p>{e(R["box"])}</p><h3>Furniture from the house</h3><div class="rws">{"".join(rw(x) for x in R["furniture"])}</div>
<h2 id="tips">Tips</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in R["tips"])}</ul>
<p class="callout warn"><b>Still unknown:</b> {e(R["unknown"].replace("Not published yet: ", ""))}</p>
<p class="callout">📜 Zelya's story quests (Zelya's Map, Natural Adhesive and A Step Toward Home) are a separate chain: <a href="/quests/a-step-toward-home/">A Step Toward Home walkthrough</a>. New to the Hollow? <a href="/leveling/#lv-39-60">Where it is and where to train</a>.</p>
<p class="callout">🛡️ Need a party? <a href="/guilds/">Start a guild</a> for 500,000 mesos at Lv 25.</p>
{srcs(R["src"])}
<h2 id="faq">FAQ</h2>{faq_html(R["faq"])}"""
    side = ('<div class="card qside"><h3>At a glance</h3><p><b>Level:</b> 41+</p><p><b>Party:</b> 3 or 4</p><p><b>Start:</b> Moss Firefly, The Faded Threshold</p>'
            '<p><b>Channels:</b> Windia 10-14, Zenith 5-6</p><p><b>Time:</b> 45 minutes</p><p><a href="/party-quest/">KPQ guide →</a></p></div>')
    title = "The Road Home: MapleStory Classic Forgotten Hollow PQ Guide"  # Nexon's Dec 17 notes call it the Forgotten Hollow Party Quest
    write(path, page(path, title,
                     "The Road Home, MapleStory Classic's Forgotten Hollow party quest (FHPQ): Lv 41+, 3-4 players, every stage, the color puzzle, Darkwood and Zelya's house.", body,
                     crumbs=[("/", "Guide"), ("/quests/", "Quests"), (None, "The Road Home")], side_extra=side,
                     schema={"@context": "https://schema.org", "@type": "Article", "headline": title}))

VERDICT = {"must": ("Must do", "v-must"), "good": ("Worth it", "v-good"), "fun": ("For fun", "v-fun"), "skip": ("Skip it", "v-skip"), "future": ("Not out yet", "v-future")}
def mdlink(s):
    """[label](/path/) in already-escaped data text becomes an internal link (site paths only)."""
    return re.sub(r"\[([^\]]+)\]\((/[^)\s]*)\)", r'<a href="\2">\1</a>', s)
def qslug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def qhref(q):
    """The quest's own step-by-step page when it has one, else its card on /quests/."""
    gq = QGB.get(q["name"] if isinstance(q, dict) else q)
    return f'/quests/{gq["slug"]}/' if gq else f'/quests/#q-{qslug(q["name"] if isinstance(q, dict) else q)}'
def first_sentence(t):
    """First sentence of t, without splitting on Mr. / Dr. / Lv. and friends."""
    m = re.search(r"(?<!\bMr)(?<!\bMrs)(?<!\bDr)(?<!\bJr)(?<!\bLv)(?<!\bSt)\.(\s|$)", t or "")
    return (t[:m.start() + 1] if m else t or "").strip()

def build_quests():
    toNext = EXP["toNext"]
    bands = G["questBands"] + [[51, 99, None]]
    sections = ""
    chips = ""
    for lo, hi, total in bands:
        qs = [q for q in G["quests"] if lo <= q["lv"] <= hi and (QGB.get(q["name"]) or {}).get("status") != "removed"]  # removed chains keep their page, not a card
        if not qs: continue
        bid = f"lv{lo}-{hi}"
        label = f"Level {lo} to {hi}" if hi < 99 else f"Level {lo}+"
        chips += f'<a href="#{bid}">{f"{lo}–{hi}" if hi < 99 else f"{lo}+"}</a>'
        cards = ""
        for q in qs:
            gq = QGB.get(q["name"])
            if gq:  # the walkthrough data is newer and checked step by step, so it wins on the card too
                r = gq["rewards"]
                q = {**q, "task": gq["card"], "rewards": gq["cardRewards"], "exp": r["exp"] or q["exp"], "mesos": r["mesos"] or q["mesos"],
                     "verdict": "future" if gq["status"] == "future" else q["verdict"], "steps": len(gq["chain"]) or q["steps"],
                     "note": first_sentence(gq["missable"]), "link": f'/quests/{gq["slug"]}/'}
            need = toNext[min(q["lv"], len(toNext)) - 1]
            ratio = q["exp"] / need
            gauge = f"{ratio:.1f} levels at Lv {q['lv']}" if ratio >= 1 else f"{round(ratio * 100)}% of a level at Lv {q['lv']}"
            if q["lv"] < 8: gauge = "gets you to about Lv 8"
            vl, vc = VERDICT[q["verdict"]]
            rws = "".join(rw(r) for r in q["rewards"])
            note = f'<p class="qnote">{e(q["note"])}</p>' if q["note"] else ""
            step = f'<a class="q-steps" href="{q["link"]}">Step-by-step guide →</a>' if q.get("link") else ""
            cards += f'''<article class="quest {vc}" id="q-{qslug(q["name"])}" data-q="{qslug(q["name"])}">
<div class="q-top">{who(q["npcId"], q["npc"], "sprite")}<span class="verdict">{vl}</span></div>
<h3>{e(q["name"])}</h3><p class="meta">Lv {q["lv"]} · {e(q["npc"])}, {e(q["town"])}{f" · {q['steps']} quests" if q["steps"] > 1 else ""}</p>
<div class="gauge" title="EXP compared with what level {q["lv"]} needs"><i style="width:{min(100, round(ratio * 100))}%"></i></div>
<p class="q-nums"><b>{q["exp"]:,} EXP</b> <span>≈ {gauge}</span>{f" · <b>{q['mesos']:,}</b> mesos" if q["mesos"] else ""}</p>
<p>{e(q["task"])}</p>{f'<div class="rws">{rws}</div>' if rws else ""}{note}
<div class="q-acts"><button type="button" class="q-done" aria-pressed="false">Mark done</button>{step}</div></article>'''
        tot = f'<span class="muted">{total:,} EXP of shared quests in this band</span>' if total else ""
        sections += f'<h2 id="{bid}">{label} <span class="band-prog" data-band="{bid}"></span></h2>{tot}<div class="qgrid" data-bandgrid="{bid}">{cards}</div>'
    C = G["citizen"]
    crow = "".join(f'<tr><td data-th="Quest"><b>{e(n)}</b></td><td data-th="Level">{lv}</td><td data-th="Reward">{e(r)}</td><td data-th="Notes">{e(nt)}</td></tr>' for n, lv, r, nt in C["rows"])
    legend = "".join(f'<span class="verdict {c}">{l}</span>' for l, c in VERDICT.values())
    body = f"""<h1>MapleStory Classic Quest Guide: Best Quests by Level</h1>
<p class="lede">The quests worth your time from level 1 to 65, with the EXP each one is worth at the level you can start it, the rewards, and the ones to skip.</p>
{guide_stamp("Quest tracker data, launch week. ")}
<div class="toc">{chips}<a href="#citizenship">Citizenship</a><a href="#faq">FAQ</a></div>
<p class="legend">{legend}</p>
<p class="callout" style="margin-top:12px">✅ Tap <b>Step-by-step guide</b> on any quest for every NPC, item, monster and reward, in order. Tap <b>Mark done</b> as you finish quests; your progress stays on this device. The bar under each quest shows its EXP as a share of the level you'd be doing it at.</p>
<label class="q-hide"><input type="checkbox" id="q-hide"> Hide quests I've marked done</label>
{sections}
<h2 id="citizenship">Citizenship quests</h2><p>{e(C["intro"])}</p>
<p class="callout" style="margin:10px 0 12px">🏠 Grades, donation items, every story arc and housing: <a href="/citizenship/">Citizenship guide</a>.</p>
<table class="tbl"><thead><tr><th>Quest</th><th>Level</th><th>Reward</th><th>Notes</th></tr></thead><tbody>{crow}</tbody></table>
<p class="callout" style="margin-top:12px">Your 2nd job advancement quests at level 30 pay 9,560 EXP too. See <a href="/job-advancement/">Job up</a>.</p>
{srcs(G["questSrc"])}
<h2 id="faq">FAQ</h2>{faq_html(G["questFaq"])}"""
    side = '<div class="card"><h3>Must-do quests</h3>' + "".join(f'<p><a href="{qhref(q)}">{e(q["name"])}</a> <span class="muted">Lv {q["lv"]}</span></p>' for q in G["quests"] if q["verdict"] == "must" and not (QGB.get(q["name"]) or {}).get("status") == "future") + "</div>"
    write("/quests/", page("/quests/", "MapleStory Classic Quest Guide: Best Quests by Level (1–65)",
                           "The best MapleStory Classic quests by level, from Maple Island to level 65: EXP, mesos and rewards, citizenship quests and which ones to skip.", body,
                           crumbs=[("/", "Guide"), (None, "Quests")], schema=faq_schema(G["questFaq"]), side_extra=side))

def quest_title(name):
    for t in (f"{name} Quest Guide: MapleStory Classic Walkthrough", f"{name}: MapleStory Classic Quest Guide", f"{name} Quest Guide (MapleStory Classic)"):
        if len(t) <= 60: return t
    for t in (f"{name} | MapleStory Classic", f"{name} | Maple Classic"):
        if len(t) <= 60: return t
    return name

def removed_quest_page(card, g):
    """A quest chain Nexon took out of the game (status "removed" in questguides.json): what it was, when it went and where its NPCs'
    live quests are now. Keeps the old address for people searching the quest names (Echoes of the Abyss and A Fragile Sanctuary, Nov 18)."""
    R, st, path = g["removed"], g["start"], f'/quests/{g["slug"]}/'
    now = "".join(f'<tr><td data-th="Who or what"><b>{e(w)}</b></td><td data-th="Live quest">{f"<a href={chr(34)}{e(u)}{chr(34)}>{e(q)}</a>" if u else e(q)}</td>'
                  f'<td data-th="What it asks">{e(t)}</td></tr>' for w, q, u, t in R["now"])
    names = " and ".join(e(c["name"]) for c in g["chain"])
    unk = ('<h2 id="unconfirmed">Still being confirmed</h2><ul class="qtips">' + "".join(f"<li>{e(t)}</li>" for t in g["unknowns"]) + "</ul>") if g["unknowns"] else ""
    body = (f'<h1>{e(card["name"])}: removed from the game</h1><p class="lede">{e(g["summary"])}</p>'
            f'<p class="stamp" data-pagefind-ignore><b>✓ Checked {e(g["checked"])}</b><span>{e(g["inGame"]).rstrip(".")}. How sure we are: {conf(g["conf"])}</span></p>'
            f'<p class="qverdict"><span class="verdict v-skip">Removed {e(R["date"])}</span></p>'
            f'<p class="callout warn"><b>Not in the game anymore.</b> {names} left MapleStory Classic in the {e(R["date"].split(",")[0])} update.</p>'
            f'<h2 id="quick">The 30-second version</h2><ol class="musts">{"".join(f"<li>{e(m)}</li>" for m in R["quick"])}</ol>'
            f'<h2 id="now">Where these quests are now</h2><table class="tbl compact"><thead><tr><th>Who or what</th><th>Live quest</th><th>What it asks</th></tr></thead><tbody>{now}</tbody></table>'
            f'<h2 id="was">What the chain was</h2><p>{e(R["was"])}</p>{unk}'
            '<p class="callout">📜 Every live quest worth doing, by level: <a href="/quests/">the quest guide</a>. Where to train there: <a href="/leveling/#lv-39-60">Lv 39 to 60</a>.</p>'
            f'{srcs(g["sources"])}')
    side = (f'<div class="card qside"><h3>At a glance</h3><p><span class="verdict v-skip">Removed</span> {conf(g["conf"])}</p><p><b>Was:</b> Lv {g["level"]}+, {e(st["npc"])}</p>'
            f'<p><b>Removed:</b> {e(R["date"])}</p><p class="toc-s"><a href="#quick">30-second version</a><a href="#now">Where they are now</a><a href="#was">What it was</a></p>'
            '<p><a href="/quests/">← All quests</a></p></div>')
    write(path, page(path, g["title"], g["desc"], body, crumbs=[("/", "Guide"), ("/quests/", "Quests"), (None, card["name"])], side_extra=side))

# Dec 19 pilot (the SEO and AI search plan, "Change gameplan" tab): these 10 walkthroughs get an opening answer sentence, a
# "Questions players ask" block with FAQPage markup, an "Updated" date next to "Facts checked", and links to other quests they mention.
# QA_CONTROL is the matched control group: it stays exactly as it is until the Jan 9 read-out, so pilot pages don't link to it either.
# Don't add or move a slug before then. If the pilot wins, wave 2 (Jan 12) widens QA_PILOT.
QA_PILOT = {"arwen-and-the-glass-shoe", "caretakers-ledger", "what-shumi-lost", "maya-and-the-weird-medicine", "jane-and-the-mushroom",
            "mr-wetbottoms-secret-book", "jane-the-alchemist", "luke-the-security-guys-wish-to-travel", "mystery-of-niora-hospital", "another-of-mayas-collections"}
QA_CONTROL = {"rowen-the-fairy-and-the-cursed-doll", "special-taste-of-florina-beach", "dr-bettys-research-on-plants", "shadow-of-the-world-tree",
              "pias-present-for-a-friend", "icarus-and-the-flying-medicine", "the-lonely-light", "alex-the-runaway-kid", "a-step-toward-home", "icarus-dream"}

def qa_opening(name, g, lv, where):
    """One answer-first sentence pair: what it is, who it's for, the level and where it starts (under 30 words)."""
    n = len(g["chain"])
    rep = "repeatable " if g["repeatable"] else ""
    kind = f'{"an" if str(n).startswith("8") or n in (11, 18) else "a"} {rep}{n}-quest chain' if n > 1 else f'a {rep}quest'
    jobs = g["jobs"] or "All jobs"
    jobs = "all jobs" + jobs[8:] if jobs.lower().startswith("all jobs") else jobs
    return f'{name} is {kind} for {jobs}, from level {lv}. It starts with {g["start"]["npc"]} at {where}.'

def qa_pay(r):
    """Every reward in one line, from the full rewards list (the card chips leave some out)."""
    def nm(it): return it["name"] + (f' x{it["count"]:,}' if (it.get("count") or 0) > 1 else "")
    def anyof(xs): return ", ".join(xs[:-1]) + " or " + xs[-1] if len(xs) > 1 else xs[0]
    bits = [b for b in (f'{r["exp"]:,} EXP' if r["exp"] else "", f'{r["mesos"]:,} mesos' if r["mesos"] else "", f'+{r["fame"]} fame' if r.get("fame") else "") if b]
    bits += [nm(it) for it in r["items"] if not it.get("random") and not it.get("choice")]
    rnd, ch = [nm(it) for it in r["items"] if it.get("random")], [nm(it) for it in r["items"] if it.get("choice")]
    if rnd: bits.append(f"one random item: {anyof(rnd)}" if len(rnd) <= 4 else f"one of {len(rnd)} random items (all listed under Rewards)")
    if ch: bits.append(f"your pick of {anyof(ch)}")
    return ", ".join(bits[:-1]) + " and " + bits[-1] if len(bits) > 1 else "".join(bits)

def qa_rows(name, g, lv, where):
    """3 to 5 questions players ask, answered only from this quest's data (plus any hand-written ones in its "faq")."""
    st, r, n = g["start"], g["rewards"], len(g["chain"])
    first = st["npc"].split()[0]
    places = [p for p in (st["map"], st["town"]) if p]
    dirs = [s for s in re.split(r"(?<=[.!?])\s+", st["directions"] or "") if s and not (s.startswith(first) and any(p in s for p in places))]
    rows = [(f'Where is {st["npc"]} in MapleStory Classic?', " ".join([f'{st["npc"]} is in {where}.'] + dirs))]
    rows += [tuple(x) for x in g.get("faq", [])]
    jobs = g["jobs"] or "All jobs"
    who_can = ("Any job can do it" + (f" ({jobs.split('(', 1)[1]}" if "(" in jobs else "") + ".") if jobs.lower().startswith("all jobs") else f"It's for {jobs}."
    rows.append((f"What level do you need for {name}?", f"Level {lv}. {who_can}" + (" First: " + " ".join(g["prereqs"]) if g["prereqs"] else "")))
    pay = qa_pay(r)
    lead = f"Each turn-in pays {pay}." if g["repeatable"] else (f'{"Both" if n == 2 else f"All {n}"} quests together pay {pay}.' if n > 1 else f"You get {pay}.")
    long_list = sum(1 for it in r["items"] if it.get("random")) > 4  # its "other" line talks about the list on the page, so leave it there
    other = r["other"] if r["other"] and not r["other"].startswith("Numbers are per") and not long_list else ""
    rows.append((f"What are the rewards for {name}?", " ".join(x for x in (lead, other) if x)))
    if g["repeatable"]:
        rows.append((f"Can you repeat {name}?", "Yes. You can hand it in again every time you have the items."))
    if g["missable"]:
        rows.append((f"What can you miss in {name}?", g["missable"]))
    return rows[:5]

def qa_links(s, self_slug):
    """Link the first mention of each other live walkthrough in already-escaped text. Skips text that's already a link, and control pages."""
    for gq in sorted(QG["quests"], key=lambda q: -len(q["name"])):
        if gq["slug"] in (self_slug, *QA_CONTROL) or gq["status"] == "removed": continue
        en = e(gq["name"])
        parts = re.split(r"(<a\b.*?</a>)", s)
        for i in range(0, len(parts), 2):
            if en in parts[i]:
                parts[i] = parts[i].replace(en, f'<a href="/quests/{gq["slug"]}/">{en}</a>', 1)
                break
        s = "".join(parts)
    return s

def build_quest_pages():
    """One step-by-step page per quest: where to start, what to bring, every step, rewards and tips."""
    toNext = EXP["toNext"]
    for card in G["quests"]:  # chains Nexon cut keep their address, with a short page that points to the live quests
        if (QGB.get(card["name"]) or {}).get("status") == "removed":
            removed_quest_page(card, QGB[card["name"]])
    order = [q for q in G["quests"] if q["name"] in QGB and QGB[q["name"]]["status"] != "removed"]
    for i, card in enumerate(order):
        g = QGB[card["name"]]
        key, path = qslug(card["name"]), f'/quests/{g["slug"]}/'
        lv, r, st = g["level"] or card["lv"], g["rewards"], g["start"]
        future = g["status"] == "future"
        vl, vc = VERDICT["future" if future else card["verdict"]]
        need = toNext[min(lv, len(toNext)) - 1]
        ratio = (r["exp"] or 0) / need
        share = ((f"{ratio:.1f} levels" if ratio >= 1 else f"{round(ratio * 100)}% of a level") + f" at Lv {lv}") if r["exp"] else ""
        if lv < 8 and r["exp"]: share = "enough to reach about Lv 8"
        where = st["map"] + (f", {st['town']}" if st["town"] and st["town"] not in st["map"] else "")

        # The 30-second version
        need_bits = [f'{c["count"]:,} {c["name"]}' if c["count"] else c["name"] for c in g["collect"] if c["from"]][:4]
        kill_bits = [f'{k["count"]:,} {k["monster"]}' if k["count"] else k["monster"] for k in g["kills"]][:3]
        got = []
        for x in g["cardRewards"]:
            n, _, lab = x.partition("|")
            got.append(f"{n} {lab}" if lab.startswith("x") else (lab or n))
        money = ", ".join(b for b in [f'{r["exp"]:,} EXP' if r["exp"] else "", f'{r["mesos"]:,} mesos' if r["mesos"] else ""] if b)
        musts = [f"<b>Start:</b> talk to {e(st['npc'])} in {e(where)}{f' at Lv {lv}' if lv > 1 else ''}."]
        if need_bits: musts.append("<b>Collect:</b> " + e(", ".join(need_bits)) + ".")
        if kill_bits: musts.append("<b>Defeat:</b> " + e(", ".join(kill_bits)) + ".")
        musts.append("<b>You get:</b> " + e(", ".join(([money] if money else []) + got)) + ".")

        fame = f' · +{r["fame"]} fame' if r.get("fame") else ""
        exp_b = f'{r["exp"]:,}' if r["exp"] else "–"
        mes_b = f'{r["mesos"]:,}' if r["mesos"] else "–"
        facts = (f'<div class="facts qfacts"><div><b>Lv {lv}+</b><span>{e(g["jobs"] or "All jobs")}</span></div>'
                 f'<div><b>{e(st["npc"])}</b><span>{e(st["town"] or st["map"])}</span></div>'
                 f'<div><b>{exp_b}</b><span>EXP{(" · " + e(share)) if share else ""}</span></div>'
                 f'<div><b>{mes_b}</b><span>mesos{fame}</span></div></div>')

        sid = st.get("npcId") or (card["npcId"] if st["npc"] == card["npc"] else None)
        sprite = who(sid, st["npc"]) if sid else ""
        dirs = f'<p>{e(st["directions"])}</p>' if st["directions"] else ""
        start = (f'<h2 id="start">Where to start</h2><div class="qstart">{sprite}<div><p><b>{e(st["npc"])}</b> · {e(where)}</p>{dirs}</div></div>'
                 + go_html(st["map"], tip=False))
        pilot = g["slug"] in QA_PILOT
        link = (lambda s: qa_links(s, g["slug"])) if pilot else (lambda s: s)
        pre = ('<h2 id="before">Before you start</h2><ul class="qtips">' + "".join(f"<li>{link(e(x))}</li>" for x in g["prereqs"]) + "</ul>") if g["prereqs"] else ""
        chain = ""
        if len(g["chain"]) > 1:
            chain = (f'<p class="qchain"><b>This guide covers {len(g["chain"])} quests:</b> '
                     + " › ".join(e(c["name"]) + (f' <span class="muted">(Lv {c["level"]})</span>' if c.get("level") and len({x.get("level") for x in g["chain"]}) > 1 else "") for c in g["chain"]) + "</p>")

        def src_cell(froms, note):
            out = ""
            for f in froms:
                maps = (": " + e(", ".join(f["maps"]))) if f["maps"] else ""
                out += f'<span class="qsrc">{mob_img(f["monster"], "msm")}<span><b>{e(f["monster"])}</b>{maps}</span></span>'
            return out + (f'<span class="qnote2">{e(note)}</span>' if note else "") or "–"
        rows = "".join(
            f'<tr><td data-th="Item"><span class="rw">{gicon(c["name"])}<span><b>{e(c["name"])}</b></span></span></td>'
            f'<td data-th="How many" class="{"qn" if c["count"] else "qn0"}"><b>{format(c["count"], ",") if c["count"] else "–"}</b></td><td data-th="Where to get it">{src_cell(c["from"], c["note"])}</td></tr>'
            for c in g["collect"])
        krows = "".join(
            f'<tr><td data-th="Monster"><span class="rw">{mob_img(k["monster"], "msm")}<span><b>{e(k["monster"])}</b></span></span></td>'
            f'<td data-th="How many" class="{"qn" if k["count"] else "qn0"}"><b>{format(k["count"], ",") if k["count"] else "–"}</b></td><td data-th="Where">{e(", ".join(k["maps"])) or "–"}</td></tr>'
            for k in g["kills"])
        hunt = []
        for nm in [m for c in g["collect"] for f in c["from"] for m in f["maps"]] + [m for k in g["kills"] for m in k["maps"]]:
            if nm in DIR["maps"] and nm not in hunt and nm != st["map"]: hunt.append(nm)
        gos = "".join(go_html(nm, lead=f"<b>{e(nm)}:</b> ", tip=False) for nm in hunt[:3])
        needs = ""
        if rows or krows:
            needs = '<h2 id="need">What you need</h2>'
            if rows: needs += f'<table class="tbl qneed"><thead><tr><th>Item</th><th>How many</th><th>Where to get it</th></tr></thead><tbody>{rows}</tbody></table>'
            if krows: needs += f'<h3 class="qh3">Monsters to defeat</h3><table class="tbl qneed"><thead><tr><th>Monster</th><th>How many</th><th>Where</th></tr></thead><tbody>{krows}</tbody></table>'
            if gos: needs += f'<h3 class="qh3">Getting to the hunting spots</h3>{gos}'

        steps = ""
        for n, x in enumerate(g["steps"]):
            meta = " · ".join(e(v) for v in (x["npc"], x["map"]) if v)
            meta = f'<span class="qs-m">{meta}</span>' if meta else ""
            steps += f'<li class="qstep"><label><span><span class="qs-t">{e(x["text"])}</span>{meta}</span><input type="checkbox" aria-label="Step {n + 1} done"></label></li>'
        stepsec = (f'<section data-qpage="{key}"><h2 id="steps">Step by step <span class="qp-prog" aria-live="polite"></span></h2>'
                   '<p class="muted qhint">Tick each step as you finish it. Your ticks stay on this device.</p>'
                   f'<ol class="steps qsteps">{steps}</ol>'
                   '<p class="qp-act"><button type="button" class="q-done qp-done" aria-pressed="false">Mark quest done</button></p></section>')

        def rline(it):
            tags = " ".join(t for t, on in (("choose one", it.get("choice")), ("random", it.get("random"))) if on)
            cnt = f' x{it["count"]:,}' if (it.get("count") or 0) > 1 else ""
            tag = f' <span class="chip c-tag">{e(tags)}</span>' if tags else ""
            note = f'<small>{e(it["note"])}</small>' if it.get("note") else ""
            return f'<li><span class="rw">{gicon(it["name"])}<span><b>{e(it["name"])}{cnt}</b>{tag}{note}</span></span></li>'
        nq = len(g["chain"]) or 1
        each = " each" if r["other"].startswith("Numbers are per") else ""
        rew = (f'<h2 id="rewards">Rewards</h2><div class="facts stats qrw"><div class="hot"><b>{exp_b}</b><span>EXP{each}</span></div>'
               f'<div><b>{mes_b}</b><span>Mesos{each}</span></div><div><b>{("+" + str(r["fame"])) if r.get("fame") else "–"}</b><span>Fame</span></div>'
               f'<div><b>{nq}</b><span>Quest{"s" if nq > 1 else ""}</span></div></div>'
               + (f'<p class="muted">That EXP is {e(share)}.</p>' if share else "")
               + (f'<ul class="qrlist">{"".join(rline(it) for it in r["items"])}</ul>' if r["items"] else "")
               + (f'<p>{e(r["other"])}</p>' if r["other"] else ""))

        miss = f'<p class="callout warn" style="margin-top:14px"><b>Don&#39;t miss:</b> {e(g["missable"])}</p>' if g["missable"] else ""
        fut = (f'<p class="callout warn" style="margin-top:14px"><b>Not out yet.</b> This quest opens {e(g["opens"] or "with the Forgotten Hollow update")}. '
               'The steps come from the quest data already in the game, so details may change when it goes live.</p>') if future else ""
        tips = ('<h2 id="tips">Tips</h2><ul class="qtips">' + "".join(f"<li>{link(mdlink(e(t)))}</li>" for t in g["tips"]) + "</ul>") if g["tips"] else ""
        faq_rows = qa_rows(card["name"], g, lv, where) if pilot else []
        faq = f'<h2 id="faq">Questions players ask</h2>{faq_html(faq_rows)}' if faq_rows else ""
        unk = ('<h2 id="unconfirmed">Still being confirmed</h2><ul class="qtips">' + "".join(f"<li>{e(t)}</li>" for t in g["unknowns"])
               + '</ul><p class="muted">We update this page as players confirm these. Know the answer? Use the feedback box below.</p>') if g["unknowns"] else ""
        prev, nxt = (order[i - 1] if i else None), (order[i + 1] if i + 1 < len(order) else None)
        qnav = ('<nav class="qnav" aria-label="More quests">'
                + (f'<a href="{qhref(prev)}"><span>← Lv {prev["lv"]}</span>{e(prev["name"])}</a>' if prev else "<span></span>")
                + '<a class="all" href="/quests/">All quests</a>'
                + (f'<a class="nx" href="{qhref(nxt)}"><span>Lv {nxt["lv"]} →</span>{e(nxt["name"])}</a>' if nxt else "<span></span>")
                + "</nav>")

        title = g.get("title") or quest_title(card["name"])  # an entry's own title/desc win (written from what people search, e.g. Bing)
        tail = f"start at {st['npc']} in {st['town'] or st['map']} (Lv {lv}), what to bring, where it drops and every reward."
        desc = f"How to do {card['name']} in MapleStory Classic, step by step: {tail}"
        if len(desc) > 160: desc = f"{card['name']} in MapleStory Classic, step by step: where to start, what to bring, every step and every reward."
        if not 120 <= len(desc) <= 158:  # search snippets cut past 158, and under 120 wastes the space; pages already in range keep their text
            desc = next((d for d in (f"{card['name']} in MapleStory Classic, step by step: {tail}",
                                     f"{card['name']} in MapleStory Classic (Lv {lv}+), step by step: who to talk to, what to bring, where it drops and every reward.")
                         if 120 <= len(d) <= 158), desc)
        desc = g.get("desc") or desc
        ingame = f'{e(g["inGame"]).rstrip(".")}. ' if g["inGame"] else ""
        checked = g.get("checked") or QG["checked"]
        if pilot:  # answer first, and one date line: when the page last changed (the same date as its Article markup) and when its facts were checked
            lede = f'<p class="lede">{e(qa_opening(card["name"], g, lv, where))} {e(g["summary"])}</p>'
            stamp_ = (f'<p class="stamp" data-pagefind-ignore><b>✓ Facts checked {checked}</b><span>Updated <time datetime="__DATEMOD__">__DATEMOD_HUMAN__</time>. '
                      f'{ingame}How sure we are: {conf(g["conf"])}</span></p>')
        else:
            lede = f'<p class="lede">{e(g["summary"])}</p>'
            stamp_ = f'<p class="stamp" data-pagefind-ignore><b>✓ Checked {checked}</b><span>{ingame}How sure we are: {conf(g["conf"])}</span></p>'
        body = (f'<h1>{e(card["name"])}: step-by-step guide</h1>{lede}{stamp_}'
                f'<p class="qverdict"><span class="verdict {vc}">{vl}</span></p>{POP_BTN}{fut}{facts}'
                f'<h2 id="quick">The 30-second version</h2><ol class="musts">{"".join(f"<li>{m}</li>" for m in musts)}</ol>'
                f'{miss}{start}{pre}{chain}{needs}{stepsec}{rew}{tips}{faq}{unk}{qnav}{srcs(g["sources"])}')
        side = (f'<div class="card qside"><h3>At a glance</h3><p><span class="verdict {vc}">{vl}</span> {conf(g["conf"])}</p>'
                f'<p><b>Level:</b> {lv}+</p><p><b>Start:</b> {e(st["npc"])}, {e(st["town"] or st["map"])}</p><p><b>Steps:</b> {len(g["steps"])}</p>'
                '<p class="toc-s"><a href="#quick">30-second version</a><a href="#start">Where to start</a>'
                + ('<a href="#need">What you need</a>' if needs else "") + '<a href="#steps">Step by step</a><a href="#rewards">Rewards</a>'
                + ('<a href="#tips">Tips</a>' if tips else "") + ('<a href="#faq">Questions</a>' if faq else "")
                + '</p><p><a href="/quests/">← All quests</a></p></div>')
        write(path, page(path, title, desc, body, crumbs=[("/", "Guide"), ("/quests/", "Quests"), (None, card["name"])],
                         schema={"@context": "https://schema.org", "@type": "Article", "headline": title}, side_extra=side,
                         extra_ld=[faq_schema(faq_rows)] if faq_rows else None))

def build_money():
    Mo = G["money"]
    bid = {b["id"]: b for b in G["bosses"]}
    stages = "".join(f'<div class="card mstage"><span class="lvpill">{e(s["lv"])}</span><h3>{e(s["title"])}</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in s["items"])}</ul></div>' for s in Mo["stages"])
    market = "".join(f'<tr><td data-th="Item"><span class="rw">{gicon(n)}<span><b>{e(n)}</b>{("<small class=show-sm>" + e(note) + "</small>") if note else ""}</span></span></td><td data-th="Sold for"><b>{p:,}</b></td><td class="hide-sm" data-th="Note">{e(note)}</td></tr>' for n, p, note in Mo["market"])
    trends = "".join(f'<div class="trend {d}"><b>{e(v)}</b><span>{e(n)}</span></div>' for n, v, d in Mo["trends"])
    snap = "".join(f'<tr><td data-th="Item"><span class="rw">{gicon(n)}<span><b>{e(n.split("|")[-1])}</b>{("<small class=show-sm>" + e(note) + "</small>") if note else ""}</span></span></td><td data-th="Mesos"><b>{p:,}</b></td><td class="hide-sm" data-th="Note">{e(note)}</td></tr>' for n, p, note in Mo.get("snapshot", []))
    mobid = {"Orange Mushroom": 1210102, "Stump": 130100, "Red Snail": 130101, "Slime": 210100}
    vendor = "".join(f'<tr><td data-th="Drop"><span class="rw">{gicon(n)}<b>{e(n)}</b></span></td><td data-th="Dropped by">{_img(mob_src(mobid[m]), m, "sprite sm")}{e(m)}</td><td data-th="NPC pays"><b>{p:,}</b></td></tr>' for n, m, p in Mo["vendor"])
    have = {qslug(q["name"]) for q in G["quests"]}
    qa = lambda n: f'<a href="{qhref(n.split(" (")[0])}"><b>{e(n)}</b></a>' if qslug(n.split(" (")[0]) in have else f'<a href="/quests/#citizenship"><b>{e(n)}</b></a>'
    quests = "".join(f'<tr><td data-th="Quest">{qa(n)}</td><td data-th="Level">{lv}</td><td data-th="Mesos"><b>{m:,}</b></td></tr>' for n, lv, m in Mo["quests"])
    bosses = "".join(f'<a class="card bosscard" href="/bosses/#{i}">{boss_sprite(bid[i], "sprite")}<h3>{e(n)}</h3><p><b>{e(v)}</b> mesos per kill</p></a>' for n, i, v in Mo["bosses"])
    crafts = "".join(f'<tr><td data-th="Craft"><span class="rw">{gicon(n.split(" /")[0].replace(" x500", ""))}<b>{e(n)}</b></span></td><td data-th="Profession">{e(p)}</td><td data-th="Profit per craft"><b>{e(v)}</b></td></tr>' for n, p, v in Mo["crafts"])
    body = f"""<h1>MapleStory Classic Money Making Guide: How to Make Mesos</h1>
<p class="lede">How to make mesos at every stage of your run: what to sell, what to keep, which quests pay best, and which bosses are worth farming.</p>
{guide_stamp("Free Market data from launch week. ")}
<p class="callout" style="margin-top:12px">🔎 <b>Selling something right now?</b> The <a href="/prices/">price check</a> takes you straight to its live price, and <a href="/prices/#farms">this week's money farms</a> tell you which mobs to hunt.</p>
<div class="toc"><a href="#stages">By level</a><a href="#market">Prices</a><a href="#trends">Trends</a><a href="#vendor">Vendor list</a><a href="#quests">Meso quests</a><a href="#bosses">Bosses</a><a href="#crafting">Crafting</a><a href="#merch">Merching</a><a href="#faq">FAQ</a></div>
<h2 id="stages">Making mesos by level</h2><div class="grid">{stages}</div>
<h2 id="market">What sells on the Free Market</h2><table class="tbl compact"><thead><tr><th>Item</th><th>Mesos</th><th class="hide-sm">Note</th></tr></thead><tbody>{market}</tbody></table>
<p class="muted" style="margin-top:8px">{e(Mo["marketNote"])}</p>
<h3 style="margin-top:18px">Latest snapshot</h3><table class="tbl compact"><thead><tr><th>Item</th><th>Mesos</th><th class="hide-sm">Note</th></tr></thead><tbody>{snap}</tbody></table><p class="muted" style="margin-top:8px">{e(Mo.get("snapshotNote", ""))}</p>
<h2 id="trends">Where prices are heading</h2><p class="muted" style="margin-bottom:10px">{e(Mo.get("trendsNote", ""))}</p><div class="trends">{trends}</div><p class="callout" style="margin-top:12px">{e(Mo["trendTip"])}</p>
<h2 id="vendor">Early drops worth vendoring</h2><p>Many drops sell back to NPCs for very little in Classic, but these early weapons pay well. Keep one you can use, then sell the duplicates.</p>
<table class="tbl compact"><thead><tr><th>Drop</th><th>Dropped by</th><th>NPC pays</th></tr></thead><tbody>{vendor}</tbody></table>
<h2 id="quests">Quests that pay the most mesos</h2><table class="tbl compact"><thead><tr><th>Quest</th><th>Level</th><th>Mesos</th></tr></thead><tbody>{quests}</tbody></table>
<h2 id="bosses">Bosses worth farming</h2><div class="grid">{bosses}</div>
<h2 id="crafting">Crafting for profit</h2><table class="tbl compact"><thead><tr><th>Craft</th><th>Profession</th><th>Profit per craft</th></tr></thead><tbody>{crafts}</tbody></table>
<p class="muted" style="margin-top:8px">Based on NPC sell-back and closed-test numbers. Check Free Market prices before you craft in bulk. See the <a href="/crafting/">crafting guide</a> for what to keep.</p>
<h2 id="merch">Merching basics</h2><p class="callout">🏪 Store permits, pricing, scams and bots: <a href="/free-market/">Free Market guide</a>.</p><ul>{"".join(f"<li>{e(x)}</li>" for x in Mo["merch"])}</ul>
<div class="callout warn"><b>Don't:</b><ul style="margin:6px 0 0">{"".join(f"<li>{e(x)}</li>" for x in Mo["dont"])}</ul></div>
{srcs(Mo["src"])}
<h2 id="faq">FAQ</h2>{faq_html(Mo["faq"])}"""
    side = '<div class="card"><h3>Quick money</h3><p><a href="/prices/">Price check (this week)</a></p><p><a href="/prices/#farms">Money farms this week</a></p><p><a href="#market">Launch-week prices</a></p><p><a href="#quests">Meso quests</a></p><p><a href="/bosses/">Boss timers</a></p><p><a href="/crafting/">What to keep</a></p></div>'
    write("/money-making/", page("/money-making/", "MapleStory Classic Money Making: Best Ways to Make Mesos",
                                 "How to make mesos in MapleStory Classic: Free Market prices, what to sell and keep, the best meso quests, boss meso drops, crafting profit and merching tips.", body,
                                 crumbs=[("/", "Guide"), (None, "Money making")], schema=faq_schema(Mo["faq"]), side_extra=side))

PC_ITEMS = []  # filled by build_prices, read by the search index

def short(s, n=110):
    """Trim a context line for search results at a word boundary."""
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",;:·(") + "…"

def build_prices():
    P = PRICES
    for k, v in CRAFT["items"].items():
        if v.get("icon"): G["icons"].setdefault(k, v["icon"])
    icons = dict(G["icons"])
    uses = {}
    for pr in CRAFT["professions"]:
        for k in pr.get("keep", []):
            uses.setdefault(k[0], []).append(pr["name"])
    quoted = {n: v for n, v in P["prices"].items()}
    names = sorted(set(icons) | set(CRAFT["items"]) | set(quoted), key=str.lower)
    items = [{"n": n, "ic": icons.get(n), "from": CRAFT["items"].get(n, {}).get("from", []), "use": uses.get(n, []), "p": quoted.get(n)} for n in names]
    PC_ITEMS[:] = items
    pdata = {"items": items, "sites": P["sites"], "week": P["week"], "api": API}
    chips = "".join(f'<button type="button" class="pc-chip" data-item="{e(n)}">{gicon(n)}{e(n)}</button>' for n in P["popular"])
    mobs = CRAFT["mobs"]
    farms = ""
    for i, f in enumerate(P["picks"], 1):
        drops = "".join(f'<span class="rw">{gicon(d)}<span><b>{e(d)}</b><small>{"~" + format(quoted[d][0], ",") + " mesos" if d in quoted else "price: check"}</small></span></span>' for d in f["drops"])
        spr = _img(mob_src(mobs[f["mob"]]), f["mob"], "sprite") if f["mob"] in mobs else ""
        farms += f'''<li class="farm"><span class="farm-n">{i}</span><div class="farm-art">{spr}</div><div class="farm-body">
<h3>{e(f["title"])}</h3><p class="meta">{e(f["mob"])}, lv {f["lv"]} · {e(f["map"])} · good from lv {f["from"]}</p>
<div class="rws">{drops}</div><p>{e(f["why"])}</p>{go_html(f["map"])}</div></li>'''
    sites = "".join(f'<li><a href="{u}" target="_blank" rel="noopener"><b>{e(n)}</b></a> <span class="muted">{e(d)}</span></li>' for n, u, d in P["sites"])
    tips = "".join(f"<li>{e(t)}</li>" for t in P["tips"])
    plist = "".join(f'<tr><td data-th="Item"><span class="rw">{gicon(n)}<b>{e(n)}</b></span></td><td data-th="Usual price"><b>{v[0]:,}</b>{" <small class=muted>few sales</small>" if "few sales" in v[1] else ""}</td></tr>' for n, v in sorted(quoted.items(), key=lambda kv: -kv[1][0]))
    body = f'''<h1>MapleStory Classic Price Check: What's It Worth?</h1>
<p class="lede">Type any item and jump straight to its live price. Then see which mobs are worth farming for mesos right now.</p>
<div class="pcbox" id="pc">
<label for="pc-q" class="pc-l">🔎 What are you selling?</label>
<input id="pc-q" type="search" placeholder="Try Iron Ore or Squishy Shoes" autocomplete="off" spellcheck="false">
<div class="pc-out" id="pc-out" aria-live="polite"></div>
<p class="pc-pop">Popular right now</p>
<div class="pc-chips" role="group" aria-label="Popular items">{chips}</div>
<script type="application/json" id="pc-data">{json.dumps(pdata).replace("</", "<\\/")}</script>
</div>
<p class="muted" style="margin-top:10px">Tapping a price button opens that site and copies the item name, so you can paste it straight into their search.</p>
<h2 id="farms">Money farms right now 💰</h2>
<p class="lede" style="margin-top:0">Picked {e(P["week"])}. These mobs dropped the items selling for the most that day, and you can reach them early. The Dec 9 and Dec 17 patches changed some training maps since, so check an item's live price above before you farm it.</p>
<ol class="farms">{farms}</ol>
<p class="go-credit">{e(P["note"])} Prices: <a href="{P["sourceUrl"]}" target="_blank" rel="noopener">{e(P["source"])}</a>, usual sold price over the last 24 hours on {e(P["week"])}.</p>
<h2 id="list">The prices we track, most valuable first</h2>
<p>The drops from the money farms above and the most-searched items, so you can scan your inventory in one go. These are the usual sold prices on NiaDB on {e(P["week"])}. For anything else, use the search box up top: it opens the live price in one tap.</p>
<details class="pc-list"><summary>Show all {len(quoted)} prices</summary><table class="tbl compact"><thead><tr><th>Item</th><th>Mesos</th></tr></thead><tbody>{plist}</tbody></table></details>
<h2 id="tips">Price check like a pro</h2><ol class="musts">{tips}</ol>
<h2 id="sites">Where the live prices come from</h2><ul class="pc-sites">{sites}</ul>
<p class="muted">We don't copy their data. The buttons send you to them, and the few prices quoted on this page link back to the source.</p>
<p class="callout" style="margin-top:16px">💰 Want the bigger picture? <a href="/money-making/">How to make mesos</a> and <a href="/free-market/">selling on the Free Market</a>.</p>'''
    write("/prices/", page("/prices/", "MapleStory Classic Price Check: Item Prices & Money Farms",
                           "Check what any MapleStory Classic item is worth in one tap, plus the best mobs to farm for mesos right now, with directions from town.", body,
                           crumbs=[("/", "Guide"), (None, "Price check")]))

EVENT_AT = {"The Journey Begins": "2026-10-21T18:00:00Z", "Housing": "2026-10-21T18:00:00Z", "Mark of the Beta": "2026-10-21T18:00:00Z",
            "Halloween": "2026-10-28T00:00:00Z", "GM events": "2026-10-22T00:00:00Z", "Excavation Site and Stumpy": "2026-10-21T18:00:00Z", "Forgotten Hollow": "2026-11-18T16:00:00Z", "Moon Bunny's Rice Cake": "2026-11-18T16:00:00Z",
            "Guilds": "2026-12-09T19:00:00Z", "The Road Home": "2026-12-09T19:00:00Z", "King Clang": "2026-12-09T19:00:00Z", "Happyville": "2026-12-09T19:00:00Z",
            "New Year's Celebration": "2026-12-31T00:00:00Z", "Winter Box": "2027-01-06T00:00:00Z", "Thanksgiving: Pumpkin Pie and Turkeys": "2026-11-18T18:00:00Z",
            "The New Journey Begins": "2026-11-18T18:00:00Z", "Zenith, a second world": "2026-11-18T18:00:00Z"}
EVENT_END = {"Moon Bunny's Rice Cake": "2026-12-09T23:59:00Z", "Thanksgiving: Pumpkin Pie and Turkeys": "2026-12-08T23:59:00Z", "The New Journey Begins": "2026-12-16T23:59:00Z",
             "Happyville": "2027-01-05T23:59:00Z", "New Year's Celebration": "2027-01-01T23:59:00Z", "Winter Box": "2027-01-19T23:59:00Z"}

def news_parts():
    """The old /news/ page, in pieces. Since Dec 2 they live on /events/ (the News page had few visitors), and /news/ redirects there.
    The anchors stay the same (#launch, #events, #e-<event>, #deadlines, #rules, #patches, #p<date>) so old links still land."""
    N = G["news"]
    covered = {ev["name"] for ev in L["events"]["now"] + L["events"]["past"]}  # these already have a card and a guide on /events/
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in N["launch"])
    tips = "".join(f"<li>{e(t)}</li>" for t in N["tips"])
    evts = ""
    for ev in N["events"]:
        if ev["name"] in covered: continue
        at = EVENT_AT.get(ev["name"])
        end = EVENT_END.get(ev["name"])
        when = f'<span class="tag when"{f" data-at={chr(34)}{at}{chr(34)}" if at else ""}{f" data-end={chr(34)}{end}{chr(34)}" if end else ""}>{e(ev["when"])}</span>'
        lv = f'<span class="tag">{e(ev["lv"])}</span>' if ev["lv"] else ""
        evts += f'<article class="card evt" id="e-{qslug(ev["name"])}"><div class="evt-top"><span class="evt-emo" aria-hidden="true">{ev["emoji"]}</span><span class="evt-live" aria-live="polite"></span></div><h3>{e(ev["name"])} {conf(ev["conf"])}</h3><p class="evt-meta">{when}{lv}</p><p>{e(ev["text"])}</p>{f'<a class="evt-go" href="{EVENT_LINK[ev["name"]]}">Full guide →</a>' if ev["name"] in EVENT_LINK else ""}</article>'
    dl = "".join(f'<tr><td data-th="When"><b>{e(d)}</b></td><td data-th="What">{e(t)}</td></tr>' for d, t in N["deadlines"])
    rules = "".join(f"<li>{e(r)}</li>" for r in N["rules"])
    patches = "".join(f'<article class="upd" id="p{e(pn["date"])}"><p class="upd-d"><time datetime="{e(pn["date"])}">{date.fromisoformat(pn["date"]).strftime("%b %-d, %Y")}</time></p><h3>{e(pn["title"])}</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in pn["items"]) + "</ul></article>" for pn in reversed(N["patches"]))
    side = "".join(f'<p><a href="#e-{qslug(ev["name"])}">{ev["emoji"]} {e(ev["name"])}</a> <span class="muted">{e(ev["when"])}</span></p>' for ev in N["events"] if ev["name"] not in covered)
    return {"facts": facts, "tips": tips, "evts": evts, "dl": dl, "rules": rules, "patches": patches, "src": srcs(N["src"]), "faq": N["faq"], "side": side}

L = load("launch.json")
G["icons"].update(L["icons"])
EVENT_LINK = {"The Journey Begins": "/events/#journey", "Housing": "/citizenship/#housing", "Mark of the Beta": "/events/#mark", "Halloween": "/events/#halloween",
              "Moon Bunny's Rice Cake": "/events/#moonbunny", "Thanksgiving: Pumpkin Pie and Turkeys": "/events/#thanksgiving", "The New Journey Begins": "/events/#newjourney",
              "Forgotten Hollow": "/leveling/#lv-39-60", "Happyville": "/happyville/", "Guilds": "/guilds/", "The Road Home": "/quests/the-road-home/",
              "King Clang": "/bosses/#king-clang", "New Year's Celebration": "/happyville/#newyear", "Winter Box": "/happyville/#winterbox",
              "3rd job test server": "/roadmap/#next"}

def deadline_bar():
    items = sorted(L["deadlines"], key=lambda d: d["end"])
    main = next(d for d in items if d.get("main"))
    rest = "".join(f'<li data-dl><b>{e(d["when"])}</b><span class="dl-left" data-left="{d["end"]}"></span><span class="dl-what">{e(d["what"])}</span></li>' for d in items if not d.get("main"))
    return f'''<div class="dlbar" aria-label="Deadlines"><div class="dl-main" data-dl><span class="dl-emo" aria-hidden="true">🎁</span><div><b>{e(main["what"])} by {e(main["when"].split(",")[0])}</b><span>{e(main["tip"])}</span></div><span class="dl-left" data-left="{main["end"]}"></span></div>
<ul class="dl-list">{rest}</ul></div>'''

def build_citizenship():
    C = L["citizenship"]
    H = C["housing"]
    quick = "".join(f"<li>{e(x)}</li>" for x in C["quick"])
    towns = ""
    for t in C["towns"]:
        perks = "".join(f'<div class="kp sm">{gicon(p)}<div><b>{e(p.split("|")[-1])}</b><span>{e(d)}</span></div></div>' for p, d in t["perks"])
        faces = "".join(f'<figure class="npcfig">{npc_img(i, n, "")}<figcaption>{e(n)}</figcaption></figure>' for i, n in t["neighbors"])
        towns += f'''<article class="card town" id="{t["id"]}"><p class="town-h"><span aria-hidden="true">{t["emoji"]}</span><b>{e(t["name"])}</b><span class="tag">{e(t["best"])}</span></p>
<p class="meta">Sign up: {e(t["clerk"])} · House: {e(t["home"])}</p><div class="perks">{perks}</div>
<p class="faces-h">Neighbors you'll greet</p><div class="faces">{faces}</div><p class="muted" style="margin:0">VIP neighbors from grade 5: {e(t["vip"])}.</p></article>'''
    grows = "".join(f'<tr data-g="{g}"><td data-th="Grade"><b>{g}</b><span class="gname">{e(n)}</span></td><td data-th="Level">{lv}</td><td data-th="Points">{"&lt;&nbsp;" if g >= C.get("pointsCut", 99) else ""}{pts:,}</td><td class="hide-sm" data-th="Discount">{d}</td><td class="hide-sm" data-th="Storage fee">{fee}</td><td data-th="Unlocks">{e(u)}</td></tr>' for g, n, lv, pts, d, fee, u, _ in C["grades"])
    opts = "".join(f'<option value="{g}">Grade {g}: {e(n)}</option>' for g, n, *_ in C["grades"])
    don = lambda lst: "".join(f'<span class="rw">{gicon(n)}<span>{e(n)}<small>Grade {g} · +{p:,}</small></span></span>' for n, g, p in lst)
    arcs = "".join(f'<tr><td data-th="Level"><b>Lv {lv}</b><span class="gname">Grade {g}</span></td><td data-th="Henesys"><b>{e(ha)}</b><span class="gname">{e(hr)}</span></td><td data-th="Kerning"><b>{e(ka)}</b><span class="gname">{e(kr)}</span></td></tr>' for lv, g, ha, hr, ka, kr in C["arcs"])
    hfacts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in H["facts"])
    homes = "".join(f'<div class="card"><h3>{e(n)}</h3><p>{e(t)}</p></div>' for _, n, t in H["homes"])
    place = "".join(f'<div class="card"><span class="evt-emo" aria-hidden="true">{em}</span><h3>{e(n)}</h3><p>{e(t)}</p></div>' for em, n, t in H["place"])
    hnpc = "".join(f'<tr><td data-th="Who"><b>{e(r)}</b></td><td data-th="Henesys">{e(a)}</td><td data-th="Kerning">{e(b)}</td></tr>' for r, a, b in H["npcs"])
    slots = "".join(f'<tr><td data-th="Your grade"><b>{e(g)}</b></td><td data-th="Up to">{n} pieces</td><td data-th="Each +2 slots">{e(c)}</td></tr>' for g, n, c in H["slots"])
    body = f"""<h1>MapleStory Classic Citizenship &amp; Housing Guide</h1>
<p class="lede">Pick a town, say hi to the neighbors every day, and work your way up to a house of your own. Here's every grade, what it unlocks and the fastest way up.</p>
{guide_stamp("Launch client data via NiaMeowDB and maplestory.quest, plus Nexon's Oct 29 notes. ", CHECKED)}
<div class="toc"><a href="#start">Start</a><a href="#town">Which town?</a><a href="#grades">Grades</a><a href="#points">Earning points</a><a href="#stories">Story quests</a><a href="#housing">Housing</a><a href="#gotchas">Gotchas</a><a href="#faq">FAQ</a></div>
<h2 id="start">The 30-second version</h2><ol class="musts">{quick}</ol>
<h2 id="town">Henesys or Kerning?</h2><div class="grid two">{towns}</div>
<p class="callout" style="margin-top:14px">{e(C["both"])}</p>
<h2 id="grades">The 10 grades</h2>
<div class="gpick"><label for="gsel">I'm at</label><select id="gsel"><option value="0">Not a citizen yet</option>{opts}</select><p id="gout" aria-live="polite"></p></div>
<table class="tbl compact grades"><thead><tr><th>Grade</th><th>Lv</th><th>Points</th><th class="hide-sm">Discount</th><th class="hide-sm">Storage fee</th><th>Unlocks</th></tr></thead><tbody>{grows}</tbody></table>
<p class="muted" style="margin-top:8px">{e(C["gradeNote"])} Discounts cover cabs and some store items in your town. Storage fee is mesos per item (100 without citizenship).</p>
<script type="application/json" id="gdata" data-cut="{C.get("pointsCut", 99)}">{json.dumps(C["grades"])}</script>
<h2 id="points">How to earn points</h2>
<h3>Every day: greet a neighbor</h3><p>{e(C["daily"])}</p>
<h3 style="margin-top:18px">Every week: donate 30 of one item</h3><p>{e(C["donateNote"])}</p>
<div class="grid two" style="margin-top:10px"><div class="card"><h3>🍄 Henesys donation pool</h3><div class="rws">{don(C["donations"]["henesys"])}</div></div><div class="card"><h3>🌃 Kerning donation pool</h3><div class="rws">{don(C["donations"]["kerning"])}</div></div></div>
<p class="callout" style="margin-top:14px">💡 Stash snail shells, mushroom caps and tails while you level. When the board asks for them, you're done in one click.</p>
<h2 id="stories">Story quests</h2><p>{e(C["arcNote"])}</p>
<table class="tbl compact"><thead><tr><th>Level</th><th>Henesys</th><th>Kerning</th></tr></thead><tbody>{arcs}</tbody></table>
<h2 id="housing">Housing 🏠</h2><p>Housing opens with Grand Launch on Oct 21. Get to grade 2 in Henesys or Kerning and you can buy a place in that town.</p>
<div class="facts">{hfacts}</div>
<div class="grid two" style="margin-top:14px">{homes}</div>
<h3 style="margin-top:20px">What you can put in it</h3><div class="grid">{place}</div>
<h3 id="furniture" style="margin-top:20px">How much furniture fits {conf("high")}</h3><p>{e(H["slotsNote"])}</p>
<table class="tbl compact"><thead><tr><th>Your grade</th><th>Up to</th><th>Each +2 slots</th></tr></thead><tbody>{slots}</tbody></table>
<h3 style="margin-top:20px">Who to talk to</h3><table class="tbl compact"><thead><tr><th>Who</th><th>Henesys</th><th>Kerning</th></tr></thead><tbody>{hnpc}</tbody></table>
<ul style="margin-top:12px">{"".join(f"<li>{e(x)}</li>" for x in H["extra"])}</ul>
<div class="kp shoes">{gicon("Resident's Chair")}<div><b>Resident's Chair</b><span>{e(C["chair"].split(": ", 1)[1])}</span></div></div>
<p class="callout warn"><b>Still unknown:</b> {e(H["unknown"].replace("Not known yet: ", ""))}</p>
<h2 id="gotchas">Gotchas</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in C["gotchas"])}</ul>
<p class="callout">📜 Want the rest of the best quests by level? See the <a href="/quests/">quest guide</a>.</p>
{srcs(C["src"])}
<h2 id="faq">FAQ</h2>{faq_html(C["faq"])}"""
    side = '<div class="card"><h3>Citizenship</h3><p><a href="#town">Henesys or Kerning?</a></p><p><a href="#grades">Grade planner</a></p><p><a href="#points">Donation items</a></p><p><a href="#housing">Housing</a></p></div>'
    write("/citizenship/", page("/citizenship/", "MapleStory Classic Citizenship Guide: Henesys or Kerning?",
                                "MapleStory Classic citizenship guide: Henesys or Kerning, all 10 grades and what they unlock, donation items, the Resident's Chair and buying a house.", body,
                                crumbs=[("/", "Guide"), (None, "Citizenship")], schema=faq_schema(C["faq"]), side_extra=side))

def build_events():
    V = L["events"]
    own_page = {"happyville": "/happyville/"}  # events with a page of their own: the card goes straight there
    def card(ev, go):
        end = f' data-end="{ev["end"]}"' if ev["end"] else ""
        href, label = (own_page[ev["id"]], "Full guide →") if ev["id"] in own_page else (f'#{ev["id"]}', f"{go} ↓")
        return f'''<article class="card evt"><div class="evt-top"><span class="evt-emo" aria-hidden="true">{ev["emoji"]}</span><span class="evt-live" aria-live="polite"></span></div>
<h3>{e(ev["name"])} {conf(ev["conf"])}</h3><p class="evt-meta"><span class="tag when" data-at="{ev["at"]}"{end}>{e(ev["when"])}</span><span class="tag">{e(ev["lv"])}</span></p><p>{e(ev["blurb"])}</p><a class="evt-go" href="{href}">{label}</a></article>'''
    now = "".join(card(ev, "How to do it") for ev in V["now"])
    past = "".join(card(ev, "The old guide") for ev in V["past"])
    def stage_list(steps, npc_names):
        out = ""
        for i, s in enumerate(steps, 1):
            art = npc_img(s["npc"], npc_names.get(s["npc"], ""), "sprite") if s.get("npc") else "".join(_img(mob_src(m), "", "sprite sm") for m in s.get("mobs", []))
            out += f'<li class="stage"><span class="sn">{i}</span><div><h3>{e(s["title"])}</h3>{f"<div class=sprites>{art}</div>" if art else ""}<p>{e(s["do"])}</p></div></li>'
        return out
    tiles = lambda rows: "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in rows)
    bullets = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    MB, TG, NJ, HV = V["moonbunny"], V["thanksgiving"], V["newjourney"], V["happyville"]
    NY, WB = HV["newyear"], HV["winter"]
    # The full guide lives on /happyville/ (its own page ranks for event searches); these short sections keep the old anchors working.
    happy = f"""<h2 id="happyville">Happyville 🎄</h2><div class="facts">{tiles(HV["facts"])}</div>
<p style="margin-top:14px">{e(HV["short"])}</p><p><a class="btn btn-primary" href="/happyville/">Full Happyville guide →</a></p>
<h2 id="newyear">New Year's Celebration 🎆</h2><p>{e(NY["how"])}</p><p><a href="/happyville/#newyear">The New Year Hill shop →</a></p>
<h2 id="winterbox">Winter Box 🏂</h2><p>{e(WB["how"])}</p><p><a href="/happyville/#winterbox">What's in a Winter Box →</a></p>"""
    days = "".join(f'<tr><td data-th="Check-in"><b>Day {d}</b></td><td data-th="Gift">{e(g)}</td></tr>' for d, g in NJ["days"])
    M = V["mark"]
    msteps = ""
    for i, s in enumerate(M["steps"], 1):
        art = npc_img(s["npc"], "", "sprite") if s["npc"] else (_img(mob_src(s["mob"]), "", "sprite") if s["mob"] else "")
        # The clue goes in the heading: players search the riddle line itself.
        h = f'{e(s["title"])}: “…{e(s["clue"])}…”' if s["clue"] else e(s["title"])
        msteps += f'<li class="stage"><span class="sn">{i}</span><div><h3>{h}</h3>{f"<div class=sprites>{art}</div>" if art else ""}<p>{e(s["do"])}</p></div></li>'
    J = V["journey"]
    jfacts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in J["facts"])
    Hw = V["halloween"]
    hfacts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in Hw["facts"])
    hsteps = ""
    for i, s in enumerate(Hw["steps"], 1):
        art = npc_img(s["npc"], "Malady", "sprite") if s.get("npc") else "".join(_img(mob_src(m), "", "sprite sm") for m in s.get("mobs", []))
        hsteps += f'<li class="stage"><span class="sn">{i}</span><div><h3>{e(s["title"])}</h3>{f"<div class=sprites>{art}</div>" if art else ""}<p>{e(s["do"])}</p></div></li>'
    maybe = "".join(rw(x) for x in Hw["maybe"])
    NP = news_parts()
    body = f"""<h1>MapleStory Classic News, Updates, Events &amp; Patch Notes</h1>
<p class="lede">What's on in Classic World right now, how to finish each event fast, every patch in plain words, and the dates that matter.</p>
{guide_stamp("Nexon's notices through Dec 23 and patch notes, plus Discord posts, community recaps and player guides. ", "Dec 27, 2026")}
<div class="toc"><a href="#launch">Right now</a><a href="#now">On now</a><a href="#events">Coming up</a><a href="#deadlines">Deadlines</a><a href="#happyville">Happyville</a><a href="#newyear">New Year</a><a href="#winterbox">Winter Box</a><a href="#patches">Patch notes</a><a href="#rules">Rule changes</a><a href="#past">Past events</a><a href="#faq">FAQ</a></div>
<h2 id="launch">The 30-second version</h2><div class="facts">{NP["facts"]}</div>
<ol class="musts" style="margin-top:16px">{NP["tips"]}</ol>
<h2 id="now">What's on</h2><div class="grid">{now}</div>
<h2 id="events">Open now and coming up</h2><p class="muted" style="margin-bottom:12px">Live content comes from Nexon's patch notes. Later dates are from the MapleStory Fest roadmap (Oct 17) and can move. The whole plan, and every update so far, is on the <a href="/roadmap/">roadmap page</a>.</p><div class="grid">{NP["evts"]}</div>
<h2 id="deadlines">Deadlines</h2><table class="tbl compact"><thead><tr><th>When</th><th>What</th></tr></thead><tbody>{NP["dl"]}</tbody></table>
{happy}
<h2 id="patches">Patch notes since Founder's Access</h2><p class="muted" style="margin-bottom:6px">Newest first, in our words. Nexon's own notices are linked under the list.</p>{NP["patches"]}
{NP["src"]}
{_pf_skip(tipjar_box(ask=TIP_NOW)) if COFFEE else ""}
<h2 id="rules">Rule changes worth knowing</h2><ul>{NP["rules"]}</ul>
<h2 id="past">Past events</h2><p>The New Journey Begins ended Dec 16, Moon Bunny on Dec 9 (both at 23:59 UTC, 3:59 PM PST), Thanksgiving on Dec 8 and the launch events on Nov 18. We're keeping the guides in case Nexon brings them back.</p><div class="grid">{past}</div>
<h2 id="newjourney">The New Journey Begins 🎁</h2><div class="npcs">{npc_img(9010000, "Maple Administrator")}</div>
<ol class="musts">{bullets(NJ["how"])}</ol>
<div class="facts" style="margin-top:14px">{tiles(NJ["facts"])}</div>
<h3 style="margin-top:20px">The 14 gifts</h3><table class="tbl compact"><thead><tr><th>Check-in</th><th>Gift</th></tr></thead><tbody>{days}</tbody></table>
<p class="muted" style="margin-top:8px">{e(NJ["note"])}</p>
<h2 id="moonbunny">Moon Bunny's Rice Cake 🐰</h2><div class="facts">{tiles(MB["facts"])}</div>
<ol class="stages" style="margin-top:16px">{stage_list(MB["steps"], {1012112: "Tory"})}</ol>
<h3 style="margin-top:20px">Tory's seed shop</h3><div class="rws">{"".join(rw(x) for x in MB["shop"])}</div><p class="muted">{e(MB["shopNote"])}</p>
<h2 id="thanksgiving">Thanksgiving: Pumpkin Pie and Turkeys 🦃</h2><div class="facts">{tiles(TG["facts"])}</div>
<ol class="stages" style="margin-top:16px">{stage_list(TG["steps"], {9201029: "Grandma Benson"})}</ol>
<h3 style="margin-top:20px">What the Turkeys drop</h3><div class="rws">{"".join(rw(x) for x in TG["foods"])}</div><p class="muted">{e(TG["foodNote"])}</p>
<h2 id="mark">Mark of the Beta walkthrough 🗺️</h2><p>{e(M["intro"])}</p>
<ol class="stages">{msteps}</ol>
<div class="kp shoes">{gicon("Mark of the Beta")}<div><b>Your reward</b><span>{e(M["reward"])}</span></div></div>
<p class="muted">{e(M["note"])}</p><p class="callout">{e(M["rings"])}</p>
<h2 id="journey">The Journey Begins 🎁</h2><div class="npcs">{npc_img(9010000, "Maple Administrator")}</div>
<ol class="musts">{"".join(f"<li>{e(x)}</li>" for x in J["how"])}</ol>
<div class="facts" style="margin-top:14px">{jfacts}</div>
<p style="margin-top:14px">{e(J["gifts"])}</p>
<p class="muted" style="margin-top:8px">{e(J["note"])}</p>
<h2 id="halloween">Malady's Halloween 🎃</h2><div class="facts">{hfacts}</div>
<ol class="stages" style="margin-top:16px">{hsteps}</ol>
<h3 style="margin-top:20px">Rewards and goodies</h3><div class="rws">{maybe}</div><p class="muted">{e(Hw["maybeNote"])}</p>
<h3 style="margin-top:18px">Tips</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in Hw["tips"])}</ul>
<p class="callout warn">{e(Hw["note"])}</p>
{srcs(V["src"])}
<h2 id="faq">FAQ</h2>{faq_html(NP["faq"] + V["faq"])}"""
    side = ('<div class="card"><h3>On now</h3>' + "".join(f'<p><a href="#{ev["id"]}">{ev["emoji"]} {e(ev["name"])}</a> <span class="muted">{e(ev["when"])}</span></p>' for ev in V["now"])
            + '<h3>Coming up</h3>' + NP["side"]
            + '<h3>Ended</h3>' + "".join(f'<p><a href="#{ev["id"]}">{ev["emoji"]} {e(ev["name"])}</a></p>' for ev in V["past"]) + '<p><a href="#patches">Patch notes →</a></p></div>')
    write("/events/", page("/events/", "MapleStory Classic News, Updates, Events & Patch Notes",
                           "MapleStory Classic news and events: the Dec 17 patch notes (v3.1.0) in plain words, Happyville to Jan 5, New Year's, Winter Boxes and every key deadline.", body,
                           crumbs=[("/", "Guide"), (None, "Events & patch notes")], schema=faq_schema(NP["faq"] + V["faq"]), side_extra=side))

def build_happyville():
    """/happyville/ (Dec 9 to Jan 5, plus New Year's and Winter Box to Jan 19). Its own page so event searches land on it; /events/ keeps a short version.
    Data: launch.json events.happyville. After Jan 19, take it out of NAV and NAV_GROUPS and keep the page as a past guide."""
    HV = L["events"]["happyville"]
    NY, WB = HV["newyear"], HV["winter"]
    names = {1022101: "Rooney", 2001000: "Cliff", 2001001: "Branch Snowman", 2002002: "Torr", 9201030: "Maple Claws"}
    tiles = lambda rows: "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in rows)
    chips = lambda xs: "".join(rw(x) for x in xs)
    steps = "".join(f'<li class="stage"><span class="sn">{i}</span><div><h3>{e(s["title"])}</h3>'
                    + (f'<div class="sprites">{npc_img(s["npc"], names.get(s["npc"], ""), "sprite")}</div>' if s.get("npc") else "")
                    + f'<p>{e(s["do"])}</p></div></li>' for i, s in enumerate(HV["steps"], 1))
    sched = "".join(f'<tr><td data-th="When"><b>{e(w)}</b></td><td data-th="Quest">{e(q)}</td><td data-th="You get">{e(r)}</td></tr>' for w, q, r in HV["schedule"])
    expiry = "".join(f'<tr><td data-th="Item">{e(i)}</td><td data-th="Expires"><b>{e(d)}</b></td></tr>' for i, d in HV["expiry"])
    title = "MapleStory Classic Happyville Guide: Christmas Event"
    body = f"""<h1>Happyville Guide: MapleStory Classic's Christmas Event</h1>
<p class="lede">Christmas is back in Classic World until Jan 5. Here's how to get into Happyville, every quest and what it pays, what your socks buy, and the New Year's and Winter Box events that follow.</p>
{guide_stamp("Nexon's Dec 9 and Dec 17 patch notes. ", CHECKED)}
{POP_BTN}<div class="facts">{tiles(HV["facts"])}</div>
<div class="toc"><a href="#start">30-second version</a><a href="#schedule">Daily &amp; weekly</a><a href="#walkthrough">Step by step</a><a href="#socks">Sock shop</a><a href="#furniture">Furniture Box</a><a href="#expiry">What expires when</a><a href="#newyear">New Year</a><a href="#winterbox">Winter Box</a><a href="#faq">FAQ</a></div>
<h2 id="start">The 30-second version {conf("high")}</h2><ol class="musts">{"".join(f"<li>{e(x)}</li>" for x in HV["quick"])}</ol>
<h2 id="schedule">What to do once, daily and weekly</h2>
<table class="tbl compact"><thead><tr><th>When</th><th>Quest</th><th>You get</th></tr></thead><tbody>{sched}</tbody></table>
<p class="muted" style="margin-top:8px">Every limit counts per world, so Windia and Zenith each get their own run. Nexon hasn't said which day the weekly quests reset.</p>
<h2 id="walkthrough">Step by step</h2><ol class="stages">{steps}</ol>
<div class="kp shoes">{gicon("Rudolph's Horn")}<div><b>Rudolph's Horn</b><span>{e(HV["horn"].split(": ", 1)[1])}</span></div></div>
<h3 style="margin-top:20px">Decorating the tree</h3><p>{e(HV["rudi"])}</p>
<h2 id="socks">Cliff's sock shop</h2><div class="rws">{chips(HV["socks"])}</div><p class="muted">{e(HV["socksNote"])}</p>
<h2 id="furniture">Maplemas Furniture Box: pick one</h2><div class="rws">{chips(HV["box"])}</div><p class="muted">{e(HV["boxNote"])} {e(HV["claws"])}</p>
<h2 id="tips">Tips</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in HV["tips"])}</ul>
<h2 id="expiry">What expires when</h2>
<table class="tbl compact"><thead><tr><th>Item</th><th>Expires</th></tr></thead><tbody>{expiry}</tbody></table>
<h2 id="newyear">New Year's Celebration 🎆</h2><div class="facts">{tiles(NY["facts"])}</div>
<p style="margin-top:14px">{e(NY["how"])}</p><h3>New Year Hill shop</h3><div class="rws">{chips(NY["shop"])}</div><p class="muted">{e(NY["note"])}</p>
<h2 id="winterbox">Winter Box 🏂</h2><div class="facts">{tiles(WB["facts"])}</div>
<p style="margin-top:14px">{e(WB["how"])}</p><h3>What's inside</h3><div class="rws">{chips(WB["prizes"])}</div><p class="muted">{e(WB["note"])}</p>
<p class="callout warn"><b>Still unknown:</b> {e(HV["unknown"].replace("Not published yet: ", ""))}</p>
<p class="callout">📰 The rest of the Dec 9 update: <a href="/guilds/">guilds</a>, <a href="/quests/the-road-home/">The Road Home</a>, <a href="/bosses/#king-clang">King Clang</a> and the <a href="/events/#patches">patch notes in plain words</a>.</p>
{srcs(HV["src"])}
<h2 id="faq">FAQ</h2>{faq_html(HV["faq"])}"""
    side = ('<div class="card"><h3>Happyville</h3><p><a href="#schedule">Daily and weekly list</a></p><p><a href="#walkthrough">Step by step</a></p>'
            '<p><a href="#socks">Sock shop</a></p><p><a href="#expiry">What expires when</a></p><p><a href="#newyear">New Year</a></p><p><a href="#winterbox">Winter Box</a></p>'
            '<p><a href="/events/">All events →</a></p></div>')
    write("/happyville/", page("/happyville/", title, HV["desc"], body,
                               crumbs=[("/", "Guide"), ("/events/", "Events"), (None, "Happyville")], schema=faq_schema(HV["faq"]), side_extra=side))

def build_roadmap():
    """/roadmap/: Nexon's Classic World roadmap (MapleStory Fest, Oct 17), what shipped when, and what's next. Data: guides.json → roadmap.
    Its own page because 'maple story classic road map' is searched about 1,900 times a month (Semrush, Dec 9). Update it after every patch."""
    R = G["roadmap"]
    tiles = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in R["facts"])
    link = lambda u, t: f'<a href="{e(u)}">{e(t)}</a>' if u else e(t)
    nxt = "".join(f'<tr><td data-th="When"><b>{e(n["when"])}</b></td><td data-th="What">{link(n.get("link", ""), n["what"])} {conf(n["conf"])}<br><span class="muted">{e(n["text"])}</span></td></tr>' for n in R["next"])
    plan = "".join(f'<tr><td data-th="Roadmap item"><b>{e(i["item"])}</b><br><span class="muted">{e(i["text"])}</span></td><td data-th="Nexon said">{e(i["said"])}</td><td data-th="Status">{link(i.get("link", ""), i["status"])}</td></tr>' for i in R["items"])
    done = "".join(f'<li class="stage"><span class="sn">{i}</span><div><h3>{e(s["title"])}</h3><p class="muted"><time datetime="{e(s["date"])}">{date.fromisoformat(s["date"]).strftime("%b %-d, %Y")}</time>'
                   f'{" · " + e(s["version"]) if s.get("version") else ""}</p><p>{e(s["text"])} <a href="/events/#p{e(s["date"])}">Patch notes →</a></p></div></li>' for i, s in enumerate(R["shipped"], 1))
    title = R["title"]
    body = f"""<h1>{e(R["h1"])}</h1>
<p class="lede">{e(R["lede"])}</p>
{guide_stamp(R["stamp"], CHECKED)}
<div class="facts">{tiles}</div>
<div class="toc"><a href="#start">30-second version</a><a href="#next">Coming next</a><a href="#roadmap">Nexon's roadmap</a><a href="#shipped">Every update so far</a><a href="#faq">FAQ</a></div>
<h2 id="start">The 30-second version {conf("high")}</h2><ol class="musts">{"".join(f"<li>{e(x)}</li>" for x in R["quick"])}</ol>
<h2 id="next">Coming next</h2>
<table class="tbl compact"><thead><tr><th>When</th><th>What</th></tr></thead><tbody>{nxt}</tbody></table>
<h2 id="roadmap">Nexon's roadmap</h2><p>{e(R["roadmapNote"])}</p>
<table class="tbl compact"><thead><tr><th>Roadmap item</th><th>Nexon said</th><th>Status</th></tr></thead><tbody>{plan}</tbody></table>
<h2 id="shipped">Every update so far</h2><ol class="stages">{done}</ol>
<p class="callout warn"><b>Still unknown:</b> {e(R["unknown"])}</p>
<p class="callout">📰 What's on right now: <a href="/events/">events and deadlines</a>, the <a href="/happyville/">Happyville guide</a>, <a href="/guilds/">guilds</a> and <a href="/quests/the-road-home/">The Road Home</a>.</p>
{srcs(R["src"])}
<h2 id="faq">FAQ</h2>{faq_html(R["faq"])}"""
    side = ('<div class="card"><h3>Roadmap</h3><p><a href="#next">Coming next</a></p><p><a href="#roadmap">Nexon\'s roadmap</a></p>'
            '<p><a href="#shipped">Every update so far</a></p><p><a href="/events/#patches">Patch notes →</a></p></div>')
    write("/roadmap/", page("/roadmap/", title, R["desc"], body,
                            crumbs=[("/", "Guide"), ("/events/", "Events"), (None, "Roadmap")], schema=faq_schema(R["faq"]), side_extra=side))

def build_market():
    Mk = L["market"]
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in Mk["facts"])
    permits = "".join(f'<tr><td data-th="Permit"><span class="rw">{gicon(n)}<span><b>{e(n)}</b><small class="show-sm">{e(note)}</small></span></span></td><td data-th="Cost"><b>{e(c)}</b></td><td data-th="Items">{i}</td><td class="hide-sm" data-th="Note">{e(d)} · {e(note)}</td></tr>' for n, c, d, i, note in Mk["permits"])
    li = lambda rows: "".join(f"<li><b>{e(a)}</b> <span class='muted'>{e(b)}</span></li>" for a, b in rows)
    scams = "".join(f'<div class="card"><span class="evt-emo" aria-hidden="true">{em}</span><h3>{e(n)}</h3><p>{e(t)}</p></div>' for em, n, t in Mk["scams"])
    B = Mk["bots"]
    body = f"""<h1>MapleStory Classic Free Market Guide: Selling, Prices &amp; Scams</h1>
<p class="lede">How to sell fast, price right, and keep your mesos (and your account) safe.</p>
{guide_stamp("Player-reported prices via NiaMeowDB, shop rules from item text. ")}
<div class="toc"><a href="#quick">Quick tips</a><a href="#how">How it works</a><a href="#shop">Your shop</a><a href="#sells">What sells</a><a href="#scams">Scams</a><a href="#bots">Bots &amp; bans</a><a href="#cash">NX to mesos</a><a href="#faq">FAQ</a></div>
<h2 id="quick">Sell like a pro</h2><ol class="musts">{"".join(f"<li>{e(x)}</li>" for x in Mk["quick"])}</ol>
<p class="callout" style="margin-top:12px">🔎 Price check: <a href="https://meowdb.com/msclassic/free-market" rel="nofollow noopener" target="_blank">NiaMeowDB's Free Market tracker</a> shows what items really sold for. Our own snapshot is on the <a href="/money-making/#market">mesos page</a>.</p>
<h2 id="how">How the Free Market works</h2><div class="facts">{facts}</div><ul style="margin-top:14px">{"".join(f"<li>{e(x)}</li>" for x in Mk["how"])}</ul>
<h2 id="shop">Opening your own shop</h2><table class="tbl compact"><thead><tr><th>Permit</th><th>Cost</th><th>Items</th><th class="hide-sm">Details</th></tr></thead><tbody>{permits}</tbody></table>
<p class="muted" style="margin-top:8px">A Regular permit costs about 22,000 mesos worth of NX at ~15 mesos per NX.</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in Mk["shopRules"])}</ul>
<h2 id="sells">Hot or not</h2><div class="grid two hotnot"><div class="card hot"><h3>🔥 Sells fast</h3><ul>{li(Mk["hot"])}</ul></div><div class="card not"><h3>🧊 Sits forever</h3><ul>{li(Mk["not"])}</ul></div></div>
<p class="muted" style="margin-top:8px">{e(Mk["hotNote"])} <a href="/money-making/#market">See the prices →</a></p>
<h2 id="scams">Scams to dodge</h2><div class="grid">{scams}</div>
<h2 id="bots">Bots, reports and bans</h2>
<p><b>Where they hang out:</b> {e(B["spots"])}</p>
<p><b>How to spot one:</b></p><ul>{"".join(f"<li>{e(x)}</li>" for x in B["signs"])}</ul>
<p><b>Report it:</b> {e(B["report"])}</p>
<p class="callout warn"><b>Don't buy mesos.</b> {e(B["bans"])}</p>
<h2 id="cash">Turning NX into mesos</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in Mk["cash"])}</ul>
<div class="rws">{rw("Regular Store Permit")}{rw("Megaphone|Megaphone · 350 NX")}{rw("Super Megaphone|Super Megaphone · 1,500 NX")}</div>
{srcs(Mk["src"])}
<h2 id="faq">FAQ</h2>{faq_html(Mk["faq"])}"""
    side = '<div class="card"><h3>Free Market</h3><p><a href="#quick">Quick tips</a></p><p><a href="#shop">Store permits</a></p><p><a href="#scams">Scams</a></p><p><a href="/money-making/">Mesos guide →</a></p></div>'
    write("/free-market/", page("/free-market/", "MapleStory Classic Free Market: How to Sell & Avoid Scams",
                                "MapleStory Classic Free Market guide: how shops and store permits work, how to price at the sold price, what sells, trade scams, bots and bans.", body,
                                crumbs=[("/", "Guide"), (None, "Free Market")], schema=faq_schema(Mk["faq"]), side_extra=side))

def endgame_html():
    Eg = L["endgame"]
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in Eg["facts"])
    maps = "".join(f'<tr><td data-th="Map">{"".join(_img(mob_src(m), "", "sprite sm") for m in ids[:1])}<b>{e(n)}</b><small class="show-sm">{e(mons)}</small></td><td class="hide-sm" data-th="Monsters">{e(mons)}</td><td data-th="EXP/hr">{e(xh)}</td><td class="hide-sm" data-th="Per level at 60">{e(hrs)}</td><td data-th="Best for">{e(best)}<small class="show-sm">{e(note)}</small></td><td class="hide-sm" data-th="Note">{e(note)}</td></tr>' for n, ids, mons, xh, hrs, best, note in Eg["maps"])
    hit = "".join(f'<tr data-lv="{lv}" data-av="{av}"><td data-th="Monster">{_img(mob_src(i), "", "sprite sm")}<b>{e(n)}</b><small class="show-sm">{e(w)}</small></td><td data-th="Lv">{lv}</td><td class="hide-sm" data-th="Where">{e(w)}</td><td class="hc-out" data-th="Hit chance">–</td></tr>' for n, i, lv, av, w in Eg["hit"])
    quests = "".join(f'<tr><td data-th="Quest"><b>{e(n)}</b></td><td data-th="Level">{e(lv)}</td><td data-th="Why">{e(w)}</td></tr>' for n, lv, w in Eg["quests"])
    return f"""<h2 id="endgame">Level 60 and beyond</h2><p>{e(Eg["intro"])}</p><div class="facts">{facts}</div>
<h3 style="margin-top:20px">Where to train past 55</h3><table class="tbl compact"><thead><tr><th>Map</th><th class="hide-sm">Monsters</th><th>EXP/hr</th><th class="hide-sm">Per level at 60</th><th>Best for</th><th class="hide-sm">Note</th></tr></thead><tbody>{maps}</tbody></table>
<p class="muted" style="margin-top:8px">{e(Eg["mapsNote"])} <a href="#exp">EXP calculator ↑</a></p>
<h3 style="margin-top:20px" id="hit">Can you hit it?</h3><p>Enter your level and accuracy (ACC) to see your chance to hit each high-level monster.</p>
<div id="hitchk"><div class="hc-in"><label>Your level<input id="hc-lv" type="number" min="1" max="100" value="60" inputmode="numeric"></label><label>Your ACC<input id="hc-acc" type="number" min="0" max="999" value="130" inputmode="numeric"></label></div>
<table class="tbl compact"><thead><tr><th>Monster</th><th>Lv</th><th class="hide-sm">Where</th><th>Hit chance</th></tr></thead><tbody>{hit}</tbody></table></div>
<p class="muted" style="margin-top:8px">{e(Eg["hitNote"])}</p>
<h3 style="margin-top:20px">Quests worth it past 55</h3><table class="tbl compact"><thead><tr><th>Quest</th><th>Level</th><th>Why</th></tr></thead><tbody>{quests}</tbody></table>
<p class="callout warn" style="margin-top:12px">{e(Eg["not"])}</p>{srcs(Eg["src"])}"""

def upd_ids():
    """Anchor id for each What's new entry: u<date>, then u<date>-2, -3 when one day has several."""
    seen, out = {}, []
    for u in UPDATES["entries"]:
        n = seen[u["date"]] = seen.get(u["date"], 0) + 1
        out.append(f'u{u["date"]}' + (f"-{n}" if n > 1 else ""))
    return out

def whatsnew_data():
    """Newest What's new entries for the home page pop-up (src/site.js shows the ones a visitor hasn't closed yet)."""
    return [{"k": f'{u["date"]}|{u["title"]}', "d": date.fromisoformat(u["date"]).strftime("%b %-d"), "t": u["title"], "items": u["items"], "u": f"/updates/#{uid}"}
            for u, uid in list(zip(UPDATES["entries"], upd_ids()))[:3]]

def build_updates():
    items = "".join(f'<article class="upd" id="{uid}"><p class="upd-d"><time datetime="{e(u["date"])}">{date.fromisoformat(u["date"]).strftime("%b %-d, %Y")}</time></p><h2>{e(u["title"])}</h2><ul>' + "".join(f"<li>{e(x)}</li>" for x in u["items"]) + "</ul></article>" for u, uid in zip(UPDATES["entries"], upd_ids()))
    body = f"""<h1>What's new on Maple Classic Guide</h1>
<p class="lede">Every fix and addition, newest first. Spotted something wrong? Use "Was this page right?" at the bottom of any page.</p>{items}"""
    write("/updates/", page("/updates/", "What's New | Maple Classic Guide", "What's new on the Maple Classic Guide: every new page, tool and data fix, logged after each MapleStory Classic World patch and event.", body,
                            crumbs=[("/", "Guide"), (None, "What's new")]))

def build_static():
    about = f'''<h1>About this guide</h1>
<p class="lede">A fan-made quick reference for MapleStory Classic World, built to stay open on your phone while you play.</p>
<h2>Where the data comes from</h2><p>We compile Classic-specific information from community databases and guides, chiefly <a href="https://meowdb.com/msclassic" rel="nofollow noopener">MeowDB</a> (becoming NiaDB), <a href="https://mapleclassic.wiki" rel="nofollow noopener">mapleclassic.wiki</a>, <a href="https://metaroad.gg/maplestory-classic" rel="nofollow noopener">Metaroad</a>, maplestory.quest (now offline) and launch-week player reports, and we link the source on each entry. All of it is rewritten in our own words.</p>
<h2>Huge thanks</h2><p>Most Classic numbers on this site trace back to the community's own research, above all <a href="https://meowdb.com/msclassic" rel="noopener">NiaMeowDB</a>. If you want the full database (every item, map and drop), go there. We link the exact source on each entry.</p>
<h2>How this site is made</h2><p>We gather Classic facts from the sources above, rewrite them as short answers, and tag how sure we are. AI tools helped us research and draft it, which is why every entry carries a confidence tag and a source link. We're checking routes and builds in game after launch and fix anything players report. No meso sellers, boosting or account services, ever.</p>
<h2>How sure are we?</h2><p>{conf("high")} several Classic sources agree. {conf("medium")} one Classic source, or partly our estimate. {conf("low")} unverified, or content that isn't live yet.</p>
{f'<h2>Support the guide</h2><p>No ads, no paywalls, no sign-ups, ever. The guide runs entirely on player donations. If it helped you, {coffee_btn()}</p>' if COFFEE else ""}
<h2>Found a mistake?</h2><p>Classic is new and numbers change with patches. Email <a href="mailto:robertlazau@gmail.com?subject=Maple%20Classic%20Guide%20fix">robertlazau@gmail.com</a> with what you saw in game and we'll fix it.</p>
<h2>Not affiliated with Nexon</h2><p>This is an unofficial fan site. MapleStory and related names are trademarks of Nexon Korea Corporation and Nexon America Inc.</p>'''
    write("/about/", page("/about/", "About & Sources | Maple Classic Guide", "Where the Maple Classic Guide gets its MapleStory Classic data, how we mark what's confirmed, and how to send us a fix. No ads, kept alive by players.", about, crumbs=[("/", "Guide"), (None, "About")]))
    priv = f'''<h1>Privacy policy</h1><p>Last updated {PRIVACY_UPDATED}.</p>
<p>This site doesn't ask for accounts. Your last job and level in the "Your run" picker, your quest ticks, and whether you turned game sounds on or the holiday snow off are saved only in your own browser. The snow and confetti effects are free open-source code served from this site, not from anyone else's server.</p>
<h2>Analytics</h2><p>We use Vercel Web Analytics to count page views and a few anonymous taps, like the coffee button and "Was this page right?". The coffee button first opens a short page on this site, so the tap counts as one page view, then sends you on to Buy Me a Coffee. Vercel Speed Insights measures how fast pages load on some visits. Neither uses cookies or tracks you across sites, and neither records what you type.</p>
<h2>Fixes and questions</h2><p>When you send something with "Something's off", your message and the page you were on reach us through Web3Forms, a form service. Adding your email is optional. If you add it, we use it only to answer you.</p>
<h2>No ads</h2><p>This site runs no ads and no ad trackers. It's kept alive by player donations through <a href="https://buymeacoffee.com/goldenboypro" rel="noopener">Buy Me a Coffee</a>, which has its own privacy policy if you choose to donate.</p>
<h2>Contact</h2><p><a href="mailto:robertlazau@gmail.com">robertlazau@gmail.com</a></p>'''
    write("/privacy/", page("/privacy/", "Privacy Policy | Maple Classic Guide", "Privacy policy for the Maple Classic Guide: no accounts, no ads, no ad trackers and cookie-free analytics. Your settings stay on your own device.", priv, crumbs=[("/", "Guide"), (None, "Privacy")]))
    nf = page("/404", "Page not found | Maple Classic Guide", "Page not found.", '<h1>Lost in the Ant Tunnel?</h1><p class="lede">That page doesn\'t exist. Use a Return Scroll:</p><p><a href="/">Back to the guide →</a></p>')
    with open(os.path.join(OUT, "404.html"), "w") as f:
        f.write(nf.replace(f'<link rel="canonical" href="{SITE}/404">', '<meta name="robots" content="noindex">').replace('<meta name="robots" content="max-image-preview:large">\n', ""))

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for n in ["style.css", "site.js", "favicon.svg", "og.png", "favicon-48.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png"]:
        p = os.path.join(ROOT, "src", n)
        if os.path.exists(p): shutil.copy(p, OUT)
    if os.path.isdir(os.path.join(ROOT, "src", "fonts")):
        shutil.copytree(os.path.join(ROOT, "src", "fonts"), os.path.join(OUT, "fonts"))
    vend = os.path.join(ROOT, "src", "vendor")  # open-source libraries site.js loads on demand (snow, confetti); licenses ship next to them
    if os.path.isdir(vend):
        os.makedirs(os.path.join(OUT, "vendor"), exist_ok=True)
        for n in os.listdir(vend):
            if n.endswith((".js", ".txt")): shutil.copy(os.path.join(vend, n), os.path.join(OUT, "vendor"))
    key_file = os.path.join(ROOT, "src", "indexnow-key.txt")  # IndexNow: search engines fetch /<key>.txt to check pings are ours
    if os.path.exists(key_file):
        key = open(key_file).read().strip()
        with open(os.path.join(OUT, f"{key}.txt"), "w") as f:
            f.write(key)
    with open(os.path.join(OUT, "site.webmanifest"), "w") as f:
        json.dump({"name": NAME, "short_name": "Maple Guide", "description": "MapleStory Classic builds, leveling and secrets",
                   "start_url": "/", "scope": "/", "display": "standalone", "background_color": "#120a05", "theme_color": "#120a05",
                   "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
                             {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, f, indent=1)
    b64 = os.path.join(ROOT, "src", "og.b64")  # share image kept as text so it can be edited on github.com
    if os.path.exists(b64):
        import base64
        with open(b64) as f, open(os.path.join(OUT, "og.png"), "wb") as g:
            g.write(base64.b64decode(f.read()))
    build_home(); build_leveling(); build_jobs(); build_tiers(); build_crafting(); build_bosses(); build_kpq(); build_guilds(); build_road_home(); build_quests(); build_quest_pages(); build_money(); build_prices(); build_citizenship(); build_events(); build_happyville(); build_roadmap(); build_market(); build_updates(); build_adv(); build_secrets(); build_rules(); build_static(); build_go()
    idx = [{"t": "Home: pick your class and level", "u": "/", "k": "page"}, {"t": "Leveling guide: where to train, Lv 1–100", "u": "/leveling/", "k": "page", "x": "grind spots training route leveling guide"},
           {"t": "Builds: all 10 jobs", "u": "/jobs/", "k": "page"}, {"t": "Tier list: best class for you", "u": "/tier-list/", "k": "page", "x": "best class ranking grinding bossing party beginner"}, {"t": "EXP calculator: time to next level", "u": "/leveling/#exp", "k": "Tool", "x": "exp table hours level 100 calculator tools"}, {"t": "Scroll simulator", "u": "/classic-rules/#scrolls", "k": "Tool", "x": "scroll chaos intermediate lesser greater success rate tools"}, {"t": "What's new", "u": "/updates/", "k": "page", "x": "changelog updates patch"}, {"t": "Crafting: what to keep for each profession", "u": "/crafting/", "k": "page", "x": "crafting smithing weaponcrafting tailoring woodcrafting leatherworking arcforge ore screw leather keep sell catalyst catalysts stimulator"}, {"t": "Job up: 1st and 2nd job advancement", "u": "/job-advancement/", "k": "page"},
           {"t": "Secrets: hidden maps and jump quests", "u": "/secrets/", "k": "page"}, {"t": "Rules: scrolls, EXP, crafting, mesos", "u": "/classic-rules/", "k": "page"}]
    MAIN_STAT = {"warrior": "str strength", "magician": "int intelligence mage wizard", "bowman": "dex dexterity archer", "thief": "luk luck"}
    for c, j in ALLJOBS:
        idx.append({"t": f"{j['name']} build", "u": f"/jobs/{j['id']}/", "k": c["name"], "d": short(f"{c['name']} job · {j['weapon']}", 90),
                    "x": j["weapon"] + " " + c["name"] + " build stats ap sp skills " + MAIN_STAT.get(c["id"], "")})
    for r in sorted(LEV["route"], key=lambda r: (r["from"], r["to"])):
        best = best_for(r.get("bestFor"))
        ctx = f"{r.get('region', '').replace('Victoria Island - ', '')} · {r.get('monsters', '')} · monsters lv {r.get('monsterLevel', '')}" + (f" · {best}" if best else "")
        idx.append({"t": f"Lv {r['from']}–{r['to']}: {tidy(r['map'])[:70]}", "u": f"/leveling/#lv-{r['from']}-{r['to']}", "k": "Grind spot",
                    "d": ("Opens Nov 18 · " if "Nov 18" in r["map"] else "") + short(ctx), "x": r.get("monsters", "") + " where to train level grind", "lo": r["from"], "hi": r["to"]})
    for s_ in SEC["secrets"]:
        idx.append({"t": s_["name"], "u": "/secrets/#" + re.sub(r"[^a-z]+", "-", s_["name"].split(" (")[0].lower()).strip("-"), "k": "Secret",
                    "d": short(f"{s_['type'].capitalize()} · {s_['region'].replace('Victoria Island - ', '')} · {s_['howToGet']}"), "x": s_["region"] + " " + s_["type"] + " jq hidden"})
    idx += [{"t": "Patch notes: every Classic patch in plain words", "u": "/events/#patches", "k": "News", "d": "Newest first, from Founder's Access to the latest maintenance", "x": "patch notes news update maintenance changes nerf buff hotfix"},
            {"t": "Deadlines: what ends when", "u": "/events/#deadlines", "k": "News", "d": "Event end dates, Cash Shop items leaving and items that expire", "x": "deadline ends expire last day cash shop news"}]
    covered = {ev["name"] for ev in L["events"]["now"] + L["events"]["past"]}
    for ev in G["news"]["events"]:
        if ev["name"] in covered: continue  # these have their own entries below, pointing at their guides
        idx.append({"t": ev["name"] + " (" + ev["when"] + ")", "u": EVENT_LINK.get(ev["name"], f"/events/#e-{qslug(ev['name'])}"), "k": "Event", "d": short(ev["text"]),
                    "x": ev["text"] + (" third job" if "3rd job" in ev["name"] else "") + (" hpq henesys party quest" if "Moon Bunny" in ev["name"] else "")})
    idx += [{"t": "Which Magician? F/P vs I/L vs Cleric", "u": "/jobs/#which-magician", "k": "Builds", "x": "magician mage wizard cleric fire poison ice lightning which job best pick"},
            {"t": "How to level a Cleric", "u": "/jobs/cleric/#how-to-level", "k": "Builds", "x": "cleric leveling undead heal holy arrow training spot"},
            {"t": "Where should I train? Type your level", "u": "/leveling/#quick", "k": "Leveling", "x": "where to level train grind 1 10 20 30 fast route beginner directions how to get there"},
            {"t": "New character: where to put your first stat points", "u": "/jobs/#start", "k": "Builds", "x": "character creation starting stats ap ability points 9 free points dice beginner skill points three snails recovery nimble feet"},
            {"t": "Bosses: respawn timers and drops", "u": "/bosses/", "k": "page", "x": "boss timer respawn drops"},
            {"t": "KPQ: Kerning City Party Quest guide", "u": "/party-quest/", "k": "page", "x": "kpq party quest cloto coupons king slime squishy shoes combos"},
            {"t": "The Road Home party quest (Lv 41+)", "u": "/quests/the-road-home/", "k": "Party quest", "d": "Moss Firefly, The Faded Threshold · 3-4 players · Windia Ch 10-14, Zenith Ch 5-6",
             "x": "road home zelya pq fhpq party quest forgotten hollow moss firefly light for the road darkwood firefly earrings faded threshold", "lo": 41, "hi": 100},
            {"t": "Guilds: how to make one and what it costs", "u": "/guilds/", "k": "page", "x": "guild guilds mariel inky emblem guild tag lith harbor create make join expand members ranks master officer dormant"},
            {"t": "Happyville guide: the Christmas event (to Jan 5)", "u": "/happyville/", "k": "Event", "x": "happyville christmas xmas maplemas rooney cliff rudolph lost rudolph horn red nose snowman snowball socks tree decorate maple claws furniture box torr antlers"},
            {"t": "MapleStory Classic roadmap: what's next", "u": "/roadmap/", "k": "page", "d": "Every update so far and what Nexon has announced next", "x": "roadmap road map upcoming next update future 3rd job third job ossyria el nath orbis ludibrium archon raid level cap 2027 timeline"},
            {"t": "Every Classic World update so far", "u": "/roadmap/#shipped", "k": "page", "d": "Founder's Access to Hearth and Hollow, in order", "x": "update history patches timeline launch forgotten hollow zenith hearth and hollow"},
            {"t": "Happyville daily and weekly checklist", "u": "/happyville/#schedule", "k": "Event", "d": "Snowballs every day, two Furniture Boxes a week, and the once-only quests", "x": "happyville daily weekly once per world snowball gift from cliff maple claws"},
            {"t": "Rudolph's Horn: how to get it", "u": "/happyville/#walkthrough", "k": "Event", "d": "Find the Lost Rudolph for Cliff in Happyville. A Lv 10 hat, once per world", "x": "rudolph horn hat lost rudolph cliff magic cane tamed"},
            {"t": "Magic Christmas Socks: what they buy", "u": "/happyville/#socks", "k": "Event", "d": "Ornaments, treats, the Checkered Rocker, Chandelier and Lightbulb Tree", "x": "magic christmas socks sock shop cliff checkered rocker chandelier lightbulb tree treat"},
            {"t": "Quests: best quests by level", "u": "/quests/", "k": "page", "x": "quest exp rewards citizenship"},
            {"t": "Price check: what's my item worth?", "u": "/prices/", "k": "page", "x": "price check prices worth value item cost sell mesos live market"},
            {"t": "Who drops Amethyst (and Amethyst Ore)?", "u": "/crafting/#amethyst", "k": "Crafting", "d": "Zombie Lupin, Ribbon Pig, Raffle, Skeledog and more. Cut it at Arcforge Lv 5", "x": "amethyst ore gem purple drop drops dropped who where get farm arcforge cut"},
            {"t": "This week's best money farms", "u": "/prices/#farms", "k": "Mesos", "x": "farm farming money mesos best mob drops profit weekly"},
            {"t": "Money making: how to make mesos", "u": "/money-making/", "k": "page", "x": "mesos money free market prices merch farm sell"},
            {"t": "Citizenship and housing", "u": "/citizenship/", "k": "page", "x": "citizenship housing house home grade henesys kerning arthur roxy donation community board"},
            {"t": "Citizenship grades and unlocks", "u": "/citizenship/#grades", "k": "Citizenship", "x": "grade points discount storage resident's chair"},
            {"t": "Housing: how to get a house", "u": "/citizenship/#housing", "k": "Citizenship", "x": "house home furniture storage crafting station grade 2"},
            {"t": "Citizenship donation items", "u": "/citizenship/#points", "k": "Citizenship", "x": "donate weekly daily greeting community board"},
            {"t": "News, events & patch notes", "u": "/events/", "k": "page", "x": "event news patch notes moon bunny thanksgiving turkey pumpkin pie journey begins gift halloween mark beta guild launch deadline maintenance hearth hollow happyville christmas new year winter box king clang road home"},
            {"t": "Moon Bunny's Rice Cake PQ guide (ended Dec 9)", "u": "/events/#moonbunny", "k": "Event", "x": "moon bunny hpq henesys party quest tory primrose seeds rice cake hat 3 players"},
            {"t": "Thanksgiving: Pumpkin Pie and Turkeys (ended)", "u": "/events/#thanksgiving", "k": "Event", "x": "thanksgiving turkey turkeys grandma benson pumpkin pie gravy cranberry sauce turkey leg wreath"},
            {"t": "The New Journey Begins daily gifts (ended Dec 16)", "u": "/events/#newjourney", "k": "Event", "x": "new journey begins maple leaves maple administrator daily gift 14 snail pet check-in"},
            {"t": "Mark of the Beta walkthrough (ended)", "u": "/events/#mark", "k": "Event", "x": "jay journal pages pig beach marr's forest ant tunnel hat lv 25"},
            {"t": "Halloween event: Malady's candy hunt (ended)", "u": "/events/#halloween", "k": "Event", "x": "halloween candies malady trick or treat pumpkin basket orange slime oct 27 oct 28"},
            {"t": "The Journey Begins launch gifts (ended)", "u": "/events/#journey", "k": "Event", "x": "maple leaves maple administrator daily gift 14"},
            {"t": "Free Market: selling, prices and scams", "u": "/free-market/", "k": "page", "x": "free market fm shop store permit sell price scam trade"},
            {"t": "Store permits and opening a shop", "u": "/free-market/#shop", "k": "Market", "x": "store permit shop hired merchant"},
            {"t": "Trade scams to avoid", "u": "/free-market/#scams", "k": "Market", "x": "scam trade switch fake gm"},
            {"t": "Bots, reporting and bans", "u": "/free-market/#bots", "k": "Market", "x": "bot report ban rmt buy mesos"},
            {"t": "Level 60+: where to train", "u": "/leveling/#endgame", "k": "Grind spot", "x": "60 70 80 endgame sleepy dungeon forest of evil sanctuary", "lo": 55, "hi": 100},
            {"t": "Hit chance checker (accuracy)", "u": "/leveling/#hit", "k": "Tool", "x": "accuracy acc miss hit chance avoid"}]
    for b in G["bosses"]:
        idx.append({"t": f"{b['name']} (boss, lv {b['lv']})", "u": f"/bosses/#{b['id']}", "k": "Boss", "d": short(f"{b['where']} · " + (f"comes back every {b['respawn']}" if b["hp"] is not None else "stats not published yet")), "x": b["where"] + " respawn drops"})
    VERDICT = {"must": "Must do", "skip": "Skip it", "future": "Not out yet", "good": "Worth it", "fun": "Just for fun"}
    for q in G["quests"]:
        gq = QGB.get(q["name"])
        if gq and gq["status"] == "removed":
            idx.append({"t": f"{q['name']} (removed Nov 18)", "u": qhref(q), "k": "Quest", "d": "Cut from the game on Nov 18. Where its NPCs' quests are now",
                        "x": " ".join(c["name"] for c in gq["chain"]) + f" {gq['start']['npc']} removed"})
        elif gq:
            v = "future" if gq["status"] == "future" else q["verdict"]
            items = " ".join(dict.fromkeys([c["name"] for c in gq["collect"]] + [k["monster"] for k in gq["kills"]] + [c["name"] for c in gq["chain"]]))
            idx.append({"t": q["name"], "u": qhref(q), "k": "Quest", "d": short(f"{VERDICT.get(v, '')} · Lv {q['lv']}+ · {gq['start']['npc']} in {gq['start']['town'] or gq['start']['map']} · {gq['card']}".lstrip(" ·")),
                        "x": f"level {q['lv']} {gq['start']['npc']} {gq['start']['town']} walkthrough step by step how to {items}"})
        else:
            idx.append({"t": q["name"], "u": qhref(q), "k": "Quest", "d": short(f"{VERDICT.get(q['verdict'], '')} · Lv {q['lv']}+ · {q['npc']} in {q['town']} · {q['task']}".lstrip(" ·")),
                        "x": f"level {q['lv']} {q['npc']} {q['town']}"})
    for i, m in enumerate(SEC["mechanics"]):
        idx.append({"t": m["topic"], "u": f"/classic-rules/#m{i}", "k": "Rules", "d": short(tidy(m["facts"][0]) if m.get("facts") else "")})
    for it in PC_ITEMS:
        wk = PRICES["week"].rsplit(",", 1)[0]
        bits = ([f"~{it['p'][0]:,} mesos ({wk})"] if it["p"] else []) + ([f"Dropped by {', '.join(it['from'][:3])}"] if it["from"] else []) + ([f"Crafters use it for {', '.join(dict.fromkeys(it['use']))}"] if it["use"] else [])
        idx.append({"t": it["n"], "u": "/prices/?item=" + urllib.parse.quote(it["n"]), "k": "Item", "d": short(" · ".join(bits) or "Check its live price"), "x": "price worth sell drop item"})
    later = "/events/#e-" + qslug("3rd job test server")
    idx += [{"t": "Zakum, El Nath, Orbis and Ludibrium", "u": later, "k": "Not in Classic yet", "d": "Classic is Victoria Island and Maple Island for now. Ossyria has no date yet.",
             "x": "zakum el nath orbis ludibrium ossyria aqua road leafre horntail papulatus pianus lpq opq"},
            {"t": "4th job", "u": later, "k": "Not in Classic yet", "d": "The level cap is 100, and 3rd job is planned for 2027.", "x": "fourth job 4th job advancement"}]
    PAGE_DESC = {h: d for _, items in NAV_GROUPS for h, _, d in items}
    PAGE_DESC["/"] = "Pick your class, job and level. Get your grind spot, AP and SP."
    EXTRA = {"/": "new player start beginner noob first time plan", "/tier-list/": "solo which class should i play pick main", "/job-advancement/": "advance advancement 1st 2nd first second job test marble",
             "/secrets/": "jq hidden secret", "/money-making/": "money"}
    blurb = {ev["id"]: ev["blurb"] for ev in L["events"]["now"] + L["events"]["past"]}
    HAND = {"/leveling/#exp": "How long until your next level, from your EXP per hour", "/classic-rules/#scrolls": "Practice scrolling with Classic's success rates, for free",
            "/jobs/#which-magician": "Fire/Poison, Ice/Lightning or Cleric, side by side", "/jobs/cleric/#how-to-level": "Undead maps, the Heal change and mana tips",
            "/leveling/#quick": "Type your level and get the spot, plus the walk there", "/jobs/#start": "Your starting stats and your first skill points",
            "/prices/#farms": f"The four mobs worth hunting, picked {PRICES['week'].rsplit(',', 1)[0]}", "/citizenship/#grades": "What each citizenship grade unlocks",
            "/citizenship/#housing": "How to get a home and what it's good for", "/citizenship/#points": "What to donate for citizenship points",
            "/events/#mark": blurb.get("mark", ""), "/events/#halloween": blurb.get("halloween", ""), "/events/#journey": blurb.get("journey", ""),
            "/happyville/": blurb.get("happyville", ""), "/events/#moonbunny": blurb.get("moonbunny", ""), "/events/#thanksgiving": blurb.get("thanksgiving", ""), "/events/#newjourney": blurb.get("newjourney", ""),
            "/free-market/#shop": "How to open your own shop in the Free Market", "/free-market/#scams": "Common trade tricks and how to dodge them",
            "/free-market/#bots": "Reporting bots, and why buying mesos gets you banned", "/leveling/#endgame": "Where to train once the usual spots run out",
            "/leveling/#hit": "Will you miss? Check your accuracy against a monster"}
    for it in idx:
        if it["u"] in HAND: it.setdefault("d", HAND[it["u"]])
        if it["k"] == "page":
            it.setdefault("d", PAGE_DESC.get(it["u"], ""))
            if it["u"] in EXTRA: it["x"] = (it.get("x", "") + " " + EXTRA[it["u"]]).strip()
    with open(os.path.join(OUT, "search.json"), "w") as f:
        json.dump(idx, f, separators=(",", ":"))
    paths = ["/", "/leveling/", "/jobs/", "/tier-list/", "/crafting/", "/events/", "/citizenship/", "/free-market/", "/bosses/", "/party-quest/", "/quests/", "/money-making/", "/prices/", "/updates/", "/job-advancement/", "/guilds/", "/happyville/", "/roadmap/", "/secrets/", "/classic-rules/", "/about/", "/privacy/", "/quests/the-road-home/"] + [f"/jobs/{j['id']}/" for _, j in ALLJOBS] + [f"/quests/{g['slug']}/" for g in QG["quests"]]
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{LASTMOD_SEEN.get(p, {}).get('d', TODAY)}</lastmod></url>\n" for p in paths) + "</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    lastmod_txt = "{\n" + ",\n".join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(LASTMOD_SEEN.items())) + "\n}\n"
    with open(os.path.join(OUT, "lastmod.json"), "w") as f:  # the next deploy compares against this (see _live_lastmod)
        f.write(lastmod_txt)
    if not os.environ.get("VERCEL"):  # local builds keep the dates file current; commit it with your change
        with open(LASTMOD_FILE, "w") as f:
            f.write(lastmod_txt)
    changed = max((v["d"] for k, v in LASTMOD_SEEN.items() if k not in ("/", "/updates/")), default="")
    if changed > UPDATES["entries"][0]["date"]:
        print(f"WARNING: pages changed on {changed}, but the newest updates.json entry is {UPDATES['entries'][0]['date']}. Add a What's new entry: it pops up on the home page.")
    print("built", len(paths), "pages")

if __name__ == "__main__":
    main()
