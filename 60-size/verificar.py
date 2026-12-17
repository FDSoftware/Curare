"""Control estático del FCStd guardado, con las transformaciones de cada semiala."""
import argparse
from itertools import combinations
from pathlib import Path

import FreeCAD as App
import Part

from ala import fijacion, union
from fuselaje import asientos, montaje as fus
from motor import bancada, capo
from tren import proa
from tren.comprobar import brida_principal


def desmontaje(p, incidencia):
    """Muestras de retirada del centro alar sin los dos M4 ni sus arandelas."""
    fijos = ("F2a", "F2b", "F3", "FondoCola", *proa.FIJAS_NUEVAS, *proa.MOVILES,
             "ApoyoF8", "F8A", "F8B", "F8C", "CostadoD", "RefuerzoD", "CostadoI", "RefuerzoI")
    moviles = ("TetonHaya", "Ataque", "FalsoAtaque", "SoporteTeton", "W3", "LenguetaM4", "Salida",
               "Raiz", "LargueroSup", "LargueroInf", "PuenteRetencion", "GuiaDoble", "Anclaje",
               "Carbono12", "Carbono8", "Vaina12", "Vaina8", "RefuerzoW3", "EpoxiW3V12", "EpoxiW3V8")
    cajas = {n: p[n].optimalBoundingBox(False) for n in fijos}
    for angulo, avance in ((.25,.5), (.5,1), (1,2), (1.5,3), (2,4), (2,8), (2,12)):
        for n, forma in p.items():
            if n.rstrip("DI") not in moviles:
                continue
            q = forma.copy()
            q.Placement = incidencia.inverse()*q.Placement
            q.translate(App.Vector(avance, 0, 0))
            q.rotate(App.Vector(-22.45, 0, .655), App.Vector(0,1,0), angulo)
            q.Placement = incidencia*q.Placement
            caja = q.optimalBoundingBox(False)
            for k in fijos:
                if cajas[k].intersect(caja):
                    assert sum(s.Volume for s in q.common(p[k]).Solids) < .001, (angulo, avance, n, k)
    print("Desmontaje: 7 posiciones sin interferencia en el centro alar")


def comprobar_talon(p):
    """Hueco entre canto inclinado y poste, y tramo ausente bajo el fondo (hoja 1, 873)."""
    fijas = [p[n] for n in ('CostadoI', 'CostadoD', 'FondoCola', 'AsientoDeriva',
                            'EstabSalidaI', 'EstabSalidaD', 'PosteCola', 'PatinCola') if n in p]
    for y in (-4.95, -3, 3, 4.95):
        for z in (26, 32, 55, 70, 85):
            hueco = asientos._aire(App.Vector(950, y, z), App.Vector(958, y, z), fijas)
            assert hueco < .001, (y, z, hueco)
        for x, z in ((860, 16), (900, 9), (945, 5)):
            hueco = asientos._aire(App.Vector(x, y, z), App.Vector(x, y, z+3), fijas)
            assert hueco < .001, (x, y, hueco)


def armar_cola(p):
    """Con Dorso ausente, comprobar apoyo en F4 y entrada desde arriba."""
    asientos.comprobar_apoyos_cola(p)
    comprobar_talon(p)
    # La cara delantera conserva los cuatro pasos originales y suma cuatro cuadrados cerrados.
    f4 = p['F4']
    frente = min(f4.Faces, key=lambda c: c.CenterOfMass.x)
    assert len(frente.Wires) == 9
    assert sum(abs(w.BoundBox.YLength-5) < .001 and abs(w.BoundBox.ZLength-5) < .001
               for w in frente.Wires) == 4
    for lado in 'ID':
        # El rebaje derecho se extendía por delante de F4 en lugar de medir sólo 3 mm.
        x = frente.CenterOfMass.x
        for dx, espesor in ((-1, 5), (1.5, 2.95), (4, 5)):
            linea = Part.makeLine(App.Vector(x+dx, 0, 90), App.Vector(x+dx, 20 if lado=='D' else -20, 90))
            real = p['Costado'+lado].common(linea).Length
            assert abs(real-espesor) < .05, (lado, dx, real)
        for nombre in ('ApoyoAlto', 'ApoyoBajo'):
            assert abs(p[nombre+lado].BoundBox.XMax-f4.BoundBox.XMax) < .001, nombre+lado
        for nombre, fijo in (('EstabSalida', 'Costado'+lado), ('S1', 'Costado'+lado),
                             ('AsientoDeriva', 'EstabLargSup'+lado),
                             ('AsientoDeriva', 'EstabFalsoAtaque'+lado)):
            movil = p[nombre if nombre == 'AsientoDeriva' else nombre+lado].copy()
            movil.translate(App.Vector(0, 0, 1))
            assert movil.common(p[fijo]).Volume < .001, (nombre, fijo)


def presentar_cola(p, cajas):
    """Guiar las varillas por F3 y F4 y bajar estabilizador y deriva sin cubierta."""
    for lado in 'ID':
        for nombre in ('ApoyoAlto', 'ApoyoBajo'):
            varilla = p[nombre+lado]
            extremos = [c.CenterOfMass for c in varilla.Faces if c.BoundBox.XLength < .001]
            inicio, fin = sorted(extremos, key=lambda v: v.x)
            for retirada in (5, 3, 2, 1, .5, .05):
                s = varilla.copy()
                s.translate((inicio-fin)*(retirada/(fin.x-inicio.x)))
                for k in ('F3', 'F4', 'Costado'+lado):
                    assert s.common(p[k]).Volume < .001, (nombre+lado, k, retirada)
    fijos = ['F4', 'CostadoI', 'CostadoD', 'FondoCola', 'PosteCola', 'PatinCola', 'TriangularI', 'TriangularD',
             'ApoyoAltoI', 'ApoyoAltoD', 'ApoyoBajoI', 'ApoyoBajoD']
    estabilizador = [k for k in p if k.startswith(('Estab', 'PuntaEstab')) or
                     (len(k) == 3 and k[0] == 'S' and k[1].isdigit())]
    assert len(estabilizador) == 26
    for grupo in (estabilizador, ['AsientoDeriva', 'Deriva']):
        for altura in (90, 45, 25, 15, 10, 8, 5, 3, 1, .5, .05):
            for nombre in grupo:
                s = p[nombre].copy()
                s.translate(App.Vector(0, 0, altura))
                caja = s.optimalBoundingBox(False)
                for k in fijos:
                    if caja.intersect(cajas[k]):
                        volumen = sum(t.Volume for t in s.common(p[k]).Solids)
                        assert volumen < .001, (nombre, k, altura, volumen)
        fijos.extend(grupo)
    print("Cola sin Dorso: 4 varillas en 6 posiciones; estabilizador y deriva en 11 por etapa")
    libres = asientos.giro_timon(p, range(-40, 41, 5))
    assert min(libres.values()) > .1, libres
    print(f"Timón: de −40° a +40° cada 5°; mínimo {min(libres.values()):.3f} mm al conjunto fijo")


def desmontar_cupula(partes, cajas):
    """Levantar la cúpula en +Z entre los dos marcos fijos."""
    for altura in (.25, 1, 3, 5, 10, 20, 35, 50):
        cupula = partes["Cupula"].copy()
        cupula.translate(App.Vector(0, 0, altura))
        caja = cupula.optimalBoundingBox(False)
        for nombre, otra in cajas.items():
            if nombre != "Cupula" and caja.intersect(otra):
                comun = cupula.common(partes[nombre])
                assert sum(s.Volume for s in comun.Solids) < .001, (altura, nombre)
    print("Cúpula: 8 posiciones de extracción vertical sin interferencia")


def principales(doc, partes, cajas):
    """Giro del tren recogido con eje y terminal, en el sistema de cada placa."""
    for mano, signo in (("I", -1), ("D", 1)):
        base = doc.getObject("Semiala"+mano).getGlobalPlacement()
        placa = partes["PlacaTren"+mano].copy()
        placa.Placement = base.inverse()*placa.Placement
        b, n, u = brida_principal(placa, signo)
        pivote = base.multVec(b-n*8)
        eje = base.Rotation.multVec(n.cross(u))
        moviles = ("Pata"+mano, "Rueda"+mano)
        for angulo in range(5, 91, 5):
            for nombre in moviles:
                q = partes[nombre].copy()
                q.rotate(pivote, eje, angulo)
                caja = q.optimalBoundingBox(False)
                for k, otra in cajas.items():
                    if k not in moviles and caja.intersect(otra):
                        assert sum(s.Volume for s in q.common(partes[k]).Solids) < .001, (nombre, angulo, k)
    print("Principales: giro a pasos de 5° sin interferencia en ambas semialas")


def verificar(archivo, movimiento=False, servicio=None):
    doc = App.openDocument(str(archivo.resolve()))
    partes = {}
    for obj in doc.Objects:
        if obj.TypeId != "Part::Feature":
            continue
        forma = obj.Shape.copy()
        forma.Placement = obj.getGlobalPlacement()
        assert not forma.isNull() and forma.isValid() and len(forma.Solids) == 1 and forma.Volume > 0, obj.Name
        partes[obj.Name] = forma
    assert len(partes) == 221, len(partes)
    assert not set(partes).intersection(proa.RETIRADAS+("F0",))
    assert set(proa.FIJAS_NUEVAS+proa.MOVILES+capo.TAPAS) <= partes.keys()
    asientos.comprobar_perfil(partes)
    armar_cola({k: s for k, s in partes.items() if k != 'Dorso'})
    cajas = {n: p.optimalBoundingBox(False) for n, p in partes.items()}
    bancada.verificar(partes, fus.PLATO)
    union.verificar(partes)
    incidencia = App.Placement(App.Vector(), App.Rotation(App.Vector(0,1,0), 1))
    fijacion.verificar(partes, incidencia)
    if movimiento:
        presentar_cola(partes, cajas)
        desmontar_cupula(partes, cajas)
        desmontaje(partes, incidencia)
        principales(doc, partes, cajas)
    if servicio:
        capo.comprobar_servicio(partes, servicio)
    for mano in "ID":
        # Las ventanas de la bandeja van sólo en los refuerzos interiores.
        for x in (108.71, 183.48, 258.25):
            y = 45 if mano == "D" else -45
            seccion = Part.makeLine(App.Vector(x+7.5, 0, 83), App.Vector(x+7.5, y, 83))
            assert abs(partes["Costado"+mano].common(seccion).Length - 5) < .001, (mano, x)

    cruces = []
    for a, b in combinations(partes, 2):
        if cajas[a].intersect(cajas[b]):
            volumen = sum(s.Volume for s in partes[a].common(partes[b]).Solids)
            if volumen > .001:
                cruces.append((a, b, volumen))
    App.closeDocument(doc.Name)
    print(f"{len(partes)} piezas; {len(cruces)} pares con volumen común > 0,001 mm³")
    assert not cruces, cruces


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument("--desmontaje", action="store_true")
    cli.add_argument("--servicio", type=Path, help="Carpeta para servicio.csv y accesos.scad")
    args = cli.parse_args()
    verificar(args.archivo, args.desmontaje, args.servicio)
