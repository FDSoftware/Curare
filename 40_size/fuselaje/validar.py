"""Ejecutar con el Python de FreeCAD; no guarda documentos."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re
import sys
import math
from itertools import combinations
from importlib.util import spec_from_file_location, module_from_spec

import FreeCAD as App
import Part
from fuselaje import ANGLE, build, side, MM, galga_tanque, half_width
from despiece import face2d, generate, sections
import pletinas as p


def comprobar_reservas(group):
    reservas = [o for o in group.Group if o.Name.startswith("Reserva")]
    assert {o.Name for o in reservas} == {"ReservaFC","ReservaLiPoRX","ReservaUSB","ReservaRX"}
    pack = group.Document.getObject("ReservaLiPoRX")
    assert "gens ace" in pack.Label.casefold() and "2400" in pack.Label
    b = pack.Shape.BoundBox
    assert (b.XLength,b.YLength,b.ZLength) == (97,35,23)
    for etiqueta in ("F405 WING MINI", "XR1-2400", "Gens Ace"):
        assert sum(etiqueta.casefold() in o.Label.casefold() for o in group.Group) == 1, etiqueta
    for obj in reservas:
        b = obj.Shape.BoundBox
        # Barrido recto desde debajo del asiento hasta la posición final, ala retirada.
        paso = Part.makeBox(b.XLength,b.YLength,b.ZMax+30,App.Vector(b.XMin,b.YMin,-30))
        vecinos = [o for o in group.Group if o != obj and paso.BoundBox.intersect(o.Shape.BoundBox)]
        for otro in vecinos:
            assert paso.common(otro.Shape).Volume < .001, (obj.Name,otro.Name)
        distancia, nombre = min((obj.Shape.distToShape(o.Shape)[0],o.Name)
                                for o in group.Group if o != obj)
        print(obj.Name, "paso libre; vecino más próximo:", nombre, round(distancia,2), "mm")
    return reservas


def comprobar_cola(doc):
    from fuselaje import ANHEDRAL, TAIL

    def shape(key):
        return doc.getObject(key).Shape
    for puesto in ("Medio","Trasero"):
        for hand in "ID":
            nombre = "Montante"+puesto+hand
            lateral = shape("Lateral"+hand)
            piezas = [o.Shape for o in doc.FuselajeEmpenaje.Group if o.Name.startswith(nombre)]
            assert len(piezas)==(2 if nombre=="MontanteTraseroD" else 1), nombre
            for montante in piezas:
                assert len(montante.Solids)==1 and montante.isValid(), nombre
                area = sum(f.common(g).Area for f in montante.Faces for g in lateral.Faces
                           if f.BoundBox.intersect(g.BoundBox))
                assert area > 35 and montante.common(lateral).Volume < .001, (nombre,area)
                for vecino in ("VarillaFusDireccion","VarillaFusProfundidad"):
                    assert montante.distToShape(shape(vecino))[0] > 1.9, (nombre,vecino)
    # En la versión sin remates estos cuatro puntos del alzado eran aire.
    for key,u,v in [("V4",7100,2885),("TB1",6400,3553),("TB2",6680,4050),
                    ("CierreCola",6835,3740)]:
        solid = shape(key)
        assert solid.isValid() and len(solid.Solids)==1, key
        assert solid.isInside(App.Vector(*side(u,v)),1e-6,False), key
    for a,neighbors in [("V4",["V1","V3"]),("TB1",["F11","LateralI","LateralD","V2","V3"]),
                        ("TB2",["F12","V3"]),("CierreCola",["LateralD","TB1","V3"])]:
        for b in neighbors:
            assert shape(a).distToShape(shape(b))[0]<.001, (a,b)
    for a in ("TB1","TB2","CierreCola","V4"):
        for obj in doc.FuselajeEmpenaje.Group:
            if obj.Name != a and shape(a).BoundBox.intersect(obj.Shape.BoundBox):
                assert abs(shape(a).common(obj.Shape).Volume)<.001, (a,obj.Name)
    pivot = App.Vector(*side(6871,4112))
    axis = App.Vector(*side(7043,2920))-pivot
    for angle in range(-30,31,5):
        rudder = shape("Timon").copy()
        rudder.rotate(pivot,axis,angle)
        for key in ("V3","V4","TB2","CierreCola","ElevI","ElevD"):
            assert rudder.distToShape(shape(key))[0]>.9, (angle,key)
    for sign,hand in [(-1,"I"),(1,"D")]:
        hinge = [App.Vector(*side(5952+1253-row[2],3656+row[0]*math.sin(ANHEDRAL),
                                 sign*row[0]*MM*math.cos(ANHEDRAL)))
                 for row in (TAIL[1],TAIL[4])]
        for angle in (-25,0,25):
            elev = shape("Elev"+hand).copy()
            elev.rotate(hinge[0],hinge[1]-hinge[0],angle)
            for key in ("TB1","TB2","CierreCola","V3"):
                assert elev.distToShape(shape(key))[0]>4.9, (hand,angle,key)
    print("Cola: cuatro puntos con madera; uniones, pasos y timón de −30° a +30° verificados")


def partes_barridas(shape, displacement):
    """Extremos y prismas de cada cara, envolvente BRep exacta de traslación."""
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


def comprobar_extraccion_cabina(doc, group):
    mobile_names = ("Cabina", "PisoCabina", "F6", "F7")
    mobile = [(name, doc.getObject(name).Shape) for name in mobile_names]
    fixed = [obj for obj in group.Group if obj.Name not in mobile_names]
    for name, shape in mobile:
        for obstacle in fixed:
            if shape.BoundBox.intersect(obstacle.Shape.BoundBox):
                overlap = shape.common(obstacle.Shape).Volume
                assert overlap < .001, (
                    "penetración en reposo", name, obstacle.Name, overlap,
                    shape.common(obstacle.Shape).BoundBox)
    for index, name in enumerate(mobile_names):
        for other in mobile_names[index + 1:]:
            overlap = doc.getObject(name).Shape.common(
                doc.getObject(other).Shape).Volume
            assert overlap < .001, ("componentes móviles en reposo", name,
                                    other, overlap)

    f5_face = max(doc.F5.Shape.Faces, key=lambda face: face.Area)
    forward = f5_face.normalAt(0, 0)
    if forward.x > 0:
        forward = -forward
    segments = (("elevación", App.Vector(0, 0, 30), 60),
                ("avance según F5", forward * 10, 20))
    origin = App.Vector()
    current = origin
    for label, displacement, count in segments:
        sweeps = {}
        starts = {}
        for name, base in mobile:
            start = base.copy()
            start.translate(current)
            starts[name] = start
            sweeps[name] = partes_barridas(start, displacement)
        for name, _ in mobile:
            for obstacle in fixed:
                if not starts[name].BoundBox.intersect(obstacle.Shape.BoundBox):
                    continue
                for part in sweeps[name]:
                    if not part.BoundBox.intersect(obstacle.Shape.BoundBox):
                        continue
                    overlap = part.common(obstacle.Shape).Volume
                    assert overlap < .001, (
                        "barrido continuo", label, name, obstacle.Name,
                        overlap, part.common(obstacle.Shape).BoundBox)
        for step in range(count + 1):
            pose = current + displacement * (step / count)
            for name, base in mobile:
                moved = base.copy()
                moved.translate(pose)
                for obstacle in fixed:
                    if not moved.BoundBox.intersect(obstacle.Shape.BoundBox):
                        continue
                    overlap = moved.common(obstacle.Shape).Volume
                    assert overlap < .001, (
                        "paso muestreado", label, step, name, obstacle.Name,
                        overlap, moved.common(obstacle.Shape).BoundBox)
        current = current + displacement

    minimum_gap, nearest = float("inf"), None
    for name, base in mobile:
        moved = base.copy()
        moved.translate(current)
        for obstacle in fixed:
            gap = moved.distToShape(obstacle.Shape)[0]
            if gap < minimum_gap:
                minimum_gap, nearest = gap, (name, obstacle.Name)
    assert minimum_gap > .5, ("conjunto no separado al final", minimum_gap, nearest)
    print("Cabina desmontable: 30 mm verticales + 10 mm sobre normal F5; "
          "82 poses muestreadas y barridos BRep sin penetración; "
          "luz final", round(minimum_gap, 2), "mm", nearest)


def comprobar_contacto_cunas(doc):
    def contact_area(a,b):
        return sum(f.common(g).Area for f in a.Faces for g in b.Faces
                   if f.BoundBox.intersect(g.BoundBox))

    ala_dir = Path(__file__).resolve().parents[1]/"ala"
    sys.path.insert(0, str(ala_dir))
    spec = spec_from_file_location("ala_curare_cunas", ala_dir/"ala.py")
    ala = module_from_spec(spec)
    spec.loader.exec_module(ala)
    ala.build(doc)
    support = doc.NBD3.Shape
    f3_volume = support.common(doc.F3.Shape).Volume
    leading_volumes = tuple(
        support.common(doc.getObject(key+hand).Shape).Volume
        for key in ("BordeAtaque","FalsoAtaque") for hand in "ID")
    f3_gap = support.distToShape(doc.F3.Shape)[0]
    bounds = support.optimalBoundingBox(False)
    skin_volumes, skin_areas, nbd2_areas = [], [], []
    for hand in "ID":
        skin = doc.getObject("PielInferior"+hand).Shape
        overlap = support.common(skin).Volume
        skin_volumes.append(overlap)
        area = 0.0
        for face in support.Faces:
            if face.Area < 1:
                continue
            u0,u1,v0,v1 = face.ParameterRange
            normal = face.normalAt((u0+u1)/2,(v0+v1)/2)
            if normal.z < .5:
                continue
            points = [face.valueAt(u0+(u1-u0)*fu,v0+(v1-v0)*fv)
                      for fu,fv in ((.25,.25),(.75,.25),(.25,.75),(.75,.75))]
            if all(Part.Vertex(point).distToShape(skin)[0] < 1e-5
                   for point in points):
                area += face.Area
        skin_areas.append(area)
        nbd2_areas.append(contact_area(
            support, doc.getObject("NBD2"+hand).Shape))
    print("NBD3 bruto real X×Y×Z",
          tuple(round(v,3) for v in
                (bounds.XLength,bounds.YLength,bounds.ZLength)),"mm")
    print("NBD3 volumen",round(support.Volume,3),"mm³;",
          len(support.Solids),"sólido(s)")
    print("NBD3/F3 cruce",round(f3_volume,6),"mm³; luz",
          round(f3_gap,3),"mm")
    print("NBD3/PielInferior I/D cruce",
          tuple(round(v,6) for v in skin_volumes),"mm³; área coincidente",
          tuple(round(v,3) for v in skin_areas),"mm²")
    print("NBD3/NBD2 I/D área de asiento",
          tuple(round(v,3) for v in nbd2_areas),"mm²")
    print("NBD3/BA y falso ataque cruce",
          tuple(round(v,6) for v in leading_volumes),"mm³")
    assert f3_volume < .001
    assert max(skin_volumes) < .001 and min(skin_areas) > 1
    assert min(nbd2_areas) > 1
    assert max(leading_volumes) < .001


def comprobar_proa_cabina(doc):
    group = doc.FuselajeEmpenaje
    floor = doc.PisoCabina.Shape
    def contact(a, b):
        return sum(x.common(y).Area for x in a.Faces for y in b.Faces
                   if x.BoundBox.intersect(y.BoundBox))
    def extents(shape, axes):
        points = [vertex.Point for vertex in shape.Vertexes]
        return tuple(max(point.dot(axis) for point in points) -
                     min(point.dot(axis) for point in points) for axis in axes)
    longitudinal = App.Vector(math.cos(ANGLE), 0, math.sin(ANGLE))
    vertical = App.Vector(-math.sin(ANGLE), 0, math.cos(ANGLE))
    def rail_extents(shape, hand):
        sign = -1 if hand == "I" else 1
        def center(u):
            xdatum = (u - 1768) * MM
            x = xdatum / math.cos(ANGLE) - 12 * math.tan(ANGLE)
            y = sign * (half_width(u) - 3 - 4.1)
            return App.Vector(x, y, 10)
        along = center(1700) - center(955)
        along.normalize()
        across = vertical.cross(along)
        across.normalize()
        return extents(shape, (along, across, vertical))
    def flat_rail_extents(shape, hand):
        sign = -1 if hand == "I" else 1
        def center(u):
            xdatum = (u - 1768) * MM
            x = xdatum / math.cos(ANGLE) - 12 * math.tan(ANGLE)
            y = sign * (half_width(u) - 3 - 4.1)
            return App.Vector(x, y, 10)
        along = center(1700) - center(955)
        along.normalize()
        across = App.Vector(0, 0, 1).cross(along)
        across.normalize()
        return extents(shape, (along, across, App.Vector(0, 0, 1)))
    for key in ("NBD1", "F9", "F10", "ApoyoPisoI", "ApoyoPisoD",
                "ApoyoFondoI", "ApoyoFondoD"):
        obj = doc.getObject(key)
        assert obj and obj.Shape.isValid() and obj.Shape.Solids, key
        assert all(solid.isValid() and solid.Volume > 0 for solid in obj.Shape.Solids), key

    block = doc.NBD1.Shape
    assert len(block.Solids) == 1 and block.Volume > 0
    for hand in "ID":
        for key in ("Lateral" + hand, "F1", "F2", "NBU", "EM1", "EM2"):
            assert block.common(doc.getObject(key).Shape).Volume < .001, ("NBD1", hand, key)
    gas = Part.makeCylinder(1.1, 379, App.Vector(-200, -24, 16),
                            App.Vector(1, 0, .096).normalize())
    assert block.common(gas).Volume < .001, "NBD1 gas lane Y=-24"
    for key in ("CamisaGas", "VarillaFusGas"):
        assert block.common(doc.getObject(key).Shape).Volume < .001, (
            "NBD1 paso de gas", key)
    outer_probe = Part.makeCylinder(1.1, 379, App.Vector(-200, 24, 16),
                                    App.Vector(1, 0, .096).normalize())
    assert block.common(outer_probe).Volume > 1, "ranura exterior de gas"
    for u, bottom in ((600, 4045), (900, 4230)):
        assert block.isInside(App.Vector(*side(u, bottom-35, 0)), 1e-6, False), (
            "NBD1 ancho completo sin canal central", u)
    lower_front = App.Vector(*side(942, 4238, 0))
    lower_rear = App.Vector(*side(942, 4238, 0))
    assert abs(lower_front.z-lower_rear.z) < .06, "perfil inferior NBD1/NBD2"
    print("NBD1", "asientos y canal Y=-24 verificados")
    for hand in "ID":
        rail = doc.getObject("ApoyoPiso" + hand).Shape
        assert floor.distToShape(rail)[0] < .001
        assert floor.common(rail).Volume < .001
        seat_area = contact(floor, rail)
        assert seat_area > 100, ("seat contact", hand, seat_area)
        side_area = contact(rail, doc.getObject("Lateral" + hand).Shape)
        doubler_area = contact(rail, doc.getObject("Refuerzo" + hand).Shape)
        print("ApoyoPiso", hand, "contactos costado/refuerzo",
              round(side_area, 2), round(doubler_area, 2), "mm²")
        assert side_area > 0 or doubler_area > 0, ("ApoyoPiso flotante", hand)
        size = rail_extents(rail, hand)
        assert all(a <= b for a, b in zip(size, (130, 10, 6))), (
            "bruto ApoyoPiso 130×10×6", hand, size)
        print("ApoyoPiso", hand, "caja local", tuple(round(x, 2) for x in size))
        assert floor.common(doc.getObject("Lateral" + hand).Shape).Volume < .001
        # El piso se levanta sin atravesar ni arrastrar los apoyos fijos.
        lifted = floor.copy()
        lifted.translate(App.Vector(0, 0, 1))
        assert lifted.common(rail).Volume < .001

    tren_dir = Path(__file__).resolve().parents[1] / "tren"
    sys.path.insert(0, str(tren_dir))
    import nariz
    import tren
    rails = nariz.montar_soportes(doc)
    for hand in "ID":
        for key in ("Lateral" + hand, "F1", "F2"):
            area = contact(block, doc.getObject(key).Shape)
            print("NBD1", hand, key, "asiento", round(area, 2), "mm²")
            assert area > 0, ("NBD1 sin asiento", hand, key)
        nbd2 = doc.getObject("NBD2"+hand).Shape
        nbd2_area = contact(block, nbd2)
        assert block.distToShape(nbd2)[0] < .01 and nbd2_area > 1, (
            "NBD1/NBD2 perfil continuo", hand, nbd2_area)
        print("NBD1/NBD2", hand, "asiento", round(nbd2_area,2),"mm²")
        support = doc.getObject("ApoyoFondo" + hand).Shape
        reinforcement = doc.getObject("Refuerzo" + hand).Shape
        assert support.common(reinforcement).Volume < .001, (
            "ApoyoFondo atraviesa Refuerzo", hand)
        reinforcement_area = contact(support, reinforcement)
        assert reinforcement_area > 100, ("ApoyoFondo sin asiento reforzado", hand)
        print("ApoyoFondo", hand, "asiento Refuerzo",
              round(reinforcement_area, 2), "mm²")
        size = flat_rail_extents(support, hand)
        assert all(a <= b for a, b in zip(size, (130, 10, 6))), (
            "bruto ApoyoFondo 130×10×6", hand, size)
        print("ApoyoFondo", hand, "caja local", tuple(round(x, 2) for x in size))
    for key in ("F9", "F10"):
        panel = doc.getObject(key).Shape
        b = panel.BoundBox
        assert len(panel.Solids) == 1, (key, len(panel.Solids))
        assert abs(b.ZMin - 12) < .001 and abs(b.ZMax - 14) < .001, (key, b)
        assert b.ZMin - 9.5 >= 2.5, (key, "margen sobre rueda/clips")
        stock = face2d(sections(panel, App.Vector(0, 0, 1),
                                App.Vector(1, 0, 0), App.Vector(0, 1, 0)))
        stock = stock.extrude(App.Vector(0, 0, 2))
        stock.translate(App.Vector(0, 0, 12))
        residual = panel.cut(stock).Volume
        print(key, "pérdida tras extruir contorno", residual,
              "BBoxes", panel.BoundBox, stock.BoundBox)
        assert residual < .001, (key, "contorno SVG pierde material")
        for hand in "ID":
            assert panel.common(doc.getObject("Lateral" + hand).Shape).Volume < .001
            assert panel.common(doc.getObject("NBD2" + hand).Shape).Volume < .001
            assert doc.NBD1.Shape.common(panel).Volume < .001
            reinforcement = doc.getObject("Refuerzo" + hand).Shape
            overlap = panel.common(reinforcement).Volume
            gap = panel.distToShape(reinforcement)[0]
            assert overlap < .001 and gap >= .49, (key, hand, overlap, gap)
        for key2 in ("EM1", "EM2"):
            assert panel.common(doc.getObject(key2).Shape).Volume < .001
        support_area = 0
        for hand in "ID":
            support = doc.getObject("ApoyoFondo" + hand).Shape
            assert panel.common(support).Volume < .001
            area = contact(panel, support)
            assert area > 0, (key, "sin asiento", hand)
            support_area += area
        for rail in rails:
            volume = panel.common(rail.Shape).Volume
            assert volume < .001, (key, rail.Name, volume)
        galga = galga_tanque()
        tank_gap = panel.distToShape(galga)[0]
        em2_gap = panel.distToShape(doc.EM2.Shape)[0]
        assert tank_gap > 6.4 and panel.common(galga).Volume < .001, (key, tank_gap)
        assert em2_gap > 1.3, (key, em2_gap)
        print(key, "Z=12…14; asiento apoyos", round(support_area, 2),
              "mm²; luz EM2/galga", round(em2_gap, 2), round(tank_gap, 2), "mm")
    assert contact(doc.F9.Shape, doc.F10.Shape) > 100, "F9/F10 sin continuidad de asiento"
    for key, frame in (("F9", "F2"), ("F10", "F3")):
        assert doc.getObject(key).Shape.common(doc.getObject(frame).Shape).Volume < .001
    b = doc.NBD1.Shape.BoundBox
    print("NBD1 bruto real X×Y×Z",
          tuple(round(v, 2) for v in (b.XLength,b.YLength,b.ZLength)), "mm")
    for angle in range(0, 91, 5):
        gear = tren.formas(angle)
        for name, shape in gear.items():
            for key in ("F9", "F10", "ApoyoFondoI", "ApoyoFondoD",
                        "NBD1"):
                part = doc.getObject(key).Shape
                assert part.common(shape).Volume < .001, (
                    "kit 19 poses", angle, name, key)
    clips = [obj for obj in group.Group if obj.Name.startswith("TuercaClipNariz")]
    assert len(clips) == 4
    for clip in clips:
        assert clip.Shape.BoundBox.ZMax <= 9.5
        for key in ("F9", "F10", "ApoyoFondoI", "ApoyoFondoD"):
            assert clip.Shape.common(doc.getObject(key).Shape).Volume < .001, (
                clip.Name, key)
    print("Kit nariz EFLG330: fondos, apoyos y NBD1 libres en 19 poses")
    cabin = Part.makeCompound([doc.Cabina.Shape, floor,
                               doc.F6.Shape, doc.F7.Shape])
    fixed = [("F2", doc.F2.Shape), ("F5", doc.F5.Shape),
             ("LateralI", doc.LateralI.Shape), ("LateralD", doc.LateralD.Shape)]
    for name, obj in fixed:
        overlap = cabin.common(obj).Volume
        print("cabina/fijo", name, round(overlap, 3), "mm³")
        assert overlap < .001, ("Cabina en reposo", name, overlap)
    assert len(doc.Cabina.Shape.Solids) == 1
    comprobar_extraccion_cabina(doc, group)
    print("Proa/cabina: NBD1 pieza única; F9/F10 y piso/apoyos válidos")


def main():
    doc = App.newDocument("ValidacionFuselaje")
    group = build(doc)
    if "--cuñas" in sys.argv:
        comprobar_contacto_cunas(doc)
        App.closeDocument(doc.Name)
        return
    comprobar_proa_cabina(doc)
    if "--proa" in sys.argv:
        App.closeDocument(doc.Name)
        return
    if "--cola" in sys.argv:
        comprobar_cola(doc)
        App.closeDocument(doc.Name)
        return
    reservas = comprobar_reservas(group)
    if "--reservas" in sys.argv:
        App.closeDocument(doc.Name)
        return
    comprobar_cola(doc)
    for obj in group.Group:
        assert obj.Shape.isValid() and obj.Shape.Solids and obj.Shape.Volume > 0, obj.Name
        assert (len(obj.Shape.Solids) == 1 or obj.Name in ("F9", "F10")
                or obj.Name.startswith(("CarrilNariz", "TuercaNariz", "TornilloNariz"))), obj.Name
    # La salida de dirección existe sólo en el lateral D.
    for prefix in ["Refuerzo", "Estab", "S15", "Elev"] + [f"S{i}" for i in range(5, 12)]:
        left, right = [doc.getObject(prefix + h).Shape for h in ("I", "D")]
        assert abs(left.Volume - right.Volume) < .01, prefix
        assert abs(left.BoundBox.YMin + right.BoundBox.YMax) < .01, prefix
    # La ranura de los dos costados debe estar vacía incluso en las estaciones de nervio.
    for h in ("I", "D"):
        wall = doc.getObject("Lateral" + h).Shape
        for key in ["Estab", "S5", "S6", "S7"]:
            assert wall.common(doc.getObject(key + h).Shape).Volume < .001, key
    def clear(a,b):
        sa,sb = (doc.getObject(k).Shape for k in (a,b))
        if sa.BoundBox.intersect(sb.BoundBox):
            assert abs(sa.common(sb).Volume) < .001, (a,b)
    for cuaderna,tipo_apoyo in ((doc.F1,"Lateral"),(doc.F2,"Lateral"),(doc.F3,"Refuerzo")):
        for hand in "ID":
            for madera in ("Lateral","Refuerzo","NBD2"):
                clear(cuaderna.Name,madera+hand)
            madera = doc.getObject(tipo_apoyo+hand).Shape
            area = sum(f.common(g).Area for f in cuaderna.Shape.Faces for g in madera.Faces
                       if f.BoundBox.intersect(g.BoundBox))
            assert area > 50,(cuaderna.Name,tipo_apoyo+hand,area)
        clear(cuaderna.Name,"NBU")
    centros = []
    for numero in (1, 2):
        obj = doc.getObject(f"PletinaMotor{numero}")
        apoyo = doc.getObject(f"EM{numero}")
        assert apoyo and len(apoyo.Shape.Solids) == 1 and apoyo.Shape.isValid()
        chapa = obj.Shape.copy()
        chapa.Placement = App.Placement()
        b = chapa.BoundBox
        assert math.dist((b.XLength,b.YLength,b.ZLength), (p.LARGO,p.ESPESOR,p.ANCHO)) < .001
        cilindros = [f.Surface for f in chapa.Faces if isinstance(f.Surface, Part.Cylinder)]
        assert len(cilindros) == 2
        for c,x in zip(sorted(cilindros,key=lambda c:c.Center.x), (-p.PASO/2,p.PASO/2)):
            assert abs(c.Center.x-x) < .001 and abs(abs(c.Center.z-b.Center.z)-p.DESFASE) < .001
            assert abs(c.Radius*2-p.DIAMETRO) < .001 and abs(abs(c.Axis.y)-1) < .001
        volumen = p.ESPESOR*(p.LARGO*p.ANCHO-2*math.pi*(p.DIAMETRO/2)**2)
        assert abs(chapa.Volume-volumen) < .001
        asiento = min(obj.Shape.Faces, key=lambda f: obj.Placement.inverse().multVec(f.CenterOfMass).y)
        area = asiento.common(apoyo.Shape).Area
        assert abs(area-volumen/p.ESPESOR) < .001, (apoyo.Name,area)
        taladros = [f.Surface for f in apoyo.Shape.Faces if isinstance(f.Surface,Part.Cylinder)]
        assert len(taladros) == 2
        for c in cilindros:
            centro = obj.Placement.multVec(c.Center)
            eje = obj.Placement.Rotation.multVec(c.Axis)
            assert any(abs(t.Radius-c.Radius)<.001 and eje.cross(t.Axis).Length<.001
                       and (centro-t.Center).cross(eje).Length<.001 for t in taladros)
        contactos = []
        for marco in (doc.F1,doc.F2,doc.F3):
            caras = [f.common(apoyo.Shape).Area for f in marco.Shape.Faces]
            assert sum(a>.001 for a in caras)==4, (marco.Name,caras)
            contactos.append(round(sum(caras),2))
        galga = galga_tanque()
        luz = apoyo.Shape.distToShape(galga)[0]
        assert luz > .5 and apoyo.Shape.common(galga).Volume < .001
        print(apoyo.Name,"asiento",round(area,2),"mm²; F1/F2/F3",contactos,
              "mm²; galga tanque / camisa / varilla (mm):",round(luz,2),
              *(round(apoyo.Shape.distToShape(o.Shape)[0],2) for o in (doc.CamisaGas,doc.VarillaFusGas)))
        medio = (cilindros[0].Center + cilindros[1].Center) * .5
        centros.append(obj.Shape.Placement.multVec(medio))
        for otro in group.Group:
            if otro != obj:
                clear(obj.Name,otro.Name)
            if otro != apoyo:
                clear(apoyo.Name,otro.Name)
    assert centros[0].z > centros[1].z and abs((centros[0]-centros[1]).Length-p.ENTRE_FILAS) < .001
    assert abs(doc.PletinaMotor1.Shape.distToShape(doc.PletinaMotor2.Shape)[0]-37) < .001
    radio = [o for o in group.Group if o.Name.startswith(("ServoFus","BrazoFus","BaseRadio",
             "ApoyoRadio","GuiaRadio","VarillaFus","HornFus","CamisaGas"))]
    assert len(radio)==22
    assert sum("CS238MG" in o.Label for o in group.Group)==1
    assert sum("DS329MG" in o.Label for o in group.Group)==2
    for i,obj in enumerate(radio):
        for other in [o for o in group.Group if o not in radio] + radio[:i]:
            clear(obj.Name,other.Name)
    def fit(a,b,expected):
        distance = doc.getObject(a).Shape.distToShape(doc.getObject(b).Shape)[0]
        assert abs(distance-expected)<.005, (a,b,distance)
    for key,base in [("Gas","Gas"),("Direccion","Cola"),("Profundidad","Cola")]:
        fit("ServoFus"+key,"BaseRadio"+base,0)
        fit("ServoFus"+key,"BrazoFus"+key,0)
        fit("BrazoFus"+key,"VarillaFus"+key,.1)
    fit("CamisaGas","VarillaFusGas",.3)
    for name,link,mobile in [("ElevI","Profundidad","ElevI"),("ElevD","Profundidad","ElevD"),
                             ("Timon","Direccion","Timon")]:
        fit("HornFus"+name,"VarillaFus"+link,.1)
        fit("HornFus"+name,mobile,0)
    for a,b in combinations(["V1","V2","V3","V4","V51","V52","V53","Timon"],2):
        clear(a,b)
    brace = doc.getObject("LlaveCola").Shape
    mirrored = brace.mirror(App.Vector(0,0,0),App.Vector(0,1,0))
    assert abs(brace.common(mirrored).Volume-brace.Volume)<.001
    for hand in "ID":
        for name in ["Estab","Lateral","ListonSup","ListonInf"]+[f"S{i}" for i in range(5,12)]:
            clear("LlaveCola",name+hand)
        for name in ("S5","S6"):
            assert brace.distToShape(doc.getObject(name+hand).Shape)[0] < .001
        for letter in "ABC":
            clear("F8"+letter,"Lateral"+hand)
            clear("F8"+letter,"F4")
    generate(doc,check=True)
    sheets = Path(__file__).resolve().parents[1] / "laser" / "fuselaje"
    # (cantidad, anchura, alto) envolventes de cada pieza, mm, redondeadas a 0,1 mm.
    expected = {"patron_balsa_1p5mm": (4, 271.6, 142.1),
                "patron_balsa_2mm": (1, 136.3, 61.1),
                "patron_contrachapado_3mm": (2, 222.3, 91.6)}
    for name, (qty, width, height) in expected.items():
        svg = ET.parse(sheets / (name + ".svg")).getroot()
        w, h = [float(svg.attrib[k].removesuffix("mm")) for k in ("width", "height")]
        assert list(map(float, svg.attrib["viewBox"].split())) == [0, 0, w, h]
        faces = []
        for path in svg:
            d = path.attrib["d"]
            assert d.startswith("M ") and d.endswith(" Z")
            xy = re.findall(r"([\d.]+),([\d.]+)", d)
            points = [App.Vector(float(x), float(y), 0) for x, y in xy]
            face = Part.Face(Part.makePolygon(points + points[:1]))
            box = face.BoundBox
            assert face.isValid() and face.Area > 0
            assert box.XMin > 0 and box.XMax < w and box.YMin > 0 and box.YMax < h
            assert abs(box.XLength - width) < .1 and abs(box.YLength - height) < .1, name
            assert all(face.distToShape(previous)[0] >= 2.99 for previous in faces)
            faces.append(face)
        assert len(faces) == qty
        print(name, qty, "contornos válidos")
    for name, qty in (("diseno_galga_NBD1_1mm",2),
                      ("diseno_galga_NBD3_1mm",2)):
        svg = ET.parse(sheets/(name+".svg")).getroot()
        assert len(svg)==qty,(name,len(svg))
        ids = {group.attrib["id"] for group in svg}
        assert ids == ({"NBD1_babor","NBD1_estribor"} if "NBD1" in name
                       else {"NBD3_banda","NBD3_centro"}), (name,ids)
        print(name, qty, "perfiles de trabajo")
    print(len(group.Group), "sólidos válidos; simetría, llave de cola, F8 y ranuras verificadas")
    if "--ala" in sys.argv:
        def coincident_face_area(solid, surface, min_normal_z=None):
            area = 0.0
            for face in solid.Faces:
                if face.Area < 1:
                    continue
                u0,u1,v0,v1 = face.ParameterRange
                normal = face.normalAt((u0+u1)/2,(v0+v1)/2)
                if min_normal_z is not None and normal.z < min_normal_z:
                    continue
                points = [face.valueAt(u0+(u1-u0)*fu,v0+(v1-v0)*fv)
                          for fu,fv in ((.25,.25),(.75,.25),(.25,.75),(.75,.75))]
                if all(Part.Vertex(point).distToShape(surface)[0] < 1e-5
                       for point in points):
                    area += face.Area
            return area
        def shared_face_area(a,b):
            return sum(f.common(g).Area for f in a.Faces for g in b.Faces
                       if f.BoundBox.intersect(g.BoundBox))

        ala_dir = Path(__file__).resolve().parents[1]/"ala"
        sys.path.insert(0, str(ala_dir))
        spec = spec_from_file_location("ala_curare",ala_dir/"ala.py")
        ala = module_from_spec(spec)
        spec.loader.exec_module(ala)
        ala.build(doc)
        ala_parts = [obj for obj in doc.Objects
                     if obj.isDerivedFrom("Part::Feature") and obj not in group.Group]
        spec = spec_from_file_location("mandos_curare",Path(__file__).resolve().parents[1]/"mandos"/"mandos.py")
        mandos = module_from_spec(spec)
        spec.loader.exec_module(mandos)
        mandos.build(doc)
        external = [obj for obj in doc.Objects if obj.isDerivedFrom("Part::Feature") and obj not in group.Group]
        support = doc.NBD3.Shape
        assert len(support.Solids)==1 and support.isValid()
        b = support.optimalBoundingBox(False)
        ys = [vertex.Point.y for vertex in support.Vertexes]
        assert min(ys) < -30 and max(ys) > 30, (min(ys),max(ys))
        wood_areas, skin_areas = [], []
        for hand in "ID":
            nbd2 = doc.getObject("NBD2"+hand).Shape
            assert support.distToShape(nbd2)[0]<.01
            assert support.common(nbd2).Volume<.001
            wood_area = shared_face_area(support,nbd2)
            assert wood_area>1, (hand,wood_area)
            wood_areas.append(wood_area)
            skin = doc.getObject("PielInferior"+hand).Shape
            seat_area = coincident_face_area(support,skin,.5)
            assert seat_area>1 and support.common(skin).Volume<.001, (hand,seat_area)
            skin_areas.append(seat_area)
            for key in ("BordeAtaque","FalsoAtaque"):
                intersection = support.common(doc.getObject(key+hand).Shape)
                assert intersection.Volume<.001, (hand,key,intersection.Volume)
            f3_overlap = support.common(doc.getObject("F3").Shape).Volume
            assert f3_overlap<.001, (hand,"NBD3/F3",f3_overlap)
        tank_gap = support.distToShape(galga_tanque())[0]
        calado = ala.calado_tren()
        calado_i = calado.mirror(App.Vector(),App.Vector(0,1,0))
        gear_gap = min(support.distToShape(calado)[0],
                       support.distToShape(calado_i)[0])
        assert tank_gap>.5 and support.common(calado).Volume<.001
        assert support.common(calado_i).Volume<.001
        wires = support.slice(App.Vector(0,1,0),0)
        pts = [vertex.Point for wire in wires for vertex in wire.Vertexes]
        assert pts
        dims = (max(p.x for p in pts)-min(p.x for p in pts),
                max(p.z for p in pts)-min(p.z for p in pts))
        print("NBD3 único", "bruto X×Y×Z",
              tuple(round(v,2) for v in (b.XLength,b.YLength,b.ZLength)),
              "mm; contacto NBD2 I/D",tuple(round(v,2) for v in wood_areas),
              "mm²; intradós I/D",tuple(round(v,2) for v in skin_areas),
              "mm²; luz F3",round(support.distToShape(doc.F3.Shape)[0],3),
              "mm; galga tanque",round(tank_gap,2),"mm; tren",
              round(gear_gap,2),"mm; sección central X×Z",
              tuple(round(v,2) for v in dims))
        pivot, axis = App.Vector(-5,0,0), App.Vector(0,1,0)
        supports = [(support,support.optimalBoundingBox(False))]
        def wedge_collision(angle, shift, drop=0):
            for part in ala_parts:
                moving = part.Shape.copy()
                moving.rotate(pivot,axis,angle)
                moving.translate(App.Vector(shift,0,-drop))
                for support,box in supports:
                    if moving.BoundBox.intersect(box):
                        if moving.common(support).Volume>.001:
                            return part.Name
            return None
        rotation_only = wedge_collision(1,0)
        print("NBD3: giro 1° sin traslación",
              "interfiere con "+rotation_only if rotation_only else "libre")
        for step in range(11):
            collision = wedge_collision(step/10,step)
            assert collision is None, (step/10,step,collision)
        for step in range(1,11):
            angle = 1 + step/10
            shift = 10 + step*2.5
            collision = wedge_collision(angle,shift)
            assert collision is None, (angle,shift,collision)
        for step in range(1,11):
            angle = 2 + step/10
            shift = 35 + step
            collision = wedge_collision(angle,shift)
            assert collision is None, (angle,shift,collision)
        for drop in range(1,35):
            collision = wedge_collision(3,45,drop)
            assert collision is None, (3,45,drop,collision)
        print("Desmontaje NBD3 completo: 0→1°/+10, 1→2°/+35, "
              "2→3°/+45 y bajada Z=−34; sin penetración")
        for obj in radio + reservas:
            for other in external:
                clear(obj.Name,other.Name)
        connectors = [o for o in external if "Conector" in o.Name]
        assert len(connectors)==4
        gap = min(obj.Shape.distToShape(c.Shape)[0] for obj in radio for c in connectors)
        print("Radio de fuselaje / cuatro conectores alares:",round(gap,2),"mm mínimos en neutro")
        for hand in "ID":
            for a,b in [("F12","WC4Centro"+hand),("F3","TetonHaya"+hand)]:
                clear(a,b)
            for name in ("Lateral"+hand,"Refuerzo"+hand,"ApoyoF8","F8A","F8B","F8C"):
                for other in external:
                    clear(name,other.Name)
            skin = doc.getObject("PielSuperior"+hand).Shape
            for name,low,high in [("Lateral",.30,.38),("Refuerzo",.22,.27)]:
                gap = doc.getObject(name+hand).Shape.distToShape(skin)[0]
                assert low < gap < high, (name,hand,gap)
                print(name,"/ piel superior",hand,"holgura",round(gap,3),"mm")
            for name in ("F8A","F8B","F8C","ApoyoF8"):
                # El eje de cada semiala atraviesa su alojamiento independiente.
                probe=Part.makeCylinder(2,30,App.Vector(308,12 if hand=="D" else -12,-2))
                assert probe.common(doc.getObject(name).Shape).Volume < .001
            saddle = doc.getObject("ApoyoF8").Shape
            gap = saddle.distToShape(doc.getObject("WC4Centro"+hand).Shape)[0]
            assert .07 < gap < .17, (hand,gap)
            print("Apoyo F8/WC4",hand,"holgura",round(gap,3),"mm")
        print("Ala integrada: tetones, asiento, WC4 y F8 sin penetración")
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    main()
