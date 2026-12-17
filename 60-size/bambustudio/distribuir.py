"""Distribuir por huella convexa, con margen para el cortador de la P1S y para adhesión."""
import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np
import shapely
import trimesh


def familia(p):
    g, n = p["grupo"], p["nombre"]
    if g in ("Capo", "Cabina") or n == "Dorso":
        return "Cubiertas"
    if g in ("Carbono", "Vainas", "Adhesivo"):
        return "Tubos"
    if g in ("Motor", "Escape", "Bancada", "Cono", "Servos", "Tren", "Radio", "Deposito",
             "TrenNariz", "HerrajesCapo", "HerrajesF8") or n.startswith(("Tornillo", "Inserto")):
        return "Equipos"
    if (n in ("F4", "PosteCola", "PatinCola", "AsientoDeriva")
            or (g == "ListonesFuselaje" or n == "FondoCola") and p["pieza"].endswith("t03de03")):
        return "Prueba de cola"
    if (n in ("S1D", "S1I") or p["pieza"] in ("FondoCola_t02de03", "EstabSalidaI_t01de02", "EstabSalidaD_t01de02")
            or g == "Costados" and p["pieza"].endswith(("t05de06", "t06de06"))):
        return "Costados de cola"
    return "Estructura"


def huellas(poligono, margen):
    xy = np.array(poligono.exterior.coords)
    for angulo in range(45 if np.ptp(xy[:, 0]) > 242 else 0, 360, 90):
        a = math.radians(angulo)
        c, s = math.cos(a), math.sin(a)
        puntos = xy @ [[c, s], [-s, c]]
        silueta = shapely.Polygon(puntos)
        borde = np.array(silueta.buffer(margen).exterior.coords)
        origen = np.floor(borde.min(axis=0))
        pts = np.rint(borde-origen).astype(np.int32)
        w, h = pts.max(axis=0)+1
        if max(w, h) <= 252:
            mascara = np.zeros((h, w), np.uint8)
            cv2.fillConvexPoly(mascara, pts, 1)
            yield angulo, origen, mascara


def colocar(cama, opciones):
    mejor = None
    for angulo, origen, mascara in opciones:
        h, w = mascara.shape
        libres = cv2.matchTemplate(cama, mascara, cv2.TM_CCORR) < .5
        if not libres.any():
            continue
        y, x = np.unravel_index(libres.argmax(), libres.shape)
        clave = (y+h, x+w, angulo)
        if mejor is None or clave < mejor[0]:
            mejor = clave, x, y, angulo, origen, mascara
    if mejor:
        _, x, y, angulo, origen, mascara = mejor
        h, w = mascara.shape
        cama[y:y+h, x:x+w] |= mascara
        return [int(x+2-origen[0]), int(y+2-origen[1]), angulo]


def distribuir(kit):
    piezas = json.loads((kit/"piezas.json").read_text())
    contornos = {}
    for p in piezas:
        m = trimesh.load_mesh(kit/"stl"/(p["pieza"]+".stl"))
        contornos[p["pieza"]] = shapely.MultiPoint(m.vertices[:, :2]).convex_hull
    placas = []
    for grupo in ("Prueba de cola", "Costados de cola", "Estructura", "Cubiertas", "Equipos", "Tubos"):
        lote = [p for p in piezas if familia(p) == grupo]
        lote.sort(key=lambda p: (p["medidas"][0] > 242, contornos[p["pieza"]].area), reverse=True)
        camas = []
        inicio = len(placas)
        for p in lote:
            opciones = list(huellas(contornos[p["pieza"]], 7 if grupo == "Tubos" else 4.2))
            for i, cama in enumerate(camas):
                if len(placas[inicio+i]["piezas"]) >= 36:
                    continue
                lugar = colocar(cama, opciones)
                if lugar:
                    break
            else:
                i = len(camas)
                cama = np.zeros((252, 252), np.uint8)
                cama[:28, :18] = 1
                camas.append(cama)
                placas.append(dict(grupo=grupo, piezas=[]))
                lugar = colocar(cama, opciones)
                assert lugar, p["pieza"]
            placas[inicio+i]["piezas"].append(dict(p, lugar=lugar))
        print(grupo, len(lote), "objetos en", len(camas), "planchas", flush=True)
    print(len(placas), "planchas")
    (kit/"placas.json").write_text(json.dumps(placas, indent=1))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kit", type=Path)
    distribuir(cli.parse_args().kit)
