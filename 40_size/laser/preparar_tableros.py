"""Distribuir contornos nominales del Curare 40 respetando la veta y el stock."""
import argparse
import csv
import math
import re
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from shapely.affinity import rotate
from shapely.geometry import Point, Polygon, box
from svgpathtools import Line, parse_path


ROOT = Path(__file__).resolve().parent
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
MARGIN, GAP = 3, 4  # milímetros, entre líneas centrales
BALSA_LENGTH, BALSA_WIDTH = 900, 80
ABEDUL_3MM = 920, 600  # plancha comercial confirmada, a pedido
JOINT_ALLOWANCE = 2  # reserva de ancho por rectificado de cantos
CATALOG = {1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12}
CALIBRATE = {2.5: 3, 7: 8, 9: 10}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tag(node):
    return node.tag.removeprefix("{" + SVG + "}")


def contours(node):
    """Geometría para comprobar; el archivo de corte usa los nodos originales."""
    require("transform" not in node.attrib, "Transformación de origen no admitida")
    if tag(node) == "g":
        return [poly for child in node for poly in contours(child)]
    if tag(node) == "circle":
        x, y, r = (float(node.attrib[k]) for k in ("cx", "cy", "r"))
        return [Point(x, y).buffer(r, quad_segs=128)]
    if tag(node) == "polygon":
        numbers = list(map(float, node.attrib["points"].replace(",", " ").split()))
        require(len(numbers) % 2 == 0, "Coordenada incompleta")
        return [Polygon(zip(numbers[::2], numbers[1::2]))]
    if tag(node) == "rect":
        require(not {"rx", "ry"} & node.attrib.keys(), "Rectángulo redondeado")
        x, y = (float(node.get(k, "0")) for k in ("x", "y"))
        return [box(x, y, x + float(node.attrib["width"]), y + float(node.attrib["height"]))]
    require(tag(node) == "path", f"Elemento no admitido: {tag(node)}")
    paths = parse_path(node.attrib["d"]).continuous_subpaths()
    result = []
    for path in paths:
        require(path.isclosed() and all(isinstance(s, Line) for s in path),
                "Se esperaba una trayectoria poligonal cerrada")
        result.append(Polygon([(s.start.real, s.start.imag) for s in path]))
    return result


def pieces(file):
    root = ET.parse(file).getroot()
    require(set(root.attrib) <= {"width", "height", "viewBox"}, "Atributos de raíz inesperados")
    w, h = [root.attrib[k] for k in ("width", "height")]
    require(w.endswith("mm") and h.endswith("mm") and
            list(map(float, root.attrib["viewBox"].split())) == [0, 0, float(w[:-2]), float(h[:-2])],
            "Escala distinta de 1 unidad por mm")
    nodes = [node for node in root if tag(node) not in {"title", "desc"}]
    all_polys = [contours(node) for node in nodes]
    outlines = []
    for group in all_polys:
        require(group and all(p.is_valid and p.area > 0 for p in group), "Contorno inválido")
        outer = max(group, key=lambda p: p.area)
        holes = [p for p in group if p is not outer]
        require(all(outer.contains_properly(p) for p in holes) and
                all(a.disjoint(b) for a, b in combinations(holes, 2)), "Grupo con huecos inválidos")
        outlines.append(outer)
    # Las hojas planas de mandos no tienen grupos: recuperar interiores por
    # contención estricta. Nunca inferir un grupo entre contornos que se tocan.
    children = defaultdict(list)
    parents = []
    for i, shape in enumerate(outlines):
        owners = [j for j, outer in enumerate(outlines) if j != i and outer.contains_properly(shape)]
        require(len(owners) <= 1, "Anidamiento ambiguo")
        if owners:
            require(len(all_polys[i]) == 1, "Grupo dentro de otra pieza")
            children[owners[0]].append(i)
        else:
            require(tag(nodes[i]) != "circle", "Taladro sin exterior")
            parents.append(i)
    for i, j in combinations(range(len(nodes)), 2):
        if i not in children[j] and j not in children[i]:
            require(outlines[i].disjoint(outlines[j]), "Contornos duplicados o solapados")
    names = set()
    for i in parents:
        indexes = [i, *children[i]]
        holes = [p for n in indexes for p in all_polys[n] if p is not outlines[i]]
        require(all(a.disjoint(b) for a, b in combinations(holes, 2)), "Interiores solapados")
        name = nodes[i].get("id", f"pieza_{i+1:03d}")
        require(name not in names, f"ID duplicado: {name}")
        names.add(name)
        outline = outlines[i]
        angle = 0.
        if file.parent.name == "fuselaje" and file.stem.startswith("diseno_balsa_"):
            if name in {"V1", "V2", "V3", "V4", "V51", "V52", "V53"}:
                # Miembros longitudinales de la deriva: su canto recto largo
                # indica el eje en el alzado AX/UP de despiece.py.
                pts = list(outline.exterior.coords)
                a, b = max(zip(pts, pts[1:]), key=lambda edge: math.dist(*edge))
                angle = (90 - math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))) % 180 - 90
            elif name == "Timon":
                angle = -90.  # UP del alzado -> X del tablero
        bounds = rotate(outline, angle, origin=(0, 0)).bounds
        yield name, bounds, [nodes[n] for n in indexes], len(holes), angle
    require(len(parents) + sum(map(len, children.values())) == len(nodes), "Cobertura incompleta")


def gather():
    jobs = defaultdict(list)
    for area in ("ala", "fuselaje", "mandos"):
        files = sorted((ROOT / area).glob("*.svg"))
        require(files, f"Faltan fuentes de {area}")
        for file in files:
            if file.stem.startswith("diseno_galga_") or re.search(r"volum|macizo|cupon", file.stem, re.I):
                print("Excluido:", file.relative_to(ROOT))
                continue
            match = re.search(r"(?:^|_)(balsa|abedul|contrachapado)_([0-9]+(?:[.p][0-9]+)?)mm(?:_|$)", file.stem)
            require(match, f"Material/espesor no reconocido: {file}")
            wood, thickness = match.groups()
            stock = wood + "_" + thickness.replace(".", "p") + "mm"
            try:
                for piece in pieces(file):
                    jobs[stock].append((file.relative_to(ROOT).as_posix(), *piece))
            except ValueError as exc:
                raise ValueError(f"{file}: {exc}") from exc
    return jobs


def layout(parts, length, width, balsa):
    boards = []
    for part in sorted(parts, key=lambda p: p[2][1] - p[2][3]):
        x0, y0, x1, y1 = part[2]
        w, h = x1-x0, y1-y0
        require(w + 2*MARGIN <= length, f"{part[:2]}: excede el largo; revisar empalme")
        allowance = JOINT_ALLOWANCE if balsa else 0
        count = max(1, math.ceil((h + 2*MARGIN - allowance)/(width - allowance)))
        require(balsa or count == 1, f"{part[:2]}: aumentar ancho del contrachapado")
        for board in boards:
            if board["width"] < count*width:
                continue
            # Las piezas que caben en una sola plancha no deben atravesar una
            # junta sólo para aprovechar el sobrante de un panel ancho.
            seams = [k*width for k in range(1, board["count"])] if count == 1 else []
            for row in board["rows"]:
                clear = all(row[1]+h <= s - board["count"]*allowance or row[1] >= s+allowance for s in seams)
                if clear and h <= row[2] and row[0] + w <= length-MARGIN:
                    break
            else:
                y = board["rows"][-1][1] + board["rows"][-1][2] + GAP
                for seam in seams:
                    if y+h > seam-board["count"]*allowance and y < seam+allowance:
                        y = seam+allowance
                if y + h > board["width"]-MARGIN-(board["count"]-1)*allowance:
                    continue
                row = [MARGIN, y, h]
                board["rows"].append(row)
            break
        else:
            row = [MARGIN, MARGIN, h]
            board = dict(rows=[row], parts=[], count=count, length=length, width=count*width)
            boards.append(board)
        board["parts"].append((row[0], row[1], part))
        row[0] += w + GAP
    return boards


def generate(dest, args):
    jobs = gather()
    expected = Counter((f, n) for parts in jobs.values() for f, n, *_ in parts)
    seen = Counter()
    purchases = Counter()
    with (dest/"piezas.csv").open("w", newline="", encoding="utf-8") as manifest, \
         (dest/"preparacion.csv").open("w", newline="", encoding="utf-8") as schedule:
        writer = csv.writer(manifest)
        prep = csv.writer(schedule)
        prep.writerow("tablero material comercial_mm terminado_mm largo_base_mm ancho_base_mm planchas_base largo_panel_mm ancho_panel_mm largo_ocupado_con_margen_mm ancho_ocupado_con_margen_mm operaciones".split())
        writer.writerow("tablero material_espesor largo_tabla_mm ancho_tabla_mm fuente pieza cantidad interiores x_mm y_mm largo_pieza_mm ancho_pieza_mm comercial_mm terminado_mm giro_svg_grados".split())
        for stock, parts in sorted(jobs.items()):
            wood, thick = stock.split("_")
            finish = float(thick[:-2].replace("p", "."))
            balsa = wood == "balsa"
            base = CALIBRATE.get(finish, finish) if balsa else finish
            require(not balsa or base in CATALOG, f"Sin ruta de stock para {stock}")
            length, width = (BALSA_LENGTH, BALSA_WIDTH) if balsa else args.contrachapado
            if wood == "abedul" and finish == 3:
                length, width = ABEDUL_3MM
            for number, board in enumerate(layout(parts, length, width, balsa), 1):
                count = board["count"]
                special = f"_PANEL_{count}x{width}" if count > 1 else ""
                filename = f"tablero_{stock}_{number:02d}{special}.svg"
                l, b = board["length"], board["width"]
                root = ET.Element(f"{{{SVG}}}svg", width=f"{l:g}mm", height=f"{b:g}mm",
                                  viewBox=f"0 0 {l:g} {b:g}")
                placed = []
                for x, y, (file, name, bounds, nodes, holes, angle) in board["parts"]:
                    x0, y0, x1, y1 = bounds
                    w, h = x1-x0, y1-y0
                    require(x >= MARGIN and y >= MARGIN and x+w <= l-MARGIN+1e-8 and
                            y+h <= b-MARGIN+1e-8, "Pieza fuera del tablero")
                    rect = box(x, y, x+w, y+h)
                    require(all(rect.distance(other) >= GAP-1e-8 for other in placed), "Separación insuficiente")
                    placed.append(rect)
                    transform = f"translate({x-x0:.9f} {y-y0:.9f})"
                    if angle:
                        transform += f" rotate({angle:.12f})"
                    g = ET.SubElement(root, f"{{{SVG}}}g", transform=transform,
                                      attrib={"data-fuente": file, "data-pieza": name})
                    g.extend(nodes)
                    seen[file, name] += 1
                    writer.writerow([filename, stock, l, b, file, name, 1, holes,
                                     *(round(v, 6) for v in (x, y, w, h)), base, finish, round(angle, 9)])
                ops = []
                if base != finish:
                    ops.append(f"calibrar {base:g} a {finish:g} mm")
                if count > 1:
                    ops.append(f"encolar {count} planchas a canto con veta paralela al largo")
                ops.append("comprobar espesor y superficie útil antes del corte")
                largo_ocupado = math.ceil(max(r.bounds[2] for r in placed)+MARGIN)
                if balsa and number == 1 and finish in (6, 12):
                    # Reservas de taller fuera del área láser y sin cruzar juntas.
                    reserva, detalle = {
                        6: (140, "4 brutos 130×10 para apoyos de cabina y fondos"),
                        12: (150, "3 láminas 45×70×12; superponer para un bruto NBD3 de 45×70×36"),
                    }[finish]
                    require(l - largo_ocupado >= reserva, f"No queda retal para la proa en {filename}")
                    ops.append(f"reservar {reserva}×80 mm del extremo libre: {detalle}")
                prep.writerow([filename, wood, base, finish, length, width, count, l, b,
                               largo_ocupado,
                               math.ceil(max(r.bounds[3] for r in placed)+MARGIN), "; ".join(ops)])
                purchases[wood, base, length, width] += count
                ET.indent(root)
                ET.ElementTree(root).write(dest/filename, encoding="utf-8", xml_declaration=True)
                saved = ET.parse(dest/filename).getroot()
                require(ET.tostring(saved) == ET.tostring(root), "El SVG guardado difiere del tablero")
                ids = [node.get("id") for node in saved.iter() if "id" in node.attrib]
                require(len(ids) == len(set(ids)), f"ID duplicado en {filename}")
    # NBD1 requiere un bruto 105×65×70 (siete capas de 10 mm); el extremo
    # libre de las tablas del lote no conserva 735 mm continuos. Comprar una
    # tabla adicional dedicada y registrarla explícitamente como reserva.
    purchases["balsa", 10, BALSA_LENGTH, BALSA_WIDTH] += 1
    with (dest/"preparacion.csv").open("a", newline="", encoding="utf-8") as schedule:
        csv.writer(schedule).writerow([
            "reserva_NBD1_balsa_10mm", "balsa", 10, 10, BALSA_LENGTH, BALSA_WIDTH,
            1, BALSA_LENGTH, BALSA_WIDTH, 750, BALSA_WIDTH,
            "tabla adicional dedicada; cortar 7 láminas de 105×65×10 mm con veta en X y laminar en Z para bruto 105×65×70 mm (NBD1 CAD 99,16×58,35×60,25)"
        ])
    require(seen == expected and all(n == 1 for n in seen.values()), "Cobertura o cantidades incorrectas")
    with (dest/"compra.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow("articulo unidad cantidad uso espesor_comercial_mm largo_base_mm ancho_base_mm peso_unitario_g caja_mm tension_ficha_V enlace".split())
        for (wood, thick, length, width), qty in sorted(purchases.items()):
            link = ""
            if wood == "balsa":
                code = f"{thick:g}".replace(".", "")
                link = f"https://atelierartistica-minorista.com.ar/producto/balsa-{code}-mm-de-9008-cm"
            uso = "A pedido; almas enteras y piezas de 3 mm" if wood == "abedul" and thick == 3 else "Corte por tablero"
            if wood == "balsa" and thick in (6,10,12):
                uso += ("; incluye una tabla adicional dedicada al bruto laminado NBD1" if thick == 10
                        else "; reservar retal para " + {
                            6:"4 apoyos de cabina y fondos",12:"cuña transversal NBD3"}[thick])
            writer.writerow([wood, "plancha", qty, uso, thick, length, width, "", "", "", link])
        writer.writerow(["balsa", "plancha", 1, "Listones enteros: 4 de 5×10×710 y 2 de 5×5×550 mm",
                         5, 900, 80, "", "", "", "https://atelierartistica-minorista.com.ar/producto/balsa-5-mm-de-9008-cm"])
        writer.writerow(["balsa 3×5", "varilla", 4, "Por varilla: 290 mm para estabilizador y 100 mm para un montante lateral del fuselaje",
                         3, 500, 5, "", "", "", "https://atelierartistica-minorista.com.ar/producto/balsa-varilla-3-x-5"])
        writer.writerow(["Tornillo de nylon M4×25 paso 0,7", "unidad", 2, "Fijación trasera del ala; cabeza ranurada de apoyo plano",
                         "", "", "", "", "", "", "https://www.orbitalfasteners.co.uk/products/m4-x-25-cheesehead-slotted-nylon-screw-grade-66-natural"])
        writer.writerow(["Arandela M4 Ø9×0,8", "unidad", 2, "Bajo cabeza en las lengüetas", "", "", "", "", "", "", ""])
        writer.writerow(["Tuerca cuadrada M4 7×7×3,2", "unidad", 2, "Cautiva en F8", "", "", "", "", "", "", ""])
        writer.writerow(["E-flite EFLG330 25–46", "kit triciclo", 1,
                         "Seleccionado: dos principales y nariz dirigible; ruedas aparte",
                         "", "", "", 258.5, "", "4,8–7,4",
                          "https://www.horizonhobby.com/product/25---46-tricycle-electric-retracts/EFLG330.html"])
        writer.writerow(["Tornillo M3×16 DIN 920 cabeza Ø4", "unidad", 2,
                         "Uno por principal en X125, |Y|212; altura máxima de cabeza 1,92 mm",
                         "", "", "", "", "", "", "https://www.fasten.it/en/norms/norm/din_920"])
        for articulo, cantidad in (("Tornillo M3×16 cabeza Ø5,5×2,5", 6),
                                   ("Arandela M3 Ø6,4×0,5", 8),
                                   ("Tuerca hexagonal M3 entrecaras 5,5 × 2,4", 8)):
            writer.writerow([articulo, "unidad", cantidad,
                             "Principales EFLG330; presentar el kit antes de taladrar",
                             "", "", "", "", "", "", ""])
        for pieza, alto in (("EM1",28),("EM2",20)):
            writer.writerow(["Haya o arce de veta recta", "bruto", 1, f"Larguero {pieza} de la bancada del 55AX",
                             alto, 245, 20, "", "", "", ""])
        writer.writerow(["Abedul para carril de nariz", "bruto de estudio", 2,
                         "Reservar retal; ajustar sobre NBD2. No cortar ni taladrar hasta verificar la retracción con el kit",
                         9, 40.2, 21.90, "", "", "", ""])
        for articulo in ("Tornillo M3×16 DIN 912", "Clip-tuerca M3 de chapa 0,5 mm según CAD"):
            writer.writerow([articulo, "unidad de estudio", 4,
                             "Bancada delantera propuesta; confirmar montaje antes del pedido",
                             "", "", "", "", "", "", ""])
        with (ROOT/"catalogo"/"servos.csv").open(encoding="utf-8", newline="") as servos:
            for servo in csv.DictReader(servos):
                writer.writerow([servo["modelo"], "servo", servo["cantidad"], servo["uso"],
                                 "", "", "", servo["peso_unitario_g"], servo["caja_mm"],
                                 servo["tension_ficha_V"], servo["enlace"]])
        writer.writerow(["SpeedyBee F405 WING MINI", "kit completo", 1, "Controladora con PDB, shields y extensor USB inalámbrico",
                         "", "", "", 19, "37×26×14 (conjunto de placas)", "7–26 (entrada PDB)",
                         "https://www.unmannedtechshop.co.uk/products/speedybee-f405-wing-mini-app-fixed-wing-flight-controller"])
        writer.writerow(["RadioMaster XR1-2400", "receptor", 1, "RX Nano ExpressLRS con antena de 2,4 GHz",
                         "", "", "", 1, "20×13×3 (placa; masa sin antena)", "5",
                         "https://radiomasterrc.com/products/xr1-nano-multi-frequency-expresslrs-receiver?variant=46486320447680"])
        writer.writerow(["Gens Ace RX LiPo 2S1P 2400 mAh JST-SYP", "batería", 1, "GEA2S2400RXJS; no conectar directamente a RX ni a servos",
                         "", "", "", "94 ±20", "(88 ±5)×(29 ±2)×(17 ±2)", "7,4 nominales; 8,4 a plena carga",
                         "https://www.hobbymotors.com.ar/store/gens-ace-2s1p-2400mah-7-4v-rx-jst-syp"])
    print(f"{len(seen)} piezas; {len(list(dest.glob('*.svg')))} tableros.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contrachapado", nargs=2, type=int, metavar=("LARGO", "ANCHO"), default=(600, 300),
                        help="Formato de los contrachapados sin medida comercial confirmada")
    args = parser.parse_args()
    require(min(args.contrachapado) > 2*MARGIN, "Tablero sin superficie útil")
    out = ROOT/"tableros"
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp)
        generate(stage, args)
        out.mkdir(exist_ok=True)
        for old in out.glob("tablero_*.svg"):
            if not (stage/old.name).exists():
                old.unlink()
        for file in stage.iterdir():
            file.replace(out/file.name)


if __name__ == "__main__":
    main()
