"""Verifica las dos cuadernas existentes en el FCStd, sin reconstruirlas."""
from pathlib import Path
import csv
import sys
from xml.etree import ElementTree as ET

import FreeCAD as App
import Part
from cuadernas_guias import verificar, contornos_laser, _laser_extrusion


def pasos_radio():
    v = App.Vector
    ejes = [(v(269,-1,52.5), v(868,17,39)), (v(269,-23,52.5), v(635,-2,61))]
    return [Part.makeCylinder(4.5, (b-a).Length, a, b-a) for a,b in ejes]


def verificar_tablero(obj, x, tableros):
    with (tableros/"piezas.csv").open(encoding="utf-8") as f:
        fila, = [fila for fila in csv.DictReader(f) if fila["pieza"] == obj.Name]
    assert float(fila["giro_svg_grados"]) == 0, obj.Name
    grupo = ET.parse(tableros/fila["tablero"]).find(f".//{{*}}g[@id='{obj.Name}']")
    assert grupo is not None and len(grupo) == 5, obj.Name
    cortes = [[tuple(map(float,p.split(","))) for p in path.get("d").split() if "," in p]
              for path in grupo.findall("{*}path")]
    perfil = contornos_laser(obj, x)
    # El tablero cambia el origen, pero las coordenadas nominales de la pieza
    # se conservan bajo el grupo. Reconstruir el bruto desde el SVG publicado.
    def minimo(contornos, eje):
        return min(p[eje] for c in contornos for p in c)
    dy,dz = (minimo(perfil,i)-minimo(cortes,i) for i in (0,1))
    paths = [[(y+dy,z+dz) for y,z in c] for c in cortes]
    faltante = obj.Shape.cut(_laser_extrusion(paths, x)).Volume
    assert faltante < .001, (obj.Name, "madera ausente del corte láser", faltante)
    print(obj.Name, fila["tablero"], "volumen fuera del bruto:", faltante, "mm³")


if __name__ == "__main__":
    ruta = (Path(sys.argv[1]) if len(sys.argv) > 1 else
            Path(__file__).resolve().parents[1]/"freecad"/"Curare_40.FCStd")
    doc = App.openDocument(str(ruta.resolve()))
    try:
        for x, obj in ((435, doc.GuiaRadioMedia), (556, doc.GuiaRadioTrasera)):
            print(obj.Name, verificar(doc, x, obj.Shape, pasos_radio()))
            verificar_tablero(obj, x, Path(__file__).resolve().parents[1]/"laser"/"tableros")
    finally:
        App.closeDocument(doc.Name)
