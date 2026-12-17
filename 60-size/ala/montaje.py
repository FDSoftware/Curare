"""Elementos que completan las semialas; coordenadas locales anteriores al diedro."""
from pathlib import Path
from xml.etree import ElementTree

import FreeCAD as App
import Part

from ala.generar import PENDIENTE_EJE_EN_MESA
from tren.comprobar import brida_principal, rueda, DESFASE_RUEDA
from trazados import contorno

V = App.Vector


def frente(y):
    return -4.26+86.93*y/788.5


def salida(y):
    return 284.77-35.95*y/788.5


def panel(mano):
    s = 1 if mano == "D" else -1

    def loft(secciones):
        perfiles = []
        for y, puntos in secciones:
            vertices = [V(x, s*y, z-y*PENDIENTE_EJE_EN_MESA) for x, z in puntos]
            perfiles.append(Part.makePolygon(vertices+vertices[:1]))
        return Part.makeLoft(perfiles, True, True)

    def rect(x, ancho, z, alto):
        return [(x, z), (x+ancho, z), (x+ancho, z+alto), (x, z+alto)]

    # Proyecciones de hoja 1. Compensar el barrido de las ranuras en los
    # 2 mm de balsa y dejar el extremo interior largo para el inglete.
    piezas = {}
    for nombre, signo in (("LargueroSup", 1), ("LargueroInf", -1)):
        piezas[nombre] = loft([(y, rect(75.052+52.71*y/788.5, 4.85, (13.62-9.22*y/788.5)*signo, 9.94*signo))
                              for y in (-2, 788.5)])
    puntas = [(y, frente(y), 10.56-2.58*y/788.5, salida(y),
               3.82-.22*y/788.5) for y in (-2, 788.5)]
    piezas["FalsoAtaque"] = loft([(y, rect(x-3, 3, -h, 2*h)) for y, x, h, _, _ in puntas])
    piezas["Ataque"] = loft([(y, [(x-12.6, 0), (x-10, h*.63), (x-3, h),
                                    (x-3, -h), (x-10, -h*.63)]) for y, x, h, _, _ in puntas])
    piezas["Salida"] = loft([(y, rect(x, 8, -h, h*2)) for y, _, _, x, h in puntas])
    for nombre, estaciones in (
        ("Flap", [(59.02, 342.73), (205.48, 336.05)]),
        ("Aleron", [(227.14, 312.66), (724.6, 289.98), (786.5, 271.8)]),
    ):
        secciones = []
        for y, fin in estaciones:
            x = 293.4 - .04559*y
            secciones.append((y, [(x, 0), (x+2.4, 4), (fin, .35), (fin, -.35), (x+2.4, -4)]))
        piezas[nombre] = loft(secciones)
    piezas["Punta"] = loft([(y, [(x, 0), (x+25, h), (fin, h*.24), (fin, -h*.24), (x+25, -h)])
                            for y, x, h, fin in ((788.5, 70.4, 14.4, 271.8),
                                               (802, 81, 11, 268), (813.9, 147, 2, 265))])

    plantilla = ElementTree.parse(Path(__file__).with_name("placas_tren.svg"))
    grupo = plantilla.find(f"{{*}}g[@id='Placa{mano}']")
    def punto(u, v):
        # La boca de la ranura (u máximo) mira a W5, como en la planta de hoja 1.
        y = 188.5 + (151.2659-u)
        x = 155.46-(v-3.4072-(66 if s > 0 else 0))
        return V(x, s*y, -16.85 + .012*(y-262) + .043*(x-100) - y*PENDIENTE_EJE_EN_MESA)
    cara = Part.makeFace([contorno(p, punto) for p in grupo], "Part::FaceMakerBullseye")
    # Bisel del canto delantero de la placa contra el larguero inferior.
    placa = cara.extrude(V(0, 0, 3))
    piezas["PlacaTren"] = placa.cut(loft([(y, rect(0, 80+52.71*y/788.5, -30, 60))
                                         for y in (180, 340)]))
    return {k+mano: v for k, v in piezas.items()}


def reservas(mano, placa):
    """Equipo tumbado y tren recogido, sin recorrido de las patas."""
    s = 1 if mano == "D" else -1
    def caja(x, y, largo, ancho, alto):
        return Part.makeBox(largo, ancho, alto,
                            V(x, s*y-ancho/2, -y*PENDIENTE_EJE_EN_MESA-alto/2))
    # Pata de 102 mm desde la brida y pivote 8 mm por encima de la placa.
    b, n, u = brida_principal(placa, s)
    pivote = b-n*8
    fin = pivote-u*110
    centro = fin-n*DESFASE_RUEDA
    eje = Part.makeCylinder(2, 29, fin, -n)
    # Dejar 3 mm de terminal más allá del centro del pasador Ø4.
    pata = Part.makeCylinder(5.5, 113, pivote, -u).fuse(eje)
    disco = rueda(centro, -n, 2.25*12.7, 16).cut(Part.makeCylinder(2.1, 31, fin, -n))
    # Caja de reserva abierta hacia la ranura de la placa.
    mecanismo = caja(101, 239, 43, 40, 21).cut(Part.makeBox(
        15, 44, 20, V(116, 217 if s > 0 else -261, -22)))
    return {
        "DS239HV"+mano: caja(176, 375, 34, 30, 10),
        "DS843MG"+mano: caja(197, 150, 23, 23, 9),
        "Retractil"+mano: mecanismo,
        "Rueda"+mano: disco,
        "Pata"+mano: pata,
    }
