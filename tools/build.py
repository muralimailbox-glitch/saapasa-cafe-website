#!/usr/bin/env python3
"""Rebuilds every SEO-critical part of saapasacafe.com from one source of truth.

    python3 tools/build.py

Edit BUSINESS (below) for phone / hours / address and tools/menu.json for dishes and
prices, run the script, commit. It fills the <!-- build:x --> blocks in index.html and
regenerates /menu/, /breakfast/, /andhra-rice-bowls/, sitemap.xml and llms.txt, so the
name, address, phone, hours and prices can never disagree between pages.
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
        "menu": f"{SITE}/menu/",
        "hasMenu": {"@id": f"{SITE}/menu/#menu"},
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
    return {"@type": "Menu", "@id": f"{SITE}/menu/#menu", "name": "Saapasa Cafe menu", "url": f"{SITE}/menu/",
            "inLanguage": "en-IN",
            "hasMenuSection": [{"@type": "MenuSection", "name": c["tab"],
                                "hasMenuSection": [{"@type": "MenuSection", "name": g["g"],
                                                    "hasMenuItem": [menu_item(i) for i in g["items"]]}
                                                   for g in c["groups"]]} for c in MENU]}


def faq_schema(url, faqs):
    return {"@type": "FAQPage", "@id": f"{url}#faq",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]}


def crumbs(name, url):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Saapasa Cafe", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": url}]}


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


# ---------------------------------------------------------------- html fragments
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


def faq_html(faqs):
    return "\n".join(f'<details{" open" if n == 0 else ""}><summary>{e(q)}</summary><p>{a}</p></details>' for n, (q, a) in enumerate(faqs))


EB = price["English Breakfast"]
Q_WHERE = ("Where is Saapasa Cafe in Whitefield?",
           f"We are on the ground floor of SLN Complex on Vijayanagar Main Road, Nagondanahalli, directly opposite NVT Life Square in Whitefield, Bengaluru {B['pin']}. "
           f'<a href="{B["directions"]}" target="_blank" rel="noopener">Get directions on Google Maps</a>.')
Q_HOURS = ("What time does Saapasa Cafe open and close?", f"We are open every day from {B['hours_text']}.")
Q_VEG = ("Is Saapasa Cafe pure veg?",
         "Our menu is fully vegetarian, and our storefront carries the green vegetarian mark. If you have an allergy or avoid a particular ingredient, please ask us before ordering.")
Q_CONTACT = ("What is the Saapasa Cafe contact number?",
             f'Call <a href="tel:{B["phone_e164"]}">{B["phone"]}</a> or message the same number on <a href="{B["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a>.')
Q_ORDER = ("Can I order takeaway or delivery?",
           f'Yes. Call us for takeaway, or order delivery on <a href="{B["zomato"]}" target="_blank" rel="noopener">Zomato</a> or <a href="{B["swiggy"]}" target="_blank" rel="noopener">Swiggy</a>. Prices on delivery apps can differ from our café menu.')
Q_PARK = ("Is there parking near the café?", "Yes, there is free street parking near the café.")
HOME_FAQ = [Q_WHERE, Q_HOURS, Q_VEG,
            ("Do you serve English breakfast?",
             f'Yes. Our vegetarian English Breakfast is ₹{EB}, and we also make whole-wheat pancakes, French toast, avocado toast and hummus toast. <a href="/breakfast/">See the breakfast menu</a>.'),
            Q_CONTACT, Q_ORDER, Q_PARK]


def nap():
    return f'''<address>
    <strong>{B["name"]}</strong> <span lang="kn">{B["kannada"]}</span><br>
    {B["street"]},<br>{B["area"]}, {B["city"]} {B["pin"]}<br>
    <a href="tel:{B["phone_e164"]}">{B["phone"]}</a> · Open daily {B["hours_text"]}
  </address>'''


def footer_links():
    return f'''<div class="flinks">
    <a href="/menu/">Full menu &amp; prices</a><a href="/breakfast/">Breakfast</a><a href="/andhra-rice-bowls/">Andhra rice bowls</a><a href="{B["directions"]}" target="_blank" rel="noopener">Directions</a><a href="{B["review"]}" target="_blank" rel="noopener">Review us on Google</a><a href="{B["zomato"]}" target="_blank" rel="noopener">Zomato</a><a href="{B["swiggy"]}" target="_blank" rel="noopener">Swiggy</a>
  </div>'''


def footer(root=""):
    return f'''{nap()}
  {footer_links()}'''


# ---------------------------------------------------------------- landing pages
def page(path, title, desc, og, og_alt, crumb, h1, intro, hero_img, hero_alt, body, faqs, extra=()):
    url = f"{SITE}/{path}/"
    graph = [webpage(url, title, desc, og), crumbs(crumb, url), restaurant(), faq_schema(url, faqs), *extra]
    nav = "".join(f'<a href="/{p}/"{" aria-current=page" if p == path else ""}>{n}</a>'
                  for p, n in (("menu", "Menu"), ("breakfast", "Breakfast"), ("andhra-rice-bowls", "Rice Bowls")))
    doc = f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head(url, title, desc, og, og_alt, graph)}
<link rel="stylesheet" href="/assets/css/pages.css">
</head>
<body>
<!-- generated by tools/build.py: edit that file or tools/menu.json, not this page -->
<header class="top">
  <a class="brand" href="/">{img("assets/photos/logo-white.png", "", root="/", lazy=False).replace(' fetchpriority="high"', "")}<span>SAAPASÁ</span></a>
  <nav aria-label="Main">{nav}<a class="pill" href="{B["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a></nav>
</header>
<main>
<section class="lead">
  <div>
    <p class="crumb"><a href="/">Saapasá Café</a> <span aria-hidden="true">♪</span> {e(crumb)}</p>
    <h1>{h1}</h1>
    {intro}
    <p class="ctas"><a class="btn solid" href="{B["directions"]}" target="_blank" rel="noopener">Get directions</a><a class="btn" href="tel:{B["phone_e164"]}">Call {B["phone"]}</a></p>
  </div>
  <div class="dish">{img(hero_img, hero_alt, lazy=False, root="/")}</div>
</section>
{body}
<section class="faq"><h2>Good to know</h2>
{faq_html(faqs)}
</section>
</main>
<footer>
  {footer()}
  <p class="credit">Website crafted by <a href="https://www.snapsitebuild.com" target="_blank" rel="noopener">SnapSiteBuild.com</a></p>
</footer>
</body>
</html>
'''
    out = ROOT / path / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(doc, encoding="utf-8")


def build_menu():
    chips = "".join(f'<a href="#{slug(c["tab"])}">{e(c["tab"])}</a>' for c in MENU)
    secs = "\n".join(f'''<section class="cat" id="{slug(c["tab"])}">
  <div class="pic{" photo" if "/panels/" in c["art"] else ""}">{img(c["art"], ART_ALT[c["tab"]], root="/")}</div>
  <div><h2>{e(c["tab"])}</h2>{groups_html(c, "h3")}</div>
</section>''' for c in MENU)
    n = sum(len(g["items"]) for c in MENU for g in c["groups"])
    page("menu", "Saapasa Cafe Menu with Prices | Whitefield, Bengaluru",
         f"Full Saapasa Cafe menu with prices: coffee, English breakfast, focaccia sandwiches, pizza, pasta, rice bowls and desserts. Vegetarian, ₹{lo}–₹{hi}.",
         "menu-og.jpg", "Farmhouse pizza, alfredo penne and a latte from the Saapasa Cafe menu", "Menu",
         "The Saapasá Café menu, with prices",
         f"<p>{n} vegetarian dishes and drinks, from a ₹{lo} cold-pressed juice to our ₹{hi} loaded pizzas. The focaccia is baked in-house and the pizzas are tossed by hand. These are our café prices; delivery apps can differ.</p>",
         "assets/cutouts/farmhouse-pizza.webp", "Hand-tossed farmhouse pizza at Saapasa Cafe, Whitefield",
         f'<nav class="chips" aria-label="Menu sections">{chips}</nav>\n<div class="cats">{secs}</div>',
         [("Is everything on the menu vegetarian?", Q_VEG[1]),
          ("Do you have oat milk?", "Yes, our coffees are also available with oat milk for ₹40 extra."),
          ("Can I get sandwiches on whole-wheat bread?", "Yes. Our focaccia sandwiches are also available in whole wheat for ₹30 extra."),
          Q_ORDER, Q_HOURS], [menu_schema()])


def build_breakfast():
    c = cat["Breakfast"]
    juice = [g for g in cat["Smoothies & Juices"]["groups"]]
    coffee = [g for g in cat["Coffee"]["groups"] if g["g"] in ("Coffee Classics", "Cappuccino")]
    side = dict(groups=juice + coffee)
    body = f'''<section class="plate"><div>
  <h2>What’s on the English Breakfast plate</h2>
  <ul>
    <li><b>Pancakes</b> griddled until golden</li>
    <li><b>Toast</b>, golden and crisp</li>
    <li><b>Golden patty</b>, crisp outside</li>
    <li><b>Mushrooms and veggies</b>, sautéed with herbs</li>
    <li><b>Baked beans</b> in tomato sauce</li>
    <li><b>Grilled tomatoes</b></li>
    <li><b>Jam, butter and syrup</b> on the side</li>
  </ul>
  <p class="big">₹{EB}</p>
</div></section>
<div class="cats two">
<section class="cat plain"><div><h2>The breakfast menu</h2>{groups_html(c, "h3")}</div></section>
<section class="cat plain"><div><h2>Coffee, smoothies and juices</h2>{groups_html(side, "h3")}</div></section>
</div>
<p class="more"><a href="/menu/">See the full menu with prices</a></p>'''
    page("breakfast", f"Veg English Breakfast in Whitefield, ₹{EB} | Saapasa Cafe",
         f"Vegetarian English breakfast for ₹{EB} at Saapasa Cafe, Whitefield, opposite NVT Life Square. Pancakes, toast, baked beans and coffee. Open daily from 8 AM.",
         "english-breakfast-og.jpg", "Vegetarian English breakfast platter at Saapasa Cafe, Whitefield", "Breakfast",
         "Vegetarian English breakfast in Whitefield",
         f"<p>Pancakes, toast, a golden patty, baked beans, sautéed mushrooms and grilled tomatoes on one generous plate, for ₹{EB}. We open at 8 AM every day, opposite NVT Life Square on Vijayanagar Main Road.</p>",
         "assets/cutouts/english-breakfast.webp", "Vegetarian English breakfast platter with pancakes, toast, baked beans, mushrooms and grilled tomatoes",
         body,
         [("How much is the English breakfast at Saapasa Cafe?", f"The English Breakfast is ₹{EB} at the café."),
          ("What time does breakfast start?", "We open at 8:00 AM every day, including weekends."),
          ("Is the English breakfast vegetarian?", "Yes. It has no meat, and like the rest of our menu it is vegetarian. Please tell us about any allergies before you order."),
          Q_WHERE, Q_PARK])


def build_andhra():
    g = [g for g in cat["Rice Bowls"]["groups"] if g["g"].startswith("Chef")][0]
    other = dict(groups=[x for x in cat["Rice Bowls"]["groups"] if x is not g])
    P = {i[0]: i for i in g["items"]}
    rows = [("Saapasá Avakaya Rice Bowl", "saapasa-avakaya", "Avakaya is Andhra’s fiery raw-mango pickle. We toss steamed rice through our homemade avakaya with crunchy podi, then finish the bowl with ghee."),
            ("Andhra Soul Bowl", "andhra-soul-bowl", "Muddha pappu is thick, gently seasoned dal: the plate most Andhra families grew up on. Ours comes with steamed rice and tangy house avakaya."),
            ("Andhra Heritage Bowl", "andhra-heritage-bowl", "Gongura, or sorrel leaves, gives this bowl its sharp, sour edge. We fold it into hot rice until every grain is coated.")]
    body = '<div class="cats">' + "\n".join(
        f'''<section class="cat"><div class="pic">{img(f"assets/cutouts/{f}.webp", f"{n} at Saapasa Cafe, Whitefield", root="/")}</div>
  <div><h2>{e(n)}</h2><p>{t}</p><p class="big">₹{P[n][1]}</p></div></section>''' for n, f, t in rows) + f'''</div>
<div class="cats two"><section class="cat plain"><div><h2>More rice bowls</h2>{groups_html(other, "h3")}</div></section></div>
<p class="more"><a href="/menu/">See the full menu with prices</a></p>'''
    page("andhra-rice-bowls", "Andhra Rice Bowls in Whitefield: Avakaya & Gongura | Saapasa",
         "Avakaya, gongura and muddha pappu rice bowls at Saapasa Cafe, a vegetarian café in Whitefield opposite NVT Life Square. ₹349 each. Open daily 8 AM–10:30 PM.",
         "andhra-rice-bowls-og.jpg", "Andhra avakaya and gongura rice bowls at Saapasa Cafe, Whitefield", "Andhra rice bowls",
         "Andhra rice bowls in Whitefield",
         "<p>Homemade avakaya, tangy gongura and slow, comforting muddha pappu, served in a café that also does good coffee. Three bowls, ₹349 each, all vegetarian.</p>",
         "assets/cutouts/saapasa-avakaya.webp", "Saapasá Avakaya Rice Bowl, a spicy Andhra mango-pickle rice bowl", body,
         [("What is an avakaya rice bowl?", "Steamed rice mixed with avakaya, the spicy raw-mango pickle from Andhra. Ours is finished with crunchy podi and a drizzle of ghee."),
          ("Are the Andhra bowls spicy?", "The Avakaya bowl is the fiery one. The Andhra Soul Bowl is gentler because the pickle is balanced by muddha pappu. Ask us if you would like help choosing."),
          Q_ORDER, Q_WHERE, Q_HOURS])


# ---------------------------------------------------------------- index.html, sitemap, llms.txt
def build_home():
    title = "Saapasa Cafe Whitefield | Vegetarian Café, Pizza & Breakfast"
    desc = "Vegetarian café in Whitefield, Bengaluru, opposite NVT Life Square. Coffee, English breakfast, pizza, pasta and rice bowls. Open daily 8 AM–10:30 PM."
    graph = [{"@type": "WebSite", "@id": f"{SITE}/#website", "name": B["name"], "alternateName": B["brand"],
              "url": f"{SITE}/", "inLanguage": "en-IN", "publisher": {"@id": f"{SITE}/#restaurant"}},
             webpage(f"{SITE}/", title, desc, "saapasa-cafe-whitefield-og.jpg"), restaurant(), faq_schema(f"{SITE}/", HOME_FAQ)]
    blocks = {"head": head(f"{SITE}/", title, desc, "saapasa-cafe-whitefield-og.jpg", "Saapasa Cafe storefront in Whitefield at night", graph),
              "signatures": home_signatures(), "tabs": home_tabs(), "panels": home_panels(),
              "faq": faq_html(HOME_FAQ), "footer": footer(),
              "hours": f'<span>Open daily · {B["hours_text"]}</span>',
              "phone": f'<span><a href="tel:{B["phone_e164"]}">{B["phone"]}</a></span>',
              "address": f'<span>{B["street"].replace(", opposite", ",<br>opposite")},<br>{B["area"]}, {B["city"]} {B["pin"]}</span>'}
    f = ROOT / "index.html"
    s = f.read_text(encoding="utf-8")
    for k, v in blocks.items():
        s, n = re.subn(rf"(<!-- build:{k} -->).*?(<!-- /build:{k} -->)", lambda m: f"{m[1]}\n{v}\n{m[2]}", s, flags=re.S)
        assert n == 1, k
    s = re.sub(r"https://wa\.me/\d+", B["whatsapp"], s)
    f.write_text(s, encoding="utf-8")


def build_sitemap():
    pages = [("", ["saapasa-cafe-whitefield-og.jpg", "saapasa-cafe-whitefield-1x1.jpg", "saapasa-cafe-whitefield-4x3.jpg"]),
             ("menu/", ["menu-og.jpg"]), ("breakfast/", ["english-breakfast-og.jpg"]), ("andhra-rice-bowls/", ["andhra-rice-bowls-og.jpg"])]
    body = "\n".join(f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{TODAY}</lastmod>\n" + "".join(
        f"    <image:image><image:loc>{SITE}/assets/social/{i}</image:loc></image:image>\n" for i in im) + "  </url>" for p, im in pages)
    (ROOT / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{body}
</urlset>
''', encoding="utf-8")


def build_llms():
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
- [Home]({SITE}/): the café, signature dishes, photos and visit details
- [Menu with prices]({SITE}/menu/)
- [Vegetarian English breakfast, ₹{EB}]({SITE}/breakfast/)
- [Andhra rice bowls]({SITE}/andhra-rice-bowls/): avakaya, gongura and muddha pappu

## The space
Backlit arches, dried wheat and cane furniture, a book corner and board games. Good for breakfast, slow coffee and small groups.

## Menu (café prices)

{menu}
''', encoding="utf-8")


if __name__ == "__main__":
    build_menu(); build_breakfast(); build_andhra(); build_home(); build_sitemap(); build_llms()
    print("built", TODAY)
