"""Estaciones de la envolvente estructural entre F1 y el encuentro del ala.

Las coordenadas u,v son del raster MK 7098 × 4872 a 150 ppp. Los anclajes
de alzado se enlazan con el semiancho leído en planta; no se extrapola el
cono MK, que es una pieza separada delante de F1.
"""

ANCLAS = {"F1": 345, "F2": 925, "F3": 1728, "F5": 1743, "F11": 1848}

# Planta dibuja salida del motor, pero no acota el vaciado para el 55AX.
# Se conserva como envolvente de presentación; no se inventa una abertura.
APERTURAS_SIN_COTA = ("salida lateral del motor: envolvente, no corte")

# Canto exterior superior de NBU y cresta de cabina: lecturas del trazo grueso
# del alzado en el raster original 7098 × 4872, sin el cono delante de F1.
NBU_CRESTAS = (
    (345, 3659), (400, 3630), (500, 3585), (600, 3547),
    (650, 3530), (750, 3498), (850, 3470), (860, 3465),
)
CABINA_CRESTAS = (
    (863, 3463),
    (875, 3454), (900, 3439), (925, 3426), (942, 3417),
    (1000, 3390), (1100, 3351), (1200, 3323), (1300, 3307),
    (1400, 3298), (1600, 3291), (1700, 3294), (1750, 3296),
    (1800, 3299), (1848, 3302),
)

# Trazo grueso inferior de NBD1 medido en el alzado MK.
# Profundidad de cresta conserva la sección A–A y se interpola por estación.
NBD1 = (
    (350, 3990, 110), (375, 3999, 110), (400, 4008, 110),
    (450, 4025, 110), (500, 4044, 110), (550, 4068, 110),
    (600, 4092, 110), (650, 4120, 110), (700, 4150, 112),
    (750, 4177, 116), (800, 4200, 122), (850, 4218, 130),
    (875, 4225, 134), (900, 4232, 139), (925, 4237, 145),
    (942, 4239, 155),
)

# Sección A–A: el contorno grueso se aproxima por elipse (radios 155 × 153
# px), no por el bruto cuadrado punteado. Hacia F2 se conserva el ancho y los
# cantos de las vistas ortogonales; no hay sección intermedia acotada.
AA_RADII = (155, 153)
AA_CENTER_V = 3818


def cabin_rise(station, edge_v=3555):
    """Alzada sobre el canto conservado para deck_station y cierres F6/F7."""
    for (u0, v0), (u1, v1) in zip(CABINA_CRESTAS, CABINA_CRESTAS[1:]):
        if station <= u1:
            t = (station-u0)/(u1-u0)
            return edge_v - (v0 + (v1-v0)*t)
    return edge_v - CABINA_CRESTAS[-1][1]


def nbu_deck_stations(sides, half_width):
    """(u, canto lateral, semiancho, rise) para la cubierta NBU común."""
    def edge_v(u):
        for a, b in zip(sides, sides[1:]):
            if u <= b[0]:
                t = (u-a[0])/(b[0]-a[0])
                return a[2] + (b[2]-a[2])*t
        return sides[-1][2]

    return tuple((u, edge_v(u), half_width(u), edge_v(u)-crown)
                 for u, crown in NBU_CRESTAS)


def nbd1_stations(sides, overlap_mm, mm_per_px):
    """Devuelve (u, fondo, profundidad exterior) con unión lateral solapada.

    El borde superior exterior de la cuña se deriva del canto inferior del
    costado en cada sección. El solape vertical de 3,5 mm alcanza una banda
    real del costado; se recorta contra su BRep para evitar interferencia.
    """
    def side_bottom(u):
        for a, b in zip(sides, sides[1:]):
            if u <= b[0]:
                t = (u - a[0]) / (b[0] - a[0])
                return a[3] + (b[3] - a[3]) * t
        return sides[-1][3]

    return tuple(
        (u, bottom, max(depth, bottom - side_bottom(u) +
                        overlap_mm / mm_per_px))
        for u, bottom, depth in NBD1
    )


def envelope_sections(sides, half_width, side):
    """Envolvente F1–F11: A–A redonda, vistas MK y transición al F5/F11."""
    import math

    stations = sorted({u for u, *_ in NBD1} |
                      {u for u, _ in NBU_CRESTAS} |
                      {u for u, _ in CABINA_CRESTAS} |
                      {345, 925, 942, 1000, 1100, 1200, 1300, 1400, 1600,
                       1700, 1728, 1730, 1743, 1768, 1810, 1848})

    def interpolate(rows, u):
        for a, b in zip(rows, rows[1:]):
            if u <= b[0]:
                t = (u-a[0])/(b[0]-a[0])
                return a[1] + (b[1]-a[1])*t
        return rows[-1][1]

    def crown(u):
        if u <= NBU_CRESTAS[-1][0]:
            return interpolate(NBU_CRESTAS, u)
        if u < CABINA_CRESTAS[0][0]:
            t = (u-NBU_CRESTAS[-1][0])/(CABINA_CRESTAS[0][0]-NBU_CRESTAS[-1][0])
            return NBU_CRESTAS[-1][1] + (CABINA_CRESTAS[0][1]-NBU_CRESTAS[-1][1])*t
        return interpolate(CABINA_CRESTAS, u)

    def bottom(u):
        if u <= NBD1[-1][0]:
            return interpolate(tuple((row[0], row[1]) for row in NBD1), u)
        if u <= 1730:
            return interpolate(((942, NBD1[-1][1]), (1730, 4250)), u)
        aft = sides
        side_low = interpolate(tuple((row[0], row[3]) for row in aft), 1848)
        return interpolate(((1730, 4250), (1848, side_low)), u)

    sections = []
    for u in stations:
        if u < 345 or u > 1848:
            continue
        if u == 345:
            center, radius_v = AA_CENTER_V, AA_RADII[1]
            top, lower = center-radius_v, center+radius_v
        else:
            top, lower = crown(u), bottom(u)
            center, radius_v = (top+lower)/2, (lower-top)/2
        radius_y = AA_RADII[0] if u == 345 else half_width(u)/ (25.4/150)
        exponent = 2 + 6*min(1, max(0, (u-345)/(925-345)))
        points = []
        for i in range(64):
            theta = 2*math.pi*i/64
            cs, sn = math.cos(theta), math.sin(theta)
            ypx = radius_y * math.copysign(abs(cs)**(2/exponent), cs)
            v = center + radius_v * math.copysign(abs(sn)**(2/exponent), sn)
            points.append(side(u, v, ypx * (25.4/150)))
        sections.append(points)
    return sections


def trim_to_envelope(doc, envelope, keys):
    """Recorta el volumen exterior acotado; conserva la popa fuera del loft."""
    import FreeCAD as App
    import Part

    box = envelope.BoundBox
    margin = 0.1
    stock = Part.makeBox(box.XLength+2*margin, box.YLength+2*margin,
                         box.ZLength+2*margin,
                         App.Vector(box.XMin-margin, box.YMin-margin,
                                    box.ZMin-margin))
    outside = stock.cut(envelope).removeSplitter()
    for key in keys:
        obj = doc.getObject(key)
        if obj is None:
            continue
        if not outside.BoundBox.intersect(obj.Shape.BoundBox):
            continue
        clipped = obj.Shape.cut(outside).removeSplitter()
        solids = sorted(clipped.Solids, key=lambda solid: solid.Volume, reverse=True)
        if not solids:
            raise ValueError(f"La envolvente MK elimina toda la pieza {key}")
        clipped = solids[0] if len(solids) == 1 else Part.makeCompound(solids)
        if clipped.isNull() or not clipped.isValid() or clipped.Volume <= 0:
            raise ValueError(f"Recorte exterior inválido: {key}")
        obj.Shape = clipped
