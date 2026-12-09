"""Medir penetraciones de montaje por ángulo, contra las piezas del FCStd."""
import argparse
import csv
from pathlib import Path
import sys

import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fuselaje"))
import tren

SOPORTES = {
    "D": (("CarrilTren125D", "CarrilTren155D"),
          ("W6D", "W7D", "W8D", "W15_refuerzoD", "W16_refuerzoD",
           "W17_refuerzoD", "W18_refuerzoD")),
    "I": (("CarrilTren125I", "CarrilTren155I"),
          ("W6I", "W7I", "W8I", "W15_refuerzoI", "W16_refuerzoI",
           "W17_refuerzoI", "W18_refuerzoI")),
}


def area_contacto(a, b):
    return sum(f.common(g).Area for f in a.Faces for g in b.Faces
               if f.BoundBox.intersect(g.BoundBox))


def medir_terminacion(doc):
    """Distancia vertical a la piel reconstruida *antes* de abrir el pozo."""
    sys.path.insert(0, str(ROOT / "ala"))
    import ala

    # Mismas dos secciones y mismas 40 divisiones del paño de intradós.
    # El volumen bajo el paño permite medir también las cabezas cilíndricas.
    secciones = []
    for y in (110, 257):
        a, b = ala.edges(y)[0] + 7, ala.hinge(y)[0] - 10
        xs = [a + (b-a)*i/40 for i in range(41)]
        borde = [App.Vector(x, y, ala.lower(x, y)) for x in xs]
        secciones.append(Part.makePolygon(borde + [App.Vector(b, y, -50),
                                                   App.Vector(a, y, -50), borde[0]]))
    exterior = Part.makeLoft(secciones, True, True)

    def saliente(forma):
        bajo, alto = -8., 8.
        while alto - bajo > .01:
            z = (bajo + alto) / 2
            pieza = forma.copy()
            pieza.translate(App.Vector(0, 0, z))
            if exterior.common(pieza).Volume > .000001:
                bajo = z
            else:
                alto = z
        return alto

    for mano in "DI":
        def derecha(obj):
            return obj.Shape if mano == "D" else obj.Shape.mirror(App.Vector(), App.Vector(0,1,0))
        brida = saliente(derecha(doc.getObject("CajaPrincipal"+mano+"Arriba")))
        cabezas = [saliente(derecha(doc.getObject(f"TornilloCarrilM3x16_{x}_{y}{mano}")))
                   for x in (125,155) for y in (212,235)]
        assert brida <= 0, (mano, "caja fuera del perfil", brida)
        print(f"Perfil recogido {mano}: caja {abs(brida):.2f} mm dentro; "
              f"saliente máximo de cabeza {max(cabezas):.2f} mm (vertical).")


def validar_montaje(doc):
    # Posiciones del patrón EFLG330: x=125/155, |y|=212/235.
    asiento = -12.0  # 4,5 mm por encima de la bancada inicial (−16,5)
    for lado, signo in (("D", 1), ("I", -1)):
        caja = doc.getObject("CajaPrincipal" + lado + "Abajo").Shape
        pata = doc.getObject("PataPrincipal" + lado + "Abajo").Shape
        # La pata comercial conserva los 23 mm entre pivote y muelle;
        # se compensa en la rama hacia el eje, que sigue a Z=−85.
        rectas = sorted((round(s.BoundBox.ZMin, 3), round(s.BoundBox.ZMax, 3))
                        for s in pata.Solids if abs(s.BoundBox.XLength-4) < .001)
        assert rectas == [(-85., -26.5), (-26.5, -3.5)], (lado, rectas)
        for x in (125, 155):
            for y in (212, 235):
                base = App.Vector(x, signo*y, asiento-2.5)
                taladro = Part.makeCylinder(1.6, 2.5, base)
                anillo = Part.makeCylinder(2.4, 2.5, base).cut(taladro)
                assert caja.common(taladro).Volume < .001, (lado, x, signo*y)
                assert abs(caja.common(anillo).Volume-anillo.Volume)<.001, (
                    lado,x,signo*y,"la brida debe rodear el taladro en el plano rebajado")
                arandela = doc.getObject(f"ArandelaCarrilM3_{x}_{y}{lado}").Shape
                tornillo = doc.getObject(f"TornilloCarrilM3x16_{x}_{y}{lado}").Shape
                assert abs(arandela.BoundBox.ZMax - (asiento-2.5)) < .001
                assert area_contacto(arandela, caja) > 23, (lado, x, y, "arandela/brida")
                assert area_contacto(tornillo, arandela) > 4, (lado, x, y, "cabeza/arandela")

        cara = [f for f in caja.Faces
                if f.Vertexes and all(abs(v.Point.z-asiento) < .001 for v in f.Vertexes)]
        assert cara, f"No se encuentra la cara de apoyo Z={asiento:g} de la brida {lado}"
        railles, costillas = SOPORTES[lado]
        faltan = [n for n in railles + costillas if doc.getObject(n) is None]
        if faltan:
            raise AssertionError(f"Faltan nombres de soporte de montaje {lado}: {faltan}")
        contacto = 0
        for rail in railles:
            superficie = area_contacto(Part.makeCompound(cara), doc.getObject(rail).Shape)
            assert superficie > 200, (lado, rail, "asiento brida mm²", superficie)
            contacto += superficie
        for rail in railles:
            for rib in costillas:
                unido = area_contacto(doc.getObject(rail).Shape, doc.getObject(rib).Shape)
                assert unido > .5, (lado, rail, rib, "contacto mm²", unido)
        for rail in railles:
            shape = doc.getObject(rail).Shape
            # El recorte por el intradós conserva la superficie de loft de la
            # piel. Su caja no recortada llega hasta Y=443; medir el sólido.
            box = shape.optimalBoundingBox(False)
            span = sorted((abs(box.YMin),abs(box.YMax)))
            assert abs(span[0]-183) < .01 and abs(span[1]-330) < .01, (rail, box)
            piel = doc.getObject("PielInferior" + lado).Shape
            assert len(shape.Solids) == 1, (rail, "carril desconectado")
            assert shape.common(piel).Volume < .01, (rail, "residuo contra piel")
            for x in ((125,) if rail.startswith("CarrilTren125") else (155,)):
                for y in (212,235):
                    taladro = Part.makeCylinder(1.6, 14, App.Vector(x, signo*y, asiento-.5))
                    assert shape.common(taladro).Volume < .001, (rail,x,signo*y)
                    tuerca = doc.getObject(
                        f"TuercaCarrilM3_{x}_{y}{lado}").Shape
                    assert shape.common(tuerca).Volume < .01, (
                        rail, x, y, "la tuerca no cabe en el alojamiento")
        print(f"{lado}: contacto brida-carriles {contacto:.2f} mm²; "
              "asiento W6/W7/W8 y duplicadores verificado")


def validar_despejes_delanteros(doc):
    import principales

    pata = principales.formas(0, *tren.RUEDA_PRINCIPAL)["PataPrincipalD"]
    muelle = max(pata.Solids, key=lambda shape: shape.BoundBox.XLength)
    luces_madera = []
    for lado in "DI":
        rail = doc.getObject("CarrilTren125" + lado).Shape
        espejo = lado == "I"
        for i in range(121, 151):
            angulo = i * .5
            pose = muelle.copy()
            pose.rotate(principales.PIVOTE, App.Vector(1,0,0), -angulo)
            if espejo:
                pose = pose.mirror(App.Vector(), App.Vector(0,1,0))
            luces_madera.append((rail.distToShape(pose)[0], lado, angulo))
    luz, lado, angulo = min(luces_madera)
    assert luz >= 1.0, ("Muelle–CarrilTren125", lado, angulo, luz)
    print(f"Juego muelle–carril delantero: {luz:.3f} mm a {angulo:g}°")

    pata_48 = principales.formas(48, *tren.RUEDA_PRINCIPAL)["PataPrincipalD"]
    muelle_48 = max(pata_48.Solids, key=lambda shape: shape.BoundBox.XLength)
    for lado in "DI":
        tornillo = doc.getObject("TornilloCarrilM3x16_125_212" + lado).Shape
        arandela = doc.getObject("ArandelaCarrilM3_125_212" + lado).Shape
        luces = []
        for i in range(80, 131):
            angulo = i * .5
            pose = muelle_48.copy()
            pose.rotate(principales.PIVOTE, App.Vector(1,0,0), -(angulo-48))
            if lado == "I":
                pose = pose.mirror(App.Vector(), App.Vector(0,1,0))
            luces.append((tornillo.distToShape(pose)[0], "cabeza", angulo))
            luces.append((arandela.distToShape(pose)[0], "arandela", angulo))
        luz, pieza, angulo = min(luces)
        assert luz > 0, ("Muelle–DIN 920/arandela", lado, pieza, angulo, luz)
        print(f"Juego muelle–DIN 920/arandela {lado}: {luz:.3f} mm "
              f"({pieza}, {angulo:g}°; verificar montaje físico)")


def comprobar_extraccion(doc):
    # Con los tornillos quitados y la pata abajo, la unidad debe poder salir
    # por el intradós. Un vaciado que sólo libre el motor a su altura falla aquí.
    for lado in "DI":
        grupo = doc.getObject("Semiala"+lado)
        vecinos = [(n,s,s.BoundBox) for n,s in tren.piezas(grupo)
                   if not n.startswith(("TornilloCarrilM3", "ArandelaCarrilM3"))]
        unidad = [doc.getObject(tipo+"Principal"+lado+"Abajo").Shape
                  for tipo in ("Caja","Pata","Eje","Rueda")]
        for recorrido in range(1, 46, 2):
            for pieza in unidad:
                prueba = pieza.copy()
                prueba.translate(App.Vector(0,0,-recorrido))
                limites = prueba.BoundBox
                for nombre,s,bb in vecinos:
                    if limites.intersect(bb):
                        assert prueba.common(s).Volume < .05, (lado,recorrido,nombre)
    print("Extracción de ambos principales desplegados: 45 mm libres en las poses ensayadas.")


def margen_rueda(doc):
    import principales
    for lado, signo in (("D",1),("I",-1)):
        abajo = doc.getObject("RuedaPrincipal"+lado+"Abajo").Shape
        pivote = principales.PIVOTE
        centro = App.Vector(pivote.x, signo*pivote.y, pivote.z)
        piel = doc.getObject("PielInferior"+lado).Shape
        muestras = []
        for i in range(181):
            angulo = i/2
            rueda = abajo.copy()
            rueda.rotate(centro, App.Vector(1,0,0), -signo*angulo)
            muestras.append((rueda.distToShape(piel)[0], angulo))
        luz, angulo = min(muestras)
        assert luz >= 1, (lado,luz,angulo)
        print(f"Juego rueda 225SL {lado}–piel: {luz:.3f} mm a {angulo}°")


def medir(doc):
    vecinos = [(n,s,s.BoundBox) for n,s in tren.obstaculos(doc)]
    resultados = []
    for angulo in range(0, 91, 5):
        formas = tren.formas(angulo)
        for nombre, forma in formas.items():
            if forma.isNull() or not forma.isValid() or forma.Volume <= 0:
                raise ValueError(f"Forma inválida a {angulo}°: {nombre}")
        if angulo in (0,90):
            estado = "Abajo" if angulo == 0 else "Arriba"
            for nombre, forma in formas.items():
                guardada = doc.getObject(nombre + estado).Shape
                if (abs(guardada.Volume - forma.Volume) > .01 or
                        (guardada.optimalBoundingBox(False).Center -
                         forma.optimalBoundingBox(False).Center).Length > .001 or
                        guardada.cut(forma).Volume > .01 or forma.cut(guardada).Volume > .01):
                    raise ValueError("FCStd desactualizado: " + nombre + estado)
                formas[nombre] = guardada
        cruces = [(n, o, s.Volume) for n,o,s in tren.cruces(formas, vecinos)]
        principales_cruzados = [(n, o, v) for n,o,v in cruces
                                if n.endswith(("PrincipalD", "PrincipalI"))]
        if principales_cruzados:
            raise AssertionError(f"Interferencia de principales a {angulo}°: "
                                 f"{principales_cruzados}")
        resultados.extend((angulo, n, o, v) for n,o,v in cruces)
        if angulo == 90:
            marcas = {o.Label:o.Shape.Volume for o in doc.CrucesArriba.Group}
            medidos = {f"{n} / {o}":v for n,o,v in cruces}
            if (marcas.keys() != medidos.keys() or
                    any(abs(marcas[k]-v) > .01 for k,v in medidos.items())):
                raise ValueError("Las marcas de interferencia del FCStd no coinciden")
        nariz = sum(n.endswith("Nariz") for n,_,_ in cruces)
        print(f"{angulo:2d}°: {len(principales_cruzados)} interferencias principales; "
              f"{nariz} pares de nariz informativos", flush=True)
    return resultados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("avion", nargs="?", type=Path, default=ROOT / "freecad" / "Curare_40.FCStd")
    parser.add_argument("--csv", type=Path, default=Path(__file__).with_name("interferencias.csv"))
    args = parser.parse_args()
    doc = App.openDocument(str(args.avion.resolve()))
    validar_montaje(doc)
    medir_terminacion(doc)
    validar_despejes_delanteros(doc)
    comprobar_extraccion(doc)
    filas = medir(doc)
    margen_rueda(doc)
    with args.csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["angulo_deg", "tren", "obstaculo", "volumen_comun_mm3"])
        w.writerows((a,n,o,f"{v:.3f}") for a,n,o,v in filas)
    App.closeDocument(doc.Name)
    externos = [(a,n,o,round(v,3)) for a,n,o,v in filas
                if o not in ("CajaNariz", "PataNariz", "EjeNariz")]
    if externos:
        raise AssertionError(f"El tren invade su entorno: {externos}")
