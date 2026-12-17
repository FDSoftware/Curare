"""Cribado de las ruedas del retráctil propuesto, en mm. No modifica el montaje."""
import csv
import math
from pathlib import Path
import sys

import FreeCAD as App
import Part

V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
R_ALA, R_PROA = 2.75*25.4/2, 25.4
DESFASE_RUEDA = 20  # Hipótesis: centro del neumático hacia la raíz, no ancho total de 41.


def cuerpos(doc, nombres, local):
    piezas = {}
    for n in nombres:
        obj = doc.getObject(n)
        f = obj.Shape.copy()
        f.Placement = local*obj.getGlobalPlacement()
        piezas[n] = f
    return piezas


def rueda(centro, eje, radio, ancho):
    return Part.makeCylinder(radio, ancho, centro-eje*(ancho/2), eje)


def cara_inferior(placa):
    return min((f for f in placa.Faces if f.Area > 1000), key=lambda f: f.CenterOfMass.z)


def brida_principal(placa, signo):
    """Proyección del pivote, normal exterior y dirección hacia la punta en la placa."""
    cara = cara_inferior(placa)
    n = cara.normalAt(0, 0)
    b = V(123.5, signo*257.6, 0)
    b.z = n.dot(cara.CenterOfMass-b)/n.z
    u = V(0, signo, -signo*n.y/n.z)
    u.normalize()
    return b, n, u


def verificar_placa(ala):
    # Hoja 1: la ranura deja pasar la pata al lado de W5; el aligeramiento
    # circular queda entre W6 y W7.
    placa = ala["PlacaTrenD"]
    circulo, = [w for w in max(placa.Faces, key=lambda f: f.Area).Wires
                if 34 < w.BoundBox.YLength < 35]
    trayectoria = Part.makeLine(V(123.5, 193, -30), V(123.5, 193, 0))
    assert 263.5 < circulo.BoundBox.Center.y < 336.5
    assert trayectoria.common(placa).Length < .001
    # Prolongar la cara exterior sobre la ranura; medir hasta el techo real de W6.
    cara = cara_inferior(placa)
    normal = cara.normalAt(0, 0)
    for x in (114, 123.5, 132):
        inicio = V(x, 262.5, 0)
        inicio.z = normal.dot(cara.CenterOfMass-inicio)/normal.z
        techo = Part.makeLine(inicio, inicio+Z*40).common(ala["W6D"])
        print(f"W6 X={x:g}, profundidad local: {techo.BoundBox.ZMin-inicio.z:.2f} mm")


def ensayo(tabla, caso, piezas, forma, pivote=None, eje=None):
    # Giro rígido. Registrar por separado cada envolvente.
    cajas = {n: f.optimalBoundingBox(False) for n, f in piezas.items()}
    cruces = {}
    for angulo in range(0, 91 if pivote is not None else 1, 5):
        q = forma.copy()
        if angulo:
            q.rotate(pivote, eje, angulo)
        caja = q.optimalBoundingBox(False)
        for n, f in piezas.items():
            if not caja.intersect(cajas[n]):
                continue
            volumen = sum(s.Volume for s in q.common(f).Solids)
            if volumen > .001:
                cruces.setdefault(n, []).append(angulo)
                tabla.writerow([caso, angulo, n, round(volumen, 3)])
    if not cruces:
        tabla.writerow([caso, "", "sin cruce en las muestras", 0])
    print(caso, list(cruces))


def fotos(tabla, ala, proa):
    # Las cotas de 138 y 145 empiezan en la brida. +8 hasta el pivote es estimado.
    b, n, u = brida_principal(ala["PlacaTrenD"], 1)
    eje = n.cross(u)
    for h in (7, 8, 9):
        origen = b-n*h
        for largo in (100, 102, 138):
            caso = f"brida_ala_{largo}_pivote_{h}"
            fin = origen-u*(largo+h)
            centro = fin-n*DESFASE_RUEDA
            disco = rueda(centro, -n, 2.25*12.7, 16)
            pata = Part.makeCylinder(5.5, largo+h, origen, -u)
            # A 90° el eje de rueda debe quedar a la cota dada desde la brida.
            giro = App.Rotation(eje, 90)
            assert abs((origen+giro.multVec(centro-origen)-b).dot(n)-largo) < .001
            ensayo(tabla, caso+"_rueda", ala, disco, origen, eje)
            ensayo(tabla, caso+"_pata", ala, pata, origen, eje)

    z = proa["SoporteTren"].optimalBoundingBox(False).ZMin
    # En nariz la foto no acota el pivote: probar dos alturas y una brida rebajada.
    for largo, h, bajada in ((145, 0, 0), (145, 8, 0), (145, 8, 26), (118, 8, 30.75)):
        origen = V(-188.08, 0, z-bajada+h)
        centro = origen+X*(largo+h)
        caso = f"brida_nariz_{largo}_pivote_{h}_bajada_{bajada}"
        ensayo(tabla, caso+"_rueda", proa, rueda(centro, Y, R_PROA, 16), origen, Y)
        horquilla = Part.makeBox(32, 24, 7, centro+V(-30, -12, -3.5))
        ensayo(tabla, caso+"_horquilla", proa, horquilla, origen, Y)


def fondo_anterior(doc):
    """Reproducir el roce que motivó el canal; en reposo no se veía un cruce."""
    fondo = doc.FondoProa.Shape
    for x, primero in ((-176, 8), (-188.15, 7)):
        for nombre, esperado in (("PataProa", primero), ("RuedaProa", 10)):
            for angulo in range(esperado+1):
                forma = doc.getObject(nombre).Shape.copy()
                forma.rotate(V(x, 0, -3.22), Y, angulo)
                v = sum(s.Volume for s in forma.common(fondo).Solids)
                assert (v > .001) == (angulo == esperado), (x, nombre, angulo, v)
            print(f"Referencia X={x}: {nombre} contra fondo a {esperado}°, {v:.3f} mm³")


def comprobar(archivo, salida):
    doc = App.openDocument(str(archivo.resolve()))
    assert doc.getObject("FondoProa"), "Para la comparación histórica usar tren/Referencia.FCStd"
    fondo_anterior(doc)
    ala = cuerpos(doc, ("W3D", "W4D", "RefuerzoW4D", "W5D", "W6D", "W7D",
                        "Vaina12D", "Vaina8D", "LargueroInfD", "LargueroSupD",
                        "PlacaTrenD", "DS843MGD"), doc.SemialaD.Placement.inverse())
    proa = cuerpos(doc, ("F1b", "SoporteTren", "FondoProa", "F2a", "F2b", "ReservaDeposito",
                         "CostadoD", "CostadoI", "RefuerzoD", "RefuerzoI", "AX55_E3071"),
                   App.Placement())
    lo = ala["W4D"].optimalBoundingBox(False).YMax
    hi = ala["W5D"].optimalBoundingBox(False).YMin
    print("Vano W4/W5:", lo, hi, "centros posibles:", lo+R_ALA, hi-R_ALA)
    assert abs(hi-lo-73) < .001
    verificar_placa(ala)
    with salida.open("x", newline="", encoding="utf-8") as f:
        tabla = csv.writer(f, lineterminator="\n")
        tabla.writerow(["hipotesis", "grados_desde_recogido", "obstaculo", "volumen_comun_mm3"])
        fotos(tabla, ala, proa)
        # Mismo centro y espesor de la reserva actual; cambia sólo el diámetro.
        ensayo(tabla, "ala_centro_CAD", ala, rueda(V(123.5, 143, -3), Z, R_ALA, 16))
        for largo in (130, 138):
            for nombre, pivote in (("plano", 257.6), ("centrada", (lo+hi)/2+largo)):
                origen = V(123.5, pivote, -3)
                disco = rueda(origen-Y*largo, Z, R_ALA, 16)
                ensayo(tabla, f"ala_{nombre}_{largo}", ala, disco, origen, X)
                if nombre == "centrada":
                    pata = Part.makeCylinder(5.5, largo, origen, -Y)
                    ensayo(tabla, f"pata_centrada_{largo}", ala, pata, origen, X)
        # Contraste: conservar el pivote estimado y reducir radio de giro y rueda.
        origen = V(123.5, 257.6, -3)
        for largo in (100, 105, 108, 110, 115, 116, 130, 138):
            disco = rueda(origen-Y*largo, Z, 2.25*25.4/2, 16)
            ensayo(tabla, f"alternativa_2.25_{largo}", ala, disco, origen, X)
        ensayo(tabla, "alternativa_pata_110", ala, Part.makeCylinder(5.5, 110, origen, -Y), origen, X)
        # Comprobar si el patrón cae en madera de la placa actual.
        for centro in (239, 253, 275.4, 283.4):
            for x in (123.5-18, 123.5+18):
                for y in (centro-16.5, centro+16.5):
                    paso = Part.makeCylinder(1.6, 30, V(x, y, -30))
                    fraccion = paso.common(ala["PlacaTrenD"]).Volume/(math.pi*1.6**2*3)
                    print(f"Placa Y={centro}, Ø3,2 en ({x:g},{y:g}): {fraccion:.1%} sobre madera")
                    if centro == 253:
                        assert abs(fraccion-1) < .001, (x, y, fraccion)
        # El arco de hoja 1 y la rueda dibujada recogida difieren en Z unos 10,2 mm.
        origen = V(-188.08, 0, 7.07)
        disco = rueda(origen+X*124.93, Y, R_PROA, 16)
        ensayo(tabla, "proa_arco_alzado", proa, disco, origen, Y)
        # Hipótesis anteriores a la altura del eje recogido en el CAD.
        for largo in (125, 138, 145):
            for nombre, pivote in (("plano", -188.15), ("centrada", -63.12-largo)):
                origen = V(pivote, 0, -3.22)
                disco = rueda(origen+X*largo, Y, R_PROA, 16)
                ensayo(tabla, f"proa_{nombre}_{largo}", proa, disco, origen, Y)
        # Ancho total de horquilla como envolvente, no como ancho de neumático.
        ensayo(tabla, "proa_galibo_24", proa, rueda(V(-63.12, 0, -3.22), Y, R_PROA, 24))
        # Envolvente de la horquilla alrededor del eje; no se conoce su contorno.
        origen = V(-188.15, 0, -3.22)
        horquilla = Part.makeBox(32, 24, 7, origen+V(108, -12, -3.5))
        ensayo(tabla, "proa_horquilla_138", proa, horquilla, origen, Y)
        # Caja sobre la brida, en el emplazamiento longitudinal deducido de hoja 1.
        caja = Part.makeBox(74, 21, 28, V(-196.8, -10.5, 19.53))
        ensayo(tabla, "proa_caja_sobre_soporte", proa, caja)
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    comprobar(Path(sys.argv[1]), Path(sys.argv[2]))
