"""Montaje de estudio; geometría en mm, 0° abajo y 90° arriba."""
import principales
import nariz
from fuselaje import galga_tanque


# Diámetro exterior y ancho total de la envolvente de rueda, en mm.
RUEDA_PRINCIPAL = (57.15, 19.8)  # Du-Bro 225SL
RUEDA_NARIZ = (50.8, 17.5)       # Du-Bro 200SL, diámetro de la reseña MK
UMBRAL_MM3 = .05


def formas(angulo):
    return {**principales.formas(angulo, *RUEDA_PRINCIPAL),
            **nariz.formas(angulo, *RUEDA_NARIZ)}


def obstaculos(doc):
    for grupo in (doc.FuselajeEmpenaje, doc.Ala, doc.Mandos, doc.HerrajesF8):
        yield from piezas(grupo)
    yield "GalgaTanque", galga_tanque()


def piezas(grupo):
    for obj in grupo.Group:
        if obj.isDerivedFrom("Part::Feature"):
            yield obj.Name, obj.Shape
        elif hasattr(obj, "Group"):
            yield from piezas(obj)


def cruces(geometria, vecinos):
    for nombre, pieza in geometria.items():
        caja = pieza.BoundBox
        candidatos = vecinos
        # El eje de rueda y la cubierta no articulan con la carcasa: que entren
        # en ella es una colisión, aunque las dos piezas sean del mismo kit.
        if nombre.startswith(("Rueda","Eje")):
            unidad = nombre.removeprefix("Rueda").removeprefix("Eje")
            internos = ["Caja"+unidad]
            if nombre.startswith("Rueda"):
                internos.extend(["Pata"+unidad, "Eje"+unidad])
            candidatos = vecinos + [(n, geometria[n], geometria[n].BoundBox) for n in internos]
        for otro, solido, limites in candidatos:
            if caja.intersect(limites):
                comun = pieza.common(solido)
                if comun.Volume > UMBRAL_MM3:
                    yield nombre, otro, comun


def build(doc):
    nariz.montar_soportes(doc)
    grupo = doc.addObject("App::DocumentObjectGroup", "TrenEFLG330")
    grupo.Label = "Tren E-flite EFLG330 · estudio de montaje"
    for angulo, estado in ((0, "Abajo"), (90, "Arriba")):
        pose = doc.addObject("App::DocumentObjectGroup", "Tren" + estado)
        pose.Label = f"Tren {estado.lower()} · {angulo}°"
        grupo.addObject(pose)
        geometria = formas(angulo)
        for nombre, forma in geometria.items():
            obj = doc.addObject("Part::Feature", nombre + estado)
            obj.Label, obj.Shape = nombre + " · " + estado.lower(), forma
            pose.addObject(obj)
            if obj.ViewObject:
                obj.ViewObject.ShapeColor = ((.17,.18,.19) if nombre.startswith("Rueda")
                                             else (.40,.46,.52))
                obj.ViewObject.Visibility = angulo == 0
        if pose.ViewObject:
            pose.ViewObject.Visibility = angulo == 0

    # Se guardan los volúmenes comunes de la posición retraída para poder
    # inspeccionarlos directamente, sin instalar los generadores en FreeCAD.
    vecinos = [(n,s,s.BoundBox) for n,s in obstaculos(doc)]
    marcas = doc.addObject("App::DocumentObjectGroup", "CrucesArriba")
    marcas.Label = "Interferencias a 90° · activar para ver en rojo"
    grupo.addObject(marcas)
    for nombre, otro, comun in cruces(geometria, vecinos):
        obj = doc.addObject("Part::Feature", "Cruce" + nombre + otro)
        obj.Label, obj.Shape = f"{nombre} / {otro}", comun
        marcas.addObject(obj)
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = (.96,.12,.12)
            obj.ViewObject.Visibility = False
    if marcas.ViewObject:
        marcas.ViewObject.Visibility = False
