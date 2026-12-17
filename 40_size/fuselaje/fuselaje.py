"""Curare 40: build(doc) en FreeCAD. Como script, regenera los SVG nominales."""
import math
import importlib.util
from pathlib import Path
from xml.etree import ElementTree as ET


MM = 25.4 / 150  # raster del PDF, px -> mm
ANGLE = math.radians(1)
# Alzado: u, ancho exterior medio (px de planta), canto superior e inferior
# del lateral (v, px). El canto inferior no incluye los bloques NBD ni F15.
SIDES = [
    (345, 155, 3690, 3982), (925, 190, 3570, 3982), (942, 190, 3570, 4094),
    (1730, 210, 3565, 4105), (1768, 209, 3550, 4090),
    (1810, 208, 3442, 4055), (1870, 207, 3356, 4026),
    # Asiento corregido 1,35 mm respecto del trazo para librar la piel del ala.
    (2010, 204, 3362, 3980), (2260, 200, 3371, 3951),
    (2490, 195, 3379, 3959), (2830, 188, 3393, 3990),
    (3260, 176, 3410, 4054), (3530, 162, 3421, 4103), (3650, 156, 3425, 4120),
    (3900, 147, 3436, 4110), (5260, 94, 3480, 4032),
    (5950, 65, 3545, 3990), (6815, 29, 3580, 3945),
]
# Chapa de refuerzo, siguiendo el rayado del alzado. Coordenadas brutas.
# Alivio inicial de 6 px en u=2005 y 2160; otros 2 px en u=1810, 1900
# y 2005 conservan la holgura al presentar el ala con 55 mm en W13.
DOUBLER = [(942, 3571), (2255, 3564), (2255, 3959), (2160, 3961),
           (2005, 3982), (1900, 4016), (1810, 4053), (1768, 4105),
           (942, 4094)]
# Planta del estabilizador: (distancia desde eje, borde de ataque, bisagra,
# borde de salida), en px del plano. E2 lleva escotadura junto al fuselaje.
TAIL = [(0, 1253, 349, 349), (62, 1239, 349, 235),
        (196, 1207, 348, 92), (1343, 938, 336, 113),
        (1604, 878, 334, 188), (1640, 865, 334, 197),
        (1680, 803, 334, 209), (1710, 700, 334, 218),
        (1730, 540, 334, 223)]
SPL = [(0, 0), (1604 * MM, (1202 - 827) * MM),
       (1604 * MM, (1202 - 363) * MM), (0, (1202 - 381) * MM)]
# Caída del *montaje inclinado*: una semiala apoyada; lectura nominal 95.
ANHEDRAL = math.asin(95 / (1730 * MM)) / 2


def side(u, v, y=0):
    """Del raster a mm, girando el datum lateral a cuerda de ala horizontal."""
    x, z = (u - 1768) * MM, (4105 - v) * MM
    return (x * math.cos(ANGLE) - z * math.sin(ANGLE), y,
            x * math.sin(ANGLE) + z * math.cos(ANGLE))


def half_width(u):
    for a, b in zip(SIDES, SIDES[1:]):
        if u <= b[0]:
            t = (u - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * t) * MM
    return SIDES[-1][1] * MM


def galga_tanque():
    """Vano nominal: cuello F2, expansión del alzado y óvalo B–B."""
    import FreeCAD as App
    import Part

    perfiles = []
    for u,v,ry,rv in [(925,3816,51,48),(925+3/MM,3816,51,48),
                      (1025,3790,153,181),(1728+3/MM,3790,153,181)]:
        puntos = [App.Vector(*side(u,v+rv*math.sin(i*math.pi/16),
                                   MM*ry*math.cos(i*math.pi/16))) for i in range(32)]
        perfiles.append(Part.makePolygon(puntos+puntos[:1]))
    return Part.makeLoft(perfiles,True,True)


def build(doc):
    import FreeCAD as App
    import Part
    import pletinas
    import proa

    group = doc.addObject("App::DocumentObjectGroup", "FuselajeEmpenaje")
    group.Label = "Fuselaje y empenaje · reconstrucción MK"

    def wire(points):
        vs = [App.Vector(*p) for p in points]
        return Part.makePolygon(vs + vs[:1])

    def add(key, label, shape, color=(0.82, 0.63, 0.40)):
        if shape.isNull() or not shape.isValid() or shape.Volume <= 0:
            raise ValueError(f"Geometría inválida: {key}")
        obj = doc.addObject("Part::Feature", key)
        obj.Label, obj.Shape = label, shape
        group.addObject(obj)
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = color
        return obj

    def loft(key, label, sections, color=(0.82, 0.63, 0.40)):
        return add(key, label, Part.makeLoft([wire(s) for s in sections], True, True), color)

    def contact_area(a, b):
        return sum(face.common(other).Area
                   for face in a.Faces for other in b.Faces
                   if face.BoundBox.intersect(other.BoundBox))

    for sign, hand in [(-1, "I"), (1, "D")]:
        sections = []
        for u, w, high, low in SIDES:
            outer = sign * w * MM
            inner = outer - sign * 3  # espesor medido en B–B
            sections.append([side(u, high, outer), side(u, low, outer),
                             side(u, low, inner), side(u, high, inner)])
        loft("Lateral" + hand, "Lateral " + hand + " · proyección reconstruida", sections)
        sections = []
        # Las planchas van pegadas al interior; interpolar el ancho por estación.
        bottom = sorted(DOUBLER[2:])
        for u, v in bottom:
            t = (u - 942) / (2255 - 942)
            high = 3571 - 7 * t
            outer = sign * (half_width(u) - 3)
            inner = outer - sign * 3
            sections.append([side(u, high, outer), side(u, v, outer),
                             side(u, v, inner), side(u, high, inner)])
        loft("Refuerzo" + hand, "Contrachapado 3 mm " + hand + " · patrón", sections,
             (0.65, 0.44, 0.26))

    def deck_station(u, v, width, rise, thickness):
        # Estación transversal: arco sólo exterior, cascarón de referencia.
        coords = [(-1, 0), (-.87, .55), (-.5, .88), (0, 1),
                  (.5, .88), (.87, .55), (1, 0)]
        outer = [side(u, v - rise * h, width * f) for f, h in coords]
        inner = [side(u, v - rise * h + thickness / MM, width * f)
                 for f, h in reversed(coords)]
        return outer + inner

    nbu = loft("NBU", "NBU · volumen exterior tallado", [
        deck_station(u, edge, width, rise, 2)
        for u, edge, width, rise in proa.nbu_deck_stations(SIDES, half_width)])
    for hand in "ID":
        nbu.Shape = nbu.Shape.cut(doc.getObject("Lateral" + hand).Shape)
    canopy = loft("Cabina", "Cabina · envolvente por estaciones MK", [
        deck_station(u, 3555, half_width(u), proa.cabin_rise(u), 1)
        for u, _ in proa.CABINA_CRESTAS],
        (0.48, 0.73, 0.86))
    for hand in "ID":
        canopy.Shape = canopy.Shape.cut(doc.getObject("Lateral" + hand).Shape)
    if canopy.ViewObject:
        canopy.ViewObject.Transparency = 65

    def plank(u, v, width, thickness):
        return [side(u, v, -width), side(u, v, width),
                side(u, v + thickness / MM, width), side(u, v + thickness / MM, -width)]

    floor = loft("PisoCabina", "Piso de cabina desmontable · balsa 2 mm", [
        plank(u, 3550, half_width(u) - 5, 2) for u in (925, 1730)])
    for hand in "ID":
        floor.Shape = floor.Shape.cut(doc.getObject("Lateral" + hand).Shape)

    # Dos largueros pegados a la cara interior de los costados forman el
    # asiento fijo; su cara superior coincide con el intradós del piso.
    for sign, hand in [(-1, "I"), (1, "D")]:
        sections = []
        for u in (955, 1150, 1450, 1700):
            wall = half_width(u) - 3
            outer, inner = sign * wall, sign * (wall - 8.2)
            top = 3552
            bottom = top + 30
            sections.append([side(u, top, outer), side(u, bottom, outer),
                             side(u, bottom, inner), side(u, top, inner)])
        rail = loft("ApoyoPiso" + hand, "Apoyo fijo longitudinal del piso " + hand +
                    " · bruto de ajuste 130×10×6", sections)
        rail.Shape = rail.Shape.cut(floor.Shape)
        rail.Shape = rail.Shape.cut(doc.getObject("Lateral" + hand).Shape)
        rail.Shape = rail.Shape.cut(doc.getObject("Refuerzo" + hand).Shape)

    def horizontal_point(u, y, z):
        xdatum = (u - 1768) * MM
        x = xdatum / math.cos(ANGLE) - 12 * math.tan(ANGLE)
        return (x, y, z)

    def local_point(u, y, z):
        xdatum = (u - 1768) * MM
        x = xdatum / math.cos(ANGLE) - z * math.tan(ANGLE)
        return (x, y, z)

    start, end = 950, 1700
    middle = (start + end) / 2
    for key, stations in (("F9", (start, middle)), ("F10", (middle, end))):
        sections = []
        for u in stations:
            # Holgura nominal para mantener al menos 0,5 mm ante el refuerzo.
            width = half_width(u) - 6.8
            sections.append([horizontal_point(u, -width, 12),
                             horizontal_point(u, width, 12),
                             horizontal_point(u, width, 14),
                             horizontal_point(u, -width, 14)])
        loft(key, key + " · fondo horizontal de vano · balsa 2 mm", sections)

    for sign, hand in [(-1, "I"), (1, "D")]:
        sections = []
        for u in (955, 1150, 1450, 1700):
            wall = half_width(u) - 3
            # El apoyo asienta por su cara exterior en la cara interior del
            # refuerzo; no atraviesa la chapa de contrachapado.
            outside, inside = sign * (wall - 3), sign * (wall - 11.2)
            sections.append([local_point(u, outside, 12),
                             local_point(u, outside, 6.92),
                             local_point(u, inside, 6.92),
                             local_point(u, inside, 12)])
        support = loft("ApoyoFondo" + hand,
                       "Apoyo lateral fijo de F9/F10 " + hand +
                       " · bruto 130×10×6", sections, (0.65, 0.46, 0.3))
        support.Shape = support.Shape.cut(
            doc.getObject("Refuerzo" + hand).Shape).removeSplitter()

    # NBD1 es un loft único a ancho completo en todas las estaciones. El
    # intradós inferior enlaza con NBD2; el tren se alivia después sólo donde
    # sus piezas reales cruzan la madera.
    sections = []
    # La mejilla exterior envuelve F2: de u900 a u925 recupera los 3 mm
    # de ancho y mantiene el encuentro a ras hasta enlazar con NBD2.
    stations = proa.nbd1_stations(SIDES, 3.5, MM)
    for u, bottom, outer_depth in stations:
        retranqueo = min(3, max(0, 3 * (925 - u) / 25))
        outer = half_width(u) - retranqueo
        inner = 14 + (u - 345) * 8 / (925 - 345)
        center_depth = min(70, outer_depth)
        upper = [(-outer, outer_depth), (-inner, center_depth),
                 (0, center_depth), (inner, center_depth), (outer, outer_depth)]
        lower = [(outer, 0), (-outer, 0)]
        profile = [side(u, bottom-depth, y) for y,depth in upper]
        profile.extend(side(u, bottom, y) for y,_ in lower)
        sections.append(profile)
    nbd1 = loft("NBD1", "NBD1 · cuña transversal de nariz",
                sections, (0.76, 0.57, 0.36))
    for hand in "ID":
        for key in ("Lateral" + hand, "F1", "F2", "NBU", "EM1", "EM2"):
            other = doc.getObject(key)
            if other and nbd1.Shape.BoundBox.intersect(other.Shape.BoundBox):
                nbd1.Shape = nbd1.Shape.cut(other.Shape)
    gas_path = Part.makeCylinder(3.5, 379.0, App.Vector(-200, -24, 16),
                                 App.Vector(1, 0, .096).normalize())
    nbd1.Shape = nbd1.Shape.cut(gas_path).removeSplitter()
    loft("F11", "F11 · cubierta superior tallada", [
        deck_station(u, v, half_width(u), rise, 2)
        for u, v, rise in [(1848, 3356, 54), (3650, 3425, 54),
                           (5260, 3480, 44), (5390, 3486, 44)]])
    loft("F12", "F12 · fondo trasero", [
        plank(u, v, half_width(u), 4.5)
        for u, v in [(3677, 4119), (3900, 4110), (5260, 4032),
                     (5950, 3990), (6815, 3945)]])

    def former(key, u, outline, holes=(), thick=3):
        # yz en píxeles de sección, trasladados a la estación del alzado.
        def contour(coords):
            return Part.Face(wire([side(u, v, y * MM) for y, v in coords]))
        face = contour(outline)
        for hole in holes:
            face = face.cut(contour(hole))
        normal = App.Vector(math.cos(ANGLE), 0, math.sin(ANGLE))
        return add(key, key + " · sección reconstruida", face.extrude(normal * thick))

    def oval(y, v, ry, rv):
        return [(y + ry * math.cos(i * math.pi / 16), v + rv * math.sin(i * math.pi / 16))
                for i in range(32)]

    former("F1", proa.ANCLAS["F1"], oval(0, 3818, 152, 153),
           [oval(-7, 3818, 109, 86)])
    doc.NBD1.Shape = doc.NBD1.Shape.cut(doc.F1.Shape).removeSplitter()
    former("F2", proa.ANCLAS["F2"], [(-173,3572),(173,3572),(173,4094),(-173,4094)],
           [oval(0,3816,51,48)])
    # F2 se conserva como cuaderna completa; la cuña se entalla en el BRep
    # exacto de la cuaderna en vez de atravesarla.
    doc.NBD1.Shape = doc.NBD1.Shape.cut(doc.F2.Shape).removeSplitter()
    for hand in "ID":
        assert contact_area(doc.NBD1.Shape, doc.getObject("Lateral"+hand).Shape) > 1, \
            f"NBD1 sin asiento de superficie contra Lateral{hand}"
    assert contact_area(doc.NBD1.Shape, doc.F1.Shape) > 1, "NBD1 sin asiento en F1"
    assert contact_area(doc.NBD1.Shape, doc.F2.Shape) > 1, "NBD1 sin asiento en F2"
    # B–B: la bancada se encastra después de abrir el paso del tanque.
    f3 = former("F3", proa.ANCLAS["F3"], [(-175,3568),(175,3568),(175,4114),(137,4114),
                        (137,4230),(-137,4230),(-137,4114),(-175,4114)],
           [oval(0,3790,153,181)])
    for y in (-17.5, 17.5):
        f3.Shape = f3.Shape.cut(Part.makeCylinder(3.1, 20, App.Vector(-15,y,0),App.Vector(1,0,0)))
    f4 = former("F4", 3652, [(-148,3883),(-105,3883),(-105,4002),(105,4002),
                        (105,3883),(148,3883),(148,4120),(-148,4120)])
    # F5 inclinado (vista B–B) acompaña el cierre posterior de cabina.
    f5 = [(-185,3557),(-185,3418),(-101,3335),(101,3335),
          (185,3418),(185,3557)]
    f5_face = Part.Face(wire([side(proa.ANCLAS["F5"] + (3557-v)*.45, v, y*MM)
                              for y,v in f5]))
    f5_normal = f5_face.normalAt(0,0)
    if f5_normal.x < 0:
        f5_normal = -f5_normal
    vent = Part.makeCylinder(4,5,f5_face.CenterOfMass-f5_normal,f5_normal)
    add("F5", "F5 · cuaderna inclinada, paso Ø8 nuevo",
        f5_face.extrude(f5_normal * 3).cut(vent))

    # F8 de rediseño: tres chapas de abedul, orejas caladas en los costados,
    # Dos tuercas cuadradas M4 en la hoja superior, una por semiala.
    f8_outline = [(300,-23),(305,-23),(305,-29),(315,-29),(315,-23),
                  (318,-23),(318,-16),(325,-16),(325,-10),(318,-10),
                  (318,10),(325,10),(325,16),(318,16),(318,23),
                  (315,23),(315,29),(305,29),(305,23),(300,23)]
    for i in range(3):
        base = 12 + i*3
        face = Part.Face(wire([(x,y,base) for x,y in f8_outline]))
        block = face.extrude(App.Vector(0,0,3))
        for y in (-12,12):
            bore = (Part.makeBox(7.2,7.2,5,App.Vector(308-3.6,y-3.6,base-1)) if i==2
                    else Part.makeCylinder(2.25,5,App.Vector(308,y,base-1)))
            block = block.cut(bore)
        add("F8" + "ABC"[i], f"F8 · chapa {i+1}/3", block)
        f4.Shape = f4.Shape.cut(block)
        for hand in "ID":
            wall = next(obj for obj in group.Group if obj.Name.startswith("Lateral" + hand))
            wall.Shape = wall.Shape.cut(block)
    # Taco de apoyo entre F8 y WC4: la cara inferior copia la pendiente local.
    # El margen de 0,12 mm permite presentar una junta fina y ajustar por contacto.
    sections=[]
    for y in (-19,0,19):
        bottom=lambda x: 1.55 - .155*(x-310) + .0191*abs(y) + .12
        sections.append(wire([(301,y,bottom(301)),(314,y,bottom(314)),
                              (314,y,12),(301,y,12)]))
    saddle=Part.makeLoft(sections,True,True)
    for y in (-12,12):
        saddle = saddle.cut(Part.makeCylinder(2.25,14,App.Vector(308,y,0)))
    add("ApoyoF8","F8 · apoyo biselado sobre ambas WC4",saddle)

    for sign, hand in [(-1,"I"), (1,"D")]:
        sections = []
        for u, high, low in [(942,4094,4238),(1730,4105,4250)]:
            w = half_width(u)
            sections.append([side(u,v,sign*y) for v,y in
                             [(high,w),(low,w),(low,w-11),(high,w-11)]])
        loft("NBD2"+hand, "NBD2 · taco inferior "+hand, sections)

    # El fondo cede ante los carriles y las envolventes de nariz en ambas
    # poses. Los sólidos del tren son fuente de interfaz; no se modifican.
    nose_path = Path(__file__).resolve().parents[1] / "tren" / "nariz.py"
    nose_spec = importlib.util.spec_from_file_location("curare_nose_interface", nose_path)
    nose = importlib.util.module_from_spec(nose_spec)
    nose_spec.loader.exec_module(nose)
    cutters = []
    for y0, y1 in nose._RIEL_Y:
        cutters.append(Part.makeBox(nose._RIEL_X[1] - nose._RIEL_X[0],
                                    y1 - y0, 20,
                                    App.Vector(nose._RIEL_X[0], y0, -10)))
    for angle in (0, 90):
        for shape in nose.formas(angle, 50.8, 17.5).values():
            box = shape.BoundBox
            cutters.append(Part.makeBox(box.XLength + 2, box.YLength + 2,
                                        box.ZLength + 2,
                                        App.Vector(box.XMin - 1, box.YMin - 1,
                                                   box.ZMin - 1)))
    # NBD1 se talla sólo contra los BRep reales que penetran su volumen.
    # La caja envolvente anterior se conserva únicamente para F9/F10.
    for angle in range(0, 91, 5):
        for moving in nose.formas(angle, 50.8, 17.5).values():
            if nbd1.Shape.BoundBox.intersect(moving.BoundBox):
                overlap = nbd1.Shape.common(moving)
                if overlap.Volume > .001:
                    nbd1.Shape = nbd1.Shape.cut(moving).removeSplitter()
    for key in ("F9", "F10"):
        panel = doc.getObject(key)
        for hand in "ID":
            panel.Shape = panel.Shape.cut(doc.getObject("NBD2" + hand).Shape)
        for cutter in cutters:
            if panel.Shape.BoundBox.intersect(cutter.BoundBox):
                panel.Shape = panel.Shape.cut(cutter)
        panel.Shape = panel.Shape.removeSplitter()

    # NBD3 continues the lower NBD2/F3 corner and bears on the actual wing
    # intrados. Keep the wing profile as the source of the contact face.
    ala_path = Path(__file__).resolve().parents[1] / "ala" / "ala.py"
    spec = importlib.util.spec_from_file_location("curare_ala_profile", ala_path)
    ala = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ala)
    skin_stations = (0,110,257,443,625,699,ala.TIP_JOINT_Y)
    # API estable del ala: piel real triangulada, también fuente del asiento.
    skin_mold = ala.skin_solid(1, skin_stations, 100)
    skin_mold_i = skin_mold.mirror(App.Vector(0,0,0),App.Vector(0,1,0))
    mold_clip = Part.makeBox(120,80,200,App.Vector(-40,-40,-80))
    skin_mold = skin_mold.common(mold_clip)
    skin_mold_i = skin_mold_i.common(mold_clip)
    leading_sections, false_sections = [], []
    for y in skin_stations:
        le, _ = ala.edges(y)
        xs = [le+7*i/15 for i in range(16)]
        top = [(x,ala.surf(x,y,0)) for x in xs]
        lower = [(x,ala.lower(x,y)) for x in reversed(xs)]
        if top[-1] == lower[0]:
            lower = lower[1:]
        if top[0] == lower[-1]:
            lower.pop()
        leading_sections.append([(x,y,z) for x,z in top+lower])
        a, b = le+7, le+10
        xx = [a+(b-a)*i/15 for i in range(16)]
        false_top = [(x,ala.surf(x,y,0)-2) for x in xx]
        false_lower = [(x,ala.lower(x,y)+2) for x in reversed(xx)]
        false_sections.append([(x,y,z) for x,z in false_top+false_lower])
    pin_bore = Part.makeCylinder(3.05,61.2,App.Vector(-11.1,17.5,0),
                                 App.Vector(1,0,0))
    leading_mold = Part.makeLoft([wire(s) for s in leading_sections],True,True)
    leading_mold = leading_mold.cut(pin_bore)
    false_mold = Part.makeLoft([wire(s) for s in false_sections],True,True)
    false_mold = false_mold.cut(pin_bore)
    leading_mold_i = leading_mold.mirror(App.Vector(0,0,0),App.Vector(0,1,0))
    false_mold_i = false_mold.mirror(App.Vector(0,0,0),App.Vector(0,1,0))
    leading_mold = leading_mold.common(mold_clip)
    false_mold = false_mold.common(mold_clip)
    leading_mold_i = leading_mold_i.common(mold_clip)
    false_mold_i = false_mold_i.common(mold_clip)
    # El perfil del apoyo se toma directamente del intradós real, muestreado
    # en X y a través de todo el ancho del fuselaje (no una caja puente).
    width = half_width(1730) - 3
    support_sections = []
    for y in (-width, -width*.75, -width*.5, -width*.25, 0,
              width*.25, width*.5, width*.75, width):
        ya = abs(y)
        le, _ = ala.edges(ya)
        x_contact = le + 7
        upper = [(x, ala.lower(x, ya)+5) for x in
                 (x_contact, x_contact+4, x_contact+9, x_contact+14,
                  x_contact+19)]
        start_top = App.Vector(*side(1730,4226,y)) - App.Vector(
            math.cos(ANGLE),0,math.sin(ANGLE))*.8
        start_bottom = App.Vector(*side(1730,4250,y)) - App.Vector(
            math.cos(ANGLE),0,math.sin(ANGLE))*.8
        profile = [(start_top.x,start_top.z),(start_bottom.x,start_bottom.z),
                   (upper[-1][0],-24.5)] + list(reversed(upper))
        support_sections.append([(x,y,z) for x,z in profile])
    bridge = Part.makeLoft([wire(s) for s in support_sections],True,True)
    # La cara de asiento procede del intradós muestreado; los alivios son
    # locales a taladros y al corredor de inserción de la batería.
    wedge_shape = bridge
    for cutter in (skin_mold,skin_mold_i,leading_mold,leading_mold_i,
                   false_mold,false_mold_i):
        wedge_shape = wedge_shape.cut(cutter).removeSplitter()
    wedge_shape = wedge_shape.common(bridge).removeSplitter()
    f3_cutter = doc.F3.Shape.copy()
    f3_extension = f3_cutter.copy()
    f3_extension.translate(App.Vector(math.cos(ANGLE),0,math.sin(ANGLE))*.5)
    f3_cutter = f3_cutter.fuse(f3_extension).removeSplitter()
    if wedge_shape.BoundBox.intersect(f3_cutter.BoundBox):
        wedge_shape = wedge_shape.cut(f3_cutter).removeSplitter()
    assert wedge_shape.common(skin_mold).Volume < .001
    assert wedge_shape.common(skin_mold_i).Volume < .001
    for y in (-17.5, 17.5):
        wedge_shape = wedge_shape.cut(Part.makeCylinder(
            3.05, 61.2, App.Vector(-11.1,y,0), App.Vector(1,0,0)))
    # Ventana vertical de inserción de la batería; deja dos alas unidas por
    # delante del hueco y conserva el paso de montaje comprobado desde abajo.
    wedge_shape = wedge_shape.cut(
        Part.makeBox(45, 37, 90, App.Vector(4,-18.5,-30)))
    wedge_shape = wedge_shape.removeSplitter()
    from remate_asiento import aplicar
    wedge_shape = aplicar(wedge_shape, f3_cutter,
                          (leading_mold, leading_mold_i))
    for hand, mold in (("D", skin_mold), ("I", skin_mold_i)):
        overlap = wedge_shape.common(mold)
        area = contact_area(wedge_shape, mold)
        assert overlap.Volume < .001, ("NBD3 penetra la piel " + hand,
                                       overlap.Volume)
        assert area > 1, ("NBD3 sin contacto superficial con la piel " + hand,
                          area)
    wedge = add("NBD3", "NBD3 · cuña transversal de apoyo del intradós",
                wedge_shape,(0.76, 0.57, 0.36))
    for hand in "ID":
        nbd2 = doc.getObject("NBD2"+hand)
        nbd2.Shape = nbd2.Shape.cut(wedge.Shape).removeSplitter()
        assert contact_area(nbd2.Shape, doc.getObject("Lateral"+hand).Shape) > 1, \
            f"NBD2{hand} sin asiento de superficie contra Lateral{hand}"

    # Cada estación del empenaje: sección simétrica aproximada; el perfil E–E
    # da ~10 % de espesor respecto de la cuerda total en S7.
    def tail_section(row, sign, moving, cavity=False):
        span, leading, hinge, trailing = row
        # La punta S15 es maciza por fuera de S11; su parte posterior es fija.
        a, b = (hinge - 2, trailing) if moving else (leading, hinge)
        if not moving and span > 1604:
            b = trailing
        # El recorte del elevador junto al fuselaje no reduce el espesor de raíz.
        t = (leading - (92 if span < 196 else trailing)) * .050
        shape = ([(0, .52), (.07, .53), (1, .07), (1, -.07), (.07, -.53), (0, -.52)]
                 if moving else [(0, 0), (.04, .53), (.16, .86), (.32, 1),
                                 (.55, .94), (.80, .74), (1, .52), (1, -.52),
                                 (.8, -.74), (.55, -.94), (.32, -1), (.16, -.86), (.04, -.53)])
        out = []
        for f, h in shape:
            if cavity and (f < .04 or f > .8):
                continue
            u = 5952 + 1253 - (a + f * (b - a))
            depth = h * t
            if cavity:
                depth -= math.copysign(1.5 / MM, depth)
            v = 3656 + span * math.sin(ANHEDRAL) - depth
            out.append(side(u, v, sign * span * MM * math.cos(ANHEDRAL)))
        return out

    for sign, hand in [(-1, "I"), (1, "D")]:
        fixed_rows = [row for row in TAIL if row[0] <= 1604]
        stab = loft("Estab" + hand, "Estabilizador fijo " + hand,
                    [tail_section(row, sign, False) for row in fixed_rows])
        lateral = next(obj for obj in group.Group if obj.Name.startswith("Lateral" + hand))
        lateral.Shape = lateral.Shape.cut(stab.Shape)
        cavity = Part.makeLoft([wire(tail_section(row, sign, False, cavity=True))
                                for row in fixed_rows], True, True)
        stab.Shape = stab.Shape.cut(cavity)
        stab.Label = "SPL 1,5 mm + cantos fijos " + hand + " · envolvente"
        # S5–S11: centro de las líneas dobles de planta. Ancho estimado (2,5 mm).
        spars = []
        for direction, label in [(1,"Sup"), (-1,"Inf")]:
            profiles = []
            for row in fixed_rows:
                span, leading, hinge, trailing = row
                u = 5952 + 1253 - leading + .32*(leading-hinge)
                depth = (leading - (92 if span < 196 else trailing)) * .05 - 1.5/MM
                v = 3656 + span*math.sin(ANHEDRAL) - direction*depth
                yc = sign*span*MM*math.cos(ANHEDRAL)
                profiles.append(wire([side(u+dx/MM,v+dv*direction/MM,yc)
                                      for dx,dv in [(-2.5,-.15),(2.5,-.15),(2.5,3),(-2.5,3)]]))
            beam = cavity.common(Part.makeLoft(profiles,True,True))
            spars.append(add("Liston"+label+hand, "Larguerillo 3×5 "+label+" "+hand,beam))
        for number, span in enumerate([0, 135, 435, 725, 1014, 1307, 1604], start=5):
            end = 1604*MM*math.cos(ANHEDRAL)
            yc = sign * min(end-1.25, max(1.25, span * MM * math.cos(ANHEDRAL)))
            slab = Part.makeBox(240, 2.5, 150, App.Vector(680, yc - 1.25, 0))
            rib = cavity.common(slab)
            for beam in spars:
                rib = rib.cut(beam.Shape)
            add(f"S{number}{hand}", f"S{number} {hand} · ranuras 3×5",rib)
        tip_rows = [(1604, 878, 188, 188)] + TAIL[5:]
        loft("S15" + hand, "S15 marginal macizo " + hand,
             [tail_section(row, sign, False) for row in tip_rows])
        loft("Elev" + hand, "E1/E2 elevador " + hand,
             [tail_section(row, sign, True) for row in fixed_rows[1:]], (0.92, 0.75, 0.43))

    # Nueva llave vertical de unión del estabilizador, en el plano transversal al datum.
    brace_u = 6390
    def brace_point(y, offset):
        v = 3656 + (abs(y)*math.tan(ANHEDRAL) + offset)/MM
        return side(brace_u,v,y)
    outline = [brace_point(y,z) for y,z in
               [(-60,-3),(0,-5.5),(60,-3),(60,3),(0,5.5),(-60,3)]]
    brace = add("LlaveCola","Llave de unión de cola · abedul 3 mm",
                Part.Face(wire(outline)).extrude(App.Vector(math.cos(ANGLE),0,math.sin(ANGLE))*3))
    for obj in group.Group:
        if obj.Name[:2] in ("S5","S6","S7") or obj.Name.startswith("Liston"):
            if obj.Shape.BoundBox.intersect(brace.Shape.BoundBox):
                obj.Shape = obj.Shape.cut(brace.Shape)

    def vertical_piece(key, label, outline, thick):
        shape = Part.Face(wire([side(u, v, -thick / 2) for u, v in outline]))
        return add(key, label, shape.extrude(App.Vector(0, thick, 0)))

    # Deriva en estructura abierta, contornos trazados en el alzado, no placa maciza.
    vertical_piece("V1", "V1 · ataque de deriva", [
        (5390,3442),(5510,3436),(5650,3410),(5810,3355),(6090,3225),
        (6430,3040),(6650,2941.44),(6960,2920),(5792,3502),(5390,3490)], 10)
    vertical_piece("V2", "V2 · base", [(5390,3490),(6890,3547),(6888,3566),(5390,3508)], 9)
    vertical_piece("V3", "V3 · montante", [(6960,2920),(7035,2919),(6865,4113),
                                              (6808,4118)], 9)
    # El croquis separado R1–R3 muestra V4 fija en voladizo sobre R3.
    # Tangente a la recta de V1 en ataque y horizontal al llegar sobre R3.
    crown = Part.BezierCurve()
    crown.setPoles([App.Vector(*side(u,v,-4.5)) for u,v in
                    [(6650,2941.44),(6750,2896.64),(6840,2863),(7000,2863)]])
    edge = Part.makePolygon([App.Vector(*side(u,v,-4.5)) for u,v in
                            [(7000,2863),(7497,2863),(7490,2896),
                             (7040,2911),(6960,2920),(6650,2941.44)]])
    add("V4","V4 · coronación fija sobre R3",
        Part.Face(Part.Wire([crown.toShape(),*edge.Edges])).extrude(App.Vector(0,9,0)))
    for i, points in enumerate([
        [(6228,3268),(6248,3258),(6418,3530),(6396,3529)],
        [(6397,3529),(6420,3530),(6641,3095),(6621,3104)],
        [(6619,3104),(6639,3095),(6890,3545),(6868,3544)],
    ], 1):
        vertical_piece("V5" + str(i), "V5 · diagonal " + str(i), points, 7)
    # En las esquinas se recorta la pieza que llega contra el canto que continúa.
    # Usar toda la proyección del canto, incluso cuando difieren los espesores.
    stops = []
    for key in ("V4","V3","V1","V2","V51","V52","V53"):
        obj = next(o for o in group.Group if o.Name.startswith(key))
        for stop in stops:
            if obj.Shape.BoundBox.intersect(stop.BoundBox):
                obj.Shape = obj.Shape.cut(stop)
        solids = sorted(obj.Shape.Solids,key=lambda s:s.Volume,reverse=True)
        if len(solids)>1:
            # Dos puntas del trazado sobrepasan el canto de unión: son recortes.
            assert all(s.Volume < 4 for s in solids[1:]), key
            obj.Shape = solids[0]
        profile = obj.Shape.slice(App.Vector(0,1,0),0)
        face = Part.Face(profile[0])
        face.translate(App.Vector(0,-12,0))
        stops.append(face.extrude(App.Vector(0,24,0)))
    # Batiente fuera del borde de la lámina en el alzado. Recuperar sus cuerdas
    # con el dibujo R1/R2/R3: 446 y 296 px normales al eje de bisagra.
    loft("Timon", "R1/R2/R3 · timón alineado a bisagras", [
        [side(u,v,0), side(u+13,v-offset*13/c,-3), side(u+c,v-offset,-.7),
         side(u+c,v-offset,.7), side(u+13,v-offset*13/c,3)]
        for u, v, c, offset in [(6871, 4112, 296, 46), (7043, 2920, 446, 15)]
    ], (0.92, 0.75, 0.43))
    # TB1 entre la cubierta F11, la base de deriva y ambos costados.
    # El alma baja entre costados incluso donde V2 queda bajo su canto.
    profiles = []
    for u,wall,crest in [(5390,3486,3442),(5480,3501,3496),(5950,3545,3525),
                         (6815,3580,3559),(6900,3583,3563)]:
        w = half_width(u)
        profiles.append([side(u,v,y) for y,v in [
            (-w,wall),(-w*.87,wall*.45+crest*.55),(-min(4.5,w*.5),crest),
            (min(4.5,w*.5),crest),(w*.87,wall*.45+crest*.55),(w,wall),
            (w,wall+24),(-w,wall+24)]])
    # Limitar todo el cierre por el canto delantero inclinado de V3.
    def leading(v):
        return 6960+(6808-6960)*(v-2920)/(4118-2920)
    limit = Part.Face(wire([side(u,v,-30) for u,v in
        [(5000,2800),(leading(2800),2800),(leading(4200),4200),(5000,4200)]]
        )).extrude(App.Vector(0,60,0))
    def tail_block(name,label,profiles,against):
        shape = Part.makeLoft([wire(s) for s in profiles],True,True).common(limit)
        for key in against:
            shape = shape.cut(doc.getObject(key).Shape)
        return add(name,label,shape.removeSplitter())
    tail_block("TB1","TB1 · asiento tallado de deriva",profiles,
               ["V1","V2","LateralI","LateralD"])
    profiles = []
    for u,bottom in [(6100,4010),(6200,4022),(6300,4036),(6400,4053),(6500,4073),
                     (6600,4093),(6700,4110),(6800,4118),(6815,4118),(6850,4118)]:
        # La cara de encolado sigue exactamente la cara inferior de F12.
        base = 3945 + max(6815-u,0)*45/865 + 4.5/MM
        w = half_width(u)
        profiles.append([side(u,base+(bottom-base)*h,w*f) for f,h in
                         [(-1,0),(1,0),(.88,.55),(.5,.88),(0,1),(-.5,.88),(-.88,.55)]])
    tail_block("TB2","TB2 · transición ventral tallada",profiles,[])
    # La tapa estrecha detrás de los costados deja pasar el estabilizador
    # entero (no sólo sus pieles), sin entrar en los elevadores.
    end = tail_block("CierreCola","Cierre entre costados y V3",[
        plank(u,v,half_width(u),(3945+4.5/MM-v)*MM)
        for u,v in [(6815,3580+24),(6900,3583+24)]],[])
    for sign in (-1,1):
        end.Shape = end.Shape.cut(Part.makeLoft([wire(tail_section(row,sign,False))
                                                for row in fixed_rows],True,True))
    secciones_proa = proa.envelope_sections(SIDES, half_width, side)
    proa_envelope = Part.makeLoft([wire(section) for section in secciones_proa], True, True)
    if not proa_envelope.isValid() or len(proa_envelope.Solids) != 1:
        raise ValueError("La envolvente común de proa no es un sólido único")
    proa.trim_to_envelope(doc, proa_envelope, (
        "LateralI", "LateralD", "RefuerzoI", "RefuerzoD",
        "NBU", "Cabina", "PisoCabina", "ApoyoPisoI", "ApoyoPisoD",
        "F1", "F2", "F3", "F5", "F9", "F10", "F11",
        "NBD1", "NBD2I", "NBD2D",
    ))
    for hand in "ID":
        assert contact_area(doc.NBD1.Shape, doc.getObject("Lateral"+hand).Shape) > 1, \
            f"El recorte AA anuló el asiento NBD1/Lateral{hand}"
        assert contact_area(doc.getObject("NBD2"+hand).Shape,
                            doc.getObject("Lateral"+hand).Shape) > 1, \
            f"El recorte AA anuló el asiento NBD2{hand}/Lateral{hand}"
    pletinas.montar(add, side(672, 3817, -14 * MM), ANGLE, side, MM,
                    (doc.F1, doc.F2, f3))
    # Los largueros se crean después de las cuñas; abrir sus alojamientos aquí
    # evita invadir EM2 y el corredor longitudinal de varilla.
    for key in ("EM1", "EM2", "PletinaMotor1", "PletinaMotor2"):
        if doc.NBD1.Shape.BoundBox.intersect(doc.getObject(key).Shape.BoundBox):
            doc.NBD1.Shape = doc.NBD1.Shape.cut(doc.getObject(key).Shape).removeSplitter()
    assert doc.NBD1.Shape.isValid() and len(doc.NBD1.Shape.Solids) == 1, \
        "La mejilla deja de ser una pieza enteriza"
    # Ajustar el canto de las cuadernas al ancho interior que varía a lo
    # largo de los 3 mm de espesor. No se modifica la bancada ni sus cajas.
    apoyos = [doc.NBU,doc.LateralI,doc.LateralD,doc.RefuerzoI,doc.RefuerzoD,
              doc.NBD2I,doc.NBD2D]
    for cuaderna in (doc.F1,doc.F2,doc.F3):
        forma = cuaderna.Shape
        for apoyo in apoyos:
            if forma.BoundBox.intersect(apoyo.Shape.BoundBox):
                forma = forma.cut(apoyo.Shape)
        cuerpo,*virutas = sorted(forma.Solids,key=lambda s:s.Volume,reverse=True)
        assert all(s.Volume < .01 for s in virutas), cuaderna.Name
        cuaderna.Shape = cuerpo.removeSplitter()
    section_normal = App.Vector(math.cos(ANGLE),0,math.sin(ANGLE))

    def section(shape, offset):
        curves = shape.slice(section_normal, offset)
        if not curves:
            curves = shape.slice(section_normal, offset+.001) or \
                shape.slice(section_normal, offset-.001)
        return Part.makeCompound(curves) if curves else Part.Shape()

    for station in (930, 935, 940):
        section_offset = (station-1768)*MM
        for hand in "ID":
            lateral_section = section(
                doc.getObject("Lateral"+hand).Shape, section_offset)
            nbd1_section = section(doc.NBD1.Shape, section_offset)
            assert not lateral_section.isNull() and not nbd1_section.isNull(), (
                "Falta sección lateral/NBD1", station, hand)
            gap = lateral_section.distToShape(nbd1_section)[0]
            profile_contact = lateral_section.common(nbd1_section).Length
            assert gap < .05 and profile_contact > .1, (
                "NBD1 no cierra contra el costado", station, hand,
                gap, profile_contact)
    radio(doc, group, add)
    import cuadernas
    cuadernas.instalar(doc,group)

    def swept_parts(shape, displacement):
        parts = []
        for solid in shape.Solids or [shape]:
            parts.append(solid.copy())
            end = solid.copy()
            end.translate(displacement)
            parts.append(end)
            for face in solid.Faces:
                prism = face.extrude(displacement)
                if not prism.isNull() and prism.isValid():
                    parts.extend(s for s in prism.Solids if s.Volume > .001)
        return parts

    # La cubierta se eleva 30 mm y luego avanza 10 mm por la normal de F5.
    # Rebajar sólo su borde local contra el volumen barrido deja libres F5,
    # F11 y los costados sin tocar el piso ni su asiento.
    cover = doc.Cabina.Shape
    lift = App.Vector(0, 0, 30)
    def sweep_overlaps(box, displacement, other):
        values = (box.XMin, box.XMax, box.YMin, box.YMax, box.ZMin, box.ZMax,
                  other.XMin, other.XMax, other.YMin, other.YMax,
                  other.ZMin, other.ZMax)
        if not all(math.isfinite(value) for value in values):
            return False
        return not (box.XMin + min(0, displacement.x) > other.XMax or
                    box.XMax + max(0, displacement.x) < other.XMin or
                    box.YMin + min(0, displacement.y) > other.YMax or
                    box.YMax + max(0, displacement.y) < other.YMin or
                    box.ZMin + min(0, displacement.z) > other.ZMax or
                    box.ZMax + max(0, displacement.z) < other.ZMin)

    normal = max(doc.F5.Shape.Faces, key=lambda face: face.Area).normalAt(0, 0)
    if normal.x > 0:
        normal = -normal
    for obstacle in group.Group:
        if obstacle.Name in ("Cabina", "PisoCabina", "F6", "F7"):
            continue
        if not sweep_overlaps(obstacle.Shape.BoundBox, -lift, cover.BoundBox):
            continue
        for cutter in swept_parts(obstacle.Shape, -lift):
            if cutter.isNull() or not cutter.isValid():
                continue
            if sweep_overlaps(cutter.BoundBox, App.Vector(), cover.BoundBox) and \
                    cover.common(cutter).Volume > .001:
                cover = cover.cut(cutter)
    solids = sorted(cover.Solids, key=lambda solid: solid.Volume, reverse=True)
    scraps = solids[1:]
    assert solids and sum(solid.Volume for solid in scraps) < 40
    cover = solids[0]
    assert cover.isValid() and cover.Volume > 0
    assert cover.BoundBox.ZMax == doc.Cabina.Shape.BoundBox.ZMax
    doc.Cabina.Shape = cover
    doc.Cabina.Label = "Cabina · borde local con holgura de extracción"
    from ajuste_cabina import ajustar
    ajustar(doc)
    from cascaron_frontal import cerrar_flancos
    cerrar_flancos(doc, secciones_proa, side, MM, ANGLE)
    doc.recompute()
    return group


def radio(doc, group, add):
    """Montaje de radio propuesto, en neutro, accesible desde el asiento alar."""
    import FreeCAD as App
    import Part
    V = App.Vector
    # Longitud, anchura, altura del cuerpo. Ejes y orejas son propuestas de montaje.
    servos = [("Gas","CS238MG",185,-12,29,13,30,177,-24),
              ("Direccion","DS329MG",260,11,32.5,17,34.5,269,-1),
              ("Profundidad","DS329MG",260,-11,32.5,17,34.5,269,-23)]
    components = {obj.Name:obj for obj in group.Group}
    def box(x,y,z,l,w,h):
        return Part.makeBox(l,w,h,V(x,y,z))

    # Huecos de instalación, no piezas de corte ni masas para calcular el CG.
    for key, label, origin, dimensions in [
        ("ReservaLiPoRX", "Gens Ace LiPo 2S1P 2400 mAh 7,4 V RX JST-SYP",
         (5,-17.5,64), (97,35,23)),
        ("ReservaFC", "SpeedyBee F405 WING MINI con pines", (108,-18,63), (52,38,32)),
        ("ReservaUSB", "SpeedyBee USB-C remoto de canto", (210,5,54), (23,18,42)),
        ("ReservaRX", "RadioMaster XR1-2400", (210,-19,65), (24,17,9)),
    ]:
        obj = add(key, "Reserva · " + label, box(*origin,*dimensions), (.32,.65,.62))
        if obj.ViewObject:
            obj.ViewObject.Transparency = 50
    def line(a,b,r):
        d = b-a
        return Part.makeCylinder(r,d.Length,a,d)
    def wire(points):
        return Part.makePolygon(points + points[:1])
    def inner(x,z):
        u = 1768 + (x*math.cos(ANGLE)+z*math.sin(ANGLE))/MM
        return half_width(u)-3
    def transverse(x0,x1,z0,z1,hand=0):
        # Caras contra el costado: seguir sus quiebres de ancho en la estación.
        xs = [x0]+[side(u,4105)[0]-(z0-(u-1768)*MM*math.sin(ANGLE))*math.tan(ANGLE)
                   for u,*_ in SIDES]+[x1]
        profiles = []
        for x in sorted({x for x in xs if x0<=x<=x1}):
            pts = []
            for z,edge in [(z0,0),(z0,1),(z1,1),(z1,0)]:
                w = inner(x,z)-.1
                y = hand*(w-3+3*edge) if hand else w*(2*edge-1)
                pts.append(V(x,y,z))
            profiles.append(wire(pts))
        return Part.makeLoft(profiles,True,True)
    def cut(name,shape):
        obj = components[name]
        if obj.Shape.BoundBox.intersect(shape.BoundBox):
            obj.Shape = obj.Shape.cut(shape)

    pins = {}
    for entries, label, x0, x1 in [(servos[:1],"Gas",162,208),(servos[1:],"Cola",235,285)]:
        tray = transverse(x0,x1,62,65)
        for key,model,x,y,l,w,h,px,py in entries:
            case = box(x-l/2,y-w/2,58,l,w,h)
            # Dos orejas planas virtuales: pilotos a transferir del servo adquirido.
            ears = box(x-l/2-3,y-w/2,60,l+6,w,2)
            add("ServoFus"+key,model+" · "+key,case.fuse(ears).removeSplitter(),(.27,.31,.35))
            tray = tray.cut(box(x-l/2-.5,y-w/2-.5,61,l+1,w+1,5))
            hub = Part.makeCylinder(3,4,V(px,y,54))
            arm = box(px-2,min(y,py),54,4,abs(py-y),2)
            eye = Part.makeCylinder(2,2,V(px,py,54))
            bore = Part.makeCylinder(.85,4,V(px,py,53))
            add("BrazoFus"+key,"Brazo "+key+" · R12",hub.fuse(arm).fuse(eye).cut(bore),
                (.35,.39,.42))
            pins[key] = V(px,py,52.5)
        add("BaseRadio"+label,"Bandeja "+label+" · abedul 3 mm",tray)
        for sign,hand in [(-1,"I"),(1,"D")]:
            add("ApoyoRadio"+label+hand,"Listón soporte de bandeja "+label+" "+hand,
                transverse(x0,x1,65,71,sign))

    gas = pins["Gas"]
    # El extremo de proa sólo establece una línea de presentación al carburador.
    nose = V(-200,-24,16)
    gas_wire = line(gas,nose,.6)
    guide_a = gas + (nose-gas)*.10
    guide_b = gas + (nose-gas)*.88
    conduit = line(guide_a,guide_b,1.5).cut(line(guide_a,guide_b,.9))
    add("CamisaGas","Camisa flexible Ø3/1,8",conduit,(.79,.78,.69))
    support = transverse(132,135,43,54).common(box(131,-40,42,6,19,14))
    add("GuiaRadioGas","Anclaje de camisa a babor · abedul 3 mm",
        support.cut(line(guide_a,guide_b,1.55)))
    for name in ("F3","F2"):
        cut(name,line(guide_a,guide_b,1.7))
    def servo_pin(p):
        return line(p,V(p.x,p.y,56.2),.75)
    add("VarillaFusGas","Gas · alambre Ø1,2; extremo ajustable",gas_wire.fuse(servo_pin(gas)),
        (.60,.61,.62))

    rudder = pins["Direccion"]
    elevator = pins["Profundidad"]
    junction = V(635,-2,61)
    rudder_pin = V(868,17,39)
    branches = [V(861,sign*30,68) for sign in (-1,1)]
    def pushrod(a,b,start,end):
        # Camisa rígida de carbono con terminales de acero: una envolvente móvil.
        return line(a,b,1).fuse(line(a+(b-a)*start,a+(b-a)*end,2.5))
    rudder_link = pushrod(rudder,rudder_pin,.07,.91).fuse(servo_pin(rudder))
    rudder_link = rudder_link.fuse(line(rudder_pin,V(868,17,43.2),.75))
    add("VarillaFusDireccion","Dirección · empujador con terminales M2",rudder_link,(.38,.4,.42))
    elevator_link = pushrod(elevator,junction,.07,.98).fuse(servo_pin(elevator))
    for p in branches:
        sign = 1 if p.y>0 else -1
        elevator_link = elevator_link.fuse(pushrod(junction,p,.05,.78))
        elevator_link = elevator_link.fuse(line(p,V(p.x,sign*33.3,p.z),.75))
    add("VarillaFusProfundidad","Profundidad · bifurcación Y y dos terminales M2",
        elevator_link,(.38,.4,.42))
    from cuadernas_guias import crear
    pasos = [line(rudder,rudder_pin,4.5),line(elevator,junction,4.5)]
    for x,key in [(435,"Media"),(556,"Trasera")]:
        add("GuiaRadio"+key, f"Cuaderna guía {key.lower()} · abedul 3 mm",
            crear(doc,x,pasos))
    for sign,hand,p in zip((-1,1),"ID",branches):
        cut("Lateral"+hand,line(junction,p,4.5))
        yz = sign*32
        # Pieza vertical: pasador junto al eje y lengüeta dentro del elevador.
        pts = [V(x,yz-1,z) for x,z in
               [(859,66),(864,66),(878,80),(878,84),(869,84),(869,78),(859,70)]]
        horn = Part.Face(wire(pts)).extrude(V(0,2,0))
        hole = line(V(861,yz-2,68),V(861,yz+2,68),.85)
        horn = horn.cut(hole)
        cut("Elev"+hand,horn)
        add("HornFusElev"+hand,"Horn profundidad "+hand+" · contrachapado 2 mm",horn)
    cut("LateralD",line(rudder,rudder_pin,4.5))
    # Montantes del alzado MK. Las camisas y empujadores son del rediseño:
    # usar el mismo Ø9 de las guías al transferir su paso a la madera.
    for puesto,u,high,low in (("Medio",4553,3549,4046),("Trasero",5499,3585,3991)):
        for sign,hand in ((-1,"I"),(1,"D")):
            caras = []
            for estacion in (u-2.5/MM,u+2.5/MM):
                interior = half_width(estacion)-3
                caras.append(wire([V(*side(estacion,v,sign*y)) for y,v in
                                  ((interior,high),(interior,low),
                                   (interior-3,low),(interior-3,high))]))
            shape = Part.makeLoft(caras,True,True)
            for paso in pasos:
                if shape.BoundBox.intersect(paso.BoundBox):
                    shape = shape.cut(paso)
            piezas = sorted(shape.Solids,key=lambda s:s.CenterOfMass.z)
            for tramo,solido in zip(("",) if len(piezas)==1 else ("Inf","Sup"),piezas,strict=True):
                add("Montante"+puesto+hand+tramo,
                    f"Montante {puesto.lower()} {hand} {tramo} · balsa 3×5",solido)
    points = [V(x,y,41) for x,y in
              [(866,19),(871,19),(885,4),(885,.8),(876,.8),(876,4),(866,15)]]
    horn = Part.Face(wire(points)).extrude(V(0,0,2))
    horn = horn.cut(line(V(868,17,40),V(868,17,44),.85))
    cut("Timon",horn)
    add("HornFusTimon","Horn dirección · contrachapado 2 mm",horn)


def export():
    dest = Path(__file__).resolve().parents[1] / "laser" / "fuselaje"
    dest.mkdir(parents=True, exist_ok=True)
    # Eje horizontal del SVG = veta recomendada: cuerda del fuselaje o luz SPL.
    sheets = {
        "contrachapado_3mm": [("refuerzo_" + h, [(u * MM, v * MM) for u, v in DOUBLER])
                              for h in ("I", "D")],
        "balsa_2mm": [("piso_cabina", [((u - 925) * MM, s * (half_width(u) - 5))
                                        for u, s in [(925,-1),(1730,-1),(1730,1),(925,1)]])],
        "balsa_1p5mm": [("SPL_" + side_id, SPL) for side_id in
                        ("I_superior", "I_inferior", "D_superior", "D_inferior")],
    }
    for material, pieces in sheets.items():
        svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg")
        offset, max_width = 3, 0
        for label, points in pieces:
            xs, ys = zip(*points)
            xy = [(x - min(xs) + 3, y - min(ys) + offset) for x, y in points]
            d = "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in xy) + " Z"
            ET.SubElement(svg, "path", id=label, d=d, fill="none", stroke="black",
                          attrib={"stroke-width": "0.1"})
            max_width = max(max_width, max(xs) - min(xs))
            offset += max(ys) - min(ys) + 3
        w, h = math.ceil(max_width + 6), math.ceil(offset)
        svg.attrib.update(width=f"{w}mm", height=f"{h}mm", viewBox=f"0 0 {w} {h}")
        ET.indent(svg)
        ET.ElementTree(svg).write(dest / f"patron_{material}.svg", encoding="utf-8",
                                  xml_declaration=True)


if __name__ == "__main__":
    export()
