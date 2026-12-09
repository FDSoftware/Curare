"""Proyección YZ del FCStd guardado. Ejecutar con FreeCAD, Shapely y Matplotlib."""
from math import atan2, degrees, hypot
from pathlib import Path

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
WING = ("PielSuperior", "PielInferior", "BordeAtaque", "W14Puntera",
        "LargueroTrasero", "WC4Centro", "Flap", "Aleron")
TAIL = ("Estab", "S15", "Elev")
BLUE, RED = "#176588", "#a44527"


def projection(parts, axes=(1,2)):
    polygons = []
    for part in parts:
        vertices, faces = part.Shape.tessellate(.12)
        points = [(round(p[axes[0]], 6), round(p[axes[1]], 6)) for p in vertices]
        for face in faces:
            triangle = Polygon([points[i] for i in face])
            if triangle.area > 1e-10:
                polygons.append(triangle)
    return unary_union(polygons)


def profile(part, hand, tip):
    points = [v.Point for v in part.Shape.Vertexes]
    sign = 1 if hand == "D" else -1
    y = (max if tip else min)(sign*p.y for p in points)
    return sorted((p.x, p.z) for p in points if abs(sign*p.y-y) < 1e-5)


def section(outline, y):
    cut = outline.intersection(LineString([(y, -500), (y, 500)]))
    return cut.bounds[1], cut.bounds[3]


def fill(ax, geom, color):
    if geom.geom_type == "Polygon":
        ax.fill(*geom.exterior.xy, fc=color, ec=color, lw=.6)
        for hole in geom.interiors:
            ax.fill(*hole.xy, fc="white", lw=0)
    elif hasattr(geom, "geoms"):
        for part in geom.geoms:
            fill(ax, part, color)


def main():
    doc = App.openDocument(str(HERE / "Curare_40.FCStd"))
    fig = plt.figure(figsize=(14, 7.6), facecolor="white")
    ax = fig.add_axes([.045, .41, .91, .48], aspect="equal")
    fig.text(.045, .94, "Curare 40   /   Geometría frontal guardada", size=23, weight="bold")
    fig.text(.045, .895, "Desde el morro hacia +X   ·   Z hacia arriba   ·   proyección ortográfica 1:1 entre ejes")
    fuselage = [p for p in doc.FuselajeEmpenaje.Group if p.Name.startswith(
        ("Lateral", "NBU", "NBD", "F1", "F2", "F3", "F4", "F5", "F8", "Cabina",
         "V", "TB", "Timon", "EM", "Pletina", "CierreCola")) and not p.Name.startswith("Varilla")]
    fill(ax, projection(fuselage), "#bfc4c5")
    fill(ax, projection(doc.TrenAbajo.Group), "#596571")

    rows, spans = [], {}
    for title, names, tipname, color, tint in (
        ("Ala", WING, "W14Puntera", BLUE, "#b9dbe7"),
        ("Estabilizador", TAIL, "S15", RED, "#f1cfbc"),
    ):
        results = []
        for hand in "DI":
            parts = [doc.getObject(n+hand) for n in names]
            outline = projection(parts)
            fill(ax, outline, tint)
            y = outline.bounds[2] if hand == "D" else outline.bounds[0]
            spans[title] = abs(y)
            root = profile(doc.getObject(("BordeAtaque" if names == WING else "Estab")+hand), hand, False)
            tip = profile(doc.getObject(tipname+hand), hand, True)
            # En la cola la cuerda tiene incidencia longitudinal. El borde de
            # ataque barrido por sí solo no mide el desnivel a X constante.
            x0, z0 = root[0]
            xt, zt = tip[0]
            pitch = 0
            if names == TAIL:
                (xa, za), (xb, zb) = root[-2:]
                pitch = ((za+zb)/2-z0) / ((xa+xb)/2-x0)
            else:
                root_te = profile(doc.getObject("WC4Centro"+hand), hand, False)[-1]
                assert abs(root_te[1]-z0)<.001 and abs(tip[-1][1]-zt)<.001
            # En la cola X=xt está en ambas cuerdas; en el ala son horizontales.
            ref0 = z0 + (xt-x0)*pitch
            low0, high0 = section(outline, 0)
            lowt, hight = section(outline, y)
            values = [(ref0, zt), (high0, hight), (low0, lowt)]
            ax.plot([0, y], [ref0, zt], color=color, ls="--", lw=1.3,
                    marker="o", ms=3, zorder=6)
            results.append([abs(y), *[v for pair in values for v in pair]])
            for label, (a, b) in zip(("Cuerda", "Superior", "Inferior"), values):
                rows.append((title, hand, label, a, b, b-a, degrees(atan2(b-a, abs(y)))))
            print(title, hand, "BA", (x0, z0), (xt, zt), "Y", y, "pendiente X", pitch)
            if names == WING:
                # Recta tangente desde el mínimo central a la envolvente
                # inferior del panel apoyado. Separación NORMAL a esa mesa.
                hull = outline.convex_hull.exterior.coords
                slope, contact = min(((z-low0)/abs(s), abs(s)) for s,z in hull if abs(s) > .01)
                print("Mesa: contacto |Y|, giro, despeje opuesto (si simétrico):",
                      contact, degrees(atan2(slope, 1)), (lowt-low0+abs(y)*slope)/hypot(1,slope))
                print("Contorno antes del marginal |Y|=699:", section(outline, 699 if y>0 else -699))
                if hand == "D":
                    film = section(projection([doc.CierreAccesoFilm]), 0)[1]
                    print("CierreAccesoFilm: Z superior local en el eje", film)
        assert all(abs(a-b)<.01 for a,b in zip(*results)), (title, results)
    ax.set(xlim=(760,-760), xlabel="Distancia transversal (mm)    ·    +Y a la izquierda desde el morro",
           ylabel="Z (mm)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#dce1e3", lw=.6)
    ax.set_axisbelow(True)
    fig.text(.045,.37,"Lecturas de centro a punta",size=15,weight="bold")
    fig.text(.045,.33,"Trazos: cuerda a X constante. Superior e inferior: extremos de toda la sección proyectada; el ángulo une sus extremos.")
    for j, (title, color) in enumerate((("Ala", BLUE), ("Estabilizador", RED))):
        group = [r for r in rows if r[0]==title and r[1]=="D"]
        x = .045+j*.49
        fig.text(x,.263,f"{title}   ·   Y = ±{spans[title]:.2f} mm",color=color,weight="bold",size=13)
        table = [["Referencia","Z centro","Z punta","Δ Z","Ángulo"]]
        for _,_,label,a,b,d,angle in group:
            table.append([label,f"{a:.2f}",f"{b:.2f}",f"{d:+.2f}",f"{angle:+.2f}°"])
        for i,line in enumerate(table):
            for col, value in zip((0,.112,.197,.28,.361),line):
                fig.text(x+col,.214-i*.043,value,size=11,weight="bold" if i==0 else "normal")
    fig.text(.045,.027,f"Cotas en mm  ·  Pieles cerradas, tren abajo. El contorno alar mide el perfil exterior sin herrajes ni parche de acceso (Z local del parche: {film:.2f} mm).",size=10)
    fig.savefig(HERE/"comparacion_frontal_CAD.png", dpi=150)
    for row in rows:
        print("%s %s %-8s %8.3f %8.3f %+8.3f %+7.3f°" % row)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    main()
