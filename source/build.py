"""Wilson Multimedia Technologies website generator.

Holds all copy, data and templates, and writes the finished site into public/.
Nobody hand-edits public/. Copy comes from the client's own sources in assets/src/
(their 2017, 2018 and 2025 websites and the 2025 company profile); see assets/src/SOURCE.md.

Usage:  python -I build.py            (build + guards; exits non-zero if a guard fails)
"""
import hashlib, html, io, json, re, shutil, sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
SITE = "https://wilsontech-media.vercel.app"   # change to the client's own domain at cutover
BRAND = "Wilson Multimedia Technologies"
LEGAL = "Wilson Technologies Multimedia Concept Ltd"
PROFILE_NAME = "Wilson Multimedia Technologies Concepts Ltd"
UPDATED = date(2026, 10, 31)

PHONE_1, PHONE_1_TEL = "0802 449 9835", "+2348024499835"
PHONE_2, PHONE_2_TEL = "0706 951 5552", "+2347069515552"
EMAIL = "wilsontechmedia@gmail.com"
STREET = "Plot 16, Adetokunbo Ademola Crescent, Wuse II"
CHINA_OFFICE = "Building A2, Aoyuan Fenghui, Guangming District, Shenzhen, China"
CITY = "Abuja"

ASSET = {}   # logical name -> published path
DIMS = {}    # published path -> (w, h)


# ----------------------------------------------------------------------------- assets
def h8(b):
    return hashlib.sha1(b).hexdigest()[:10]


def put_bytes(rel_dir, stem, ext, data):
    name = f"{stem}.{h8(data)}.{ext}"
    p = OUT / rel_dir / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return f"/{rel_dir}/{name}"


def webp(im, key, q=82, lossless=False):
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6, lossless=lossless)
    rel_dir, stem = ("img/" + key).rsplit("/", 1)
    path = put_bytes(rel_dir, stem, "webp", buf.getvalue())
    ASSET[key] = path
    DIMS[path] = im.size
    return path


def build_images():
    src = ROOT / "assets" / "img-src"
    for f in sorted(src.rglob("*")):
        if f.suffix.lower() not in (".jpg", ".jpeg", ".png") or f.parent == src:
            continue
        key = f.relative_to(src).with_suffix("").as_posix()
        im = Image.open(f)
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
        webp(im, key, q=84 if key.startswith("clients/") else 80)

    # logo family, cut from the original transparent logo in the client's profile
    logo = Image.open(ROOT / "assets" / "src" / "logo-original.png").convert("RGBA")
    logo = logo.crop(logo.getbbox())
    a = logo.split()[3]
    rows = [any(a.getpixel((x, y)) > 40 for x in range(0, a.width, 2)) for y in range(a.height)]
    cut = next(y for y in range(int(a.height * 0.6), a.height) if not rows[y])
    # The client's slogan changed (Nov 2026), so the old tagline baked into the logo artwork is cropped off.
    logo = logo.crop((0, 0, logo.width, cut))
    logo = logo.crop(logo.getbbox())
    webp(logo, "brand/logo-full", lossless=True)
    nav = logo.copy()
    nav = nav.resize((round(nav.width * 96 / nav.height), 96), Image.LANCZOS)
    webp(nav, "brand/logo-nav", lossless=True)
    mark = nav.crop((0, 0, round(nav.width * 0.69), nav.height))
    side = max(mark.size) + 24
    sq = Image.new("RGBA", (side, side), (255, 255, 255, 255))
    sq.alpha_composite(mark, ((side - mark.width) // 2, (side - mark.height) // 2))
    sq = sq.convert("RGB")
    for size, nm in ((32, "favicon-32.png"), (180, "icon-180.png")):
        b = io.BytesIO(); sq.resize((size, size), Image.LANCZOS).save(b, "PNG", optimize=True)
        (OUT / nm).write_bytes(b.getvalue())
    big = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    lg = logo.copy(); lg.thumbnail((470, 470), Image.LANCZOS)
    big.alpha_composite(lg, ((512 - lg.width) // 2, (512 - lg.height) // 2))
    big.save(OUT / "mark.png", optimize=True)
    build_og(logo)


def load_font(file, size):
    from fontTools.ttLib import TTFont
    t = TTFont(ROOT / "assets" / "fonts" / file)
    t.flavor = None
    b = io.BytesIO(); t.save(b); b.seek(0)
    return ImageFont.truetype(b, size)


def build_og(logo):
    W, H = 1200, 630
    night, white, soft = (7, 16, 56), (255, 255, 255), (169, 182, 220)
    og = Image.new("RGB", (W, H), night)
    d = ImageDraw.Draw(og)
    panel = Image.new("RGB", (470, 630), white)
    pod = Image.open(ROOT / "assets/img-src/products/digital-podium.jpg").convert("RGB")
    pod.thumbnail((400, 560), Image.LANCZOS)
    panel.paste(pod, ((470 - pod.width) // 2, (630 - pod.height) // 2))
    og.paste(panel, (730, 0))
    plate = Image.new("RGBA", (300, 220), white + (255,))
    lg = logo.copy(); lg.thumbnail((250, 190), Image.LANCZOS)
    plate.alpha_composite(lg, ((300 - lg.width) // 2, (220 - lg.height) // 2))
    og.paste(plate.convert("RGB"), (64, 64))
    f1 = load_font("barlow-condensed-latin-600-normal.woff2", 64)
    f2 = load_font("barlow-latin-500-normal.woff2", 28)
    d.text((64, 330), "Wilson Multimedia", font=f1, fill=white)
    d.text((64, 398), "Technologies", font=f1, fill=white)
    d.text((64, 490), "Multimedia, collaboration and", font=f2, fill=soft)
    d.text((64, 528), "surveillance systems · Abuja", font=f2, fill=soft)
    og.save(OUT / "og.jpg", "JPEG", quality=86, optimize=True, progressive=True)


def copy_static():
    css = (ROOT / "assets/css/site.css").read_bytes()
    js = (ROOT / "assets/js/site.js").read_bytes()
    ASSET["css"] = put_bytes("assets", "site", "css", css)
    ASSET["js"] = put_bytes("assets", "site", "js", js)
    (OUT / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/fonts").glob("*.woff2"):
        shutil.copy2(f, OUT / "assets/fonts" / f.name)


def img(key, alt, cls="", lazy=True, eager_hint=False):
    p = ASSET[key]
    w, h = DIMS[p]
    c = f' class="{cls}"' if cls else ""
    load = ' loading="lazy"' if lazy else (' fetchpriority="high"' if eager_hint else "")
    return f'<img src="{p}" width="{w}" height="{h}" alt="{html.escape(alt)}"{c}{load} decoding="async">'


# ----------------------------------------------------------------------------- shared bits
ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>'
MENU = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 6h14M3 10h14M3 14h14"/></svg>'
CLOSE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15"/></svg>'

NAV = [("/solutions", "Technology Solutions"), ("/company", "About Us"), ("/contact", "Contact Us")]

CLIENTS = [
    ("army", "Nigerian Army", "Nigerian Army emblem"),
    ("navy", "Nigerian Navy", "Nigerian Navy emblem"),
    ("airforce", "Nigerian Air Force", "Nigerian Air Force emblem"),
    ("afcsc", "Armed Forces Command and Staff College", "Armed Forces Command and Staff College crest"),
    ("tradoc", "Nigerian Army TRADOC", "Nigerian Army Training and Doctrine Command crest"),
    ("police", "Nigeria Police Force", "Nigeria Police Force badge"),
    ("firs", "Federal Inland Revenue Service", "Federal Inland Revenue Service logo"),
    ("fctirs", "FCT Internal Revenue Service", "FCT Internal Revenue Service logo"),
    ("fims", "FIMS", "FIMS logo"),
    ("jfk", "JFK Abiona Consultancy Limited", "JFK Abiona Consultancy Limited logo"),
]

INTERESTS = ["Interactive board", "Interactive LED display", "Digital podium", "Video wall", "LED display",
             "Video conferencing", "Conference microphone", "Wilson laptop", "All-in-one PC", "Customized hardware",
             "Other"]

STATES = ["Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa", "Benue", "Borno", "Cross River", "Delta",
          "Ebonyi", "Edo", "Ekiti", "Enugu", "FCT Abuja", "Gombe", "Imo", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi",
          "Kogi", "Kwara", "Lagos", "Nasarawa", "Niger", "Ogun", "Ondo", "Osun", "Oyo", "Plateau", "Rivers", "Sokoto",
          "Taraba", "Yobe", "Zamfara", "Outside Nigeria"]

CONSENT = ('By sending this form you agree that Wilson may contact you by phone or email about this enquiry. '
           'Read our <a href="/privacy">Privacy Policy</a>.')
NOJS = (f'<noscript><p class="nojs-note">This form needs JavaScript. Call <a href="tel:{PHONE_1_TEL}">{PHONE_1}</a> '
        f'or email <a href="mailto:{EMAIL}">{EMAIL}</a> instead.</p></noscript>')


def options(items, selected=None):
    return "".join(f'<option{" selected" if i == selected else ""}>{html.escape(i)}</option>' for i in items)


def head(page):
    canon = SITE + (page["path"] if page["path"] != "/" else "/")
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in page.get("ld", []))
    robots = '<meta name="robots" content="noindex">' if page.get("noindex") else ""
    return f"""<!doctype html>
<html lang="en-NG">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page['title'])}</title>
<meta name="description" content="{html.escape(page['desc'])}">
<link rel="canonical" href="{canon}">
{robots}<meta name="theme-color" content="#071038">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{html.escape(page['title'])}">
<meta property="og:description" content="{html.escape(page['desc'])}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/icon-180.png">
<link rel="preload" href="/assets/fonts/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/barlow-condensed-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ASSET['css']}">
{ld}
</head>"""


def nav(current):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV)
    dlinks = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in [("/", "Home")] + NAV)
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav">
  <div class="wrap">
    <a class="brand" href="/" aria-label="{BRAND}, home">{img('brand/logo-nav', 'Wilson', lazy=False)}<span>Multimedia Technologies<small>Innovation Beyond Imagination</small></span></a>
    <nav class="nav-links" aria-label="Main">{links}</nav>
    <a class="btn nav-cta" href="/contact?type=quote"><span class="long">Request a quotation</span><span class="short">Quote</span></a>
    <button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="drawer">{MENU}<span>Menu</span></button>
  </div>
</header>"""


def drawer(current):
    dlinks = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in [("/", "Home")] + NAV)
    return f"""<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu" hidden>
  <div class="drawer-panel">
    <div class="drawer-top"><span class="vh">Menu</span><button class="menu-btn" type="button" data-close>{CLOSE}<span>Close</span></button></div>
    <nav aria-label="Menu">{dlinks}</nav>
    <a class="btn" href="/contact?type=quote">Request a quotation</a>
    <address>{STREET}, {CITY}<a href="tel:{PHONE_1_TEL}">{PHONE_1}</a><a href="tel:{PHONE_2_TEL}">{PHONE_2}</a><a href="mailto:{EMAIL}">{EMAIL}</a></address>
  </div>
</div>"""


def footer():
    return f"""<footer class="foot">
  <div class="wrap">
    <div>
      <span class="mark">{img('brand/logo-full', 'Wilson')}</span>
      <p>{LEGAL}. An indigenous technology solution provider with global focus.</p>
    </div>
    <div>
      <h2>Quick links</h2>
      <ul><li><a href="/">Go to homepage</a></li><li><a href="/solutions">Technology solutions</a></li><li><a href="/solutions#video-conferencing">Video conferencing</a></li><li><a href="/company">About Wilsontech Media</a></li><li><a href="/contact">Contact us for all your enquiries</a></li></ul>
    </div>
    <div>
      <h2>Contact us</h2>
      <address>{STREET},<br>{CITY}, Nigeria<br>China office: Shenzhen<br><a href="tel:{PHONE_1_TEL}">{PHONE_1}</a><br><a href="tel:{PHONE_2_TEL}">{PHONE_2}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></address>
    </div>
    <div>
      <h2>Legal</h2>
      <ul><li><a href="/privacy">Privacy policy</a></li><li><a href="/terms">Terms of use</a></li></ul>
    </div>
    <div class="legal-row"><span>Copyright © <span data-year>{UPDATED.year}</span> {LEGAL}. All rights reserved.</span><span>WILSON … Innovation Beyond Imagination</span></div>
  </div>
</footer>"""


def layout(page):
    return (head(page) + "\n" + nav(page["path"]) + f'\n<main id="main">\n{page["body"]}\n</main>\n'
            + footer() + "\n" + drawer(page["path"]) + f'\n<script src="{ASSET["js"]}" defer></script>\n</body>\n</html>\n')


def crests():
    return "".join(f'<figure class="crest">{img("clients/" + k, alt)}<figcaption>{name}</figcaption></figure>' for k, name, alt in CLIENTS)


def enquiry_form(kind="quote", interest=None, heading=None):
    radios = "".join(
        f'<label><input type="radio" name="kind" value="{v}"{" checked" if v == kind else ""}> {t}</label>'
        for v, t in (("quote", "Quotation"), ("dealer", "Dealership"), ("contact", "General enquiry")))
    hd = f"<h2>{heading}</h2>" if heading else ""
    return f"""<form class="form" data-enquiry novalidate>
  {hd}
  <fieldset class="kind"><legend>What is this about?</legend>{radios}</fieldset>
  <div class="row">
    <div class="field"><label for="f-name">Full name</label><input id="f-name" name="name" type="text" autocomplete="name" aria-describedby="e-name" required><span class="err" aria-live="polite" id="e-name" data-err="name"></span></div>
    <div class="field"><label for="f-company">Organisation (optional)</label><input id="f-company" name="company" type="text" autocomplete="organization"></div>
  </div>
  <div class="row">
    <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" aria-describedby="e-phone"><span class="err" aria-live="polite" id="e-phone" data-err="phone"></span></div>
    <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" aria-describedby="e-email"><span class="err" aria-live="polite" id="e-email" data-err="email"></span></div>
  </div>
  <p class="hint muted">Give us a phone number, an email address, or both.</p>
  <div class="row">
    <div class="field"><label for="f-interest">Product of interest</label><select id="f-interest" name="interest">{options(INTERESTS, interest)}</select></div>
    <div class="field only-dealer"><label for="f-state">State you would cover</label><select id="f-state" name="state">{options(STATES, "FCT Abuja")}</select></div>
  </div>
  <div class="field"><label for="f-message">Message (optional)</label><textarea id="f-message" name="message" rows="5"></textarea></div>
  <div class="hp" aria-hidden="true"><label for="f-website">Leave this empty</label><input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
  <p class="consent">{CONSENT}</p>
  {NOJS}
  <div><button class="btn" type="submit">Request a quotation</button></div>
  <p class="form-status" role="status" aria-live="polite" hidden></p>
</form>"""


def quick_form():
    return f"""<form class="quick" data-enquiry data-kind="quote" novalidate>
  <h2>Request a quotation</h2>
  <div class="row">
    <div class="field"><label for="q-name">Full name</label><input id="q-name" name="name" type="text" autocomplete="name" aria-describedby="eq-name" required><span class="err" aria-live="polite" id="eq-name" data-err="name"></span></div>
    <div class="field"><label for="q-reach">Phone or email</label><input id="q-reach" name="reach" type="text" autocomplete="tel" aria-describedby="eq-reach" required><span class="err" aria-live="polite" id="eq-reach" data-err="reach"></span></div>
  </div>
  <div class="field"><label for="q-interest">Product of interest</label><select id="q-interest" name="interest">{options(INTERESTS)}</select></div>
  <div class="hp" aria-hidden="true"><label for="q-website">Leave this empty</label><input id="q-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
  <p class="consent">{CONSENT}</p>
  {NOJS}
  <div><button class="btn" type="submit">Request a quotation</button></div>
  <p class="form-status" role="status" aria-live="polite" hidden></p>
</form>"""


def cta_close(heading="Contact us for all your enquiries",
              text="Interested in becoming our dealer? A long and rewarding relationship with us begins with a simple application."):
    return f"""<section class="sec night" aria-labelledby="close-h"><div class="wrap close">
  <div class="stack"><h2 id="close-h">{heading}</h2><p class="lede">{text}</p>
    <div class="cta-row"><a class="btn" href="/contact?type=quote">Request a quotation</a><a class="btn btn-line" href="/contact?type=dealer">Dealership enquiry</a></div></div>
  <div class="contact-lines"><a href="tel:{PHONE_1_TEL}">{PHONE_1}</a><a href="tel:{PHONE_2_TEL}">{PHONE_2}</a><a href="mailto:{EMAIL}">{EMAIL}</a><span>{STREET}, {CITY}</span></div>
</div></section>"""


def crumbs(name):
    return f'<p class="crumbs"><a href="/">Home</a> / {name}</p>'


# ----------------------------------------------------------------------------- copy (client's own words)
ABOUT_1 = ("Wilsontechmedia is an Indigenous Technology Solution Provider with Global Focus. Our core area of specialization "
           "is in the provision of Multimedia Interactive Collaboration and Unified Communication products and services.")
ABOUT_2 = ("We deliver end to end solutions to enterprise, education and government clients and we deliver at every point of "
           "the client relationship from project inception through to design, delivery, ongoing service and support.")
ISO = ("All our multimedia technology solutions are carefully crafted with international best practices. From conception, "
       "through design to manufacture we comply with our ISO Certification.")

PROCESS = [
    ("Expert consultation", "To ensure you have the technology for your business, we begin every project with a free consultation. This enables us match your need with the latest, highest quality technology. We will scope the project with you, and advise on and design a fully customized solution. Our advice is completely independent and we propose the most fit-for-purpose and cost efficient solution for your organization’s needs."),
    ("Design and integration", "At Wilsontechmedia, our project team will take all your requirements into account, including time-frame and budget, ensuring the new solution will seamlessly integrate with other technology solutions already in place. An important part of our design is to ensure you have reliable, advanced technology and IT systems. Future-proofing your purchased solutions is part of our technical services."),
    ("Implementation and training", "Led by an Account Manager, who will be your contact for project delivery and post installation training and support, our project team efficiently delivers projects on time and within budget. Wilsontechmedia implement projects swiftly to the highest engineering and safety standards. Our products are intuitive and quick to learn, so little training is needed to master their usage."),
    ("Service and maintenance", "Ongoing service and maintenance is essential to keep your equipment in peak performance. Wilsontechmedia stays in touch so you know exactly when service and software upgrades are needed. If a technical issue arises, we are here to help. We respond to any issues with urgency. We offer both remote and on-site support."),
]

VALUES = [("Global design", "Our designs conform to international best practice"),
          ("Easy to use", "We produce with usability as utmost priority"),
          ("Secure", "All products come with safe and secure features"),
          ("User experience", "All products deliver the best user experience"),
          ("Integration ready", "Design architecture allows for ease of integration"),
          ("Affordable", "Our products are competitive with prevailing market rate")]

SERVICES_2017 = [
    ("Technical Design", "We offer custom based designs for devices and products that suit your direct business needs."),
    ("Video Conferencing", "We connect you to your business locations all over the world in split seconds, so you could even do business remotely."),
    ("Multimedia Services", "We offer a host of multimedia related services, tailoring our solutions to meet your needs."),
    ("Communication Services", "As a global media integrator, we offer cost effective communication services that link up your branches worldwide."),
    ("IT Feasibility", "We execute on-site and off-site feasibility studies to proffer just the right solution for your business processes."),
    ("IT Hardware Customization", "We develop custom hardware devices to whatever extent necessary to meet clients’ requirements."),
]

# Product lines: (id, name, one-line description shown on the home page AND used as the schema Service description)
LINES = [
    ("interactive-screen", "Multimedia Interactive Platform",
     "Interactive boards with infrared multi-touch and 4K resolution from 55 to 98 inch, and interactive LED displays up to 163 inch.",
     "products/board-stand", False),
    ("podium", "Multimedia Digital Podium",
     "A comfortable surface to work from, which will help any presenter to bring out the best in their presentation.",
     "products/podium-2", False),
    ("video-wall", "Video Wall", "49-inch video wall panels with a 3.5 mm bezel.", "products/video-wall", True),
    ("led-display", "LED Displays", "P4 and P10 outdoor full color displays.", "products/led-p10", True),
    ("video-conferencing", "Video Conferencing Solutions",
     "We connect you to your business locations all over the world in split seconds, so you could even do business remotely.",
     "products/conference-mic", False),
    ("computers", "Wilson Brand Computers (Laptops and Desktops)",
     "Wilson brand computers: a 15.6 inch laptop and an 18.5 inch all-in-one PC with touch screen.", "products/laptop", False),
]

def model(key, name, rows, alt, cta=None):
    dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows)
    link = (f'<a class="link-arrow" href="/contact?type=quote&amp;product={cta}">Ask for a quotation {ARROW}</a>' if cta else "")
    return f'<article class="model"><div class="pic">{img(key, alt)}</div><h3>{name}</h3><dl>{dl}</dl>{link}</article>'


def prod(key, name, alt):
    return f'<figure class="prod"><div class="pic">{img(key, alt)}</div><figcaption>{name}</figcaption></figure>'


# ----------------------------------------------------------------------------- pages
def ld_business():
    return {
        "@context": "https://schema.org", "@type": "LocalBusiness", "@id": SITE + "/#business",
        "name": BRAND, "legalName": LEGAL, "alternateName": ["Wilsontech Media", PROFILE_NAME],
        "description": ABOUT_1, "slogan": "Innovation Beyond Imagination", "url": SITE + "/",
        "logo": SITE + "/mark.png", "image": SITE + "/og.jpg",
        "telephone": [PHONE_1_TEL, PHONE_2_TEL], "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": CITY,
                    "addressRegion": "Federal Capital Territory", "addressCountry": "NG"},
        "areaServed": {"@type": "Country", "name": "Nigeria"},
        "founder": {"@type": "Person", "name": "Unachukwu Wilson", "jobTitle": "President and founder"},
        "department": {"@type": "Organization", "name": BRAND + ", China office",
                       "address": {"@type": "PostalAddress", "streetAddress": "Building A2, Aoyuan Fenghui, Guangming District",
                                   "addressLocality": "Shenzhen", "addressCountry": "CN"}},
    }


def ld_crumbs(name, path):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}


def page_home():
    wall = ('<div class="wall" aria-hidden="true">'
            f'<div class="screen brand">{img("brand/logo-full", "", lazy=False)}<p>Innovation Beyond Imagination</p></div>'
            '<div class="screen headline"><p>Multimedia Interactive Collaboration and Unified Communication</p></div>'
            f'<div class="screen pic">{img("products/podium-2", "", lazy=False)}</div>'
            f'<div class="screen pic">{img("products/board-stand", "", lazy=False)}</div>'
            '</div>')
    rows = ""
    for pid, name, desc, key, photo in LINES:
        thumb = f'<div class="thumb{" photo" if photo else ""}">{img(key, name)}</div>' if key else ''
        rows += f'<div class="line{"" if key else " no-thumb"}"><h3><a href="/solutions#{pid}">{name}</a></h3><p>{desc}</p>{thumb}</div>'
    process = "".join(f"<li><h3>{t}</h3><p>{p}</p></li>" for t, p in PROCESS)
    body = f"""<section class="hero" aria-labelledby="h1"><div class="wrap">
  <div class="hero-copy">
    <h1 id="h1">Indigenous technology solution provider with global focus</h1>
    <p class="lede">Our core area of specialization is in the provision of Multimedia Interactive Collaboration and Unified Communication products and services, for enterprise, education and government clients.</p>
    <p class="slogan">WILSON … Innovation Beyond Imagination</p>
  </div>
  {quick_form()}
  <div class="wall-wrap">{wall}</div>
</div></section>

<section class="clients" aria-labelledby="cl-h"><div class="wrap"><h2 id="cl-h">Our clients</h2><div class="crests">{crests()}</div></div></section>

<section class="sec" aria-labelledby="suite-h"><div class="wrap">
  <div class="sec-head"><h2 id="suite-h">Wilson products suite for all your business needs</h2><p class="lede">{ISO}</p></div>
  <div class="lines">{rows}</div>
  <p class="caption"><a class="link-arrow" href="/solutions">All technology solutions {ARROW}</a></p>
</div></section>

<section class="sec" aria-labelledby="proc-h"><div class="wrap">
  <div class="sec-head"><h2 id="proc-h">Our work process</h2></div>
  <ol class="process">{process}</ol>
</div></section>

<section class="sec tint" aria-labelledby="cust-h"><div class="wrap split top">
  <div class="stack">
    <h2 id="cust-h">Customization and branding</h2>
    <p class="lede">We produce branded and customized hardware for our clients.</p>
  </div>
  <div class="stack">
    <ul class="ticks"><li>Production of customized laptops</li><li>Production of customized mobile devices</li></ul>
    <p>Thinking of customizing hardware for your organization?</p>
    <div><a class="btn" href="/contact?type=quote&amp;product=Customized+hardware">Talk to us today</a></div>
  </div>
</div></section>
{cta_close()}"""
    return {"path": "/", "file": "index.html", "title": f"Indigenous Technology Solution Provider | {BRAND}",
            "desc": "Wilson Multimedia Technologies, Abuja: interactive screens, digital podiums, video walls and video conferencing for enterprise, education and government.",
            "body": body, "ld": [ld_business(), {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/"}]}


def page_solutions():
    services = "".join(f"<li><strong>{t}</strong><span>{d}</span></li>" for t, d in SERVICES_2017)
    ld = [ld_crumbs("Technology Solutions", "/solutions")]
    for pid, name, desc, key, photo in LINES:
        ld.append({"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc,
                   "provider": {"@id": SITE + "/#business"}, "url": f"{SITE}/solutions#{pid}", "areaServed": "NG"})
    L = {l[0]: l for l in LINES}
    body = f"""<section class="page-head split-head" aria-labelledby="h1"><div class="wrap">
  <div class="stack">{crumbs('Technology Solutions')}<h1 id="h1">Wilson products suite for all your business needs</h1><p class="lede">{ISO}</p></div>
  <div class="plate">{img('products/board-stand', 'Wilson interactive board on a mobile floor stand', lazy=False)}</div>
</div></section>

<section class="sec" id="interactive-screen" aria-labelledby="is-h"><div class="wrap">
  <div class="split top">
    <div class="stack">
      <h2 id="is-h">Interactive boards and displays</h2>
      <p class="lede">{L['interactive-screen'][2]}</p>
      <p>The Wilson LED Multimedia Interactive Screen is a digital system equipped with a multi-point infra-red touch screen, in high definition.</p>
      <ul class="ticks"><li>Touch recognition: multi-touch interactive whiteboard</li><li>Handwriting input enabled</li><li>Real-time record: save your work to PC and share</li><li>Computer function: edit any file in the PC on the board</li><li>White board function</li><li>Video conferencing</li></ul>
    </div>
    <div class="plate">{img('products/board-meeting', 'Interactive board showing a presentation in a meeting room')}</div>
  </div>
  <div class="models">
    {model('products/board-flight-case', 'Interactive Board with Auto Mobile Stand Flight Case', [('Sizes', '55, 65, 75, 85, 86 and 98 inch'), ('Resolution', '3840 × 2160'), ('Touch', 'Infrared, 20 points multi-touch'), ('Glass', '3 mm or 4 mm tempered anti-glare glass'), ('System', 'Android 11; Windows 10 on optional OPS (i3, i5, i7 or i9)'), ('Speakers', '2 × 10 W')], 'Interactive board on an auto mobile stand flight case', 'Interactive+board')}
    {model('products/board-stand', 'Interactive Board for School and Conference', [('Sizes', '65, 75, 85, 86 and 98 inch'), ('Resolution', '3840 × 2160'), ('Touch', 'Infrared, 20 points multi-touch'), ('Glass', '4 mm tempered anti-glare glass'), ('System', 'Android 11, dual system with Windows 10 on pluggable OPS'), ('Speakers', '2 × 10 W')], 'Interactive board on a mobile floor stand', 'Interactive+board')}
    {model('products/led-interactive', 'Large Size Interactive LED Display', [('Sizes', '108 (110), 130, 136 and 163 inch'), ('Resolution', '1920 × 1080 (FHD)'), ('Brightness', '0 to 1000 cd/m², adjustable'), ('Contrast', '7000:1'), ('System', 'Android 8.0'), ('Speakers', '2 × 20 W')], 'Large interactive LED display in a conference room', 'Interactive+LED+display')}
  </div>
</div></section>

<section class="sec tint" id="podium" aria-labelledby="pd-h"><div class="wrap">
  <div class="split top">
    <div class="plate">{img('products/digital-podium', 'Wilson Multimedia Digital Podium with touch display and gooseneck microphones')}</div>
    <div class="stack">
      <h2 id="pd-h">Wilson Multimedia Digital Podium</h2>
      <p>{L['podium'][2]} The Wilson Digital Podium comes on an aluminium and steel floor stand with power-lift electrical height adjustment. There is a built-in switcher for when you want to use your own notebook.</p>
      <p class="muted">The podium helps reduce or avoid movement of the presenter around the large screen, since whatever you are discussing can be controlled from the podium.</p>
      <table class="spec"><caption class="vh">Digital podium specification</caption><tbody>
        <tr><th scope="row">Display</th><td>4K multi-touch, 50 to 84 inch</td></tr>
        <tr><th scope="row">Built-in PC</th><td>Intel Core i7, 8 GB DDR3 (minimum)</td></tr>
        <tr><th scope="row">Microphone</th><td>Gooseneck microphone</td></tr>
        <tr><th scope="row">Connections</th><td>USB, HDMI, VGA, LAN, XLR</td></tr>
        <tr><th scope="row">Height</th><td>Electrically adjustable</td></tr>
        <tr><th scope="row">Cabling</th><td>Cable and connector management</td></tr>
      </tbody></table>
    </div>
  </div>
  <h3 class="sub-h">More podium models</h3>
  <div class="prods two">{prod('products/podium-2', 'Podium', 'Wilson podium with touch display, gooseneck microphones and side shelves')}{prod('products/podium-3', 'Podium 2', 'Wilson podium with a red front panel and touch display')}</div>
</div></section>

<section class="sec" id="video-wall" aria-labelledby="vw-h"><div class="wrap split">
  <div class="stack"><h2 id="vw-h">{L['video-wall'][1]}</h2><p class="lede">{L['video-wall'][2]}</p>
    <div><a class="btn btn-line" href="/contact?type=quote&amp;product=Video+wall">Ask for a quotation</a></div></div>
  <div class="plate">{img('products/video-wall', '49-inch video wall with 3.5 mm bezel')}</div>
</div></section>

<section class="sec tint" id="led-display" aria-labelledby="led-h"><div class="wrap">
  <div class="sec-head"><h2 id="led-h">{L['led-display'][1]}</h2><p class="lede">{L['led-display'][2]}</p></div>
  <div class="models two">
    {model('products/led-p4', 'P4 Outdoor Full Color Display', [('Pixel pitch', '4 mm'), ('Module', '320 × 160 mm, 80 × 40 pixels'), ('Cabinet', '960 × 960 × 100 mm or 640 × 640 × 100 mm'), ('Brightness', '5500 nits'), ('Refresh rate', '1920 Hz'), ('Viewing angle', 'H 160°, V 140°'), ('Protection', 'IP65'), ('Lifespan', '100,000 hours')], 'Wilson outdoor LED screen on a stage truss showing a football match', 'LED+display')}
    {model('products/led-p10', 'P10 Outdoor Full Color Display', [('Type', 'Outdoor full color display')], 'Wilson outdoor LED screen on a stage at an event', 'LED+display')}
  </div>
</div></section>

<section class="sec" id="video-conferencing" aria-labelledby="vc-h"><div class="wrap split top">
  <div class="stack">
    <h2 id="vc-h">Video conferencing</h2>
    <p class="lede">{L['video-conferencing'][2]}</p>
    <h3>Conference microphone</h3>
    <ul class="ticks"><li>20-foot (6-meter) microphone pickup range</li><li>Built-in 3-microphone array, 360-degree voice pickup</li><li>Full-duplex speakerphone with echo cancellation</li><li>Smart noise filtering and background noise suppression</li><li>For medium to large conference rooms</li><li>5-way conference call; pairing via Bluetooth or USB</li></ul>
    <div><a class="btn btn-line" href="/contact?type=quote&amp;product=Conference+microphone">Ask for a quotation</a></div>
  </div>
  <div class="plate">{img('products/conference-mic', 'Conference microphone with two expansion microphones')}</div>
</div></section>

<section class="sec tint" id="services" aria-labelledby="sv-h"><div class="wrap">
  <div class="sec-head"><h2 id="sv-h">Our services</h2></div>
  <ul class="values">{services}</ul>
</div></section>

<section class="sec" id="computers" aria-labelledby="pc-h"><div class="wrap split top">
  <div class="stack"><h2 id="pc-h">{L['computers'][1]}</h2><p class="lede">{L['computers'][2]}</p>
    <div class="prods two">{prod('products/laptop', '15.6" laptop', 'Wilson 15.6 inch laptop')}{prod('products/aio-pc', '18.5" all-in-one PC with touch screen', 'Wilson 18.5 inch all-in-one PC with touch screen')}</div></div>
  <div class="stack" id="customization"><h3>Customization and branding</h3><p>We produce branded and customized hardware for our clients:</p>
    <ul class="ticks"><li>Production of customized laptops</li><li>Production of customized mobile devices</li></ul>
    <div><a class="btn" href="/contact?type=quote&amp;product=Customized+hardware">Talk to us today</a></div></div>
</div></section>

{cta_close()}"""
    return {"path": "/solutions", "file": "solutions.html", "title": f"Technology Solutions | {BRAND}",
            "desc": "Wilson interactive boards, digital podiums, video walls, LED displays, video conferencing, and Wilson computers.",
            "body": body, "ld": ld}


def page_company():
    values = "".join(f"<li><strong>{t}</strong><span>{d}</span></li>" for t, d in VALUES)
    body = f"""<section class="page-head split-head" aria-labelledby="h1"><div class="wrap">
  <div class="stack">{crumbs('About Us')}<h1 id="h1">About Wilson Multimedia Technologies</h1><p class="lede">{ABOUT_1}</p></div>
  <div class="plate brand-plate">{img('brand/logo-full', 'Wilson', lazy=False)}<p class="brand-tag">Innovation Beyond Imagination</p></div>
</div></section>

<section class="sec" aria-labelledby="who-h"><div class="wrap split top">
  <div class="stack">
    <h2 id="who-h">Who we are</h2>
    <p>{ABOUT_2}</p>
    <p>We are a group of talented, efficient and highly intelligent individuals developing and implementing better technological innovations to meet the existing needs of the global technology market.</p>
    <p>With a combined experience of over a decade in the ICT world, Wilson Multimedia brings to you the best of custom made solutions, meeting your exact needs.</p>
    <p>Our slogan, “Innovation Beyond Imagination”, is an affirmation of our passionate resolve to develop and pioneer better technological innovations in today’s technological space, cutting across diverse businesses globally.</p>
  </div>
  <div class="stack-lg">
    <div class="stack"><h3>Our vision</h3><p>To be a world-class IT integrated solutions development organisation from Africa, servicing clients cutting across various strata of the business world.</p></div>
    <div class="stack"><h3>Our mission</h3><p>To develop technological solutions that meet the custom requirements of our clients, fulfilling our slogan: “Innovation Beyond Imagination”.</p></div>
  </div>
</div></section>

<section class="sec tint" aria-labelledby="lead-h"><div class="wrap split top">
  <figure class="founder"><div class="pic">{img('company/founder', 'Portrait of Unachukwu Wilson')}</div>
    <figcaption><h2 id="lead-h">Unachukwu Wilson</h2><p class="role">President and founder</p><p>Unachukwu Wilson founded Wilson Multimedia Technologies and leads the company as its President.</p></figcaption></figure>
  <div class="stack"><h2>Our offices</h2>
    <dl class="offices"><div><dt>Headquarters</dt><dd>{STREET}, {CITY}, Nigeria</dd></div><div><dt>China office</dt><dd>{CHINA_OFFICE}</dd></div></dl></div>
</div></section>

<section class="sec" aria-labelledby="inst-h"><div class="wrap">
  <div class="sec-head"><h2 id="inst-h">Service and installation</h2></div>
  <div class="prods two photos">{prod('company/install-1', 'A Wilson team with clients after an installation', 'A group of people standing in a conference room in front of interactive displays')}{prod('company/install-2', 'A Wilson interactive display installed in a conference room', 'Conference room with an interactive display, a laptop and a speakerphone on the table')}</div>
</div></section>

<section class="sec tint" aria-labelledby="std-h"><div class="wrap">
  <div class="sec-head"><h2 id="std-h">Wilson products</h2></div>
  <ul class="values">{values}</ul>
</div></section>

<section class="clients" aria-labelledby="cl-h"><div class="wrap"><h2 id="cl-h">Our clients</h2><div class="crests">{crests()}</div>
  <p class="caption">Wilson Multimedia Technologies has installed multimedia devices for FIRS, IRS and corporations in Nigeria.</p></div></section>

{cta_close()}"""
    return {"path": "/company", "file": "company.html", "title": f"About Us | {BRAND}",
            "desc": "Wilson Multimedia Technologies is an indigenous technology solution provider in Abuja, serving enterprise, education and government clients.",
            "body": body, "ld": [ld_crumbs("About Us", "/company"), ld_business()]}


def page_contact():
    body = f"""<section class="page-head" aria-labelledby="h1"><div class="wrap">{crumbs('Contact Us')}<h1 id="h1">Contact us for all your enquiries</h1><p class="lede">We are always ready to respond to your needs.</p></div></section>
<section class="sec" aria-label="Enquiry form and contact details"><div class="wrap contact">
  <div class="stack-lg">
    <address><dl>
      <div><dt>Headquarters</dt><dd>{STREET}, {CITY}, Nigeria</dd></div>
      <div><dt>China office</dt><dd>{CHINA_OFFICE}</dd></div>
      <div><dt>Telephone</dt><dd><a href="tel:{PHONE_1_TEL}">{PHONE_1}</a><br><a href="tel:{PHONE_2_TEL}">{PHONE_2}</a></dd></div>
      <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
    </dl></address>
    <div class="stack"><h2>Dealership enquiry</h2><p>Interested in becoming our dealer? A long and rewarding relationship with us begins with a simple application. Please fill in your details to reach out to us with your dealership enquiry.</p></div>
  </div>
  {enquiry_form()}
</div></section>"""
    return {"path": "/contact", "file": "contact.html", "title": f"Contact Us | {BRAND}",
            "desc": "Request a quotation, apply to become a Wilson dealer or send an enquiry. Wuse 2, Abuja. Call 0802 449 9835.",
            "body": body, "ld": [ld_crumbs("Contact Us", "/contact"), ld_business()]}


def page_privacy():
    d = UPDATED.strftime("%d %B %Y").lstrip("0")
    body = f"""<section class="page-head" aria-labelledby="h1"><div class="wrap">{crumbs('Privacy Policy')}<h1 id="h1">Privacy policy</h1><p class="lede">Effective {d}.</p></div></section>
<section class="sec"><div class="wrap legal">
  <h2>Who we are</h2><p>This website belongs to {LEGAL} (“Wilson”), {STREET}, {CITY}, Nigeria. Questions about your data go to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>What this website collects</h2><p>Only what you type into an enquiry form: your name, organisation, phone number, email address, the state you would cover (dealership enquiries only), the product you are interested in, your message, and the page you sent the form from.</p>
  <h2>Where it goes and why</h2><p>Your enquiry is stored in a database run for Wilson by Supabase, a cloud database provider. Wilson uses it to answer your enquiry and, if you ask, to prepare a quotation or dealership application. Like any web service, Supabase also receives your IP address when the form is sent. The website itself sends your details nowhere else.</p>
  <h2>What this website does not do</h2><ul><li>It sets no cookies.</li><li>It loads no analytics, advertising pixels or tracking scripts.</li><li>Fonts and images are served from this website, not from third parties.</li></ul>
  <h2>Hosting</h2><p>The website is hosted by Vercel. Like any web host, Vercel processes technical information such as your IP address and browser type to deliver pages and protect the service.</p>
  <h2>How long we keep it</h2><p>Wilson keeps enquiries for as long as they are needed to deal with your request and any business that follows from it.</p>
  <h2>Your rights</h2><p>Under the Nigeria Data Protection Act 2023 you can ask Wilson to show you the data it holds about you, correct it, or delete it, and you can object to its use. Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>Changes</h2><p>If this policy changes, the effective date above changes with it.</p>
</div></section>"""
    return {"path": "/privacy", "file": "privacy.html", "title": f"Privacy Policy | {BRAND}",
            "desc": "What the Wilson Multimedia Technologies website collects, where enquiries are stored, and your rights under the Nigeria Data Protection Act 2023.",
            "body": body, "ld": [ld_crumbs("Privacy Policy", "/privacy")]}


def page_terms():
    d = UPDATED.strftime("%d %B %Y").lstrip("0")
    body = f"""<section class="page-head" aria-labelledby="h1"><div class="wrap">{crumbs('Terms of Use')}<h1 id="h1">Terms of use</h1><p class="lede">Effective {d}.</p></div></section>
<section class="sec"><div class="wrap legal">
  <h2>About these terms</h2><p>These terms cover your use of this website, which is run by {LEGAL}, {STREET}, {CITY}, Nigeria.</p>
  <h2>Product information</h2><p>Descriptions, specifications and photographs on this website are for information. Specifications can change. A written quotation from Wilson confirms what will be supplied.</p>
  <h2>Quotations and orders</h2><p>Nothing on this website is an offer to sell at a price. Sending an enquiry does not create an order. An order exists only when Wilson confirms it in writing.</p>
  <h2>Names and logos</h2><p>Client crests and logos identify organisations Wilson has supplied. All trade marks belong to their owners.</p>
  <h2>Using the website</h2><p>You may view and share pages of this website. Do not copy its content for commercial use without Wilson’s permission, and do not attempt to disrupt the website or its enquiry forms.</p>
  <h2>Liability</h2><p>Wilson works to keep this website accurate and available but cannot promise it will always be either. To the extent the law allows, Wilson is not liable for loss arising from use of the website.</p>
  <h2>Law</h2><p>These terms are governed by the laws of the Federal Republic of Nigeria.</p>
  <h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="tel:{PHONE_1_TEL}">{PHONE_1}</a></p>
</div></section>"""
    return {"path": "/terms", "file": "terms.html", "title": f"Terms of Use | {BRAND}",
            "desc": "Terms of use for the Wilson Multimedia Technologies website: product information, quotations, names and logos, and governing law.",
            "body": body, "ld": [ld_crumbs("Terms of Use", "/terms")]}


def page_404():
    body = f"""<section class="lost" aria-labelledby="h1"><div class="wrap">
  <h1 id="h1">This page could not be found</h1>
  <p class="lede">The address may have changed when the website was rebuilt. Everything Wilson offers is a click away.</p>
  <div class="cta-row"><a class="btn" href="/">Go to homepage</a><a class="btn btn-line" href="/solutions">Technology solutions</a><a class="btn btn-line" href="/company">About us</a><a class="btn btn-line" href="/contact">Contact us</a></div>
</div></section>"""
    return {"path": "/404", "file": "404.html", "title": f"Page Not Found | {BRAND}", "noindex": True,
            "desc": "This page could not be found on the Wilson Multimedia Technologies website.", "body": body, "ld": []}


# ----------------------------------------------------------------------------- SEO files
def seo_files(pages):
    listed = [p for p in pages if not p.get("noindex")]
    sm = "".join(f"<url><loc>{SITE}{p['path'] if p['path'] != '/' else '/'}</loc><lastmod>{UPDATED.isoformat()}</lastmod></url>" for p in listed)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    llm = [f"# {BRAND}", "", f"> {ABOUT_1}", "", f"{LEGAL}, {STREET}, {CITY}, Nigeria. Phone {PHONE_1} or {PHONE_2}. Email {EMAIL}.", "", "## Pages", ""]
    llm += [f"- [{p['title'].split(' | ')[0]}]({SITE}{p['path']}): {p['desc']}" for p in listed]
    llm += ["", "## Product lines", ""] + [f"- {n}: {d}" for _, n, d, _, _ in LINES]
    (OUT / "llms.txt").write_text("\n".join(llm) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- guards
BANNED = ["fonts.googleapis", "fonts.gstatic", "one-time", "lorem", "eyebrow", "kicker", "within one working day",
          "authorised agencies", "30,000+", "ibm plex", "guaranteed", "online reputation", "awesome",
          # camera and surveillance products removed on the client's instruction, 31 Oct 2026
          "camera", "surveillance", "thermal", "drone", "cctv", "radar", "gimbal", "ptz", "chenquan",
          "security system", "monitoring device", "/security",
          # brand name removed on the client's instruction, 2 Nov 2026
          " lg ", ">lg ", "lg+", "lg video",
          # old slogan replaced on the client's instruction, 2 Nov 2026
          "makes it better",
          # third-party brands on wilsongrc.com spec sheets are not used
          "yealink", "auo/", "chimei", "csot", "mali t", "msd8386",
          # electronic products section removed on the client's instruction, 2 Nov 2026
          "customized televisions", "electronic products", "air conditioning", "air-conditioning", "fridge", "freezer", "household electronics", "smart tv", "led tv"]


def guards(pages):
    errs = []
    files = {p["file"]: (OUT / p["file"]).read_text(encoding="utf-8") for p in pages}
    for name, txt in list(files.items()) + [(n, (OUT / n).read_text(encoding="utf-8")) for n in ("llms.txt", "sitemap.xml", "robots.txt")]:
        low = txt.lower()
        for b in BANNED:
            if b in low:
                errs.append(f"{name}: banned text '{b}'")
    for p in pages:
        t = files[p["file"]]
        if t.count("<h1") != 1: errs.append(f"{p['file']}: {t.count('<h1')} h1 elements")
        if '<link rel="canonical"' not in t: errs.append(f"{p['file']}: no canonical")
        if len(p["desc"]) > 155: errs.append(f"{p['file']}: description {len(p['desc'])} chars")
        if not p["title"].endswith(" | " + BRAND): errs.append(f"{p['file']}: title format")
        if re.search(r'\sstyle="', t): errs.append(f"{p['file']}: inline style attribute (CSP)")
        if re.search(r"<script(?![^>]*(src=|application/ld\+json))", t): errs.append(f"{p['file']}: inline script (CSP)")
        if "<noscript><img" in t or "facebook.com/tr" in t: errs.append(f"{p['file']}: tracking pixel")
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            try:
                obj = json.loads(m.group(1))
                if obj.get("@type") == "Service" and html.unescape(obj["description"]) not in html.unescape(re.sub(r"<[^>]+>", " ", t).replace("  ", " ")):
                    errs.append(f"{p['file']}: Service description not in visible text: {obj['name']}")
            except Exception as e:
                errs.append(f"{p['file']}: JSON-LD error {e}")
        for m in re.finditer(r'(?:href|src)="(/[^"#?]*)', t):
            u = m.group(1)
            cand = [OUT / u.lstrip("/"), OUT / (u.lstrip("/") + ".html"), OUT / u.lstrip("/") / "index.html"]
            if u != "/" and not any(c.is_file() for c in cand):
                errs.append(f"{p['file']}: broken link {u}")
        for m in re.finditer(r'href="/[^"]*#([\w-]+)"', t):
            pass
    req = ["index.html", "404.html", "privacy.html", "terms.html", "contact.html", "robots.txt", "sitemap.xml", "llms.txt", "og.jpg", "mark.png", "favicon-32.png", "icon-180.png"]
    errs += [f"missing required file {r}" for r in req if not (OUT / r).is_file()]
    # anchors used across pages must exist
    for p in pages:
        for m in re.finditer(r'href="(/[a-z]*)#([\w-]+)"', files[p["file"]]):
            target = next((q for q in pages if q["path"] == (m.group(1) or "/")), None)
            if target and f'id="{m.group(2)}"' not in files[target["file"]]:
                errs.append(f"{p['file']}: anchor {m.group(1)}#{m.group(2)} missing")
    return errs


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    copy_static()
    build_images()
    pages = [page_home(), page_solutions(), page_company(), page_contact(), page_privacy(), page_terms(), page_404()]
    for p in pages:
        (OUT / p["file"]).write_text(layout(p), encoding="utf-8")
    seo_files(pages)
    errs = guards(pages)
    total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"built {len(pages)} pages, {sum(1 for _ in OUT.rglob('*') if _.is_file())} files, {total/1024:.0f} KB")
    if errs:
        print("GUARD FAILURES:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("guards OK")


if __name__ == "__main__":
    main()
