"""Modelar en FreeCAD los tres refuerzos del recorte de la hoja 3."""
from pathlib import Path
import sys
from xml.etree import ElementTree

import FreeCAD as App
import Part

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from trazados import contorno


def generar(salida):
    doc = App.newDocument("RefuerzosHybrid")
    referencias = ElementTree.parse(HERE / "refuerzos.svg")
    huecos = {"RefuerzoI": 16, "RefuerzoD": 17, "SoporteTren": 1}
    for group in referencias.findall("{*}g"):
        nombre = group.get("id")
        # Conservar la disposición del plano: piezas sueltas, no instaladas.
        wires = [contorno(p, lambda x, y: App.Vector(x, -y, 0))
                 for p in group.findall("{*}path")]
        cara = Part.makeFace(wires, "Part::FaceMakerBullseye")
        assert len(cara.Faces) == 1 and len(cara.Wires) == 1 + huecos[nombre]
        perfil = doc.addObject("Part::Feature", f"Perfil{nombre}")
        perfil.Shape = cara
        pieza = doc.addObject("Part::Extrusion", nombre)
        pieza.Label = f"{nombre} · contrachapado ligero"
        pieza.Base = perfil
        pieza.Dir = App.Vector(0, 0, 1)
        pieza.LengthFwd = 3
        pieza.Solid = True
        perfil.Visibility = False
    doc.recompute()
    doc.saveAs(str(salida))
    App.closeDocument(doc.Name)
    prueba = App.openDocument(str(salida))
    for nombre in huecos:
        pieza = prueba.getObject(nombre).Shape
        assert len(pieza.Solids) == 1 and pieza.isValid()
        assert abs(pieza.BoundBox.ZLength - 3) < 1e-5
    App.closeDocument(prueba.Name)


if __name__ == "__main__":
    generar(Path(sys.argv[1]).resolve())
