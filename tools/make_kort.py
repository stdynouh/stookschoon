"""Maakt de korte versie van de website: dezelfde pagina, maar elk onderdeel op een eigen pagina.

Gebruik:  python tools/make_kort.py
Startpagina: bovenkant, diensten, dakwerk, haarden, tarieven en contact. Eigen pagina: over ons, vragen.
Schrijft kort*.html en assets/kort.css naast index.html. De lange versie (index.html) blijft ongewijzigd.
De korte pagina's zijn alleen voor vergelijking en worden niet in de livegang-versie opgenomen.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent.parent
base = (root / "index.html").read_text(encoding="utf-8")

# bestand, zichtbare onderdelen (id's; "strip" = het blok onder de bovenkant), titel, omschrijving
PAGES = [
    ("kort.html", ["top", "strip", "diensten", "dakwerk", "haarden", "tarieven", "contact"], "Schoorsteenveger Waalwijk | Schoorsteenservice Global", None),
    ("kort-over-ons.html", ["waarom", "duurzaam"], "Over ons | Schoorsteenservice Global", "Waarom Schoorsteenservice Global, ASPB-gecertificeerd, en hoe wij veilig en duurzaam werken."),
    ("kort-vragen.html", ["vragen"], "Veelgestelde vragen | Schoorsteenservice Global", "Antwoorden op veelgestelde vragen over schoorsteen vegen, inspectie, haarden en kachels."),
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
    page = page.replace('<link rel="stylesheet" href="./assets/extra.css', '<link rel="stylesheet" href="./assets/kort.css?v=2" />\n    <link rel="stylesheet" href="./assets/extra.css', 1)
    page = page.replace('<script type="module"', '<script src="./assets/kort.js?v=4"></script>\n    <script type="module"', 1)
    (root / name).write_text(page, encoding="utf-8")
print(len(PAGES), "pagina's gemaakt")
