"""Vistas ortográficas de diagnóstico, usando los sólidos del FCStd guardado."""
from pathlib import Path
import sys

import FreeCAD as App
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fuselaje"))
import tren


def mascara(forma, proyectar, size):
    img = Image.new("L", size)
    dib = ImageDraw.Draw(img)
    vertices, triangulos = forma.tessellate(.25)
    puntos = [proyectar(v) for v in vertices]
    for cara in triangulos:
        dib.polygon([puntos[i] for i in cara], fill=255)
    return img


def generar(doc):
    angulos = (0, 75, 90)
    estados = [tren.formas(a) for a in angulos]
    vecinos = dict(tren.obstaculos(doc))
    ancho, alto = 550, 335
    img = Image.new("RGB", (ancho*3, alto*2+124), "white")
    texto = ImageDraw.Draw(img)
    fuente = ImageFont.truetype("DejaVuSans.ttf", 22)
    texto.text((14,8), "Curare 40   |   Estudio de retracción EFLG330", fill="#162b3b", font=fuente)
    texto.text((14,42), "Gris: estructura de referencia   ·   Azul: tren   ·   Rojo: penetración en la posición dibujada",
               fill="#324857", font=ImageFont.truetype("DejaVuSans.ttf",17))
    for fila, nariz in enumerate((False, True)):
        # Orto desde el frente para la semiala D; alzado para la pata de morro.
        nombres = [k for k in estados[0] if ("Nariz" in k if nariz else k.endswith("D"))]
        def coord(v):
            return (v.x if nariz else v.y, -v.z)
        cajas = [s[k].BoundBox for s in estados for k in nombres]
        puntos = [coord(c.getPoint(i)) for c in cajas for i in range(8)]
        x,y = map(min,zip(*puntos))
        dx,dy = (max(v)-m for v,m in zip(zip(*puntos),(x,y)))
        escala = min((ancho-52)/dx,(alto-55)/dy)
        def proyectar(v):
            u,w = coord(v)
            return ((u-x-dx/2)*escala+ancho/2,(w-y-dy/2)*escala+(alto+20)/2)

        referencias = (["F2","F3","EM2","NBD1","F9","F10","CarrilNarizD","GalgaTanque"] if nariz else
                       ["CarrilTren125D","CarrilTren155D","W7D","W16_refuerzoD","W17_refuerzoD"])
        for col, (a, formas) in enumerate(zip(angulos,estados)):
            frame = Image.new("RGB", (ancho,alto), "#f8fafb")
            formas = {k:formas[k] for k in nombres}
            for key in referencias:
                if key in vecinos:
                    mask = mascara(vecinos[key], proyectar, frame.size)
                    frame.paste("#e4e9ec",mask=mask)
                    frame.paste("#9aa7ad",mask=mask.filter(ImageFilter.FIND_EDGES))
            for key, forma in formas.items():
                mask = mascara(forma, proyectar, frame.size)
                frame.paste("#253e52" if key.startswith("Rueda") else "#5585a3",mask=mask)
            candidatos = [(n,s,s.BoundBox) for n,s in vecinos.items()]
            for _,_,comun in tren.cruces(formas,candidatos):
                frame.paste("#e44932",mask=mascara(comun,proyectar,frame.size))
            tit = "Nariz · lateral" if nariz else "Principal D · frontal"
            ImageDraw.Draw(frame).text((14,5),f"{tit}   |   {a}°",font=fuente,fill="#162b3b")
            img.paste(frame,(col*ancho,75+fila*(alto+5)))
    texto.text((14,img.height-31),"Proyecciones sin ocultación. Solo las zonas rojas representan volumen común (más de 0,05 mm³).",
               fill="#465761",font=ImageFont.truetype("DejaVuSans.ttf",16))
    img.save(Path(__file__).with_name("barrido.png"))


if __name__ == "__main__":
    generar(App.openDocument(str(ROOT / "freecad" / "Curare_40.FCStd")))
