"""Ajustes locales de los costados y de la junta delantera de la cabina."""
import FreeCAD as App
import Part

from fuselaje import half_width, side, MM


def ajustar(doc):
    def loft(secciones):
        wires = []
        for puntos in secciones:
            vertices = [App.Vector(*p) for p in puntos]
            wires.append(Part.makePolygon(vertices + vertices[:1]))
        return Part.makeLoft(wires, True, True)

    # Canto superior del costado de 3 mm. El suplemento se talla por debajo
    # de la cubierta original; así se conservan tanto su corona como F6/F7.
    estaciones = [(820, 3580), (860, 3558), (925, 3557), (942, 3557),
                  (1730, 3557), (1768, 3545), (1810, 3400), (1848, 3348),
                  (1870, 3356)]
    elevacion = App.Vector(0, 0, 30)
    normal = max(doc.F5.Shape.Faces, key=lambda f: f.Area).normalAt(0, 0)
    avance = normal * (-10 if normal.x > 0 else 10)
    barrido = []
    for pieza in (doc.Cabina, doc.PisoCabina, doc.F6, doc.F7):
        movil = pieza.Shape.copy()
        for movimiento in (elevacion, avance):
            for cara in movil.Faces:
                prisma = cara.extrude(movimiento)
                if prisma.isValid():
                    barrido.extend(s for s in prisma.Solids if s.Volume > .001)
            movil.translate(movimiento)
            barrido.extend(movil.copy().Solids)

    def liberar(forma):
        for prisma in barrido:
            if forma.BoundBox.intersect(prisma.BoundBox) and forma.common(prisma).Volume > .0001:
                forma = forma.cut(prisma)
        return forma

    for signo, mano in ((-1, "I"), (1, "D")):
        panel = doc.getObject("Lateral" + mano)
        bandas = []
        for u, alto in estaciones:
            ancho = half_width(u)
            bandas.append([side(u, v, signo*y) for y, v in
                           ((ancho, alto), (ancho, 3620),
                            (ancho-3, 3620), (ancho-3, alto))])
        borde = loft(bandas).cut(panel.Shape)
        for vecino in (doc.Cabina, doc.F11, doc.NBU, doc.F5, doc.PisoCabina,
                       doc.F6, doc.F7, doc.RefuerzoI, doc.RefuerzoD):
            borde = borde.cut(vecino.Shape)
        panel.Shape = panel.Shape.fuse(liberar(borde)).removeSplitter()

    # Lengüeta de NBU bajo la junta: la cubierta se levanta verticalmente.
    # El radio de la cara de apoyo sigue el último arco de NBU.
    arco = ((-1, 0), (-.87, .55), (-.5, .88), (0, 1),
            (.5, .88), (.87, .55), (1, 0))
    secciones = []
    for u, rebaje in ((856, 1), (860, 1), (871, 2.5)):
        contorno = [(f, 3584-118*h+rebaje/MM) for f, h in arco]
        contorno += [(f, v+2/MM) for f, v in reversed(contorno)]
        secciones.append([side(u, v, f*half_width(u)) for f, v in contorno])
    labio = loft(secciones)
    for vecino in (doc.Cabina, doc.LateralI, doc.LateralD):
        labio = labio.cut(vecino.Shape)
    union = doc.NBU.Shape.fuse(liberar(labio))
    limpia = union.removeSplitter()
    # Refinar un encuentro casi tangente puede degradar un BRep válido.
    doc.NBU.Shape = limpia if limpia.isValid() and len(limpia.Solids) == 1 else union
    if not doc.NBU.Shape.isValid() or len(doc.NBU.Shape.Solids) != 1:
        raise ValueError("La lengüeta no forma un sólido válido con NBU")
