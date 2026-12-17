"""Comparación de cortes de los dos FCStd guardados; no utiliza geometría auxiliar."""
from math import cos, radians, sin
from pathlib import Path

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as Contorno

HERE = Path(__file__).resolve().parent
COLORES = {"Costados": "#ce7845", "Cuñas inferiores": "#41817b",
           "Cubiertas": "#a7d1de", "Cuadernas": "#d1b78a", "Cono": "#96a0ac"}
# Centros del trazo exterior, leídos en la imagen monocroma ORIGINAL, no
# obtenidos de los generadores. Se omiten las intersecciones con cuadernas.
PLANO = {"NBD1": [(375,3999), (450,4025), (550,4068), (650,4120),
                  (750,4177), (825,4208), (875,4225), (900,4232)],
         "NBU": [(350,3656), (450,3606), (550,3564), (650,3530),
                 (700,3513), (800,3484), (850,3470)],
         "Cabina": [(875,3454), (925,3426), (1000,3390), (1100,3351),
                    (1200,3323), (1300,3307), (1400,3298), (1600,3291),
                    (1700,3294), (1750,3296), (1800,3299)]}
PIEZAS = {"Costados": ("LateralD", "LateralI"),
          "Cuñas inferiores": ("NBD1", "NBD2D", "NBD2I", "NBD3"),
          "Cubiertas": ("NBU", "Cabina"),
          "Cuadernas": ("F1", "F2", "F3", "F5", "F6", "F7", "F11"),
          "Cono": ("ConoMK52",)}


def dibujar(ax, doc, u):
    ang = radians(1)
    eje = App.Vector(cos(ang), 0, sin(ang))
    alto = App.Vector(-sin(ang), 0, cos(ang))
    normal = eje if u else App.Vector(0, 1, 0)
    offset = (u - 1768) * 25.4/150 if u else 0
    for grupo, nombres in PIEZAS.items():
        for nombre in nombres:
            obj = doc.getObject(nombre)
            caminos = []
            if obj is None:
                continue
            for wire in obj.Shape.slice(normal, offset+.001):
                if wire.isClosed():
                    puntos = [(p.y if u else p.dot(eje), p.dot(alto))
                              for p in wire.discretize(Deflection=.04)]
                    if len(puntos) > 2:
                        caminos.append(Contorno(puntos + puntos[:1], closed=True))
            if caminos:
                ax.add_patch(PathPatch(Contorno.make_compound_path(*caminos),
                                       fc=COLORES[grupo], ec="#343e42", lw=.6))
    ax.set(aspect="equal", xlim=(-43, 43) if u else (-305, 23), ylim=(-35, 148))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    if u is None:
        ax.set_xlabel("Distancia al ataque (mm)")
        for nombre, lecturas in PLANO.items():
            errores = []
            for px, py in lecturas:
                x, z = (px-1768)*25.4/150, (4105-py)*25.4/150
                forma = doc.getObject(nombre).Shape
                curvas = forma.slice(eje, x)
                if not curvas:
                    # OCC puede omitir un corte exactamente sobre la costura
                    # de dos paños. Un micrón es <0,006 píxeles del original.
                    curvas = forma.slice(eje, x+.001) or forma.slice(eje, x-.001)
                cotas = [p.Point.dot(alto) for w in curvas for p in w.Vertexes]
                cota = min(cotas) if nombre == "NBD1" else max(cotas)
                errores.append(abs(cota-z))
                ax.plot(x, z, ".", color="#962b38", ms=3.2)
            print(doc.Label, nombre, "error máximo de alzado:", round(max(errores), 3), "mm")
    elif u == 350:
        # Contorno tallado de A–A, no el rectángulo discontinuo del bruto.
        # Centro del detalle (301,3207); registrado en el alzado a v≈3823.
        for y, radio in ((35,67), (59,107), (80,127), (105,146), (130,156),
                         (155,165), (182,165), (210,163), (235,156),
                         (260,148), (280,133), (300,116), (320,85), (332,64)):
            z = (4105 - 3823 - (y - 182)) * 25.4/150
            ax.plot([s*radio*25.4/150 for s in (-1,1)], [z,z], ".",
                    color="#962b38", ms=2.7)


if __name__ == "__main__":
    fig, filas = plt.subplots(2, 5, figsize=(16, 6.8), layout="constrained",
                              gridspec_kw={"width_ratios": [3.6, 1, 1, 1, 1]})
    for fila, titulo, ruta in zip(filas, ("Anterior", "Variante enlazada"), (
            HERE.parent/"40_size/freecad/Fuselaje_Curare_40.FCStd",
            HERE/"modelo/Fuselaje.FCStd")):
        doc = App.openDocument(str(ruta), True)
        try:
            for ax, u in zip(fila, (None, 350, 600, 900, 1728)):
                dibujar(ax, doc, u)
                if titulo == "Anterior":
                    ax.set_title(f"Estación MK u={u}" if u else "Corte en el eje")
            fila[0].set_ylabel(f"{titulo} · altura (mm)")
        finally:
            App.closeDocument(doc.Name)
    fig.suptitle("Curare 40 · proa en sección", fontsize=16)
    claves = [Patch(color=c, label=s) for s, c in COLORES.items()]
    claves.append(plt.Line2D([], [], color="#962b38", marker=".", ls="", label="Trazo MK"))
    fig.legend(handles=claves, loc="outside lower center", ncol=6, frameon=False)
    fig.savefig(HERE/"proa.png", dpi=145)
