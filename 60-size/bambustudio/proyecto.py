"""Añade las planchas y las posiciones de ensamblaje al 3MF nativo de Studio."""
import argparse
import csv
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image, ImageDraw
import shapely


ET.register_namespace("", "http://schemas.microsoft.com/3dmanufacturing/core/2015/02")
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("p", PROD)
ARCHIVO = "Curare_60_P1S_1a1.3mf"


def meta(padre, **datos):
    for clave, valor in datos.items():
        ET.SubElement(padre, "metadata", key=clave, value=str(valor))


def matriz(valores):
    return " ".join(f"{x:.12g}" for x in valores)


def malla(origen, recurso):
    comp = recurso.find(".//{*}component")
    assert comp.get("transform") == "1 0 0 0 1 0 0 0 1 0 0 0"
    ruta = comp.get(f"{{{PROD}}}path").lstrip("/")
    mesh = ET.fromstring(origen.read(ruta)).find(".//{*}mesh")
    v = np.array([[p.get(k) for k in "xyz"] for p in mesh.find("{*}vertices")], float)
    f = np.array([[p.get(k) for k in ("v1", "v2", "v3")] for p in mesh.find("{*}triangles")], int)
    return v, f


def generar(kit):
    placas = json.loads((kit/"placas.json").read_text())
    assert 0 < len(placas) <= 36
    columnas = math.ceil(math.sqrt(len(placas)))
    filas = []
    with ZipFile(kit/"semilla.3mf") as origen, ZipFile(kit/ARCHIVO, "w", ZIP_DEFLATED) as destino:
        modelo = ET.fromstring(origen.read("3D/3dmodel.model"))
        modelo.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
        modelo.find("{*}metadata[@name='Title']").text = "Curare 60 Hybrid · P1S · 1:1"
        modelo.find("{*}metadata[@name='Description']").text = "Maqueta para pruebas de armado en mm"
        recursos = {o.get("id"): o for o in modelo.find("{*}resources")}
        items = {o.get("objectid"): o for o in modelo.find("{*}build")}
        config = ET.fromstring(origen.read("Metadata/model_settings.config"))
        objetos = {o.find("metadata[@key='name']").get("value"): o for o in config.findall("object")}
        config.remove(config.find("plate"))
        montaje = config.find("assemble")
        config.remove(montaje)
        secuencia = {}
        for i, placa in enumerate(placas):
            num = i+1
            px, py = (i % columnas)*307.2, -(i // columnas)*307.2
            info = ET.SubElement(config, "plate")
            meta(info, plater_id=num, plater_name=f"{num:02} - {placa['grupo']}",
                 locked="false", filament_map_mode="Auto For Flush", gcode_file="",
                 thumbnail_file=f"Metadata/plate_{num}.png")
            secuencia[f"plate_{num}"] = dict(nozzle_sequence=[], optimal_assignment=[], sequence=[])
            img = Image.new("RGB", (512, 512), "#eff2f3")
            dibujo = ImageDraw.Draw(img)
            dibujo.rectangle((0, 456, 36, 512), fill="#aaaaaa")
            anteriores = []
            for p in placa["piezas"]:
                nombre = p["pieza"]
                obj = objetos.pop(nombre+".stl")
                uid = obj.get("id")
                v, f = malla(origen, recursos[uid])
                assert np.allclose(np.ptp(v, axis=0), p["medidas"], atol=.0001, rtol=0), nombre
                x, y, angulo = p["lugar"]
                a = math.radians(angulo)
                c, s = math.cos(a), math.sin(a)
                giro = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
                item = items.pop(uid)
                item.set("transform", matriz([*giro.ravel(), px+x, py+y, -v[:, 2].min()]))
                ET.SubElement(montaje, "assemble_item", object_id=uid, instance_id="0",
                              transform=matriz(p["montaje"]), offset="0 0 0")
                meta(ET.SubElement(info, "model_instance"), object_id=uid,
                     instance_id=0, identify_id=len(filas)+1)
                adhesivo = p["grupo"] == "Adhesivo"
                if adhesivo:
                    item.set("printable", "0")  # Representa una película de 0,15 mm de epoxi.
                elif placa["grupo"] == "Tubos":
                    meta(obj, brim_type="outer_only", brim_width=6)
                xy = (v @ giro)[:, :2]+[x, y]
                contorno = shapely.MultiPoint(xy).convex_hull
                assert xy.min() >= 5 and xy.max() <= 251 and np.ptp(v[:, 2]) < 250, nombre
                assert contorno.distance(shapely.box(0, 0, 18, 28)) > 5, nombre
                assert all(contorno.distance(o) > 7 for o in anteriores), nombre
                anteriores.append(contorno)
                puntos = np.rint(xy*[2, -2]+[0, 512]).astype(int)
                color = "#9ca0a2" if adhesivo else "#286889"
                for cara in puntos[f]:
                    dibujo.polygon(cara.ravel().tolist(), fill=color)
                filas.append([num, placa["grupo"], p["grupo"], p["nombre"], nombre,
                              "no" if adhesivo else "sí", x, y, *[round(d, 3) for d in p["medidas"]]])
            for sufijo, tam in (("", 512), ("_small", 128)):
                buf = io.BytesIO()
                img.resize((tam, tam), Image.Resampling.LANCZOS).save(buf, format="PNG")
                destino.writestr(f"Metadata/plate_{num}{sufijo}.png", buf.getvalue())
        assert not objetos and not items
        config.append(montaje)
        perfil = json.loads(origen.read("Metadata/project_settings.config"))
        cambios = dict(brim_width="3", enable_support="1", support_type="normal(auto)",
                       detect_thin_wall="1")
        perfil.update(cambios, curr_bed_type="Textured PEI Plate")
        perfil["different_settings_to_system"][0] = ";".join(sorted(cambios))
        for ruta, datos in (("3D/3dmodel.model", modelo), ("Metadata/model_settings.config", config)):
            destino.writestr(ruta, ET.tostring(datos, encoding="utf-8", xml_declaration=True))
        destino.writestr("Metadata/project_settings.config", json.dumps(perfil, ensure_ascii=False))
        destino.writestr("Metadata/filament_sequence.json", json.dumps(secuencia))
        for ruta in origen.namelist():
            if ruta not in destino.namelist() and not ruta.startswith(("Metadata/plate_", "Metadata/cut_")):
                destino.writestr(ruta, origen.read(ruta))
    with (kit/"planchas.csv").open("w", newline="") as salida:
        w = csv.writer(salida)
        w.writerow(["plancha", "etapa", "grupo", "original", "objeto", "imprimir",
                    "centro_x_mm", "centro_y_mm", "largo_mm", "ancho_mm", "alto_mm"])
        w.writerows(filas)
    print(ARCHIVO, len(placas), "planchas,", len(filas), "objetos")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kit", type=Path)
    generar(cli.parse_args().kit)
