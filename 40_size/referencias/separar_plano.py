"""Reproducir los dos recortes sin rasterizar de nuevo. Requiere pypdf."""
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    DecodedStreamObject, DictionaryObject, NameObject, RectangleObject,
)

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "40_size_original/Curare_40_MK_oz6141.pdf"
# Coordenadas sobre una vista de 1850 x 1270 de la hoja, origen arriba-izquierda.
# Las tres viñetas de construcción llegan casi a tocar la planta del fuselaje.
WING = [
    (0, 0), (1220, 0), (1220, 570), (1185, 582), (1175, 613),
    (1136, 613), (1136, 676), (1014, 676), (951, 650),
    (480, 663), (428, 663), (386, 635), (224, 588),
    (209, 615), (140, 617), (100, 625), (0, 624),
]


def split(wing):
    reader = PdfReader(SOURCE)
    page = reader.pages[0]
    w, h = float(page.mediabox.width), float(page.mediabox.height)

    def point(x, y):
        return (x * w / 1850, h * (1 - y / 1270))

    path = []
    if not wing:
        path.append(f"0 0 {w} {h} re")
    for i, (x, y) in enumerate(WING):
        px, py = point(x, y)
        path.append(f"{px:.4f} {py:.4f} {'l' if i else 'm'}")
    path.append("h W* n")
    original = page.get_contents().get_data()
    content = b"q\n" + "\n".join(path).encode() + b"\n" + original + b"\nQ\n"
    # Test independiente de impresión: línea entre trazos de exactamente 100 mm.
    px, py = point(540, 696) if wing else point(150, 340)
    direction = -1 if wing else 1
    length = 100 * 72 / 25.4
    content += (
        f"q {direction} 0 0 {direction} {px} {py} cm 0 G 0.7 w "
        f"0 0 m {length} 0 l 0 -5 m 0 5 l {length} -5 m {length} 5 l S "
        "BT /Escala 10 Tf 8 4 Td (100 mm) Tj ET Q\n"
    ).encode()
    writer = PdfWriter()
    page = writer.add_page(page)
    fonts = page["/Resources"].setdefault(NameObject("/Font"), DictionaryObject())
    fonts[NameObject("/Escala")] = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    stream = DecodedStreamObject()
    stream.set_data(content)
    page.replace_contents(stream)
    if wing:
        page.mediabox = RectangleObject((0, point(0, 716)[1], point(1221, 0)[0], h))
        page.cropbox = page.mediabox
        page.rotate(180)
    writer.add_metadata({"/Title": "Curare 40 - " + ("ala" if wing else "fuselaje y empenaje")})
    with (HERE / ("ala.pdf" if wing else "fuselaje_y_empenaje.pdf")).open("wb") as out:
        writer.write(out)


if __name__ == "__main__":
    for is_wing in (True, False):
        split(is_wing)
