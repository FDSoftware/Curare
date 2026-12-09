"""Alzado y vista inferior de las juntas de proa a partir del avión guardado."""
from pathlib import Path
import sys

import FreeCAD as App
import Part
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tren"))
from vista_caja import renderizar


def generar(doc, destino):
    # El recuadro incluye toda la anchura del fuselaje. Recortar únicamente
    # para la vista evita que la envergadura o la cola reduzcan el detalle.
    ventana = Part.makeBox(295, 90, 185, App.Vector(-245, -45, -35))
    partes = []
    grupos = (doc.FuselajeEmpenaje, doc.TrenAbajo, doc.SemialaD, doc.SemialaI)
    for grupo in grupos:
        for obj in grupo.Group:
            if not obj.isDerivedFrom("Part::Feature"):
                continue
            s = obj.Shape
            if not s.BoundBox.intersect(ventana.BoundBox):
                continue
            if not ventana.BoundBox.isInside(s.BoundBox):
                s = s.common(ventana)
                if not s.Solids:
                    continue
            color = (208, 175, 129)
            if obj.Name.startswith(("NBD1", "NBD3")):
                color = (225, 151, 81)
            elif obj.Name.startswith("CarrilNariz"):
                color = (104, 167, 180)
            elif obj.Name == "Cabina":
                color = (148, 193, 210)
            elif grupo == doc.TrenAbajo or obj.Name.startswith(("TuercaClip", "TornilloNariz")):
                color = (99, 111, 122)
            partes.append((obj.Name, s, color))
    imagen = Image.new("RGB", (1320, 1130), "white")
    rotulo = ImageDraw.Draw(imagen)
    fuente = ImageFont.truetype("DejaVuSans.ttf", 21)
    for y, direccion, alto, titulo in (
            (0, (0, 1, 0), 672, "Alzado · proa a la izquierda"),
            (715, (0, 0, -1), 365, "Desde abajo · cuñas en naranja, soportes del tren en azul")):
        rotulo.text((24, y+4), titulo, font=fuente, fill="#293c46")
        imagen.paste(renderizar(partes, direccion, 1320, alto), (0, y+36))
    imagen.save(destino)


if __name__ == "__main__":
    doc = App.openDocument(str(HERE / "Curare_40.FCStd"))
    try:
        generar(doc, HERE / "juntas_proa.png")
    finally:
        App.closeDocument(doc.Name)
