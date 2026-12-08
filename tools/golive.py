"""Bouwt de livegang-versie voor Netlify.

Gebruik:
    python tools/golive.py --domain https://www.voorbeeld.nl --kvk 12345678 [--btw NL...B01] [--adres "Straat 1, 5141 AA Waalwijk"]

De korte versie wordt de website: kort.html is de startpagina, met daarnaast over-ons.html en vragen.html.
(De lange versie, index.html in de bronmap, gaat niet mee.)

De map met de bronbestanden blijft een niet-vindbare voorvertoning. Het resultaat staat in dist/ en dist.zip:
- vindbaar voor zoekmachines (noindex verwijderd, canonical, sitemap en robots.txt)
- formulieren worden verstuurd via Netlify Forms
- bedrijfsgegevens in de voettekst en het privacybeleid
"""
import argparse
import json
import pathlib
import re
import shutil
import sys
import zipfile

ap = argparse.ArgumentParser()
ap.add_argument("--domain", required=True, help="volledige https-URL van de site")
ap.add_argument("--kvk", required=True, help="KvK-nummer (8 cijfers)")
ap.add_argument("--btw", default="")
ap.add_argument("--adres", default="")
args = ap.parse_args()

domain = args.domain.rstrip("/")
if not re.fullmatch(r"https://[a-z0-9.-]+\.[a-z]{2,}", domain):
    sys.exit("--domain moet er zo uitzien: https://www.voorbeeld.nl")
if not re.fullmatch(r"\d{8}", args.kvk):
    sys.exit("--kvk moet uit 8 cijfers bestaan")

root = pathlib.Path(__file__).resolve().parent.parent
dist = root / "dist"
if dist.exists():
    shutil.rmtree(dist)
dist.mkdir()
for name in ["assortiment.html", "privacy.html", "404.html", "aspb-logo.jpg", "flame.png", "logo.png", "favicon.ico"]:
    shutil.copy2(root / name, dist / name)
for name in ["assets", "photo", "fonts"]:
    shutil.copytree(root / name, dist / name)

# Korte versie als website; bestandsnamen zonder "kort".
names = {"kort.html": "index.html", "kort-over-ons.html": "over-ons.html", "kort-vragen.html": "vragen.html"}
for src, dst in names.items():
    page = (root / src).read_text(encoding="utf-8")
    if "kort.js?v=" not in page:
        sys.exit(f"{src} is niet bijgewerkt: draai eerst python tools/make_kort.py")
    page = re.sub(r"kort\.js\?v=\d+", "kort.js?v=live", page)
    (dist / dst).write_text(page, encoding="utf-8")
js = (dist / "assets" / "kort.js").read_text(encoding="utf-8")
for old, new in [('"kort.html"', '"./"'), ("kort.html#", "./#"), ("kort-over-ons.html", "over-ons.html"), ("kort-vragen.html", "vragen.html")]:
    if old not in js:
        sys.exit(f"{old} niet gevonden in kort.js")
    js = js.replace(old, new)
(dist / "assets" / "kort.js").write_text(js, encoding="utf-8")

pages = {"index.html": "/", "over-ons.html": "/over-ons.html", "vragen.html": "/vragen.html", "assortiment.html": "/assortiment.html", "privacy.html": "/privacy.html"}
for name, url in pages.items():
    page = (dist / name).read_text(encoding="utf-8")
    extra = f'<link rel="canonical" href="{domain}{url}" />'
    if name == "index.html":
        extra += f'\n    <meta property="og:url" content="{domain}/" />'
    page = page.replace("https://schoorsteenserviceglobal.netlify.app/assets/share.jpg", f"{domain}/assets/share.jpg")
    page, n = re.subn(r'<meta name="robots" content="noindex, nofollow" />', lambda m: extra, page)
    if n != 1:
        sys.exit(f"noindex-regel niet gevonden in {name}")
    (dist / name).write_text(page, encoding="utf-8")

config = {"forms": "netlify", "kvk": args.kvk, "btw": args.btw, "adres": args.adres}
(dist / "assets" / "config.js").write_text("window.SSG = " + json.dumps(config, ensure_ascii=False) + ";\n", encoding="utf-8")
(dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {domain}/sitemap.xml\n", encoding="utf-8")
(dist / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{domain}{u}</loc></url>\n" for u in pages.values())
    + "</urlset>\n", encoding="utf-8")

# Oude adressen van de vorige Shopify-site doorsturen, zodat bestaande links blijven werken.
redirects = {
    "/pages/contact": "/#contact",
    "/pages/over-ons-1": "/over-ons.html",
    "/pages/duurzaamheid": "/over-ons.html#duurzaam",
    "/pages/tarieven": "/#tarieven",
    "/policies/privacy-policy": "/privacy.html",
    "/collections/*": "/assortiment.html",
    "/cart": "/assortiment.html",
    "/webshop.html": "/assortiment.html",
    "/blogs/*": "/",
    "/kort": "/",
    "/kort.html": "/",
    "/kort-over-ons.html": "/over-ons.html",
    "/kort-vragen.html": "/vragen.html",
}
(dist / "_redirects").write_text("".join(f"{old}  {new}  301\n" for old, new in redirects.items()), encoding="utf-8")

archive = root / "dist.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(dist.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(dist).as_posix())
print(f"Klaar: {archive} ({archive.stat().st_size / 1e6:.1f} MB)")
print("Na het uploaden: zet in Netlify 'Form detection' aan, deploy opnieuw, voeg een e-mailmelding toe en stuur per formulier een testaanvraag.")
