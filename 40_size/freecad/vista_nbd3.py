"""Sección longitudinal y planta inferior de la cuña transversal NBD3."""
from pathlib import Path

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely.geometry import Polygon
from shapely.ops import unary_union


HERE = Path(__file__).resolve().parent
GRUPOS = [
    ("Borde de ataque y piel", ("BordeAtaque","FalsoAtaque","PielInferior","PielSuperior"), "#b6d5df"),
    ("Cuaderna F3", ("F3",), "#8e9da0"),
    ("Tacos NBD2", ("NBD2",), "#d8b687"),
    ("Cuña transversal NBD3", ("NBD3",), "#cc7137"),
]


def dibujar(ax, geometria, color):
    if geometria.geom_type == "Polygon":
        ax.fill(*geometria.exterior.xy, color, ec="#34444b", lw=.6)
    elif hasattr(geometria, "geoms"):
        for parte in geometria.geoms:
            dibujar(ax, parte, color)


def generar(doc):
    if doc.getObject("NBD3") is None or len(doc.NBD3.Shape.Solids) != 1:
        raise ValueError("Falta la cuña transversal NBD3 en el archivo guardado")
    y = 28.5  # cortar la banda de apoyo alar y su unión con NBD2
    fig, (lateral, planta) = plt.subplots(1, 2, figsize=(13,6),layout="constrained")
    for _, nombres, color in GRUPOS:
        for obj in doc.Objects:
            if not obj.isDerivedFrom("Part::Feature") or not obj.Name.startswith(nombres):
                continue
            for wire in obj.Shape.slice(App.Vector(0,1,0), y):
                if wire.isClosed():
                    pts = wire.discretize(Deflection=.04)
                    dibujar(lateral, Polygon([(v.x,v.z) for v in pts]), color)
            vertices, caras = obj.Shape.tessellate(.25)
            pts = [(round(p.x,5),round(p.y,5)) for p in vertices]
            triangulos = [Polygon([pts[i] for i in cara]) for cara in caras]
            dibujar(planta, unary_union([t for t in triangulos if t.area>1e-8]), color)
    lateral.set(title=f"Alzado en sección · Y = {y:.1f} mm", ylabel="Z (mm)", ylim=(-35,28))
    planta.axhline(y,color="#5f7279",ls="--",lw=.8)
    planta.set(title="Vista inferior · línea discontinua: sección",ylabel="Y (mm)",ylim=(-45,45))
    for ax in (lateral,planta):
        ax.set(aspect="equal",xlim=(-47,67),xlabel="X (mm)   ·   trompa ←  → cola")
    fig.suptitle("Curare 40   |   Apoyo delantero del ala en NBD3",fontsize=18)
    fig.legend([Patch(color=g[2]) for g in GRUPOS], [g[0] for g in GRUPOS],
               loc="outside lower center",ncol=4,frameon=False)
    fig.savefig(HERE/"apoyo_NBD3.png", dpi=140)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    generar(App.openDocument(str(HERE/"Curare_40.FCStd")))
