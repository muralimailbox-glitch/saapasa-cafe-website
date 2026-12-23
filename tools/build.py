#!/usr/bin/env python3
"""Rebuilds every SEO-critical part of saapasacafe.com from one source of truth.

    python3 tools/build.py

Edit BUSINESS (below) for phone / hours / address and tools/menu.json for dishes and
prices, run the script, commit. It fills the <!-- build:x --> blocks in index.html and
regenerates sitemap.xml and llms.txt, so the
name, address, phone, hours and prices can never disagree.
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "tools/menu.json").read_text(encoding="utf-8"))
MENU = DATA["menu"]
SITE = "https://saapasacafe.com"
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5.5)).date().isoformat()  # IST
PLACE_ID = "ChIJQ8k0NP0NrjsRc6tYjvPmnM0"

BUSINESS = dict(
    name="Saapasa Cafe",
    brand="Saapasá Café",
    kannada="ಸಾಪಾಸಾ ಕೆಫೆ",
    phone_e164="+919059452777",
    phone="+91 90594 52777",
    whatsapp="https://wa.me/919059452777",
    street="Ground Floor, SLN Complex, Vijayanagar Main Rd, opposite NVT Life Square",
    area="Nagondanahalli, Whitefield",
    city="Bengaluru", state="Karnataka", pin="560066",
    opens="08:00", closes="22:30", hours_text="8:00 AM – 10:30 PM",
    lat=12.9749715, lng=77.7649484,
    map="https://maps.app.goo.gl/MykhM6MiEktZDTkL8",
    directions=f"https://www.google.com/maps/dir/?api=1&destination=Saapasa+Cafe+Whitefield&destination_place_id={PLACE_ID}",
    review=f"https://search.google.com/local/writereview?placeid={PLACE_ID}",
    instagram="https://www.instagram.com/saapasa_cafe/",
    zomato="https://www.zomato.com/bangalore/saapasa-cafe-vijay-nagar-bangalore",
    swiggy="https://www.swiggy.com/city/bangalore/saapasa-cafe-whitefield-rest1472873",
    district="https://www.district.in/dining/bangalore/saapasa-cafe-vijay-nagar-bangalore",
)
B = BUSINESS
ADDRESS = f'{B["street"]}, {B["area"]}, {B["city"]}, {B["state"]} {B["pin"]}'
e = lambda s: html.escape(str(s), quote=True)
cat = {c["tab"]: c for c in MENU}
price = {i[0]: i[1] for c in MENU for g in c["groups"] for i in g["items"]}
lo, hi = min(price.values()), max(price.values())


# ---------------------------------------------------------------- structured data
def ld(obj):
    return ('<script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>")


def restaurant():
    return {
        "@type": ["CafeOrCoffeeShop", "Restaurant"],
        "@id": f"{SITE}/#restaurant",
        "name": B["name"],
        "alternateName": [B["brand"], B["kannada"], "Saapasa Cafe Whitefield"],
        "slogan": "Where every flavour hits the right note",
        "description": "Vegetarian café in Whitefield, Bengaluru, opposite NVT Life Square: specialty coffee, "
                       "English breakfast, hand-tossed pizza, in-house focaccia, pasta, Andhra rice bowls and desserts.",
        "url": f"{SITE}/",
        "logo": f"{SITE}/assets/icons/icon-512.png",
        "image": [f"{SITE}/assets/social/saapasa-cafe-whitefield-{r}.jpg" for r in ("16x9", "4x3", "1x1")],
        "telephone": B["phone_e164"],
        "priceRange": f"₹{lo}–₹{hi}",
        "currenciesAccepted": "INR",
        "servesCuisine": ["Cafe", "Vegetarian", "Italian", "Andhra", "Continental", "Coffee", "Desserts"],
        "address": {"@type": "PostalAddress", "streetAddress": f'{B["street"]}, {B["area"]}',
                    "addressLocality": B["city"], "addressRegion": B["state"],
                    "postalCode": B["pin"], "addressCountry": "IN"},
        "geo": {"@type": "GeoCoordinates", "latitude": B["lat"], "longitude": B["lng"]},
        "hasMap": B["map"],
        "areaServed": ["Whitefield", "Nagondanahalli"],
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": B["opens"], "closes": B["closes"]}],
        "contactPoint": {"@type": "ContactPoint", "contactType": "customer service",
                         "telephone": B["phone_e164"], "url": B["whatsapp"], "areaServed": "IN"},
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                           for n in ("Dine-in", "Takeaway", "Delivery", "Free street parking", "Books and board games")],
        "menu": f"{SITE}/#menu",
        "hasMenu": menu_schema(),
        "sameAs": [B["instagram"], B["zomato"], B["swiggy"], B["district"], B["map"]],
    }


def menu_item(i):
    d = {"@type": "MenuItem", "name": i[0]}
    if len(i) > 2:
        d["description"] = i[2]
    d["offers"] = {"@type": "Offer", "price": str(i[1]), "priceCurrency": "INR"}
    d["suitableForDiet"] = "https://schema.org/VegetarianDiet"
    return d


def menu_schema():
    return {"@type": "Menu", "@id": f"{SITE}/#menu", "name": "Saapasa Cafe menu", "url": f"{SITE}/#menu",
            "inLanguage": "en-IN",
            "hasMenuSection": [{"@type": "MenuSection", "name": c["tab"],
                                "hasMenuSection": [{"@type": "MenuSection", "name": g["g"],
                                                    "hasMenuItem": [menu_item(i) for i in g["items"]]}
                                                   for g in c["groups"]]} for c in MENU]}


def webpage(url, title, desc, img):
    return {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": title, "description": desc,
            "inLanguage": "en-IN", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#restaurant"},
            "primaryImageOfPage": f"{SITE}/assets/social/{img}", "dateModified": TODAY}


# ---------------------------------------------------------------- shared head
def head(url, title, desc, img, img_alt, graph, base=""):
    return f"""<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="author" content="{B['name']}">
<meta name="theme-color" content="#16241a">
<meta name="geo.region" content="IN-KA">
<meta name="geo.placename" content="Whitefield, Bengaluru">
<meta name="geo.position" content="{B['lat']};{B['lng']}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/assets/icons/icon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icons/icon-192.png">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{B['name']}">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/social/{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/jost-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/fonts.css">
{ld({"@context": "https://schema.org", "@graph": graph})}"""


# ---------------------------------------------------------------- html fragments (same markup the page used to build in JS)
def img_size(path):
    from PIL import Image
    with Image.open(ROOT / path) as im:
        return im.size


def img(path, alt, cls="", lazy=True, root=""):
    w, h = img_size(path)
    c = f' class="{cls}"' if cls else ""
    l = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img{c} src="{root}{path}" alt="{e(alt)}" width="{w}" height="{h}"{l}>'


def item_html(i):
    ds = f'<span class="ds">{e(i[2])}</span>' if len(i) > 2 else ""
    return (f'<div class="item"><div><span class="nm">{e(i[0])}</span>{ds}</div>'
            f'<span class="dots"></span><span class="pr">₹{i[1]}</span></div>')


def groups_html(c, tag="div"):
    out = "".join(f'<{tag} class="group">{e(g["g"])}</{tag}>' + "".join(item_html(i) for i in g["items"]) for g in c["groups"])
    return out + (f'<div class="fine">{e(c["fine"])}</div>' if c.get("fine") else "")


ART_ALT = {
    "Coffee": "Latte with heart latte art at Saapasa Cafe, Whitefield",
    "Frappes & Shakes": "Lotus Biscoff dessert at Saapasa Cafe, Whitefield",
    "Breakfast": "Vegetarian English breakfast platter at Saapasa Cafe, Whitefield",
    "Smoothies & Juices": "Smoothie bowl at Saapasa Cafe, Whitefield",
    "Sandwiches & Short Eats": "BBQ paneer focaccia sandwich with fries at Saapasa Cafe, Whitefield",
    "Pasta": "Alfredo penne pasta at Saapasa Cafe, Whitefield",
    "Pizza": "Hand-tossed farmhouse pizza at Saapasa Cafe, Whitefield",
    "Rice Bowls": "Paneer Mexican rice bowl at Saapasa Cafe, Whitefield",
    "Mocktails": "Mocktail with lemon and mint at Saapasa Cafe, Whitefield",
    "Desserts": "Chocolate brownie at Saapasa Cafe, Whitefield",
}
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def home_tabs():
    return "\n    ".join(
        f'<button class="tab" role="tab" id="tab-{slug(c["tab"])}" aria-controls="panel-{slug(c["tab"])}" '
        f'aria-selected="{"true" if n == 0 else "false"}">{e(c["tab"])}</button>' for n, c in enumerate(MENU))


def home_panels():
    out = []
    for n, c in enumerate(MENU):
        s, photo = slug(c["tab"]), "/panels/" in c["art"]
        pic = img(c["art"], ART_ALT[c["tab"]], "" if photo else "cut")
        art = pic if photo else f'<div class="stage">{pic}</div>'
        out.append(f'''<div class="menu-panel{" on" if n == 0 else ""}" id="panel-{s}" role="tabpanel" aria-labelledby="tab-{s}">
      <div class="panel-art{" photo" if photo else ""}">{art}<div class="cap">{e(c["cap"])}</div></div>
      <div class="items">{groups_html(c, "h3")}</div>
    </div>''')
    return "\n    ".join(out)


def home_signatures():
    s = DATA["signatures"]
    return "\n    ".join(f'''<div class="sig-row{" rev" if i % 2 else ""}" data-i="{i}">
      <div class="dish-wrap">{img(d["img"], f'{d["name"]} at Saapasa Cafe, Whitefield')}</div>
      <div class="sig-info">
        <div class="idx">№ {i+1:02d} / {len(s):02d}</div>
        <h3>{e(d["name"])}</h3>
        <div class="rule"></div>
        <p>{e(d["desc"])}</p>
        <div class="price">{d["price"]}</div>
      </div>
    </div>''' for i, d in enumerate(s))


EB = price["English Breakfast"]
Q_WHERE = ("Where is Saapasa Cafe in Whitefield?",
           f"We are on the ground floor of SLN Complex on Vijayanagar Main Road, Nagondanahalli, directly opposite NVT Life Square in Whitefield, Bengaluru {B['pin']}. "
           f'<a href="{B["directions"]}" target="_blank" rel="noopener">Get directions on Google Maps</a>.')
Q_HOURS = ("What time does Saapasa Cafe open and close?", f"We are open every day from {B['hours_text'].replace(' – ', ' to ')}.")
Q_VEG = ("Is Saapasa Cafe pure veg?",
         "Our menu is fully vegetarian, and our storefront carries the green vegetarian mark. If you have an allergy or avoid a particular ingredient, please ask us before ordering.")
Q_CONTACT = ("What is the Saapasa Cafe contact number?",
             f'Call <a href="tel:{B["phone_e164"]}">{B["phone"]}</a> or message the same number on <a href="{B["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a>.')
Q_ORDER = ("Can I order takeaway or delivery?",
           f'Yes. Call us for takeaway, or order delivery on <a href="{B["zomato"]}" target="_blank" rel="noopener">Zomato</a> or <a href="{B["swiggy"]}" target="_blank" rel="noopener">Swiggy</a>. Prices on delivery apps can differ from our café menu.')
Q_PARK = ("Is there parking near the café?", "Yes, there is free street parking near the café.")
HOME_FAQ = [Q_WHERE, Q_HOURS, Q_VEG,
            ("Do you serve English breakfast?",
             f'Yes. Our vegetarian English Breakfast is ₹{EB}, and we also make whole-wheat pancakes, French toast, avocado toast and hummus toast.'),
            Q_CONTACT, Q_ORDER, Q_PARK]


# ---------------------------------------------------------------- index.html, sitemap, llms.txt
def build_home():
    title = "Saapasa Cafe Whitefield | Vegetarian Café, Pizza & Breakfast"
    desc = "Vegetarian café in Whitefield, Bengaluru, opposite NVT Life Square. Coffee, English breakfast, pizza, pasta and rice bowls. Open daily 8 AM–10:30 PM."
    graph = [{"@type": "WebSite", "@id": f"{SITE}/#website", "name": B["name"], "alternateName": B["brand"],
              "url": f"{SITE}/", "inLanguage": "en-IN", "publisher": {"@id": f"{SITE}/#restaurant"}},
             webpage(f"{SITE}/", title, desc, "saapasa-cafe-whitefield-og.jpg"), restaurant()]
    blocks = {"head": head(f"{SITE}/", title, desc, "saapasa-cafe-whitefield-og.jpg", "Saapasa Cafe storefront in Whitefield at night", graph),
              "signatures": home_signatures(), "tabs": home_tabs(), "panels": home_panels(),
              "hours": f'<span>Open daily · {B["hours_text"]}</span>',
              "phone": f'<span><a href="tel:{B["phone_e164"]}">{B["phone"]}</a></span>',
              "address": f'<span>{B["street"].replace(", opposite", ",<br>opposite")}, Whitefield, {B["city"]} {B["pin"]}</span>'}
    f = ROOT / "index.html"
    s = f.read_text(encoding="utf-8")
    for k, v in blocks.items():
        s, n = re.subn(rf"(<!-- build:{k} -->).*?(<!-- /build:{k} -->)", lambda m: f"{m[1]}\n{v}\n{m[2]}", s, flags=re.S)
        assert n == 1, k
    s = re.sub(r"https://wa\.me/\d+", B["whatsapp"], s)
    f.write_text(s, encoding="utf-8")


def build_sitemap():
    pages = [("", ["saapasa-cafe-whitefield-og.jpg", "saapasa-cafe-whitefield-1x1.jpg", "saapasa-cafe-whitefield-4x3.jpg"])]
    body = "\n".join(f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{TODAY}</lastmod>\n" + "".join(
        f"    <image:image><image:loc>{SITE}/assets/social/{i}</image:loc></image:image>\n" for i in im) + "  </url>" for p, im in pages)
    (ROOT / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{body}
</urlset>
''', encoding="utf-8")


def build_llms():
    text = lambda a: re.sub("<[^>]+>", "", a)
    faq = "\n".join(f"- **{q}** {text(a)}" for q, a in HOME_FAQ)
    menu = "\n\n".join(f"### {c['tab']}\n" + "\n".join(
        f"- {i[0]}: ₹{i[1]}" + (f" ({i[2]})" if len(i) > 2 else "") for g in c["groups"] for i in g["items"]) for c in MENU)
    (ROOT / "llms.txt").write_text(f'''# {B["name"]} ({B["brand"]}, {B["kannada"]})

> Vegetarian café in Whitefield, Bengaluru, opposite NVT Life Square. "Where every flavour hits the right note."

## Key facts
- Address: {ADDRESS}, India
- Phone / WhatsApp: {B["phone"]}
- Hours: open daily, {B["hours_text"]}
- Diet: fully vegetarian menu
- Rating: 4.7★ on Google
- Services: dine-in, takeaway, delivery (Zomato, Swiggy)
- Parking: free street parking
- Map: {B["map"]}
- Instagram: {B["instagram"]}
- Coordinates: {B["lat"]}, {B["lng"]}

## Pages
- [Home]({SITE}/): the café, signature dishes, full menu with prices, photos and visit details

## Common questions
{faq}

## The space
Backlit arches, dried wheat and cane furniture, a book corner and board games. Good for breakfast, slow coffee and small groups.

## Menu (café prices)

{menu}
''', encoding="utf-8")


if __name__ == "__main__":
    build_home(); build_sitemap(); build_llms()
    print("built", TODAY)
