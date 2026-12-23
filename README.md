# Saapasá Café — Website

Official website for **Saapasá Café**, Whitefield, Bengaluru — *where every flavour hits the right note.*

Built by [SnapSiteBuild.com](https://www.snapsitebuild.com).

## Structure
- `index.html`: main site. The `<!-- build:x -->` blocks are filled by the generator; edit everything else by hand.
- `menu/`, `breakfast/`, `andhra-rice-bowls/`: generated landing pages. Don't edit them directly.
- `tools/build.py` + `tools/menu.json`: the single source for name, address, phone, hours, dishes, prices, schema, sitemap and llms.txt.
- `design2.html`: alternate "Night Ritual" design, kept out of search with `noindex`.
- `assets/`: photos, dish cutouts, fonts, icons, social images, GSAP.

## Changing a price, dish, phone number or opening hours
1. Edit `tools/menu.json` (dishes, prices) or `BUSINESS` in `tools/build.py` (phone, hours, address).
2. Run `python3 tools/build.py` (needs Python 3 and Pillow).
3. Commit and push to `master`. Netlify deploys automatically.
4. If phone, hours or address changed, update Google Business Profile, Zomato, Swiggy and Justdial to match.

## Notes
- Canonical domain: `https://saapasacafe.com`. `netlify.toml` redirects www and sapasacafe.com to it.
- No `aggregateRating` in the schema on purpose: Google does not allow a business to mark up its own rating or copy ratings from another site.
