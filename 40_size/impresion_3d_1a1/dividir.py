"""Fracciona sólidos BRep en piezas que caben en el volumen útil de impresión."""

import math

import FreeCAD as App
import Part


def dividir(shape, limite=200):
    """Devuelve sólidos globales, sin reorientar; sólo corta ejes que exceden ``limite``."""
    limite = float(limite)
    if not math.isfinite(limite) or limite <= 0:
        raise ValueError("limite debe ser un número positivo y finito")
    if shape.isNull() or not shape.isValid():
        raise ValueError("shape debe ser una forma BRep válida")

    def solidos(forma):
        return list(forma.Solids)

    pendientes = solidos(shape)
    if not pendientes:
        raise ValueError("shape no contiene sólidos")
    piezas = []
    while pendientes:
        pieza = pendientes.pop()
        if not pieza.isValid() or pieza.Volume <= 0:
            raise ValueError("OCC produjo un sólido inválido o sin volumen")
        caja = pieza.optimalBoundingBox(False)
        extensiones = (caja.XLength, caja.YLength, caja.ZLength)
        eje = max(range(3), key=lambda i: (extensiones[i], -i))
        if extensiones[eje] <= limite:
            piezas.append(pieza)
            continue

        minimo = (caja.XMin, caja.YMin, caja.ZMin)[eje]
        maximo = (caja.XMax, caja.YMax, caja.ZMax)[eje]
        cantidad = math.ceil(extensiones[eje] / limite)
        corte = minimo + extensiones[eje] / cantidad
        escala = max(1.0, *(extensiones))
        margen = escala + 1.0
        origen = [caja.XMin - margen, caja.YMin - margen, caja.ZMin - margen]
        dimensiones = [caja.XLength + 2 * margen,
                       caja.YLength + 2 * margen,
                       caja.ZLength + 2 * margen]
        izquierda = dimensiones[:]
        izquierda[eje] = corte - origen[eje]
        caja_izquierda = Part.makeBox(*izquierda, App.Vector(*origen))
        trozos = solidos(pieza.common(caja_izquierda))
        trozos.extend(solidos(pieza.cut(caja_izquierda)))
        if len(trozos) < 2:
            raise RuntimeError("El corte OCC no progresó")
        pendientes.extend(trozos)

    return iter(sorted(piezas, key=lambda p: (
        p.BoundBox.XMin, p.BoundBox.YMin, p.BoundBox.ZMin,
        p.BoundBox.XMax, p.BoundBox.YMax, p.BoundBox.ZMax, p.Volume,
    )))
