"""Distribuye STL 1:1 en planchas P1S, apoyando los largueros sobre su cara ancha."""

import csv
import argparse
import json
import math
import re
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
P1S = ROOT / "impresion_3d_1a1" / "P1S"
INDICE = P1S / "piezas.csv"
SALIDA = Path("distribucion.json")
MIN_CAMA, MAX_CAMA = 6.0, 250.0
MARGEN_CORTADOR = 6.0
SEPARACION = 8.1
MAX_POR_PLANCHA = 36
VERTICE_ASCII = re.compile(
    rb"\bvertex\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)"
)


def limites_stl(ruta):
    """Retorna los límites XY del STL en sus coordenadas locales."""
    with ruta.open("rb") as f:
        header = f.read(84)
        if len(header) == 84:
            cantidad = struct.unpack("<I", header[80:])[0]
            if ruta.stat().st_size == 84 + 50 * cantidad:
                minimo = [math.inf, math.inf]
                maximo = [-math.inf, -math.inf]
                for _ in range(cantidad):
                    tri = f.read(50)
                    for offset in (12, 24, 36):
                        x, y = struct.unpack_from("<ff", tri, offset)
                        minimo[0], minimo[1] = min(minimo[0], x), min(minimo[1], y)
                        maximo[0], maximo[1] = max(maximo[0], x), max(maximo[1], y)
                if cantidad and all(math.isfinite(v) for v in minimo + maximo):
                    return (*minimo, *maximo)

    vertices = VERTICE_ASCII.findall(ruta.read_bytes())
    if not vertices:
        raise ValueError(f"STL vacío o no reconocido: {ruta}")
    xy = [(float(v[0]), float(v[1])) for v in vertices]
    return (
        min(v[0] for v in xy), min(v[1] for v in xy),
        max(v[0] for v in xy), max(v[1] for v in xy),
    )


def apoyo_larguero(ruta):
    import numpy as np
    from proyecto import caras

    t = caras(ruta).astype(float)
    normales = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    areas_dobles = np.linalg.norm(normales, axis=1)
    # El lateral portante del larguero contiene su triángulo más grande.
    z = -normales[areas_dobles.argmax()] / areas_dobles.max()
    y = np.array([-z[1], z[0], 0.0])
    y /= np.linalg.norm(y)
    if y[1] < 0:
        y = -y
    giro = np.column_stack((np.cross(y, z), y, z))
    orientado = t @ giro
    abajo = orientado[:, :, 2].max(axis=1) < orientado[:, :, 2].min() + .005
    if areas_dobles[abajo].sum() / 2 < 1000:
        raise ValueError(f"El larguero no descansa sobre su cara ancha: {ruta.name}")
    puntos = orientado.reshape(-1, 3)
    limites = (*puntos.min(axis=0)[:2], *puntos.max(axis=0)[:2])
    return giro.tolist(), limites


def estructura_base(fila):
    if not fila["stl"].startswith("estructura/"):
        return False
    grupo, pieza = fila["grupo"], fila["objeto"]
    if grupo == "Ala":
        return pieza == "PuenteRetencion"
    if grupo in ("SemialaD", "SemialaI"):
        return not pieza.startswith(("Piel", "Pasacables", "Flap", "Aleron"))
    if grupo == "FuselajeEmpenaje":
        return pieza not in {"Cabina", "Timon", "ElevI", "ElevD", "GuiaRadioGas"} and not (
            pieza.startswith(("BrazoFus", "HornFus", "BaseRadio", "ApoyoRadio")))
    return False


def familia_proyecto(fila, conjunto):
    grupo, pieza = fila["grupo"], fila["objeto"]
    if conjunto == "estructura":
        if estructura_base(fila):
            return {"Ala": "Semiala D", "SemialaD": "Semiala D", "SemialaI": "Semiala I",
                    "FuselajeEmpenaje": "Fuselaje"}[grupo]
    elif conjunto == "servos_tren" and fila["stl"].startswith("galgas/"):
        if grupo == "TrenAbajo":
            return "Tren de nariz" if "Nariz" in pieza else "Tren principal"
        if pieza.startswith("ServoFus") or "ServoDS" in pieza:
            return "Servos"
        if pieza.endswith("TornillosServo") or pieza.startswith((
                "TuercaClipNariz", "TornilloNariz", "TuercaCarril", "ArandelaCarril", "TornilloCarril")):
            return "Fijaciones"
    return None


def libres_iniciales():
    """Rectángulos de cama útil, dejando libre el cortador y su margen."""
    # Cada caja ya lleva media separación por lado. No cobrarla otra vez
    # contra el borde ni contra el cortador.
    padding = SEPARACION / 2 - .01
    base, fin = MIN_CAMA - padding, MAX_CAMA + padding
    x_corte = 18.0 + MARGEN_CORTADOR - padding
    y_corte = 28.0 + MARGEN_CORTADOR - padding
    return [
        (x_corte, base, fin - x_corte, fin - base),
        (base, y_corte, fin - base, fin - y_corte),
    ]


def cabe(plancha, ancho, alto):
    opciones = []
    for giro, (w, h) in ((0, (ancho, alto)), (90, (alto, ancho))):
        for rect in plancha["libres"]:
            x, y, rw, rh = rect
            if w <= rw + 1e-8 and h <= rh + 1e-8:
                opciones.append((min(rw - w, rh - h), max(rw - w, rh - h),
                                 y, x, giro, rect))
    return min(opciones) if opciones else None


def ocupar(plancha, opcion, ancho, alto):
    _, _, y, x, giro, _ = opcion
    w, h = (alto, ancho) if giro == 90 else (ancho, alto)
    usado = (x, y, w, h)
    libres = []
    for fx, fy, fw, fh in plancha["libres"]:
        if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
            libres.append((fx, fy, fw, fh))
            continue
        if x > fx:
            libres.append((fx, fy, x - fx, fh))
        if x + w < fx + fw:
            libres.append((x + w, fy, fx + fw - x - w, fh))
        if y > fy:
            libres.append((fx, fy, fw, y - fy))
        if y + h < fy + fh:
            libres.append((fx, y + h, fw, fy + fh - y - h))
    libres = [r for r in libres if r[2] > 1e-8 and r[3] > 1e-8]
    plancha["libres"] = [
        r for i, r in enumerate(libres)
        if not any(i != j and r[0] >= q[0] - 1e-8 and r[1] >= q[1] - 1e-8
                   and r[0] + r[2] <= q[0] + q[2] + 1e-8
                   and r[1] + r[3] <= q[1] + q[3] + 1e-8
                   for j, q in enumerate(libres))
    ]
    return x + SEPARACION / 2, y + SEPARACION / 2, giro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conjunto", choices=("estructura", "servos_tren"), default="estructura")
    parser.add_argument("--salida", type=Path, default=SALIDA, help="JSON de salida")
    args = parser.parse_args()
    salida = args.salida
    with INDICE.open(newline="", encoding="utf-8") as f:
        filas = [fila for fila in csv.DictReader(f) if familia_proyecto(fila, args.conjunto)]
    total_copias = sum(int(r["cantidad"]) for r in filas)
    if len({r["stl"] for r in filas}) != len(filas):
        raise ValueError("Hay rutas STL repetidas en el índice")

    orden = (("Semiala D", "Semiala I", "Fuselaje") if args.conjunto == "estructura" else
             ("Servos", "Tren principal", "Tren de nariz", "Fijaciones"))
    familias = {nombre: [] for nombre in orden}
    for fila in filas:
        stl = fila["stl"]
        grupo = fila["grupo"]
        familia = familia_proyecto(fila, args.conjunto)
        giro_apoyo = None
        if grupo in ("SemialaD", "SemialaI") and Path(stl).name.startswith("Larguero"):
            giro_apoyo, limites = apoyo_larguero(P1S / stl)
        else:
            limites = limites_stl(P1S / stl)
        ancho, alto = limites[2] - limites[0], limites[3] - limites[1]
        for copia in range(1, int(fila["cantidad"]) + 1):
            familias[familia].append({
                "stl": stl, "copia": copia, "limites": limites,
                "ancho": ancho, "alto": alto,
                "giro_apoyo": giro_apoyo,
            })

    planchas = []
    for familia, piezas in familias.items():
        piezas.sort(key=lambda p: p["ancho"] * p["alto"], reverse=True)
        del_familia = []
        for pieza in piezas:
            w, h = pieza["ancho"] + SEPARACION, pieza["alto"] + SEPARACION
            for plancha in del_familia:
                if len(plancha["internas"]) == MAX_POR_PLANCHA:
                    continue
                opcion = cabe(plancha, w, h)
                if opcion:
                    tx, ty, giro = ocupar(plancha, opcion, w, h)
                    plancha["internas"].append((pieza, tx, ty, giro))
                    break
            else:
                plancha = {"libres": libres_iniciales(), "internas": []}
                opcion = cabe(plancha, w, h)
                if opcion is None:
                    raise ValueError(f"No cabe en la P1S: {pieza['stl']}")
                tx, ty, giro = ocupar(plancha, opcion, w, h)
                plancha["internas"].append((pieza, tx, ty, giro))
                del_familia.append(plancha)
        for numero, plancha in enumerate(del_familia, 1):
            plancha["nombre"] = f"{familia} {numero:02d}"
            plancha["piezas"] = [
                {
                    "stl": p["stl"], "copia": p["copia"],
                    "x": round(tx - (p["limites"][0] if giro == 0 else -p["limites"][3]), 4),
                    "y": round(ty - (p["limites"][1] if giro == 0 else p["limites"][0]), 4),
                    "angulo": giro,
                    **({"giro_apoyo": p["giro_apoyo"]} if p["giro_apoyo"] else {}),
                }
                for p, tx, ty, giro in plancha["internas"]
            ]
            planchas.append(plancha)

    validar(planchas, total_copias)
    resultado = [{"nombre": p["nombre"], "piezas": p["piezas"]} for p in planchas]
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    resumen = ", ".join(f"{familia}: {len(piezas)}" for familia, piezas in familias.items())
    print(f"{len(filas)} STL distintos, {total_copias} copias, {len(resultado)} planchas ({resumen}): {salida}")


def validar(planchas, total_copias):
    """Comprobación conservadora con las cajas XY proyectadas de cada malla."""
    copias = 0
    for plancha in planchas:
        assert 0 < len(plancha["internas"]) <= MAX_POR_PLANCHA
        cajas = []
        for (pieza, _, _, _), ubicacion in zip(plancha["internas"], plancha["piezas"]):
            x0, y0, x1, y1 = pieza["limites"]
            giro = ubicacion["angulo"]
            tx, ty = ubicacion["x"], ubicacion["y"]
            if giro == 0:
                caja = (x0 + tx, y0 + ty, x1 + tx, y1 + ty)
            else:
                caja = (-y1 + tx, x0 + ty, -y0 + tx, x1 + ty)
            ax0, ay0, ax1, ay1 = caja
            assert ax0 >= MIN_CAMA - 1e-5 and ay0 >= MIN_CAMA - 1e-5
            assert ax1 <= MAX_CAMA + 1e-5 and ay1 <= MAX_CAMA + 1e-5
            assert ax0 >= 24.0 - 1e-5 or ay0 >= 34.0 - 1e-5
            cajas.append(caja)
            copias += 1
        for i, a in enumerate(cajas):
            for b in cajas[i + 1:]:
                gap_x = max(b[0] - a[2], a[0] - b[2], 0)
                gap_y = max(b[1] - a[3], a[1] - b[3], 0)
                assert max(gap_x, gap_y) >= 8.0 - 1e-5
    assert copias == total_copias


if __name__ == "__main__":
    main()
