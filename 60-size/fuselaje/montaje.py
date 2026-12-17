"""Hybrid, hojas 1/3/5. Coordenadas del alzado en mm; origen en el frente W3."""
from pathlib import Path
from xml.etree import ElementTree

import FreeCAD as App
import Part

from trazados import contorno

V = App.Vector
R = App.Rotation
P = App.Placement
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
X0, Z0 = 410.03, 839.89
PLATO = P(V(96.19-X0, 0, Z0-789.02), R(-2, -3, -90))


def _svg(nombre):
    raiz = ElementTree.parse(Path(__file__).with_name(nombre + ".svg"))
    return {g.get("id"): g for g in raiz.findall("{*}g")}


def _cara(grupo, punto):
    bordes = [contorno(path, punto) for path in grupo.findall("{*}path")]
    cara = Part.makeFace(bordes, "Part::FaceMakerBullseye")
    assert cara.isValid() and len(cara.Faces) == 1 and len(cara.Wires) == len(bordes)
    return cara


def _banda(signo, fuera, dentro):
    # Planta de hoja 1: generatrices exteriores en las estaciones de F0/F2/F3.
    # Espesor medido transversalmente. Se prolonga 5 mm para cortar los extremos.
    curvas = [
        [(90, 29.47), (195, 35.48), (300, 38.88), (405.36, 39.22)],
        [(405.36, 39.22), (508.04, 39.56), (610.71, 37.28), (713.28, 32.40)],
        [(713.28, 32.40), (931.40, 23.78), (1149.49, 14.65), (1373, 5)],
    ]
    def punto(par, margen):
        return V(par[0]-X0, signo*(par[1]-margen), -50)
    aristas = []
    for trazos, a, b in ((curvas, fuera, dentro), ([c[::-1] for c in curvas[::-1]], dentro, fuera)):
        for c in trazos:
            curva = Part.BezierCurve()
            curva.setPoles([punto(p, a) for p in c])
            aristas.append(curva.toShape())
        extremo = trazos[-1][-1]
        aristas.append(Part.makeLine(punto(extremo, a), punto(extremo, b)))
    return Part.Face(Part.Wire(aristas)).extrude(Z*250)


def estructura():
    costados, ref, marcos = map(_svg, ("costados", "refuerzos", "cuadernas"))
    marcos["F4"] = _svg("F4")["F4"]
    piezas = {}
    for mano, s in (("I", -1), ("D", 1)):
        # Volver al registro del alzado por el vértice del asiento de ala.
        for g, dx, dy, margen, espesor in (
            (costados["Costado"+mano], 90.41, 699.63 if s < 0 else 533.63, 0, 5),
            (ref["Refuerzo"+mano], 182.32, 717.70 if s < 0 else 575.12, 5, 3),
        ):
            plano = _cara(g, lambda x, y: V(x+dx-X0, 0, Z0-y-dy))
            piezas[g.get("id")] = plano.extrude(Y*(50*s)).common(_banda(s, margen, margen+espesor))
    soporte = _cara(ref["SoporteTren"], lambda x, y: V(x-706.105+204.95-X0, 67.746-y, Z0-820.36))
    piezas["SoporteTren"] = soporte.extrude(Z*3)
    # Ajustar 0,03 mm por canto a la planta curva, sin escalar las seis ventanas.
    def punto_bandeja(x, y):
        return V(x-614.962+488.74-X0, 42.693-y, Z0-758.34)
    def canto(x, y):
        p = punto_bandeja(x, y)
        p.y += -.03 if p.y > 0 else .03
        return p
    borde, *ventanas = marcos["Bandeja"].findall("{*}path")
    bandeja = Part.makeFace([contorno(borde, canto)] + [contorno(w, punto_bandeja) for w in ventanas],
                            "Part::FaceMakerBullseye")
    piezas["Bandeja"] = bandeja.extrude(Z*3)

    # Cara de plantilla, centro de registro, estación X, altura, giro.
    # F1 y F2 son dos láminas de 3 mm. Sus pestañas entran en el costado y el refuerzo.
    datos = [
        ("F0", 597.642, 138.15, 99.69, Z0-789.02, R(-2, -3, 0)),
        ("F1a", 39.58, 136.57, 208.18, Z0-818.86, R(-2, -3, 0)),
        ("F1b", 369.58, 136.57, 208.18, Z0-818.86, R(-2, -3, 0)),
        ("F2a", 25.422, 45.186, 387.55, .85, R(Y, 12.94)),
        ("F2b", 355.422, 45.186, 387.55, .85, R(Y, 12.94)),
        ("F3", 172.815, 132.65, 714.78, Z0-819.45, R()),
        ("F4", 20, 60.48, 1080.45, Z0-790.37, R()),
    ]
    for nombre, u, v, x, z, giro in datos:
        plano = _cara(marcos[nombre], lambda a, b: V(0, a-u, v-b) if nombre in ("F0", "F4")
                      else V(0, b-v, a-u))
        offset = {"a": -3, "b": 0}.get(nombre[-1], -1.5)
        solido = plano.extrude(X*3)
        solido.Placement = P(V(x-X0, 0, z), giro) * P(X*offset, R())
        piezas[nombre] = solido
    return piezas


def complementos():
    """Piezas de presentación deducidas de planta y alzado, sin aplanar para corte."""
    def loft(secciones):
        perfiles = []
        for x, yz in secciones:
            puntos = [V(x-X0, y, Z0-v) for y, v in yz]
            perfiles.append(Part.makePolygon(puntos+puntos[:1]))
        return Part.makeLoft(perfiles, True, True)

    def panel(datos, espesor):
        return loft([(x, [(-b, v), (b, v), (b, v+espesor), (-b, v+espesor)])
                     for x, b, v in datos])

    piezas = {
        "TapaProa": panel([(98, 29.9, 751), (150, 32.6, 731), (213, 35, 713)], 8),
        "FondoProa": panel([(210, 35, 853.1), (360, 39, 858.66), (437, 39, 861.5)], 5),
        # Seguir el canto recto del costado, sin redondear la estación intermedia.
        "FondoCola": panel([(711.21, 32.4, 844.57), (1082, 17.5, 824.78),
                            (1362.1996, 5.2, 809.7966)], 5),
    }
    # El poste sigue el canto de los dos costados. Inglete en todo el ancho del fondo.
    talon = _svg("Talon")
    for nombre, origen in (("PatinCola", 1222), ("PosteCola", 1218)):
        perfil = _cara(talon[nombre], lambda u, v: V(origen+u-X0, -5, 95-v))
        piezas[nombre] = perfil.extrude(Y*10)
        if nombre == "PosteCola":
            perfil.translate(-Y)
            piezas["FondoCola"] = piezas["FondoCola"].cut(perfil.extrude(Y*12))
    for nombre, estaciones in (
        ("Cupula", [(217.2, 35, 720.3, 721), (270, 37, 700.16, 740.62),
                    (332, 38.7, 693.32, 740.62), (406.5, 39.2, 695.22, 740.62)]),
        ("Dorso", [(417, 39.2, 695.22, 737.9), (716.3, 32.3, 709.5, 747),
                   (1082, 17.5, 727, 758.1)]),
    ):
        piezas[nombre] = loft([(x, [(-b, base), (-b*.8, h+0.4*(base-h)), (-b*.4, h),
                                     (b*.4, h), (b*.8, h+0.4*(base-h)), (b, base)])
                              for x, b, h, base in estaciones])
    # Alturas tomadas de las generatrices de hoja 1. Posición transversal estimada.
    for lado, s in (("I", -1), ("D", 1)):
        for nombre, inicio, final in (
            ("ApoyoBajo", (413.5, 31.2, 737.75), (1078.95, 12.5, 758.01)),
            ("ApoyoAlto", (419, 27, 711.9), (1078.95, 12.5, 745.75)),
        ):
            # Prolongar la misma recta 3 mm hasta la cara posterior de F4.
            x, b, v = final
            dx = 3 / (x-inicio[0])
            final = (x+3, b+dx*(b-inicio[1]), v+dx*(v-inicio[2]))
            piezas[nombre+lado] = loft([(x, [(s*b, v), (s*(b-5), v), (s*(b-5), v-5), (s*b, v-5)])
                                        for x, b, v in (inicio, final)])
        # El triángulo de 3/8 se rebaja al cerrar la cola.
        piezas["Triangular"+lado] = loft([
            (x, [(s*b, v), (s*(b-ancho), v), (s*b, v-ancho)])
            for x, b, v, ancho in ((716.28, 24.3, 844.28, 9.525), (1082, 12.5, 824.76, 9.525),
                                   (1362, .45, 809.8, .45))])
    return piezas
