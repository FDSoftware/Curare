"""Plantilla A4 de los contornos del lote láser, sin reescalarlos."""
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

from cairosvg import svg2pdf
from pypdf import PdfReader, PdfWriter
from svgpathtools import parse_path


HERE = Path(__file__).resolve().parent


def generar():
    pdf = PdfWriter()
    cola = {"GuiaRadioMedia":"Media · X=435", "GuiaRadioTrasera":"Trasera · X=556"}
    for nombres in (("F1","F2","F3","F4"),("F5","F6","F7"),tuple(cola)):
        pagina = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="210mm",
                            height="297mm",viewBox="0 0 210 297")

        def texto(x,y,contenido,tamano):
            nodo = ET.SubElement(pagina,"text",x=str(x),y=str(y),
                                 attrib={"font-size":str(tamano),"font-family":"sans-serif"})
            nodo.text = contenido

        texto(10,12,"Curare 40 · " + ("Cuadernas guía de cola" if nombres[0] in cola
                                      else "Cuadernas y cabina"),5)
        texto(10,19,"A4 al 100 % · milímetros · contorno nominal sin compensación de corte",3)
        if nombres[0] in cola:
            texto(10,25,"Vista desde la cola hacia la proa (+Y a la derecha). No invertir los pasos de mando.",3)
        for i,nombre in enumerate(nombres):
            material = "balsa" if nombre in ("F6","F7") else "abedul"
            fuente = HERE.parent/"laser"/"fuselaje"/f"diseno_{material}_3mm.svg"
            grupo = ET.parse(fuente).find(f".//{{*}}g[@id='{nombre}']")
            if grupo is None:
                raise ValueError(f"Falta {nombre} en {fuente}")
            paths = [p.attrib["d"] for p in grupo.findall("{*}path")]
            cajas = [parse_path(d).bbox() for d in paths]
            x0,x1 = min(b[0] for b in cajas),max(b[1] for b in cajas)
            y0,y1 = min(b[2] for b in cajas),max(b[3] for b in cajas)
            alto_disponible = 242 if len(nombres) <= 2 else (108 if i<2 else 132)
            if x1-x0 > 90 or y1-y0 > alto_disponible:
                raise ValueError(f"{nombre} excede la celda A4")
            x = 55+100*(i%2)
            y = 31+113*(i//2)
            texto(x-36,y,f"{cola.get(nombre,nombre)} · {material} 3 mm",3.5)
            destino = ET.SubElement(pagina,"g",fill="none",stroke="black",
                                    transform=f"translate({x-(x0+x1)/2} {y+2+y1}) scale(1 -1)")
            for d in paths:
                ET.SubElement(destino,"path",d=d,attrib={"stroke-width":".16"})
        texto(10,286,"Control: 100 mm entre marcas",3)
        ET.SubElement(pagina,"path",d="M 93,284 H 193 M 93,282 V 286 M 193,282 V 286",
                      stroke="black",fill="none",attrib={"stroke-width":".2"})
        pdf.add_page(PdfReader(BytesIO(svg2pdf(bytestring=ET.tostring(pagina)))).pages[0])
    pdf.write(HERE/"cuadernas_1a1.pdf")


if __name__ == "__main__":
    generar()
