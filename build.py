#!/usr/bin/env python3
"""
Static site builder for Amy Luk Homes.

    python3 build.py          # writes site/*.html from src/pages/*.html

Edit SITE / TESTIMONIALS / AREAS / PROPERTIES below to update content everywhere.
Pages live in src/pages; each starts with a small header block:

    <!--
    title: Page title
    description: Meta description
    nav: about
    -->

and may use tokens like {{phone}}, {{icon:arrow}}, {{reviews:seller}}, {{form:valuation}}.
"""
import html
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src" / "pages"
OUT = ROOT / "site"


def asset_version():
    """Changes whenever styles.css or main.js change, so browsers load the new copy."""
    import hashlib
    data = (OUT / "styles.css").read_bytes() + (OUT / "main.js").read_bytes()
    return hashlib.md5(data).hexdigest()[:8]

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
SITE = {
    "name": "Amy Luk",
    "brand": "Amy Luk Homes",
    "url": "https://amylukhomes.com",
    "phone": "626-383-2720",
    "phone_href": "+16263832720",
    "email": "amylukhomes@gmail.com",
    "street": "334 Madson Place",
    "city": "Davis",
    "state": "CA",
    "zip": "95618",
    "dre": "02190627",  # confirmed by Amy
    "brokerage": "goodhome group | RE/MAX Gold",
    "broker_legal": "Norcal Gold Inc.",
    "broker_dre": "01215931",
    "instagram": "https://www.instagram.com/amylukrealestate/",
    "tiktok": "https://www.tiktok.com/@amylukrealestate",
    "google": "https://share.google/tj3liugtJJQZNDGvN",
    # Set to a form service URL (e.g. https://formspree.io/f/xxxx) to receive
    # submissions directly. Left blank, forms open a pre-filled email instead.
    "form_endpoint": "https://formspree.io/f/meagbvqg",
}

TESTIMONIALS = [
    {
        "name": "Barnali B.", "role": "buyer", "label": "Home buyer", "stars": True,
        "text": "It was a pleasure to work with Amy in buying our new house. She is knowledgeable, energetic, "
                "enthusiastic and very easy to work with. She went above and beyond to make sure we can close "
                "our house on time and have a smooth move to our new house. She also helped us with referrals "
                "for minor works we needed. I would definitely recommend her to any of my friends who needs "
                "help in buying/selling properties.",
        "pull": "She went above and beyond to make sure we could close on time and have a smooth move to our new house.",
    },
    {
        "name": "Elizabeth A.", "role": "seller", "label": "Home seller", "stars": False,
        "text": "Hire Amy. I can’t make it any more straightforward than that. She just closed my mother’s home "
                "and was a great partner and knowledgeable professional throughout. As I don’t live in Davis, "
                "she took care of everything really — arranging to have the home cleaned, repaired, inspected, "
                "staged, shown, and finally sold! She understood the complexities around the sale’s financing "
                "and the city’s many requirements, she was transparent and expedient in decision-making, and "
                "her personality (calm, approachable, and pragmatic) made a hard thing so much easier to do. "
                "I’m indebted to her and can’t recommend her highly enough.",
        "pull": "As I don’t live in Davis, she took care of everything — arranging to have the home cleaned, "
                "repaired, inspected, staged, shown, and finally sold!",
    },
    {
        "name": "Joey & Linli", "role": "buyer", "label": "First-time home buyers", "stars": True,
        "text": "We had an excellent experience working with Amy Luk and would highly recommend her. My wife and "
                "I were first-time homebuyers, and Amy made the entire process smooth and much less stressful. "
                "She was consistently responsive, organized, and proactive — answering our questions quickly, "
                "explaining each step clearly, and helping us make informed decisions without pressure…",
        "pull": "We were first-time homebuyers, and Amy made the entire process smooth and much less stressful.",
    },
    {
        "name": "Andrew B.", "role": "seller", "label": "Home seller", "stars": False,
        "text": "I had a great experience selling my home with Amy. She was professional, responsive, and very "
                "knowledgeable. There were some challenges along the way, but she really stayed on top of "
                "everything to get answers and resolve any issues that came up. We were even able to close "
                "earlier than expected. I truly appreciate her hard work and would highly recommend her to "
                "anyone looking to sell their home.",
        "pull": "There were some challenges along the way, but she stayed on top of everything — we even closed earlier than expected.",
    },
    {
        "name": "Dan Z.", "role": "buyer", "label": "Home buyer", "stars": True,
        "text": "I cannot praise Amy enough for being such a wonderful agent to work with. Throughout the entire "
                "process, Amy worked hard to keep us well informed, worked seamlessly with everyone involved in "
                "the process and was so kind and easy to work with the entire time. She is an excellent "
                "communicator, extremely knowledgeable and resourceful with an eye for detail and went the extra "
                "mile with some last-minute painting touchups needed in the property we purchased…",
        "pull": "An excellent communicator, extremely knowledgeable and resourceful with an eye for detail.",
    },
]

AREA_LINKS = {"Davis": "living-in-davis.html", "Woodland": "living-in-woodland.html"}

AREAS = [
    ("Davis", "Greenbelts, bike paths & UC Davis"),
    ("Woodland", "Historic downtown & tree-lined streets"),
    ("Yolo County", "West Sacramento, Winters & beyond"),
    ("Sacramento County", "Sacramento, Elk Grove & surrounding areas"),
    ("Solano County", "Dixon, Vacaville & Fairfield"),
    ("Placer County", "Roseville, Rocklin & Lincoln"),
]

# Properties page. Newest first. Copied from Amy's Zillow profile (Nov 2026).
#   status: "For Sale" (shows under Active Listings), "Pending", or "Sold"
#   side:   "Buyer", "Seller", or "Buyer & Seller" (who Amy represented)
#   note:   optional short line, e.g. an open house (remove it when it's over)
#   image:  optional photo path relative to site/, e.g. "assets/1254-bray.webp"
#           (only use photos you have the rights to)
#   link:   optional URL, e.g. the Zillow page for an active listing
#   featured: True shows a sold home in "Recent sales" on the home page (up to 4;
#           with none marked, the 4 newest show)
# To add a sale: copy one line, paste it at the top of the Sold group, edit it.

# Override for the "Homes sold" number. 0 = count the Sold homes listed below.
HOMES_SOLD = 0

PROPERTIES = [
    # Active
    {"status": "For Sale", "address": "1254 Bray Dr", "city": "Woodland", "price": 599000, "beds": 3, "baths": 2, "sqft": 1587, "side": "Seller", "note": "Open house Sat 12/12 1:30–3:30 · Sun 12/13 1–3pm", "link": "1254-bray-dr.html", "image": "assets/listings/bray/38.webp"},
    # Sold
    {"status": "Sold", "address": "1661 Spring St #433", "city": "Davis", "price": 605000, "beds": 2, "baths": 2, "sqft": 1431, "side": "Buyer", "image": "assets/listings/sold/spring.webp"},
    {"status": "Sold", "address": "633 Fourness Dr", "city": "West Sacramento", "price": 405000, "beds": 3, "baths": 2, "sqft": 1264, "side": "Buyer", "image": "assets/listings/sold/fourness.webp"},
    {"status": "Sold", "address": "816 Rosalind Ave", "city": "Yuba City", "price": 290000, "beds": 2, "baths": 1, "sqft": 976, "side": "Buyer", "image": "assets/listings/sold/rosalind.webp"},
    {"status": "Sold", "address": "1525 Griffith Dr", "city": "Woodland", "price": 660000, "beds": 5, "baths": 4, "sqft": 2713, "side": "Buyer", "image": "assets/listings/sold/griffith.webp"},
    {"status": "Sold", "address": "1107 Greene Ter", "city": "Davis", "price": 479000, "beds": 3, "baths": 3, "sqft": 1205, "side": "Seller", "image": "assets/listings/sold/1107-greene.webp"},
    {"status": "Sold", "address": "2750 Brentwood Pl", "city": "Davis", "price": 860000, "beds": 4, "baths": 2, "sqft": 1596, "side": "Buyer", "featured": True, "image": "assets/listings/sold/brentwood.webp"},
    {"status": "Sold", "address": "2000 Banks Pl", "city": "Woodland", "price": 660000, "beds": 3, "baths": 3, "sqft": 2119, "side": "Seller", "featured": True, "image": "assets/listings/sold/banks.webp"},
    {"status": "Sold", "address": "1569 Osborn Dr", "city": "Woodland", "price": 845000, "beds": 4, "baths": 4, "sqft": 3033, "side": "Buyer", "featured": True, "image": "assets/listings/sold/osborn.webp"},
    {"status": "Sold", "address": "2021 Santos St", "city": "Woodland", "price": 760000, "beds": 4, "baths": 3, "sqft": 2282, "side": "Buyer", "image": "assets/listings/sold/santos.webp"},
    {"status": "Sold", "address": "1813 Shellhammer Dr", "city": "Woodland", "price": 687000, "beds": 4, "baths": 3, "sqft": 2443, "side": "Buyer", "image": "assets/listings/sold/shellhammer.webp"},
    {"status": "Sold", "address": "2405 Temple Dr", "city": "Davis", "price": 660000, "beds": 3, "baths": 2, "sqft": 1475, "side": "Buyer", "image": "assets/listings/sold/temple.webp"},
    {"status": "Sold", "address": "2124 Miekle Ave", "city": "Woodland", "price": 850000, "beds": 4, "baths": 3, "sqft": 3004, "side": "Buyer", "image": "assets/listings/sold/miekle.webp"},
    {"status": "Sold", "address": "3702 Miwok Pl", "city": "Davis", "price": 1022000, "beds": 4, "baths": 3, "sqft": 2751, "side": "Buyer", "featured": True, "image": "assets/listings/sold/miwok.webp"},
    {"status": "Sold", "address": "3315 Laguna Ave", "city": "Davis", "price": 790000, "beds": 4, "baths": 2, "sqft": 1851, "side": "Buyer", "image": "assets/listings/sold/laguna.webp"},
    {"status": "Sold", "address": "5879 Da Vinci Way", "city": "Sacramento", "price": 595000, "beds": 3, "baths": 2, "sqft": 2081, "side": "Seller", "image": "assets/listings/sold/da-vinci.webp"},
    {"status": "Sold", "address": "4346 El Macero Dr", "city": "Davis", "price": 700000, "beds": 3, "baths": 2, "sqft": 1725, "side": "Buyer", "image": "assets/listings/sold/el-macero.webp"},
    {"status": "Sold", "address": "216 Cypress Dr", "city": "Woodland", "price": 639000, "beds": 4, "baths": 2, "sqft": 1808, "side": "Buyer", "image": "assets/listings/sold/cypress.webp"},
    {"status": "Sold", "address": "1000 Berryessa Ln #224", "city": "Davis", "price": 716000, "beds": 3, "baths": 3, "sqft": 1761, "side": "Buyer", "image": "assets/listings/sold/berryessa.webp"},
    {"status": "Sold", "address": "3507 Koso St", "city": "Davis", "price": 799000, "beds": 3, "baths": 3, "sqft": 1892, "side": "Buyer", "image": "assets/listings/sold/koso.webp"},
    {"status": "Sold", "address": "313 Grafton St", "city": "Woodland", "price": 540000, "beds": 4, "baths": 2, "sqft": 1786, "side": "Seller", "image": "assets/listings/sold/grafton.webp"},
    {"status": "Sold", "address": "1805 Sander St", "city": "Woodland", "price": 640000, "beds": 4, "baths": 3, "sqft": 2587, "side": "Buyer", "image": "assets/listings/sold/sander.webp"},
    {"status": "Sold", "address": "6551-6553 Driftwood St", "city": "Sacramento", "price": 760000, "type": "Duplex", "side": "Buyer", "image": "assets/listings/sold/driftwood.webp"},
    {"status": "Sold", "address": "1170 Greene Ter", "city": "Davis", "price": 363500, "beds": 2, "baths": 2, "sqft": 954, "side": "Buyer", "image": "assets/listings/sold/1170-greene.webp"},
    # Sales not shown on Zillow (add address and beds/baths/sqft when known)
    {"status": "Sold", "address": "Private sale", "city": "Davis", "price": 985000, "side": "Buyer", "note": "Off-market", "image": "assets/listings/sold/arroyo.webp"},
    {"status": "Sold", "address": "4204 Cowell Blvd", "city": "Davis", "price": 569000, "beds": 3, "baths": 2, "sqft": 1450, "side": "Buyer", "image": "assets/listings/sold/cowell.webp"},
    {"status": "Sold", "address": "1033 Greene Ter", "city": "Davis", "price": 492000, "beds": 3, "baths": 3, "sqft": 1384, "side": "Buyer", "image": "assets/listings/sold/1033-greene.webp"},
]

# ---------------------------------------------------------------------------
# Icons (inline SVG, 24x24, stroke = currentColor)
# ---------------------------------------------------------------------------
_S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICONS = {
    "arrow": f'<svg {_S}><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "arrow-left": f'<svg {_S}><path d="M19 12H5M11 6l-6 6 6 6"/></svg>',
    "phone": f'<svg {_S}><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    "chat": f'<svg {_S}><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>',
    "mail": f'<svg {_S}><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "pin": f'<svg {_S}><path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>',
    "home": f'<svg {_S}><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>',
    "key": f'<svg {_S}><circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M16 7l3 3M14 9l2 2"/></svg>',
    "compass": f'<svg {_S}><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/></svg>',
    "search": f'<svg {_S}><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    "chart": f'<svg {_S}><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>',
    "message": f'<svg {_S}><path d="M4 5h16v11H8l-4 4z"/><path d="M8 9h8M8 12h5"/></svg>',
    "shield": f'<svg {_S}><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
    "check": f'<svg {_S}><path d="m5 12 5 5 9-10"/></svg>',
    "camera": f'<svg {_S}><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>',
    "doc": f'<svg {_S}><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/></svg>',
    "heart": f'<svg {_S}><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',
    "play": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
    "instagram": f'<svg {_S}><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.6 3c.3 2.2 1.6 3.7 3.9 3.9v3.1c-1.4.1-2.7-.3-3.9-1.1v6.2c0 4.3-4.6 6.9-8.3 4.8-3.6-2-3.6-7.3.1-9.2 1-.5 2.2-.7 3.3-.5v3.3c-.5-.2-1-.2-1.5-.1-1.6.4-2.1 2.4-.9 3.5 1.3 1.1 3.3.3 3.3-1.5V3z"/></svg>',
    "google": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.6 10.2H12v3.9h5.5c-.5 2.5-2.6 4-5.5 4a6.1 6.1 0 1 1 3.9-10.8l2.9-2.8A10 10 0 1 0 12 22c5.5 0 9.9-3.9 9.9-10 0-.6 0-1.2-.3-1.8z"/></svg>',
    "eho": f'<svg {_S}><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M9 13h6M9 16h6"/></svg>',
}


def icon(name):
    return ICONS[name]


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------
def initials(name):
    parts = [p for p in re.split(r"[\s&]+", name) if p and p[0].isalpha()]
    return "".join(p[0] for p in parts[:2]).upper()


def stars(t):
    return '<div class="stars" aria-label="5 out of 5 stars">★★★★★</div>' if t.get("stars") else ""


def testimonial_slider(role=None):
    items = [t for t in TESTIMONIALS if role in (None, t["role"])]
    slides = "\n".join(
        f'''      <figure class="slide" role="group" aria-roledescription="slide" aria-label="{i + 1} of {len(items)}">
        <div class="quote-mark" aria-hidden="true">“</div>
        <blockquote>{esc(t["pull"])}</blockquote>
        <figcaption class="cite"><strong>{esc(t["name"])}</strong><span>{esc(t["label"])}</span></figcaption>
      </figure>'''
        for i, t in enumerate(items)
    )
    return f'''<div class="slider" data-slider aria-roledescription="carousel" aria-label="Client reviews">
    <div class="slides" aria-live="polite">
{slides}
    </div>
    <div class="slider-nav">
      <button class="slider-btn" type="button" data-prev aria-label="Previous review">{icon("arrow-left")}</button>
      <div class="dots"></div>
      <button class="slider-btn" type="button" data-next aria-label="Next review">{icon("arrow")}</button>
    </div>
  </div>'''


def reviews(role="all"):
    items = [t for t in TESTIMONIALS if role == "all" or t["role"] == role]
    cards = "\n".join(
        f'''    <article class="review reveal">
      {stars(t)}
      <blockquote>{esc(t["text"])}</blockquote>
      <footer>
        <div class="avatar" aria-hidden="true">{initials(t["name"])}</div>
        <div><strong>{esc(t["name"])}</strong><span>{esc(t["label"])}</span></div>
        <span class="tag">{"Bought" if t["role"] == "buyer" else "Sold"}</span>
      </footer>
    </article>'''
        for t in items
    )
    return f'<div class="reviews">\n{cards}\n  </div>'


def areas():
    return '<div class="areas">\n' + "\n".join(
        (f'    <a class="area area-link reveal" href="{AREA_LINKS[n]}">{icon("pin")}<div><strong>{esc(n)}</strong><span>{esc(d)}</span><em>Read the guide →</em></div></a>'
         if n in AREA_LINKS else
         f'    <div class="area reveal">{icon("pin")}<div><strong>{esc(n)}</strong><span>{esc(d)}</span></div></div>')
        for n, d in AREAS
    ) + "\n  </div>"


def money(n):
    return f"${n:,.0f}" if isinstance(n, (int, float)) else str(n)


def money_short(n):
    return f"${n / 1_000_000:.1f}M" if n >= 1_000_000 else f"${n / 1000:.0f}K"


def sold():
    return [p for p in PROPERTIES if p.get("status", "Sold") == "Sold"]


def active():
    return [p for p in PROPERTIES if p.get("status", "Sold") != "Sold"]


def listing_card(p):
    is_active = p.get("status", "Sold") != "Sold"
    side = {"Buyer": "Represented buyer", "Seller": "Represented seller",
            "Buyer & Seller": "Represented buyer & seller"}.get(p.get("side"), p.get("side", ""))
    if is_active and p.get("side") == "Seller":
        side = "Listed by Amy"
    parts = []
    if p.get("type"): parts.append(esc(p["type"]))
    if p.get("beds"): parts.append(f'{p["beds"]} bd')
    if p.get("baths"): parts.append(f'{p["baths"]} ba')
    if p.get("sqft"): parts.append(f'{p["sqft"]:,} sq ft' if isinstance(p["sqft"], int) else f'{esc(p["sqft"])} sq ft')
    specs = "".join(f"<span>{s}</span>" for s in parts)
    img = (f'\n      <div class="card-img"><img src="{esc(p["image"])}" alt="{esc(p["address"])}, '
           f'{esc(p["city"])}" loading="lazy"></div>') if p.get("image") else ""
    note = f'\n        <div class="note">{esc(p["note"])}</div>' if p.get("note") else ""
    if is_active:
        href = p.get("link") or "contact.html?intent=explore"
        external = str(p.get("link", "")).startswith("http")
        ext = ' target="_blank" rel="noopener"' if external else ""
        label = ("View listing" if external else "View photos &amp; details") if p.get("link") else "Ask about this home"
        cta = f'\n        <a class="link-arrow" href="{esc(href)}"{ext}>{label} {icon("arrow")}</a>'
    else:
        cta = ""
    return f'''    <article class="card listing{" is-active" if is_active else ""} reveal">{img}
      <div class="card-body">
        <div class="listing-top"><span class="pill">{esc(p.get("status", "Sold"))}</span><span class="side">{esc(side)}</span></div>
        <div class="price">{money(p.get("price", ""))}</div>
        <h3>{esc(p["address"])}</h3>
        <div class="city">{esc(p["city"])}, CA</div>
        <div class="specs">{specs}</div>{note}{cta}
      </div>
    </article>'''


def portfolio(part):
    if part == "stats":
        s = sold()
        volume = sum(p["price"] for p in s)
        cities = len({p["city"] for p in s})
        items = [(str(HOMES_SOLD or len(s)), "Homes sold"), (money_short(volume), "In sales volume"),
                 (money_short(volume / len(s)), "Average sale price"), (str(cities), "Cities served")]
        return '<div class="stats reveal">' + "".join(
            f'<div class="stat"><strong>{v}</strong><span>{k}</span></div>' for v, k in items) + "</div>"
    if part == "featured":
        picks = [p for p in sold() if p.get("featured")] or sold()[:4]
        cards = []
        for p in sorted(picks[:4], key=lambda h: -h["price"]):
            specs = " · ".join(s for s in [
                f'{p["beds"]} bd' if p.get("beds") else p.get("type", ""),
                f'{p["baths"]} ba' if p.get("baths") else "",
                f'{p["sqft"]:,} sq ft' if isinstance(p.get("sqft"), int) else ""] if s)
            img = f'<div class="sale-mini-img"><img src="{esc(p["image"])}" alt="{esc(p["address"])}, {esc(p["city"])}" loading="lazy"></div>' if p.get("image") else ""
            cards.append(f'''    <article class="sale-mini reveal">{img}
      <div class="sale-mini-top">Sold</div>
      <div class="sale-mini-price">{money(p["price"])}</div>
      <div class="sale-mini-addr">{esc(p["address"])}, {esc(p["city"])}</div>
      <div class="sale-mini-specs">{specs}</div>
    </article>''')
        return '<div class="sales-mini">\n' + "\n".join(cards) + "\n  </div>"
    if part.startswith("sales_"):
        city = part[len("sales_"):].replace("-", " ").title()
        homes = sorted([p for p in sold() if p["city"] == city and p.get("image") and p["address"] != "Private sale"],
                       key=lambda p: -p["price"])[:3]
        cards = []
        for p in homes:
            specs = " · ".join(x for x in [f'{p["beds"]} bd' if p.get("beds") else "", f'{p["baths"]} ba' if p.get("baths") else "",
                                           f'{p["sqft"]:,} sq ft' if isinstance(p.get("sqft"), int) else ""] if x)
            cards.append(f'''<article class="pa-card">
      <div class="pa-card-img"><img src="{esc(p["image"])}" alt="{esc(p["address"])}, {esc(p["city"])}" loading="lazy"><span class="pa-tag-light">Sold</span></div>
      <div class="pa-card-body"><div class="pa-card-price">{money(p["price"])}</div><div class="pa-card-addr">{esc(p["address"])}</div><div class="pa-card-city">{specs}</div></div>
    </article>''')
        return '<div class="gd-sales">' + "\n".join(cards) + "</div>"
    if part == "stat_cards":
        s = sold()
        volume = sum(p["price"] for p in s)
        items = [(str(HOMES_SOLD or len(s)), "Homes sold"), (money_short(volume), "In sales volume"),
                 (money_short(volume / len(s)), "Average sale price"), (str(len({p["city"] for p in s})), "Cities served")]
        return '<div class="pa-stats">' + "".join(
            f'<div class="pa-stat"><strong>{v}</strong><span>{k}</span></div>' for v, k in items) + "</div>"
    if part == "active_feature":
        homes = active()
        if not homes:
            return '<p class="muted">No active listings right now. New listings are on the way.</p>'
        out = []
        for p in homes:
            specs = " · ".join(x for x in [f'{p["beds"]} bd' if p.get("beds") else "", f'{p["baths"]} ba' if p.get("baths") else "",
                                           f'{p["sqft"]:,} sq ft' if isinstance(p.get("sqft"), int) else ""] if x)
            photo = (f'<img src="{esc(p["image"])}" alt="{esc(p["address"])}, {esc(p["city"])}">' if p.get("image")
                     else f'<span class="pa-ph">{icon("home")}</span>')
            link = p.get("link")
            ext = ' target="_blank" rel="noopener"' if str(link or "").startswith("http") else ""
            btns = (f'<a class="btn" href="{esc(link)}"{ext}>View photos &amp; details {icon("arrow")}</a>' if link else "") + \
                   '<a class="btn btn-outline" href="contact.html?intent=buy">Ask about this home</a>'
            note = f'<div class="pa-note">{esc(p["note"])}</div>' if p.get("note") else ""
            by = "Listed by Amy" if p.get("side") == "Seller" else "Represented buyer"
            media = f'<a class="pa-feature-img" href="{esc(link)}"{ext}>{photo}</a>' if link else f'<div class="pa-feature-img">{photo}</div>'
            out.append(f'''<article class="pa-feature reveal">
      {media}
      <div class="pa-feature-body">
        <div class="pa-tags"><span class="pa-pill">{esc(p.get("status", "For Sale"))}</span><span>{by}</span></div>
        <div class="pa-feature-price">{money(p["price"])}</div>
        <h3>{esc(p["address"])}</h3>
        <div>{esc(p["city"])}, CA · {specs}</div>
        {note}
        <div class="pa-btns">{btns}</div>
      </div>
    </article>''')
        return "\n".join(out)
    if part == "sold_grid":
        homes = sold()
        def area(c): return c if c in ("Davis", "Woodland") else "Sacramento area"
        chips = [("all", f"All {len(homes)}")] + [(a, a) for a in ("Davis", "Woodland", "Sacramento area")]
        chip_html = "".join(f'<button type="button" class="pa-chip{" on" if k == "all" else ""}" data-f="{esc(k)}">{esc(l)}</button>' for k, l in chips)
        cards = []
        for i, p in enumerate(homes):
            specs = " · ".join(x for x in [p.get("type", ""), f'{p["beds"]} bd' if p.get("beds") else "",
                                           f'{p["baths"]} ba' if p.get("baths") else "",
                                           f'{p["sqft"]:,} sq ft' if isinstance(p.get("sqft"), int) else ""] if x)
            side = {"Buyer": "Represented buyer", "Seller": "Represented seller"}.get(p.get("side"), "Represented buyer & seller")
            photo = (f'<img src="{esc(p["image"])}" alt="{esc(p["address"])}, {esc(p["city"])}" loading="lazy">' if p.get("image")
                     else f'<span class="pa-ph">{icon("home")}</span>')
            tag = f'<span class="pa-tag-dark">{esc(p["note"])}</span>' if p.get("note") else ""
            cards.append(f'''    <article class="pa-card{" pa-more" if i >= 9 else ""}" data-area="{esc(area(p["city"]))}" data-side="{esc(p.get("side", ""))}">
      <div class="pa-card-img">{photo}{tag}<span class="pa-tag-light">Sold</span></div>
      <div class="pa-card-body">
        <div class="pa-card-price">{money(p["price"])}</div>
        <div class="pa-card-addr">{esc(p["address"])}</div>
        <div class="pa-card-city">{esc(p["city"])}, CA{(" · " + specs) if specs else ""}</div>
      </div>
    </article>''')
        more = f'<div class="pa-showall"><button type="button" class="btn btn-outline" id="pa-showall">Show all {len(homes)} homes</button></div>' if len(homes) > 9 else ""
        return f'''<div class="pa-chips" role="group" aria-label="Filter sales">{chip_html}</div>
  </div>
  <div class="pa-grid" id="pa-grid">
{chr(10).join(cards)}
  </div>
  {more}
  <script>
  (function () {{
    var grid = document.getElementById('pa-grid'), cards = grid.querySelectorAll('.pa-card'), btn = document.getElementById('pa-showall');
    if (btn) btn.onclick = function () {{ grid.classList.add('show-all'); btn.parentNode.remove(); }};
    document.querySelectorAll('.pa-chip').forEach(function (c) {{
      c.onclick = function () {{
        document.querySelectorAll('.pa-chip').forEach(function (x) {{ x.classList.toggle('on', x === c); }});
        var f = c.getAttribute('data-f');
        if (f !== 'all') {{ grid.classList.add('show-all'); if (btn && btn.parentNode) btn.parentNode.remove(); }}
        cards.forEach(function (k) {{
          var ok = f === 'all' || k.getAttribute('data-area') === f || k.getAttribute('data-side') === f;
          k.hidden = !ok;
        }});
      }};
    }});
  }}());
  </script>
  <div>'''
    homes = active() if part == "active" else sold()
    if not homes:
        return f'''<div class="empty-state reveal">
    <div class="feature-icon">{icon("home")}</div>
    <h3>No active listings right now</h3>
    <p class="muted">New listings are on the way. Thinking about selling? I’d love to help you prepare.</p>
    <div class="hero-actions" style="justify-content:center;margin-top:26px">
      <a class="btn" href="sell.html#valuation">Get a home valuation {icon("arrow")}</a>
    </div>
  </div>'''
    return '<div class="listings">\n' + "\n".join(listing_card(p) for p in homes) + "\n  </div>"


def form_attrs(subject):
    ep = SITE["form_endpoint"]
    a = f'data-lead-form data-email="{SITE["email"]}" data-subject="{esc(subject)}"'
    if ep:
        a += f' data-endpoint="{esc(ep)}" action="{esc(ep)}" method="POST"'
    return a


def form_success(title):
    extra = ("Your email app should have opened with your details filled in — just press send."
             if not SITE["form_endpoint"] else "I’ll be in touch shortly, usually within one business day.")
    return f'''<div class="form-success" role="status">
      <div class="check">{icon("check")}</div>
      <h3>{esc(title)}</h3>
      <p class="muted">{extra} Prefer to talk? Call or text <a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>.</p>
    </div>'''


CONTACT_FIELDS = '''<div class="field"><label for="{p}-name">Name</label><input id="{p}-name" name="name" autocomplete="name" required></div>
        <div class="field"><label for="{p}-email">Email</label><input id="{p}-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field full"><label for="{p}-phone">Phone <span class="opt">(optional)</span></label><input id="{p}-phone" name="phone" type="tel" autocomplete="tel"></div>'''

TIMELINE = '''<select id="{p}-timeline" name="timeline">
            <option value="">Select…</option><option>As soon as possible</option><option>1–3 months</option>
            <option>3–6 months</option><option>6+ months</option><option>Just exploring</option>
          </select>'''


def form(kind):
    if kind == "valuation":
        p = "val"
        return f'''<div class="form-card">
    <h3>Request your free home valuation</h3>
    <p>A personalized Comparative Market Analysis based on recent sales, current competition, and your home’s unique features. No obligation.</p>
    <form {form_attrs("Home valuation request")}>
      <div class="form-grid">
        <div class="field full"><label for="val-address">Property address</label><input id="val-address" name="property_address" autocomplete="street-address" required></div>
        <div class="field"><label for="val-city">City</label><input id="val-city" name="city" autocomplete="address-level2" value="Davis"></div>
        <div class="field"><label for="val-timeline">When are you thinking of selling?</label>{TIMELINE.format(p=p)}</div>
        <div class="field"><label for="val-beds">Bedrooms <span class="opt">(optional)</span></label><input id="val-beds" name="bedrooms" inputmode="numeric"></div>
        <div class="field"><label for="val-baths">Bathrooms <span class="opt">(optional)</span></label><input id="val-baths" name="bathrooms" inputmode="decimal"></div>
        {CONTACT_FIELDS.format(p=p)}
        <div class="field full"><label for="val-notes">Anything I should know? <span class="opt">(optional)</span></label><textarea id="val-notes" name="notes" placeholder="Recent upgrades, questions, timing…"></textarea></div>
        <div class="full"><button class="btn btn-block" type="submit">Request my valuation {icon("arrow")}</button>
        <p class="form-note">Your information is only used to respond to your request — never shared or sold.</p></div>
      </div>
    </form>
    {form_success("Thank you — your request is on its way")}
  </div>'''

    if kind == "buyer":
        p = "buy"
        area_chips = "".join(
            f'<label><input type="checkbox" name="areas" value="{esc(n)}"><span>{esc(n)}</span></label>'
            for n in ["Davis", "Woodland", "West Sacramento", "Sacramento", "Dixon / Solano", "Not sure yet"]
        )
        return f'''<div class="form-card">
    <h3>Tell me what you’re looking for</h3>
    <p>Share a few details and I’ll follow up with next steps — and homes that actually fit.</p>
    <form {form_attrs("Home search")}>
      <div class="form-grid">
        <fieldset class="field full"><legend>Areas you’re considering</legend><div class="chips">{area_chips}</div></fieldset>
        <div class="field"><label for="buy-budget">Budget</label>
          <select id="buy-budget" name="budget"><option value="">Select…</option><option>Under $500k</option><option>$500k – $750k</option>
          <option>$750k – $1M</option><option>$1M – $1.5M</option><option>$1.5M+</option><option>Not sure yet</option></select></div>
        <div class="field"><label for="buy-timeline">Timeline</label>{TIMELINE.format(p=p)}</div>
        <div class="field"><label for="buy-beds">Bedrooms</label>
          <select id="buy-beds" name="bedrooms"><option value="">Select…</option><option>1+</option><option>2+</option><option>3+</option><option>4+</option><option>5+</option></select></div>
        <div class="field"><label for="buy-financing">Financing</label>
          <select id="buy-financing" name="financing"><option value="">Select…</option><option>Pre-approved</option><option>Not yet pre-approved</option><option>Paying cash</option></select></div>
        {CONTACT_FIELDS.format(p=p)}
        <div class="field full"><label for="buy-notes">Must-haves &amp; nice-to-haves <span class="opt">(optional)</span></label><textarea id="buy-notes" name="notes" placeholder="Yard, home office, near a greenbelt, school priorities, commute…"></textarea></div>
        <div class="full"><button class="btn btn-block" type="submit">Start my search {icon("arrow")}</button>
        <p class="form-note">Your information is only used to respond to you — never shared or sold.</p></div>
      </div>
    </form>
    {form_success("Thanks — let’s find your place")}
  </div>'''

    if kind == "tour":
        p = "tour"
        return f'''<div class="form-card tour-card">
    <h3>Request a private tour</h3>
    <form {form_attrs("Tour request: 1254 Bray Dr, Woodland")}>
      <input type="hidden" name="property" value="1254 Bray Dr, Woodland, CA 95776">
      <div class="form-grid">
        {CONTACT_FIELDS.format(p=p)}
        <div class="field full"><label for="tour-when">Preferred day &amp; time <span class="opt">(optional)</span></label><input id="tour-when" name="preferred_time" placeholder="e.g. Saturday afternoon"></div>
        <div class="field full"><label for="tour-notes">Questions <span class="opt">(optional)</span></label><textarea id="tour-notes" name="notes" rows="3"></textarea></div>
        <div class="full"><button class="btn btn-block" type="submit">Send request {icon("arrow")}</button>
        <p class="form-note">Goes straight to Amy. Never shared or sold.</p></div>
      </div>
    </form>
    {form_success("Thanks! I’ll be in touch to set up your tour")}
  </div>'''

    # general contact
    p = "c"
    intents = "".join(
        f'<label><input type="radio" name="looking_to" value="{v}"{" required" if i == 0 else ""}><span>{l}</span></label>'
        for i, (v, l) in enumerate([("buy", "Buy"), ("sell", "Sell"), ("buy-and-sell", "Buy &amp; sell"), ("explore", "Just exploring")])
    )
    return f'''<div class="form-card">
    <h3>Send a message</h3>
    <form {form_attrs("Website inquiry")}>
      <div class="form-grid">
        <fieldset class="field full"><legend>I’m looking to…</legend><div class="chips">{intents}</div></fieldset>
        {CONTACT_FIELDS.format(p=p)}
        <div class="field full"><label for="c-timeline">Timeline <span class="opt">(optional)</span></label>{TIMELINE.format(p=p)}</div>
        <div class="field full"><label for="c-message">Message</label><textarea id="c-message" name="message" required placeholder="Tell me a bit about what you’re looking for…"></textarea></div>
        <div class="full"><button class="btn btn-block" type="submit">Send message {icon("arrow")}</button>
        <p class="form-note">Your information is only used to respond to you — never shared or sold.</p></div>
      </div>
    </form>
    {form_success("Thanks for reaching out!")}
  </div>'''


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
NAV = [
    ("home", "Home", "/"),
    ("about", "About", "about.html"),
    ("sell", "Sell", "sell.html"),
    ("buy", "Buy", "buy.html"),
    ("properties", "Properties", "properties.html"),
    ("search", "Search Homes", "https://amy-luk.remax.com/"),
    ("neighborhoods", "Local Guide", "neighborhoods.html"),
    ("reviews", "Reviews", "testimonials.html"),
    ("contact", "Contact", "contact.html"),
]


def nav_items():
    return NAV


def ext(h):
    # External menu links (e.g. the RE/MAX home search) open in a new tab
    return ' target="_blank" rel="noopener"' if h.startswith("http") else ""


# Menu items that open a dropdown (and get sub-tabs on their pages)
SUBNAV = {
    "neighborhoods": [
        ("neighborhoods", "Neighborhoods", "neighborhoods.html"),
        ("market-updates", "Market Updates", "market-updates.html"),
        ("articles", "Articles", "articles.html"),
        ("local-eats", "Local Eats", "local-eats.html"),
    ],
}


def guide_tabs(active):
    """Sub-tabs shown at the top of the Local Guide pages."""
    on = ' aria-current="page"'
    tabs = "".join(
        f'<a href="{h}"{on if k == active else ""}>{l}</a>'
        for k, l, h in SUBNAV["neighborhoods"]
    )
    return f'<nav class="lg-tabs" aria-label="Local Guide sections">{tabs}</nav>'


def header(active):
    cur = lambda k: ' aria-current="page"' if k == active else ""

    def desk(k, l, h):
        a = f'<a href="{h}"{cur(k)}{ext(h)}>{l}</a>'
        if k not in SUBNAV:
            return a
        subs = "".join(f'<a href="{sh}">{sl}</a>' for _, sl, sh in SUBNAV[k])
        return f'<div class="nav-dd">{a}<div class="nav-dd-menu">{subs}</div></div>'

    def mob(k, l, h):
        a = f'<a class="m-link" href="{h}"{cur(k)}{ext(h)}>{l}</a>'
        if k not in SUBNAV:
            return a
        subs = "".join(f'<a class="m-sub" href="{sh}">{sl}</a>' for _, sl, sh in SUBNAV[k])
        return a + f'<div class="m-subs">{subs}</div>'

    links = "".join(desk(k, l, h) for k, l, h in nav_items())
    mlinks = "".join(mob(k, l, h) for k, l, h in nav_items())
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="{SITE["brand"]} — home"><img src="assets/logo.webp" alt="{SITE["brand"]}" width="480" height="507"></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="header-cta">
      <a class="header-phone" href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>
      <a class="btn" href="contact.html">Let’s talk</a>
      <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu">
  {mlinks}
  <div class="m-contact">
    <a class="btn" href="tel:{SITE["phone_href"]}">{icon("phone")} Call {SITE["phone"]}</a>
    <a class="btn btn-outline" href="mailto:{SITE["email"]}">{icon("mail")} Email Amy</a>
  </div>
</div>'''


def footer():
    explore = "".join(f'<li><a href="{h}">{l}</a></li>' for k, l, h in nav_items() if k != "home" and not h.startswith("http"))
    area_list = "".join(f"<li>{esc(n)}</li>" for n, _ in AREAS)
    year = date.today().year
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <img class="logo" src="assets/logo.webp" alt="{SITE["brand"]}" width="480" height="507" loading="lazy">        <div class="socials">
          <a href="{SITE["instagram"]}" target="_blank" rel="noopener" aria-label="Instagram">{icon("instagram")}</a>
          <a href="{SITE["tiktok"]}" target="_blank" rel="noopener" aria-label="TikTok">{icon("tiktok")}</a>
          <a href="{SITE["google"]}" target="_blank" rel="noopener" aria-label="Google reviews">{icon("google")}</a>
        </div>
      </div>
      <div><h4>Explore</h4><ul>{explore}<li><a href="sell.html#valuation">Free home valuation</a></li></ul></div>
      <div><h4>Service areas</h4><ul>{area_list}</ul></div>
      <div><h4>Contact</h4><ul>
        <li><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a></li>
        <li><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></li>
        <li style="margin-top:8px">{SITE["street"]}<br>{SITE["city"]}, {SITE["state"]} {SITE["zip"]}</li>
      </ul></div>
    </div>
    <div class="footer-bottom">
      <div class="broker">
        <img src="assets/brokerage.webp" alt="goodhome group, RE/MAX Gold" width="400" height="364" loading="lazy">
        <div>Amy Luk, REALTOR® · CA DRE #{SITE["dre"]}<br>{SITE["brokerage"]} · {SITE["broker_legal"]}, DRE #{SITE["broker_dre"]}</div>
      </div>
      <div class="legal">
        <span class="eho">{icon("eho")} Equal Housing Opportunity</span>
        <span>© {year} {SITE["brand"]}. All rights reserved.</span>
      </div>
    </div>
  </div>
</footer>
<nav class="action-bar" aria-label="Quick contact">
  <a href="tel:{SITE["phone_href"]}">{icon("phone")}Call</a>
  <a href="sms:{SITE["phone_href"]}">{icon("chat")}Text</a>
  <a href="mailto:{SITE["email"]}">{icon("mail")}Email</a>
</nav>'''


def json_ld():
    import json
    data = {
        "@context": "https://schema.org",
        "@type": "RealEstateAgent",
        "name": f'{SITE["name"]} — {SITE["brand"]}',
        "url": SITE["url"],
        "image": f'{SITE["url"]}/assets/amy-kitchen.webp',
        "logo": f'{SITE["url"]}/assets/logo.webp',
        "telephone": SITE["phone_href"],
        "email": SITE["email"],
        "address": {
            "@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["city"],
            "addressRegion": SITE["state"], "postalCode": SITE["zip"], "addressCountry": "US",
        },
        "areaServed": [n for n, _ in AREAS],
        "sameAs": [SITE["instagram"], SITE["tiktok"]],
        "parentOrganization": {"@type": "Organization", "name": SITE["brokerage"]},
        "identifier": f'CA DRE #{SITE["dre"]}',
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def page(meta, body):
    slug = meta["slug"]
    canonical = SITE["url"] + ("/" if slug == "index" else f"/{slug}")
    body_class = meta.get("body_class", "")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(meta["title"])}</title>
<meta name="description" content="{esc(meta["description"])}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#fbf9f6">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE["brand"]}">
<meta property="og:title" content="{esc(meta["title"])}">
<meta property="og:description" content="{esc(meta["description"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE["url"]}/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="assets/favicon.png?v=2">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&family=Prata&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css?v={asset_version()}">
<script>document.documentElement.classList.add("js")</script>
{json_ld() if slug == "index" else ""}
</head>
<body class="{body_class}">
{header(meta.get("nav"))}
<main id="main">
{body}
</main>
{footer()}
<script src="main.js?v={asset_version()}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
TOKEN = re.compile(r"\{\{\s*([a-z_]+)(?::([a-z_-]+))?\s*\}\}")


def render_tokens(text):
    def sub(m):
        key, arg = m.group(1), m.group(2)
        if key == "icon": return icon(arg)
        if key == "reviews": return reviews(arg or "all")
        if key == "slider": return testimonial_slider(None if arg in (None, "all") else arg)
        if key == "areas": return areas()
        if key == "portfolio": return portfolio(arg)
        if key == "sold_count": return str(HOMES_SOLD or len(sold()))
        if key == "form": return form(arg)
        if key == "guidetabs": return guide_tabs(arg)
        if key in SITE: return esc(str(SITE[key]))
        raise KeyError(f"Unknown token {m.group(0)}")
    return TOKEN.sub(sub, text)


def parse(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
    meta = {"slug": path.stem}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, raw[m.end():]


LOCAL_HTML = re.compile(r'href="/?([a-z0-9-]+)\.html(#[^"]*)?"')


def clean_links(html, slugs):
    """Point internal links at /about instead of about.html (GitHub Pages serves both)."""
    def sub(m):
        name, frag = m.group(1), m.group(2) or ""
        if name not in slugs:
            return m.group(0)
        return f'href="{"/" if name == "index" else name}{frag}"'
    return LOCAL_HTML.sub(sub, html)


def main():
    built = []
    slugs = {p.stem for p in SRC.glob("*.html")}
    for path in sorted(SRC.glob("*.html")):
        meta, body = parse(path)
        out = OUT / f"{meta['slug']}.html"
        out.write_text(clean_links(page(meta, render_tokens(body)), slugs), encoding="utf-8")
        built.append(meta["slug"])
    pages = [s for s in built if s != "404"]
    urls = "\n".join(
        f"  <url><loc>{SITE['url']}{'/' if s == 'index' else '/' + s}</loc></url>" for s in pages
    )
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    print("Built:", ", ".join(built))


if __name__ == "__main__":
    main()
