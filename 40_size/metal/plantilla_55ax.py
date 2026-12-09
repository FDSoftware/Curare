"""Plantilla A4 de las dos pletinas; ejecutar con Python y CairoSVG."""
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import cairosvg

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fuselaje"))
from pletinas import ANCHO, DESFASE, DIAMETRO, ENTRE_FILAS, ESPESOR, LARGO, PASO


def generar(destino):
    pag = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="210mm",
                     height="297mm", viewBox="0 0 210 297", attrib={"font-family": "sans-serif"})

    def texto(x, y, mensaje, tam=3.6, negrita=False):
        ET.SubElement(pag, "text", x=str(x), y=str(y), fill="#152534", attrib={
            "font-size": str(tam), "font-weight": "bold" if negrita else "normal",
        }).text = mensaje

    def linea(x1, y1, x2, y2, grosor=.18):
        ET.SubElement(pag, "line", x1=str(x1), y1=str(y1), x2=str(x2), y2=str(y2),
                      stroke="black", attrib={"stroke-width": str(grosor)})

    def mm(n):
        return f"{n:g}".replace(".", ",")

    texto(18, 23, "CURARE 40   /   BANCADA", 4, True)
    texto(18, 39, "Pletinas para O.S. MAX-55AX", 8, True)
    texto(18, 51, f"2 piezas iguales  ·  Duraluminio de {mm(ESPESOR)} mm  ·  Vista normal a la chapa")
    texto(18, 60, "Imprimir en A4, tamaño real (100 %), sin ajustar ni reducir.")
    linea(18, 66, 192, 66)
    texto(18, 77, "Vista de montaje: motor tumbado. Las filas quedan una sobre otra en el fuselaje.")

    x0, y0 = 70, 100
    for n, cy in enumerate((y0, y0 + ENTRE_FILAS), 1):
        borde = cy - ANCHO/2 + (-DESFASE if n == 1 else DESFASE)
        texto(x0, borde - 4, f"EM{n}  /  {'SUPERIOR' if n == 1 else 'INFERIOR'}", 3.2, True)
        ET.SubElement(pag, "rect", x=str(x0), y=str(borde), width=str(LARGO),
                      height=str(ANCHO), stroke="black", fill="none", attrib={"stroke-width": ".20"})
        for cx in (x0+(LARGO-PASO)/2, x0+(LARGO+PASO)/2):
            ET.SubElement(pag, "circle", cx=str(cx), cy=str(cy), r=str(DIAMETRO/2),
                          stroke="black", fill="none", attrib={"stroke-width": ".15"})
            linea(cx-2.3, cy, cx+2.3, cy, .1)
            linea(cx, cy-2.3, cx, cy+2.3, .1)
    texto(18, 171, "COTAS NOMINALES  /  mm", 3.8, True)
    texto(18, 181, f"Contorno {mm(LARGO)} × {mm(ANCHO)}. Dos taladros pasantes Ø{mm(DIAMETRO)} por pieza.")
    texto(18, 190, f"Centros a {mm(ANCHO/2-DESFASE)} del canto hacia el motor y a {mm((LARGO-PASO)/2)} de cada extremo.")
    texto(18, 199, f"Paso longitudinal {mm(PASO)}; entre filas {mm(ENTRE_FILAS)}; luz entre pletinas {mm(ENTRE_FILAS-ANCHO+2*DESFASE)}.")
    texto(18, 208, "Cortar por el centro de la línea exterior. Las cruces marcan los centros de taladro.")
    texto(18, 215, "Referencia de los pasos: manual O.S. MAX-55AX (15612), «Three View Drawing», pág. 4.", 3.1)
    texto(18, 226, "CONTROL DE IMPRESIÓN", 3.8, True)
    texto(18, 235, "Medir ambas líneas entre marcas y cotejar los cuatro centros con el cárter antes de taladrar.")
    linea(26, 254, 126, 254)
    for x in (26, 126):
        linea(x, 252, x, 256)
    texto(65, 262, "100 mm")
    linea(176, 240, 176, 290)
    for y in (240, 290):
        linea(174, y, 178, y)
    texto(155, 267, "50 mm")
    cairosvg.svg2pdf(bytestring=ET.tostring(pag, encoding="utf-8"), write_to=str(destino))


if __name__ == "__main__":
    generar(HERE / "pletinas_OS_55AX_A4.pdf")
