"""SVG de fabricación nominal: secciones y desarrollos del mismo BRep de build(doc)."""
from collections import defaultdict
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import FreeCAD as App
import Part
from fuselaje import ANGLE, ANHEDRAL, MM, SIDES, build, side

DEST = Path(__file__).resolve().parents[1] / "laser" / "fuselaje"
V = App.Vector
AX = V(math.cos(ANGLE), 0, math.sin(ANGLE))
UP = V(-math.sin(ANGLE), 0, math.cos(ANGLE))
Y = V(0,1,0)
X = V(1,0,0)


def flatten(wire, to_xy):
    # Se conservan los vértices lineales y se limitan las flechas de arcos y elipses.
    points = wire.discretize(Deflection=.008)
    xy = [to_xy(p) for p in points]
    if math.dist(xy[0],xy[-1]) < 1e-5:
        xy.pop()
    return xy


def face2d(loops):
    wires = []
    for loop in loops:
        points = [V(x,y,0) for x,y in loop]
        wires.append(Part.makePolygon(points + points[:1]))
    return Part.makeFace(wires, "Part::FaceMakerBullseye")


def sections(shape, normal, axis1, axis2):
    values = [v.Point.dot(normal) for v in shape.Vertexes]
    wires = shape.slice(normal, (min(values)+max(values))/2)
    contours = [flatten(w, lambda p: (p.dot(axis1), p.dot(axis2))) for w in wires]
    if not contours:
        raise ValueError("Sección de corte vacía")
    return contours


def section_at(shape, normal, offset, axis1, axis2):
    wires = shape.slice(normal, offset)
    contours = [flatten(w, lambda p: (p.dot(axis1), p.dot(axis2))) for w in wires]
    if not contours:
        raise ValueError("Sección de corte vacía")
    return contours


def bruto_bisel(obj):
    """Envolvente de las dos caras en el tablero; al biselar sólo se quita madera."""
    a,b,n = obj.LaserAxis1,obj.LaserAxis2,obj.LaserNormal
    vertices = [v.Point for v in obj.Shape.Vertexes]
    points = sorted({(p.dot(a),p.dot(b)) for p in vertices})

    def mitad(secuencia):
        hull = []
        for x,y in secuencia:
            while len(hull)>=2:
                (x0,y0),(x1,y1) = hull[-2:]
                if (x1-x0)*(y-y0)-(y1-y0)*(x-x0)>1e-7:
                    break
                hull.pop()
            hull.append((x,y))
        return hull[:-1]

    contorno = mitad(points)+mitad(reversed(points))
    nivel = min(v.dot(n) for v in vertices)
    base = [a*x+b*y+n*nivel for x,y in contorno]
    bruto = Part.Face(Part.makePolygon(base+base[:1])).extrude(n*3)
    assert obj.Shape.cut(bruto).Volume < .001, f"{obj.Name}: falta madera para el bisel"
    return [contorno]


def sides(shape, sign):
    """Desarrollo de las caras regladas por su superficie media, no simple alzado."""
    offset, strips = 0, []
    for (u,w,*_), (u2,w2,*_) in zip(SIDES,SIDES[1:]):
        a = V(*side(u,4105,sign*(w*MM-1.5)))
        b = V(*side(u2,4105,sign*(w2*MM-1.5)))
        along = b-a
        length = along.Length
        along.normalize()
        p = [a-UP*60,b-UP*60,b+UP*200,a+UP*200]
        cutter = Part.Face(Part.makePolygon(p+p[:1]))
        for face in shape.common(cutter).Faces:
            loops = [flatten(wire, lambda q: (offset+(q-a).dot(along), q.dot(UP)))
                     for wire in face.Wires]
            strips.append(face2d(loops))
        offset += length
    developed = strips[0].multiFuse(strips[1:]).removeSplitter()
    if len(developed.Faces) != 1:
        raise ValueError("Desarrollo lateral discontinuo")
    # Empalme a bisel de 36 mm (12:1 en balsa de 3). X en el tablero, desde F1.
    halves = []
    for x0, x1 in [(0,756), (720,offset+.01)]:
        rect = [(x0,-100),(x1,-100),(x1,200),(x0,200)]
        part = developed.common(face2d([rect]))
        halves.append(part)
    overlap = developed.common(face2d([[(720,-100),(756,-100),(756,200),(720,200)]])).Area
    union_area = sum(half.Area for half in halves)-overlap
    assert overlap>0 and abs(union_area-developed.Area)<.001, (union_area,developed.Area)
    return [[flatten(w,lambda p:(p.x,p.y)) for w in half.Wires] for half in halves]


def jobs(doc):
    items = defaultdict(dict)
    def get(key):
        return doc.getObject(key).Shape
    def section(material,key,normal,axis1,axis2):
        items[material][key] = sections(get(key),normal,axis1,axis2)
    for sign, hand in [(-1,"I"),(1,"D")]:
        for label, loops in zip(("proa","cola"), sides(get("Lateral"+hand), sign)):
            items["balsa_3mm"]["Lateral"+hand+"_"+label] = loops
        for i in range(5,12):
            section("balsa_2p5mm", f"S{i}{hand}", Y, AX, UP)
        # E1/E2: proyección de la fibra neutra, desarrollo en el plano inclinado.
        span = Y*(sign*math.cos(ANHEDRAL)) - UP*math.sin(ANHEDRAL)
        section("balsa_12mm","Elev"+hand,AX.cross(span),span,AX)
    for i in range(1,5):
        section("abedul_3mm",f"F{i}",AX,Y,UP)
    section("abedul_3mm","LlaveCola",AX,Y,UP)
    p = doc.F5
    section("abedul_3mm","F5",p.LaserNormal,p.LaserAxis1,p.LaserAxis2)
    for name in ("F9", "F10"):
        section("balsa_2mm", name, V(0,0,1), X, Y)
    items["galga_NBD1_1mm"]["NBD1_babor"] = section_at(
        get("NBD1"), Y, -24, AX, UP)
    items["galga_NBD1_1mm"]["NBD1_estribor"] = section_at(
        get("NBD1"), Y, 24, AX, UP)
    for p in (doc.F6,doc.F7):
        items["balsa_3mm"][p.Name] = bruto_bisel(p)
    for letter in "ABC":
        section("abedul_3mm","F8"+letter,V(0,0,1),X,Y)
    section("abedul_12mm","ApoyoF8",V(0,0,1),X,Y)
    items["galga_NBD3_1mm"]["NBD3_banda"] = section_at(
        get("NBD3"),Y,30,X,V(0,0,1))
    items["galga_NBD3_1mm"]["NBD3_centro"] = section_at(
        get("NBD3"),Y,0,X,V(0,0,1))
    for name in ("BaseRadioGas","BaseRadioCola"):
        section("abedul_3mm",name,V(0,0,1),X,Y)
    section("abedul_3mm","GuiaRadioGas",X,Y,V(0,0,1))
    from cuadernas_guias import contornos_laser
    for guia in (doc.GuiaRadioMedia,doc.GuiaRadioTrasera):
        items["abedul_3mm"][guia.Name] = contornos_laser(guia)
    for hand in "ID":
        section("abedul_2mm","HornFusElev"+hand,Y,X,V(0,0,1))
    section("abedul_2mm","HornFusTimon",V(0,0,1),X,Y)
    for label, thickness in [("V1",10),("V2",9),("V3",9),("V4",9),
                              ("V51",7),("V52",7),("V53",7),("Timon",6)]:
        # El timón se lija después de cortar la silueta central.
        section(f"balsa_{thickness}mm",label,Y,AX,UP)
    # Galga del perfil central de TB2 para tallar el taco, no una chapa del avión.
    items["galga_TB2_1p5mm"]["GalgaTB2"] = sections(get("TB2"),Y,AX,UP)
    return items


def render(pieces):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg")
    width, offset = 0, 3
    for name, loops in pieces.items():
        face = face2d(loops)
        assert len(face.Faces)==1 and face.isValid() and face.Area>0, name
        box = face.BoundBox
        group = ET.SubElement(svg,"g",id=name)
        decimales = 6 if name in ("GuiaRadioMedia", "GuiaRadioTrasera") else 3
        for index, loop in enumerate(loops):
            xy = [(x-box.XMin+3,y-box.YMin+offset) for x,y in loop]
            d = "M "+" L ".join(f"{x:.{decimales}f},{y:.{decimales}f}" for x,y in xy)+" Z"
            ET.SubElement(group,"path",id=f"{name}_{index+1}",d=d,fill="none",
                          stroke="black",attrib={"stroke-width":"0.1"})
        width = max(width,box.XLength)
        offset += box.YLength+3
    w,h = math.ceil(width+6), math.ceil(offset)
    svg.attrib.update(width=f"{w}mm",height=f"{h}mm",viewBox=f"0 0 {w} {h}")
    ET.indent(svg)
    return ET.tostring(svg,encoding="utf-8",xml_declaration=True)


def generate(doc, check=False):
    for material, pieces in jobs(doc).items():
        data = render(pieces)
        path = DEST / f"diseno_{material}.svg"
        if check:
            assert data == path.read_bytes(), f"SVG difiere del CAD: {path.name}"
        else:
            path.write_bytes(data)
        print(path.name,len(pieces),"piezas")


if __name__=="__main__":
    doc = App.newDocument()
    build(doc)
    generate(doc)
    App.closeDocument(doc.Name)
