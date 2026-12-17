"""Curare 60: seccionar las mallas de montaje en mm y apoyar cada tramo en la P1S."""
import argparse
import json
import math
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh
from scipy.spatial import ConvexHull


MALLAS = Path(__file__).resolve().parents[1] / "mallas"


def piezas():
    scad = (MALLAS / "piezas.scad").read_text()
    lista = json.loads(scad[scad.index("["):scad.index(";")])
    assert len(lista) == len(set(n for g, n, c in lista)) == 221
    assert {n for g, n, c in lista} == {f.stem for f in MALLAS.glob("*.stl")}
    return lista


def tramos(malla, nombre):
    # Los planos son perpendiculares al eje del avión o a la envergadura.
    # Las costillas W3-W6 entran enteras en diagonal.
    eje = int(malla.extents.argmax())
    largo = malla.extents[eje]
    limite = 175 if nombre.startswith(("Carbono", "Vaina")) else 241
    if nombre.startswith("Costado"):
        limite = 210  # Cinco tramos dejarían aislada la pestaña inferior de la nariz.
    if largo <= limite or nombre.startswith("W"):
        return [malla]
    normal = np.eye(3)[eje]
    cortes = np.linspace(*malla.bounds[:, eje], math.ceil(largo / limite)+1)[1:-1]
    if nombre.endswith("I") and eje == 1:
        normal = -normal
        cortes = -cortes[::-1]
    resto = mf.Manifold(mf.Mesh64(np.array(malla.vertices), np.array(malla.faces, dtype=np.uint64)))
    partes = []
    for distancia in cortes:
        resto, parte = resto.split_by_plane(normal, distancia)
        partes.append(parte)
    partes.append(resto)
    resultado = []
    for parte in partes:
        assert parte.status() == mf.Error.NoError and len(parte.decompose()) == 1, nombre
        t = parte.to_mesh64()
        pieza = trimesh.Trimesh(t.vert_properties[:, :3], t.tri_verts, process=False)
        assert pieza.is_volume, nombre
        resultado.append(pieza)
    assert abs(sum(p.volume for p in resultado)-malla.volume) < .00001*malla.volume, nombre
    return resultado


def orientar(t, nombre):
    """Giro rígido: maximizar apoyo y alinear la huella con el lado largo de la placa."""
    v = np.asarray(t.vertices)
    hull = ConvexHull(v)
    caras = v[hull.simplices]
    areas = np.linalg.norm(np.cross(caras[:, 1]-caras[:, 0], caras[:, 2]-caras[:, 0]), axis=1)
    normales = -hull.equations[areas.argsort()[::-1][:60], :3]
    if nombre.startswith("Capo"):
        normales = [[1, 0, 0]]  # Frente plano, como motor/capo.py.
    elif nombre.startswith("TornilloCapoFrente"):
        normales = [-t.facets_normal[t.facets_area.argmax()]]
    elif nombre.startswith(("Carbono", "Vaina", "Epoxi")):
        normales = [[0, 1, 0]]
    mejor = -1
    for z in normales:
        alturas = v @ z
        alto = np.ptp(alturas)
        if nombre.startswith(("EstabAtaque", "EstabFalsoAtaque")):
            # Estos perfiles varían a lo largo del tramo: medir la primera capa.
            capa = trimesh.intersections.mesh_plane(t, z, np.asarray(z)*(alturas.min()+.1))
            apoyo = abs(np.cross(capa[:, 0], capa[:, 1]).sum(axis=0) @ z)/2
        else:
            apoyo = t.area_faces[alturas[t.faces].max(axis=1) < alturas.min()+.05].sum()
        puntos = apoyo / alto**1.6
        if puntos > mejor:
            mejor, vertical = puntos, np.array(z)
    x = np.cross(np.eye(3)[abs(vertical).argmin()], vertical)
    x /= np.linalg.norm(x)
    y = np.cross(vertical, x)
    xy = v @ np.column_stack((x, y))
    borde = xy[ConvexHull(xy).vertices]
    lados = np.roll(borde, -1, axis=0) - borde
    lados /= np.linalg.norm(lados, axis=1)[:, None]
    anchos = np.ptp(borde @ lados.T, axis=0)
    altos = np.ptp(borde @ (lados[:, ::-1]*[-1, 1]).T, axis=0)
    i = np.argmin(anchos*altos)
    a, b = lados[i]
    if altos[i] > anchos[i]:
        a, b = -b, a
    x = a*x+b*y
    giro = np.column_stack((x, np.cross(vertical, x), vertical))
    assert np.allclose(giro.T @ giro, np.eye(3)) and np.linalg.det(giro) > .99999
    return giro


def preparar(destino):
    directorio = destino / "stl"
    directorio.mkdir(parents=True, exist_ok=True)
    datos = []
    for grupo, nombre, color in piezas():
        original = trimesh.load_mesh(MALLAS / (nombre+".stl"))
        assert original.is_volume, nombre
        partes = tramos(original, nombre)
        for i, t in enumerate(partes, 1):
            pieza = nombre if len(partes) == 1 else f"{nombre}_t{i:02}de{len(partes):02}"
            giro = orientar(t, nombre)
            v = t.vertices @ giro
            centro = (v.min(axis=0)+v.max(axis=0))/2
            t.vertices = v-centro
            t.export(directorio / (pieza+".stl"))
            assert t.is_volume and t.extents[2] < 245, pieza
            datos.append(dict(grupo=grupo, nombre=nombre, pieza=pieza, color=color,
                              montaje=[*giro.T.ravel(), *(centro @ giro.T)],
                              medidas=t.extents.tolist(), volumen=t.volume))
    (destino / "piezas.json").write_text(json.dumps(datos, indent=1))
    print(len(datos), "tramos de 221 sólidos")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destino", type=Path)
    preparar(cli.parse_args().destino)
