"""Cortes del FCStd guardado, con los retráctiles recogidos."""
from pathlib import Path
import sys

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as Trayecto
from matplotlib.patches import Patch, PathPatch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ala"))
import ala

MADERA, TREN, METAL, CUBIERTA = "#d5a76d", "#627783", "#283b46", "#92cbdf"


def corte(ax, obj, coordenada, color, transversal=False):
    caminos = []
    normal = App.Vector(1, 0, 0) if transversal else App.Vector(0, 1, 0)
    for contorno in obj.Shape.slice(normal, coordenada):
        if contorno.isClosed():
            pts = [(p.y if transversal else p.x, p.z) for p in contorno.discretize(Deflection=.035)]
            if len(pts) > 2:
                caminos.append(Trayecto(pts + [pts[0]], closed=True))
    if caminos:
        ax.add_patch(PathPatch(Trayecto.make_compound_path(*caminos),
                               facecolor=color, edgecolor="#38444a", lw=.65))


def intrados(x, y):
    # Sección interpolada entre las dos estaciones que cierran este paño.
    t = (y-110) / (257-110)
    puntos = []
    for i in range(41):
        borde = []
        for estacion in (110, 257):
            a, b = ala.edges(estacion)[0]+7, ala.hinge(estacion)[0]-10
            xx = a+(b-a)*i/40
            borde.append((xx, ala.lower(xx, estacion)))
        puntos.append(tuple((1-t)*a + t*b for a, b in zip(*borde)))
    xs, zs = zip(*puntos)
    return ala.interp(x, xs, zs)


def generar(doc, destino):
    fig = plt.figure(figsize=(12, 9), layout="constrained")
    grid = fig.add_gridspec(2, 2, width_ratios=(2, 1))
    ala_ax = fig.add_subplot(grid[0, 0])
    proa_ax = fig.add_subplot(grid[1, 0])
    cabina_ax = fig.add_subplot(grid[:, 1])
    y = 212
    for name in ("PielInferiorD", "PielSuperiorD", "CarrilTren125D", "CarrilTren155D"):
        corte(ala_ax, doc.getObject(name), y, MADERA)
    for name in ("CajaPrincipalDArriba", "PataPrincipalDArriba"):
        corte(ala_ax, doc.getObject(name), y, TREN)
    for x in (125, 155):
        for prefijo in ("TuercaCarrilM3", "TornilloCarrilM3x16", "ArandelaCarrilM3"):
            corte(ala_ax, doc.getObject(f"{prefijo}_{x}_212D"), y, METAL)
    xs = list(range(105, 173))
    ala_ax.plot(xs, [intrados(x, y) for x in xs], ls="--", lw=1.3, color="#ae322d",
                label="Cara exterior del intradós antes del calado")
    ala_ax.legend(loc="upper right", fontsize=9)
    ala_ax.set(xlim=(105, 172), ylim=(-26, 24),
               title="Principal derecho recogido · corte por los tornillos a Y = 212 mm")

    y = doc.RuedaNarizArriba.Shape.optimalBoundingBox(False).Center.y
    for obj in doc.FuselajeEmpenaje.Group:
        if obj.isDerivedFrom("Part::Feature"):
            bb = obj.Shape.BoundBox
            if bb.XMin < 25 and bb.XMax > -255 and bb.YMin <= y <= bb.YMax:
                color = CUBIERTA if obj.Name == "Cabina" else MADERA
                corte(proa_ax, obj, y, color)
    for obj in doc.TrenArriba.Group:
        if "Nariz" in obj.Name:
            corte(proa_ax, obj, y, TREN)
    proa_ax.set(xlim=(-255, 25), ylim=(-45, 158),
                title=f"Proa · corte por el centro de la rueda recogida (Y = {y:.1f} mm)")
    x = -110
    colores = {"PisoCabina": "#39845a", "Cabina": CUBIERTA, "F9": "#b75f33"}
    for obj in doc.FuselajeEmpenaje.Group + doc.TrenArriba.Group:
        if obj.isDerivedFrom("Part::Feature") and obj.Shape.BoundBox.XMin < x < obj.Shape.BoundBox.XMax:
            color = colores.get(obj.Name, MADERA)
            if obj.Name.startswith("ApoyoPiso"):
                color = "#39845a"
            elif "Nariz" in obj.Name:
                color = TREN
            corte(cabina_ax, obj, x, color, transversal=True)
    cabina_ax.set(aspect="equal", xlim=(-44, 44), ylim=(-43, 158), xlabel="Y (mm)", ylabel="Z (mm)",
                  title=f"Cabina · sección X = {x} mm")
    cabina_ax.spines[["top", "right"]].set_visible(False)
    for ax in (ala_ax, proa_ax):
        ax.set_aspect("equal", adjustable="box")
        ax.set(xlabel="X (mm) · proa a la izquierda", ylabel="Z (mm)")
        ax.spines[["top", "right"]].set_visible(False)
    fig.legend(handles=[Patch(color=c, label=s) for c, s in (
        (MADERA, "Estructura"), (TREN, "Tren recogido"), (METAL, "Fijaciones alares"),
        (CUBIERTA, "Cubierta"), ("#39845a", "Piso y apoyos"), ("#b75f33", "Fondo F9 (sección)"))],
        loc="outside lower center", ncol=3, frameon=False)
    fig.savefig(destino, dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    doc = App.openDocument(str(ROOT / "freecad" / "Curare_40.FCStd"))
    try:
        generar(doc, ROOT / "freecad" / "revision_intradós_proa.png")
    finally:
        App.closeDocument(doc.Name)
