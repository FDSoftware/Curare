"""F4 completa y cierres desmontables de cabina; cotas en mm."""


def instalar(doc, group):
    import math
    import FreeCAD as App
    import Part
    from fuselaje import ANGLE, MM as MODEL_MM, half_width, side

    V = App.Vector
    axis = V(math.cos(ANGLE), 0, math.sin(ANGLE))

    def wire(points):
        return Part.makePolygon(points + points[:1])

    def add_laser_axes(obj, normal):
        for name, value in (("LaserNormal", normal),
                            ("LaserAxis1", V(0, 1, 0)),
                            ("LaserAxis2", normal.cross(V(0, 1, 0)))):
            obj.addProperty("App::PropertyVector", name, "Corte láser")
            setattr(obj, name, value)

    def face_at(u, points):
        face = Part.Face(wire([side(u, v, y * MODEL_MM) for y, v in points]))
        if face.normalAt(0, 0).dot(axis) < 0:
            face.reverse()
        return face

    # F4 conserva la única pieza de abedul de 3 mm y el alojamiento inferior
    # existente; el arco sigue el intradós de F11 en la estación de la cuaderna.
    u = 3650
    width = half_width(u) - 3
    arch = [(-1, 0), (-.87, .55), (-.5, .88), (0, 1),
            (.5, .88), (.87, .55), (1, 0)]
    top = [(width * f / MODEL_MM, 3425 - 54 * h + 2 / MODEL_MM)
           for f, h in arch]
    half = width / MODEL_MM
    outline = top + [(half,4120),(-half,4120)]
    # C–C muestra el escalón inferior; la media sección en el alzado
    # da la bóveda del vano. Los costados unen las dos mitades de F4.
    window = [(105*math.cos(i*math.pi/20),3610-122*math.sin(i*math.pi/20))
              for i in range(21)]
    window += [(-105,4002),(105,4002)]
    f4_shape = face_at(u,outline).cut(face_at(u,window)).extrude(axis*3)

    # Mandos cruzan la cuaderna en neutro: abrir Ø9 normal al eje de cada varilla.
    plane = axis * ((u - 1768) * MODEL_MM)
    for key in ("VarillaFusDireccion", "VarillaFusProfundidad"):
        rod = doc.getObject(key)
        if rod is None:
            raise ValueError(f"Falta el mando para dimensionar F4: {key}")
        for face in rod.Shape.Faces:
            cyl = face.Surface
            if not isinstance(cyl,Part.Cylinder) or abs(cyl.Radius-2.5) > .001:
                continue
            if not face.BoundBox.XMin < plane.x < face.BoundBox.XMax:
                continue
            direction,point = cyl.Axis,cyl.Center
            t = (plane.dot(axis) - point.dot(axis)) / direction.dot(axis)
            center = point + direction * t
            if -width < center.y < width:
                f4_shape = f4_shape.cut(
                    Part.makeCylinder(4.5, 30, center - direction * 15, direction))
                break
        else:
            raise ValueError(f"No se pudo cruzar F4 con {key}")

    # Conservar los claros de F8 y sus tornillos en la misma pieza F4.
    for key in ("F8A", "F8B", "F8C"):
        f8 = doc.getObject(key)
        if f8 is not None:
            f4_shape = f4_shape.cut(f8.Shape)
    for hand in "ID":
        lateral = doc.getObject("Lateral" + hand)
        if lateral is not None and not lateral.Shape.isNull():
            f4_shape = f4_shape.cut(lateral.Shape)
    f11 = doc.getObject("F11")
    if f11 is not None:
        f4_shape = f4_shape.cut(f11.Shape)
    f4 = doc.getObject("F4")
    if f4 is None:
        raise ValueError("No existe F4 para completar")
    f4.Shape = f4_shape
    f4.Label = "F4 · arco de cabina, paso de mandos y asiento alar · abedul 3 mm"
    add_laser_axes(f4, axis)

    # Mantener F5 como una sola pieza fija. Su contorno se prolonga hasta los
    # laterales y F11; la coronación termina justo detrás de la cubierta.
    f5 = doc.getObject("F5")
    cabin = doc.getObject("Cabina")
    if f5 is None or cabin is None:
        raise ValueError("F5 y Cabina deben existir antes de instalar las cuadernas")
    def f5_x(v):
        return 1743 + (3557 - v) * .45

    def wall_inner(v):
        return (half_width(f5_x(v)) - 3) / MODEL_MM

    f5_outline = [(-wall_inner(3557), 3557), (-wall_inner(3500), 3500),
                  (-wall_inner(3418), 3418), (-101, 3319), (101, 3319),
                  (wall_inner(3418), 3418), (wall_inner(3500), 3500),
                  (wall_inner(3557), 3557)]
    f5_face = Part.Face(wire([side(f5_x(v), v, y * MODEL_MM)
                              for y, v in f5_outline]))
    f5_normal = max(f5.Shape.Faces, key=lambda face: face.Area).normalAt(0, 0)
    if f5_normal.x < 0:
        f5_normal = -f5_normal
    f5_shape = f5_face.extrude(f5_normal * 3)
    # Conservar el paso Ø8 del cierre original en su mismo eje.
    vent = next(f.Surface for f in f5.Shape.Faces if isinstance(f.Surface,Part.Cylinder))
    f5_shape = f5_shape.cut(Part.makeCylinder(vent.Radius,20,vent.Center-f5_normal*8,f5_normal))
    for cutter in (doc.LateralI.Shape, doc.LateralD.Shape, cabin.Shape, doc.F11.Shape):
        f5_shape = f5_shape.cut(cutter)
    f5.Shape = f5_shape
    add_laser_axes(f5, f5_normal)

    def cabin_rise(station):
        values = [(863, 86), (1050, 174), (1300, 243),
                  (1540, 263), (1740, 264), (1848, 253)]
        for (u0, r0), (u1, r1) in zip(values, values[1:]):
            if station <= u1:
                t = (station - u0) / (u1 - u0)
                return r0 + (r1 - r0) * t
        return values[-1][1]

    def end_former(name, station, slope, direction_sign):
        # Alzado: F6 cae hacia proa, F7 hacia popa, paralela a F5.
        # Medir 3 mm perpendicularmente a la placa; biselar la base al piso.
        up = V(-math.sin(ANGLE),0,math.cos(ANGLE))
        normal = (axis-up*slope)/math.hypot(1,slope)
        du = 3*direction_sign*math.hypot(1,slope)/MODEL_MM
        contour = []
        for f,h in arch:
            v = 3550
            if h:
                for _ in range(10):
                    u = station+slope*(3550-v)
                    rise = min(cabin_rise(u),cabin_rise(u+du))
                    v = 3555-rise*h+1.25/MODEL_MM
            u = station+slope*(3550-v)
            w = min(half_width(u),half_width(u+du))-3
            contour.append((u,v,f*w))
        face = Part.Face(wire([side(u,v,y) for u,v,y in contour]))
        shape = face.extrude(axis*(du*MODEL_MM))
        obj = doc.addObject("Part::Feature", name)
        obj.Label = name + " · cierre desmontable de cabina · balsa 3 mm"
        obj.Shape = shape.removeSplitter()
        group.addObject(obj)
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = (0.82, 0.63, 0.40)
        add_laser_axes(obj, normal)
        return obj

    f6 = end_former("F6", 925, -.45, 1)
    f7 = end_former("F7", 1730, .45, -1)
    doc.recompute()
    return f4, f6, f7
