"""Empenaje Hybrid p1, en mm en el sistema de ala/generar.py."""
import csv
import math
from pathlib import Path
import sys
from xml.etree import ElementTree

import FreeCAD as App
import Part

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from trazados import contorno

V = App.Vector
MM = 25.4 / 72
INC = math.radians(1)
ANH = math.asin(110 / 306.03) / 2 - math.atan(4.1 / 306.03)


def _lateral(u, v, y=0):
    # Hoja 1: centro del frente de la costilla raíz teórica, antes de W3.
    dx, dz = u - 1153.70, 2380.46 - v
    return V((dx * math.cos(INC) - dz * math.sin(INC) - 11.41) * MM, y,
             (dx * math.sin(INC) + dz * math.cos(INC)) * MM)


ORIGEN = _lateral(3439.50, 2133.71)  # frente de S1


def _cerrar(puntos):
    return Part.makePolygon(puntos + puntos[:1])


def _punto(s, x, z):
    # s: distancia desarrollada. S1 queda vertical para cerrar el inglete.
    seno, coseno = math.sin(ANH), math.cos(ANH)
    if s <= 2:
        return ORIGEN + V(x, s, z - s * math.tan(ANH))
    return ORIGEN + V(x, s*coseno + z*seno, z*coseno - s*seno)


def _seccion(s, perfil):
    return _cerrar([_punto(s, x, z) for x, z in perfil])


def _loft(secciones):
    return Part.makeLoft(secciones, True, True)


def _panel():
    with (HERE / 'costillas.csv').open(encoding='utf8') as f:
        filas = {r['costilla']: r for r in csv.DictReader(f) if r['variant_id'] == 'p1'}
    svg = ElementTree.parse(HERE / 'perfiles.svg')
    # Hoja 1: caras interiores. Semialturas de los bordes sin las pestañas.
    estaciones = [0, 49.88, 99.75, 149.62, 199.50, 249.42, 304.03]
    nariz = [3.61, 3.18, 3.03, 2.96, 2.75, 2.53, 2.24]
    cola = [4.04, 3.18, 2.89, 2.67, 2.38, 2.24, 2.09]
    piezas = {}
    listones = {k: [] for k in ('Ataque', 'FalsoAtaque', 'Salida', 'LargSup', 'LargInf')}
    for i, s in enumerate(estaciones):
        nombre = f'S{i+1}'
        fila = filas[nombre]
        espesor = float(fila['thickness_mm'])
        path = svg.find(f"{{*}}path[@id='{nombre}']")
        eje = float(path.get('data-axis'))
        x = 143.3 - float(path.get('data-chord'))
        wire = contorno(path, lambda u, v: _punto(s, x + u - 2, eje - v))
        avance = _punto(s+espesor, 0, 0) - _punto(s, 0, 0)
        piezas[nombre] = Part.Face(wire).extrude(avance)
        # Respetar los fondos de las muescas dibujadas, incluso el oblicuo S5.
        a, za, b, zb, c, zc, d, zd = map(float, path.get('data-spar').split())
        a, b, c, d = x+a, x+b, x+c, x+d
        n, t = nariz[i], cola[i]
        perfiles = {
            'Ataque': [(x-9.5, 0), (x-8, n*.65), (x-3, n), (x-3, -n), (x-8, -n*.65)],
            'FalsoAtaque': [(x-3, n), (x, n), (x, -n), (x-3, -n)],
            'Salida': [(143.3, t), (149.8, t*.8), (149.8, -t*.8), (143.3, -t)],
            'LargSup': [(a, za+3), (b, zb+3), (b, zb), (a, za)],
            'LargInf': [(c, zc-3), (d, zd-3), (d, zd), (c, zc)],
        }
        for k, p in perfiles.items():
            listones[k].extend(_seccion(d, p) for d in (s, s+espesor))
    for k, secciones in listones.items():
        piezas['Estab'+k] = _loft(secciones)

    # r[1979], elevador con escote central y bisel delantero.
    secciones = []
    for s, fin in [(9.17, 170.5), (35.05, 197.4), (268.6, 185.7), (305.2, 174.5)]:
        h = 4.1 - 2.1*s/306.03
        secciones.append(_seccion(s, [(151.4, 0), (153.7, h), (fin, .25),
                                       (fin, -.25), (153.7, -h)]))
    piezas['Elevador'] = _loft(secciones)
    piezas['PuntaEstab'] = _loft([
        _seccion(s, [(frente, 0), (centro, h), (fin, .3), (fin, -.3), (centro, -h)])
        for s, frente, centro, fin, h in [(306.03, 58.5, 101, 174.5, 4.7),
                                          (315, 68, 105, 172, 4), (323, 101, 125, 169, 2),
                                          (326.5, 139, 150, 168, .7)]])
    return piezas


def piezas() -> dict[str, Part.Shape]:
    resultado = {}
    for nombre, forma in _panel().items():
        resultado[nombre+'D'] = forma
        resultado[nombre+'I'] = forma.mirror(V(), V(0, 1, 0))

    # Alzado de hoja 1, envolvente fija por encima del asiento del estabilizador.
    contorno = [(3050.39, 2059.77), (3146.36, 2053.02), (3229.16, 2032.14),
                (3293.71, 2002), (3647.58, 1790.41), (3689.5, 1769.04), (3762.33, 1748.71),
                (3849.99, 1739.56), (3900.09, 1738.16), (4194.47, 1747.09),
                (4193.12, 1762.06), (3938.26, 1765.59), (3907.5, 2100.7),
                (3318.16, 2072.55)]
    cara = Part.Face(_cerrar([_lateral(u, v, -5) for u, v in contorno]))
    resultado['Deriva'] = cara.extrude(V(0, 10, 0))
    extremos = []
    for u, v, fin, fondo in [(3940.23, 1769.82, 4192.73, 1766.32),
                             (3885.90, 2366.72, 4141.01, 2337.39)]:
        bisel = v + 7*(fondo-v)/(fin-u)
        extremos.append(_cerrar([_lateral(u, v), _lateral(u+7, bisel, 4.45),
                                 _lateral(fin, fondo, .63), _lateral(fin, fondo, -.63),
                                 _lateral(u+7, bisel, -4.45)]))
    resultado['Timon'] = _loft(extremos)
    return resultado
