"""Material de las esquinas talladas entre F1 y la cubierta fija."""
import math

import FreeCAD as App
import Part


def cerrar_flancos(doc, secciones, side, mm, angulo):
    """Formar el exterior sobre las mismas estaciones que el recorte A–A.

    Recortar un lateral plano con la forma oval de A–A deja sin madera sus
    esquinas superiores. La media corona es parte de NBU: avanza hasta los
    costados y se talla contra sus caras. El vientre conserva el paso de gas.
    """
    eje = App.Vector(math.cos(angulo), 0, math.sin(angulo))
    origen = App.Vector(*side(0, 4105))
    perfiles = []
    for puntos in secciones:
        fila = [App.Vector(*p) for p in puntos]
        u = round(eje.dot(fila[0]-origen)/mm)
        if u > 750:
            break
        mitad = len(fila)//2
        centro = (fila[0]+fila[mitad])*.5
        arco = fila[mitad:] + fila[:1]
        interior = [p - (p-centro).normalize()*2.5 for p in arco]
        contorno = arco + interior[::-1]
        perfiles.append(Part.makePolygon(contorno + contorno[:1]))
    corona = Part.makeLoft(perfiles, True, True)
    for vecino in ("LateralI", "LateralD", "F1", "EM1", "EM2",
                   "PletinaMotor1", "PletinaMotor2"):
        obj = doc.getObject(vecino)
        if obj and corona.BoundBox.intersect(obj.Shape.BoundBox):
            corona = corona.cut(obj.Shape)
    forma = doc.NBU.Shape.fuse(corona).removeSplitter()
    if not forma.isValid() or len(forma.Solids) != 1:
        raise ValueError("El cierre de NBU no forma una pieza enteriza")
    doc.NBU.Shape = forma.Solids[0]
