"""Aplicar las pruebas de desmontaje del Curare a las cinco bases guardadas."""
import argparse
from pathlib import Path
import sys
from types import SimpleNamespace

import FreeCAD as App

from ensamblar import HERE, MODULOS


def verificar(carpeta, prueba):
    # Los comprobadores de la entrega anterior son independientes del nuevo
    # ensamble. Las formas y los generadores de mecanismos son de esta variante.
    anterior = HERE.parent/"40_size"
    sys.path[:0] = [str(HERE/p) for p in ("ala", "fuselaje", "tren", "mandos")]
    sys.path.extend(str(anterior/p) for p in ("freecad", "fuselaje", "tren"))
    partes = {}
    for _, nombre in MODULOS:
        base = App.openDocument(str(carpeta/(nombre+".FCStd")), True)
        for obj in base.Objects:
            if obj.TypeId == "App::Part" or obj.isDerivedFrom("Part::Feature"):
                if obj.Name in partes:
                    raise ValueError(f"Nombre repetido: {obj.Name}")
                partes[obj.Name] = obj
    avion = SimpleNamespace(getObject=partes.get, **partes)
    if prueba in ("todos", "cabina"):
        from validar import comprobar_extraccion_cabina
        comprobar_extraccion_cabina(avion, avion.FuselajeEmpenaje)
    if prueba in ("todos", "ala"):
        from verificar_montaje import verificar_extraccion
        from verificar_proa import face_contact_area
        asiento = avion.NBD3.Shape
        for mano in "ID":
            piel = partes["PielInferior"+mano].Shape
            apoyo = face_contact_area(asiento, piel)
            cruce = asiento.common(piel).Volume
            print(f"Asiento NBD3–piel {mano}: {apoyo:.2f} mm²; cruce {cruce:.5f} mm³",
                  flush=True)
            if apoyo < 1 or cruce > .001:
                raise ValueError(f"NBD3 no ajusta al intradós {mano}")
        print("Ala completamente separada (°, X mm, Z mm):", verificar_extraccion(avion))
    if prueba in ("todos", "tren"):
        from verificar import medir
        for angulo, pieza, obstaculo, volumen in medir(avion):
            if obstaculo not in ("CajaNariz", "PataNariz", "EjeNariz"):
                raise ValueError((angulo, pieza, obstaculo, volumen))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prueba", choices=("cabina", "ala", "tren", "todos"), default="todos",
                        nargs="?")
    parser.add_argument("--carpeta", type=Path, default=HERE/"modelo")
    args = parser.parse_args()
    verificar(args.carpeta.resolve(), args.prueba)
