"""Zet de ingevulde productlijst (CSV uit Excel) om naar assets/products.js.

Gebruik:  python tools/import_assortiment.py pad/naar/assortiment-lijst.csv

Kolommen: categorie;naam;omschrijving;prijs;foto
- prijs is de consumentenprijs, bijvoorbeeld 1.299,50. Leeg = "Prijs op aanvraag".
- foto is de bestandsnaam van een foto die naast het CSV-bestand (of in de map fotos/) staat. Leeg mag.
Bij een fout wordt er niets aangepast.
"""
import csv
import io
import json
import pathlib
import re
import sys

from PIL import Image, ImageOps

if len(sys.argv) != 2:
    sys.exit(__doc__)
source = pathlib.Path(sys.argv[1]).resolve()
root = pathlib.Path(__file__).resolve().parent.parent

raw = source.read_bytes()
try:
    text = raw.decode("utf-8-sig")
except UnicodeDecodeError:
    text = raw.decode("cp1252")  # gewone "CSV" uit Nederlandse Excel
delimiter = ";" if text.splitlines()[0].count(";") >= text.splitlines()[0].count(",") else ","
rows = list(csv.DictReader(io.StringIO(text), delimiter=delimiter))


def parse_price(value, line):
    value = value.replace("€", "").replace(" ", "").replace(",-", "")
    if not value:
        return None
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?|\d+(,\d{1,2})?", value):
        return float(value.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+\.\d{1,2}", value):
        return float(value)
    sys.exit(f"Regel {line}: prijs niet begrepen: {value!r}")


products, photos = [], []
for line, row in enumerate(rows, start=2):
    row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if k}
    if not any(row.values()):
        continue
    if not row.get("categorie") or not row.get("naam"):
        sys.exit(f"Regel {line}: categorie en naam zijn verplicht.")
    item = {
        "id": f"p{len(products) + 1}",
        "category": row["categorie"],
        "name": row["naam"],
        "text": row.get("omschrijving", ""),
        "price": parse_price(row.get("prijs", ""), line),
        "image": "",
    }
    if row.get("foto"):
        name = pathlib.Path(row["foto"]).name
        found = next((p for p in (source.parent / name, source.parent / "fotos" / name) if p.is_file()), None)
        if not found:
            sys.exit(f"Regel {line}: foto niet gevonden: {name}")
        slug = re.sub(r"[^a-z0-9]+", "-", row["naam"].lower()).strip("-") or "product"
        item["image"] = f"photo/assortiment/{item['id']}-{slug}.webp"
        photos.append((found, root / item["image"]))
    products.append(item)

if not products:
    sys.exit("Geen producten gevonden in het bestand. Er is niets aangepast.")

for found, target in photos:
    target.parent.mkdir(parents=True, exist_ok=True)
    image = ImageOps.exif_transpose(Image.open(found)).convert("RGB")
    image.thumbnail((1200, 1200))
    image.save(target, "WEBP", quality=82)

(root / "assets" / "products.js").write_text(
    "// Gemaakt met tools/import_assortiment.py. Pas de CSV aan en draai het script opnieuw.\n"
    "window.PRODUCTS = " + json.dumps(products, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")

page = root / "assortiment.html"
html = page.read_text(encoding="utf-8")
html = re.sub(r"products\.js\?v=(\d+)", lambda m: f"products.js?v={int(m.group(1)) + 1}", html)
page.write_text(html, encoding="utf-8")
print(f"{len(products)} producten en {len(photos)} foto's verwerkt.")
