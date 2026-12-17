"""Comparar las cuatro pieles guardadas a la misma deflexión absoluta."""
import argparse
from pathlib import Path

import FreeCAD as App
import MeshPart

HERE = Path(__file__).resolve().parent


def medir(ruta):
    doc = App.openDocument(str(ruta.resolve()), True)
    try:
        resultado = {}
        for mano in "DI":
            for cara in ("Superior", "Inferior"):
                nombre = f"Piel{cara}{mano}"
                forma = doc.getObject(nombre).Shape
                if len(forma.Solids) != 1 or not forma.isValid():
                    raise ValueError(f"Piel no válida: {nombre}")
                malla = MeshPart.meshFromShape(Shape=forma, LinearDeflection=.05,
                                               AngularDeflection=.5, Relative=False)
                resultado[nombre] = len(forma.Faces), malla.CountFacets
        return resultado
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anterior", type=Path, default=HERE.parent/"40_size/freecad/Curare_40.FCStd")
    parser.add_argument("--ala", type=Path, default=HERE/"modelo/Ala.FCStd")
    args = parser.parse_args()
    anterior, actual = medir(args.anterior), medir(args.ala)
    for nombre, (caras, triangulos) in actual.items():
        caras0, triangulos0 = anterior[nombre]
        print(f"{nombre}: {caras0} → {caras} caras, {triangulos0} → {triangulos} triángulos")
        if caras >= caras0 or triangulos >= triangulos0:
            raise ValueError(f"No se simplificó {nombre} a 0,05 mm / 0,5 rad")
