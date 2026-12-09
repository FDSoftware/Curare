"""Cuadernas aligeradas de radio; sección de corte en coordenadas Y/Z, mm."""


def crear(doc, x, pasos):
    """Devuelve una cuaderna única de abedul 3 mm en X=x..x+3."""
    import FreeCAD as App
    import Part

    if x not in (435, 556):
        raise ValueError("Las estaciones admitidas son X=435 y X=556 mm")
    pasos = tuple(pasos)
    if len(pasos) != 2:
        raise ValueError("Se requieren los dos pasos cilíndricos Ø9")
    for paso in pasos:
        cilindros = [f.Surface for f in paso.Faces
                     if isinstance(f.Surface, Part.Cylinder)]
        if not any(abs(c.Radius - 4.5) < 0.001 for c in cilindros):
            raise ValueError("Cada paso debe ser un sólido cilíndrico de radio 4,5 mm")

    lateral_i, lateral_d = doc.LateralI.Shape, doc.LateralD.Shape
    techo, fondo = doc.F11.Shape, doc.F12.Shape
    def vertices(section):
        return [v.Point for wire in section for v in wire.Vertexes]

    xm = x + 1.5
    vi = vertices(lateral_i.slice(App.Vector(1, 0, 0), xm))
    vd = vertices(lateral_d.slice(App.Vector(1, 0, 0), xm))
    vr = vertices(techo.slice(App.Vector(1, 0, 0), xm))
    vf = vertices(fondo.slice(App.Vector(1, 0, 0), xm))
    if not all((vi, vd, vr, vf)):
        raise ValueError(f"No se cruzan todos los apoyos en X={xm}")
    # Un margen de 0,5 mm entra en cada piel: al sustraer los BRep quedan
    # superficies de apoyo biseladas y no fragmentos por fuera del fuselaje.
    ymin = max(p.y for p in vi) - 0.5
    ymax = min(p.y for p in vd) + 0.5
    zmin = max(p.z for p in vf) - 0.5
    zmax = max(p.z for p in vr) + 0.5
    bruto = Part.makeBox(3, ymax - ymin, zmax - zmin,
                         App.Vector(x, ymin, zmin))
    shape = bruto
    for apoyo in (lateral_i, lateral_d, techo, fondo):
        if shape.BoundBox.intersect(apoyo.BoundBox):
            shape = shape.cut(apoyo)
    interior = App.Vector(xm, 0, 65)
    solids = [s for s in shape.Solids if s.isInside(interior, 0.01, True)]
    if len(solids) != 1:
        raise ValueError("No se aisló el alma interior bajo el arco de F11; "
                         f"candidatos={len(solids)}")
    shape = solids[0]

    # Dos ventanas poligonales de corte láser dejan alma central para los
    # empujadores y cordones perimetrales continuos hasta los cuatro apoyos.
    # Sus límites son más estrechos en la cuaderna trasera, donde el fuselaje
    # converge. El canto que toca F11/F12 se determina por el BRep, no por
    # una aproximación en el plano medio.
    y = 15.5 if x == 435 else 10.5
    bottom = 16 if x == 435 else 26
    windows = [
        [(-y, bottom), (y, bottom), (y, 39), (-y, 39)],
        [(-y, 69), (y, 69), (y, 112), (-y, 112)],
    ]
    for loop in windows:
        wire = Part.makePolygon([App.Vector(x - 1, yy, z)
                                 for yy, z in loop + loop[:1]])
        cutter = Part.Face(wire).extrude(App.Vector(5, 0, 0))
        shape = shape.cut(cutter)
    for paso in pasos:
        shape = shape.cut(paso)

    shape = shape.removeSplitter()
    solids = sorted(shape.Solids, key=lambda s: s.Volume, reverse=True)
    if len(solids) != 1:
        raise ValueError("La cuaderna debe ser una pieza conectada; "
                         f"sólidos={[(round(s.Volume, 3), s.CenterOfMass) for s in solids]}")
    shape = solids[0]
    if shape.isNull() or not shape.isValid() or shape.Volume <= 0:
        raise ValueError("La cuaderna resultó inválida")
    return shape


_LASER_DEFLECTION = 0.01
_LASER_OUTER_MARGIN = 0.05


def _area(loop):
    return abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(loop, loop[1:] + loop[:1])) / 2)


def _projected_face(loop):
    import FreeCAD as App
    import Part

    points = [App.Vector(0, y, z) for y, z in loop]
    return Part.Face(Part.makePolygon(points + points[:1]))


def _outward_offset(loop, distance):
    """Offset polygonal outline outwards; loop orientation may be either way."""
    import math

    area = sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(loop, loop[1:] + loop[:1]))
    sign = 1 if area > 0 else -1
    result = []
    for i, point in enumerate(loop):
        before, after = loop[i - 1], loop[(i + 1) % len(loop)]
        e1 = (point[0] - before[0], point[1] - before[1])
        e2 = (after[0] - point[0], after[1] - point[1])
        l1, l2 = math.hypot(*e1), math.hypot(*e2)
        if min(l1, l2) < 1e-8:
            continue
        n1 = (sign * e1[1] / l1, -sign * e1[0] / l1)
        n2 = (sign * e2[1] / l2, -sign * e2[0] / l2)
        bisector = (n1[0] + n2[0], n1[1] + n2[1])
        denom = bisector[0] * n1[0] + bisector[1] * n1[1]
        if denom < 0.25:
            scale = distance
        else:
            scale = min(distance / denom, 4 * distance)
        result.append((point[0] + bisector[0] * scale,
                       point[1] + bisector[1] * scale))
    return result


def _section_profile(shape, station):
    import FreeCAD as App
    import math

    wires = shape.slice(App.Vector(1, 0, 0), station)
    loops = []
    for wire in wires:
        points = [(p.y, p.z) for p in wire.discretize(
            Deflection=_LASER_DEFLECTION)]
        if len(points) >= 4:
            if math.hypot(points[0][0] - points[-1][0],
                          points[0][1] - points[-1][1]) < 1e-7:
                points.pop()
            loops.append(points)
    if len(loops) != 5:
        raise ValueError(f"Sección X={station:.3f}: se esperaban 5 loops, "
                         f"se obtuvieron {len(loops)}")
    outer = max(loops, key=_area)
    holes = [loop for loop in loops if loop is not outer]
    return outer, holes


def contornos_laser(obj, x=None):
    """Proyección Y/Z conservadora; devuelve exterior y huecos comunes."""
    import FreeCAD as App
    import math

    shape = obj.Shape if hasattr(obj, "Shape") else obj
    if x is None:
        name = getattr(obj, "Name", "") + " " + getattr(obj, "Label", "")
        x = 435 if "Media" in name else 556 if "Trasera" in name else None
    if x is None:
        raise ValueError("Indique la estación X para extraer el contorno Y/Z")

    profiles = [_section_profile(shape, x + dx) for dx in (0.02, 0.75, 1.5, 2.25, 2.98)]
    outer_index = max(range(len(profiles)),
                      key=lambda i: _area(profiles[i][0]))
    outer = profiles[outer_index][0]
    outer_face = _projected_face(_outward_offset(outer, _LASER_OUTER_MARGIN))
    for i, (outline, _) in enumerate(profiles):
        if i == outer_index:
            continue
        assert _projected_face(outline).cut(outer_face).Area < 0.02, (
            "El contorno máximo no contiene toda la proyección", x, i)

    # Los vaciados son la intersección en las cinco secciones: el bruto no
    # elimina madera que el bisel o la oblicuidad del taladro aún ocupan.
    hole_faces = [[_projected_face(loop) for loop in holes]
                  for _, holes in profiles]
    remaining = [list(faces) for faces in hole_faces[1:]]
    common_holes = []
    for first in hole_faces[0]:
        center = first.CenterOfMass
        common = first
        for faces in remaining:
            match = min(faces, key=lambda face:
                        (face.CenterOfMass - center).Length)
            faces.remove(match)
            common = common.common(match)
        if common.Area > 0.1:
            common_holes.extend(common.Faces)

    paths = [_outward_offset(outer, _LASER_OUTER_MARGIN)]
    for hole in common_holes:
        for wire in hole.Wires:
            points = [(p.y, p.z) for p in wire.discretize(
                Deflection=_LASER_DEFLECTION)]
            if len(points) >= 4:
                if math.hypot(points[0][0] - points[-1][0],
                              points[0][1] - points[-1][1]) < 1e-7:
                    points.pop()
                paths.append(points)
    if len(paths) != 5:
        raise ValueError(f"Perfil láser X={x}: 1 exterior y 4 huecos, "
                         f"obtenidos {len(paths)-1}")
    return paths


def _laser_extrusion(loops, x):
    import FreeCAD as App
    import Part

    outer = _projected_face(loops[0])
    blank = outer
    for loop in loops[1:]:
        blank = blank.cut(_projected_face(loop))
    return blank.extrude(App.Vector(3, 0, 0)).translated(App.Vector(x, 0, 0))


def verificar(doc, x, shape, pasos, anterior=None):
    """QA reutilizable: pieza única, apoyos, agujeros libres y masa relativa."""
    import FreeCAD as App

    assert shape.isValid() and len(shape.Solids) == 1 and shape.Volume > 0
    contact_areas = {}
    for key in ("LateralI", "LateralD", "F11", "F12"):
        apoyo = doc.getObject(key).Shape
        assert shape.common(apoyo).Volume < 0.001, (key, "penetración")
        area = sum(a.common(b).Area for a in shape.Faces for b in apoyo.Faces
                   if a.BoundBox.intersect(b.BoundBox))
        assert area > 0.1, (key, "sin apoyo", area)
        contact_areas[key] = area
    assert contact_areas["F11"] > 80, ("apoyo continuo bajo F11",
                                        contact_areas["F11"])
    roof_contacts = [a.common(b) for a in shape.Faces for b in doc.F11.Shape.Faces
                     if a.BoundBox.intersect(b.BoundBox)]
    roof_points = [v.Point for face in roof_contacts if face.Area > 0.001
                   for v in face.Vertexes]
    side_points = [v.Point for key in ("LateralI", "LateralD")
                   for wire in doc.getObject(key).Shape.slice(
                       App.Vector(1, 0, 0), x + 1.5)
                   for v in wire.Vertexes]
    roof_span = max(p.y for p in roof_points) - min(p.y for p in roof_points)
    inside_span = max(p.y for p in side_points if p.y < 0) * -1 + \
        min(p.y for p in side_points if p.y > 0)
    assert roof_span >= 0.95 * inside_span, (
        "F11 no contacta prácticamente entre costados", roof_span, inside_span)
    for paso in pasos:
        assert shape.common(paso).Volume < 0.001, "interferencia con paso Ø9"
    clearances = {}
    for key in ("VarillaFusDireccion", "VarillaFusProfundidad"):
        rod = doc.getObject(key).Shape
        assert shape.common(rod).Volume < 0.001, (key, "interferencia")
        gap = shape.distToShape(rod)[0]
        assert gap >= 1.9, (key, "luz radial Ø9/Ø5", gap)
        clearances[key] = gap
    supports = {"LateralI", "LateralD", "F11", "F12",
                "GuiaRadioMedia", "GuiaRadioTrasera"}
    collisions = {}
    for obj in doc.FuselajeEmpenaje.Group:
        if (obj.Name in supports or obj.Name.startswith("VarillaFus") or
                obj.Name.startswith("QA")):
            continue
        other = obj.Shape
        if shape.BoundBox.intersect(other.BoundBox):
            volume = shape.common(other).Volume
            if volume > 0.001:
                collisions[obj.Name] = volume
    assert not collisions, ("interferencia con otros elementos", collisions)
    loops = contornos_laser(shape, x)
    assert len(loops) == 5, ("contorno exterior, dos ventanas y dos pasos", len(loops))
    laser_blank = _laser_extrusion(loops, x)
    missing_volume = shape.cut(laser_blank).Volume
    assert missing_volume < 0.001, ("el bruto extruido no contiene la cuaderna",
                                     missing_volume)
    report = {
        "x": x,
        "volume_mm3": shape.Volume,
        "area_mm2": shape.Area,
        "mass_g_at_1_2": shape.Volume * 0.0012,
        "laser_loops": len(loops),
        "laser_missing_volume_mm3": missing_volume,
        "solid_count": len(shape.Solids),
        "contact_area_mm2": contact_areas,
        "F11_contact_span_y_mm": roof_span,
        "min_clearance_to_rods_mm": clearances,
        "other_collision_count": len(collisions),
        "volume_ratio_to_section_envelope": shape.Volume /
        (3 * (max(p[0] for loop in loops for p in loop) -
              min(p[0] for loop in loops for p in loop)) *
         (max(p[1] for loop in loops for p in loop) -
          min(p[1] for loop in loops for p in loop))),
    }
    if anterior is not None:
        report["volume_ratio_to_plate"] = shape.Volume / anterior.Volume
    return report
