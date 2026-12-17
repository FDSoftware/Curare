"""Capó partido del Hybrid. Coordenadas del fuselaje; las tapas salen en ±Y."""
import csv
import json
from math import cos, radians, sin

import FreeCAD as App
import Part
import MeshPart

from fuselaje.montaje import PLATO, V, X, Y, Z

PARED = 1.8
JUNTA = .4
CORTE = -222
TAPAS = ("CapoIzquierdo", "CapoServicio")
# X, semiancho, vientre, lomo y radio de esquina (mm).
PERFILES = [(-309, 30.5, 21, 82, 29.5), (-292, 33, 14, 96, 18),
            (-270, 36, 1, 106, 10), (-246, 36, -10, 114, 9),
            (CORTE-.5, 36, -16, 120, 6)]
# Taladros sobre los costados y dos tornillos transversales en el morro.
TRASEROS = {"I": (16, 54, 99), "D": (54, 99)}
FRENTE = (11, 94.5)


def _perfil(x, b, inf, sup, r, e):
    """Redondeos concéntricos: mismo número y orden de aristas en cada estación."""
    aristas = []
    for y, z, a in ((b-r, sup-r, 0), (r-b, sup-r, 90),
                    (r-b, inf+r, 180), (b-r, inf+r, 270)):
        puntos = [V(x, y+(r-e)*cos(radians(t)), z+(r-e)*sin(radians(t)))
                  for t in (a, a+45, a+90)]
        if aristas:
            aristas.append(Part.makeLine(fin, puntos[0]))
        else:
            inicio = puntos[0]
        aristas.append(Part.Arc(*puntos).toShape())
        fin = puntos[-1]
    return Part.Wire(aristas+[Part.makeLine(fin, inicio)])


def _casco():
    exterior = Part.makeLoft([_perfil(*p, 0) for p in PERFILES], True, True)
    interior = Part.makeLoft([_perfil(*p, PARED) for p in PERFILES], True, True)
    # Dejar una cara frontal detrás del cono, libre para la salida lateral.
    interior = interior.common(Part.makeBox(110, 130, 170, V(-307, -65, -30)))
    casco = exterior.cut(interior)
    return casco.cut(Part.makeCylinder(18, 10, V(-312, 0, 51), X))


def _ventana(x, z, ancho, alto, radio, lado):
    t = Part.makeBox(ancho, 60, alto, V(x, 0 if lado > 0 else -60, z))
    return t.makeFillet(radio, [a for a in t.Edges if a.BoundBox.YLength > 59])


def adaptar(f):
    """Conservar intactos F1 y sus refuerzos. El labio posterior une con la cabina."""
    del f["F0"]
    sierra = Part.makeBox(150, 120, 200, V(CORTE-150, -60, -40))
    f["RemateCabina"] = f.pop("TapaProa").cut(sierra)
    for mano, signo in (("I", -1), ("D", 1)):
        n = "Costado"+mano
        forma = f[n].cut(sierra)
        for z in TRASEROS[mano]:
            # Asiento plano de la oreja y alojamiento del casquillo pegado.
            forma = forma.cut(Part.makeBox(14, 6, 13, V(CORTE-1, 34 if signo > 0 else -40, z-6.5)))
            forma = forma.cut(Part.makeCylinder(2.1, 5, V(-215, 29.9*signo, z), Y*signo))
        f[n] = forma


def piezas():
    casco = _casco()
    tapas, herrajes = {}, {}
    for mano, signo, nombre in zip("ID", (-1, 1), TAPAS):
        inicio = JUNTA/2 if signo > 0 else -60-JUNTA/2
        tapa = casco.common(Part.makeBox(120, 60, 180, V(-320, inicio, -40)))
        if signo > 0:
            # La culata y la admisión salen por el lateral. Abrir el vientre hasta
            # la junta para que ningún labio de la tapa rodee el silenciador.
            # El borde sigue las aletas, bajando sobre las prensas a ambos lados.
            perfil = [(-306, 20), (-306, 82), (-282, 82), (-277, 73.5),
                      (-269, 73.5), (-262, 77.5), (-244, 77.5),
                      (-236, 75.5), (-222, 75.5), (-222, 20)]
            borde = [V(x, 0, z) for x, z in perfil]
            limite = Part.Face(Part.makePolygon(borde+borde[:1])).extrude(Y*65)
            tapa = tapa.cut(_ventana(-304, 24, 79, 58, 6, signo).common(limite))
            tapa = tapa.cut(_ventana(-286, -40, 80, 79, 5, signo))
        else:
            for z in (35, 49, 63):
                tapa = tapa.cut(_ventana(-296, z, 24, 7, 3, signo))
        for i, z in enumerate(TRASEROS[mano]):
            pie = Part.makeBox(17, 3, 12, V(-227, 34 if signo > 0 else -37, z-6))
            pie = pie.makeFillet(3, [a for a in pie.Edges if a.BoundBox.YLength > 2.9
                                      and a.BoundBox.XMin > -211])
            tapa = tapa.fuse(pie)
            p = V(-215, 37*signo, z)
            tapa = tapa.cut(Part.makeCylinder(1.45, 6, p+Y*signo, -Y*signo))
            _tornillo(herrajes, mano+str(i+1), p, signo, 6, 3)
        for i, z in enumerate(FRENTE):
            oreja = Part.makeBox(10, 5, 15, V(-303, 0 if signo > 0 else -5, 7 if i == 0 else 83.5))
            oreja = oreja.makeFillet(2, [a for a in oreja.Edges if a.BoundBox.YLength > 4.9])
            tapa = tapa.fuse(oreja)
            origen = V(-298, 0, z)
            tapa = tapa.cut(Part.makeCylinder(1.45, 12, origen-Y*6, Y))
            if signo < 0:
                tapa = tapa.cut(Part.makeCylinder(2.1, 4.2, origen+Y*.1, -Y))
            else:
                _tornillo(herrajes, "Frente"+str(i+1), origen+Y*5, 1, 10, 5)
        tapas[nombre] = tapa.removeSplitter()
    return tapas, herrajes


def _tornillo(piezas, sufijo, p, signo, largo, apoyo):
    eje = Y*signo
    piezas["TornilloCapo"+sufijo] = Part.makeCylinder(1.25, largo, p, -eje).fuse(
        Part.makeCylinder(2.4, 1.6, p, eje))
    inicio = p-eje*apoyo
    piezas["CasquilloCapo"+sufijo] = Part.makeCylinder(2, 4, inicio, -eje).cut(
        Part.makeCylinder(1.25, 6, inicio+eje, -eje))


def imprimir(destino, piezas):
    for n in TAPAS:
        s = piezas[n].copy()
        # El semianillo frontal es plano. La junta lateral deja 0,2 mm por lado.
        s.rotate(V(), Y, -90)
        b = s.optimalBoundingBox(False)
        s.translate(-V(b.XMin, b.YMin, b.ZMin))
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.03, AngularDeflection=.1, Relative=False)
        assert m.isSolid() and abs(m.BoundBox.ZMin) < .001, n
        m.write(str(destino/(n+".stl")))


def accesos():
    """Envolventes independientes: eje de aguja y cuatro llaves, no piezas del avión."""
    a = V(sin(radians(42.5)), -cos(radians(42.5)), 0)
    yield "Aguja", V(23.3, -13, 28.5)+a*36.1, a, 5, 55
    for lado, y in (("Sup", -23.5), ("Inf", 23.5)):
        for extremo, x in (("Del", 41.9), ("Tras", 78.9)):
            # Las dos cabezas inferiores quedan detrás del colector del E-3071.
            v = {"InfDel": V(-.33, 0, 1), "InfTras": V(.33, 0, 1),
                 "SupDel": V(.14, -.1, 1), "SupTras": Z}[lado+extremo]
            yield "PernoBancada"+lado+extremo, V(x, y, 13.51), v/v.Length, 1.5, 90


def comprobar_servicio(p, destino):
    """Verificar en los sólidos reabiertos, no sólo en la vista explotada."""
    cajas = {n: s.optimalBoundingBox(False) for n, s in p.items()}
    filas, guias = [], []
    for n in TAPAS:
        for k in ("AX55_motor", "AX55_E3071", "Cono57"):
            d = p[n].distToShape(p[k])[0]
            assert d > 1.5, (n, k, d)
            filas.append((n, 0, k, round(d, 3)))
    for n in p:
        if not n.startswith("TornilloCapo"):
            continue
        signo = -1 if n.startswith("TornilloCapoI") else 1
        centro = cajas[n].Center
        centro.y = signo*(5.01 if "Frente" in n else 37.01)
        paso = Part.makeCylinder(2.4, 85, centro, Y*signo)
        for k, t in p.items():
            if k != n and cajas[k].intersect(paso.BoundBox):
                assert paso.common(t).Volume < .001, (n, k)

    # Primero se quitan los dos tornillos del frente y los dos de estribor.
    fijos = {n for n in p if not n.startswith(("TornilloCapoFrente", "TornilloCapoD"))}
    for n, signo in (("CapoServicio", 1), ("CapoIzquierdo", -1)):
        fijos.remove(n)
        if signo < 0:
            fijos = {k for k in fijos if not k.startswith(("TornilloCapoI", "CasquilloCapoFrente"))}
        for avance in (*range(2, 41, 2), 50, 65, 85):
            q = p[n].copy()
            q.translate(Y*(signo*avance))
            caja = q.optimalBoundingBox(False)
            for k in sorted(fijos):
                if not caja.intersect(cajas[k]):
                    continue
                d = q.distToShape(p[k])[0]
                assert d > .01, (n, avance, k, d)
                if k in ("AX55_motor", "AX55_E3071"):
                    filas.append((n, avance, k, round(d, 3)))
        if signo < 0:
            break
        for objetivo, a, v, r, largo in accesos():
            inicio, eje = PLATO.multVec(a), PLATO.Rotation.multVec(v)
            t = Part.makeCylinder(r, largo, inicio, eje)
            guias.append([list(inicio), list(inicio+eje*largo), r])
            zona = t.optimalBoundingBox(False)
            zona.enlarge(10)
            for k in sorted(fijos-{objetivo}):
                if not zona.intersect(cajas[k]):
                    continue
                d = t.distToShape(p[k])[0]
                assert d > .01, (objetivo, k, d)
                if d < 10:
                    filas.append((objetivo, "", k, round(d, 3)))
    with (destino/"servicio.csv").open("x", newline="") as f:
        t = csv.writer(f, lineterminator="\n")
        t.writerow(["componente_o_acceso", "extraccion_mm", "vecino", "distancia_mm"])
        t.writerows(filas)
    (destino/"accesos.scad").write_text("accesos = "+json.dumps(guias)+";\n")
    print("Capó: 7 pasos de tornillo, dos retiradas laterales y 5 accesos sin cruces")
