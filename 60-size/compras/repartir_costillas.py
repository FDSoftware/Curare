"""Reservar rectángulos para las costillas en tablas comerciales de balsa.

Mantener la cuerda paralela a la veta (900 mm). No produce trayectorias de corte.
"""
import argparse
import csv
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
LARGO, ANCHO = 900, 80
MARGEN = 2  # al canto y entre rectángulos, mm


def leer_piezas():
    piezas = []
    with (RAIZ / "ala/costillas.csv").open() as f:
        for r in csv.DictReader(f):
            if float(r["espesor_mm"]) != 2:
                raise ValueError(f"No corresponde a tabla de 2 mm: {r['costilla']}")
            piezas.append((r["costilla"], int(r["cantidad_total"]),
                           float(r["largo_perfil_mm"]), float(r["alto_perfil_mm"])))
    with (RAIZ / "empenaje/costillas.csv").open() as f:
        for r in csv.DictReader(f):
            if r["variant_id"] == "p1":
                if float(r["thickness_mm"]) != 2:
                    raise ValueError(f"No corresponde a tabla de 2 mm: {r['costilla']}")
                piezas.append((r["costilla"], int(r["cantidad_total"]),
                               float(r["chord_mm"]), float(r["height_mm"])))
    if {p[0] for p in piezas} != ({f"W{i}" for i in range(3, 14)}
                                  | {f"S{i}" for i in range(1, 8)}):
        raise ValueError("Faltan perfiles de la variante elegida (hoja 1)")
    for nombre, cantidad, largo, alto in piezas:
        if cantidad != 2 or not (0 < largo < LARGO and 0 < alto < ANCHO):
            raise ValueError(f"Medidas o cantidad inválidas: {nombre}")
        # Reserva en mm enteros, también para las medidas tomadas sobre el trazo.
        for n in range(cantidad):
            yield nombre, n+1, math.ceil(largo+1), math.ceil(alto+1)


def cabe(x, y, l, a, tabla):
    if x+l > LARGO-MARGEN or y+a > ANCHO-MARGEN:
        return False
    return all(x+l+MARGEN <= x0 or x0+l0+MARGEN <= x
               or y+a+MARGEN <= y0 or y0+a0+MARGEN <= y
               for _, _, x0, y0, l0, a0 in tabla)


def repartir(piezas):
    tablas = []
    for nombre, copia, largo, alto in sorted(piezas, key=lambda p: (-p[3], -p[2])):
        for tabla in tablas:
            xs = sorted({MARGEN, *(x+l+MARGEN for _, _, x, y, l, a in tabla)})
            ys = sorted({MARGEN, *(y+a+MARGEN for _, _, x, y, l, a in tabla)})
            pos = next(((x, y) for y in ys for x in xs if cabe(x, y, largo, alto, tabla)), None)
            if pos is not None:
                break
        else:
            tabla = []
            tablas.append(tabla)
            pos = (MARGEN, MARGEN)
        if not cabe(*pos, largo, alto, tabla):
            raise ValueError(f"No cabe {nombre} en {LARGO} × {ANCHO}")
        tabla.append((nombre, copia, *pos, largo, alto))
    return tablas


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("salida", type=Path)
    args = cli.parse_args()
    tablas = repartir(leer_piezas())
    with args.salida.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("tabla_900x80x2", "costilla", "copia", "x_mm", "y_mm",
                    "reserva_largo_mm", "reserva_ancho_mm"))
        for i, tabla in enumerate(tablas, 1):
            w.writerows((i, *pieza) for pieza in tabla)
    print(f"{sum(map(len, tablas))} costillas en {len(tablas)} tablas de 900 × 80 × 2 mm")
