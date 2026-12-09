"""Alma única de abedul de 3 mm para una semiala Curare 40.

Perfil láser en coordenadas (longitud desarrollada sobre spar, Z). La veta
principal de las caras sigue la longitud. El canto interior de ambos listones
se cepilla plano por estación para dar apoyo ancho; la cuña máxima calculada
en su sección es 0,28 mm. Confirmar ajuste y pegado sobre madera real.
"""
from math import hypot

THICKNESS = 3.0
REAR_FROM_SPAR = 5.0
STOCK = (920.0, 600.0)  # Abedul; veta larga paralela a Y/envergadura.
Y_END = 700.0
LOFT_STATIONS = (0.0, 110.0, 257.0, 443.0, 625.0, 699.0, 700.0)


def estaciones(ala):
    return tuple(zip(ala.NAMES, ala.STATIONS))


def _x(ala, y):
    # A flat sheet cannot follow the small spar kink at Y=625. Continue the
    # root-to-625 spar line to W13; ala.py must use this same line after 625.
    return x_trasera(ala, y) - _width(ala) / 2


def _slope(ala):
    return (ala.spar(625) - ala.spar(0)) / 625


def _width(ala):
    # Normal separation of x=k*y+b and x=k*y+b-W is W/hypot(1,k).
    return THICKNESS * hypot(1, _slope(ala))


def x_trasera(ala, y):
    """Cara trasera de 3 mm: spar recto + 5 mm (contrato para ala.py)."""
    return ala.spar(0) + _slope(ala) * y + REAR_FROM_SPAR


def _levels(ala, y):
    # Stay inside both rail faces across the sheet thickness; the slight
    # wedge is the chordwise airfoil slope, not a kink in the plywood panel.
    ys = loft_stations(ala)
    spans = tuple((center-t/2, center+t/2, center)
                  for _,center,t in _rib_centers(ala))
    levels = []
    for station in ys:
        source = next((center for lo,hi,center in spans
                       if lo-1e-8 <= station <= hi+1e-8), station)
        rear = x_trasera(ala, source)
        front = rear - _width(ala)
        levels.append((max(ala.lower(front,source),ala.lower(rear,source))+12,
                       min(ala.surf(front,source,0),ala.surf(rear,source,0))-12))
    bottoms,tops = zip(*levels)
    return _at(y, ys, bottoms), _at(y, ys, tops)


def _ys(ala):
    return list(loft_stations(ala))


def _developed(ala, ys):
    result = [0.0]
    for a, b in zip(ys, ys[1:]):
        result.append(result[-1] + hypot(b - a, _x(ala, b) - _x(ala, a)))
    return result


def _at(y, ys, values):
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        if a <= y <= b:
            f = (y - a) / (b - a)
            return values[i] * (1 - f) + values[i + 1] * f
    return values[0] if y < ys[0] else values[-1]


def _rib_centers(ala):
    # Raíz is the 3 mm ply centered at Y=1.5; all other centers are actual
    # stations, including the separate ApoyoUnion at Y=88.
    for i, (name, y) in enumerate(estaciones(ala)):
        yield name, (1.5 if i == 0 else float(y)), (3.0 if i <= 2 else 2.0)


def loft_stations(ala):
    stations = set(LOFT_STATIONS)
    for _,y,t in _rib_centers(ala):
        stations.update((y-t/2,y+t/2))
    return tuple(sorted(stations))


def ranuras(ala):
    """Lista de ranuras abiertas al borde inferior: nombre, u0, u1, Zmedio."""
    ys = _ys(ala)
    us = _developed(ala, ys)
    bottoms = [_levels(ala, y)[0] for y in ys]
    tops = [_levels(ala, y)[1] for y in ys]
    result = []
    for name, y, rib_t in _rib_centers(ala):
        # Proyección de la anchura real de costilla sobre el alma oblicua.
        du = rib_t * hypot(1, (x_trasera(ala, 1) - x_trasera(ala, 0)))
        u = _at(y, ys, us)
        bottom, top = _at(y, ys, bottoms), _at(y, ys, tops)
        result.append((name, max(0, u - du / 2), min(us[-1], u + du / 2),
                       (bottom + top) / 2))
    return tuple(result)


def perfil(ala):
    """Contorno láser cerrado (u,Z); las muescas no generan piezas sueltas."""
    ys = _ys(ala)
    us = _developed(ala, ys)
    lower = [_levels(ala, y)[0] for y in ys]
    upper = [_levels(ala, y)[1] for y in ys]
    slots = ranuras(ala)

    # One perimeter: upper edge root-to-tip, then lower edge tip-to-root.
    # At each cut, go up, across, and down; every notch stays open to the edge.
    edge = []
    cursor = us[-1]
    for name, a, b, mid in reversed(slots):
        edge.extend((p for p in reversed(list(zip(us, lower)))
                     if b + 1e-8 < p[0] < cursor - 1e-8))
        if b < us[-1] - 1e-8:
            edge.append((b, _at(b, us, lower)))
        edge.extend(((b, mid), (a, mid)))
        if a > us[0] + 1e-8:
            edge.append((a, _at(a, us, lower)))
        cursor = a
    edge.extend(p for p in reversed(list(zip(us, lower))) if p[0] < cursor - 1e-8)
    return list(zip(us, upper)) + edge


def perfil_costilla(ala, name, y, t, poly):
    """Abre en el borde superior el encastre para el alma; no toca refuerzos.

    Llamar sólo a costillas principales de `parts()`. Los calados de tren de
    W6/W15 siguen siendo independientes y no se anulan.
    """
    if name not in dict(estaciones(ala)) or name.startswith("W15") or name.startswith("W16"):
        return list(poly)
    center_y = 1.5 if name == "Raiz" else float(y)
    x = _x(ala, center_y)
    s = ala.spar(center_y)
    bottom, top = _levels(ala, center_y)
    # Match the flat inner seats and relieve the outer edges to the lofted
    # rail envelope across the rib thickness; this avoids tiny wood clashes.
    poly = list(poly)
    seat_margin = abs(_slope(ala)) * t / 2 + .01
    for xseat, old_x in ((s-seat_margin, s), (s+5+seat_margin, s+5)):
        across = (center_y-t/2, center_y, center_y+t/2)
        changes = ((ala.surf(old_x,center_y,0)-12,top),
                   (ala.lower(old_x,center_y)+12,bottom),
                   (ala.surf(old_x,center_y,0)-2,
                    min(ala.surf(old_x,y,0)-2 for y in across)),
                   (ala.lower(old_x,center_y)+2,
                    max(ala.lower(old_x,y)+2 for y in across)))
        for old, new in changes:
            indexes = [i for i, (px, pz) in enumerate(poly)
                       if abs(px - old_x) < 1e-7 and abs(pz - old) < 1e-5]
            if not indexes:
                raise ValueError(f"{name} Y={center_y}: falta el asiento del larguero")
            for i in indexes:
                poly[i] = (xseat, new)
    # Rib is extruded at fixed X across its Y thickness; include the web's
    # oblique sweep through that thickness so the interlock actually assembles.
    half_x = _width(ala) / 2 + abs(_slope(ala)) * t / 2
    x0, x1 = x - half_x, x + half_x
    depth = (bottom + top) / 2

    def crossing(a, b, target):
        if (a[0] - target) * (b[0] - target) > 0 or a[0] == b[0]:
            return None
        f = (target - a[0]) / (b[0] - a[0])
        return (target, a[1] * (1 - f) + b[1] * f)

    hits0 = [(i, crossing(poly[i], poly[(i + 1) % len(poly)], x0))
             for i in range(len(poly))]
    hits1 = [(i, crossing(poly[i], poly[(i + 1) % len(poly)], x1))
             for i in range(len(poly))]
    hits0 = [(i, p) for i, p in hits0 if p]
    hits1 = [(i, p) for i, p in hits1 if p]
    if not hits0 or not hits1:
        raise ValueError(f"{name} Y={center_y}: el perfil no cruza el encastre del alma")
    # The existing 5x10 spar pocket creates a second crossing at its outer
    # edge; choose its lower seat, which is the actual web/beam contact face.
    seat_end = ala.spar(center_y) + 5
    z0 = ala.surf(x0, center_y, 0) - 12
    z1 = ala.surf(x1, center_y, 0) - (12 if x1 <= seat_end + 1e-8 else 2)
    i0, p0 = min(hits0, key=lambda item: abs(item[1][1] - z0))
    i1, p1 = min(hits1, key=lambda item: abs(item[1][1] - z1))
    if not bottom < depth < min(p0[1], p1[1]) or i0 > i1:
        raise ValueError(f"{name} Y={center_y}: encastre incompatible con el perfil")

    # Main rib profiles traverse their upper contour in increasing X.
    return (list(poly[:i0 + 1]) + [p0, (x0, depth), (x1, depth), p1] +
            list(poly[i1 + 1:]))


def forma(ala):
    """Sólido FreeCAD del panel, con ranuras compatibles con perfil()."""
    import Part
    from FreeCAD import Vector

    ys = _ys(ala)
    sections = []
    for y in ys:
        rear = x_trasera(ala, y)
        bottom, top = _levels(ala, y)
        points = [Vector(rear - _width(ala), y, bottom), Vector(rear, y, bottom),
                  Vector(rear, y, top), Vector(rear - _width(ala), y, top)]
        sections.append(Part.makePolygon(points + points[:1]))
    solid = Part.makeLoft(sections, True, True)
    for name, a, b, mid in ranuras(ala):
        # Cut across X; the profile remains one connected panel because the
        # slot opens only from its lower edge and stops before the upper bridge.
        ya = _at(a, _developed(ala, ys), ys)
        yb = _at(b, _developed(ala, ys), ys)
        x = _x(ala, (ya + yb) / 2)
        solid = solid.cut(Part.makeBox(12, yb - ya, 100,
                                       Vector(x - 6, ya, mid - 100)))
    return solid.removeSplitter()
