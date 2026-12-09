"""Principales EFLG330 en los ejes del Curare, mm y grados. Sin documento."""
from math import isfinite

from FreeCAD import Vector as V
import Part


PIVOTE = V(140, 224, -3.5)  # asiento elevado 4,5 mm; lado derecho
Y_POZO = 147
EJE_DESPLEGADO_Z = -85
ENCUENTRO_MUELLE_Z = -26.5


def _caja():
    # Vista lateral: cabeza profunda y motor estrecho hacia la punta.
    origen = PIVOTE.y - 17
    perfil = [(0, -14.5), (33, -14.5), (33, -6.5), (36, -3.5),
              (71.5, -3.5), (71.5, 10.5), (0, 10.5)]
    puntos = [V(132, origen+y, z) for y, z in perfil]
    caja = Part.Face(Part.makePolygon(puntos + puntos[:1])).extrude(V(16, 0, 0))
    brida = Part.makeBox(40, 33, 2.5, V(120, origen, -14.5))
    caja = caja.fuse(brida).removeSplitter()
    for x in (125, 155):
        for y in (origen+5, origen+28):
            caja = caja.cut(Part.makeCylinder(1.6, 4, V(x, y, -15.5)))
    # Boca abierta del muñón hacia la raíz para el giro de la pata.
    return caja.cut(Part.makeBox(8, 20, 14, V(136, origen, -15.5)))


def formas(angulo, diametro, ancho):
    """Devuelve {nombre: Part.Shape mundial}; 0 abajo, 90 en el pozo."""
    if not all(map(isfinite, (angulo, diametro, ancho))) or not 0 <= angulo <= 90:
        raise ValueError("Se requieren medidas finitas y ángulo entre 0 y 90°")
    if diametro <= 4 or ancho <= 0:
        raise ValueError("La rueda necesita diámetro > 4 mm y ancho positivo")

    # Muelle de dos vueltas entre los tramos rectos. El avance axial
    # deja la rama larga 9 mm por fuera del pivote con la pata desplegada.
    radio = 6
    muelle = Part.makeHelix(4.5, 9, radio)
    seccion = Part.Wire([Part.makeCircle(2, V(radio, 0, 0),
                                         muelle.Edges[0].tangentAt(0))])
    muelle = muelle.makePipeShell([seccion], True, True)
    muelle.rotate(V(), V(1, 0, 0), -90)
    muelle.translate(V(140-radio, PIVOTE.y, ENCUENTRO_MUELLE_Z))
    # La rama larga compensa el asiento elevado y conserva el eje desplegado.
    z_eje = EJE_DESPLEGADO_Z
    y_pata = PIVOTE.y + 9
    pata = Part.makeCompound([
        Part.makeCylinder(2, PIVOTE.z-ENCUENTRO_MUELLE_Z,
                         V(140, PIVOTE.y, ENCUENTRO_MUELLE_Z)),
        muelle, Part.makeCylinder(2, ENCUENTRO_MUELLE_Z-z_eje,
                                 V(140, y_pata, z_eje))])
    interior = y_pata - 4 - ancho
    eje = Part.makeCylinder(2, ancho+8, V(140, interior-2, z_eje), V(0, 1, 0))
    base = V(140, interior, z_eje)
    rueda = Part.makeCylinder(diametro/2, ancho, base, V(0, 1, 0)).cut(
        Part.makeCylinder(2, ancho, base, V(0, 1, 0)))

    piezas = {}
    for nombre, forma in (("Caja", _caja()), ("Pata", pata),
                          ("Eje", eje), ("Rueda", rueda)):
        if nombre != "Caja":
            forma.rotate(PIVOTE, V(1, 0, 0), -angulo)
        piezas[nombre+"PrincipalD"] = forma
        piezas[nombre+"PrincipalI"] = forma.mirror(V(), V(0, 1, 0))
    return piezas
