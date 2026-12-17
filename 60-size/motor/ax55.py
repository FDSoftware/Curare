"""Envolventes locales del O.S. MAX-55AX y su E-3071, en mm."""

from math import cos, radians, sin

from FreeCAD import Vector as V
import Part


X = V(1, 0, 0)
Y = V(0, 1, 0)
Z = V(0, 0, 1)
C = 60.4  # estación del cilindro desde el plato


def _redondo(r, inicio, fin):
    eje = V(*fin) - V(*inicio)
    return Part.makeCylinder(r, eje.Length, V(*inicio), eje)


def _unir(formas):
    union = formas[0].multiFuse(formas[1:]).removeSplitter()
    solido, = union.Solids
    return solido


def _carter():
    formas = [
        # Eje, plato, alojamiento delantero, cárter y tapa.
        Part.makeCylinder(3.175, 27.2, V(-27.2, 0, 0), X),
        Part.makeCylinder(12.7, 6, V(), X),
        Part.makeCylinder(13.3, 3.5, V(5.5, 0, 0), X),
        Part.makeCylinder(11, 3, V(9, 0, 0), X),
        Part.makeCylinder(14, 7, V(10, 0, 0), X),
        Part.makeCone(13, 18, 24, V(16, 0, 0), X),
        Part.makeCylinder(18, 42, V(40, 0, 0), X),
        Part.makeCylinder(16, 3, V(79.4, 0, 0), X),
        Part.makeBox(10, 5, 4, V(C - 5, -2.5, -18.5)),
        Part.makeBox(29, 51, 6, V(C - 14.5, -25.5, 0)),
    ]
    for y in (-13, 13):
        for z in (-13, 13):
            formas.append(Part.makeCylinder(3, 13, V(72.4, y, z), X))
    cuerpo = _unir(formas)
    for x in (C - 8.75, C + 8.75):
        for y in (-22, 22):
            cuerpo = cuerpo.cut(Part.makeCylinder(1.6, 8, V(x, y, -1)))
    return cuerpo


def _cilindro():
    # Planta de las aletas con esquinas truncadas.
    vertices = [(-22, -14), (-7, -21), (15, -18), (22, -14),
                (22, 14), (15, 18), (-7, 21), (-22, 14)]

    def aleta(z, alto):
        borde = Part.makePolygon([V(C + x, y, z) for x, y in vertices + vertices[:1]])
        return Part.Face(borde).extrude(Z * alto)

    formas = [
        Part.makeCylinder(17, 51, V(C, 0, 10)),
        Part.makeBox(44, 12, 10, V(C - 22, 9, 31.7)),
        aleta(57, 5),
        Part.makeCylinder(6, 7, V(C, 0, 62)),
        Part.makeCylinder(1.5, 7.6, V(C, 0, 68)),
    ]
    for i in range(12):
        z = 25 + 2.7 * i
        if 30 < z < 42:
            formas.append(Part.makeCylinder(18.5, 1, V(C, 0, z)))
        else:
            formas.append(aleta(z, 1))
    for y in range(-18, 19, 3):
        largo = 42 - max(0, abs(y) - 12) * 2
        formas.append(Part.makeBox(largo, 1, 11.6, V(C - largo / 2, y - .5, 61)))
    return formas


def _carburador():
    centro = V(C - 37.1, 0, 28.5)
    admision = V(-sin(radians(15)), 0, cos(radians(15)))
    a = radians(42.5)
    aguja = V(sin(a), -cos(a), 0)
    base = centro + V(0, -13, 0)
    return [
        Part.makeCylinder(10, 31, centro - admision * 21, admision),
        Part.makeCylinder(7.5, 8, centro + admision * 9, admision),
        Part.makeCylinder(9, 23, centro - Y * 11.5, Y),
        Part.makeCylinder(6, 43, centro - Y * 26, Y),
        Part.makeCylinder(4.5, 9, centro + Y * 15, Y),
        Part.makeBox(5, 2, 16, centro + V(-2.5, 22, -15)),
        Part.makeCylinder(4, 24, base, aguja),
        Part.makeCylinder(3, 8, base + aguja * 23, aguja),
        Part.makeCylinder(3.8, 7, base + aguja * 29, aguja),
        _redondo(2, (29, -12, 28.5), (45, -21, 28.5)),
    ]


def _silenciador():
    # Eje inclinado en planta; estaciones axiales relativas al cilindro.
    a = radians(4)
    eje = V(cos(a), sin(a), 0)
    origen = V(C, 67, 44.5)
    perfil = [(-33, 3), (-29, 13), (-12, 17.5), (4, 19),
              (36, 19), (37, 18), (58, 17), (93, 11), (97, 5), (101, 3)]
    formas = [
        Part.makeBox(44, 10, 10, V(C - 22, 21, 31.7)),
        Part.makeBox(36, 28, 9, V(C - 18, 30, 32.2)),
        _redondo(2.5, (85, 57, 55), (85, 43, 59)),
    ]
    salida = V(21.5, 10, 8)
    salida.normalize()
    # La cota 106,5 llega al borde posterior de la boca oblicua.
    extremo = V(C + 106.5 - 5.5 * (1 - salida.x**2)**.5, 92, 60)
    formas.append(Part.makeCylinder(5.5, 25, extremo - salida * 25, salida))
    for (s, r), (t, radio) in zip(perfil, perfil[1:]):
        inicio = origen + eje * s
        if r == radio:
            formas.append(Part.makeCylinder(r, t - s, inicio, eje))
        else:
            formas.append(Part.makeCone(r, radio, t - s, inicio, eje))
    for x in (-14, -11, -8, -5, -2, 2, 5, 8, 11, 14):
        formas.append(Part.makeBox(1, 21, 11, V(C + x - .5, 31, 31.2)))
    return _unir(formas)


def piezas() -> dict[str, Part.Shape]:
    """Dos sólidos en el mismo sistema local; escape en +Y."""
    return {
        "AX55_motor": _unir([_carter(), *_cilindro(), *_carburador()]),
        "AX55_E3071": _silenciador(),
    }
