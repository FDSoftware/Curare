"""Extraer la unión W7 del montaje sin volver a construir la geometría."""
from pathlib import Path
import sys

import FreeCAD as App

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ala import generar, union


def estudiar(origen, salida):
    assert not salida.exists(), salida
    qt = generar.iniciar_gui()
    montaje = App.openDocument(str(origen.resolve()))
    piezas = {}
    for obj in montaje.Objects:
        if obj.TypeId == "Part::Feature":
            forma = obj.Shape.copy()
            forma.Placement = obj.getGlobalPlacement()
            piezas[obj.Name] = forma
    union.verificar(piezas)
    grupos = ("Guias", "Carbono", "Vainas", "Raices", "Retencion", "RefuerzosAla", "Adhesivo")
    nombres = {obj.Name for g in grupos for obj in montaje.getObject(g).Group}
    for mano in "DI":
        nombres.update(f"W{w}{mano}" for w in range(3, 8))
        nombres.update(n+mano for n in ("LargueroSup", "LargueroInf", "PlacaTren", "Rueda",
                                        "Retractil", "Pata", "DS843MG", "DS239HV", "SoporteTeton"))
    nivel = App.Placement(App.Vector(), App.Rotation(App.Vector(0, 1, 0), -1))
    doc = App.newDocument("EstudioW7")
    for n in sorted(nombres):
        forma = piezas[n]
        forma.Placement = nivel*forma.Placement
        obj = doc.addObject("Part::Feature", n)
        obj.Shape = forma
        union.identificar(obj, n)
        vista = montaje.getObject(n).ViewObject
        obj.ViewObject.DisplayMode = "Shaded"
        obj.ViewObject.ShapeColor = vista.ShapeColor
        obj.ViewObject.Transparency = 65 if n.startswith("W") else vista.Transparency
    App.closeDocument(montaje.Name)
    generar.guardar(doc, salida.resolve())


if __name__ == "__main__":
    estudiar(Path(sys.argv[1]), Path(sys.argv[2]))
