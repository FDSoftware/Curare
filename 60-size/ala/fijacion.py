"""Ala al fuselaje: dos tetones y dos M4. Coordenadas del ala nivelada."""
import math
from xml.etree import ElementTree as ET

import FreeCAD as App
import Part

from ala.generar import ESTACIONES, GIRO_PANEL, PENDIENTE_EJE_EN_MESA
from ala.montaje import frente, salida

V = App.Vector
X, Y = V(1, 0, 0), V(0, 1, 0)
XM = (ESTACIONES[0][0]-434.639)*25.4/72
YM = 12
YT = 18.25
ZT = YT*math.tan(math.radians(GIRO_PANEL)-math.atan(PENDIENTE_EJE_EN_MESA))
ANG = math.radians(GIRO_PANEL)
COLORES = {"FijacionAla": "b97836", "ReceptorF8": "deaa64", "HerrajesF8": "678092"}
# Puente de tres chapas de 3 mm. Las orejas entran en el refuerzo y el costado.
F8 = [(-12,-24), (-6,-24), (-6,-31), (6,-31), (6,-24), (12,-24),
      (12,24), (6,24), (6,31), (-6,31), (-6,24), (-12,24)]


def identificar(obj, nombre):
    for prefijo, detalle in (("TornilloM4", "Nailon M4 × 25 · paso 0,7"),
                             ("TuercaM4", "Cuadrada M4 · 7 × 7 × 3,2"),
                             ("ArandelaM4", "Ø9/4,3 × 0,8"),
                             ("TetonHaya", "Haya Ø6 × 80"),
                             ("SoporteTeton", "Abedul 4 × 3 mm"),
                             ("LenguetaM4", "Abedul 3 mm"),
                             ("F8", "Abedul 3 mm"),
                             ("ApoyoF8", "Taco 16 × 44 × 10 mm")):
        if nombre.startswith(prefijo):
            obj.Label = f"{nombre} · {detalle}"
            return


def _perfil(contorno, z):
    puntos = [V(x, y, z) for x, y in contorno]
    return Part.makePolygon(puntos+puntos[:1])


def _contornos(z):
    # La normal de W3 sigue el diedro; los bloques y el asiento son horizontales.
    def estacion(y):
        return y*math.cos(ANG)+z*math.sin(ANG)
    w = (36.5-z*math.sin(ANG))/math.cos(ANG)
    lengua = [(210, 0), (salida(estacion(0)), 0), (salida(36.5), w),
              (193, w), (193, 3), (210, 3)]
    a, b = YT-6, YT+6
    taco = [(frente(estacion(a)), a), (38, a), (38, 3), (55, 3),
            (55, w), (38, w), (38, b), (frente(estacion(b)), b)]
    return lengua, taco


def paso(radio):
    return Part.makeCylinder(radio, 90, V(-32, YT, ZT), X)


def piezas():
    """Piezas de las semialas, receptor del fuselaje y herrajes independientes."""
    def bloque(i, z, alto):
        return Part.makeLoft([_perfil(_contornos(h)[i], h) for h in (z, z+alto)], True, True)

    def cil(r, z, largo):
        return Part.makeCylinder(r, largo, V(XM, YM, z))

    def par(p):
        return {n+m: f if m == "D" else f.mirror(V(), Y) for n, f in p.items() for m in "DI"}

    taladro = cil(2.25, -2, 26)
    panel = par({
        "LenguetaM4": bloque(0, -1, 3).cut(taladro),
        "SoporteTeton": bloque(1, ZT-6, 12).cut(paso(3.05)),
        "TetonHaya": Part.makeCylinder(3, 80, V(-29, YT, ZT), X),
    })
    asiento = Part.makeBox(16, 44, 10, V(XM-8, -22, 2))
    receptor = {"ApoyoF8": asiento}
    for i, letra in enumerate("ABC"):
        receptor["F8"+letra] = Part.Face(_perfil([(XM+x, y) for x, y in F8], 12+3*i)).extrude(V(0,0,3))
    cajera = Part.makeBox(7.2, 7.2, 5, V(XM-3.6, YM-3.6, 17))
    for n, forma in receptor.items():
        corte = cajera if n == "F8C" else taladro
        receptor[n] = forma.cut(corte).cut(corte.mirror(V(), Y))
    cabeza = cil(3.6, -4.6, 2.8).cut(Part.makeBox(8, 1, 1.2, V(XM-4, YM-.5, -4.7)))
    herrajes = par({
        "TornilloM4": cabeza.fuse(cil(2, -1.8, 25)),
        "ArandelaM4": cil(4.5, -1.8, .8).cut(cil(2.15, -2, 1.2)),
        "TuercaM4": Part.makeBox(7, 7, 3.2, V(XM-3.5, YM-3.5, 18)).cut(cil(2, 17, 5)),
    })
    return panel, receptor, herrajes


def perforar(pieza, mano, incidencia):
    corte = paso(3.05)
    if mano == "I":
        corte = corte.mirror(V(), Y)
    corte.Placement = incidencia*corte.Placement
    return pieza.cut(corte)


def ajustar(fus, ala, incidencia):
    for mano in "ID":
        corte = paso(3.2)
        if mano == "I":
            corte = corte.mirror(V(), Y)
        corte.Placement = incidencia*corte.Placement
        for n in ("F2a", "F2b"):
            fus[n] = fus[n].cut(corte)
        for n in ("Costado"+mano, "Refuerzo"+mano):
            for k in ("F8A", "F8B", "F8C"):
                fus[n] = fus[n].cut(ala[k])
            fus[n] = fus[n].removeSplitter()


def verificar(p, incidencia):
    def contacto(a, b, minimo):
        area = Part.makeCompound(p[a].Faces).common(Part.makeCompound(p[b].Faces)).Area
        assert area > minimo, (a, b, area)
    for mano in "ID":
        for n in ("Raiz", "W3", "Salida"):
            contacto("LenguetaM4"+mano, n+mano, 45)
        for n in ("Raiz", "W3", "FalsoAtaque"):
            contacto("SoporteTeton"+mano, n+mano, 80)
        for n in ("Costado", "Refuerzo"):
            contacto(n+mano, "F8A", 10)
        contacto("LenguetaM4"+mano, "ApoyoF8", 300)
        contacto("LenguetaM4"+mano, "ArandelaM4"+mano, 45)
        contacto("ArandelaM4"+mano, "TornilloM4"+mano, 20)
        contacto("F8B", "TuercaM4"+mano, 30)
        for n in ("F2a", "F2b"):
            assert abs(p["TetonHaya"+mano].distToShape(p[n])[0]-.2) < .001, n
        tornillo = p["TornilloM4"+mano]
        assert abs(tornillo.distToShape(p["F8B"])[0]-.25) < .001
        assert tornillo.distToShape(p["TuercaM4"+mano])[0] < .001
        # Paso Ø11 para la cabeza y el destornillador desde el intradós.
        acceso = Part.makeCylinder(5.5, 45, V(XM, YM if mano == "D" else -YM, -46))
        acceso.Placement = incidencia*acceso.Placement
        for n, forma in p.items():
            if not n.startswith(("TornilloM4", "ArandelaM4")) and acceso.BoundBox.intersect(forma.BoundBox):
                assert acceso.common(forma).Volume < .001, n
    for a, b in (("ApoyoF8", "F8A"), ("F8A", "F8B"), ("F8B", "F8C")):
        contacto(a, b, 600)


def plantilla(destino):
    """Chapas planas de 3 mm. Dar los biseles de las lengüetas tras el corte."""
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="192mm", height="203mm",
                     viewBox="0 0 192 203", fill="none", stroke="black", **{"stroke-width":".1"})
    for i, nombre in enumerate(("F8A", "F8B", "F8C")):
        g = ET.SubElement(svg, "g", id=nombre, transform=f"translate({16+i*29} 35)")
        ET.SubElement(g, "polygon", points=" ".join(f"{x},{y}" for x,y in F8))
        for y in (-YM, YM):
            if i == 2:
                ET.SubElement(g, "rect", x="-3.6", y=str(y-3.6), width="7.2", height="7.2")
            else:
                ET.SubElement(g, "circle", cx="0", cy=str(y), r="2.25")
    for i, mano in enumerate("DI"):
        g = ET.SubElement(svg, "g", id="LenguetaM4"+mano, transform=f"translate(-103 {4+43*i})")
        ET.SubElement(g, "polygon", points=" ".join(f"{x:.5f},{y:.5f}" for x,y in _contornos(-1)[0]))
        ET.SubElement(g, "circle", cx=f"{XM:.5f}", cy=str(YM), r="2.25")
        for capa in range(4):
            fila, col = divmod(4*i+capa, 3)
            g = ET.SubElement(svg, "g", id=f"SoporteTeton{mano}{capa+1}",
                              transform=f"translate({7+63*col} {86+38*fila})")
            taco = _contornos(ZT-6+3*capa)[1]
            ET.SubElement(g, "polygon", points=" ".join(f"{x:.5f},{y:.5f}" for x,y in taco))
    ET.indent(svg)
    ET.ElementTree(svg).write(destino/"fijacion_ala.svg", encoding="utf-8", xml_declaration=True)
