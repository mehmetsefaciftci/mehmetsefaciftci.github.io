"""Assemble every page from one header and footer.

Home, TrunkFit and Streetball bodies live in tools/pages/*.html.
Privacy, Terms and Support keep their <main> element exactly as committed:
the script reads it from the current file and never rewrites legal text.

    python tools/build_pages.py
"""
from pathlib import Path
import html
import re

SITE = Path(__file__).resolve().parents[1]
BASE = "https://mehmetsefaciftci.github.io"
EMAIL = "bsm.interactive@gmail.com"
SB_STORE = "https://apps.apple.com/app/id6816445900"
SB_PRIVACY = "/futsal-legal/privacy.html"
SB_TERMS = "/futsal-legal/terms.html"

PAGES = [
    # path, title, description, og image, nav key, body source (None = keep existing <main>)
    ("index.html", "BSM Interactive | Independent mobile game studio",
     "BSM Interactive is an independent mobile game studio by Mehmet Sefa Çiftci, making TrunkFit and Streetball: Online for iPhone.",
     "bsm-home.jpg", "home", "home.html"),
    ("trunkfit/index.html", "TrunkFit | Car-trunk packing puzzle | BSM Interactive",
     "TrunkFit is a car-trunk packing puzzle by BSM Interactive. Fit bags, boxes and everyday objects into the trunk. Coming soon to the App Store.",
     "trunkfit.jpg", "trunkfit", "trunkfit.html"),
    ("streetball/index.html", "Streetball: Online | 3v3 street football | BSM Interactive",
     "Streetball: Online is a 3v3 online street football game by BSM Interactive with 3-minute matches. Available on the App Store.",
     "streetball.jpg", "streetball", "streetball.html"),
    ("trunkfit/privacy/index.html", None, None, "trunkfit.jpg", "", None),
    ("trunkfit/terms/index.html", None, None, "trunkfit.jpg", "", None),
    ("trunkfit/support/index.html", None, None, "trunkfit.jpg", "", None),
]

EXT = ('<svg aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" '
       'stroke-linecap="round" stroke-linejoin="round"><path d="M7 13 13 7M8 7h5v5"/></svg>')


def header(nav):
    def item(key, href, label, extra=""):
        cur = ' aria-current="page"' if key == nav else ""
        cls = f' class="{extra}"' if extra else ""
        return f'<li><a{cls} href="{href}"{cur}>{label}</a></li>'
    return (
        '<a class="skip" href="#content">Skip to content</a>'
        '<header class="site-header"><div class="wrap nav">'
        '<a class="brand" href="/" aria-label="BSM Interactive home">'
        '<img src="/assets/img/bsm-logo.webp" alt="BSM" width="480" height="259"><span>INTERACTIVE</span></a>'
        '<nav aria-label="Main navigation"><ul class="menu">'
        + item("games", "/#games", "Games")
        + item("trunkfit", "/trunkfit/", "TrunkFit", "hide-sm")
        + item("streetball", "/streetball/", "Streetball", "hide-sm")
        + '<li><a class="menu-cta" href="/#contact">Contact</a></li>'
        '</ul></nav></div></header>'
    )


FOOTER = f"""<footer class="footer"><div class="wrap">
<div class="footer-grid">
<div><a class="brand" href="/" aria-label="BSM Interactive home"><img src="/assets/img/bsm-logo.webp" alt="BSM" width="480" height="259" loading="lazy"><span>INTERACTIVE</span></a>
<p class="tag">Independent mobile game studio by Mehmet Sefa Çiftci.</p></div>
<div><h2>TrunkFit</h2><ul><li><a href="/trunkfit/">About the game</a></li><li><a href="/trunkfit/support/">Support</a></li><li><a href="/trunkfit/privacy/">Privacy Policy</a></li><li><a href="/trunkfit/terms/">Terms of Use</a></li></ul></div>
<div><h2>Streetball</h2><ul><li><a href="/streetball/">About the game</a></li><li><a href="{SB_STORE}" rel="noopener">App Store</a></li><li><a href="{SB_PRIVACY}">Privacy Policy</a></li><li><a href="{SB_TERMS}">Terms of Use</a></li></ul></div>
<div><h2>Contact</h2><ul><li><a class="contact" href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
</div>
<div class="footer-bottom"><p>© 2026 BSM Interactive · Mehmet Sefa Çiftci</p><p>Made for iPhone</p></div>
</div></footer>"""


def head(title, desc, og, path):
    url = BASE + "/" + path.replace("index.html", "")
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="theme-color" content="#120b33">'
        f'<title>{t}</title><meta name="description" content="{d}">'
        f'<link rel="canonical" href="{url}">'
        '<link rel="icon" type="image/png" href="/favicon.png">'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
        '<link rel="preload" href="/assets/fonts/fredoka-bold.woff" as="font" type="font/woff" crossorigin>'
        '<link rel="stylesheet" href="/assets/site.css">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="BSM Interactive">'
        f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
        f'<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/og/{og}">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta name="twitter:card" content="summary_large_image">'
        '</head><body>'
    )


def fill(body):
    return (body.replace("{EMAIL}", EMAIL).replace("{SB_STORE}", SB_STORE)
            .replace("{SB_PRIVACY}", SB_PRIVACY).replace("{SB_TERMS}", SB_TERMS).replace("{EXT}", EXT))


for path, title, desc, og, nav, src in PAGES:
    target = SITE / path
    if src is None:
        old = target.read_text(encoding="utf-8")
        title = html.unescape(re.search(r"<title>(.*?)</title>", old).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="(.*?)">', old).group(1))
        main = re.search(r"<main\b.*?</main>", old, re.S).group(0)
    else:
        main = fill((SITE / "tools" / "pages" / src).read_text(encoding="utf-8")).strip()
    page = head(title, desc, og, path) + header(nav) + main + FOOTER + "</body></html>\n"
    # Asset paths relative to the page, so images also load from a local copy or any base path.
    rel = "../" * path.count("/")
    for a in ('"/assets/', '"/favicon.png"', '"/apple-touch-icon.png"'):
        page = page.replace(a, '"' + rel + a[2:])
    target.write_text(page, encoding="utf-8")
    print("wrote", path)
