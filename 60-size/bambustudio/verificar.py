"""Contrastar el 3MF relaminado por Studio con las mallas del avión y el reparto."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree
import trimesh

from preparar import MALLAS, piezas
from proyecto import malla


def verificar(kit, laminado):
    with (kit/"planchas.csv").open() as f:
        indice = {p["objeto"]+".stl": p for p in csv.DictReader(f)}
    con_material = {n for n, p in indice.items() if p["imprimir"] == "sí"}
    resumen = []
    with ZipFile(laminado) as z:
        assert z.testzip() is None
        modelo = ET.fromstring(z.read("3D/3dmodel.model"))
        config = ET.fromstring(z.read("Metadata/model_settings.config"))
        nombres = {o.get("id"): o.find("metadata[@key='name']").get("value") for o in config.findall("object")}
        assert len(nombres) == len(indice) and set(nombres.values()) == set(indice)
        assert {nombres[o.get("objectid")] for o in modelo.find("{*}build")
                if o.get("printable") == "1"} == con_material
        recursos = {o.get("id"): o for o in modelo.find("{*}resources")}
        grupos = defaultdict(list)
        for item in config.find("assemble"):
            uid = item.get("object_id")
            p = indice[nombres[uid]]
            v, f = malla(z, recursos[uid])
            mat = np.fromstring(item.get("transform"), sep=" ").reshape(4, 3)
            assert np.allclose(mat[:3] @ mat[:3].T, np.eye(3)) and np.linalg.det(mat[:3]) > .99999
            tramo = trimesh.Trimesh(v @ mat[:3]+mat[3], f, process=False)
            assert tramo.is_volume, p["objeto"]
            grupos[p["original"]].append(tramo)
        assert set(grupos) == {n for g, n, c in piezas()}
        error = 0
        for n, tramos in grupos.items():
            original = trimesh.load_mesh(MALLAS/(n+".stl"))
            nube = np.vstack([t.vertices for t in tramos])
            distancias = cKDTree(nube).query(original.vertices)[0]
            # Al cortar se triangulan de nuevo caras planas y desaparecen vértices
            # coplanares. En esos casos contrastar contra la superficie, no la nube.
            faltan = distancias >= .001
            if faltan.any():
                conjunto = trimesh.util.concatenate(tramos)
                distancias[faltan] = trimesh.proximity.closest_point_naive(
                    conjunto, original.vertices[faltan])[1]
            error = max(error, distancias.max())
            assert distancias.max() < .001, (n, distancias.max())
            assert abs(sum(t.volume for t in tramos)/original.volume - 1) < .0001, n
        print(len(grupos), "sólidos; máxima desviación de vértices:", round(error, 6), "mm")
        info = ET.fromstring(z.read("Metadata/slice_info.config"))
        for placa in info.findall("plate"):
            datos = {m.get("key"): m.get("value") for m in placa.findall("metadata")}
            i = datos["index"]
            assert datos["outside"] == "false" and placa.find("warning") is None, i
            esperados = {n for n in con_material if indice[n]["plancha"] == i}
            ids = {o.get("identify_id"): o.get("name") for o in placa.findall("object") if o.get("skipped") == "false"}
            assert esperados == set(ids.values()), (i, esperados ^ set(ids.values()))
            gcode = z.read(f"Metadata/plate_{i}.gcode")
            primera = gcode.split(b"; CHANGE_LAYER", 2)[1]
            inicios = re.split(rb"; start printing object, unique label id: (\d+)", primera)
            impresos = {k.decode() for k, bloque in zip(inicios[1::2], inicios[2::2])
                        if re.search(rb"G1 [XY].* E[.\d]", bloque.split(b"; stop printing object")[0])}
            assert impresos == set(ids), (i, set(ids) - impresos)
            resumen.append((i, indice[next(iter(esperados))]["etapa"], len(ids), datos["weight"], datos["prediction"]))
    assert len(resumen) == len({p["plancha"] for p in indice.values()})
    assert sum(r[2] for r in resumen) == len(con_material)
    print(len(resumen), "planchas,", len(con_material), "objetos con extrusión en la primera capa")
    with (kit/"consumo.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["plancha", "etapa", "impresiones", "PLA_g", "tiempo_s"])
        w.writerows(resumen)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kit", type=Path)
    cli.add_argument("laminado", type=Path)
    args = cli.parse_args()
    verificar(args.kit, args.laminado)
