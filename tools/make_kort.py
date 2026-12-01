"""Maakt de korte versie van de website: dezelfde pagina, maar elk onderdeel op een eigen pagina.

Gebruik:  python tools/make_kort.py
Schrijft kort*.html en assets/kort.css naast index.html. De lange versie (index.html) blijft ongewijzigd.
De korte pagina's zijn alleen voor vergelijking en worden niet in de livegang-versie opgenomen.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent.parent
base = (root / "index.html").read_text(encoding="utf-8")

# bestand, zichtbare onderdelen (id's; "strip" = het blok onder de bovenkant), titel, omschrijving
PAGES = [
    ("kort.html", ["top", "strip", "diensten"], "Schoorsteenveger Waalwijk | Schoorsteenservice Global", None),
    ("kort-dakwerk.html", ["dakwerk"], "Dakwerk: lood, zink, pannen en bitumen | Schoorsteenservice Global", "Lood- en zinkwerk, pannendaken en bitumen daken in Waalwijk en omgeving."),
    ("kort-haarden.html", ["haarden"], "Haarden en kachels | Schoorsteenservice Global", "Oude open haard vervangen, EcoDesign-houtkachels en aansluiten door een ASPB-gecertificeerd bedrijf."),
    ("kort-over-ons.html", ["waarom", "duurzaam"], "Over ons | Schoorsteenservice Global", "Waarom Schoorsteenservice Global, ASPB-gecertificeerd, en hoe wij veilig en duurzaam werken."),
    ("kort-tarieven.html", ["tarieven"], "Tarieven | Schoorsteenservice Global", "De tarieven voor vegen, inspectie, kappen en meer."),
    ("kort-vragen.html", ["vragen"], "Veelgestelde vragen | Schoorsteenservice Global", "Antwoorden op veelgestelde vragen over schoorsteen vegen, inspectie, haarden en kachels."),
    ("kort-contact.html", ["contact"], "Contact en afspraak | Schoorsteenservice Global", "Plan een afspraak of stel een vraag aan Schoorsteenservice Global in Waalwijk."),
]
ALL = ["top", "strip", "diensten", "dakwerk", "haarden", "waarom", "duurzaam", "tarieven", "vragen", "contact"]

css = ["/* Gemaakt met tools/make_kort.py */"]
for name, show, title, desc in PAGES:
    key = name[:-5]
    hide = "".join(f":not(#{i})" for i in show if i != "strip") + (":not(:nth-child(2))" if "strip" in show else "")
    css.append(f'html[data-k="{key}"] main>section{hide}{{display:none!important}}')
(root / "assets" / "kort.css").write_text("\n".join(css) + "\n", encoding="utf-8")

for name, show, title, desc in PAGES:
    key = name[:-5]
    page = base.replace("<html lang=\"nl\">", f'<html lang="nl" data-k="{key}">', 1)
    page = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", page, count=1)
    if desc:
        page = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), page, count=1)
    page = page.replace('<link rel="stylesheet" href="./assets/extra.css', '<link rel="stylesheet" href="./assets/kort.css?v=1" />\n    <link rel="stylesheet" href="./assets/extra.css', 1)
    page = page.replace('<script type="module"', '<script src="./assets/kort.js?v=3"></script>\n    <script type="module"', 1)
    (root / name).write_text(page, encoding="utf-8")
print(len(PAGES), "pagina's gemaakt")
