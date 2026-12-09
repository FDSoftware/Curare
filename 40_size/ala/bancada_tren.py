"""Carriles planos de montaje para el EFLG330 y su patrón de taller."""
from math import cos, pi, sin
from pathlib import Path
import csv
import xml.etree.ElementTree as ET

RAILS = ((120.5, 129.5), (150.5, 159.5))
Y0, FLAT0, FLAT1, W7R, Y1 = 183.0, 205.5, 241.5, 255.2, 330.0
RAIL_HEIGHT = 9.0
HOLES_Y = (212.0, 235.0)
RELIEF_WIDTHS = ((183.0, 9.0), (188.0, 9.0), (194.0, 2.0),
                 (203.0, 2.0), (206.0, 4.5), (208.0, 6.0),
                 (209.0, 6.5), (210.0, 7.6), (211.0, 8.2),
                 (212.0, 8.6), (213.0, 9.0), (218.0, 9.0))


def bottom(ala, x, y):
    skin = ala.lower(x, y) + 2.0
    if y <= 184.8:
        return skin
    if y < FLAT0:
        f = (y - 184.8) / (FLAT0 - 184.8)
        return skin * (1 - f) - 12.0 * f
    if y <= FLAT1:
        return -12.0
    if y < W7R:
        f = (y - FLAT1) / (W7R - FLAT1)
        return -12.0 * (1 - f) + skin * f
    return skin


def secciones(ala, x0, x1):
    ys, widths = zip(*RELIEF_WIDTHS)
    for y in sorted(set(ys) | {FLAT0, FLAT1, W7R, 257.0, Y1}):
        width = ala.interp(y, ys, widths) if x0 == RAILS[0][0] else x1-x0
        yield y, x0 + width


def perfiles(ala):
    for x0, x1 in RAILS:
        lo, hi = [], []
        for y, edge in secciones(ala, x0, x1):
            # Bruto de sierra/láser: el bisel se obtiene quitando madera.
            left, right = bottom(ala,x0,y), bottom(ala,edge,y)
            lo.append((y-Y0, min(left,right)))
            hi.append((y-Y0, max(left,right)+RAIL_HEIGHT))
        yield x0, x1, lo + hi[::-1]


def _wire(Part, V, ala, x0, x1, y):
    points = [V(x0, y, bottom(ala, x0, y)),
              V(x0, y, bottom(ala, x0, y) + RAIL_HEIGHT),
              V(x1, y, bottom(ala, x1, y) + RAIL_HEIGHT),
              V(x1, y, bottom(ala, x1, y))]
    return Part.makePolygon(points + points[:1])


def _hex(Part, V, x, y, z, af, height):
    radius = af / (2*cos(pi/6))
    points = [V(x+radius*cos(i*pi/3), y+radius*sin(i*pi/3), z)
              for i in range(6)]
    return Part.Face(Part.makePolygon(points + points[:1])).extrude(V(0, 0, height))


def build(ala, doc):
    import FreeCAD as App
    import Part
    V = App.Vector

    def add(side, name, shape, label, material=None):
        obj = doc.addObject("Part::Feature", name + side)
        obj.Label = label + " " + side
        obj.Shape = shape
        parent = doc.getObject("Semiala" + side)
        parent.addObject(obj)
        if material:
            obj.addProperty("App::PropertyString", "MaterialEspecificado")
            obj.MaterialEspecificado = material
        return obj

    for x0, x1 in RAILS:
        center = (x0 + x1) / 2
        rail = Part.makeLoft([_wire(Part, V, ala, x0, edge, y)
                              for y, edge in secciones(ala, x0, x1)], True, True)
        for y in HOLES_Y:
            rail = rail.cut(Part.makeCylinder(1.6, 15,
                                               V(center, y, bottom(ala, center, y)-1)))
            top = bottom(ala, center, y) + RAIL_HEIGHT
            rail = rail.cut(_hex(Part, V, center, y, top-2.5, 5.7, 2.6))
        rail = rail.removeSplitter()
        name = "CarrilTren" + str(round(center))
        for side in ("D", "I"):
            shape = rail if side == "D" else rail.mirror(V(), V(0, 1, 0))
            skin = doc.getObject("PielInferior" + side)
            if skin is None:
                raise ValueError(f"Falta PielInferior{side} para ajustar el carril")
            shape = shape.cut(skin.Shape).removeSplitter()
            if not shape.isValid() or len(shape.Solids) != 1:
                raise ValueError(
                    f"Carril abedul X={x0:g} {side}: el ajuste al intradós "
                    "deja geometría desconectada")
            add(side, name, shape,
                f"Carril de abedul 9 mm X={x0:g}..{x1:g}, W6–W8",
                "Contrachapado de abedul")
            obj = doc.getObject(name + side)
            obj.addProperty("App::PropertyString", "NotaMecanizado")
            obj.NotaMecanizado = (
                "Perfil de canto según SVG; biselar bruto hasta apoyar en PielInferior. "
                + (f"Carril delantero: estrechar localmente en X; "
                   f"tabla (|Y|,ancho X)={RELIEF_WIDTHS!r}."
                   if x0 == RAILS[0][0] else "Sin rebaje local de espira.")
            )
            for y in HOLES_Y:
                sign = 1 if side == "D" else -1
                top = bottom(ala, center, y) + RAIL_HEIGHT
                nut = _hex(Part, V, center, sign*y, top-2.5, 5.5, 2.4)
                nut = nut.cut(Part.makeCylinder(1.6, 3,
                                                V(center, sign*y, top-2.6)))
                add(side, f"TuercaCarrilM3_{round(center)}_{int(y)}", nut,
                    "Tuerca cautiva M3 · AF5,5")
                critical = x0 == RAILS[0][0] and y == HOLES_Y[0]
                flange_thickness, washer_thickness = 2.5, .5
                washer_bottom = bottom(ala, center, y) - flange_thickness - washer_thickness
                washer = Part.makeCylinder(3.2, washer_thickness,
                                           V(center, sign*y, washer_bottom)).cut(
                    Part.makeCylinder(1.6, washer_thickness+0.4,
                                      V(center, sign*y, washer_bottom-0.2)))
                add(side, f"ArandelaCarrilM3_{round(center)}_{int(y)}",
                    washer, "Arandela M3 · Ø6,4")
                if critical:
                    # DIN 920 M3x16: reduced head Ø4 x max 1.92; washer retained.
                    head_thickness = 1.92
                    head = Part.makeCylinder(2.0, head_thickness,
                                             V(center, sign*y, washer_bottom-head_thickness))
                    screw = Part.makeCylinder(1.5, 16,
                                              V(center, sign*y, washer_bottom)).fuse(head)
                else:
                    head_thickness = 2.5
                    screw = Part.makeCylinder(1.5, 16,
                                              V(center, sign*y, washer_bottom)).fuse(
                        Part.makeCylinder(2.75, head_thickness,
                                          V(center, sign*y,
                                            washer_bottom-head_thickness)))
                add(side, f"TornilloCarrilM3x16_{round(center)}_{int(y)}",
                    screw, ("Tornillo DIN 920 M3×16 · cabeza Ø4×1,92"
                            if critical else "Tornillo M3×16"))
                if critical:
                    screw_obj = doc.getObject(
                        f"TornilloCarrilM3x16_{round(center)}_{int(y)}{side}")
                    screw_obj.addProperty("App::PropertyString", "NotaMecanizado")
                    screw_obj.NotaMecanizado = (
                        "Usar DIN 920 M3×16 cabeza Ø4×1,92 y arandela Ø6,4; "
                        "confirmar holgura y apoyo durante ajuste físico. "
                        "https://www.fasten.it/en/norms/norm/din_920 ; "
                        "https://www.aspenfasteners.com/content/pdf/Metric_DIN_920_spec.pdf")

    # El rebaje de espira es secundario; el SVG conserva el perfil lateral nominal.


def export_laser(index_path, output_dir):
    rows = []
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg")
    x, y, row_h = 3.0, 3.0, 0.0
    for x0, x1, profile in perfiles(__import__("ala")):
        ymin, zmin = min(a for a, _ in profile), min(b for _, b in profile)
        ymax, zmax = max(a for a, _ in profile), max(b for _, b in profile)
        w, h = ymax-ymin, zmax-zmin
        if x + w > 600:
            x, y, row_h = 3.0, y + row_h + 4.0, 0.0
        for side in ("D", "I"):
            points = " ".join(f"{x+a-ymin:.3f},{y+b-zmin:.3f}" for a, b in profile)
            ET.SubElement(root, "polygon", id=f"CarrilTren{round((x0+x1)/2)}_{side}",
                          points=points, fill="none", stroke="black",
                          attrib={"stroke-width":".08"})
            rows.append(("abedul_9mm_carriles_tren.svg",
                         f"CarrilTren{round((x0+x1)/2)}", side, 9,
                         "Y (envergadura)", round(x, 2), round(y, 2)))
            x += w + 5
        row_h = max(row_h, h)
    height = y + row_h + 3
    root.attrib.update(width="610mm", height=f"{height:.3f}mm",
                       viewBox=f"0 0 610 {height:.3f}")
    ET.indent(root)
    output = Path(output_dir) / "abedul_9mm_carriles_tren.svg"
    ET.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)
    with Path(index_path).open(newline="", encoding="utf-8") as f:
        current = list(csv.reader(f))
    with Path(index_path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(current + rows)
