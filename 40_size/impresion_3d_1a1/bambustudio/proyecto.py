"""Distribuye mallas importadas por Bambu Studio, conservando su geometría y perfiles."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import json
import math
from pathlib import Path
import uuid
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image, ImageDraw


STL = Path(__file__).resolve().parents[1]/"P1S"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("", CORE)
ET.register_namespace("p", PROD)


def xml(root):
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def meta(root, key, value):
    ET.SubElement(root,"metadata",key=key,value=str(value))


def caras(ruta):
    data = ruta.read_bytes()
    n = int.from_bytes(data[80:84],"little")
    if len(data) != 84 + n*50:
        raise ValueError(f"STL binario inválido: {ruta}")
    return np.ndarray(n, dtype=[("n","<f4",3),("p","<f4",(3,3)),("a","<u2")],
                      buffer=data, offset=84)["p"]


def generar(semilla, planchas, destino, inicio, total):
    """Cada coordenada del reparto es local a su propia plancha de 256 mm."""
    ncols = math.ceil(math.sqrt(len(planchas)))
    filas = []
    with ZipFile(semilla) as inp, ZipFile(destino,"w",ZIP_DEFLATED) as out:
        modelo = ET.fromstring(inp.read("3D/3dmodel.model"))
        modelo.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
        modelo.find("{*}metadata[@name='Title']").text = destino.stem
        modelo.find("{*}metadata[@name='Description']").text = (
            f"Curare 40 a escala 1:1 · P1S · planchas {inicio}–{inicio+len(planchas)-1} de {total}")
        recursos, build = modelo.find("{*}resources"), modelo.find("{*}build")
        item_base = {i.get("objectid"):i for i in build}
        for i in list(build):
            build.remove(i)
        settings = ET.fromstring(inp.read("Metadata/model_settings.config"))
        por_nombre = defaultdict(list)
        for o in settings.findall("object"):
            por_nombre[o.find("metadata[@key='name']").get("value")].append(o.get("id"))
        def id_pieza(p):
            return por_nombre[Path(p["stl"]).name][p["copia"]-1]
        usados = {id_pieza(p) for placa in planchas for p in placa["piezas"]}
        rutas = set()
        for o in list(recursos):
            if o.get("id") not in usados:
                recursos.remove(o)
            else:
                for c in o.findall(".//{*}component"):
                    ruta = c.get(f"{{{PROD}}}path").lstrip("/")
                    rutas.add(ruta)
        for o in list(settings):
            if o.tag!="object" or o.get("id") not in usados:
                settings.remove(o)
        for ruta in sorted(rutas):
            out.writestr(ruta,inp.read(ruta))
        rels = ET.Element("Relationships",xmlns=REL)
        for i,ruta in enumerate(sorted(rutas),1):
            ET.SubElement(rels,"Relationship",Target="/"+ruta,Id=f"rel-{i}",
                          Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel")
        out.writestr("3D/_rels/3dmodel.model.rels",xml(rels))

        instancias = Counter()
        for i,placa in enumerate(planchas):
            numero = inicio+i
            px, py = (i%ncols)*307.2, -(i//ncols)*307.2
            info = ET.SubElement(settings,"plate")
            titulo = f"{numero:02} - {placa['nombre']}"
            if any(c in '<>:/\\|?*"' or ord(c) < 32 for c in titulo):
                raise ValueError(f"Nombre de plancha no válido para Bambu Studio: {titulo!r}")
            for k,v in (("plater_id",i+1),("plater_name",titulo),("locked","false"),
                        ("filament_map_mode","Auto For Flush"),("gcode_file",""),
                        ("thumbnail_file",f"Metadata/plate_{i+1}.png")):
                meta(info,k,v)
            img = Image.new("RGB",(512,512),"#f0f2f3")
            dibujo = ImageDraw.Draw(img)
            dibujo.rectangle((0,456,36,512), fill="#b8b8b8")
            for p in placa["piezas"]:
                stl = p["stl"]
                uid = id_pieza(p)
                puntos = caras(STL/stl)
                a = math.radians(p["angulo"])
                c,s = round(math.cos(a),12), round(math.sin(a),12)
                x,y = p["x"],p["y"]
                giro = np.array([[c,s,0],[-s,c,0],[0,0,1]])
                if "giro_apoyo" in p:
                    giro = np.array(p["giro_apoyo"]) @ giro
                rotados = puntos @ giro
                z = -float(rotados[:,:,2].min())
                transform = [*giro.ravel(),px+x,py+y,z]
                item = ET.SubElement(build,f"{{{CORE}}}item",dict(item_base[uid].attrib))
                item.set("transform"," ".join(f"{v:.9f}" for v in transform))
                item.set(f"{{{PROD}}}UUID",str(uuid.uuid5(uuid.NAMESPACE_URL, f"curare/{stl}/{p['copia']}")))
                instancia = ET.SubElement(info,"model_instance")
                for k,v in (("object_id",uid),("instance_id",instancias[uid]),("identify_id",len(filas)+1)):
                    meta(instancia,k,v)
                instancias[uid]+=1
                filas.append((destino.name,i+1,numero,placa["nombre"],stl,p["copia"]))
                xy = rotados[:,:,:2] + [x,y]
                assert np.min(xy)>=-.001 and np.max(xy)<=256.001,stl
                xy = np.rint(xy*[2,-2]+[0,512]).astype(int)
                color = {"galgas":"#aa6530","utiles":"#457452","estructura":"#386c87"}[stl.split("/")[0]]
                for t in xy:
                    dibujo.polygon(t.ravel().tolist(),fill=color)
            for sufijo,tam in (("",512),("_small",128)):
                buf=io.BytesIO()
                img.resize((tam,tam),Image.Resampling.LANCZOS).save(buf,format="PNG")
                out.writestr(f"Metadata/plate_{i+1}{sufijo}.png",buf.getvalue())
        ET.SubElement(settings,"assemble")
        perfil = json.loads(inp.read("Metadata/project_settings.config"))
        perfil.update(curr_bed_type="Textured PEI Plate",brim_width="3",enable_support="1",
                      support_type="normal(auto)", print_sequence="by layer")
        # Studio carga el perfil del sistema y conserva las opciones del proceso
        # que el proyecto identifica como modificadas.
        cambios = perfil["different_settings_to_system"]
        opciones = set(filter(None, cambios[0].split(";")))
        cambios[0] = ";".join(sorted(opciones | {"brim_width", "enable_support", "support_type"}))
        assert perfil["printer_model"]=="Bambu Lab P1S" and perfil["nozzle_diameter"]==["0.4"]
        out.writestr("Metadata/project_settings.config",json.dumps(perfil,ensure_ascii=False))
        out.writestr("Metadata/model_settings.config",xml(settings))
        out.writestr("3D/3dmodel.model",xml(modelo))
        for k in ("[Content_Types].xml","_rels/.rels","Metadata/slice_info.config"):
            out.writestr(k,inp.read(k))
        out.writestr("Metadata/filament_sequence.json",json.dumps({
            f"plate_{i+1}":{"nozzle_sequence":[],"optimal_assignment":[],"sequence":[]}
            for i in range(len(planchas))}))
    return filas


if __name__=="__main__":
    from distribuir import familia_proyecto
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conjunto",choices=("estructura","servos_tren"),default="estructura")
    parser.add_argument("semilla",type=Path,help="3MF P1S con un objeto por copia del índice, sin orientar")
    parser.add_argument("reparto",type=Path)
    parser.add_argument("destino",type=Path)
    args=parser.parse_args()
    placas=json.loads(args.reparto.read_text())
    with (STL/"piezas.csv").open() as f:
        esperadas=Counter({r["stl"]:int(r["cantidad"]) for r in csv.DictReader(f)
                           if familia_proyecto(r,args.conjunto)})
    assert Counter(p["stl"] for placa in placas for p in placa["piezas"])==esperadas
    args.destino.mkdir(parents=True,exist_ok=True)
    filas=[]
    for i in range(0,len(placas),36):
        ultimo=min(i+36,len(placas))
        assert 0 < ultimo-i <= 36, "Bambu Studio admite hasta 36 planchas por proyecto"
        nombre = "Estructura_base" if args.conjunto=="estructura" else "Servos_y_tren"
        proyecto=args.destino/f"Curare_40_P1S_{i+1:02}-{ultimo:02}_{nombre}.3mf"
        filas.extend(generar(args.semilla,placas[i:ultimo],proyecto,i+1,len(placas)))
    with (args.destino/"planchas.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(("proyecto","plancha_local","plancha_global","etapa","stl","copia"))
        w.writerows(filas)
