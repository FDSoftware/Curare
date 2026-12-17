"""Despeje en pista plana. Leer el plato y el diedro del conjunto FreeCAD (mm)."""
import csv
import math
from pathlib import Path
import sys

import FreeCAD as App
import Part

if __package__:
    from .comprobar import brida_principal, cuerpos, DESFASE_RUEDA
else:
    from comprobar import brida_principal, cuerpos, DESFASE_RUEDA

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
R_PRINCIPAL, R_NARIZ = 2.25*12.7, 2*12.7
DIAMETROS = (11, 12, 13)


def medir(doc, largo, z_nariz, comp_principal, comp_nariz, bridas=None, x_nariz=-188.08):
    # Ejes desplegados. Ruedas verticales ideales, sin deformación ni convergencia.
    principales = []
    for signo, panel in ((1, doc.SemialaD), (-1, doc.SemialaI)):
        if bridas:
            b, n, u = bridas[signo]
            centro = b+n*(largo-comp_principal)-u*DESFASE_RUEDA
        else:
            centro = V(123.5, signo*257.6, -3-largo+comp_principal)
        principales.append(panel.getGlobalPlacement().multVec(centro))
    nariz = V(x_nariz, 0, z_nariz+comp_nariz)
    # La tangente inferior común debe dejar los centros a sus radios del suelo.
    d = principales[0]-nariz
    angulo = math.atan2(d.z, d.x)-math.asin((R_PRINCIPAL-R_NARIZ)/math.hypot(d.x, d.z))
    giro = App.Rotation(Y, math.degrees(angulo))
    piso = giro.multVec(nariz).z-R_NARIZ
    for centro in principales:
        assert abs(giro.multVec(centro).z-piso-R_PRINCIPAL) < .001

    plato = doc.AX55_motor.getGlobalPlacement()
    altura = giro.multVec(plato.Base).z-piso
    eje = giro.multVec(plato.Rotation.multVec(X))
    # Proyectar la circunferencia de las puntas, no el largo de una pala fija.
    despejes = []
    for pulgadas in DIAMETROS:
        radio = pulgadas*12.7
        libre = altura-radio*math.hypot(eje.x, eje.y)
        aro = Part.makeCircle(radio, giro.multVec(plato.Base), eje)
        assert abs(aro.optimalBoundingBox(False).ZMin-piso-libre) < .001
        despejes.append(libre)
    return math.degrees(angulo), altura, *despejes


def comparar(archivo, salida):
    doc = App.openDocument(str(archivo.resolve()))
    try:
        assert doc.getObject("SoporteTren"), "Para la comparación histórica usar tren/Referencia.FCStd"
        bridas = {}
        for signo, mano in ((1, "D"), (-1, "I")):
            local = doc.getObject("Semiala"+mano).getGlobalPlacement().inverse()
            placa = "PlacaTren"+mano
            bridas[signo] = brida_principal(cuerpos(doc, [placa], local)[placa], signo)
        z_brida = doc.SoporteTren.Shape.optimalBoundingBox(False).ZMin
        with salida.open("x", newline="", encoding="utf-8") as f:
            tabla = csv.writer(f, lineterminator="\n")
            tabla.writerow(["referencia_nariz", "desde_principal", "principal_mm", "z_eje_nariz_sin_comprimir_mm",
                            "comp_principal_mm", "comp_nariz_mm", "morro_arriba_grados",
                            "altura_plato_mm", *[f"libre_{d}in_mm" for d in DIAMETROS]])
            # Hoja 1: centro desplegado a 957,75 mm del borde superior, origen a 839,89.
            # Contraste: radio de giro 125 desde la altura recogida, sin excentricidad.
            for caso, z, bases in (("brida_145", z_brida-145, bridas),
                                   ("alzado", -117.86, None), ("giro_125", -3.22-125, None)):
                for largo in ((138, 102, 100) if bases else (108, 110, 115)):
                    for cm, cn in ((0, 0), (10, 10), (0, 10), (0, 15), (0, 20)):
                        valores = medir(doc, largo, z, cm, cn, bases)
                        tabla.writerow([caso, "brida" if bases else "pivote", largo, round(z, 2),
                                        cm, cn, *[f"{v:.2f}" for v in valores]])
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    comparar(Path(sys.argv[1]), Path(sys.argv[2]))
