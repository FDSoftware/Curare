"""Despiece del Hybrid 60. Coordenadas de taller en mm, veta longitudinal en X."""
import csv
from dataclasses import dataclass
from io import TextIOWrapper
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from ezdxf.math import Bezier4P, Vec2
import numpy as np
import shapely as sh
from shapely import affinity as af
import trimesh


BASE = Path(__file__).resolve().parents[1]
ALAMO = "contrachapado_alamo_3mm"
LIVIANO = "contrachapado_liviano_3mm"
ABEDUL = "contrachapado_abedul_3mm"
FINO = "contrachapado_abedul_1p5mm"
CONTRACHAPADO = "contrachapado_3mm"


@dataclass
class Pieza:
    codigo: str
    nombre: str
    material: str
    forma: sh.Polygon
    nota: str
    centros: tuple = ()
    registro: tuple = ()


def inventario():
    # La cotización aporta únicamente la relación código-nombre, no el MDF
    # equivalente, los cortes arbitrarios a 690 mm ni sus siluetas aproximadas.
    with ZipFile(BASE/"compras/Curare_60_estimacion_laser_2026-12-17.zip") as z:
        with z.open("partes.csv") as f:
            ids = {r["pieza"]: r["ID_grabado"] for r in csv.DictReader(TextIOWrapper(f))}
    assert sorted(ids.values()) == [f"{i:03}" for i in range(1, 129)]
    return ids


def leer(elemento):
    tipo = elemento.tag.split("}")[-1]
    if tipo == "polygon":
        return sh.Polygon(np.fromstring(elemento.get("points").replace(",", " "), sep=" ").reshape(-1, 2))
    if tipo == "circle":
        x, y, r = (float(elemento.get(k)) for k in ("cx", "cy", "r"))
        return disco(x, y, r)
    if tipo == "rect":
        x, y, w, h = (float(elemento.get(k)) for k in ("x", "y", "width", "height"))
        return sh.box(x, y, x+w, y+h)
    assert tipo == "path" and elemento.get("d").strip().endswith("Z")
    puntos = []
    for cmd, datos in re.findall(r"([a-zA-Z])([^a-zA-Z]*)", elemento.get("d")):
        vals = list(map(float, datos.split()))
        if cmd in ("M", "L"):
            puntos.append(Vec2(*vals))
        elif cmd == "C":
            curva = Bezier4P([puntos[-1], *(Vec2(*vals[i:i+2]) for i in (0, 2, 4))])
            puntos.extend(Vec2(v) for v in list(curva.flattening(.002, segments=2))[1:])
        else:
            assert cmd == "Z"
    if puntos[-1].distance(puntos[0]) < .003:
        puntos.pop()
    return sh.Polygon(puntos)


def disco(x, y, radio):
    return sh.Point(x, y).buffer(radio, quad_segs=64)


def plantilla(archivo, clave):
    grupo = ET.parse(BASE/(archivo+".svg")).find(f".//*[@id='{clave}']")
    # Las traslaciones de grupo sitúan la pieza sobre la hoja de origen.
    a = [leer(k) for k in (list(grupo) or [grupo])]
    a.sort(key=lambda g: g.area, reverse=True)
    p = a[0].difference(sh.union_all(a[1:]))
    assert p.is_valid and len(p.interiors) == len(a)-1, clave
    return p


def calado(nombre):
    return ET.parse(BASE/"motor"/"calados"/(nombre+".svg"))


def origen(p):
    x, y = p.bounds[:2]
    return af.translate(p, -x, -y)


def silueta(nombre, ejes=None):
    """Envolvente para tallar, proyectada sobre la cara ancha del bruto."""
    m = trimesh.load_mesh(BASE/"mallas"/(nombre+".stl"))
    if ejes:
        xy = m.vertices[:, ejes]
    else:
        # Caja orientada: espesor, ancho y longitud. Estabilizar el signo
        # de cada eje para que el filo no cambie de lado entre ejecuciones.
        e = m.bounding_box_oriented.primitive.transform[:3, [2, 1]]
        e *= np.sign(e[np.abs(e).argmax(axis=0), [0, 1]])
        xy = m.vertices @ e
    caras = sh.polygons(xy[m.faces])
    p = sh.union_all(caras[sh.area(caras) > 1e-9], grid_size=.001)
    assert p.geom_type == "Polygon", nombre
    return origen(sh.Polygon(p.exterior).simplify(.01))


def costados(poner, lado):
    nombre = "Costado"+lado
    p = plantilla("fuselaje/costados", nombre)
    tapa = calado("Capo"+lado)
    x = float(tapa.find("{*}line").get("x1"))
    p = p.intersection(sh.box(x, -1, 1500, 400))
    if lado == "D":
        p = p.difference(leer(calado(nombre).find("{*}polygon")))
    x, y = p.bounds[:2]
    p = origen(p)
    marcas = [sh.Point(float(c.get("cx"))-x, float(c.get("cy"))-y)
              for c in tapa.findall("{*}circle")]
    assert abs(p.bounds[2]-1179.62) < .01
    trozos = []
    # Coordenadas desde la esquina superior izquierda del alzado recortado.
    # Tres bandas, uniones oblicuas escalonadas fuera de ventanas y ranuras.
    for i, (a, b, ini) in enumerate(((0, 73, 345), (73, 97, 780), (97, 157, 560)), 1):
        banda = p.intersection(sh.box(-1, a, 1200, b))
        corte = sh.Polygon([(-1, a), (ini, a), (ini+100, b), (-1, b)])
        for j, g in enumerate((banda.intersection(corte), banda.difference(corte)), 1):
            trozos.append(g)
            xx, _, _, ymax = g.bounds
            centros = tuple((m.x-xx, ymax-m.y) for m in marcas if g.contains(m))
            poner(nombre+f"-{j}", 5, af.scale(g, 1, -1), f"Banda {i} desde arriba; tramo {j} desde proa",
                  str(i), centros, (nombre, xx, p.bounds[3]-ymax))
    assert sh.union_all(trozos).symmetric_difference(p).area < .001
    assert sum(len(t.interiors) for t in trozos) == len(p.interiors)


def despiece():
    ids = inventario()
    piezas = []

    def poner(n, material, forma, nota, suf="", centros=(), registro=()):
        if isinstance(material, int):
            material = f"balsa_{material}mm"
        assert forma.geom_type == "Polygon" and forma.is_valid and forma.area > 0, n
        piezas.append(Pieza(ids[n]+suf, n, material, origen(forma), nota, centros, registro))

    def perfil(n, mat, archivo, clave=None, nota="Perfil nominal", escape=False):
        p = plantilla(archivo, clave or n)
        if escape:
            p = p.difference(leer(calado(n).find("{*}polygon")))
            nota += "; calado AX55"
        p = af.scale(p, 1, -1)  # SVG: Y hacia abajo; DXF: Y hacia arriba.
        if p.bounds[3]-p.bounds[1] > p.bounds[2]-p.bounds[0]:
            p = af.rotate(p, 90)
        poner(n, mat, p, nota)

    for lado in "ID":
        for i in range(3, 14):
            n = f"W{i}"
            perfil(n+lado, 2, "perfiles_union" if i <= 7 else "ala/perfiles", n,
                   "Pilotos Ø2; terminar con diedro" if i <= 7 else "Perfil nominal")
        for i in range(1, 8):
            perfil(f"S{i}"+lado, 2, "empenaje/perfiles", f"S{i}", "Estabilizador hoja 1")
        perfil("Raiz"+lado, ABEDUL, "perfiles_union", "Raiz", "Abedul propuesto; verificar los pasos")
        for w in (3, 4, 7):
            perfil(f"RefuerzoW{w}"+lado, FINO, "refuerzos_union", nota="Cara interior; pilotos Ø2")
        perfil("PlacaTren"+lado, ABEDUL, "ala/placas_tren", "Placa"+lado, "Biselar en el montaje")
        perfil("Refuerzo"+lado, LIVIANO, "fuselaje/refuerzos", escape=lado=="D")
        costados(poner, lado)
    for n in ("F1a", "F1b", "F2a", "F2b", "F3", "Bandeja"):
        perfil(n, ALAMO, "fuselaje/cuadernas", escape=n.startswith("F1"))
    perfil("F4", ALAMO, "fuselaje/F4", nota="Enteriza; ajustar pasos y cajeras al presentar")
    perfil("BandejaBaja", LIVIANO, "motor/calados/BandejaBaja", "SoporteTren")
    for n in ("PatinCola", "PosteCola"):
        perfil(n, 10, "fuselaje/Talon", nota="10 mm propuestos; biselar poste")
    for g in ET.parse(BASE/"fijacion_ala.svg").findall("{*}g"):
        n = g.get("id")
        perfil(n, ABEDUL, "fijacion_ala", nota="Laminar en orden y ajustar biseles")

    # Fondos en desarrollo longitudinal de su generatriz, no en planta.
    frente, escape, canal = [leer(e) for e in calado("FondoAbierto").findall("{*}polygon")]
    p = frente.difference(escape.union(canal))
    tramos = []
    largo = 0
    for a, b, dz in ((210, 360, 5.56), (360, 437, 2.84)):
        f = math.hypot(b-a, dz)/(b-a)
        tramo = p.intersection(sh.box(a, -50, b, 50))
        tramos.append(af.affine_transform(tramo, [f, 0, 0, -1, largo-a*f, 0]))
        largo += (b-a)*f
    poner("FondoAbierto", 5, sh.union_all(tramos, grid_size=.0001), "Presentar canal y escape; 1 mm al canto")
    poner("FondoCola", 5, silueta("FondoCola"), "Bruto inclinado; ajustar inglete y encuentro F3")
    for lado in "ID":
        for n in ("Flap", "Aleron", "Elevador", "PuntaEstab"):
            poner(n+lado, 8 if n in ("Flap", "Aleron") else 10, silueta(n+lado),
                  "Bruto para tallar el perfil y biselar")
        # Punta de 25,4 mm: tres capas de 10 + 10 + 6 mm, perfil de raíz.
        for i, esp in enumerate((10, 10, 6), 1):
            poner("Punta"+lado, esp, silueta("Punta"+lado), "Bruto laminado 26 → 25,4 mm", str(i))
    for n in ("Deriva", "Timon"):
        p = silueta(n, [0, 2])
        if n == "Timon":
            p = origen(af.rotate(p, -math.degrees(math.atan2(596.90, 54.33))))
        w, h = p.bounds[2:]
        assert 76 < h < 152
        bandas = [p.intersection(sh.box(-1, a, w+1, b)) for a, b in ((0, h/2), (h/2, h))]
        assert sh.union_all(bandas).symmetric_difference(p).area < .001
        for i, parte in enumerate(bandas, 1):
            poner(n, 10, parte, "Encolar por canto; perfilar y biselar", str(i),
                  registro=(n, *parte.bounds[:2]))
    for n, esp in (("RemateCabina", 8), ("MarcoCabina", 10), ("MarcoTrasero", 12)):
        poner(n, esp, silueta(n), "Bruto de cabina; tallar en el montaje")
    for i in (1, 2):
        poner("AsientoDeriva", 10, silueta("AsientoDeriva"), "Bruto laminado 2 × 10; tallar cajeras", str(i))
    # Envolvente maciza opcional para tallar el dorso sin confundirla con una piel.
    # Cuatro capas de 12, cada una en dos mitades; pequeña sobremedida en los cantos.
    mitad = sh.Polygon([(0, 0), (668, 0), (668, 18.5), (296, 33.5), (0, 40)])
    for i in range(8):
        poner("Dorso", 12, af.scale(mitad, 1, (-1)**i),
              f"Opcional: bruto macizo, capa {i//2+1}; tallar al dorso", str(i+1))

    puente = sh.box(0, 0, 52, 16)
    for x in (8, 44):
        puente = puente.difference(disco(x, 8, 1.65))
    poner("PuenteRetencion", ABEDUL, puente, "Propuesta: calibrar a 2,5 mm")

    def laminar(nombre, forma, espesor, acabado):
        capas = math.ceil(espesor/3)
        for i in range(1, capas+1):
            poner(nombre, CONTRACHAPADO, forma,
                  f"Capa {i}/{capas}; laminar y calibrar a {espesor} mm; {acabado}", str(i))

    for lado in "ID":
        for n, mat, w, h, nota in (
            ("LargueroSup", 5, 800, 10, "Calibrar a 4,85 × 9,94"),
            ("LargueroInf", 5, 800, 10, "Calibrar a 4,85 × 9,94"),
            ("ApoyoAlto", 5, 700, 5, "Continuo hasta F4"),
            ("ApoyoBajo", 5, 700, 5, "Continuo hasta F4"),
            ("Triangular", 10, 700, 10, "Perfilar a triangular de 3/8"),
            ("EstabLargSup", 3, 325, 6.5, "Balsa dura; inglete"),
            ("EstabLargInf", 3, 325, 6.5, "Balsa dura; inglete"),
            ("FalsoAtaque", 3, 800, 21.15, "Perfilar según costillas"),
            ("Ataque", 10, 800, 21.15, "Perfilar según costillas"),
            ("Salida", 8, 800, 8, "Perfilar según costillas"),
            ("EstabAtaque", 8, 325, 8, "Calibrar a 6,5 mm; perfilar"),
            ("EstabFalsoAtaque", 3, 325, 8, "Perfilar según costillas"),
            ("EstabSalida", 8, 325, 8.1, "Calibrar a 6,5 mm; perfilar"),
        ):
            poner(n+lado, mat, sh.box(0, 0, w, h), "Bruto: "+nota)
        laminar("Regleta"+lado, sh.box(0, 0, 166, 10.5), 5, "ajustar al refuerzo")
        laminar("Carril"+lado, sh.box(0, 0, 43, 33), 9, "dejar 22 mm entre carriles")
        laminar("Anclaje"+lado, sh.box(0, 0, 27, 16).difference(disco(15, 8, 1.5)),
                10, "alinear paso Ø3; hacer cajera Ø5 ciega de 8 mm desde arriba")
    taco = sh.box(0, 0, 44, 16)
    for x in (10, 34):
        taco = taco.difference(disco(x, 8, 2.25))
    laminar("ApoyoF8", taco, 10, "alinear los dos pasos Ø4,5")
    assert {p.nombre for p in piezas} == set(ids)
    assert len({p.codigo for p in piezas}) == len(piezas)
    assert sum(len(p.centros) for p in piezas) == 5
    return piezas
