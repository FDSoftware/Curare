"""Generar las planchas DXF y releer cada archivo antes de empaquetarlo."""
import argparse
from collections import defaultdict
import csv
import math
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import ezdxf
from PIL import Image, ImageDraw, ImageFont
import rectpack as rp
import shapely as sh
from shapely import affinity as af
from shapely.ops import polylabel

from perfiles import BASE, ALAMO, LIVIANO, ABEDUL, FINO, CONTRACHAPADO, despiece, disco, origen


FORMATOS = {CONTRACHAPADO: (900, 600), FINO: (300, 110)}
CAPAS = {"CORTE": 7, "GRABADO": 1, "CENTRO_CIEGO": 5}


def encajar(piezas, largo, ancho):
    # Trabajar en centésimas redondeando hacia afuera. No girar la veta.
    opciones = []
    for algoritmo in (rp.MaxRectsBssf, rp.MaxRectsBaf, rp.MaxRectsBl):
        for orden in (rp.SORT_AREA, rp.SORT_LSIDE, rp.SORT_SSIDE, rp.SORT_PERI):
            pack = rp.newPacker(rotation=False, pack_algo=algoritmo, sort_algo=orden)
            pack.add_bin((largo-2)*100, (ancho-2)*100, count=len(piezas))
            for i, p in enumerate(piezas):
                w, h = p.forma.bounds[2:]
                pack.add_rect(math.ceil(w*100)+200, math.ceil(h*100)+200, rid=i)
            pack.pack()
            if len(pack.rect_list()) == len(piezas):
                tablas = [[(piezas[r.rid], 2+r.x/100, 2+r.y/100, 0) for r in b] for b in pack]
                opciones.append(tablas)
    if not opciones:
        raise ValueError(f"No entra en {largo} × {ancho}: {[p.nombre for p in piezas]}")
    return min(opciones, key=lambda t: (len(t), sum(max(x+p.forma.bounds[2] for p, x, _, _ in b) for b in t)))


def distribuir(material, ps):
    if material == "balsa_2mm":
        tablas = defaultdict(list)
        por_nombre = {p.nombre: p for p in ps}
        with (BASE/"compras/reparto_costillas.csv").open() as f:
            for r in csv.DictReader(f):
                nombre = r["costilla"]+("I" if r["copia"] == "1" else "D")
                p = por_nombre.pop(nombre)
                w, h = p.forma.bounds[2:]
                assert w <= float(r["reserva_largo_mm"]) and h <= float(r["reserva_ancho_mm"])
                tablas[int(r["tabla_900x80x2"])].append((p, float(r["x_mm"]), float(r["y_mm"]), 0))
        assert not por_nombre and len(tablas) == 5
        return list(tablas.values())
    extras = []
    if material == "balsa_5mm":
        # Las cuñas de cola se intercalan y la banda central trasera entra
        # en el hueco del ala. Las reservas rectangulares gastarían más tablas.
        por_id = {p.codigo: p for p in ps}
        def situar(codigo, x, y, giro=0):
            return por_id[codigo], x, y, giro
        # La boca del tren mide 78 mm. Preservar el fondo entero con 1 mm
        # de margen transversal en vez de añadir otra junta longitudinal.
        return [
            [situar("0251", 2, 2), situar("0511", 450, 2)],
            [situar("0261", 2, 2), situar("099", 2, 72)],
            [situar("0521", 2, 2), situar("115", 2, 72)],
            [situar("0252", 2, 2), situar("0512", 2, 28), situar("096", 2, 54), situar("112", 2, 66)],
            [situar("0253", 2, 11.25), situar("0262", 490, 2), situar("098", 2, 73)],
            [situar("0513", 2, 11.25), situar("0522", 490, 2), situar("114", 2, 73)],
            [situar("0263", 2, 16), situar("0523", 2, 2, 180), situar("097", 2, 56), situar("113", 2, 68)],
            [situar("085", 2, 1), situar("086", 233, 2)],
        ]
    if material == "balsa_12mm":
        # Parejas de cuñas con los extremos anchos opuestos. No mezclar
        # el dorso opcional con los perfiles del resto del avión.
        d = [p for p in ps if p.nombre == "Dorso"]
        for k in (0, 1, 4, 5):
            giro = 180 if k % 2 else 0
            extras.append([(d[k], 2, 2, giro), (d[k+2], 2, 35, 180-giro)])
        ps = [p for p in ps if p.nombre != "Dorso"]
    return encajar(ps, *FORMATOS.get(material, (900, 80)))+extras


def identificador(g, codigo, centros):
    # Dígitos vectoriales de 3 mm. Un programa de corte no necesita fuentes.
    libre = g.difference(sh.union_all([c.buffer(3) for c in centros]))
    ancho = len(codigo)*2.4-.6
    for punto in (libre.centroid, libre.representative_point(), sh.box(*g.bounds).centroid):
        x, y = punto.x-ancho/2, punto.y-1.5
        if libre.contains(sh.box(x-.55, y-.55, x+ancho+.55, y+3.55)):
            break
    else:
        punto = polylabel(g, tolerance=.1)
        x, y = punto.x-ancho/2, punto.y-1.5
    segmentos = dict(a=(0, 2.7, 1.8, 3), b=(1.5, 1.69, 1.8, 2.66),
                     c=(1.5, .34, 1.8, 1.31), d=(0, 0, 1.8, .3),
                     e=(0, .34, .3, 1.31), f=(0, 1.69, .3, 2.66), g=(0, 1.35, 1.8, 1.65))
    cifras = ("abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
    for i, numero in enumerate(codigo):
        for s in cifras[int(numero)]:
            a, b, c, d = segmentos[s]
            marca = sh.box(x+i*2.4+a, y+b, x+i*2.4+c, y+d)
            assert libre.contains(marca) and libre.boundary.distance(marca) > .4, codigo
            yield marca


def posicion(p, x, y, giro):
    g = p.forma
    if giro:
        assert giro == 180 and not p.centros
        g = origen(af.rotate(g, giro))
    return af.translate(g, x, y)


def dibujar(archivo, tabla, largo, ancho):
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LIMMIN"] = (0, 0)
    doc.header["$LIMMAX"] = (largo, ancho)
    doc.appids.add("CURARE")
    doc.set_modelspace_vport(height=max(ancho, largo*.58)*1.1, center=(largo/2, ancho/2))
    for capa, color in CAPAS.items():
        doc.layers.add(capa, color=color)
    espacio = doc.modelspace()
    def cerrado(ring, capa, codigo):
        attrs = {"layer": capa}
        if len(ring.coords) == 257 and ring.length > 0:
            c = sh.box(*ring.bounds).centroid
            radio = (ring.bounds[2]-ring.bounds[0])/2
            if all(abs(math.hypot(u-c.x, v-c.y)-radio) < 1e-7 for u, v in ring.coords):
                e = espacio.add_circle((c.x, c.y), radio, dxfattribs=attrs)
                e.set_xdata("CURARE", [(1000, codigo)])
                return
        e = espacio.add_lwpolyline(ring.coords[:-1], close=True, dxfattribs=attrs)
        e.set_xdata("CURARE", [(1000, codigo)])

    bordes = []
    for p, x, y, giro in tabla:
        g = posicion(p, x, y, giro)
        centros = [sh.Point(x+u, y+v) for u, v in p.centros]
        for marca in identificador(g, p.codigo, centros):
            cerrado(marca.exterior, "GRABADO", p.codigo)
        for c in centros:
            for dx, dy in ((1, 0), (0, 1)):
                e = espacio.add_line((c.x-dx, c.y-dy), (c.x+dx, c.y+dy),
                                     dxfattribs={"layer": "CENTRO_CIEGO"})
                e.set_xdata("CURARE", [(1000, p.codigo)])
        bordes.append((p.codigo, g))
    for codigo, g in bordes:
        for h in g.interiors:
            cerrado(h, "CORTE", codigo)
    for codigo, g in bordes:
        cerrado(g.exterior, "CORTE", codigo)
    doc.saveas(archivo)


def verificar(archivo, tabla, largo, ancho):
    doc = ezdxf.readfile(archivo)
    auditor = doc.audit()
    assert doc.units == ezdxf.units.MM and not auditor.errors and not auditor.fixes, archivo
    capas = defaultdict(lambda: defaultdict(list))
    for e in doc.modelspace():
        capa = e.dxf.layer
        assert capa in CAPAS
        if e.dxftype() == "CIRCLE":
            geom = disco(e.dxf.center.x, e.dxf.center.y, e.dxf.radius)
        elif e.dxftype() == "LINE":
            assert capa == "CENTRO_CIEGO"
            geom = sh.LineString([e.dxf.start.xy, e.dxf.end.xy])
        else:
            assert e.dxftype() == "LWPOLYLINE" and e.closed
            geom = sh.Polygon(e.get_points("xy"))
        assert geom.is_valid and geom.length > 0
        capas[e.get_xdata("CURARE")[0].value][capa].append(geom)
    assert set(capas) == {p.codigo for p, *_ in tabla}
    anteriores = []
    for p, x, y, giro in tabla:
        entidad = capas[p.codigo]
        contorno, *huecos = sorted(entidad["CORTE"], key=lambda g: -g.area)
        margen = 1 if p.nombre == "FondoAbierto" else 2
        assert sh.box(margen, margen, largo-margen, ancho-margen).covers(contorno), p.nombre
        assert all(contorno.distance(o) >= 1.99999 for o in anteriores), p.nombre
        anteriores.append(contorno)
        real = contorno.difference(sh.union_all(huecos))
        assert len(huecos) == len(p.forma.interiors) == len(real.interiors)
        assert real.symmetric_difference(posicion(p, x, y, giro)).area < .00001, p.nombre
        assert len(entidad["CENTRO_CIEGO"]) == 2*len(p.centros)
        assert entidad["GRABADO"] and all(real.contains(k) for k in entidad["GRABADO"]+entidad["CENTRO_CIEGO"])


def plano(destino, planos):
    # Resumen de las posiciones en el mismo sentido que los DXF (Y hacia arriba).
    alto = sum(52+round(h*1.35) for _, _, _, h in planos)+20
    img = Image.new("RGB", (1440, alto), "white")
    d = ImageDraw.Draw(img)
    titulo = ImageFont.truetype("DejaVuSans.ttf", 18)
    fuente = ImageFont.truetype("DejaVuSans.ttf", 12)
    y = 5
    for nombre, tabla, w, h in planos:
        d.text((18, y+5), f"{nombre}   ·   {w} × {h} mm   ·   {len(tabla)} piezas", font=titulo, fill="#17394d")
        y += 34+round(h*1.35)
        d.rectangle((18, y-h*1.35, 18+w*1.35, y), fill="#edf1f3", outline="#a4b4bb")
        for p, x, yy, giro in tabla:
            g = posicion(p, x, yy, giro)
            for ring in [g.exterior, *g.interiors]:
                d.polygon([(18+u*1.35, y-v*1.35) for u, v in ring.coords],
                          fill="#457389" if ring == g.exterior else "#edf1f3")
            if min(g.bounds[2]-x, g.bounds[3]-yy) > 12 or p.nombre.startswith("Regleta"):
                c = g.representative_point()
                d.text((18+1.35*c.x, y-1.35*c.y), p.codigo, anchor="mm", fill="white",
                       stroke_fill="#17394d", stroke_width=1, font=fuente)
        y += 18
    img.save(destino/"planchas.png")


def empalmes(destino, piezas):
    grupos = defaultdict(list)
    for p in piezas:
        if p.registro:
            nombre, x, y = p.registro
            grupos[nombre].append((p.codigo, posicion(p, x, y, 0)))
    img = Image.new("RGB", (1500, 875), "white")
    d = ImageDraw.Draw(img)
    titulo = ImageFont.truetype("DejaVuSans.ttf", 21)
    fuente = ImageFont.truetype("DejaVuSans.ttf", 17)
    d.text((32, 18), "Curare 60   /   Empalmes propuestos   ·   Vista de armado, sin escala",
           font=titulo, fill="#17394d")
    for nombre, x, y, escala in (("CostadoI", 32, 285, 1.2), ("CostadoD", 32, 535, 1.2),
                                 ("Deriva", 32, 805, 1.6), ("Timon", 900, 805, 2.1)):
        partes = grupos[nombre]
        conjunto = sh.union_all([g for _, g in partes], grid_size=.0001)
        assert conjunto.geom_type == "Polygon"
        w, h = conjunto.bounds[2:]
        d.text((x, y-h*escala-35), f"{nombre}   ·   {w:.2f} × {h:.2f} mm", font=titulo, fill="#17394d")
        for i, (codigo, g) in enumerate(partes):
            color = ("#286576", "#a95529")[(i+i//2) % 2]
            for ring in [g.exterior, *g.interiors]:
                d.polygon([(x+u*escala, y-v*escala) for u, v in ring.coords],
                          fill=color if ring == g.exterior else "white", outline="white")
            c = g.representative_point()
            d.text((x+escala*c.x, y-escala*c.y), codigo, anchor="mm", font=fuente,
                   fill="white", stroke_fill=color, stroke_width=2)
    d.text((32, 832), "Proa a la izquierda. Girar 0523 media vuelta desde su posición en la plancha. No espejar.",
           font=fuente, fill="#17394d")
    img.save(destino/"empalmes.png")


def generar(destino):
    destino.mkdir(parents=True, exist_ok=True)
    if any(f.name not in ("generar.py", "perfiles.py", "README.md", "__pycache__") for f in destino.iterdir()):
        raise ValueError("Usar un destino vacío")
    ezdxf.options.write_fixed_meta_data_for_testing = True
    piezas = despiece()
    grupos = defaultdict(list)
    for pieza in piezas:
        grupo = CONTRACHAPADO if pieza.material in (ALAMO, LIVIANO, ABEDUL) else pieza.material
        grupos[grupo].append(pieza)
    filas, planos = [], []
    for mat in sorted(grupos):
        largo, ancho = FORMATOS.get(mat, (900, 80))
        tablas = distribuir(mat, grupos[mat])
        print(mat, len(tablas), "planchas,", len(grupos[mat]), "piezas")
        (destino/mat).mkdir()
        for i, tabla in enumerate(tablas, 1):
            archivo = destino/mat/f"{mat}_n{i:02}.dxf"
            dibujar(archivo, tabla, largo, ancho)
            verificar(archivo, tabla, largo, ancho)
            planos.append((archivo.stem, tabla, largo, ancho))
            for p, x, y, giro in tabla:
                w, h = p.forma.bounds[2:]
                conjunto, u, v = p.registro or ("", "", "")
                if conjunto:
                    u, v = round(u, 4), round(v, 4)
                filas.append((p.codigo, p.nombre, mat, archivo.name, largo, ancho, x, y,
                              round(w, 4), round(h, 4), giro, p.nota, conjunto, u, v, p.material))
    assert sorted(r[0] for r in filas) == sorted(p.codigo for p in piezas)
    with (destino/"piezas.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("grabado", "pieza", "material", "archivo", "tabla_X_mm", "tabla_Y_mm",
                    "X_mm", "Y_mm", "largo_mm", "ancho_mm", "giro_grados", "preparacion",
                    "empalme", "armado_X_mm", "armado_Y_mm", "material_original"))
        w.writerows(sorted(filas))
    plano(destino, planos)
    empalmes(destino, piezas)
    with ZipFile(destino/"Curare_60_DXF.zip", "w", ZIP_DEFLATED) as z:
        for ruta in sorted(destino.glob("*/*.dxf"))+[destino/"piezas.csv", destino/"planchas.png", destino/"empalmes.png"]:
            z.write(ruta, ruta.relative_to(destino))
        z.write(Path(__file__).with_name("README.md"), "README.md")
    print(len(planos), "DXF verificados;", len(filas), "piezas identificadas")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destino", type=Path)
    generar(cli.parse_args().destino)
