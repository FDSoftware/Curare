"""Tren delantero EFLG330: envolventes globales del Curare, mm y grados."""
from math import cos, isfinite, pi, sin

from FreeCAD import Vector as V
import Part


PIVOTE = V(-121, 0, -22)
CAIDA = 66.175
BUJE = 3.175
_ASIENTO_Z = 2.5
_RIEL_X = (-132, -91.8)
_RIEL_Y = ((-35.56, -8.5), (8.5, 35.56))


def _caja():
    # Perfil lateral en coordenadas del muñón. Motor a popa.
    perfil = [(-11, -7), (15, -7), (29.2, 13), (67.5, 13),
              (67.5, 27), (-11, 27)]
    puntos = [V(x, -8, z) for x, z in perfil]
    cuerpo = Part.Face(Part.makePolygon(puntos + puntos[:1])).extrude(V(0, 16, 0))
    placa = Part.makeBox(40.2, 40, 2.5, V(-11, -20, 24.5))
    cuerpo = cuerpo.fuse(placa).removeSplitter()
    for x in (-5.9, 24.1):
        for y in (-15, 15):
            cuerpo = cuerpo.cut(Part.makeCylinder(1.6, 4, V(x, y, 24)))
    return cuerpo.cut(Part.makeBox(40, 10, 19, V(-5, -5, -9)))


def formas(angulo, diametro, ancho):
    """Posición recta, 0° abajo y 90° a popa. No crea objetos ni documentos."""
    if not all(map(isfinite, (angulo, diametro, ancho))) or not 0 <= angulo <= 90:
        raise ValueError("Ángulo de retracción entre 0 y 90° y medidas finitas")
    if diametro <= BUJE or ancho <= 0:
        raise ValueError("La rueda requiere ancho positivo y diámetro mayor que el buje")

    # Dos espiras Ø4. Su avance deja el brazo inferior a babor de la rueda.
    muelle = Part.makeHelix(4.5, 9, 6)
    seccion = Part.Wire([Part.makeCircle(2, V(6, 0, 0), muelle.Edges[0].tangentAt(0))])
    muelle = muelle.makePipeShell([seccion], True, True)
    muelle.rotate(V(), V(1, 0, 0), 90)
    muelle.translate(V(-6, 0, -25))
    eje_pata = V(6, -9, -CAIDA)
    inicio = V(0, -9, -25)
    tramo = eje_pata - inicio
    pata = Part.makeCompound([Part.makeCylinder(2, 25, V(0, 0, -25)), muelle,
                              Part.makeCylinder(2, tramo.Length, inicio, tramo)])

    # Brazo ranurado: galga de dirección en neutro, sin varillaje.
    brazo = Part.makeBox(7, 19, 3, V(-3.5, -3.5, -13))
    brazo = brazo.cut(Part.makeBox(2, 8, 5, V(-1, 6, -14)))
    brazo = brazo.cut(Part.makeCylinder(2, 5, V(0, 0, -14)))
    base = V(6, -PIVOTE.y - ancho/2, -CAIDA)
    transversal = V(0, 1, 0)
    rueda = Part.makeCylinder(diametro/2, ancho, base, transversal).cut(
        Part.makeCylinder(BUJE/2, ancho, base, transversal))
    soporte = Part.makeCylinder(3.5, 6, eje_pata - V(0, 0, 2), V(0, 0, 1))
    soporte = soporte.cut(Part.makeCylinder(2, 8, eje_pata - tramo/tramo.Length*5, tramo))
    nacimiento = eje_pata + V(0, 2, 0)
    eje = Part.makeCylinder(BUJE/2, base.y + ancho + 2 - nacimiento.y,
                            nacimiento, transversal).fuse(soporte)
    piezas = {"CajaNariz": _caja(), "PataNariz": pata, "DireccionNariz": brazo,
              "EjeNariz": eje, "RuedaNariz": rueda}
    for nombre, forma in piezas.items():
        if nombre != "CajaNariz":
            forma.rotate(V(), V(0, -1, 0), angulo)
        forma.translate(PIVOTE)
    return piezas


def montar_soportes(doc):
    """Agrega dos carriles y cuatro fijaciones accesibles a FuselajeEmpenaje."""
    grupo = doc.getObject("FuselajeEmpenaje")
    if grupo is None:
        raise ValueError("Se requiere construir FuselajeEmpenaje antes de los soportes")

    import Part

    def hexagono(centro, af, z, alto):
        radio = af / (3 ** .5)
        puntos = [V(centro.x + radio * cos(i * pi / 3),
                    centro.y + radio * sin(i * pi / 3), z)
                  for i in range(6)]
        cara = Part.Face(Part.makePolygon(puntos + puntos[:1]))
        return cara.extrude(V(0, 0, alto))

    def contacto(a, b):
        return sum(f.common(g).Area for f in a.Faces for g in b.Faces
                   if f.BoundBox.intersect(g.BoundBox))

    def add(nombre, label, shape, color):
        if shape.isNull() or not shape.isValid() or shape.Volume <= 0:
            raise ValueError(f"Soporte de nariz inválido: {nombre}")
        obj = doc.addObject("Part::Feature", nombre)
        obj.Label, obj.Shape = label, shape
        grupo.addObject(obj)
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = color
        return obj

    rails = []
    caja = formas(0, 50.8, 17.5)["CajaNariz"]
    for hand, (y0, y1) in zip(("I", "D"), _RIEL_Y):
        nbd = doc.getObject("NBD2" + hand)
        if nbd is None:
            raise ValueError(f"Falta NBD2{hand}: asiento estructural de la nariz")
        lateral = doc.getObject("Lateral" + hand)
        refuerzo = doc.getObject("Refuerzo" + hand)
        if lateral is None or refuerzo is None:
            raise ValueError(f"Faltan Lateral{hand}/Refuerzo{hand}: límites del asiento")
        raw = Part.makeBox(_RIEL_X[1] - _RIEL_X[0], y1 - y0, 9,
                           V(_RIEL_X[0], y0, _ASIENTO_Z - 9))
        rail = raw.cut(nbd.Shape).cut(lateral.Shape).cut(refuerzo.Shape)
        y_tornillo = -15 if hand == "I" else 15
        centros = [(x, y_tornillo) for x in (PIVOTE.x - 5.9, PIVOTE.x + 24.1)]
        # Sólo la madera interior contiene ambos taladros completos. Comprobar
        # antes de perforar: después, el cilindro también daría volumen común
        # cero sobre un sobrante exterior que nunca contuvo ningún tornillo.
        taladros = [Part.makeCylinder(1.6, 9, V(x, y, _ASIENTO_Z - 9)) for x,y in centros]
        portantes = [s for s in rail.Solids
                     if all(t.cut(s).Volume < .001 for t in taladros)]
        if len(portantes) != 1:
            raise ValueError(f"CarrilNariz{hand}: falta una sola madera para los dos taladros")
        rail = portantes[0]
        for taladro in taladros:
            rail = rail.cut(taladro)
        rail = rail.removeSplitter()
        obj = add("CarrilNariz" + hand,
                  f"Carril nariz {hand} · 9 mm · asiento recortado en NBD2{hand}",
                  rail, (.62, .43, .27))
        if len(rail.Solids) != 1:
            raise ValueError(f"CarrilNariz{hand} debe ser una sola madera")
        area_nbd2 = contacto(rail, nbd.Shape)
        if area_nbd2 < 200:
            raise ValueError(f"CarrilNariz{hand} sin apoyo suficiente en NBD2: "
                             f"{area_nbd2:g} mm²")
        apoyo_brida = contacto(rail, caja)
        if apoyo_brida < 200:
            raise ValueError(f"Brida sin apoyo suficiente en CarrilNariz{hand}: "
                             f"{apoyo_brida:g} mm²")
        rails.append(obj)
        for x, y in centros:
            signo = 1 if y > 0 else -1
            posicion = "Proa" if x < PIVOTE.x + 10 else "Popa"
            borde = 20 * signo
            top_y = borde - 8 if signo > 0 else -20
            top = Part.makeBox(10, 8, .5, V(x - 5, top_y, 5)).cut(
                Part.makeCylinder(1.6, .5, V(x, y, 5)))
            web_y = 20 if signo > 0 else -20.5
            web = Part.makeBox(10, .5, 3, V(x - 5, web_y, 2.5))
            foot_y = 20.5 if signo > 0 else -24.5
            foot = Part.makeBox(10, 4, .5, V(x - 5, foot_y, 2.5))
            clip = top.fuse(web).fuse(foot).removeSplitter()
            nut = hexagono(V(x, y, 0), 5.5, 5.5, 2.4).cut(
                Part.makeCylinder(1.5, 2.4, V(x, y, 5.5)))
            if (contacto(nut, clip) < 10 or contacto(clip, caja) < 50 or
                    contacto(clip, rail) < 30):
                raise ValueError(f"Tuerca clip M3 sin asientos comprobables en ({x:g},{y:g})")
            add(f"TuercaClipNarizM3{posicion}{hand}",
                f"Clip-tuerca M3 AF5,5 · acceso inferior {hand}",
                clip.fuse(nut).removeSplitter(), (.72, .72, .75))

            cabeza = Part.makeCylinder(2.75, 3, V(x, y, _ASIENTO_Z - 12))
            cabeza = cabeza.cut(hexagono(V(x, y, 0), 2.5,
                                         _ASIENTO_Z - 12, 1.6))
            screw = Part.makeCylinder(1.45, 16, V(x, y, _ASIENTO_Z - 9))
            screw = screw.fuse(cabeza)
            if contacto(cabeza, rail) < 10:
                raise ValueError(f"Cabeza de tornillo sin apoyo en CarrilNariz{hand}")
            add(f"TornilloNarizM3x16{posicion}{hand}",
                f"Tornillo DIN 912 M3×16 · acceso inferior {hand}", screw,
                (.55, .57, .60))
    return rails


def montar(doc, angulos=(0, 90), diametro=50.8, ancho=17.5):
    """Añade al documento las poses de nariz, sin modificar ni cortar el fuselaje."""
    grupo = doc.addObject("App::DocumentObjectGroup", "TrenNarizEFLG330")
    grupo.Label = "Nariz EFLG330 · pivote Z=−22 mm"
    for angulo in angulos:
        pose = doc.addObject("App::DocumentObjectGroup", f"Nariz{angulo:g}deg")
        pose.Label = f"Nariz · {angulo:g}°"
        grupo.addObject(pose)
        for nombre, forma in formas(angulo, diametro, ancho).items():
            obj = doc.addObject("Part::Feature", f"{nombre}{angulo:g}deg")
            obj.Label, obj.Shape = f"{nombre} · {angulo:g}°", forma
            pose.addObject(obj)
            if obj.ViewObject:
                obj.ViewObject.Visibility = angulo == 0
        if pose.ViewObject:
            pose.ViewObject.Visibility = angulo == 0
    return grupo
