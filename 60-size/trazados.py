"""Leer los contornos nominales en mm del Hybrid (segmentos y Bézier cúbicas)."""
import re

import Part


def contorno(path, punto):
    edges = []
    comandos = re.findall(r"([A-Za-z])([^A-Za-z]*)", path.get("d"))
    if not comandos or comandos[0][0] != "M" or comandos[-1][0] != "Z":
        raise ValueError("Se esperaba un contorno cerrado M…Z")
    for cmd, args in comandos:
        if cmd not in ("M", "L", "C", "Z"):
            raise ValueError(f"Comando de trazado no admitido: {cmd}")
        coords = list(map(float, args.split()))
        if cmd == "Z":
            if (last - first).Length > 0.003:
                raise ValueError("El contorno no cierra")
            break
        if len(coords) != (6 if cmd == "C" else 2):
            raise ValueError(f"Coordenadas inválidas: {cmd}{args}")
        points = [punto(x, y) for x, y in zip(coords[::2], coords[1::2])]
        if cmd == "M":
            first = last = points[0]
            continue
        if (points[-1] - first).Length < 0.003:
            points[-1] = first
        if cmd == "L":
            edges.append(Part.makeLine(last, points[0]))
        else:
            curve = Part.BezierCurve()
            curve.setPoles([last, *points])
            edges.append(curve.toShape())
        last = points[-1]
    wire = Part.Wire(edges)
    if not wire.isClosed() or not wire.isValid():
        raise ValueError("Contorno abierto o inválido")
    return wire
