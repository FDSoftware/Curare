"""Plantilla en planta para transferir el calado después de conformar la piel."""
from pathlib import Path
from xml.etree import ElementTree as ET

from FreeCAD import Vector
import ala


def generar():
    hoja = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="297mm",
                      height="210mm", viewBox="0 0 297 210")

    def texto(x, y, valor, tam=3.6):
        ET.SubElement(hoja, "text", x=str(x), y=str(y),
                      attrib={"font-family":"sans-serif","font-size":str(tam)}).text = valor

    def linea(x, y, x2, y2, color, grosor=.18):
        ET.SubElement(hoja,"line",x1=str(x),y1=str(y),x2=str(x2),y2=str(y2),
                      stroke=color, attrib={"stroke-width":str(grosor)})

    # En el papel +|Y| hacia la derecha, +X hacia abajo. El datum del avión
    # sigue siendo el del ala: X desde el borde de ataque de raíz, no el local.
    def papel(x, y):
        return y-80, x-45

    texto(12,15,"Curare 40  /  Calado del tren principal EFLG330",6)
    texto(12,23,"Planta 1:1 · A4 horizontal al 100 % · cotas en mm")
    texto(12,30,"Negro: cortar sólo la piel. Azul: referencias, no cortar. Flecha hacia la punta →")
    for nombre in ("W5","W6","W7","W8"):
        y = ala.STATIONS[ala.NAMES.index(nombre)]
        u,_ = papel(0,y)
        linea(u,50,u,143,"#67828b")
        texto(u+1,48,f"{nombre}  |Y|={y}",3)
    for x in (100,140,180):
        _,v = papel(x,0)
        linea(26,v,252,v,"#67828b")
        texto(8,v+1,f"X={x}",3)

    # Una única silueta, sacada del mismo sólido que corta ambas pieles.
    corte = ala.calado_tren().removeSplitter()
    secciones = corte.slice(Vector(0,0,1),corte.BoundBox.Center.z)
    if len(secciones) != 1 or not secciones[0].isClosed():
        raise ValueError("El calado debe producir un contorno exterior cerrado")
    puntos = secciones[0].discretize(Deflection=.025)
    ET.SubElement(hoja,"polygon",
                  points=" ".join("%.3f,%.3f"%papel(p.x,p.y) for p in puntos),
                  fill="none",stroke="#151515",attrib={"stroke-width":".30"})
    texto(12,155,"Registrar por centros de costilla y X respecto al borde de ataque de raíz.")
    texto(12,162,"Transferir perpendicularmente al plano del ala sobre la piel ya conformada; no envolver la hoja.")
    texto(12,169,"Usar el reverso para la otra mano. Presentar el mecanismo y comprobar el giro antes de entelar.")
    linea(12,188,112,188,"black",.25)
    for x in (12,112):
        linea(x,186,x,190,"black",.25)
    texto(35,185,"Control al imprimir: 100 mm")
    ET.indent(hoja)
    ET.ElementTree(hoja).write(Path(__file__).with_name("calado_principales_1a1.svg"),
                               encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    generar()
